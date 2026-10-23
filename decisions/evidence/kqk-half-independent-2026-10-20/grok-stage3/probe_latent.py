"""Find legal positions where the two approach-square formulas disagree.

This does not change either selector. It asks whether that disagreement is
the rule the frozen selector actually plays.
"""

import chess
import sys

sys.path.insert(0, r"C:\temp\grok-kqk-half-board")
from kqk_half_board import (
    FILE_PLAY,
    RANK_PLAY,
    approach_square,
    file_cage_depth,
    rank_cage_depth,
    scan_phase3,
    Memory,
    king_distance,
)

examples = []
checked = 0
disagree = 0
fires_rule_6 = 0
for wk in range(64):
    for wq in range(64):
        if wq == wk:
            continue
        for bk in range(64):
            if bk == wk or bk == wq:
                continue
            if king_distance(wk, bk) < 2:
                continue
            board = chess.Board(None)
            board.set_piece_at(wk, chess.Piece.from_symbol("K"))
            board.set_piece_at(wq, chess.Piece.from_symbol("Q"))
            board.set_piece_at(bk, chess.Piece.from_symbol("k"))
            board.turn = chess.WHITE
            if not board.is_valid():
                continue
            for axis, depth_fn, start in (
                (RANK_PLAY, rank_cage_depth, "FR1"),
                (FILE_PLAY, file_cage_depth, "FF1"),
            ):
                if depth_fn(wk, bk, wq) is None:
                    continue
                checked += 1
                mine = approach_square(wk, wq, bk, axis)
                # Author half.rs names the neighboring line and a one-step
                # lateral offset, with no knight-move test.
                queen_c = (chess.square_rank(wq) if axis == RANK_PLAY else chess.square_file(wq))
                white_c = (chess.square_rank(wk) if axis == RANK_PLAY else chess.square_file(wk))
                black_l = (chess.square_file(bk) if axis == RANK_PLAY else chess.square_rank(bk))
                if white_c < queen_c:
                    approach_c = queen_c - 1
                elif white_c > queen_c:
                    approach_c = queen_c + 1
                else:
                    approach_c = None
                author = None
                if approach_c is not None and 0 <= approach_c <= 7:
                    lateral = black_l + (1 if black_l <= 3 else -1)
                    if 0 <= lateral <= 7:
                        if axis == RANK_PLAY:
                            author = chess.square(lateral, approach_c)
                        else:
                            author = chess.square(approach_c, lateral)
                if mine == author:
                    continue
                disagree += 1
                found = scan_phase3(board, Memory(), axis, start)
                rules = sorted({item.rule for item in found})
                if any(rule.endswith("6") for rule in rules):
                    fires_rule_6 += 1
                if len(examples) < 6:
                    examples.append(
                        {
                            "fen": board.fen(),
                            "axis": axis,
                            "independent_square": None if mine is None else chess.square_name(mine),
                            "author_formula_square": None
                            if author is None
                            else chess.square_name(author),
                            "phase3_rules": rules,
                            "moves": [item.uci for item in found],
                        }
                    )

print("cage scans", checked)
print("formula disagreements", disagree)
print("disagreements whose played rule is 6", fires_rule_6)
for item in examples:
    print(item)
