import sys, importlib, collections
sys.path.insert(0, ".")
import harness, chess
import krk_king_pursuit_all_starts as k
m = importlib.import_module(sys.argv[1])
R = harness.solve(m.rule_moves)
harness.report(sys.argv[1], R)
rules = R["rules"]
def show(s):
    return f"{harness.fen(s)} {s[3]} [{rules[s][0] if s in rules else '-'}]"
print("unsafe:")
c = collections.Counter(rules[s][0] for s in R["unsafe"]); print(c)
for s in R["unsafe"][:6]:
    av = k.moves(*s[:3])
    bad = [(chess.square_name(a), chess.square_name(b)) for a, b, p in rules[s][1] if av[a, b] is None]
    print(" ", show(s), bad)
print("stuck:", collections.Counter(rules[s][0] for s in R["stuck"]))
for s in R["stuck"][:6]: print(" ", show(s))
# unsolved non-start states: find a cycle among unsolved
uns = [s for s in R["seen"] if s not in R["length"] and s not in R["stuck"] and s not in R["unsafe"]]
print("unsolved (not stuck/unsafe):", len(uns), collections.Counter(rules[s][0] for s in uns).most_common(12))
bad = set(R["stuck"]) | set(R["unsafe"])
# check which unsolved states lead to bad vs are in cycles: follow children
def children(s):
    out = []
    av = k.moves(*s[:3])
    for a, b, p in rules[s][1]:
        for x in av[a, b] or []:
            out.append((a, b, x, p))
    return out
unsolved = set(uns)
# states that reach bad
reach = set(bad); changed = True
par = collections.defaultdict(list)
for s in unsolved:
    for c in children(s): par[c].append(s)
stack = list(bad)
while stack:
    x = stack.pop()
    for e in par[x]:
        if e not in reach: reach.add(e); stack.append(e)
cyc = [s for s in unsolved if s not in reach]
print("unsolved reaching bad:", len(unsolved & reach), " pure cycling:", len(cyc))
if cyc:
    s = cyc[0]; path = [s]; seen = {s: 0}
    while True:
        nxt = [c for c in children(s) if c in unsolved and c not in reach]
        s = nxt[0]
        if s in seen: path = path[seen[s]:]; break
        seen[s] = len(path); path.append(s)
    print("cycle:")
    for s in path: print("  ", show(s))
