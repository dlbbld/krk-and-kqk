"""Permitted moves in given positions. Usage: python3 look.py <graph.tsv> K,R,k ..."""
import sys, collections
from graph import *
want = {}
for w in sys.argv[2:]:
    K, Rk, k = w.split(','); want[(sq(K), sq(Rk), sq(k))] = w
ids = {}; out = collections.defaultdict(lambda: collections.defaultdict(set))
for line in open(sys.argv[1]):
    f = line.rstrip('\n').split('\t')
    if f[0] == 'node':
        p = parse_fen(f[5])
        if p in want: ids[f[1]] = (want[p], f[6][:60])
    elif f[0] == 'edge' and f[1] in ids:
        out[ids[f[1]]][(f[3], f[6])].add(f[4])
for key in sorted(out, key=lambda x: list(want.values()).index(x[0])):
    print(key)
    for (m, label), rs in sorted(out[key].items()): print('    ', m, label, sorted(rs))
