"""Where does the global stalemate condition change the instructed move set?

Usage: python kqk_half_stalemate_scope.py GRAPH.tsv
Reads every state of the exported graph, applies the document model with and
without the global condition, and classifies the differences by rule.
"""
import sys
from collections import Counter

import kqk_half_document_check as m

_, nodes, _ = m.read_graph(sys.argv[1])
with_filter = m.candidates
counts, examples = Counter(), {}
for n in nodes.values():
    k, q, b = n["k"], n["q"], n["b"]
    has = any(m.cage_depth(k, q, b, a) is not None for a in (m.RANK, m.FILE))
    mem = n["axis"] or ("S" if has else "B")
    m.candidates = with_filter
    on = m.instructed(k, q, b, mem, [])
    m.candidates = lambda k_, q_, b_, moves: list(moves)
    off = m.instructed(k, q, b, mem, [])
    if on == off:
        continue
    on_r = sorted({r for r, _, _ in on})
    off_r = sorted({r for r, _, _ in off})
    stale = [r for r, mv, _ in off if m.stalemate(mv[0], mv[1], b)]
    key = (" ".join(off_r), " ".join(on_r), "stalemate removed" if stale else "other")
    counts[key] += 1
    examples.setdefault(key, f"{m.fen_of(k, q, b)} [{mem}]")
m.candidates = with_filter
for key, c in sorted(counts.items()):
    print(f"{c:6d}  without: {key[0]:8s} with: {key[1]:8s} {key[2]:18s} e.g. {examples[key]}")


# Pattern inventory: does every excluded move leave the queen a knight's move
# from Black's king in a corner, a stalemate the queen gives on its own?
def knight(a, b):
    (af, ar), (bf, br) = m.fr(a), m.fr(b)
    return {abs(af - bf), abs(ar - br)} == {1, 2}


patterns = Counter()
m.candidates = lambda k_, q_, b_, moves: list(moves)
for n in nodes.values():
    k, q, b = n["k"], n["q"], n["b"]
    has = any(m.cage_depth(k, q, b, a) is not None for a in (m.RANK, m.FILE))
    mem = n["axis"] or ("S" if has else "B")
    for r, (nk, nq), _ in m.instructed(k, q, b, mem, []):
        if not m.stalemate(nk, nq, b):
            continue
        shape = "queen a knight's move from cornered Black" if (
            b in m.CORNERS and knight(nq, b)) else "other"
        mover = "queen moved there" if nq != q else "king moved, queen already there"
        patterns[(r, shape, mover)] += 1
m.candidates = with_filter
print("\nExcluded stalemating moves by rule and shape:")
for key, c in sorted(patterns.items()):
    print(f"  {c:5d}  {' | '.join(key)}")
print(f"  total {sum(patterns.values())}")
