"""Independent naive oracle for controls (not used for the measurement).

Plain depth-first enumeration of every line from one start with the actual
board history on the line: no graph, no SCCs, no repetition maps. Stops a line
at mate/stalemate/queen loss/gap, at the third occurrence of any board
(claimable threefold), and when White would have to play move 51 (fifty-move).
Exponential, so it runs only under a call budget.
"""
from engine import (MATE, STALEMATE, QUEEN_LOST, F_GAP, F_STALEMATE, F_QUEEN_LOST, F_THREEFOLD,
                    F_FIFTY, F_SECOND, F_ERROR, FAILURE_MASK, FIFTY_WHITE_MOVES)


class Budget(Exception):
    pass


def naive(adapter, start, budget=1_000_000):
    cache = {}
    calls = [0]
    counts = {}

    def exp(k):
        e = cache.get(k)
        if e is None:
            e = cache[k] = adapter.expand(k)
        return e

    def rec(k, white_moves_done):
        """Returns (flags, L) for the subtree; L = longest mating line in White moves, or None."""
        calls[0] += 1
        if calls[0] > budget:
            raise Budget()
        b = adapter.board(k)
        counts[b] = counts.get(b, 0) + 1
        try:
            f = 0
            if counts[b] == 2:
                f |= F_SECOND
            if counts[b] >= 3:
                return f | F_THREEFOLD, None
            ex = exp(k)
            white = ex.side == "W"
            if white and white_moves_done >= FIFTY_WHITE_MOVES:
                return f | F_FIFTY, None
            f |= ex.flags
            if not ex.edges:
                return f, None
            best, undefined = 0, False
            for e in ex.edges:
                f |= e.flags
                if e.child == MATE:
                    val = 0
                elif e.child == STALEMATE:
                    f |= F_STALEMATE
                    undefined = True
                    continue
                elif e.child == QUEEN_LOST:
                    f |= F_QUEEN_LOST
                    undefined = True
                    continue
                else:
                    cf, cl = rec(e.child, white_moves_done + (1 if white else 0))
                    f |= cf
                    if cl is None:
                        undefined = True
                        continue
                    val = cl
                best = max(best, val)
            if undefined or f & FAILURE_MASK:
                return f, None
            return f, best + (1 if white else 0)
        finally:
            counts[b] -= 1

    try:
        f, L = rec(start, 0)
    except Budget:
        return None
    return {"flags": f, "L": L, "calls": calls[0]}
