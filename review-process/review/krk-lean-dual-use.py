"""Check the second Lean state for Rust nodes used both at startup and after a move.

Run alongside the reviewed proof/compare_with_graph.py (put proof on PYTHONPATH).
Pass the Rust graph, Lean table.bin, and Lean edges.txt, in that order.
"""
from itertools import groupby
from pathlib import Path
import sys

from compare_with_graph import BOARDS, MODES, lean_modes, position


def check(graph, table, edges):
    counts = table.read_bytes()
    roots = {}
    incoming = set()
    with graph.open() as rows:
        for row in rows:
            fields = row.rstrip("\n").split("\t")
            if fields[0] == "node" and fields[2] == "1":
                roots[int(fields[1])] = (position(fields[5]), fields[6])
            elif fields[0] == "edge" and fields[5] != "-":
                incoming.add(int(fields[5]))

    pairs = {}
    needed = set()
    for node in sorted(incoming.intersection(roots)):
        start, label = roots[node]
        candidates = [start + BOARDS * MODES[mode] for mode in lean_modes(label)]
        valid = [code for code in candidates if counts[code] < 254]
        if len(valid) != 1:
            raise ValueError(f"node {node}: ambiguous or missing later state")
        later = valid[0]
        if counts[start] != counts[later]:
            raise ValueError(f"node {node}: start {start} and later {later} have different counts")
        pairs[node] = start, later
        needed.update((start, later))

    moves = {}
    with edges.open("rb") as rows:
        split = (line.split(maxsplit=1) for line in rows)
        for state, group in groupby(split, key=lambda item: int(item[0])):
            if state in needed:
                if state in moves:
                    raise ValueError(f"noncontiguous edge groups for state {state}")
                moves[state] = {edge.strip() for _, edge in group}

    compared_edges = 0
    for node, (start, later) in pairs.items():
        if moves[start] != moves[later]:
            raise ValueError(f"node {node}: start {start} and later {later} have different edges")
        compared_edges += len(moves[start])
    print(f"{len(pairs)} dual-use nodes, {compared_edges} outgoing edges, no differences")
    if pairs:
        node = min(pairs)
        print(f"example: Rust node {node}, Lean start/later {pairs[node]}, count {counts[pairs[node][0]]}")


if __name__ == "__main__":
    check(*(Path(arg) for arg in sys.argv[1:]))
