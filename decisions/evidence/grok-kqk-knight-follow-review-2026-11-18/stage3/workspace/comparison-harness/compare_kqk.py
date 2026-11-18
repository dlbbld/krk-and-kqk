#!/usr/bin/env python3
"""Pair the frozen Python selector with the author knight-follow policy.

Python moves come from kqk_knight_follow.select. Author moves come from
author-policy.txt, dumped by calling the author Play API. Neither selector is
modified.

  python3 compare_kqk.py dev [N]
  python3 compare_kqk.py full
"""

from __future__ import annotations

import hashlib
import json
import sys
import time
from collections import Counter, deque
from pathlib import Path

import chess

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import kqk_knight_follow as method  # noqa: E402
from measure_kqk import board_of, enumerate_starts_geometry, pack, unpack  # noqa: E402

HERE = Path(__file__).resolve().parent
POLICY = HERE / "author-policy.txt"
STATES = ROOT / "comparison-states.jsonl"
SUMMARY = ROOT / "comparison-summary.json"
HASH_FILE = ROOT / "comparison-harness.sha256"

CLASS_PY = {
    "enter_phase:1": "build",
    "at_rule:1.1": "build",
    "at_rule:1.2": "build",
    "at_rule:1.3": "build",
    "after_1_2": "build",
    "enter_phase:2": "shrink",
    "at_rule:2.1": "shrink",
    "enter_phase:3": "reach",
    "at_rule:3.1": "reach",
    "at_rule:3.2": "reach",
    "at_rule:3.3": "reach",
    "at_rule:3.4": "reach",
    "at_rule:3.5": "reach",
    "at_rule:3.6": "reach",
    "enter_phase:4": "mate",
    "at_rule:4.1": "mate",
    "at_rule:4.2": "mate",
}
CLASS_RS = {
    "BuildCage": "build",
    "ShrinkCage": "shrink",
    "ReachFinalCage": "reach",
    "Mate": "mate",
}


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    digest.update(path.read_bytes())
    return digest.hexdigest()


def mem_key(memory: method.Memory) -> str:
    if memory.kind == "enter_phase":
        return f"enter_phase:{memory.phase}"
    if memory.kind == "at_rule":
        return f"at_rule:{memory.rule}"
    if memory.kind == "after_1_2":
        return "after_1_2"
    if memory.kind == "finished":
        return "finished"
    return f"unspecified:{memory.detail}"


def parse_mem(spec: str) -> method.Memory:
    if spec.startswith("enter_phase:"):
        return method.Memory.enter_phase(int(spec.split(":")[1]))
    if spec.startswith("at_rule:"):
        return method.Memory.at_rule(spec.split(":", 1)[1])
    if spec == "after_1_2":
        return method.Memory.after_1_2()
    if spec == "finished":
        return method.Memory.finished()
    if spec.startswith("unspecified:"):
        return method.Memory.unspecified(spec.split(":", 1)[1])
    raise ValueError(spec)


def placement_fen(squares: int, white: bool) -> str:
    wk, wq, bk = unpack(squares)
    ranks = []
    for rank in range(7, -1, -1):
        empty = 0
        row = []
        for file in range(8):
            sq = rank * 8 + file
            if sq == wk:
                piece = "K"
            elif sq == wq:
                piece = "Q"
            elif sq == bk:
                piece = "k"
            else:
                piece = ""
            if not piece:
                empty += 1
                continue
            if empty:
                row.append(str(empty))
                empty = 0
            row.append(piece)
        if empty:
            row.append(str(empty))
        ranks.append("".join(row))
    side = "w" if white else "b"
    return f"{'/'.join(ranks)} {side} - - 0 1"


def uci_of(fr: int, to: int) -> str:
    return chess.square_name(fr) + chess.square_name(to)


def load_policy(path: Path):
    initial = {}
    white = {}
    black = {}
    build = None
    wtm = btm = None
    current = None
    with path.open() as handle:
        for line in handle:
            parts = line.split()
            tag = parts[0]
            if tag == "BUILD":
                build = parts[1]
            elif tag == "I":
                initial[int(parts[1])] = parts[2]
            elif tag == "W":
                current = []
                white[(int(parts[1]), parts[2])] = current
            elif tag == "M":
                current.append((parts[3], int(parts[1]), int(parts[2]), parts[4]))
            elif tag == "B":
                current = []
                black[int(parts[1])] = current
            elif tag == "R":
                current.append((int(parts[1]), parts[2] == "1"))
            elif tag == "END":
                wtm = int(parts[1])
                btm = int(parts[2])
    if build is None or wtm is None:
        raise SystemExit(f"incomplete policy dump {path}")
    return build, initial, white, black, wtm, btm


def solve(graph: dict, roots: list):
    """Longest universally mating line. None when any own branch fails to mate."""
    memo = {}
    best = {}
    started = set()
    for root in roots:
        stack = [root]
        while stack:
            key = stack[-1]
            if key in memo:
                stack.pop()
                continue
            edges = graph.get(key)
            if edges is None:
                memo[key] = None
                stack.pop()
                continue
            if key not in started:
                started.add(key)
                pushed = False
                for edge in edges:
                    if edge[0] != "cont":
                        continue
                    for _reply, child in edge[2]:
                        if child in started and child not in memo:
                            memo[child] = None
                        elif child not in memo and child not in started:
                            stack.append(child)
                            pushed = True
                if pushed:
                    continue
            ok = bool(edges)
            longest = 0
            choice = None
            for edge in edges:
                if edge[0] == "mate":
                    if longest < 1:
                        longest = 1
                        choice = (edge[1], None, None)
                    continue
                if edge[0] != "cont":
                    ok = False
                    break
                local = -1
                local_reply = None
                local_child = None
                for reply, child in edge[2]:
                    val = memo.get(child)
                    if val is None:
                        ok = False
                        break
                    if val > local:
                        local = val
                        local_reply = reply
                        local_child = child
                if not ok:
                    break
                if 1 + local > longest:
                    longest = 1 + local
                    choice = (edge[1], local_reply, local_child)
            memo[key] = longest if ok else None
            if ok:
                best[key] = choice
            stack.pop()
    return memo, best


def replay(best: dict, root):
    moves = []
    key = root
    seen = set()
    while key in best and key not in seen and len(moves) < 160:
        seen.add(key)
        uci, reply, child = best[key]
        moves.append(uci)
        if reply is None or child is None:
            break
        moves.append(reply)
        key = child
    return moves


def witness(parent: dict, squares: int, py_mem: str, rs_phase: str) -> str:
    key = (squares, py_mem, rs_phase, "w")
    steps = []
    seen = set()
    while key in parent and parent[key] is not None and key not in seen and len(steps) < 80:
        seen.add(key)
        prev, white_uci, black_uci = parent[key]
        steps.append(f"{white_uci} {black_uci}")
        key = prev
    steps.reverse()
    return " ".join(steps)


def main(argv: list[str]) -> int:
    mode = argv[1] if len(argv) > 1 else "dev"
    limit = None
    if mode == "dev":
        limit = int(argv[2]) if len(argv) > 2 else 20
    elif mode != "full":
        print("usage: compare_kqk.py dev [N] | full", file=sys.stderr)
        return 2
    py_hash = sha256_file(Path(__file__).resolve())
    rs_hash = sha256_file(HERE / "src" / "main.rs")
    if mode == "full":
        recorded = HASH_FILE.read_text().split()
        expect = {recorded[i + 1]: recorded[i] for i in range(0, len(recorded), 2)}
        if expect.get("compare_kqk.py") != py_hash or expect.get("main.rs") != rs_hash:
            print("harness hash mismatch", file=sys.stderr)
            return 3
    started = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    build, initial, author_w, author_b, wtm, btm = load_policy(POLICY)
    print(f"author build {build} dumped wtm {wtm} btm {btm}", flush=True)
    starts = enumerate_starts_geometry()
    if len(starts) != 144508 or wtm != 144508:
        print(f"start count geometry {len(starts)} author {wtm}", file=sys.stderr)
        return 4
    if limit is not None:
        starts = starts[:limit]
        print(f"DEV limit {limit}; not a complete-equivalence result", flush=True)

    py_cache = {}

    def python_moves(squares: int, memory: str):
        hit = py_cache.get((squares, memory))
        if hit is not None:
            return hit
        if memory == "absent":
            stored = ("absent", ())
        else:
            selection = method.select(board_of(squares), parse_mem(memory))
            if isinstance(selection, method.Gap):
                stored = ("gap", selection.rule, selection.message)
            else:
                stored = (
                    "ok",
                    tuple(
                        sorted(
                            (
                                cand.rule,
                                cand.move.from_square,
                                cand.move.to_square,
                                mem_key(cand.continuation),
                            )
                            for cand in selection.candidates
                        )
                    ),
                )
        py_cache[(squares, memory)] = stored
        return stored

    py_graph = {}
    rs_graph = {}
    parent = {}
    match_of = {}
    examples = []
    seen_sigs = set()
    sig_counts = Counter()
    links = []
    illegal_author = 0
    white_compared = 0
    white_mismatch = 0
    rule_only = 0
    move_only = 0
    both_empty = 0
    black_compared = 0
    black_mismatch = 0
    one_sided_states = 0
    memory_class_differs = 0
    paired_white = 0
    black_seen = set()

    out = STATES.open("w")

    def emit(record: dict) -> None:
        out.write(json.dumps(record, separators=(",", ":")) + "\n")

    queue = deque()
    queued = set()
    for squares in starts:
        key = (squares, "enter_phase:1", initial[squares], "w")
        queue.append(key)
        queued.add(key)
        parent[key] = None
    expanded = set()

    while queue:
        key = queue.popleft()
        if key in expanded:
            continue
        expanded.add(key)
        squares, py_mem, rs_phase, _side = key
        both = py_mem != "absent" and rs_phase != "absent"
        if not both:
            one_sided_states += 1
        py = python_moves(squares, py_mem)
        rs = ("ok", tuple(sorted(author_w[(squares, rs_phase)]))) if rs_phase != "absent" else ("absent", ())
        if rs_phase != "absent" and (squares, rs_phase) not in author_w:
            raise SystemExit(f"missing author policy {squares} {rs_phase}")
        py_rows = py[1] if py[0] == "ok" else ()
        rs_rows = rs[1] if rs[0] == "ok" else ()
        py_set = tuple((rule, fr, to) for rule, fr, to, _nxt in py_rows)
        rs_set = tuple((rule, fr, to) for rule, fr, to, _nxt in rs_rows)
        py_by = {(fr, to): (rule, nxt) for rule, fr, to, nxt in py_rows}
        rs_by = {(fr, to): (rule, nxt) for rule, fr, to, nxt in rs_rows}
        matched = both and py_set == rs_set
        kinds = []
        if both:
            white_compared += 1
            paired_white += 1
            match_of[key] = matched
            if not py_set and not rs_set:
                both_empty += 1
            if not matched:
                white_mismatch += 1
                kinds.append("white_candidate_set")
                py_ucis = tuple(sorted(uci_of(fr, to) for _r, fr, to in py_set))
                rs_ucis = tuple(sorted(uci_of(fr, to) for _r, fr, to in rs_set))
                if py_ucis == rs_ucis:
                    kinds.append("rule_only")
                    rule_only += 1
                else:
                    kinds.append("move_set")
                    move_only += 1
                sig = (
                    tuple(sorted({row[0] for row in py_set})) or ("—",),
                    tuple(sorted({row[0] for row in rs_set})) or ("—",),
                )
                sig_counts[sig] += 1
                if sig not in seen_sigs and len(examples) < 40:
                    seen_sigs.add(sig)
                    examples.append(
                        {
                            "fen": placement_fen(squares, True),
                            "py_memory": py_mem,
                            "rs_memory": rs_phase,
                            "py_gap": None if py[0] != "gap" else {"rule": py[1], "message": py[2]},
                            "py_candidates": [
                                [rule, uci_of(fr, to), nxt] for rule, fr, to, nxt in py_rows
                            ],
                            "rs_candidates": [
                                [rule, uci_of(fr, to), nxt] for rule, fr, to, nxt in rs_rows
                            ],
                            "kinds": kinds,
                            "squares": squares,
                        }
                    )
            py_class = CLASS_PY.get(py_mem, py_mem)
            rs_class = CLASS_RS.get(rs_phase, rs_phase)
            if matched and py_class != rs_class:
                memory_class_differs += 1
        else:
            py_class = CLASS_PY.get(py_mem, py_mem)
            rs_class = CLASS_RS.get(rs_phase, rs_phase)

        successors = []
        py_edges = []
        rs_edges = []
        board = board_of(squares)
        legal_white = {(move.from_square, move.to_square): move for move in board.legal_moves}
        for fr, to in sorted(set(py_by) | set(rs_by)):
            py_part = py_by.get((fr, to))
            rs_part = rs_by.get((fr, to))
            uci = uci_of(fr, to)
            move = legal_white.get((fr, to))
            if move is None:
                illegal_author += 1
                successors.append({"uci": uci, "terminal": "illegal"})
                if py_part is not None:
                    py_edges.append(("bad", uci, "illegal"))
                if rs_part is not None:
                    rs_edges.append(("bad", uci, "illegal"))
                continue
            board.push(move)
            if board.is_checkmate():
                terminal = "checkmate"
            elif board.is_stalemate():
                terminal = "stalemate"
            elif board.is_insufficient_material():
                terminal = "insufficient_material"
            else:
                terminal = None
            py_next = "absent" if py_part is None else py_part[1]
            rs_next = "absent" if rs_part is None else rs_part[1]
            if terminal is not None:
                successors.append(
                    {
                        "uci": uci,
                        "py_rule": None if py_part is None else py_part[0],
                        "rs_rule": None if rs_part is None else rs_part[0],
                        "py_next": py_next,
                        "rs_next": rs_next,
                        "terminal": terminal,
                    }
                )
                edge = ("mate", uci) if terminal == "checkmate" else ("bad", uci, terminal)
                if py_part is not None:
                    py_edges.append(edge)
                if rs_part is not None:
                    rs_edges.append(edge)
                board.pop()
                continue
            wk = board.king(chess.WHITE)
            wq = next(iter(board.pieces(chess.QUEEN, chess.WHITE)))
            bk = board.king(chess.BLACK)
            bpack = pack(wk, wq, bk)
            author_replies = author_b[bpack]
            py_reply_rows = []
            capture = False
            children = []
            reply_records = []
            for black_move in list(board.legal_moves):
                board.push(black_move)
                queens = board.pieces(chess.QUEEN, chess.WHITE)
                is_cap = len(queens) != 1
                py_reply_rows.append((black_move.to_square, is_cap, black_move.uci()))
                if is_cap:
                    capture = True
                    reply_records.append({"uci": black_move.uci(), "capture": True})
                else:
                    child_pack = pack(
                        board.king(chess.WHITE),
                        next(iter(queens)),
                        board.king(chess.BLACK),
                    )
                    child = (child_pack, py_next, rs_next, "w")
                    if child not in queued:
                        queued.add(child)
                        parent[child] = (key, uci, black_move.uci())
                        queue.append(child)
                    children.append((black_move.uci(), child))
                    reply_records.append(
                        {
                            "uci": black_move.uci(),
                            "capture": False,
                            "fen": placement_fen(child_pack, True),
                            "py_memory": py_next,
                            "rs_memory": rs_next,
                        }
                    )
                board.pop()
            py_reply_set = tuple(sorted((sq, cap) for sq, cap, _uci in py_reply_rows))
            rs_reply_set = tuple(sorted(author_replies))
            replies_match = py_reply_set == rs_reply_set
            bkey = (bpack, py_next, rs_next)
            if bkey not in black_seen:
                black_seen.add(bkey)
                black_compared += 1
                if not replies_match:
                    black_mismatch += 1
                emit(
                    {
                        "fen": placement_fen(bpack, False),
                        "side": "b",
                        "py_memory": py_next,
                        "rs_memory": rs_next,
                        "py_replies": [row[2] for row in sorted(py_reply_rows)],
                        "rs_replies": [uci_of(bk, sq) for sq, _cap in sorted(author_replies)],
                        "successors": reply_records,
                        "matched": replies_match,
                        "mismatch_kinds": [] if replies_match else ["black_replies"],
                    }
                )
            successors.append(
                {
                    "uci": uci,
                    "py_rule": None if py_part is None else py_part[0],
                    "rs_rule": None if rs_part is None else rs_part[0],
                    "py_next": py_next,
                    "rs_next": rs_next,
                    "terminal": None,
                    "black_fen": placement_fen(bpack, False),
                    "replies_match": replies_match,
                }
            )
            if both and py_part is not None and rs_part is not None:
                for _reply, child in children:
                    links.append(child)
            py_fail = capture or not children or not replies_match
            rs_fail = capture or not children or not replies_match
            if py_part is not None:
                if py_fail:
                    reason = "queen" if capture else "black_replies" if not replies_match else "no_reply"
                    py_edges.append(("bad", uci, reason))
                else:
                    py_edges.append(("cont", uci, tuple((reply, (child[0], py_next)) for reply, child in children)))
            if rs_part is not None:
                if rs_fail:
                    reason = "queen" if capture else "black_replies" if not replies_match else "no_reply"
                    rs_edges.append(("bad", uci, reason))
                else:
                    rs_edges.append(("cont", uci, tuple((reply, (child[0], rs_next)) for reply, child in children)))
            board.pop()

        if py_mem != "absent":
            py_graph.setdefault((squares, py_mem), tuple(py_edges))
        if rs_phase != "absent":
            rs_graph.setdefault((squares, rs_phase), tuple(rs_edges))
        if both:
            emit(
                {
                    "fen": placement_fen(squares, True),
                    "side": "w",
                    "py_memory": py_mem,
                    "rs_memory": rs_phase,
                    "py_candidates": [
                        {"rule": rule, "uci": uci_of(fr, to), "next": nxt}
                        for rule, fr, to, nxt in py_rows
                    ],
                    "rs_candidates": [
                        {"rule": rule, "uci": uci_of(fr, to), "next": nxt}
                        for rule, fr, to, nxt in rs_rows
                    ],
                    "py_gap": None if py[0] != "gap" else {"rule": py[1], "message": py[2]},
                    "successors": successors,
                    "matched": matched,
                    "mismatch_kinds": kinds,
                    "stored_memory_class": [py_class, rs_class],
                }
            )
        if white_compared and white_compared % 20000 == 0 and both:
            print(f"compared {white_compared} queue {len(queue)} mismatches {white_mismatch}", flush=True)

    out.close()
    succ_bad = sum(1 for child in links if match_of.get(child) is False)
    print("solve python lengths", flush=True)
    py_memo, py_best = solve(py_graph, [(s, "enter_phase:1") for s in starts])
    print("solve author lengths", flush=True)
    rs_memo, rs_best = solve(rs_graph, [(s, initial[s]) for s in starts])

    both_defined = py_only = rs_only = neither = equal = differ = 0
    py_sum = rs_sum = 0
    py_max = rs_max = None
    differ_example = None
    py_defined_starts = 0
    for squares in starts:
        py_val = py_memo.get((squares, "enter_phase:1"))
        rs_val = rs_memo.get((squares, initial[squares]))
        if py_val is not None:
            py_defined_starts += 1
            py_sum += py_val
            py_max = py_val if py_max is None else max(py_max, py_val)
        if rs_val is not None:
            rs_sum += rs_val
            rs_max = rs_val if rs_max is None else max(rs_max, rs_val)
        if py_val is None and rs_val is None:
            neither += 1
        elif py_val is None:
            rs_only += 1
        elif rs_val is None:
            py_only += 1
        else:
            both_defined += 1
            if py_val == rs_val:
                equal += 1
            else:
                differ += 1
                if differ_example is None:
                    differ_example = {
                        "fen": placement_fen(squares, True),
                        "py_L": py_val,
                        "rs_L": rs_val,
                        "py_line": replay(py_best, (squares, "enter_phase:1")),
                        "rs_line": replay(rs_best, (squares, initial[squares])),
                    }
    longest_example = None
    if py_max is not None:
        for squares in starts:
            if py_memo.get((squares, "enter_phase:1")) == py_max:
                longest_example = {
                    "fen": placement_fen(squares, True),
                    "py_L": py_max,
                    "rs_L": rs_memo.get((squares, initial[squares])),
                    "py_line": replay(py_best, (squares, "enter_phase:1")),
                    "rs_line": replay(rs_best, (squares, initial[squares])),
                }
                break
    for example in examples:
        example["line"] = witness(parent, example.pop("squares"), example["py_memory"], example["rs_memory"])

    finished = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    complete = mode == "full" and limit is None
    equivalence = (
        complete
        and white_mismatch == 0
        and black_mismatch == 0
        and illegal_author == 0
        and one_sided_states == 0
        and differ == 0
        and py_only == 0
        and rs_only == 0
    )
    summary = {
        "starts": len(starts),
        "domain_starts": 144508,
        "paired_white_states": white_compared,
        "paired_black_states": black_compared,
        "one_sided_states": one_sided_states,
        "compared_white_candidate_sets": white_compared,
        "compared_black_replies": black_compared,
        "compared_successor_memories": len(links),
        "mismatches": {
            "white_candidate_set": white_mismatch,
            "white_rule_only": rule_only,
            "white_move_set": move_only,
            "black_replies": black_mismatch,
            "illegal_author_move": illegal_author,
            "successor_links_to_candidate_mismatch": succ_bad,
            "L_differ": differ,
            "L_python_only": py_only,
            "L_author_only": rs_only,
        },
        "representation": {
            "stored_memory_class_differs_while_candidates_match": memory_class_differs,
            "both_supply_no_move": both_empty,
        },
        "L": {
            "both_defined": both_defined,
            "equal": equal,
            "differ": differ,
            "python_only": py_only,
            "author_only": rs_only,
            "neither": neither,
            "python_defined_starts": py_defined_starts,
            "python_max": py_max,
            "author_max": rs_max,
            "python_sum": py_sum,
            "author_sum": rs_sum,
            "python_mean": None if not py_defined_starts else py_sum / py_defined_starts,
            "author_mean": None
            if (both_defined + rs_only) == 0
            else rs_sum / (both_defined + rs_only),
            "official_python_max": 32,
            "official_python_sum": 2127892,
            "python_matches_official_measurement": py_max == 32 and py_sum == 2127892 and py_defined_starts == 144508,
        },
        "rule_signatures": [
            {"python": list(sig[0]), "author": list(sig[1]), "states": count}
            for sig, count in sig_counts.most_common(20)
        ],
        "examples": examples,
        "longest_example": longest_example,
        "differ_example": differ_example,
        "complete_run": complete,
        "complete_equivalence": equivalence,
        "harness_sha256": {"compare_kqk.py": py_hash, "main.rs": rs_hash},
        "policy_sha256": sha256_file(POLICY),
        "author_build_id": build,
        "command": "python3 comparison-harness/compare_kqk.py " + ("full" if mode == "full" else f"dev {limit}"),
        "started": started,
        "finished": finished,
    }
    SUMMARY.write_text(json.dumps(summary, indent=2) + "\n")
    print(
        f"white {white_compared} mismatch {white_mismatch} black {black_compared} "
        f"black_mismatch {black_mismatch} one_sided {one_sided_states} "
        f"py_max {py_max} rs_max {rs_max} L_differ {differ}",
        flush=True,
    )
    print(f"wrote {STATES.name} and {SUMMARY.name}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
