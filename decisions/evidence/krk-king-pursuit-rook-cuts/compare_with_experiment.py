"""Compare the adopted King-Pursuit rules with the measured experiment in every reachable position.

Both programs start in the same position and get the same White move and Black reply. They must
permit the same White moves every time. Their notes on phase, picture and rule in use stay paired,
so a different continuation shows up as a different move later on.
"""
from collections import Counter
from multiprocessing import Pool
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools" / "checks"))


def number(square):
    return square[0] + 8 * square[1]


def compare(king):
    import krk_king_pursuit_general_experiment as experiment
    import krk_king_pursuit_method as method
    todo = [(state, None) for state in method.starts() if state[0] == king]
    seen, rules = set(todo), Counter()
    while todo:
        state, mode = todo.pop()
        k, r, b, memory = state
        replies = method.permitted(k, r, b)
        rule, moves = method.rule_moves(k, r, b, memory, replies)
        _, others = experiment.rule_moves(number(k), number(r), number(b), mode)
        ours = {(number(a), number(c)): after for a, c, after in moves}
        theirs = {}
        for a, c, after in others:
            theirs.setdefault((a, c), []).append(after)
        if set(ours) != set(theirs):
            raise ValueError((method.fen(state), memory, mode, rule, ours, theirs))
        rules[rule] += 1
        for a, c, after in moves:
            for mode_after in theirs[number(a), number(c)]:
                for reply in replies[a, c]:
                    pair = (a, c, reply, after), mode_after
                    if pair not in seen:
                        seen.add(pair)
                        todo.append(pair)
    return seen


if __name__ == "__main__":
    pairs = set()
    with Pool() as pool:
        for part in pool.imap_unordered(compare, [(file, rank) for file in range(8) for rank in range(8)]):
            pairs |= part
    states = {state for state, _ in pairs}
    print(f"Same White moves in all {len(states):,} positions with White to move ({len(pairs):,} pairs).")
