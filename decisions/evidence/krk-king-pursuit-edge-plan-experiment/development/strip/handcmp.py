import sys, os, importlib, collections
sys.path.insert(0, ".")
import harness, chess
from krk_king_pursuit_all_starts import view
m = importlib.import_module("x7")
R0 = harness.solve(m.rule_moves)
L0 = R0["length"]
cand = []
for s in R0["seen"]:
    p = s[3]
    if not p or p[0] == "E": continue
    (ka, kh), (ra, rh), (ba, bh) = [view(x, p) for x in s[:3]]
    c = ra
    if c >= 4 and c < ba and ka > c and bh - kh >= 2 and c < 6 and (m.blocking(ka, c) or not m.can_slip(ka, kh, ba, bh, c)):
        cand.append(s)
print("candidates", len(cand))
RE = harness.solve(m.rule_moves, [s[:3] + (("E",) + s[3],) for s in cand])
LE = RE["length"]
tab = collections.defaultdict(lambda: [0, 0, 0])
for s in cand:
    e = LE.get(s[:3] + (("E",) + s[3],))
    (ka, kh), (ra, rh), (ba, bh) = [view(x, s[3]) for x in s[:3]]
    key = (7 - ra, bh, ka == ba)
    t = tab[key]
    if e is None: t[2] += 1
    elif e < L0[s]: t[0] += 1
    elif e > L0[s]: t[1] += 1
for k in sorted(tab): print("w,bh,kaisba", k, "E better/worse/unsolved", tab[k])
