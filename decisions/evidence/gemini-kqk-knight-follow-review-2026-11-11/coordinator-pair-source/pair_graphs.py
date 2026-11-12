"""Paired traversal of two fully enumerated Knight Follow graphs."""
import argparse
from collections import Counter, defaultdict, deque
import hashlib
import json
import sys
from pathlib import Path

from compare_memory import compare_memory, public_label


def read_author(path):
    nodes, choices, roots, headers = {}, defaultdict(dict), {}, {}
    with path.open(encoding="utf-8") as handle:
        for line in handle:
            fields = line.rstrip("\n").split("\t")
            kind = fields[0]
            if kind in ("source", "method"):
                if kind in headers:
                    raise ValueError(f"Duplicate {kind} header")
                headers[kind] = fields[1]
            elif kind == "node":
                _, index, root, failed, length, fen, memory = fields
                index = int(index)
                node = {"fen": fen, "memory": memory, "failed": failed == "1",
                        "length": None if length == "-" else int(length)}
                if index in nodes:
                    raise ValueError(f"Duplicate author state {index}")
                nodes[index] = node
                if root == "1":
                    key = placement(fen)
                    if key in roots:
                        raise ValueError(f"Duplicate author start {key}")
                    roots[key] = index
            elif kind == "edge":
                _, parent, choice, move, reply, child, rule = fields
                candidate = choices[int(parent)].setdefault(int(choice), {
                    "move": move, "rule": public_label(rule), "replies": [], "terminal": False,
                })
                if (candidate["move"], candidate["rule"]) != (move, public_label(rule)):
                    raise ValueError(f"Inconsistent author choice {parent} {choice}")
                if reply == "-":
                    candidate["terminal"] = True
                else:
                    candidate["replies"].append((reply, None if child == "-" else int(child)))
            else:
                raise ValueError(f"Unexpected graph row {kind!r}")
    for index, node in nodes.items():
        node["candidates"] = list(choices[index].values())
    return nodes, roots, headers


def placement(fen):
    return " ".join(fen.split()[:4])


def read_independent(graph, per_root):
    nodes, roots, root_metrics = {}, {}, {}
    with graph.open(encoding="utf-8") as handle:
        for line in handle:
            row = json.loads(line)
            if row["node"] in nodes:
                raise ValueError(f"Duplicate independent state {row['node']}")
            nodes[row["node"]] = row
    with per_root.open(encoding="utf-8") as handle:
        for line in handle:
            row = json.loads(line)
            root = row["node"]
            key = placement(nodes[root]["fen"])
            if key in roots:
                raise ValueError(f"Duplicate independent start {key}")
            roots[key] = root
            root_metrics[root] = row
    return nodes, roots, root_metrics


def grouped(options):
    contexts = defaultdict(list)
    for choice in options:
        contexts[choice["move"], choice["rule"]].append(choice)
    return contexts


def compare(ind_nodes, auth_nodes, roots, stream, keep_all):
    visited = set(roots)
    queue = deque(roots)
    counts = Counter()
    normalizations = Counter()
    author_reached, independent_reached = set(), set()
    while queue:
        ind_id, auth_id = queue.popleft()
        independent, author = ind_nodes[ind_id], auth_nodes[auth_id]
        author_reached.add(auth_id)
        independent_reached.add(ind_id)
        counts["white_states"] += 1
        issues = []
        if placement(independent["fen"]) != placement(author["fen"]):
            issues.append(("white_board", independent["fen"], author["fen"]))
        matched_memory, memory_reason = compare_memory(independent, author)
        if matched_memory:
            normalizations[memory_reason] += 1
        else:
            issues.append(("white_memory", memory_reason))
        own = grouped(independent["candidates"])
        other = grouped(author["candidates"])
        if {k: len(v) for k, v in own.items()} != {k: len(v) for k, v in other.items()}:
            issues.append(("candidate_contexts", [(k, len(v)) for k, v in own.items()],
                           [(k, len(v)) for k, v in other.items()]))
        replies = []
        for context in sorted(own.keys() & other.keys()):
            if len(own[context]) != 1 or len(other[context]) != 1:
                issues.append(("unpaired_duplicate_context", context))
                continue
            counts["black_candidate_contexts"] += 1
            a, b = own[context][0], other[context][0]
            ra, rb = dict(a["replies"]), dict(b["replies"])
            if set(ra) != set(rb) or len(ra) != len(a["replies"]) or len(rb) != len(b["replies"]):
                issues.append(("black_replies", context, sorted(ra), sorted(rb)))
            if bool(a["terminal"]) != b["terminal"]:
                issues.append(("terminal_choice", context, a["terminal"], b["terminal"]))
            for reply in sorted(ra.keys() & rb.keys()):
                counts["black_replies_compared"] += 1
                ia, ib = ra[reply], rb[reply]
                ind_capture = ia is None
                auth_capture = ib is None
                if ind_capture or auth_capture:
                    if ind_capture != auth_capture:
                        issues.append(("successor_terminal", context, reply, ia, ib))
                    replies.append((context, reply, ia, ib, None, None))
                    continue
                ino, ano = ind_nodes[ia], auth_nodes[ib]
                counts["successor_memories_compared"] += 1
                match, reason = compare_memory(ino, ano)
                if placement(ino["fen"]) != placement(ano["fen"]):
                    issues.append(("successor_board", context, reply, ino["fen"], ano["fen"]))
                if not match:
                    issues.append(("successor_memory", context, reply, reason))
                replies.append((context, reply, ia, ib, ino["memory"], ano["memory"]))
                pair = ia, ib
                if pair not in visited:
                    visited.add(pair)
                    queue.append(pair)
        for issue in issues:
            counts[issue[0]] += 1
        if issues:
            counts["mismatching_white_records"] += 1
        if keep_all or issues:
            row = {"independent_id": ind_id, "author_id": auth_id,
                   "fen": independent["fen"], "author_fen": author["fen"],
                   "independent_memory": independent["memory"], "author_memory": author["memory"],
                   "independent_candidates": independent["candidates"],
                   "author_candidates": author["candidates"],
                   "paired_replies_and_successors": replies, "issues": issues}
            stream.write(json.dumps(row, separators=(",", ":")) + "\n")
    return counts, author_reached, independent_reached, normalizations


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("independent_graph", type=Path)
    parser.add_argument("per_root", type=Path)
    parser.add_argument("author_graph", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--all-states", action="store_true")
    args = parser.parse_args()
    args.output.mkdir(exist_ok=False)
    independent, ind_roots, metrics = read_independent(args.independent_graph, args.per_root)
    author, auth_roots, headers = read_author(args.author_graph)
    common = sorted(ind_roots.keys() & auth_roots.keys())
    roots = [(ind_roots[key], auth_roots[key]) for key in common]
    missing_roots = sorted(ind_roots.keys() - auth_roots.keys())
    extra_roots = sorted(auth_roots.keys() - ind_roots.keys())
    discrepancies = []
    for key, (ind_id, auth_id) in zip(common, roots):
        measured = metrics[ind_id]["longest_white_moves"]
        original = author[auth_id]["length"]
        if measured != original:
            discrepancies.append({"fen": key, "independent": measured, "author": original})
    with (args.output / "comparison-states.jsonl").open("x", encoding="utf-8") as stream:
        counts, author_reached, independent_reached, normalizations = compare(
            independent, author, roots, stream, args.all_states)
    summary = {
        "author_graph_headers": headers,
        "independent_graph_sha256": sha(args.independent_graph),
        "author_graph_sha256": sha(args.author_graph),
        "roots_paired": len(roots), "independent_roots_missing_from_author": missing_roots,
        "author_roots_missing_from_independent": extra_roots,
        "author_coverage": [len(author_reached), len(author)],
        "independent_coverage": [len(independent_reached), len(independent)],
        "comparison_counts": dict(counts),
        "mismatching_white_records": counts["mismatching_white_records"],
        "memory_relation_by_paired_white_state": dict(normalizations),
        "checker_sha256": sha(Path(__file__)),
        "memory_mapping_sha256": sha(Path(__file__).with_name("compare_memory.py")),
        "argv": sys.argv,
        "full_state_regeneration": [*sys.argv[:-1], str(args.output) + "-all", "--all-states"]
            if not args.all_states else sys.argv,
        "per_root_length_mismatches": len(discrepancies),
        "all_state_rows_retained": args.all_states,
        "paired_policy_equivalence": (
            not missing_roots and not extra_roots and not counts["mismatching_white_records"]
            and len(author_reached) == len(author) and len(independent_reached) == len(independent)
        ),
    }
    with (args.output / "comparison-summary.json").open("x", encoding="utf-8") as stream:
        json.dump(summary, stream, indent=2)
        stream.write("\n")
    with (args.output / "length-mismatches.jsonl").open("x", encoding="utf-8") as stream:
        for row in discrepancies:
            stream.write(json.dumps(row, separators=(",", ":")) + "\n")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
