import sys, pickle, collections, random
from scan import SQ
pk, rule, nshow = sys.argv[1], sys.argv[2], int(sys.argv[3])
rows = pickle.load(open(pk, 'rb'))
sel = [r for r in rows if r[5].split()[0] == rule]
gains = collections.Counter(max(0, r[2]-r[8]) for r in sel)
print(rule, 'nodes', len(sel), 'gain distribution', sorted(gains.items()))
kind = collections.Counter()
for n, is_root, v, (k, p, b), mem, label, perm, mating, best, bm, mm in sel:
    if v - best < 1: continue
    pk_ = 'K' if perm[0][:2] == SQ(k) else 'P'
    bk = ''.join(sorted({'K' if m[:2] == SQ(k) else 'P' for m in bm}))
    kind[(pk_, bk)] += 1
print(' (method moves, best moves) by piece:', dict(kind))
random.seed(1)
show = [r for r in sel if r[2]-r[8] >= 1]
for r in random.sample(show, min(nshow, len(show))):
    n, is_root, v, (k, p, b), mem, label, perm, mating, best, bm, mm = r
    print(f'  K{SQ(k)} P{SQ(p)} k{SQ(b)}  method {perm} = {v}   best {bm} = {best}   {mem[:60]}')
