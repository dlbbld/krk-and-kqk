"""Example and symmetry checks for the general King-Pursuit cut experiment."""
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

import chess

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools/checks"))
import krk_king_pursuit_general_experiment as trial


class GeneralCut(unittest.TestCase):
    def replay(self, start, text):
        """Translate the same moves through all eight board symmetries."""
        board = trial.base.position(*start[:3])
        for orientation in trial.base.PUSHES:
            def transform(square):
                return trial.base.square_at(chess.square_file(square), chess.square_rank(square),
                                           orientation)

            source = board.copy()
            target = trial.base.position(*map(transform, start[:3]))
            mode = None
            for token in text.split():
                m = source.push_san(token)
                move = chess.Move(transform(m.from_square), transform(m.to_square))
                self.assertIn(move, target.legal_moves)
                if target.turn == chess.WHITE:
                    a, r, b, _ = trial.base.state_of(target, mode)
                    label, moves = trial.rule_moves(a, r, b, mode)
                    after = (move.to_square, r) if move.from_square == a else (a, move.to_square)
                    found = [q for x, y, q in moves if (x, y) == after]
                    self.assertTrue(found, (target.fen(), label, token))
                    mode = found[0]
                target.push(move)
            if text.endswith("#"):
                self.assertTrue(target.is_checkmate())

    def test_escape_along_existing_cut(self):
        start = trial.RA2_START
        self.replay(start, "Ra2 Kd1 Kb1 Ke1 Kc1 Kf1 Kd1 Kg1 Ke1 Kh1 Kf2 Kh2 Ra3 Kh1 Rh3#")
        self.replay(start, "Ra2 Kf1 Kb1 Kg1 Kc1 Kh1 Kd1 Kg1 Ke1 Kh1 Kf2 Kh2 Ra3 Kh1 Rh3#")
        visit, check = trial.rh1.solve(trial.rule_moves)
        (move, replies), = trial.rc8.successors(start, trial.rule_moves)
        self.assertEqual(move, (chess.A1, chess.A2, ("E", (1, -1, "rank"))))
        self.assertEqual(visit(start), (8, 0))
        self.assertEqual({s[2]: 1 + visit(s)[0] for s in replies},
                         {chess.D1: 8, chess.F1: 8})
        check()

    def test_existing_cut_boundaries(self):
        # A protected rook and a wider strip keep their existing rules.
        self.assertIsNone(trial.attacked_edge_cage(chess.A1, chess.B2, chess.C1))
        self.assertIsNone(trial.attacked_edge_cage(chess.A1, chess.D2, chess.C3))
        self.assertIsNone(trial.attacked_edge_cage(chess.A1, chess.C2, chess.E1))
        self.replay((chess.A1, chess.B2, chess.C1, None), "Ka2")
        self.replay((chess.A1, chess.D2, chess.C3, None), "Rh2")
        # The rook can also start beyond Black or the king can be off the corner.
        self.replay((chess.A1, chess.D2, chess.C1, None), "Ra2")
        self.replay((chess.B1, chess.E2, chess.F1, None), "Ra2")

    def test_rc1(self):
        self.replay(trial.NEW_START, "Rc1 Ka4 Ka2 Kb4 Rc2 Ka4 Rb2 Ka5 Ka3 Ka6 Ka4 Ka7 "
                                     "Ka5 Ka8 Kb6 Kb8 Rc2 Ka8 Rc8#")
        visit, check = trial.rh1.solve(trial.rule_moves)
        by_reply = {}
        for (a, r, _), children in trial.rc8.successors(trial.NEW_START, trial.rule_moves):
            self.assertEqual((a, r), (chess.A1, chess.C1))
            for state in children:
                by_reply[state[2]] = 1 + visit(state)[0]
        self.assertEqual(by_reply, {chess.A3: 9, chess.A4: 13, chess.B4: 10})
        check()

    def test_rh1(self):
        common = "Rh1 Kc3 Rh4 Kb3 Kb1 Kc3 Kc1 "
        self.replay(trial.rh1.START, common + "Kd3 Kb2 Kd2 Rh3 Ke2 Kc1 Ke1 Rh2 Kf1 Kd1 Kg1 "
                                              "Ra2 Kf1 Rb2 Kg1 Ke1 Kh1 Kf2 Kh2 Rb3 Kh1 Rh3#")
        self.replay(trial.rh1.START, common + "Kb3 Kd2 Kb2 Rh3")
        self.replay(trial.rh1.START, common + "Kd3 Kb2 Kd2 Rh3 Kd1 Rh2")

    def test_rc8_from_the_decision_position(self):
        self.replay(trial.RC8_START, "Rc8 Kb4 Kb2 Kb5 Kb3 Kb6 Kb4 Kb7 Rc1 Kb8 Kb5 "
                                     "Ka8 Ka6 Kb8 Rc2 Ka8 Rc8#")
        self.replay(trial.RC8_START, "Rc8 Ka3 Ka1 Kb3 Rc1 Ka4 Ka2 Kb4 Rc2 Ka5 Rb2")

    def test_four_files(self):
        # With our king near the cut, the d-file can hold Black in e-h.
        s = (chess.F2, chess.B8, chess.E4, None)
        self.assertIn((chess.F2, chess.D8, ("E", (1, 1, "file"))), trial.best_cut(*s[:3]))

    def test_keep_five_file_cage(self):
        start = trial.RE8_START
        self.replay(start, "Re8 Kd3 Kc1 Kc3 Rd8")
        self.replay(start, "Re8 Kd3 Kc1 Kd4 Kc2 Kd5 Kc3 Kd6 Kc4 Kd7 Re1 Kd6 Re2 "
                           "Kd7 Kc5 Kc7 Rd2 Kc8 Kb6 Kb8 Rd8#")
        (move, replies), = trial.rc8.successors(start, trial.rule_moves)
        self.assertEqual(move, (chess.B1, chess.E8, ("E", (-1, 1, "file"))))
        visit, check = trial.rh1.solve(trial.rule_moves)
        self.assertEqual(visit(start), (20, 0))
        self.assertEqual({s[2]: 1 + visit(s)[0] for s in replies},
                         {chess.C3: 16, chess.C4: 18, chess.C5: 17,
                          chess.D3: 20, chess.D5: 19})
        check()

    def test_five_file_entry_boundaries(self):
        for king in (chess.B1, chess.C1):
            for rook, black in [(chess.E4, chess.D5), (chess.E5, chess.D6)]:
                self.replay((king, rook, black, None), "Re8")
        # At d3 the ordinary escape also plays Re8, but starting cage play
        # there would allow ...Kd2, Re7 Kd1, Re8 Kd2 and a repetition.
        self.assertEqual(trial.rule_moves(chess.B1, chess.E2, chess.D3),
                         ("3 rook far away", [(chess.B1, chess.E8, None)]))
        # A king move at 1.3a still comes before the escape at 1.3d.
        self.replay((chess.C1, chess.E3, chess.D4, None), "Kd2")

    def test_fourth_rank_and_return(self):
        start = (chess.A1, chess.D1, chess.E2, None)
        prefix = "Rd4 Ke3 Ra4 Kd2 Ra3 Kc2 Rh3 "
        self.replay(start, prefix + "Kd2 Kb1 Ke2 Kc1 Ke1 Rh2 Kf1 Ra2 Ke1 Rb2 Kf1 "
                                    "Kd1 Kg1 Ke1 Kh1 Kf2 Kh2 Rb3 Kh1 Rh3#")
        self.replay(start, prefix + "Kc1 Rh2 Kd1 Kb1")
        visit, check = trial.rh1.solve(trial.rule_moves)
        self.assertEqual(visit(start)[0], 17)
        check()

    def test_cut_outside_both_kings(self):
        start = (chess.B1, chess.A1, chess.C4, None)
        self.replay(start, "Kc2 Kb4 Rd1 Kc4 Rd2 Kb4 Kb2 Kc4 Rd1 Kb4 Rc1")
        self.replay(start, "Kc2 Kb5 Rd1")
        visit, check = trial.rh1.solve(trial.rule_moves)
        by_reply = {s[2]: 1 + visit(s)[0]
                    for _, replies in trial.rc8.successors(start, trial.rule_moves)
                    for s in replies}
        self.assertEqual(by_reply, {chess.B4: 18, chess.B5: 18, chess.C5: 18,
                                    chess.D4: 18, chess.D5: 19})
        check()

    def test_nearest_safe_cage(self):
        first = (chess.A1, chess.G1, chess.F2, None)
        second = (chess.C1, chess.A4, chess.B5, None)
        prefix = "Rg4 Kf3 Ra4 Ke3 Kb2 Kd3 Rb4 Kd2 Rb3 Kd1 Kb1 Kd2 Ra3 "
        self.replay(first, prefix + "Ke1 Ra2 Kd1 Rb2 Ke1 Kc1 Kf1 Kd1 Kg1 Ke1 Kh1 "
                                    "Kf2 Kh2 Rb3 Kh1 Rh3#")
        self.replay(first, prefix + "Ke2 Kc1 Kf1 Ra2 Ke1 Rb2 Kf1 Kd1 Kg1 Ke1 Kh1 "
                                    "Kf2 Kh2 Rb3 Kh1 Rh3#")
        chase = prefix + "Ke2 Kc1 Kf2 Kd1 Kg2 Ke1 "
        self.replay(first, chase + "Kg1 Ra2 Kh1 Kf2 Kh2 Ra3 Kh1 Rh3#")
        self.replay(first, chase + "Kh1 Kf2 Kh2 Rb3 Kh1 Rh3#")
        self.replay(first, chase + "Kh2 Kf2 Kh1 Rh3#")
        self.replay(first, "Rg4 Kf3 Ra4 Ke3 Kb2 Kd3 Rb4 Ke3 Kc2")
        self.replay(first, "Rg4 Kf3 Ra4 Ke3 Kb2 Ke2 Ra3 Kd2 Rb3 Kd1 Kb1 Kd2 Ra3 Ke2 Kc1")
        self.replay(first, "Rg4 Kf1 Rg3")
        self.replay(second, "Rd4 Kc5 Rd1")
        self.replay(second, "Rd4 Kb6 Kb2")
        visit, check = trial.rh1.solve(trial.rule_moves)
        for start, cut, expected in [
            (first, chess.G4, {chess.F3: 17, chess.E3: 17, chess.E2: 13,
                               chess.F1: 13, chess.E1: 11}),
            (second, chess.D4, {chess.C5: 17, chess.A5: 17, chess.A6: 17,
                                chess.B6: 17, chess.C6: 17}),
        ]:
            self.assertEqual(visit(start), (max(expected.values()), 0))
            (move, replies), = trial.rc8.successors(start, trial.rule_moves)
            self.assertEqual(move[:2], (start[0], cut))
            self.assertEqual({s[2]: 1 + visit(s)[0] for s in replies}, expected)
        check()

    def test_opposition_during_push_on_same_edge(self):
        start = (chess.A1, chess.G1, chess.F2, None)
        prefix = "Rg4 Kf3 Ra4 Kg3 Kb2 Kf3 Kc2 Ke3 Rb4 Kf2 Rb3 Ke2 Ra3 Ke1 Kc1 Ke2 Rb3 Kf1 "
        self.replay(start, prefix + "Kd1 Kf2 Ra3 Kg1 Ke1 Kg2 Rb3 Kg1 Rb2 Kh1 Kf2 Kh2 "
                                    "Rb3 Kh1 Rh3#")
        way = (1, -1, "rank")
        position = (chess.C1, chess.B3, chess.F1, way)
        (move, replies), = trial.rc8.successors(position, trial.rule_moves)
        self.assertEqual(move, (chess.D1, chess.B3, way))
        visit, check = trial.rh1.solve(trial.rule_moves)
        self.assertEqual({s[2]: 10 + visit(s)[0] for s in replies},
                         {chess.F2: 17, chess.G1: 16, chess.G2: 15})
        check()

    def test_only_black_on_edge(self):
        # White must still take opposition when our king is on d2.
        self.replay((chess.D2, chess.A4, chess.G1, None),
                    "Ke1 Kg2 Ra3 Kg1 Ra2 Kh1 Kf2 Kh2 Ra3 Kh1 Rh3#")

    def test_parallel_pursuit(self):
        way = (1, -1, "rank")
        visit, check = trial.rh1.solve(trial.rule_moves)
        for mode in (None, ("fourth", way), ("E", way), way):
            state = (chess.B1, chess.A3, chess.E2, mode)
            (move, replies), = trial.rc8.successors(state, trial.rule_moves)
            self.assertEqual(move, (chess.C1, chess.A3, ("fourth", way)))
            self.assertEqual({s[2]: 8 + visit(s)[0] for s in replies},
                             {chess.E1: 14, chess.F1: 15, chess.F2: 15})
        check()

    def test_keep_edge(self):
        s = (chess.B1, chess.C4, chess.A3, None)
        self.replay(s, "Kc2 Ka2 Ra4#")
        visit, check = trial.rh1.solve(trial.rule_moves)
        self.assertEqual(visit(s)[0], 2)
        check()

    def test_edge_prevents_a_perpendicular_cut(self):
        # Rh4 is safe, but Ka3 is already on the a-file.
        s = (chess.B1, chess.H2, chess.A3)
        self.assertIsNotNone(trial.base.moves(*s).get((chess.B1, chess.H4)))
        self.assertEqual(trial.best_cut(*s), [])

    def test_existing_cut_behind_black(self):
        # With Black away from the edge only the second restriction applies.
        self.assertEqual(trial.best_cut(chess.F2, chess.D1, chess.E4), [])
        self.assertTrue(trial.best_cut(chess.F2, chess.D8, chess.E4))

    def test_repetition_requires_one_path(self):
        # Synthetic graph with identical boards in three different phases.
        a, r, b, _ = trial.NEW_START
        way = trial.base.PUSHES[0]
        first, edge = ("first", way), ("E", way)

        def successors(state, selector):
            for phase in paths.get(state[3], []):
                yield (a, r, phase), [(a, r, b, phase)]

        with patch.object(trial.rc8, "successors", successors):
            paths = {None: [first, edge]}
            visit, check = trial.rh1.solve(trial.rule_moves)
            visit(trial.NEW_START)
            check()
            paths = {None: [first], first: [edge]}
            visit, check = trial.rh1.solve(trial.rule_moves)
            visit(trial.NEW_START)
            with self.assertRaisesRegex(ValueError, "threefold"):
                check()
            # Returning to cage play can revisit a phase in another direction.
            other = ("fourth", trial.base.PUSHES[1])
            paths = {None: [("fourth", way)], ("fourth", way): [other]}
            visit, check = trial.rh1.solve(trial.rule_moves)
            visit(trial.NEW_START)
            with self.assertRaisesRegex(ValueError, "threefold"):
                check()
