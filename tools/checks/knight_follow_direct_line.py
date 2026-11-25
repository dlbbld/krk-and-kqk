"""Check the direct one-line builds against both retained experimental patches."""
import hashlib
import json
from pathlib import Path
import sys

from acyclic_board_history import graph_history
from knight_follow_one_line_trial import BASE, ROOT, identity


EVIDENCE = ROOT / "decisions/evidence/kqk-knight-follow-direct-line"


def check(graph, source):
    bounds, values, children, waits = {}, [], [], set()
    with graph.open(encoding="utf-8") as stream:
        assert next(stream).rstrip() == "source\t" + source
        assert next(stream).rstrip() == "method\tKQK knight follow method"
        for line in stream:
            fields = line.rstrip().split("\t")
            if fields[0] == "node":
                _, index, root, bad, value, fen, _ = fields
                assert int(index) == len(values) and bad == "0"
                values.append(int(value))
                children.append(set())
                if root == "1":
                    bounds[fen] = int(value)
            elif fields[0] == "edge":
                _, parent, _, _, _, child, rule = fields
                children[int(parent)].add(int(child) if child != "-" else None)
                if rule.startswith("3.6 "):
                    waits.add(fen)
    assert len(bounds) == 144508
    for value, targets in zip(values, children):
        assert value == 1 + max(0 if child is None else values[child] for child in targets)
    history = graph_history(graph)
    assert history["passed"]
    with graph.open("rb") as stream:
        graph_hash = hashlib.file_digest(stream, "sha256").hexdigest()
    return bounds, dict(source=source, graph_sha256=graph_hash, roots=len(bounds),
                        sum_white_moves=sum(bounds.values()), maximum=max(bounds.values()),
                        mean=sum(bounds.values()) / len(bounds), wider_wait_positions=len(waits),
                        history=history)


if __name__ == "__main__":
    directory = Path(sys.argv[1])
    report = {"base": BASE, "variants": {}}
    for name in ("direct-line-priority", "direct-line-optional"):
        bounds, result = check(directory / name / "graph.tsv", identity(name, EVIDENCE))
        report["variants"][name] = result
        if name == "direct-line-priority":
            priority = bounds
        else:
            assert priority.keys() == bounds.keys()
            assert all(priority[fen] <= bounds[fen] for fen in bounds)
    print(json.dumps(report, indent=2))
