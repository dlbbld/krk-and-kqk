"""Checks derived from the written KQK half-board rules. Not the author's suite."""

import json
import subprocess
import unittest

import chess

from kqk_half_board import (
    CORNERS,
    EDGE_NEXT_TO_CORNER,
    Memory,
    PositionError,
    approach_square,
    file_cage_depth,
    opposition_either,
    opposition_on,
    outside_corner_rectangle,
    rank_cage_depth,
    select_moves,
    step_towards,
)


def board(wk: str, wq: str, bk: str) -> chess.Board:
    result = chess.Board(None)
    result.set_piece_at(chess.parse_square(wk), chess.Piece.from_symbol("K"))
    result.set_piece_at(chess.parse_square(wq), chess.Piece.from_symbol("Q"))
    result.set_piece_at(chess.parse_square(bk), chess.Piece.from_symbol("k"))
    result.turn = chess.WHITE
    if not result.is_valid():
        raise AssertionError(f"test position is not legal: {result.fen()}")
    return result


def ucis(found) -> list[str]:
    return [c.uci for c in found]


class Definitions(unittest.TestCase):
    def test_spec_cage_depths(self):
        # Queen on rank 7, black king on rank 8, white king on the other side: depth one.
        self.assertEqual(
            rank_cage_depth(chess.parse_square("a1"), chess.parse_square("h8"), chess.parse_square("d7")),
            1,
        )
        # Queen on the g-file, black king on the h-file: depth one.
        self.assertEqual(
            file_cage_depth(chess.parse_square("a1"), chess.parse_square("h4"), chess.parse_square("g5")),
            1,
        )
        # Depth counts every rank on Black's side, out to the edge, not only the gap to the king.
        # Queen rank 4, black rank 6, white rank 1: black's side is ranks 5 through 8.
        self.assertEqual(
            rank_cage_depth(chess.parse_square("a1"), chess.parse_square("d6"), chess.parse_square("b4")),
            4,
        )
        # Same side, or a king on the queen's line: no cage.
        self.assertIsNone(
            rank_cage_depth(chess.parse_square("a2"), chess.parse_square("h8"), chess.parse_square("d1"))
        )
        self.assertIsNone(
            file_cage_depth(chess.parse_square("d4"), chess.parse_square("d8"), chess.parse_square("d5"))
        )

    def test_opposition_orientation(self):
        a5, a7, c5 = map(chess.parse_square, ("a5", "a7", "c5"))
        self.assertTrue(opposition_on(a5, a7, "rank"))
        self.assertFalse(opposition_on(a5, a7, "file"))
        self.assertTrue(opposition_on(a5, c5, "file"))
        self.assertFalse(opposition_on(a5, c5, "rank"))
        self.assertTrue(opposition_either(a5, a7))
        self.assertFalse(opposition_either(a5, chess.parse_square("b6")))
        # Adjacent kings have no square between them.
        self.assertFalse(opposition_either(a5, chess.parse_square("a6")))

    def test_corner_table_matches_the_spec(self):
        expected = {
            "a8": {("d7", "b6", "b7"), ("b5", "c7", "b7")},
            "h8": {("e7", "g6", "g7"), ("g5", "f7", "g7")},
            "a1": {("d2", "b3", "b2"), ("b4", "c2", "b2")},
            "h1": {("e2", "g3", "g2"), ("g4", "f2", "g2")},
        }
        z3_expected = {"a8": "c6", "h8": "f6", "a1": "c3", "h1": "f3"}
        for name, rows in expected.items():
            data = CORNERS[name]
            got = {
                (chess.square_name(s.lock), chess.square_name(s.support), chess.square_name(data["mate"]))
                for s in data["setups"]
            }
            self.assertEqual(got, rows)
            self.assertEqual({chess.square_name(s.z3) for s in data["setups"]}, {z3_expected[name]})
            origins = {chess.square_name(s.origin) for s in data["setups"]}
            # Origins are the two knight-distance squares of that corner.
            corner = data["square"]
            self.assertEqual(len(origins), 2)
            for setup in data["setups"]:
                self.assertTrue(
                    abs(chess.square_file(setup.origin) - chess.square_file(setup.lock))
                    + abs(chess.square_rank(setup.origin) - chess.square_rank(setup.lock))
                    == 1
                )
                self.assertEqual(
                    max(
                        abs(chess.square_file(setup.origin) - chess.square_file(corner)),
                        abs(chess.square_rank(setup.origin) - chess.square_rank(corner)),
                    ),
                    2,
                )

    def test_support_square_is_outside_the_rectangle(self):
        # Queen on d7, corner a8: support b6 is one rank beyond the queen, still on a file of the rectangle.
        self.assertTrue(
            outside_corner_rectangle(
                chess.parse_square("b6"), chess.parse_square("d7"), chess.parse_square("a8")
            )
        )
        self.assertFalse(
            outside_corner_rectangle(
                chess.parse_square("c8"), chess.parse_square("d7"), chess.parse_square("a8")
            )
        )
        # Queen on b5, corner a8: support c7 is one file beyond the queen.
        self.assertTrue(
            outside_corner_rectangle(
                chess.parse_square("c7"), chess.parse_square("b5"), chess.parse_square("a8")
            )
        )

    def test_approach_square_exists_only_on_a_knight_move(self):
        e6 = approach_square(
            chess.parse_square("a2"), chess.parse_square("d7"), chess.parse_square("d8"), "rank"
        )
        self.assertEqual(chess.square_name(e6), "e6")
        # Black on e8 (e--h): towards the a-file, so d6.
        d6 = approach_square(
            chess.parse_square("a2"), chess.parse_square("d7"), chess.parse_square("e8"), "rank"
        )
        self.assertEqual(chess.square_name(d6), "d6")
        # Cage still deep: the rank next to the queen is not a knight move from Black.
        self.assertIsNone(
            approach_square(
                chess.parse_square("a2"), chess.parse_square("d4"), chess.parse_square("d8"), "rank"
            )
        )
        # File-play mirror of the d8/d7/e6 case: black's rank is 8 (high half), towards rank 1.
        # Queen file d, white king on the h-file, approach file is e. Black on d8.
        # |file gap| from d to e is 1, so the rank offset is 2 toward rank 1: e6.
        mirrored = approach_square(
            chess.parse_square("h5"), chess.parse_square("d5"), chess.parse_square("a5"), "file"
        )
        # White file h > queen file d, approach file is e.
        # Black on a5, ranks 5--8, direction toward rank 1.
        # File gap a to e is 4, not 1 or 2, so no square. Use a black king one file past the queen.
        close = approach_square(
            chess.parse_square("e4"), chess.parse_square("d4"), chess.parse_square("c4"), "file"
        )
        # Queen d4, white on e (approach file e? white file e > d, approach = e.
        # Black c4 is on the OTHER side. File gap from c to e is 2. Rank offset 1.
        # Black rank 4 is ranks 1--4, towards rank 8, so rank 5. Square e5.
        self.assertEqual(chess.square_name(close), "e5")
        self.assertIsNone(mirrored)

    def test_step_towards_stays_off_the_queen_line(self):
        dest = step_towards(
            chess.parse_square("a2"),
            chess.parse_square("e6"),
            chess.parse_square("d7"),
            "rank",
        )
        self.assertEqual(chess.square_name(dest), "b3")


class PhaseZero(unittest.TestCase):
    def test_z2_examples_for_every_corner(self):
        cases = (
            ("e2", "c7", "a8", "c7d7"),
            ("e2", "b6", "a8", "b6b5"),
            ("e2", "f7", "h8", "f7e7"),
            ("e2", "g6", "h8", "g6g5"),
            ("e4", "c2", "a1", "c2d2"),
            ("e4", "b3", "a1", "b3b4"),
            ("e4", "f2", "h1", "f2e2"),
            ("e4", "g3", "h1", "g3g4"),
        )
        for wk, wq, bk, uci in cases:
            found = select_moves(board(wk, wq, bk))
            self.assertEqual(ucis(found), [uci], msg=f"{wq} {bk}")
            self.assertEqual(found[0].rule, "Z2")
            self.assertEqual(found[0].state.corner, bk)
            self.assertEqual(found[0].state.next_rule, "Z5")

    def test_z3_a8_and_state_continues_at_z4(self):
        found = select_moves(board("d7", "c7", "a8"))
        self.assertEqual(ucis(found), ["c7c6"])
        self.assertEqual(found[0].rule, "Z3")
        self.assertEqual(found[0].state.next_rule, "Z4")

        found = select_moves(board("b5", "b6", "a8"))
        self.assertEqual(ucis(found), ["b6c6"])
        self.assertEqual(found[0].rule, "Z3")

    def test_z4_continuation_is_not_rederived_from_a_fresh_start(self):
        # After Z3, Qc6 checks a king left on a8, so Black has replied (here, to a7).
        # The corner remembered at the start of the phase is still a8.
        position = board("d7", "c6", "a7")
        continued = select_moves(position, Memory(next_rule="Z4", corner="a8"))
        self.assertEqual(ucis(continued), ["c6b5"])
        self.assertEqual(continued[0].rule, "Z4")
        self.assertEqual(continued[0].state.next_rule, "Z5")
        self.assertEqual(continued[0].state.corner, "a8")

        fresh = select_moves(position)
        self.assertTrue(fresh)
        self.assertTrue(all("Z" not in c.rule for c in fresh))
        self.assertTrue(all(c.state.direction == "file" for c in fresh))

    def test_z5_tie_and_already_on_the_support_square(self):
        # Queen on d7, king on e2, remembered corner a8. Two king steps share the minimum distance.
        approaching = select_moves(board("e2", "d7", "a8"), Memory(next_rule="Z5", corner="a8"))
        self.assertEqual(ucis(approaching), ["e2d3", "e2e3"])
        self.assertTrue(all(c.rule == "Z5" for c in approaching))
        self.assertTrue(all(c.state.next_rule == "Z5" for c in approaching))

        # King already on b6: Z5 makes no move and Z6 mates.
        finishing = select_moves(board("b6", "d7", "a8"), Memory(next_rule="Z5", corner="a8"))
        self.assertEqual(len(finishing), 1)
        self.assertEqual(finishing[0].rule, "Z5->Z6")
        self.assertEqual(finishing[0].uci, "d7b7")
        self.assertTrue(finishing[0].checkmate)

        # The same pieces with no continuation are not phase zero: the queen is not at knight distance.
        fresh = select_moves(board("b6", "d7", "a8"))
        self.assertTrue(all(not c.rule.startswith("Z") for c in fresh))

    def test_z1_returns_every_mating_move(self):
        position = board("c8", "b2", "a8")
        found = select_moves(position)
        self.assertGreaterEqual(len(found), 2)
        self.assertTrue(all(c.rule == "Z1" for c in found))
        self.assertTrue(all(c.checkmate for c in found))
        self.assertIn("b2b7", ucis(found))
        self.assertIn("b2b8", ucis(found))
        # A non-mating queen move is legal and is not a candidate.
        self.assertIn(chess.Move.from_uci("b2b3"), position.legal_moves)
        self.assertNotIn("b2b3", ucis(found))


class PhaseOne(unittest.TestCase):
    def test_b1_smallest_rank_cage_and_tied_squares(self):
        # Kings on the c-file. Only a rank cage can be built. Smallest depth is queen rank 7.
        # From a1 the queen reaches a7 and g7.
        found = select_moves(board("c1", "a1", "c8"))
        self.assertEqual(ucis(found), ["a1a7", "a1g7"])
        self.assertTrue(all(c.rule == "B1" for c in found))
        self.assertTrue(all(c.state.next_rule == "PHASE2" for c in found))

    def test_b1_drops_knight_distance_from_a_cornered_king(self):
        # c7 is a depth-1 cage square and a knight move from a8. f7 is the other depth-1 square.
        found = select_moves(board("b4", "c4", "a8"))
        self.assertEqual(ucis(found), ["c4f7"])
        self.assertNotIn("c4c7", ucis(found))

    def test_b1_keeps_a_guarded_square_the_black_king_attacks(self):
        # The only cage is the b-file. b1 is attacked by the black king and adjacent
        # to the white king, so the guard exception keeps it beside b2 and b3.
        found = select_moves(board("a1", "a2", "c1"))
        self.assertEqual(ucis(found), ["a2b1", "a2b2", "a2b3"])

    def test_b2_when_the_only_cage_square_is_attacked(self):
        # Only rank 2 lies between the kings. From d7 the queen's only move there
        # is d2, which the black king attacks and the white king does not guard.
        found = select_moves(board("b1", "d7", "c3"))
        self.assertEqual(
            ucis(found),
            ["d7a4", "d7a7", "d7c8", "d7d8", "d7e8", "d7h3", "d7h7"],
        )
        self.assertTrue(all(c.rule == "B2" and c.state.next_rule == "AFTER_B2" for c in found))

    def test_b3_when_the_queen_is_already_on_an_empty_edge(self):
        # Queen on the empty h-file, so B2 does not apply. The only cage square
        # she can reach is b3, attacked and unguarded.
        found = select_moves(board("a1", "h3", "c2"))
        self.assertEqual(ucis(found), ["h3h1", "h3h8"])
        self.assertTrue(all(c.rule == "B3" and c.state.next_rule == "B1" for c in found))

    def test_b4_leaves_a_corner_when_the_king_blocks_one_corner(self):
        # Queen on a1. The white king blocks a1-h1. c3 is the cage square she can
        # reach, and the black king attacks it.
        found = select_moves(board("b1", "a1", "d2"))
        self.assertEqual(ucis(found), ["a1a8", "a1h8"])
        self.assertTrue(all(c.rule == "B4" and c.state.next_rule == "B1" for c in found))

    def test_after_b2_rechecks_the_cage(self):
        # Black's reply left a cage: enter phase two.
        with_cage = select_moves(board("a1", "b4", "h8"), Memory(next_rule="AFTER_B2"))
        self.assertTrue(with_cage)
        self.assertTrue(all(c.rule.startswith("S") for c in with_cage))

        # No cage: continue at B1, which on this position is the a7/g7 pair.
        without = select_moves(board("c1", "a1", "c8"), Memory(next_rule="AFTER_B2"))
        self.assertEqual(ucis(without), ["a1a7", "a1g7"])
        self.assertTrue(all(c.rule == "B1" for c in without))


class PhaseThree(unittest.TestCase):
    def test_direction_choice_and_both_branches_when_both_cages_exist(self):
        only_rank = select_moves(board("a1", "b4", "a8"))
        self.assertTrue(only_rank)
        self.assertTrue(all(c.rule.startswith("S1->") for c in only_rank))
        self.assertTrue(all(c.state.direction == "rank" for c in only_rank))

        both = select_moves(board("a1", "d5", "h8"))
        self.assertTrue(any(c.state.direction == "rank" for c in both))
        self.assertTrue(any(c.state.direction == "file" for c in both))
        self.assertTrue(all(c.rule.startswith("S3->") for c in both))

    def test_fr2_when_the_tightening_square_is_attacked(self):
        # Only a3 and b3 would tighten the rank cage, and the black king attacks both.
        found = select_moves(board("a1", "a2", "b4"))
        self.assertEqual(ucis(found), ["a2h2"])
        self.assertEqual(found[0].rule, "S1->FR2")
        self.assertEqual(found[0].state.next_rule, "FR1")
        self.assertEqual(found[0].state.direction, "rank")

    def test_fr4_special_check_picks_the_square_farther_from_blacks_file(self):
        found = select_moves(
            board("a5", "c6", "a7"),
            Memory(next_rule="FR1", direction="rank"),
        )
        self.assertEqual(ucis(found), ["c6d7"])
        self.assertEqual(found[0].rule, "FR4")
        self.assertEqual(found[0].state.next_rule, "FR6")

    def test_fr6_approaches_and_fr7_waits_when_the_king_is_already_there(self):
        approaching = select_moves(
            board("a2", "b7", "d8"),
            Memory(next_rule="FR1", direction="rank"),
        )
        self.assertEqual(ucis(approaching), ["a2b3"])
        self.assertEqual(approaching[0].rule, "FR6")
        self.assertIn("e6", approaching[0].detail)
        self.assertEqual(approaching[0].state.next_rule, "FR1")

        waiting = select_moves(
            board("e6", "b7", "d8"),
            Memory(next_rule="FR1", direction="rank"),
        )
        self.assertEqual(ucis(waiting), ["b7h7"])
        self.assertEqual(waiting[0].rule, "FR7")

    def test_file_rules_match_the_rank_rules_after_transposing_the_board(self):
        pairs = (
            (("a1", "a2", "b4"), "FR1", "a2h2", "FR2"),
            (("a5", "c6", "a7"), "FR1", "c6d7", "FR4"),
            (("a2", "b7", "d8"), "FR1", "a2b3", "FR6"),
            (("e6", "b7", "d8"), "FR1", "b7h7", "FR7"),
        )
        for (wk, wq, bk), start, uci, rule in pairs:
            original = select_moves(board(wk, wq, bk), Memory(next_rule=start, direction="rank"))
            transposed = select_moves(
                transpose(board(wk, wq, bk)),
                Memory(next_rule="FF" + start[2:], direction="file"),
            )
            self.assertEqual(ucis(original), [uci])
            self.assertEqual(original[0].rule, rule)
            self.assertEqual(ucis(transposed), [transpose_uci(uci)])
            self.assertEqual(transposed[0].rule, "FF" + rule[2:])
            self.assertEqual(transposed[0].state.direction, "file")

    def test_edge_next_to_corner_squares_are_the_eight_orthogonal_neighbors(self):
        names = {chess.square_name(sq) for sq in EDGE_NEXT_TO_CORNER}
        self.assertEqual(names, {"a7", "b8", "h7", "g8", "a2", "b1", "h2", "g1"})


class Command(unittest.TestCase):
    def test_cli_prints_the_rule_and_the_memory(self):
        position = board("e2", "c7", "a8")
        completed = subprocess.run(
            ["python", "kqk_half_board.py", "--fen", position.fen()],
            check=False,
            capture_output=True,
            text=True,
        )
        self.assertEqual(completed.returncode, 0, completed.stderr)
        self.assertIn("Z2", completed.stdout)
        self.assertIn("c7d7", completed.stdout)
        self.assertIn('"next_rule":"Z5"', completed.stdout)
        self.assertIn('"corner":"a8"', completed.stdout)
        # The printed memory is what the next White turn uses, after this move.
        for line in completed.stdout.splitlines():
            if line.startswith("   state: "):
                memory = json.loads(line.split("state: ", 1)[1])
                break
        else:
            self.fail("no state line")
        # Black is still on a8; the queen is now on the cage lock and it is White to move.
        again = select_moves(board("e2", "d7", "a8"), Memory(**memory))
        self.assertEqual(ucis(again), ["e2d3", "e2e3"])
        self.assertTrue(all(c.rule == "Z5" for c in again))

    def test_cli_rejects_black_already_in_check(self):
        illegal = chess.Board(None)
        illegal.set_piece_at(chess.parse_square("a1"), chess.Piece.from_symbol("K"))
        illegal.set_piece_at(chess.parse_square("d7"), chess.Piece.from_symbol("Q"))
        illegal.set_piece_at(chess.parse_square("d8"), chess.Piece.from_symbol("k"))
        illegal.turn = chess.WHITE
        with self.assertRaises(PositionError):
            select_moves(illegal)


def transpose(position: chess.Board) -> chess.Board:
    result = chess.Board(None)
    for sq, piece in position.piece_map().items():
        result.set_piece_at(chess.square(chess.square_rank(sq), chess.square_file(sq)), piece)
    result.turn = chess.WHITE
    return result


def transpose_uci(uci: str) -> str:
    def one(square: str) -> str:
        sq = chess.parse_square(square)
        return chess.square_name(chess.square(chess.square_rank(sq), chess.square_file(sq)))

    return one(uci[0:2]) + one(uci[2:4])


if __name__ == "__main__":
    unittest.main()
