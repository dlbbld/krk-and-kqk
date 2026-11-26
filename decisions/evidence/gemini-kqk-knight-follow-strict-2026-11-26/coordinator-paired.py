"""Coordinator's paired-state check of the frozen strict selector."""
from collections import Counter, deque
from hashlib import file_digest
from pathlib import Path
import argparse
import json
import sys

import chess
import selector


def sha(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def author_tables(path):
    nodes, edges, roots = {}, {}, {}
    with path.open() as stream:
        source = next(stream).strip().split("\t")[1]
        assert next(stream).strip() == "method\tKQK knight follow method"
        for line in stream:
            fields = line.rstrip("\n").split("\t")
            if fields[0] == "node":
                _, index, root, failed, distance, fen, memory = fields
                index = int(index)
                assert index not in nodes and failed == "0"
                nodes[index] = (fen, memory, None if distance == "-" else int(distance))
                edges[index] = {}
                if root == "1":
                    assert fen not in roots
                    roots[fen] = index
            else:
                assert fields[0] == "edge"
                _, index, number, white, black, target, label = fields
                choices = edges[int(index)]
                item = (number, label.split()[0], {})
                recorded = choices.setdefault(white, item)
                assert recorded[:2] == item[:2], (index, white, recorded, item)
                assert black not in recorded[2], (index, white, black)
                recorded[2][black] = None if target == "-" else int(target)
    return source, nodes, edges, roots


def start_lengths(path):
    starts = {}
    with path.open() as stream:
        for line in stream:
            line = line.rstrip("\n")
            if not line or line.startswith("#"):
                continue
            fen, length, *_ = line.split("\t")
            assert fen not in starts
            starts[fen] = None if length == "-" else int(length)
    return starts


def compare(args):
    source, nodes, edges, roots = author_tables(args.graph)
    assert source == args.runtime
    independent = start_lengths(args.per_start)
    counts, issues, examples = Counter(), Counter(), {}
    reached_author = set()
    reached_independent = set()
    initial = selector.MethodState()
    root_pairs = [(index, initial) for fen, index in roots.items() if fen in independent]
    complete_domain = not args.limit
    if args.limit:
        root_pairs = root_pairs[:args.limit]
    queue = deque(root_pairs)
    parent = dict.fromkeys(root_pairs)

    def witness(pair):
        path = []
        while parent[pair] is not None:
            previous, white, black = parent[pair]
            path.append({"white": white, "black": black, "memory": repr(previous[1])})
            pair = previous
        return {"start": nodes[pair[0]][0], "line_to_state": path[::-1]}

    with (args.output / "comparison-states.jsonl").open("w") as records:
        def record(row, mismatch, pair=None):
            if mismatch:
                issues.update(mismatch)
                if pair is not None:
                    row["witness"] = witness(pair)
                for name in mismatch:
                    examples.setdefault(name, row)
            if mismatch or args.every_record:
                row["mismatches"] = mismatch
                print(json.dumps(row, separators=(",", ":")), file=records)
                counts["rows_retained"] += 1

        if complete_domain:
            for fen in sorted(roots.keys() ^ independent.keys()):
                record({"fen": fen, "turn": "root"}, ["start_domain"])
        for index, _ in root_pairs:
            fen, _, length = nodes[index]
            counts["root_longest_compared"] += 1
            if independent[fen] != length:
                record({"fen": fen, "turn": "root", "author": length,
                        "independent": independent[fen]}, ["longest_line"])
        while queue:
            pair = queue.popleft()
            index, memory = pair
            fen, author_memory, _ = nodes[index]
            reached_author.add(index)
            reached_independent.add((fen, memory))
            board = chess.Board(fen)
            counts["white_pairs"] += 1
            expected = edges[index]
            mismatch = []
            try:
                selected = selector.select_moves(board, memory)
                choices = {choice.move.uci(): choice for choice in selected.candidates}
                assert len(choices) == len(selected.candidates), (fen, memory)
            except selector.InstructionGapError as err:
                choices = {}
                mismatch.append("instruction_gap")
                gap = str(err)
            else:
                gap = None
            if choices.keys() != expected.keys():
                mismatch.append("white_candidates")
            shared = sorted(choices.keys() & expected.keys())
            if any(expected[move][1] != choices[move].rule for move in shared):
                mismatch.append("rule_labels")
            record({"turn": "white", "fen": fen, "author_memory": author_memory,
                    "independent_memory": repr(memory), "gap": gap,
                    "author": sorted((w, item[1]) for w, item in expected.items()),
                    "independent": sorted((w, c.rule) for w, c in choices.items())}, mismatch, pair)
            for white in shared:
                _, rule, replies = expected[white]
                picked = choices[white]
                assert picked.move in board.legal_moves, (fen, white)
                board.push(picked.move)
                actual = {move.uci(): move for move in board.legal_moves}
                expected_replies = set(replies) - {"-"}
                mismatch = []
                counts["black_pairs"] += 1
                if actual.keys() != expected_replies:
                    mismatch.append("black_replies")
                if not actual:
                    counts["terminal_pairs"] += 1
                    if replies != {"-": None} or not board.is_checkmate() or picked.next_state.mode != "terminal":
                        mismatch.append("terminal")
                elif picked.next_state.mode == "terminal":
                    mismatch.append("terminal")
                successors = []
                for black in sorted(expected_replies & actual.keys()):
                    target = replies[black]
                    next_memory = picked.next_state
                    board.push(actual[black])
                    counts["black_replies_compared"] += 1
                    if target is None or target not in nodes or board.board_fen() != nodes[target][0].split()[0]:
                        mismatch.append("successor_board")
                    else:
                        child = target, next_memory
                        counts["successor_pairs_compared"] += 1
                        successors.append([black, nodes[target][1], repr(next_memory)])
                        if child not in parent:
                            parent[child] = (pair, white, black)
                            queue.append(child)
                    board.pop()
                record({"turn": "black", "fen": board.fen(), "white": white, "rule": rule,
                        "author_memory_before_white": author_memory,
                        "independent_memory_after_white": repr(picked.next_state),
                        "author_replies": sorted(expected_replies), "independent_replies": sorted(actual),
                        "successors": successors}, mismatch, pair)
                board.pop()
            if counts["white_pairs"] % 50000 == 0:
                print(f"Compared {counts['white_pairs']} paired White states", flush=True)

    return {
        "runtime": source, "graph_sha256_raw": sha(args.graph),
        "strict_selector_sha256_raw": sha(Path(selector.__file__)), "checker_sha256_raw": sha(Path(__file__)),
        "reviewer_per_start_sha256_raw": sha(args.per_start), "counts": dict(counts),
        "mismatches_by_kind": dict(issues), "examples": examples,
        "author_initial_count": len(roots), "independent_initial_count": len(independent),
        "author_state_count": len(nodes), "author_states_covered": len(reached_author),
        "independent_states_paired": len(reached_independent),
        "queue_exhausted": not queue, "stored_every_record": args.every_record,
        "complete_equivalence": complete_domain and not issues and len(reached_author) == len(nodes),
        "comparison_states_sha256_raw": sha(args.output / "comparison-states.jsonl"),
        "reproduction_command": " ".join(sys.argv),
        "full_trace_option": "--every-record",
    }


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--graph", type=Path, required=True)
    p.add_argument("--per-start", type=Path, required=True)
    p.add_argument("--runtime", required=True)
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--limit", type=int, default=0)
    p.add_argument("--every-record", action="store_true")
    args = p.parse_args()
    args.output.mkdir()
    result = compare(args)
    (args.output / "comparison-summary.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({k: v for k, v in result.items() if k != "examples"}, indent=2))


if __name__ == "__main__":
    main()
