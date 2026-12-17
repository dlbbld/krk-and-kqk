"""Longest remaining method game (White moves) from chosen positions, push None (phase one)."""
import chess
import common
from common import kp
import longest
_, length, _ = common.solved()
START = "8/8/8/8/8/8/2k5/K2R4 w - - 0 1"
for name, moves in [("start", ""), ("after 1.Rh1 Kd3", "Rh1 Kd3"),
                    ("after 1.Rf1 Kb3 2.Kb1 Kc3 3.Rf8 Kb3 4.Rc8 Ka3", "Rf1 Kb3 Kb1 Kc3 Rf8 Kb3 Rc8 Ka3"),
                    ("after 1.Rf1 Kb3 2.Kb1 Kc3 3.Rf8 Kb3 4.Rc8 Kb4", "Rf1 Kb3 Kb1 Kc3 Rf8 Kb3 Rc8 Kb4"),
                    ("after 1.Rf1 Kb3 2.Kb1 Kc3 3.Rf8 Kb3 4.Ra8 Kc3", "Rf1 Kb3 Kb1 Kc3 Rf8 Kb3 Ra8 Kc3"),
                    ("after 1.Rf1 Kb3 2.Kb1 Kc3 3.Rf8 Kb3 (before move 4)", "Rf1 Kb3 Kb1 Kc3 Rf8 Kb3")]:
    b = chess.Board(START)
    for m in moves.split():
        b.push_san(m)
    s = kp.state_of(b, None)
    played = b.fullmove_number - 1
    L = length[s]
    # longest game from here, with Black's king at push start
    sq, p2, tot, kind = longest.walk(s)
    print(f"{name}: remaining {L}, total {played + L}; push starts with Black king "
          f"{chess.square_name(sq) if sq is not None else None}, phase two {p2} ({kind}) | {b.fen()}")
