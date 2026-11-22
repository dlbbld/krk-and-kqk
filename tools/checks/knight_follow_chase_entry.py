"""List the possible first chase positions after preparation in the adopted graph.

Usage: python tools/checks/knight_follow_chase_entry.py path/to/baseline/graph.tsv
Only preparation edges are traversed. No distance-to-mate values are read.
"""
from collections import defaultdict
from functools import cache
from pathlib import Path
import sys

import chess


def check(path):
    fens, roots, phases = {}, [], {}
    preparation = defaultdict(set)
    with path.open(encoding="utf-8") as stream:
        assert next(stream).strip() == "source\tf22ca3c8c77ccf8d"
        assert next(stream).strip() == "method\tKQK knight follow method"
        for line in stream:
            fields = line.rstrip().split("\t")
            if fields[0] == "node":
                _, number, root, bad, _, fen, _ = fields
                assert bad == "0"
                fens[number] = fen
                if root == "1":
                    roots.append(number)
            elif fields[0] == "edge":
                _, parent, _, white, black, child, rule = fields
                phase = int(rule[0])
                assert phases.setdefault(parent, phase) == phase
                if phase in (1, 2):
                    if child == "-":
                        board = chess.Board(fens[parent])
                        board.push_uci(white)
                        assert black == "-" and board.is_checkmate()
                    preparation[parent].add(child)

    offsets = defaultdict(set)

    @cache
    def visit(number):
        if number == "-":
            return 0
        phase = phases[number]
        if phase in (1, 2):
            return 1 + max(visit(child) for child in preparation[number])
        if phase == 3:
            board = chess.Board(fens[number])
            queen, = board.pieces(chess.QUEEN, chess.WHITE)
            king = board.king(chess.BLACK)
            gaps = (abs(chess.square_file(queen) - chess.square_file(king)),
                    abs(chess.square_rank(queen) - chess.square_rank(king)))
            group = "corner" if chess.BB_SQUARES[king] & chess.BB_CORNERS else "elsewhere"
            offsets[group].add(tuple(sorted(gaps)))
        else:
            assert phase == 4
        return 0

    maximum = max(visit(root) for root in roots)
    assert len(roots) == 144508 and maximum <= 4
    assert offsets == {
        "corner": {(1, 4), (1, 5), (2, 3), (2, 4)},
        "elsewhere": {(1, 2), (1, 3), (1, 4), (1, 5), (2, 3), (2, 4)},
    }
    print(f"{len(roots)} starts; at most {maximum} preparation moves")
    for group, pairs in sorted(offsets.items()):
        print(group, sorted(pairs))


if __name__ == "__main__":
    check(Path(sys.argv[1]))
