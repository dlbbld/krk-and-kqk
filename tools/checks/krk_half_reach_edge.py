"""Compare full-game bounds and independently check phase one of the Reach the edge trial."""
import argparse
from collections import Counter
import json
from pathlib import Path

import chess


def read_graph(path, identity):
    roots = {}
    build = {}
    with path.open(encoding="utf-8") as stream:
        assert stream.readline().strip() == f"source\t{identity}"
        assert stream.readline().strip() == "method\tKRK half-board"
        moves = None
        for line in stream:
            row = line.rstrip("\n").split("\t")
            if row[0] == "node":
                assert row[3] == "0" and row[4] != "-"
                if row[2] == "1":
                    roots[row[5]] = int(row[4])
                moves = None
                if "phase: Build " in row[6]:
                    assert row[5] not in build
                    build[row[5]] = moves = set()
            elif row[0] == "edge" and moves is not None:
                moves.add((row[3], row[6].split()[0]))
    assert len(roots) == 175168
    return roots, build


def on_edge(square):
    return chess.square_rank(square) in (0, 7) or chess.square_file(square) in (0, 7)


def phase_one(fen):
    board = chess.Board(fen)
    king, black = board.king(chess.WHITE), board.king(chess.BLACK)
    rook, = board.pieces(chess.ROOK, chess.WHITE)
    moves = [m for m in board.legal_moves if m.from_square == rook]
    unattacked = [m for m in moves if chess.square_distance(m.to_square, black) > 1]
    safe = [m for m in moves if m in unattacked or chess.square_distance(m.to_square, king) == 1]
    cages = set()
    for coordinate in (chess.square_rank, chess.square_file):
        white_line, black_line = coordinate(king), coordinate(black)
        near, far = sorted((white_line, black_line))
        candidates = [m for m in safe if near < coordinate(m.to_square) < far]
        if candidates:
            closest = min(abs(coordinate(m.to_square) - black_line) for m in candidates)
            cages.update((m.uci(), "1.1") for m in candidates
                         if abs(coordinate(m.to_square) - black_line) == closest)
    if cages:
        return cages
    if not on_edge(rook):
        choices = {(m.uci(), "1.2") for m in unattacked if on_edge(m.to_square)}
        assert choices, fen
        return choices
    rule = "1.4" if chess.BB_SQUARES[rook] & chess.BB_CORNERS else "1.3"
    return {(m.uci(), rule) for m in unattacked if chess.BB_SQUARES[m.to_square] & chess.BB_CORNERS}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("current_graph", type=Path)
    parser.add_argument("proposed_graph", type=Path)
    args = parser.parse_args()
    current, current_build = read_graph(args.current_graph, "c2ae5cb5aed561e8")
    proposed, proposed_build = read_graph(args.proposed_graph, "cc5cd34aceb4d056")
    assert current.keys() == proposed.keys() and current_build.keys() == proposed_build.keys()
    for fen, choices in proposed_build.items():
        assert choices == phase_one(fen), fen

    def measures(roots):
        maximum = max(roots.values())
        return {"starts": len(roots), "sum_white_moves": sum(roots.values()),
                "mean_white_moves": sum(roots.values()) / len(roots), "maximum": maximum,
                "starts_at_maximum": sum(d == maximum for d in roots.values())}

    print(json.dumps({
        "current": measures(current), "proposed": measures(proposed),
        "change_in_longest_line_by_start": dict(sorted(Counter(
            proposed[fen] - depth for fen, depth in current.items()).items())),
        "proposed_phase_one_states_checked": len(proposed_build),
    }, indent=2))


if __name__ == "__main__":
    main()
