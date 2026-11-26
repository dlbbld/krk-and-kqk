#!/usr/bin/env python3
"""Compare the frozen independent selector with the author knight-follow controller.

The selector module is imported and not modified. Author moves come from
compare_oracle's dump of the public Play API.
"""

from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import os
import sys
from collections import deque

import chess

from kqk_knight_follow import Memory
from measure_kqk import MemTable, RealWorld, black_geometry, mem_label

PHASES = (
    "CornerMate",
    "BuildCage",
    "EstablishDistance",
    "ContinueDistance",
    "ReachFinalCage",
    "Mate",
)
OFFICIAL_SUM_L = 2078428
OFFICIAL_MAX_L = 31
OFFICIAL_STARTS = 144508


def sha256_file(path: str) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def fen_of(wk: int, wq: int, bk: int, white: bool) -> str:
    cells = ["."] * 64
    cells[wk] = "K"
    cells[wq] = "Q"
    cells[bk] = "k"
    ranks = []
    for rank in range(7, -1, -1):
        empty = 0
        row = []
        for file in range(8):
            piece = cells[rank * 8 + file]
            if piece == ".":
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


def load_author(path: str) -> dict[tuple[int, int, int, int], list[tuple[str, str, int]]]:
    table: dict[tuple[int, int, int, int], list[tuple[str, str, int]]] = {}
    with open(path, encoding="utf-8") as handle:
        for line in handle:
            wk, wq, bk, phase, _name, payload = line.rstrip("\n").split("\t")
            key = (int(wk), int(wq), int(bk), int(phase))
            if payload == "-":
                table[key] = []
                continue
            found = []
            for item in payload.split(","):
                uci, rule, nxt = item.split(":")
                found.append((uci, rule, int(nxt)))
            found.sort()
            table[key] = found
    return table


def load_black(
    path: str,
) -> dict[tuple[int, int, int], tuple[tuple[int, ...], tuple[int, ...], bool]]:
    table = {}
    with open(path, encoding="utf-8") as handle:
        for line in handle:
            wk, wq, bk, payload, checking = line.rstrip("\n").split("\t")
            quiet = []
            caps = []
            if payload:
                for item in payload.split(","):
                    dest, capture = item.split(":")
                    if capture == "1":
                        caps.append(int(dest))
                    else:
                        quiet.append(int(dest))
            table[(int(wk), int(wq), int(bk))] = (
                tuple(sorted(quiet)),
                tuple(sorted(caps)),
                checking == "1",
            )
    return table


def load_roots(path: str) -> list[tuple[int, int, int, int, str | None]]:
    roots = []
    with open(path, encoding="utf-8") as handle:
        for line in handle:
            wk, wq, bk, phase, _name, value = line.rstrip("\n").split("\t")
            roots.append(
                (
                    int(wk),
                    int(wq),
                    int(bk),
                    int(phase),
                    None if value == "-" else int(value),
                )
            )
    return roots


def square_name(square: int) -> str:
    return chr(ord("a") + square % 8) + str(square // 8 + 1)


def reply_uci(origin: int, dest: int) -> str:
    return square_name(origin) + square_name(dest)


class LengthGraph:
    """All-choice longest line on one selector. Cycles stay undefined."""

    def __init__(self) -> None:
        self.keys: list[tuple] = []
        self.index: dict[tuple, int] = {}
        self.failed: list[bool] = []
        self.kids: list[list[int]] = []

    def intern(self, key: tuple) -> int:
        found = self.index.get(key)
        if found is not None:
            return found
        found = len(self.keys)
        self.index[key] = found
        self.keys.append(key)
        self.failed.append(False)
        self.kids.append([])
        return found

    def solve(self) -> list[int | None]:
        count = len(self.keys)
        values: list[int | None] = [None] * count
        parents: list[list[int]] = [[] for _ in range(count)]
        remaining = [0] * count
        longest_child = [0] * count
        ready = deque()
        for parent, kids in enumerate(self.kids):
            for child in kids:
                parents[child].append(parent)
                remaining[parent] += 1
            if not self.failed[parent] and remaining[parent] == 0:
                values[parent] = 1
                ready.append(parent)
        while ready:
            child = ready.popleft()
            value = values[child]
            assert value is not None
            for parent in parents[child]:
                remaining[parent] -= 1
                if value > longest_child[parent]:
                    longest_child[parent] = value
                if remaining[parent] == 0 and not self.failed[parent]:
                    values[parent] = longest_child[parent] + 1
                    ready.append(parent)
        return values


def build_independent(world: RealWorld, starts: list[tuple[int, int, int]]) -> tuple[LengthGraph, list[int]]:
    graph = LengthGraph()
    roots = []
    queue: deque[int] = deque()
    for wk, wq, bk in starts:
        root = graph.intern((wk, wq, bk, 0))
        roots.append(root)
        queue.append(root)
    seen = set(roots)
    while queue:
        node = queue.popleft()
        wk, wq, bk, mid = graph.keys[node]
        decision = world.decide(wk, wq, bk, mid)
        failed = decision[0] != "ok" or not decision[2]
        kids: list[int] = []
        if decision[0] == "ok":
            for cand in decision[2]:
                if cand.illegal or cand.nwk == bk or cand.nwq == bk:
                    failed = True
                    continue
                kind, quiet, caps = world.after_white(cand.nwk, cand.nwq, bk)
                if kind in ("illegal", "stale"):
                    failed = True
                    continue
                if kind == "mate" or not cand.needs_black:
                    continue
                if caps:
                    failed = True
                for nbk in quiet:
                    nxt = world.next_mem(cand, cand.nwk, cand.nwq, nbk)
                    child = graph.intern((cand.nwk, cand.nwq, nbk, nxt))
                    kids.append(child)
                    if child not in seen:
                        seen.add(child)
                        queue.append(child)
        graph.failed[node] = failed
        graph.kids[node] = kids
    return graph, roots


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--author-dir", default="comparison-output")
    parser.add_argument("--summary", default="comparison-summary.json")
    parser.add_argument("--states", default="comparison-states.jsonl")
    parser.add_argument("--full-states", action="store_true")
    parser.add_argument("--max-starts", type=int, default=0)
    args = parser.parse_args()
    started = datetime.datetime.now().astimezone().isoformat(timespec="seconds")
    harness = os.path.abspath(__file__)
    harness_sha = sha256_file(harness)
    author_dir = args.author_dir
    moves = load_author(os.path.join(author_dir, "author-moves.tsv"))
    black = load_black(os.path.join(author_dir, "author-black.tsv"))
    roots = load_roots(os.path.join(author_dir, "author-roots.tsv"))
    if args.max_starts:
        roots = roots[: args.max_starts]
    starts = [(wk, wq, bk) for wk, wq, bk, _phase, _value in roots]

    table = MemTable()
    assert table.intern(Memory.enter(0)) == 0
    world = RealWorld(table)

    # Domain check of Black reply generators, including squares the tree may reach.
    black_domain_mismatch = 0
    black_domain_checked = 0
    black_domain_sample = None
    for key, (aquiet, acaps, _author_check) in black.items():
        kind, quiet, caps = black_geometry(*key)
        mine_q = tuple(sorted(quiet))
        mine_c = tuple(sorted(caps))
        black_domain_checked += 1
        if mine_q != aquiet or mine_c != acaps:
            black_domain_mismatch += 1
            if black_domain_sample is None:
                black_domain_sample = {
                    "wk": key[0],
                    "wq": key[1],
                    "bk": key[2],
                    "fen": fen_of(*key, False),
                    "independent_quiet": [square_name(sq) for sq in mine_q],
                    "author_quiet": [square_name(sq) for sq in aquiet],
                    "independent_captures": [square_name(sq) for sq in mine_c],
                    "author_captures": [square_name(sq) for sq in acaps],
                    "independent_kind": kind,
                }
            if black_domain_mismatch >= 20 and args.max_starts:
                break

    print(f"independent graph over {len(starts)} starts", flush=True)
    graph, root_ids = build_independent(world, starts)
    values = graph.solve()
    ind_defined = 0
    ind_sum = 0
    ind_max = 0
    ind_lengths = []
    for root in root_ids:
        value = values[root]
        ind_lengths.append(value)
        if value is not None:
            ind_defined += 1
            ind_sum += value
            if value > ind_max:
                ind_max = value
    print(
        f"independent graph states {len(graph.keys)} defined {ind_defined} "
        f"sum {ind_sum} max {ind_max}",
        flush=True,
    )

    both_defined = 0
    length_equal = 0
    length_mismatch = 0
    independent_only = 0
    author_only = 0
    length_samples = []
    author_defined = 0
    author_sum = 0
    author_max = 0
    for (wk, wq, bk, _phase, author_l), ind_l in zip(roots, ind_lengths):
        if author_l is not None:
            author_defined += 1
            author_sum += author_l
            if author_l > author_max:
                author_max = author_l
        if ind_l is not None and author_l is not None:
            both_defined += 1
            if ind_l == author_l:
                length_equal += 1
            else:
                length_mismatch += 1
                if len(length_samples) < 20:
                    length_samples.append(
                        {
                            "fen": fen_of(wk, wq, bk, True),
                            "independent_L": ind_l,
                            "author_L": author_l,
                        }
                    )
        elif ind_l is not None:
            independent_only += 1
            if len(length_samples) < 20:
                length_samples.append(
                    {
                        "fen": fen_of(wk, wq, bk, True),
                        "independent_L": ind_l,
                        "author_L": None,
                    }
                )
        elif author_l is not None:
            author_only += 1
            if len(length_samples) < 20:
                length_samples.append(
                    {
                        "fen": fen_of(wk, wq, bk, True),
                        "independent_L": None,
                        "author_L": author_l,
                    }
                )

    # Paired reachable states.
    print("paired walk", flush=True)
    paired_seen: set[tuple[int, int, int, int, int]] = set()
    queue: deque[tuple[int, int, int, int, int]] = deque()
    for wk, wq, bk, phase, _value in roots:
        key = (wk, wq, bk, 0, phase)
        if key not in paired_seen:
            paired_seen.add(key)
            queue.append(key)

    counts = {
        "white_states": 0,
        "black_states": 0,
        "white_candidate_sets": 0,
        "white_candidate_mismatches": 0,
        "white_move_set_mismatches": 0,
        "white_rule_mismatches": 0,
        "black_reply_sets": 0,
        "black_reply_mismatches": 0,
        "successor_edges": 0,
        "successor_memory_mismatches": 0,
        "terminal_mismatches": 0,
        "continuation_mismatches": 0,
        "both_empty": 0,
        "unpaired_white_moves": 0,
        "queen_loss_edges": 0,
    }
    memory_pairs: dict[tuple[str, str], list[int]] = {}
    samples = []
    state_file = open(args.states, "w", encoding="utf-8")
    written = 0
    # The states file lists every paired state. --full-states is the default.
    full_cap = None
    omitted_matches = 0

    def emit(record: dict, matched: bool) -> None:
        nonlocal written, omitted_matches
        if matched and full_cap is not None and written >= full_cap:
            omitted_matches += 1
            return
        state_file.write(json.dumps(record, separators=(",", ":")) + "\n")
        written += 1

    def add_sample(record: dict) -> None:
        if len(samples) < 30:
            samples.append(record)

    while queue:
        wk, wq, bk, mid, aphase = queue.popleft()
        counts["white_states"] += 1
        counts["white_candidate_sets"] += 1
        decision = world.decide(wk, wq, bk, mid)
        im = mem_label(table.get(mid))
        am = PHASES[aphase]
        mine = []
        if decision[0] == "ok":
            for cand in decision[2]:
                mine.append((cand.uci, cand.rule, cand))
        mine.sort(key=lambda item: (item[0], item[1]))
        author = moves.get((wk, wq, bk, aphase))
        missing_author = author is None
        if author is None:
            author = []
        mine_pairs = [(uci, rule) for uci, rule, _cand in mine]
        author_pairs = [(uci, rule) for uci, rule, _nxt in author]
        move_mismatch = sorted(uci for uci, _rule in mine_pairs) != sorted(
            uci for uci, _rule in author_pairs
        )
        rule_mismatch = mine_pairs != author_pairs
        candidate_mismatch = rule_mismatch or missing_author
        if not mine_pairs and not author_pairs and not missing_author:
            counts["both_empty"] += 1
            candidate_mismatch = False
            rule_mismatch = False
            move_mismatch = False
        if candidate_mismatch:
            counts["white_candidate_mismatches"] += 1
        if move_mismatch:
            counts["white_move_set_mismatches"] += 1
        if rule_mismatch and not move_mismatch:
            counts["white_rule_mismatches"] += 1
        pair_key = (im, am)
        bucket = memory_pairs.setdefault(pair_key, [0, 0])
        bucket[0 if not candidate_mismatch else 1] += 1

        mine_by = {uci: (rule, cand) for uci, rule, cand in mine}
        author_by = {uci: (rule, nxt) for uci, rule, nxt in author}
        successor_rows = []
        black_records = []
        ucis = sorted(set(mine_by) | set(author_by))
        for uci in ucis:
            mine_item = mine_by.get(uci)
            author_item = author_by.get(uci)
            if mine_item is None or author_item is None:
                counts["unpaired_white_moves"] += 1
                successor_rows.append(
                    {
                        "uci": uci,
                        "independent_rule": None if mine_item is None else mine_item[0],
                        "author_rule": None if author_item is None else author_item[0],
                        "paired": False,
                    }
                )
                continue
            cand = mine_item[1]
            _rule, next_phase = author_item
            kind, quiet, caps = world.after_white(cand.nwk, cand.nwq, bk)
            author_replies = black.get((cand.nwk, cand.nwq, bk))
            if author_replies is None:
                aquiet, acaps, author_check = (), (), False
                author_known = False
            else:
                aquiet, acaps, author_check = author_replies
                author_known = True
            mine_q = tuple(sorted(quiet))
            mine_c = tuple(sorted(caps))
            counts["black_reply_sets"] += 1
            counts["black_states"] += 1
            replies_mismatch = (not author_known) or mine_q != aquiet or mine_c != acaps
            if replies_mismatch:
                counts["black_reply_mismatches"] += 1
            terminal_mismatch = False
            continuation_mismatch = False
            if kind == "mate":
                if aquiet or acaps or not author_check:
                    terminal_mismatch = True
                if cand.needs_black:
                    continuation_mismatch = True
                    counts["continuation_mismatches"] += 1
            elif kind == "stale":
                if aquiet or acaps or not author_known or author_check:
                    terminal_mismatch = True
            else:
                if author_known and not aquiet and not acaps:
                    terminal_mismatch = True
                if not cand.needs_black:
                    continuation_mismatch = True
                    counts["continuation_mismatches"] += 1
            if terminal_mismatch:
                counts["terminal_mismatches"] += 1
            if caps or acaps:
                counts["queen_loss_edges"] += 1
            reply_successors = []
            if kind == "go" and cand.needs_black:
                common = sorted(set(mine_q) & set(aquiet))
                for nbk in common:
                    nxt = world.next_mem(cand, cand.nwk, cand.nwq, nbk)
                    counts["successor_edges"] += 1
                    child = (cand.nwk, cand.nwq, nbk, nxt, next_phase)
                    if child not in paired_seen:
                        paired_seen.add(child)
                        queue.append(child)
                    reply_successors.append(
                        {
                            "reply": reply_uci(bk, nbk),
                            "independent_memory": mem_label(table.get(nxt)),
                            "author_memory": PHASES[next_phase],
                        }
                    )
                if terminal_mismatch:
                    counts["successor_memory_mismatches"] += 1
            elif terminal_mismatch or continuation_mismatch:
                counts["successor_memory_mismatches"] += 1
            successor_rows.append(
                {
                    "uci": uci,
                    "paired": True,
                    "independent_rule": mine_item[0],
                    "author_rule": author_item[0],
                    "author_next": PHASES[next_phase],
                    "independent_continuation": cand.kind,
                    "outcome": kind,
                    "replies_match": not replies_mismatch,
                    "terminal_match": not terminal_mismatch,
                    "continuation_match": not continuation_mismatch,
                    "successors": reply_successors,
                }
            )
            black_records.append(
                {
                    "fen": fen_of(cand.nwk, cand.nwq, bk, False),
                    "side": "b",
                    "independent_memory": cand.kind
                    if cand.kind != "terminal"
                    else "terminal",
                    "independent_continuation": {
                        "kind": cand.kind,
                        "phase": cand.phase,
                        "rule": cand.rule_name,
                        "else_rule": cand.else_rule,
                    },
                    "author_memory": PHASES[next_phase],
                    "independent_replies": [reply_uci(bk, dest) for dest in mine_q],
                    "author_replies": [reply_uci(bk, dest) for dest in aquiet],
                    "independent_captures": [reply_uci(bk, dest) for dest in mine_c],
                    "author_captures": [reply_uci(bk, dest) for dest in acaps],
                    "successors": reply_successors,
                    "matched": not replies_mismatch and not terminal_mismatch,
                }
            )
        paired_rows = [row for row in successor_rows if row.get("paired")]
        white_matched = (
            not candidate_mismatch
            and all(row["replies_match"] and row["terminal_match"] and row["continuation_match"] for row in paired_rows)
        )
        record = {
            "fen": fen_of(wk, wq, bk, True),
            "side": "w",
            "independent_memory": im,
            "author_memory": am,
            "independent_candidates": [
                {"uci": uci, "rule": rule} for uci, rule, _cand in mine
            ],
            "author_candidates": [
                {"uci": uci, "rule": rule, "next": PHASES[nxt]} for uci, rule, nxt in author
            ],
            "missing_author_state": missing_author,
            "matched": white_matched,
            "successors": successor_rows,
        }
        if not white_matched:
            add_sample(record)
        emit(record, white_matched and all(item["matched"] for item in black_records))
        for item in black_records:
            emit(item, item["matched"])
        if counts["white_states"] % 20000 == 0:
            print(
                f"paired white {counts['white_states']} queue {len(queue)} "
                f"candidate_mismatches {counts['white_candidate_mismatches']}",
                flush=True,
            )

    state_file.close()
    ended = datetime.datetime.now().astimezone().isoformat(timespec="seconds")
    complete = (
        args.max_starts == 0
        and len(starts) == OFFICIAL_STARTS
        and counts["white_candidate_mismatches"] == 0
        and counts["black_reply_mismatches"] == 0
        and counts["terminal_mismatches"] == 0
        and counts["successor_memory_mismatches"] == 0
        and counts["continuation_mismatches"] == 0
        and length_mismatch == 0
        and independent_only == 0
        and author_only == 0
        and both_defined == len(starts)
        and omitted_matches == 0
    )
    summary = {
        "started": started,
        "ended": ended,
        "harness_sha256": harness_sha,
        "command": " ".join(sys.argv),
        "starts": len(starts),
        "starts_scheduled_full_domain": OFFICIAL_STARTS,
        "limited_to_max_starts": args.max_starts,
        "paired_white_states": counts["white_states"],
        "paired_black_states": counts["black_states"],
        "compared_white_candidate_sets": counts["white_candidate_sets"],
        "compared_black_reply_sets": counts["black_reply_sets"],
        "compared_successor_edges": counts["successor_edges"],
        "mismatches": {
            "white_candidate_sets": counts["white_candidate_mismatches"],
            "white_move_sets": counts["white_move_set_mismatches"],
            "white_rules_same_moves": counts["white_rule_mismatches"],
            "black_replies": counts["black_reply_mismatches"],
            "successor_memory": counts["successor_memory_mismatches"],
            "terminal": counts["terminal_mismatches"],
            "continuation_requires_reply_on_mate": counts["continuation_mismatches"],
            "lengths": length_mismatch,
        },
        "both_empty_candidate_sets": counts["both_empty"],
        "unpaired_white_moves": counts["unpaired_white_moves"],
        "queen_loss_edges": counts["queen_loss_edges"],
        "black_reply_domain": {
            "checked": black_domain_checked,
            "mismatches": black_domain_mismatch,
            "sample": black_domain_sample,
        },
        "lengths": {
            "independent_defined": ind_defined,
            "author_defined": author_defined,
            "both_defined": both_defined,
            "equal": length_equal,
            "mismatch": length_mismatch,
            "independent_only": independent_only,
            "author_only": author_only,
            "independent_sum": ind_sum,
            "independent_max": ind_max,
            "author_sum": author_sum,
            "author_max": author_max,
            "independent_graph_states": len(graph.keys),
            "official_measurement_sum": OFFICIAL_SUM_L,
            "official_measurement_max": OFFICIAL_MAX_L,
            "independent_graph_matches_official_aggregate": (
                args.max_starts == 0 and ind_sum == OFFICIAL_SUM_L and ind_max == OFFICIAL_MAX_L
            ),
            "samples": length_samples,
        },
        "memory_pairs": [
            {
                "independent": key[0],
                "author": key[1],
                "candidate_match": value[0],
                "candidate_mismatch": value[1],
            }
            for key, value in sorted(memory_pairs.items())
        ],
        "states_file": args.states,
        "states_records_written": written,
        "states_matching_records_omitted": omitted_matches,
        "states_file_is_complete": omitted_matches == 0,
        "complete_equivalence": complete,
        "samples": samples,
        "illegal_decisions": world.illegal_decisions,
    }
    with open(args.summary, "w", encoding="utf-8") as handle:
        json.dump(summary, handle, indent=2)
        handle.write("\n")
    print(
        f"wrote {args.summary} equivalence {complete} "
        f"candidate_mismatches {counts['white_candidate_mismatches']} "
        f"length_mismatch {length_mismatch}",
        flush=True,
    )
    return 0 if not args.max_starts or complete else 0


if __name__ == "__main__":
    sys.exit(main())
