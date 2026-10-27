"""Small local trial: 8 hand-picked starts x 4 White tie policies x 4 Black policies.
Not an enumeration and not a measurement of the method; it only looks for notes
(gaps, (*) counts, exit-state or DEEP RED flags) in ordinary-looking games.
Run: python3 src/trial_games.py
"""
from collections import Counter

import play

STARTS = ["8/8/8/4k3/8/8/8/3QK3 w - - 0 1", "Q7/8/8/4k3/8/8/8/K7 w - - 0 1",
          "8/8/2k5/8/8/5K2/8/Q7 w - - 0 1", "4k3/8/4K3/8/8/8/8/Q7 w - - 0 1",
          "k7/8/1Q6/1K6/8/8/8/8 w - - 0 1", "8/8/8/8/8/1k6/8/K1Q5 w - - 0 1",
          "8/8/4k3/8/8/8/1K6/Q7 w - - 0 1", "8/8/8/8/8/6K1/7Q/5k2 w - - 0 1"]

if __name__ == "__main__":
    n, longest, rules = 0, 0, Counter()
    for f in STARTS:
        for w in ("first", "last", "far", "near"):
            for b in ("center", "corner", "away", "edge"):
                g = play.play(f, w, b, 75)
                n += 1
                longest = max(longest, g["white_moves"])
                rules.update(r.get("rule", "GAP") for r in g["rows"])
                flagged = [x for r in g["rows"] for x in r.get("notes", [])]
                flagged += [(r["n"], t) for r in g["rows"] for t in r.get("trace", []) if "ALREADY" in t]
                if flagged or not g["result"].startswith("mate"):
                    print(f, w, b, g["result"], flagged)
    print(f"{n} games; longest {longest} White moves; rule use {dict(rules)}")
