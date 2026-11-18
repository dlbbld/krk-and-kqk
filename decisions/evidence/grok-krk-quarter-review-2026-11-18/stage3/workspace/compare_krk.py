#!/usr/bin/env python3
"""Compare the frozen independent selector with the author's quarter method.

The independent selector is imported and not modified. Author decisions come
from the graph printed by `krk_daniel --quarter graph`. That graph is the
author's own all-choice exploration: one white-to-move node per (squares,
Play) state, with every allowed white move, every legal black reply, the
successor node, and the all-choice length L.

Equivalence is on control facts, not on struct layout.

Rule names are compared through the canonical map in CANON_INDEP / CANON_AUTHOR.
Candidate sets are sorted UCI strings. A successor memory matches when its
control class matches (task step, or both phase-driven). Author Play has no
lock squares; phase-4 locks stored only by the independent side are reported
as representation detail and do not by themselves fail memory_match.

A mating white move has no successor state. The author graph does not store
Play after an edge with no target. Those edges are compared as terminals.

This file is the comparison harness. Hash it before the run that writes
comparison-summary.json.
"""

from __future__ import annotations

import argparse
import datetime
import json
import sys
import time
from collections import defaultdict, deque

import chess

from krk_quarter import Memory, resolve_memory, select_white, terminal_kind
from measure_krk import geometric_legal

# Canonical priority ids. Different spellings of the same instruction match.
CANON_INDEP = {
    "1.1/A1": "1.1/prepare",
    "1.1/B1": "1.1/prepare",
    "1.1/A2": "1.1/wait",
    "1.1/B2": "1.1/wait",
    "1.1/A3": "1.1/rank-mate",
    "1.1/B3": "1.1/file-mate",
    "1.1/A-immediate": "1.1/rank-mate-immediate",
    "1.1/B-immediate": "1.1/file-mate-immediate",
    "2.1/A1": "2.1/prepare",
    "2.1/B1": "2.1/prepare",
    "2.1/A2": "2.1/wait",
    "2.1/B2": "2.1/wait",
    "2.1/A3": "2.1/rank-mate",
    "2.1/B3": "2.1/file-mate",
    "2.1/A-immediate": "2.1/rank-mate-immediate",
    "2.1/B-immediate": "2.1/file-mate-immediate",
    "3.2/1": "3.2/1",
    "3.2/2": "3.2/2",
    "5.R2/1": "5.R2/1",
    "5.R2/2": "5.R2/2",
    "5.F2/1": "5.F2/1",
    "5.F2/2": "5.F2/2",
}

CANON_AUTHOR = {
    "1.1(1) Prepare rook waiting move": "1.1/prepare",
    "1.1(1) Rank mate": "1.1/rank-mate-immediate",
    "1.1(1) File mate": "1.1/file-mate-immediate",
    "1.1(2) Rook waiting move": "1.1/wait",
    "1.1(3) Rank mate": "1.1/rank-mate",
    "1.1(3) File mate": "1.1/file-mate",
    "2.1(1) Prepare rook waiting move": "2.1/prepare",
    "2.1(1) Rank mate": "2.1/rank-mate-immediate",
    "2.1(1) File mate": "2.1/file-mate-immediate",
    "2.1(2) Rook waiting move": "2.1/wait",
    "2.1(3) Rank mate": "2.1/rank-mate",
    "2.1(3) File mate": "2.1/file-mate",
    "1.1 Stalemate prevention": "1.1",
    "1.2 Build the quarter cage": "1.2",
    "1.3 Connect": "1.3",
    "1.4 Prepare the connection": "1.4",
    "2.1 Stalemate prevention": "2.1",
    "2.2 Build with the rook": "2.2",
    "2.3 Step the rook off the shared line": "2.3",
    "3.1 Shrink": "3.1",
    "3.2 King to shrink target": "3.2/1",
    "3.2(2) Shrink with rook": "3.2/2",
    "3.3 King waiting move": "3.3",
    "3.4 Approach": "3.4",
    "4.R1 Approach or reach the rook cage lock square": "4.R1",
    "4.R2 Build the target cage": "4.R2",
    "4.R3 King backward step to force shrinking": "4.R3",
    "4.R4 Approach the king cage lock square": "4.R4",
    "4.F1 Approach or reach the rook cage lock square": "4.F1",
    "4.F2 Build the target cage": "4.F2",
    "4.F3 King backward step to force shrinking": "4.F3",
    "4.F4 Approach the king cage lock square": "4.F4",
    "5.R1 Mate": "5.R1",
    "5.R2 Rook waiting move": "5.R2/1",
    "5.R2(2) Rank mate": "5.R2/2",
    "5.F1 Mate": "5.F1",
    "5.F2 Rook waiting move": "5.F2/1",
    "5.F2(2) File mate": "5.F2/2",
    "no rule": "no-rule",
}

ORDINARY = (0, 0, 0, 0, 0)  # quick, remaining, r2, finish, from_b1
WITNESS_LIMIT = 8


def log_factory(path: str):
    handle = open(path, "w", encoding="utf-8", buffering=1)

    def log(msg: str) -> None:
        line = datetime.datetime.now().isoformat(timespec="seconds") + " " + msg
        print(line, flush=True)
        handle.write(line + "\n")

    return log, handle


def uci_of(a: int, b: int) -> str:
    return chess.square_name(a) + chess.square_name(b)


def parse_uci(text: str) -> int:
    return chess.parse_square(text[0:2]) * 64 + chess.parse_square(text[2:4])


def uci_str(code: int) -> str:
    return uci_of(code // 64, code % 64)


def fen_of(wk: int, wr: int, bk: int, white: bool) -> str:
    board = chess.Board(None)
    board.set_piece_at(wk, chess.Piece(chess.KING, chess.WHITE))
    board.set_piece_at(wr, chess.Piece(chess.ROOK, chess.WHITE))
    board.set_piece_at(bk, chess.Piece(chess.KING, chess.BLACK))
    board.turn = chess.WHITE if white else chess.BLACK
    board.castling_rights = 0
    board.ep_square = None
    board.halfmove_clock = 0
    board.fullmove_number = 1
    return board.fen()


def parse_placement(fen: str) -> tuple[int, int, int]:
    ranks = fen.split()[0].split("/")
    wk = wr = bk = -1
    for index, row in enumerate(ranks):
        rank = 7 - index
        file = 0
        for ch in row:
            if ch.isdigit():
                file += int(ch)
                continue
            sq = rank * 8 + file
            if ch == "K":
                wk = sq
            elif ch == "R":
                wr = sq
            elif ch == "k":
                bk = sq
            file += 1
    if min(wk, wr, bk) < 0:
        raise ValueError(f"KRK placement missing in {fen}")
    return wk, wr, bk


def parse_author_memory(text: str) -> tuple[int, int, int, int, int]:
    # Debug of quarter::Play inside measurement::Memory.
    def flag(name: str) -> int:
        token = name + ": "
        at = text.find(token)
        if at < 0:
            raise ValueError(text)
        return 1 if text[at + len(token) :].startswith("true") else 0

    rem_at = text.find("quick_remaining: ")
    if rem_at < 0:
        raise ValueError(text)
    rest = text[rem_at + len("quick_remaining: ") :]
    digits = []
    for ch in rest:
        if ch.isdigit():
            digits.append(ch)
        else:
            break
    return (
        flag("quick_task"),
        int("".join(digits)),
        flag("r2_rook_pending"),
        flag("finish_pending"),
        flag("quick_from_b1"),
    )


def author_memory_dict(mem: tuple[int, int, int, int, int]) -> dict:
    qt, qr, r2, fp, fb = mem
    return {
        "quick_task": bool(qt),
        "quick_remaining": qr,
        "r2_rook_pending": bool(r2),
        "finish_pending": bool(fp),
        "quick_from_b1": bool(fb),
    }


def mkey(memory: Memory) -> tuple:
    return (
        memory.mode,
        memory.phase,
        memory.rule,
        memory.manoeuvre,
        memory.step,
        memory.track,
        bool(memory.three_move),
        memory.invoker,
        bool(memory.phase4),
        memory.rook_lock,
        memory.king_lock,
    )


def memory_dict(memory: Memory) -> dict:
    return {
        "mode": memory.mode,
        "phase": memory.phase,
        "rule": memory.rule,
        "manoeuvre": memory.manoeuvre,
        "step": memory.step,
        "track": memory.track,
        "three_move": bool(memory.three_move),
        "invoker": memory.invoker,
        "phase4": bool(memory.phase4),
        "rook_lock": memory.rook_lock,
        "king_lock": memory.king_lock,
        "show": memory.show(),
    }


def canon_indep(rule: str) -> str:
    return CANON_INDEP.get(rule, rule)


def canon_author(label: str) -> str:
    if label in CANON_AUTHOR:
        return CANON_AUTHOR[label]
    return "unmapped:" + label


def indep_class(memory: Memory) -> str:
    if memory.mode == "manoeuvre" and memory.manoeuvre == "corner":
        who = memory.invoker or "?"
        if memory.step == 2:
            return f"task:corner:{who}:wait"
        if memory.step == 3:
            return f"task:corner:{who}:mate"
        return f"task:corner:{who}:step{memory.step}"
    if memory.mode == "manoeuvre" and memory.manoeuvre == "3.2" and memory.step == 2:
        return "task:r2"
    if memory.mode == "manoeuvre" and memory.manoeuvre == "5.R2" and memory.step == 2:
        return "task:finish:rank"
    if memory.mode == "manoeuvre" and memory.manoeuvre == "5.F2" and memory.step == 2:
        return "task:finish:file"
    if memory.mode == "stop":
        return "stop"
    if memory.mode == "cond23":
        return "phase-driven"
    if memory.mode in ("start", "enter", "resume"):
        return "phase-driven"
    return "other:" + memory.mode


def author_class(mem: tuple[int, int, int, int, int]) -> str:
    qt, qr, r2, fp, fb = mem
    if qt:
        who = "2.1" if fb else "1.1"
        if qr >= 2:
            return f"task:corner:{who}:wait"
        if qr == 1:
            return f"task:corner:{who}:mate"
        return f"task:corner:{who}:exhausted"
    if r2:
        return "task:r2"
    if fp:
        return "task:finish"
    return "phase-driven"


def classes_match(indep: str, author: str) -> bool:
    if indep == author:
        return True
    if indep == "phase-driven" and author == "phase-driven":
        return True
    if author == "task:finish" and indep in ("task:finish:rank", "task:finish:file"):
        return True
    return False


class AuthorGraph:
    def __init__(self) -> None:
        self.build_id = ""
        self.method = ""
        self.mem: list[tuple[int, int, int, int, int]] = []
        self.value: list[int] = []  # -1 if the author left the length unresolved
        self.failed: list[int] = []
        self.root: list[int] = []
        self.squares: list[tuple[int, int, int]] = []
        # uci -> (label, dict black_uci_or_-1 -> target_or_-1)
        self.choices: list[dict[int, tuple[str, dict[int, int]]]] = []
        self.index: dict[tuple, int] = {}
        self.edges = 0

    def add_node(self, fields: list[str]) -> None:
        # node, index, root, failed, value, fen, memory...
        index = int(fields[1])
        if index != len(self.mem):
            raise SystemExit(f"author graph node index {index} != {len(self.mem)}")
        root = int(fields[2])
        failed = int(fields[3])
        value = -1 if fields[4] == "-" else int(fields[4])
        wk, wr, bk = parse_placement(fields[5])
        memory = parse_author_memory(fields[6])
        self.mem.append(memory)
        self.value.append(value)
        self.failed.append(failed)
        self.root.append(root)
        self.squares.append((wk, wr, bk))
        self.choices.append({})
        key = (wk, wr, bk, *memory)
        if key in self.index:
            raise SystemExit(f"duplicate author state {key}")
        self.index[key] = index

    def add_edge(self, fields: list[str]) -> None:
        index = int(fields[1])
        white = parse_uci(fields[3])
        black = -1 if fields[4] == "-" else parse_uci(fields[4])
        target = -1 if fields[5] == "-" else int(fields[5])
        label = fields[6]
        slot = self.choices[index]
        if white not in slot:
            slot[white] = (label, {})
        else:
            prev, _ = slot[white]
            if prev != label:
                slot[white] = (prev + " | " + label, slot[white][1])
        slot[white][1][black] = target
        self.edges += 1


def load_author(path: str, log) -> AuthorGraph:
    graph = AuthorGraph()
    started = time.time()
    with open(path, encoding="utf-8") as handle:
        for line_no, raw in enumerate(handle, 1):
            line = raw.rstrip("\n")
            if not line:
                continue
            fields = line.split("\t")
            kind = fields[0]
            if kind == "source":
                graph.build_id = fields[1]
            elif kind == "method":
                graph.method = fields[1]
            elif kind == "node":
                graph.add_node(fields)
            elif kind == "edge":
                graph.add_edge(fields)
            else:
                raise SystemExit(f"{path}:{line_no}: unknown record {kind}")
            if line_no % 500000 == 0:
                log(f"author graph lines {line_no}")
    log(
        f"author graph nodes {len(graph.mem)} edges {graph.edges} "
        f"roots {sum(graph.root)} in {time.time() - started:.1f}s "
        f"build {graph.build_id} method {graph.method}"
    )
    return graph


class Indep:
    def __init__(self) -> None:
        self.memos: list[Memory] = []
        self.mids: dict[tuple, int] = {}
        self.whites: dict[tuple[int, int, int, int], int] = {}
        self.wsq: list[tuple[int, int, int]] = []
        self.wmid: list[int] = []
        # Per white node: rule or "", gap or None, list of candidates.
        # Candidate: (uci, cont_mid, term or "", replies)
        # reply: (uci, kind, child) kind in ok/rook. child is white id or -1.
        self.cands: list[list[tuple]] = []
        self.rule: list[str] = []
        self.gap: list[tuple | None] = []
        self.quote: list[str] = []
        self.children: list[list[tuple]] = []
        self.board = chess.Board(None)
        self.wk_p = chess.Piece(chess.KING, chess.WHITE)
        self.wr_p = chess.Piece(chess.ROOK, chess.WHITE)
        self.bk_p = chess.Piece(chess.KING, chess.BLACK)
        self.intern(Memory())

    def intern(self, memory: Memory) -> int:
        key = mkey(memory)
        found = self.mids.get(key)
        if found is not None:
            return found
        mid = len(self.memos)
        self.memos.append(memory.copy())
        self.mids[key] = mid
        return mid

    def node(self, wk: int, wr: int, bk: int, mid: int) -> int:
        key = (wk, wr, bk, mid)
        found = self.whites.get(key)
        if found is not None:
            return found
        wid = len(self.wsq)
        self.whites[key] = wid
        self.wsq.append((wk, wr, bk))
        self.wmid.append(mid)
        self.cands.append([])
        self.rule.append("")
        self.gap.append(None)
        self.quote.append("")
        self.children.append([])
        return wid

    def place(self, wk: int, wr: int, bk: int, white: bool) -> None:
        board = self.board
        board.clear_board()
        board.set_piece_at(wk, self.wk_p)
        board.set_piece_at(wr, self.wr_p)
        board.set_piece_at(bk, self.bk_p)
        board.turn = chess.WHITE if white else chess.BLACK
        board.castling_rights = 0
        board.ep_square = None
        board.halfmove_clock = 0
        board.fullmove_number = 1

    def expand(self, log) -> None:
        queue: deque[int] = deque()
        seen: set[int] = set()
        for wk in range(64):
            for wr in range(64):
                if wr == wk:
                    continue
                for bk in range(64):
                    if bk == wk or bk == wr:
                        continue
                    if geometric_legal(wk, wr, bk):
                        wid = self.node(wk, wr, bk, 0)
                        if wid not in seen:
                            seen.add(wid)
                            queue.append(wid)
        log(f"independent starts queued {len(queue)}")
        while queue:
            wid = queue.popleft()
            wk, wr, bk = self.wsq[wid]
            self.place(wk, wr, bk, True)
            decision = select_white(self.board, self.memos[self.wmid[wid]].copy())
            if decision.gap is not None or not decision.candidates:
                gap = decision.gap
                rule = gap.rule if gap is not None else "selector-empty"
                message = gap.message if gap is not None else "selector returned no move"
                quote = gap.quotation if gap is not None else ""
                self.gap[wid] = (rule, message, quote)
                self.rule[wid] = rule
                self.quote[wid] = quote
                self.children[wid].append(("fail", "gap"))
                continue
            rules = {cand.rule for cand in decision.candidates}
            rule = decision.candidates[0].rule if len(rules) == 1 else "MULTI:" + ",".join(sorted(rules))
            self.rule[wid] = rule
            self.quote[wid] = decision.candidates[0].quotation
            stored = []
            outcomes = []
            for cand in decision.candidates:
                code = cand.move.from_square * 64 + cand.move.to_square
                cmid = self.intern(cand.continuation)
                self.board.push(cand.move)
                kind = terminal_kind(self.board)
                if kind is not None:
                    stored.append((code, cmid, kind, []))
                    if kind == "checkmate":
                        outcomes.append(("mate",))
                    else:
                        outcomes.append(("fail", kind))
                    self.board.pop()
                    continue
                replies = []
                reply_outcomes = []
                for move in list(self.board.legal_moves):
                    bcode = move.from_square * 64 + move.to_square
                    self.board.push(move)
                    if len(self.board.pieces(chess.ROOK, chess.WHITE)) != 1:
                        replies.append((bcode, "rook", -1))
                        reply_outcomes.append(("fail", "rook"))
                    else:
                        nwk = self.board.king(chess.WHITE)
                        nwr = next(iter(self.board.pieces(chess.ROOK, chess.WHITE)))
                        nbk = self.board.king(chess.BLACK)
                        resolved = resolve_memory(self.board, self.memos[cmid].copy())
                        child = self.node(nwk, nwr, nbk, self.intern(resolved))
                        replies.append((bcode, "ok", child))
                        reply_outcomes.append(("node", child))
                        if child not in seen:
                            seen.add(child)
                            queue.append(child)
                    self.board.pop()
                stored.append((code, cmid, "", replies))
                outcomes.extend(reply_outcomes)
                self.board.pop()
            self.cands[wid] = stored
            self.children[wid] = outcomes
            if len(seen) % 20000 == 0 and len(seen) != getattr(self, "_mark", -1):
                self._mark = len(seen)
                log(f"independent nodes reached {len(seen)} queue {len(queue)}")
        log(f"independent white nodes {len(self.wsq)} memories {len(self.memos)}")

    def solve(self) -> list[int | None]:
        values: list[int | None] = [None] * len(self.wsq)
        state = [0] * len(self.wsq)  # 0 unseen, 1 visiting, 2 done
        sys.setrecursionlimit(100000)

        def dfs(wid: int) -> int | None:
            if state[wid] == 2:
                return values[wid]
            if state[wid] == 1:
                return None
            state[wid] = 1
            best = 0
            ok = True
            outs = self.children[wid]
            if not outs:
                ok = False
            for item in outs:
                if item[0] == "fail":
                    ok = False
                elif item[0] == "mate":
                    best = max(best, 1)
                else:
                    sub = dfs(item[1])
                    if sub is None:
                        ok = False
                    else:
                        best = max(best, sub + 1)
            state[wid] = 2
            values[wid] = best if ok else None
            return values[wid]

        for wid in range(len(self.wsq)):
            dfs(wid)
        return values


def squares_of_reply(wk: int, wr: int, bk: int, white_uci: int, black_uci: int) -> tuple[int, int, int]:
    src, dst = white_uci // 64, white_uci % 64
    if src == wk:
        wk = dst
    else:
        wr = dst
    bsrc, bdst = black_uci // 64, black_uci % 64
    if bsrc != bk:
        raise ValueError("black reply does not start at the black king")
    return wk, wr, bdst


class Reporter:
    def __init__(self, jsonl, full_jsonl) -> None:
        self.jsonl = jsonl
        self.full = full_jsonl
        self.counts = defaultdict(int)
        self.witnesses = defaultdict(list)
        self.unknown_author_labels = defaultdict(int)
        self.rule_pairs = defaultdict(int)
        self.agreements = []
        self.phase4_paired = 0
        self.lock_detail = 0

    def add(self, record: dict, mismatch_kinds: list[str]) -> None:
        self.counts["paired_records"] += 1
        if record["side"] == "w":
            self.counts["paired_white"] += 1
        else:
            self.counts["paired_black"] += 1
        if record.get("matched"):
            self.counts["matched_records"] += 1
            if len(self.agreements) < 6 and record["side"] == "w":
                self.agreements.append(
                    {
                        "fen": record["fen"],
                        "side": record["side"],
                        "indep_memory": record["indep_memory"].get("show"),
                        "author_memory": record["author_memory"],
                        "indep_candidates": record.get("indep_candidates"),
                        "author_candidates": record.get("author_candidates"),
                        "indep_rules": record.get("indep_rules"),
                        "author_rules": record.get("author_rules"),
                    }
                )
        else:
            self.counts["mismatched_records"] += 1
            line = json.dumps(record, separators=(",", ":"), ensure_ascii=True)
            self.jsonl.write(line + "\n")
        if self.full is not None:
            self.full.write(json.dumps(record, separators=(",", ":"), ensure_ascii=True) + "\n")
        seen_kind = set()
        for kind in mismatch_kinds:
            if kind in seen_kind:
                continue
            seen_kind.add(kind)
            self.counts[kind] += 1
            bucket = self.witnesses[kind]
            if len(bucket) < WITNESS_LIMIT:
                bucket.append(
                    {
                        "fen": record["fen"],
                        "side": record["side"],
                        "line": record.get("line", []),
                        "indep_memory": record["indep_memory"],
                        "author_memory": record["author_memory"],
                        "detail": record.get("detail"),
                    }
                )


def line_from(parents: list, index: int) -> list[str]:
    """parents[i] = (previous, uci_str or "")."""
    out = []
    seen = set()
    while index >= 0 and index not in seen:
        seen.add(index)
        prev, uci = parents[index]
        if uci:
            out.append(uci)
        index = prev
    out.reverse()
    return out


def compare(author: AuthorGraph, indep: Indep, values: list[int | None], log, jsonl_path: str, full_path: str | None) -> dict:
    jsonl = open(jsonl_path, "w", encoding="utf-8")
    full = open(full_path, "w", encoding="utf-8") if full_path else None
    rep = Reporter(jsonl, full)
    # Paired white identity: (indep wid, author node or -1)
    pair_index: dict[tuple[int, int], int] = {}
    parents: list[tuple[int, str]] = []
    author_visited = [0] * len(author.mem)
    indep_paired = [0] * len(indep.wsq)
    black_seen: set[tuple] = set()

    starts = []
    missing_author_starts = 0
    for wid, (wk, wr, bk) in enumerate(indep.wsq):
        if indep.wmid[wid] != 0:
            continue
        if not geometric_legal(wk, wr, bk):
            continue
        # Only original starts use the initial memory. Later nodes can also
        # return to memory 0; those are not starts. Starts are queued below
        # from the geometric enumeration, not from every memory-0 node.
    start_ids = []
    for wk in range(64):
        for wr in range(64):
            if wr == wk:
                continue
            for bk in range(64):
                if bk == wk or bk == wr or not geometric_legal(wk, wr, bk):
                    continue
                wid = indep.whites[(wk, wr, bk, 0)]
                anode = author.index.get((wk, wr, bk, *ORDINARY))
                start_ids.append((wid, anode if anode is not None else -1))
                if anode is None:
                    missing_author_starts += 1
    log(f"paired starts {len(start_ids)} missing author starts {missing_author_starts}")

    queue: deque[tuple[int, int]] = deque()
    for wid, anode in start_ids:
        key = (wid, anode)
        if key not in pair_index:
            pair_index[key] = len(parents)
            parents.append((-1, ""))
            queue.append(key)

    def remember_witness_line(record: dict, pair_id: int) -> None:
        record["line"] = line_from(parents, pair_id)

    processed = 0
    while queue:
        wid, anode = queue.popleft()
        pair_id = pair_index[(wid, anode)]
        processed += 1
        if processed % 20000 == 0:
            log(f"paired white {processed} queue {len(queue)} black {len(black_seen)}")
        wk, wr, bk = indep.wsq[wid]
        indep_paired[wid] = 1
        if anode >= 0:
            author_visited[anode] = 1
        memory = indep.memos[indep.wmid[wid]]
        amem = author.mem[anode] if anode >= 0 else None
        indep_moves = {}
        for code, cmid, term, replies in indep.cands[wid]:
            indep_moves[code] = (cmid, term, replies)
        author_moves = author.choices[anode] if anode >= 0 else {}
        indep_set = sorted(uci_str(code) for code in indep_moves)
        author_set = sorted(uci_str(code) for code in author_moves)
        irule = indep.rule[wid]
        indep_rules = {uci_str(code): irule for code in indep_moves}
        author_rules = {uci_str(code): author_moves[code][0] for code in author_moves}
        for label in author_rules.values():
            if label not in CANON_AUTHOR and " | " not in label:
                rep.unknown_author_labels[label] += 1
        union = sorted(set(indep_set) | set(author_set))
        successors = []
        kinds = []
        cand_mismatch = indep_set != author_set
        if cand_mismatch:
            kinds.append("candidate_set_mismatch")
        rule_bad = False
        compared_rules = 0
        for text in union:
            code = parse_uci(text)
            left = canon_indep(indep_rules[text]) if text in indep_rules else None
            right_label = author_rules.get(text)
            right = canon_author(right_label) if right_label else None
            if left is not None and right is not None:
                compared_rules += 1
                rep.rule_pairs[(left, right)] += 1
                if left != right:
                    rule_bad = True
        if rule_bad:
            kinds.append("rule_mismatch")
        if indep.gap[wid] is not None and not author_moves:
            kinds.append("both_empty_decision")
            # The author graph omits the label when the move list is empty.
            if "author_empty_label_unreported" not in kinds:
                kinds.append("author_empty_label_unreported")
        rep.counts["white_candidate_sets_compared"] += 1
        rep.counts["rules_compared_on_shared_moves"] += compared_rules

        state_match = True
        if amem is None:
            state_match = False
            kinds.append("missing_author_state")
        elif not classes_match(indep_class(memory), author_class(amem)):
            state_match = False
            kinds.append("state_memory_mismatch")

        if memory.phase4:
            rep.phase4_paired += 1
            rep.lock_detail += 1

        for text in union:
            code = parse_uci(text)
            in_i = text in indep_rules
            in_a = text in author_rules
            idep_mem = None
            a_mem = None
            a_tuple = None
            memory_match = None
            indep_term = ""
            replies: list = []
            cmid = -1
            reply_map: dict[int, int] = {}
            if in_i:
                cmid, indep_term, replies = indep_moves[code]
                idep_mem = memory_dict(indep.memos[cmid])
            if in_a:
                _label, reply_map = author_moves[code]
                targets = [tgt for tgt in reply_map.values() if tgt >= 0]
                if targets:
                    first = author.mem[targets[0]]
                    if any(author.mem[tgt] != first for tgt in targets):
                        kinds.append("author_reply_memory_split")
                    a_tuple = first
                    a_mem = author_memory_dict(first)
            author_reply_set = sorted(uci_str(bcode) for bcode in reply_map if bcode >= 0)
            indep_reply_set = sorted(uci_str(bcode) for bcode, _kind, _child in replies)
            # A checkmate, stalemate or other ended position has no black state.
            # Compare the empty reply list with the author's edge list here.
            if in_i and in_a and indep_term:
                rep.counts["terminal_white_moves_compared"] += 1
                rep.counts["black_reply_sets_compared"] += 1
                if author_reply_set:
                    kinds.append("black_reply_mismatch")
                successors.append(
                    {
                        "uci": text,
                        "in_independent": True,
                        "in_author": True,
                        "terminal": indep_term,
                        "indep_memory": idep_mem,
                        "author_memory": a_mem,
                        "memory_match": None,
                        "indep_replies": indep_reply_set,
                        "author_replies": author_reply_set,
                    }
                )
                continue
            if in_i and in_a and a_tuple is not None:
                rep.counts["white_continuation_pairs_compared"] += 1
                memory_match = classes_match(indep_class(indep.memos[cmid]), author_class(a_tuple))
                if not memory_match:
                    kinds.append("successor_memory_mismatch")
            successors.append(
                {
                    "uci": text,
                    "in_independent": in_i,
                    "in_author": in_a,
                    "terminal": indep_term or None,
                    "indep_memory": idep_mem,
                    "author_memory": a_mem,
                    "memory_match": memory_match,
                }
            )
            if not (in_i and in_a):
                continue
            # Black is to move. One record per (squares, continuation, author Play).
            src, dst = code // 64, code % 64
            nwk, nwr = (dst, wr) if src == wk else (wk, dst)
            bstate = (nwk, nwr, bk, cmid, a_tuple)
            if bstate in black_seen:
                continue
            black_seen.add(bstate)
            bparents_index = len(parents)
            parents.append((pair_id, text))
            breplies_out = []
            bkinds = []
            if indep_reply_set != author_reply_set:
                bkinds.append("black_reply_mismatch")
            rep.counts["black_reply_sets_compared"] += 1
            both_replies = sorted(set(indep_reply_set) | set(author_reply_set))
            indep_by = {uci_str(bcode): (kind, child) for bcode, kind, child in replies}
            for breply in both_replies:
                bcode = parse_uci(breply)
                ikind, ichild = indep_by.get(breply, (None, -1))
                present_a = bcode in reply_map
                atarget = reply_map.get(bcode, -1)
                succ_indep = None
                succ_author = None
                smatch = None
                if ikind == "ok" and present_a and atarget >= 0:
                    succ_indep = memory_dict(indep.memos[indep.wmid[ichild]])
                    succ_author = author_memory_dict(author.mem[atarget])
                    smatch = classes_match(
                        indep_class(indep.memos[indep.wmid[ichild]]),
                        author_class(author.mem[atarget]),
                    )
                    rep.counts["successor_memories_compared"] += 1
                    if not smatch:
                        bkinds.append("successor_memory_mismatch")
                    child_key = (ichild, atarget)
                    if child_key not in pair_index:
                        pair_index[child_key] = len(parents)
                        parents.append((bparents_index, breply))
                        queue.append(child_key)
                elif ikind == "rook" and present_a and atarget < 0:
                    smatch = True
                    rep.counts["rook_capture_replies_compared"] += 1
                else:
                    smatch = False
                    if ikind == "ok" or (present_a and atarget >= 0):
                        bkinds.append("successor_memory_mismatch")
                breplies_out.append(
                    {
                        "uci": breply,
                        "indep_memory": succ_indep,
                        "author_memory": succ_author,
                        "memory_match": smatch,
                        "independent_reply": ikind,
                        "author_target": atarget if present_a else None,
                    }
                )
            brecord = {
                "fen": fen_of(nwk, nwr, bk, False),
                "side": "b",
                "indep_memory": memory_dict(indep.memos[cmid]),
                "author_memory": a_mem,
                "indep_replies": indep_reply_set,
                "author_replies": author_reply_set,
                "successors": breplies_out,
                "matched": not bkinds,
                "detail": {
                    "kinds": sorted(set(bkinds)),
                    "white_move": text,
                    "indep_rule": irule,
                    "author_rule": author_rules.get(text),
                },
            }
            remember_witness_line(brecord, bparents_index)
            rep.add(brecord, bkinds)

        matched = not any(
            k in kinds
            for k in (
                "candidate_set_mismatch",
                "rule_mismatch",
                "missing_author_state",
                "state_memory_mismatch",
                "successor_memory_mismatch",
                "author_reply_memory_split",
                "black_reply_mismatch",
            )
        )
        # both_empty_decision still has an unreported author label. Keep the
        # record unmatched so an empty decision is not called equivalent.
        if "both_empty_decision" in kinds or "author_empty_label_unreported" in kinds:
            matched = False
        record = {
            "fen": fen_of(wk, wr, bk, True),
            "side": "w",
            "indep_memory": memory_dict(memory),
            "author_memory": author_memory_dict(amem) if amem is not None else None,
            "indep_candidates": indep_set,
            "author_candidates": author_set,
            "indep_rules": indep_rules,
            "author_rules": author_rules,
            "successors": successors,
            "matched": matched,
            "detail": {
                "kinds": kinds,
                "indep_canon": canon_indep(irule) if irule else None,
                "indep_gap": indep.gap[wid],
                "state_memory_match": state_match,
                "indep_class": indep_class(memory),
                "author_class": author_class(amem) if amem is not None else None,
                "author_node": anode,
                "author_value": author.value[anode] if anode >= 0 else None,
                "indep_value": values[wid],
            },
        }
        remember_witness_line(record, pair_id)
        rep.add(record, [k for k in kinds if k != "both_empty_decision"])

    # Lengths. A start is an independent white node with memory 0 that is a
    # geometric legal start. Author length is the root value.
    l_equal = 0
    l_differ = 0
    l_only_indep = 0
    l_only_author = 0
    l_both_undefined = 0
    l_witness = []
    indep_defined = 0
    author_defined = 0
    indep_sum = 0
    author_sum = 0
    indep_max = 0
    author_max = 0
    for wid, anode in start_ids:
        iv = values[wid]
        av = author.value[anode] if anode >= 0 else None
        if av is not None and av < 0:
            av = None
        if iv is not None:
            indep_defined += 1
            indep_sum += iv
            indep_max = max(indep_max, iv)
        if av is not None:
            author_defined += 1
            author_sum += av
            author_max = max(author_max, av)
        if iv is not None and av is not None and iv == av:
            l_equal += 1
        elif iv is not None and av is not None:
            l_differ += 1
            if len(l_witness) < WITNESS_LIMIT:
                wk, wr, bk = indep.wsq[wid]
                l_witness.append({"fen": fen_of(wk, wr, bk, True), "independent_L": iv, "author_L": av})
        elif iv is not None:
            l_only_indep += 1
            if len(l_witness) < WITNESS_LIMIT:
                wk, wr, bk = indep.wsq[wid]
                l_witness.append({"fen": fen_of(wk, wr, bk, True), "independent_L": iv, "author_L": None})
        elif av is not None:
            l_only_author += 1
        else:
            l_both_undefined += 1

    author_unpaired = sum(1 for bit in author_visited if not bit)
    indep_unpaired = sum(1 for bit in indep_paired if not bit)
    jsonl.close()
    if full:
        full.close()

    top_pairs = sorted(rep.rule_pairs.items(), key=lambda item: -item[1])[:40]
    summary = {
        "starts": len(start_ids),
        "missing_author_starts": missing_author_starts,
        "paired_states": rep.counts["paired_records"],
        "paired_white_states": rep.counts["paired_white"],
        "paired_black_states": rep.counts["paired_black"],
        "matched_records": rep.counts["matched_records"],
        "mismatched_records": rep.counts["mismatched_records"],
        "white_candidate_sets_compared": rep.counts["white_candidate_sets_compared"],
        "black_reply_sets_compared": rep.counts["black_reply_sets_compared"],
        "successor_memories_compared": rep.counts["successor_memories_compared"],
        "white_continuation_pairs_compared": rep.counts["white_continuation_pairs_compared"],
        "terminal_white_moves_compared": rep.counts["terminal_white_moves_compared"],
        "rook_capture_replies_compared": rep.counts["rook_capture_replies_compared"],
        "rules_compared_on_shared_moves": rep.counts["rules_compared_on_shared_moves"],
        "mismatches": {
            "candidate_set": rep.counts["candidate_set_mismatch"],
            "rule_priority": rep.counts["rule_mismatch"],
            "black_replies": rep.counts["black_reply_mismatch"],
            "successor_memory": rep.counts["successor_memory_mismatch"],
            "state_memory": rep.counts["state_memory_mismatch"],
            "missing_author_state": rep.counts["missing_author_state"],
            "author_reply_memory_split": rep.counts["author_reply_memory_split"],
            "author_empty_label_unreported": rep.counts["author_empty_label_unreported"],
        },
        "author_nodes": len(author.mem),
        "author_nodes_not_paired": author_unpaired,
        "author_roots": int(sum(author.root)),
        "author_edges": author.edges,
        "independent_white_nodes": len(indep.wsq),
        "independent_white_nodes_not_paired": indep_unpaired,
        "independent_memories": len(indep.memos),
        "phase4_paired_white_states": rep.phase4_paired,
        "lengths": {
            "starts": len(start_ids),
            "equal": l_equal,
            "differ": l_differ,
            "only_independent_defined": l_only_indep,
            "only_author_defined": l_only_author,
            "both_undefined": l_both_undefined,
            "independent_defined": indep_defined,
            "author_defined": author_defined,
            "independent_sum_L": indep_sum,
            "author_sum_L": author_sum,
            "independent_max_L": indep_max if indep_defined else None,
            "author_max_L": author_max if author_defined else None,
            "independent_mean_L_over_defined": (indep_sum / indep_defined) if indep_defined else None,
            "author_mean_L_over_defined": (author_sum / author_defined) if author_defined else None,
            "independent_all_start_defined": indep_defined == len(start_ids),
            "author_all_start_defined": author_defined == len(start_ids) and missing_author_starts == 0,
            "witnesses": l_witness,
        },
        "rule_pair_counts_top": [
            {"independent": a, "author": b, "shared_moves": n} for (a, b), n in top_pairs
        ],
        "unknown_author_labels": dict(rep.unknown_author_labels),
        "witnesses": {key: value for key, value in rep.witnesses.items()},
        "agreement_examples": rep.agreements[:4],
        "author_build_id": author.build_id,
        "author_method": author.method,
    }
    log(
        f"compare done paired {summary['paired_states']} "
        f"mismatch records {summary['mismatched_records']} "
        f"candidate {summary['mismatches']['candidate_set']} "
        f"rule {summary['mismatches']['rule_priority']} "
        f"reply {summary['mismatches']['black_replies']} "
        f"memory {summary['mismatches']['successor_memory']} "
        f"L equal {l_equal} differ {l_differ}"
    )
    return summary


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--author-graph", required=True)
    parser.add_argument("--jsonl", required=True)
    parser.add_argument("--summary", required=True)
    parser.add_argument("--log", required=True)
    parser.add_argument("--full-jsonl", default="")
    parser.add_argument("--harness-sha256", default="")
    parser.add_argument("--command", default="")
    args = parser.parse_args(argv)
    log, handle = log_factory(args.log)
    started = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    log(f"compare start {started}")
    t0 = time.time()
    author = load_author(args.author_graph, log)
    indep = Indep()
    log("expand independent selector")
    indep.expand(log)
    log("solve independent lengths")
    values = indep.solve()
    log(f"solve done in {time.time() - t0:.1f}s")
    summary = compare(
        author,
        indep,
        values,
        log,
        args.jsonl,
        args.full_jsonl or None,
    )
    summary["harness_sha256"] = args.harness_sha256
    summary["command"] = args.command
    summary["started"] = started
    summary["finished"] = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    summary["elapsed_seconds"] = round(time.time() - t0, 3)
    summary["jsonl"] = args.jsonl
    summary["full_jsonl"] = args.full_jsonl or None
    summary["jsonl_scope"] = (
        "every paired state"
        if args.full_jsonl
        else "mismatching paired states only; regenerate the full file with --full-jsonl"
    )
    complete = (
        summary["starts"] > 0
        and summary["missing_author_starts"] == 0
        and summary["author_nodes_not_paired"] == 0
        and summary["independent_white_nodes_not_paired"] == 0
        and all(value == 0 for value in summary["mismatches"].values())
        and summary["lengths"]["differ"] == 0
        and summary["lengths"]["only_independent_defined"] == 0
        and summary["lengths"]["only_author_defined"] == 0
        and summary["lengths"]["both_undefined"] == 0
        and summary["lengths"]["independent_all_start_defined"]
        and summary["lengths"]["author_all_start_defined"]
    )
    # Empty author labels are a missing compared item even when both sides
    # have no move. They already force mismatches.author_empty_label_unreported.
    summary["complete_equivalence"] = complete
    summary["equivalence_scope"] = (
        "every legal start, every paired white state and black state reached "
        "when both sides play the same white move and the same black reply, "
        "candidate sets, canonical rules, black replies, successor control-class "
        "memories, and per-start L(s)"
    )
    with open(args.summary, "w", encoding="utf-8") as handle_out:
        json.dump(summary, handle_out, indent=2)
        handle_out.write("\n")
    log(f"wrote {args.summary} complete_equivalence {complete}")
    handle.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
