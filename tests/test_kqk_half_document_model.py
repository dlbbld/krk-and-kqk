"""The KQK half-board document model: its chess mechanics and the text's examples.

The complete comparison with the controller is a live check
(tools/live_checks.py --only kqk-half-document-model). These tests need no
build: they compare the model's own move generation with python-chess and
replay every worked example the instruction text gives.
"""
import sys
import unittest
from pathlib import Path

import chess

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools" / "checks"))
import kqk_half_document_model as model  # noqa: E402


def squares(king, queen, black):
    return model.parse(king), model.parse(queen), model.parse(black)


def board(k, q, b, white_to_move=True):
    position = chess.Board(None)
    position.set_piece_at(k, chess.Piece(chess.KING, chess.WHITE))
    position.set_piece_at(q, chess.Piece(chess.QUEEN, chess.WHITE))
    position.set_piece_at(b, chess.Piece(chess.KING, chess.BLACK))
    position.turn = chess.WHITE if white_to_move else chess.BLACK
    return position


def played(moves):
    return sorted(model.name(a) + model.name(t) for a, t in moves)


class Mechanics(unittest.TestCase):
    def test_moves_agree_with_python_chess_on_a_spread_of_positions(self):
        compared = 0
        for index in range(0, 64 ** 3, 37):
            k, q, b = index % 64, index // 64 % 64, index // 4096
            if len({k, q, b}) < 3:
                continue
            position = board(k, q, b)
            if not position.is_valid():
                continue
            compared += 1
            white = {m.uci() for m in position.legal_moves}
            mine = {model.name(q) + model.name(t) for t in model.queen_moves(k, q, b)}
            mine |= {model.name(k) + model.name(t) for t in model.king_moves(k, q, b)}
            self.assertEqual(mine, white, position.fen())
            for move in position.legal_moves:
                after = position.copy()
                after.push(move)
                nk, nq = (move.to_square, q) if move.from_square == k else (k, move.to_square)
                replies = {model.name(b) + model.name(t) for t in model.black_replies(nk, nq, b)}
                self.assertEqual(replies, {m.uci() for m in after.legal_moves}, after.fen())
                self.assertEqual(model.in_check(nk, nq, b), after.is_check(), after.fen())
        self.assertGreater(compared, 3000)


class TextExamples(unittest.TestCase):
    """Each case quotes an example from docs/methods/kqk-half-board-method.md."""

    def rule(self, placement, axis, label, moves):
        k, q, b = squares(*placement)
        self.assertEqual((model.phase_two(k, q, b, axis)[0], played(model.phase_two(k, q, b, axis)[1])),
                         (label, sorted(moves)), placement)

    def test_phase_one_examples(self):
        k, q, b = squares("d8", "c7", "a8")
        self.assertTrue(model.phase_one_entry(k, q, b))
        self.assertEqual(model.phase_one(k, q, b),
                         ("1.1", [(q, model.parse(s)) for s in ("c1", "c2", "c3", "c4", "c5", "c6", "c8")]))
        k, q, b = squares("c4", "g4", "a4")
        label, moves = model.phase_one(k, q, b)
        self.assertEqual(label, "1.2")
        self.assertIn("g4h4", played(moves))
        for reply in ("a3", "a5"):
            k, q, b = squares("c4", "h4", reply)
            self.assertEqual((model.phase_one(k, q, b)[0], played(model.phase_one(k, q, b)[1])),
                             ("1.3", ["h4h1", "h4h8"]))

    def test_blacks_reply_to_1_2_can_create_the_half_cage(self):
        k, q, b = squares("b1", "d7", "c3")
        label, moves = model.phase_one(k, q, b)
        self.assertEqual(label, "1.2")
        self.assertIn("d7h3", played(moves))
        k, q, b = squares("b1", "h3", "b4")
        self.assertTrue(model.valid_cage(k, q, b, "R"))
        gaps = {}
        self.assertTrue(all(after == "R" for _, _, after in model.choices("after 1.2", k, q, b, gaps)))

    def test_both_half_cages_permit_either_direction(self):
        k, q, b = squares("a1", "c3", "e4")
        self.assertTrue(model.valid_cage(k, q, b, "R") and model.valid_cage(k, q, b, "F"))
        self.assertFalse(model.phase_one_entry(k, q, b))
        self.assertEqual({after for _, _, after in model.choices("start", k, q, b, {})}, {"R", "F"})

    def test_tightening_examples(self):
        self.rule(("a1", "c5", "a8"), "R", "2.R1", ["c5e7"])
        self.rule(("a1", "a5", "b8"), "R", "2.R1", ["a5a6"])

    def test_crossing_example(self):
        self.rule(("b3", "a4", "b6"), "R", "2.R2", ["a4c4"])

    def test_check_examples(self):
        self.rule(("a5", "c6", "a7"), "R", "2.R3", ["c6d7"])
        self.rule(("d8", "c6", "b8"), "F", "2.F3", ["c6b5"])
        self.rule(("e4", "g5", "e6"), "R", "2.R4", ["g5g6"])

    def test_check_push_examples(self):
        self.rule(("c3", "f4", "d5"), "R", "2.R5", ["f4f5"])
        self.rule(("b6", "e7", "c8"), "R", "2.R5", ["e7e8"])
        k, q, b = squares("b6", "e8", "c8")
        self.assertTrue(model.in_check(k, q, b) and not model.black_replies(k, q, b))
        self.rule(("d3", "a4", "c5"), "R", "2.R5", ["a4a5"])

    def test_queen_to_knight_distance_examples(self):
        self.rule(("d3", "a4", "e5"), "R", "2.R6", ["a4g4"])
        self.rule(("d1", "f4", "a5"), "R", "2.R6", ["f4c4"])
        self.rule(("b2", "d4", "e8"), "F", "2.F6", ["d4d6"])

    def test_king_approach_example(self):
        self.rule(("a1", "c7", "e8"), "R", "2.R7", ["a1b2"])

    def test_wait_examples(self):
        self.rule(("d2", "c3", "e4"), "R", "2.R8", ["c3d3"])
        self.rule(("c6", "e7", "b8"), "R", "2.R8", ["e7d7"])
        self.rule(("c3", "d2", "b1"), "R", "2.R8", ["d2h2"])


if __name__ == "__main__":
    unittest.main()
