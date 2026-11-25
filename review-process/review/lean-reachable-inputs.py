"""Audit inputs to the label-free comparison. Put the reviewed proof/ on PYTHONPATH.
Arguments are the Rust export, Lean byte table, and Lean edge dump, in that order.
"""
from itertools import groupby
from pathlib import Path
import sys

from compare_reachable import position


def inspect(graph, table, edges):
    starts = set()
    rust_rows = lean_rows = 0
    with graph.open() as rows:
        for row in rows:
            fields = row.rstrip().split("\t")
            if fields[0] == "node":
                node = fields[1]
                actions = set()
                if fields[2] == "1":
                    start = position(fields[5])
                    if start in starts:
                        raise ValueError(f"duplicate start {start}")
                    starts.add(start)
            elif fields[0] == "edge":
                action = tuple(fields[3:5])
                if fields[1] != node or action in actions:
                    raise ValueError(f"noncontiguous node or duplicate action at {fields[1]}")
                actions.add(action)
                rust_rows += 1
    with table.open("rb") as stream:
        start_values = stream.read(64**3)
    numbered = {i for i, v in enumerate(start_values) if v < 254}
    if len(start_values) != 64**3 or starts != numbered:
        raise ValueError("Rust roots and numbered Lean start boards differ")
    states = set()
    with edges.open("rb") as rows:
        for state, group in groupby((line.split() for line in rows), key=lambda r: int(r[0])):
            if state in states:
                raise ValueError(f"noncontiguous Lean state {state}")
            states.add(state)
            actions = set()
            for row in group:
                action = tuple(row[1:5])
                if action in actions:
                    raise ValueError(f"duplicate Lean action at {state}")
                actions.add(action)
                lean_rows += 1
    print(f"{len(starts)} identical starts, {rust_rows} Rust rows, {lean_rows} Lean rows; no duplicates")


if __name__ == "__main__":
    inspect(*(Path(a) for a in sys.argv[1:]))
