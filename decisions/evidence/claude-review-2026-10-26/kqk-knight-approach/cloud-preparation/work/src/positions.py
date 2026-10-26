"""Hand-picked single-position checks (no enumeration).

Each case gives a White-to-move FEN and the method memory (phase and where to
continue). Most memories are stated, not shown reachable from a method game;
reachability is a question for the later measurement stage.

Run: python3 src/positions.py
"""
import kqk_mechanics as M
import kqk_method as K
import play

CASES = [
    ("P1 F1 two moves", "8/8/8/8/5Q2/7K/8/k7 w - - 0 1", "P3", ("rule", "F1"),
     "Black's king in corner a1; queen f4 reaches both d2 and b4."),
    ("P2 F1 two moves", "8/8/3Q4/8/8/8/8/k5K1 w - - 0 1", "P3", ("rule", "F1"),
     "Queen d6 reaches both d2 and b4."),
    ("P3 F1 no move", "8/8/6Q1/8/8/7K/8/k7 w - - 0 1", "P3", ("rule", "F1"),
     "Black's king in corner a1; queen g6 reaches neither lock square."),
    ("P4 F1 move without final cage", "8/8/8/3Q4/8/8/8/k2K4 w - - 0 1", "P3", ("rule", "F1"),
     "Qd2 is the one F1 move, but our king d1 stands inside block a1-d2."),
    ("P5 F2 two moves (queen in a corner)", "7K/8/8/8/8/1k6/8/Q7 w - - 0 1", "P3", ("rule", "F1"),
     "Queen a1 is on two edges; both inward directions reach knight distance."),
    ("P6 F2 no move (path blocked)", "8/6k1/8/6KQ/8/8/8/8 w - - 0 1", "P3", ("rule", "F1"),
     "Queen h5 on the edge, Black g7 at knight distance, our king g5 blocks the rank."),
    ("P7 K3 without one-line cage", "8/8/8/4Q3/5K2/3k4/8/8 w - - 0 1", "P2", ("rule", "K1"),
     "Continue-with-K1 memory; Black's reply has already put the queen at knight distance."),
    ("P8 K3 move gives no final cage", "8/8/8/8/8/6K1/7Q/5k2 w - - 0 1", "P2", ("rule", "K1"),
     "Continue-with-K1 memory; K3 sends the queen to d2 while Black's king is on f1."),
    ("P13 K3 hangs the queen", "8/8/8/8/8/5K2/6Q1/4k3 w - - 0 1", "P2", ("rule", "K1"),
     "Continue-with-K1 memory; K3's only move Qd2+ is adjacent to Black's king and unprotected."),
    ("P9 C1 mate in phase one", "1Q6/8/8/8/8/K7/8/k7 w - - 0 1", "P1", ("rule", "C1"),
     "Continue-with-C1 memory; C1 allows Qb2#, but C1's continuation needs a Black move."),
    ("P10 ZA1 several mates", "8/8/8/8/8/8/8/k1K1Q3 w - - 0 1", None, ("start",),
     "Start position: corner opposition."),
    ("P11 ZB1", "8/8/8/8/8/1QK5/8/k7 w - - 0 1", None, ("start",),
     "Start position: guarded corner mate."),
    ("P12 start in phase three via F2", "8/8/8/8/8/6K1/7Q/5k2 w - - 0 1", None, ("start",),
     "Same squares as P8, but from the start of the method."),
]


def run():
    out = []
    for title, fen, phase, mode, why in CASES:
        out.append(f"### {title}\n\nFEN `{fen}`; memory: phase={phase or '-'}, "
                   f"{K.describe_mode(mode)}. {why}\n")
        g = play.play(fen, "first", "center", max_white=20, phase=phase, mode=mode)
        out.append("```")
        out.append(play.to_text(g))
        out.append("```\n")
    return "\n".join(out)


if __name__ == "__main__":
    print(run())
