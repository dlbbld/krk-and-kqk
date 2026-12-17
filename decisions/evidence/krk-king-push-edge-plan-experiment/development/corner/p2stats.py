import sys, pickle, collections
sys.path.insert(0, ".")
import harness
k = harness.k
R = harness.solve(k.rule_moves)
L = R["length"]
best = collections.defaultdict(list)
for s, n in L.items():
    king, rook, black, push = s
    if push is None: continue
    ka, kh = k.view(king, push); ba, bh = k.view(black, push)
    if ka == ba and bh - kh == 2:
        best[(ba, bh)].append(n)
print("phase-two length at opposition states (Black to move), by Black's (across, ahead): max/min")
for h in range(7, 1, -1):
    print(h, " ".join(f"{max(best[(a,h)]):2d}/{min(best[(a,h)]):2d}" if best[(a,h)] else "  -  " for a in range(8)))
