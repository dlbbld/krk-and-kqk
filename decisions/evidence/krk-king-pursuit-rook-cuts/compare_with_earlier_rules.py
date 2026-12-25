"""Compare the longest game from every start under the rules of 15 December and with rook cuts.

White always takes the slowest permitted move and Black the best defence. It takes about two minutes.
"""
from collections import Counter
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools" / "checks"))
import krk_king_pursuit_all_starts as earlier  # noqa: E402
import krk_king_pursuit_method as method  # noqa: E402


def number(square):
    return square[0] + 8 * square[1]


def describe(name, lengths):
    within, longest = sum(n <= 25 for n in lengths), max(lengths)
    print(f"{name}: {len(lengths):,} starts mate, longest {longest}, mean {sum(lengths) / len(lengths):.6f}, "
          f"within 25 moves {within:,} ({within / len(lengths):.1%}), longest game from {lengths.count(longest)} starts")


def main():
    sys.setrecursionlimit(10_000)
    _, before, _ = earlier.solve()
    starts = method.starts()
    length, graph = method.solve(starts)
    pairs = [(before[(*map(number, state[:3]), None)], length[state]) for state in starts]
    describe("Rules of 15 December", [old for old, _ in pairs])
    describe("Rook cuts", [new for _, new in pairs])
    change = Counter(new - old for old, new in pairs)
    print(f"With rook cuts {sum(n for d, n in change.items() if d < 0):,} starts are shorter, {change[0]:,} the same, "
          f"{sum(n for d, n in change.items() if d > 0):,} longer (by at most {max(change)})")

    todo = [state for state in starts if length[state] == method.LONGEST]
    classes = {min(tuple(look[square] for square in state[:3]) for look in method.TO) for state in todo}
    seen, ends = set(todo), Counter()
    while todo:  # the positions of the longest games up to the move that ends the set-up
        state = todo.pop()
        for turn in graph[state]:
            for after in graph[turn]:
                if length[after] == length[state] - 1:
                    if after[3]:
                        file, rank = state[2]
                        ends[method.rule_moves(*state)[0], after[3][0], file in (3, 4) and rank in (3, 4)] += 1
                    elif after not in seen:
                        seen.add(after)
                        todo.append(after)
    print(f"The longest games start from {len(classes)} positions up to rotation and reflection.")
    for (rule, phase, centre), count in ends.items():
        print(f"In them the set-up always ends with rule {rule} and phase {phase}, Black's king "
              f"{'on a centre square' if centre else 'elsewhere'} ({count} replies)")


if __name__ == "__main__":
    main()
