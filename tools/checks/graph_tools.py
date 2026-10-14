"""Graph utilities shared by the current checkers.

`solve` is a longest-path evaluation over an exported method graph. It knows
nothing about any method or any build, which is why it is here rather than in
the experiment it was first written for.

Copied verbatim from the frozen historical checker `kqk_f4_check.py`, which
keeps its own copy so that its recorded SHA-256 stays valid.
"""
from collections import deque


def solve(edges, bad, active=None, weights=None):
    """Universal maximum: unresolved successors include cycles and failures."""
    n = len(edges)
    parents = [[] for _ in range(n)]
    remaining = [0] * n
    longest = [0] * n
    values = [None] * n
    ready = deque()
    for i, options in enumerate(edges):
        if active is not None and not active[i]:
            values[i] = 0
            ready.append(i)
            continue
        for _, _, child in options:
            if child is not None:
                parents[child].append(i)
                remaining[i] += 1
        if not bad[i] and remaining[i] == 0:
            values[i] = 1 if weights is None else int(weights[i])
            ready.append(i)
    while ready:
        child = ready.popleft()
        for parent in parents[child]:
            remaining[parent] -= 1
            longest[parent] = max(longest[parent], values[child])
            if remaining[parent] == 0 and not bad[parent]:
                values[parent] = longest[parent] + (1 if weights is None else int(weights[parent]))
                ready.append(parent)
    return values
