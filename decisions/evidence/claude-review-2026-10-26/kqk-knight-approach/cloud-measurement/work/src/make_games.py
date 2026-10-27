"""Regenerate games.md and the single-position log positions.md.
Run from the repository root:  python3 src/make_games.py
"""
import os
import play
import positions

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

GAMES = [
    ("Game 1 — centre start, all four main phases",
     "8/8/8/4k3/8/8/8/3QK3 w - - 0 1", "first", "center",
     "Ordinary start with Black in the centre. Exercises phase one -> two -> three -> four, "
     "a seven-way tie in C1, two-way ties in F3, and a king walk (M1) with ties."),
    ("Game 2 — adversarial ties, K2 repositioning, phase three skipped",
     "8/8/2k5/8/8/5K2/8/Q7 w - - 0 1", "far", "corner",
     "White's ties are broken against progress (queen or king as far from Black's king as the "
     "candidates allow). Black runs to the a8 corner. K1 finds nothing twice, so K2 is used twice; "
     "K1 then creates the final cage directly, so phase three is skipped on entry."),
    ("Game 3 — corner start next to a stalemate square, F4 king march",
     "k7/8/1Q6/1K6/8/8/8/8 w - - 0 1", "first", "center",
     "Black starts in the a8 corner with the queen on b6, a knight's move from the corner: "
     "not a cage by definition, and phase zero B does not apply because our king does not guard b7. "
     "C1's first candidate gives check. Black's reply puts the queen at knight distance, so phase "
     "two is skipped. F3 finds nothing and F4 (king march) is used."),
    ("Game 4 — long defence along the board, F2 invert on an edge",
     "8/8/8/8/8/1k6/8/K1Q5 w - - 0 1", "first", "away",
     "Black runs away from White's king. The first cage is the large a8 cage; the queen follows "
     "with F3 to the h-file edge, F2 turns it inward, and the final cage is at h8. Phase two is "
     "skipped because Black's first reply already stands at knight distance."),
    ("Game 5 — start inside phase three, edge and corner h1",
     "8/8/8/8/8/6K1/7Q/5k2 w - - 0 1", "first", "center",
     "Phases zero, one and two are skipped by their entry conditions. F2 inverts the queen from "
     "the h-file, which changes the cage from corner a1 to corner h1. Black's replies are forced."),
]

BLACK_POLICY_TEXT = {
    "center": "always capture an unprotected queen; otherwise the move nearest the board centre "
              "(king distance to the four centre squares), then the move leaving most free squares, "
              "then alphabetical",
    "corner": "always capture an unprotected queen; otherwise the move nearest any corner, then alphabetical",
    "away": "always capture an unprotected queen; otherwise the move farthest from White's king, "
            "then nearest the centre, then alphabetical",
}


def games_section():
    out = []
    for title, fen, white, black, why in GAMES:
        g = play.play(fen, white, black, 75)
        out.append(f"## {title}\n")
        out.append(why + "\n")
        out.append(f"- White's choice among tied candidates: {g['white_desc']}.")
        out.append(f"- Black's replies (policy `{black}`): {BLACK_POLICY_TEXT[black]}.")
        out.append(f"- Command: `python3 src/play.py --fen \"{fen}\" --white {white} --black {black}`\n")
        out.append(play.to_markdown(g))
        out.append("")
    return "\n".join(out)


INTRO = """# Games

Five complete games produced by the literal implementation (`src/`). Each table row
is one White move: the FEN before it, the method memory used to select it, the
move, the selecting rule, **every** candidate the rule allowed, Black's reply,
and the memory after the reply. "Notes" would show any (*) count other than one,
exit-state failure, instruction gap or DEEP RED continuation mismatch. None
occurred in these five games.

**How the choices were made.** The method never chooses among tied candidates or
for Black. White's tie choice and Black's replies come from fixed reviewer
policies named in each game (defined in `src/play.py`). The starting positions
and policies were picked by hand to exercise:
- phase changes, including phases skipped on entry;
- edges and corners;
- tied choices, including ties broken against progress (Game 2);
- a start next to the corner stalemate squares (Game 3);
- long defence (Games 1 and 4);
- a start inside phase three (Game 5).

**Chess result vs instruction compliance.** All five games end in mate (3 to 14
White moves). No instruction finding was raised during these games. That does
not establish compliance: see reading.md section 4 for findings in single
positions.

Regenerate: `python3 src/make_games.py` (rewrites this file and positions.md).

| Game | Start FEN | White ties | Black | Phases used | Result |
| --- | --- | --- | --- | --- | --- |
"""


if __name__ == "__main__":
    body, summary = [], []
    for i, (title, fen, white, black, why) in enumerate(GAMES, 1):
        g = play.play(fen, white, black, 75)
        phases = []
        for r in g["rows"]:
            if r.get("phase") and (not phases or phases[-1] != r["phase"]):
                phases.append(r["phase"])
        summary.append(f"| {i} | `{fen}` | {white} | {black} | {' -> '.join(phases)} | {g['result']} |")
    with open(os.path.join(ROOT, "games.md"), "w") as f:
        f.write(INTRO + "\n".join(summary) + "\n\n" + games_section())
    with open(os.path.join(ROOT, "positions.md"), "w") as f:
        f.write("# Single-position checks\n\n")
        f.write("Generated by `python3 src/positions.py` (also via `src/make_games.py`). Each case states "
                "the method memory used. Unless noted, the memory was set by hand: whether the method "
                "can reach that position with that memory has not been established at this stage.\n\n"
                "White ties: first candidate alphabetically. Black: centre policy (see games.md).\n\n")
        f.write(positions.run())
    print("wrote games.md and positions.md")
