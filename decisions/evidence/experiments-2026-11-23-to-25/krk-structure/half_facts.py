"""KRK half-board, rank play (file play is its mirror image): facts for the book's proof.
Usage: python3 half6.py <graph.tsv>"""
import sys, collections
sys.setrecursionlimit(1000000)
from graph import *
nodes, mem, edges = load(sys.argv[1])
ST = ('2.R2', '2.R3', '2.R6', '2.R7')
def feats(n):
    g = norm(*nodes[n])
    if g is None: return None
    kx, ky, rx, ry, bx, by = g
    t = bx + 1 if bx <= 3 else bx - 1
    return dict(kx=kx, bx=bx, rx=rx, up=by-ry-1, v=ry-1-ky, h=abs(kx-t), depth=8-ry, D=max(ry-1-ky, abs(kx-t)), edge=min(bx, 7-bx))
nxt = collections.defaultdict(collections.Counter); byup = collections.defaultdict(collections.Counter)
d2 = collections.Counter(); onsq = collections.Counter(); reply_kind = collections.Counter(); dchange = collections.Counter()
for n, es in edges.items():
    f = feats(n)
    for mv, reply, to, rule in es:
        if not rule.startswith('2.R') or '(' in rule: continue
        byup[rule][min(f['up'], 2)] += 1
        if f['depth'] == 2: d2[(rule, 'mate' if reply == '-' else 'no mate')] += 1
        if reply == '-': continue
        for e in edges[to]: nxt[rule][e[3]] += 1
        g = feats(to)
        if rule == '2.R6' and g: dchange[(f['D'], 'king on approach square after the step' if f['D'] == 1 else '')] += 0
        if f['D'] == 0 and rule in ST and g is not None:
            kind = 'in front of our king' if g['kx'] == g['bx'] and g['up'] == 0 else 'back' if g['up'] >= 1 else 'away along the fence'
            for e in edges[to]: reply_kind[(rule, kind, e[3])] += 1
print('rule by Black distance from the fence (0 = next to it):'); [print('  ', r, dict(c)) for r, c in sorted(byup.items())]
print('next White rule:'); [print('  ', r, dict(c)) for r, c in sorted(nxt.items())]
print('depth two:', dict(d2))
print('king on the approach square, then Black reply kind and next White rule:'); [print('  ', k, v) for k, v in sorted(reply_kind.items())]
def longest(rules, weight=lambda rule, f: 1):
    memo = {}
    def L(n):
        if n in memo: return memo[n]
        memo[n] = -1; m = 0; f = feats(n)
        for mv, reply, to, rule in edges[n]:
            if rule in ST and reply != '-':
                x = L(to); assert x >= 0
                m = max(m, (weight(rule, f) if rule in rules else 0) + x)
        memo[n] = m; return m
    return max(L(n) for n in list(edges))
print('at one depth: most White moves', longest(ST), '; most slides and evades', longest(('2.R2', '2.R3')), '; most slides', longest(('2.R2',)), '; most evades', longest(('2.R3',)), '; most rook waits', longest(('2.R7',)),
      '; most king steps', longest(('2.R6',)), '; most king steps below the approach rank', longest(('2.R6',), lambda rule, f: int(f['v'] > 0)))
allr = {e[3] for es in edges.values() for e in es}
def longest_phase(rules):
    memo = {}
    def L(n):
        if n in memo: return memo[n]
        memo[n] = -1; m = 0
        for mv, reply, to, rule in edges[n]:
            if rule in rules: m = max(m, 1 + (L(to) if reply != '-' else 0))
        memo[n] = m; return m
    return max(L(n) for n in list(edges))
print('phase one longest', longest_phase(tuple(r for r in allr if r.startswith('1.'))), '; phase zero longest', longest_phase(tuple(r for r in allr if r.startswith('0.'))), '; whole game longest', longest_phase(tuple(allr)))
