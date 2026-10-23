"""Investigate first-move half-board cages, without changing a playing method.

Enumerate all legal KQK White-to-move positions with python-chess. A half-board
cage means that the queen's rank or file strictly separates the kings, exactly
as in the KRK half-board definitions. Check queen capture, stalemate, checkmate
and preservation of that separation after every legal Black reply separately.
This is an availability check, not a proof of a complete mating method.
"""

import argparse
from collections import Counter
from functools import lru_cache
import hashlib
import json
from pathlib import Path
import subprocess
import sys

import chess

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from method_tools import SOURCE_FILES, source_digest


def cages(king, queen, black):
    """Return (axis, depth) for each strict separating line."""
    result = []
    for axis, shift in (("file", 0), ("rank", 3)):
        k, q, b = ((s >> shift) & 7 for s in (king, queen, black))
        if k < q < b:
            result.append((axis, 7 - q))
        elif b < q < k:
            result.append((axis, q))
    return result


def board_at(king, queen, black, turn):
    board = chess.Board(None)
    board.set_piece_at(king, chess.Piece(chess.KING, chess.WHITE))
    board.set_piece_at(queen, chess.Piece(chess.QUEEN, chess.WHITE))
    board.set_piece_at(black, chess.Piece(chess.KING, chess.BLACK))
    board.turn = turn
    return board


@lru_cache(None)
def outcome(king, queen, black):
    board = board_at(king, queen, black, chess.BLACK)
    replies = list(board.legal_moves)
    capture = any(move.to_square == queen for move in replies)
    return ("capture" if capture else "continue" if replies else
            "mate" if board.is_check() else "stalemate"), tuple(
                move.to_square for move in replies)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path,
                        default=ROOT / "target/kqk-half-startup.json")
    args = parser.parse_args()
    commit = subprocess.check_output(
        ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    # Recording requires an exact retained checker and runtime source snapshot.
    for relative in (*SOURCE_FILES, "tools/checks/kqk_half_startup_check.py"):
        retained = subprocess.check_output(
            ["git", "show", f"{commit}:{relative}"], cwd=ROOT)
        assert retained.replace(b"\r\n", b"\n") == (ROOT / relative).read_bytes().replace(b"\r\n", b"\n"), relative
    totals, examples = Counter(), {}

    def example(label, board, moves):
        if label not in examples:
            examples[label] = {"fen": board.fen(), "moves": moves}

    for king in chess.SQUARES:
        for queen in chess.SQUARES:
            if king == queen:
                continue
            for black in chess.SQUARES:
                if black in (king, queen) or chess.square_distance(king, black) <= 1:
                    continue
                board = board_at(king, queen, black, chess.WHITE)
                if not board.is_valid():
                    continue
                totals["starts"] += 1
                prefix = "existing_cage" if cages(king, queen, black) else "no_cage"
                totals[prefix + "_starts"] += 1
                candidates = []
                legal = list(board.legal_moves)
                for move in legal:
                    if move.from_square != queen:
                        continue
                    new_cages = cages(king, move.to_square, black)
                    if not new_cages:
                        continue
                    result, replies = outcome(king, move.to_square, black)
                    candidates.append((move, new_cages, result))
                    totals["cage_moves_" + result] += 1
                    if result in ("continue", "mate"):
                        for axis, _ in new_cages:
                            assert all(any(a == axis for a, _ in
                                           cages(king, move.to_square, reply))
                                       for reply in replies)
                safe = [x for x in candidates if x[2] != "capture"]
                continuing = [x for x in safe if x[2] == "continue"]
                usable = [x for x in safe if x[2] in ("continue", "mate")]
                for label, choices in (("no_geometric_move", candidates),
                                       ("no_safe_move", safe),
                                       ("no_continuing_move", continuing),
                                       ("no_usable_move", usable)):
                    if not choices:
                        totals[prefix + "_" + label] += 1
                        example(prefix + "_" + label, board,
                                [m.uci() + ":" + r for m, _, r in candidates])
                # Literal B1 transplant: keep all smallest safe choices on each
                # axis, independently. Safety alone does not exclude stalemate.
                selected = set()
                for axis in ("rank", "file"):
                    smallest = min((d for _, cs, _ in safe for a, d in cs
                                    if a == axis), default=None)
                    selected.update(m for m, cs, _ in safe
                                    if (axis, smallest) in cs)
                bad = [m.uci() for m, _, r in safe
                       if m in selected and r == "stalemate"]
                if bad:
                    totals[prefix + "_smallest_allows_stalemate"] += 1
                    example(prefix + "_smallest_allows_stalemate", board, bad)
                if not usable:
                    mates = [m.uci() for m in legal if m.from_square == queen
                             and outcome(king, m.to_square, black)[0] == "mate"]
                    if mates:
                        totals[prefix + "_gap_with_non_cage_mate"] += 1
                    else:
                        totals[prefix + "_no_usable_cage_or_queen_mate"] += 1
                        example(prefix + "_no_usable_cage_or_queen_mate", board,
                                [m.uci() + ":" + r for m, _, r in candidates])
                    king_cages = [m.uci() for m in legal if m.from_square == king
                                  and cages(m.to_square, queen, black)
                                  and outcome(m.to_square, queen, black)[0] in ("continue", "mate")]
                    if not mates and not king_cages:
                        totals[prefix + "_no_usable_cage_either_piece_or_queen_mate"] += 1
                        example(prefix + "_no_usable_cage_either_piece_or_queen_mate", board, [])
                # KRK Q1/Q2 starting geometry, irrespective of queen location.
                corner = chess.square_file(black) in (0, 7) and chess.square_rank(black) in (0, 7)
                opposition = (chess.square_file(king) == chess.square_file(black)
                              or chess.square_rank(king) == chess.square_rank(black))
                if corner and opposition and chess.square_distance(king, black) == 2:
                    totals["corner_opposition_starts"] += 1
                    if not any(r == "mate" for _, _, r in candidates):
                        totals["corner_opposition_without_cage_mate"] += 1
                    assert any(m.from_square == queen and
                               outcome(king, m.to_square, black)[0] == "mate" for m in legal)

    assert totals["starts"] == 144508
    result = {
        "scope": "First queen move only; no full-method mating guarantee.",
        "code_and_checker_commit": commit,
        "runtime_source_identity": source_digest(),
        "checker_sha256_lf": hashlib.sha256(Path(__file__).read_text(
            encoding="utf-8").replace("\r\n", "\n").encode()).hexdigest(),
        "python_chess_version": chess.__version__,
        "counts": dict(sorted(totals.items())),
        "examples": examples,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
