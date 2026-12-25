"""Compare programs written from the King-Pursuit instructions alone with the checker.

    python compare_readings.py reading-one.py ...

Each program has rule_moves(king, rook, black, memory) with squares a1 = 0 to h8 = 63 and returns
(rule, [(king, rook, memory afterwards)]). Both sides start in the same position and get the same moves.
What a player may have to remember is kept as a set on both sides, because one move can be allowed in
several pictures. The White moves allowed must be the same at every turn, from all 175,168 starts.
"""
from collections import Counter
from importlib.util import module_from_spec, spec_from_file_location
from multiprocessing import Pool
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools" / "checks"))
import krk_king_pursuit_method as method  # noqa: E402

PROCESSES, PART = 4, 2000
reading = None


def load(path):
    global reading
    spec = spec_from_file_location(Path(path).stem.replace("-", "_"), path)
    reading = module_from_spec(spec)
    spec.loader.exec_module(reading)


def number(square):
    return square[0] + 8 * square[1]


def compare(nodes):
    """The nodes that follow, and the nodes where the two programs allow different moves."""
    following, different = set(), []
    for position, ours, theirs in nodes:
        replies = method.permitted(*position)
        moves, others, rules = {}, {}, set()
        for memory in ours:
            rule, found = method.rule_moves(*position, memory, replies)
            rules.add(rule)
            for k, r, after in found:
                moves.setdefault((number(k), number(r)), set()).add(after)
        for memory in theirs:
            rule, found = reading.rule_moves(*map(number, position), memory)
            rules.add("reading " + str(rule))
            for k, r, after in found:
                others.setdefault((int(k), int(r)), set()).add(after)
        if set(moves) != set(others):
            different.append((method.fen(position), sorted(map(str, ours)), sorted(rules), sorted(moves), sorted(others)))
            continue
        for (k, r), answers in replies.items():
            here = number(k), number(r)
            if here in moves:
                following |= {((k, r, black), frozenset(moves[here]), frozenset(others[here])) for black in answers}
    return following, different


def main():
    failed = False
    for path in sys.argv[1:]:
        todo = [(state[:3], frozenset([None]), frozenset([None])) for state in method.starts()]
        seen, different = set(todo), []
        with Pool(PROCESSES, load, [path]) as pool:
            while todo:
                parts, new = [todo[i:i + PART] for i in range(0, len(todo), PART)], set()
                for following, found in pool.imap_unordered(compare, parts):
                    new |= following
                    different += found
                todo = list(new - seen)
                seen |= new
        positions = {(position, memory) for position, ours, _ in seen for memory in ours}
        print(f"{Path(path).name}: {len(different)} differences in {len(positions):,} positions with White to move.")
        for rules, count in Counter(tuple(item[2]) for item in different).most_common(12):
            print("   ", count, rules, next(item for item in different if tuple(item[2]) == rules))
        failed |= bool(different)
    return failed


if __name__ == "__main__":
    sys.exit(main())
