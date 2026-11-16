"""Ordinary graph controls with a complete-path oracle."""
import random

from review_paths import analyze


def dag_control():
    rng = random.Random(9281231)
    for _ in range(400):
        size = rng.randrange(3, 14)
        white = [bool(rng.randrange(2)) for _ in range(size)]
        boards = [(white[i], rng.randrange(4)) for i in range(size)]
        children = [tuple(j for j in range(i + 1, size) if rng.randrange(4) == 0)
                    for i in range(size)]
        mate = [not children[i] and not white[i] and bool(rng.randrange(2))
                for i in range(size)]
        live = [bool(targets) for targets in children]
        output = analyze(children, boards, white, mate, live)

        def lines(node, past=()):
            path = past + (node,)
            if children[node]:
                for child in children[node]:
                    yield from lines(child, path)
            else:
                yield path

        for root in range(size):
            paths = list(lines(root))
            repeated = any(
                any(sum(boards[i] == board for i in path) >= 3
                    for board in {boards[i] for i in path})
                for path in paths
            )
            valid = all(mate[path[-1]] for path in paths)
            expected_length = max(sum(white[i] for i in path[:-1]) for path in paths) if valid else None
            expected_clock = max((index for path in paths for index, i in enumerate(path)
                                  if live[i]), default=-1)
            assert output.lengths[root] == expected_length
            assert (root in output.repeats) == repeated
            assert output.clock_distance[root] == expected_clock
    return 400


def dedicated_controls():
    boards = [(bool(i % 2), i) for i in range(102)]
    white = [side for side, _ in boards]
    children = [[i + 1] if i < 101 else [] for i in range(102)]
    mate = [False] * 101 + [True]
    live = [True] * 101 + [False]
    output = analyze(children, boards, white, mate, live)
    assert output.clock_distance[0] == 100 and not output.success(0)
    assert output.clock_distance[1] == 99 and output.success(1)

    output = analyze([[1, 2], [0], []], [(True, 0), (False, 1), (False, 2)],
                     [True, False, False], [False, False, True], [True, True, False])
    assert output.reaches_cycle == {0, 1}
    assert output.repeats == {0, 1}
    assert output.success(2)
    return 3


if __name__ == "__main__":
    count = dag_control() + dedicated_controls()
    print(f"{count} graph fixtures passed")
