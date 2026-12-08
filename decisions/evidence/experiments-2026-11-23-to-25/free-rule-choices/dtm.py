"""Exact distance to mate (White moves, best play by both) for K+piece v K.  Usage: dtm.py Q|R out.pickle"""
import sys, pickle
from scan import ADJ, ADJSET, tables, INF
piece, out = sys.argv[1:3]
RAYS, BETW = tables(piece)
def attacked(p, k, t):
    bw = BETW[p][t]; return bw is not None and k not in bw
legal = [(k, p, b) for k in range(64) for p in range(64) for b in range(64)
         if len({k, p, b}) == 3 and b not in ADJSET[k] and not attacked(p, k, b)]
succ = {}
for (k, p, b) in legal:
    ms = []
    cand = [(t, p) for t in ADJ[k] if t != p and t != b and t not in ADJSET[b]]
    for ray in RAYS[p]:
        for t in ray:
            if t == k or t == b: break
            cand.append((k, t))
    for (k2, p2) in cand:
        reps = []; bad = False
        for t in ADJ[b]:
            if t in ADJSET[k2] or t == k2: continue
            if t == p2:
                if p2 in ADJSET[k2]: continue
                bad = True; break
            if attacked(p2, k2, t): continue
            reps.append((k2, p2, t))
        if bad: continue
        if not reps:
            if attacked(p2, k2, b): ms.append(None)      # mate
            continue                                       # stalemate: skip
        ms.append(reps)
    succ[(k, p, b)] = ms
W = {}
n = 0
while True:
    n += 1; new = []
    for pos, ms in succ.items():
        if pos in W: continue
        for reps in ms:
            if reps is None:
                if n == 1: new.append(pos); break
            elif all(r in W for r in reps):   # all replies already won in < n
                new.append(pos); break
    if not new: break
    for pos in new: W[pos] = n
    print(n, len(new), file=sys.stderr)
pickle.dump(W, open(out, 'wb'))
print(piece, 'positions', len(legal), 'won', len(W), 'longest', max(W.values()), 'mean', sum(W.values())/len(W))
