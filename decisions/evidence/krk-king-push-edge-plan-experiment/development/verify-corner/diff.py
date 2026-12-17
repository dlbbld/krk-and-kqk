import sys, collections
sys.path.insert(0, "/private/tmp/claude-506/s/995144866266/scratchpad/edge")
sys.path.insert(0, "/private/tmp/claude-506/s/995144866266/scratchpad/edge/corner")
sys.path.insert(0, "/private/tmp/claude-506/s/995144866266/scratchpad/edge/verify-corner")
import chess, harness as H, corner_final as D, corner_verify as C
for kv in sys.argv[1:]:
    a, b = kv.split("="); C.OPT[a] = b == "1"
M = {("file", 1): "h", ("file", -1): "a", ("rank", 1): "8", ("rank", -1): "1"}
def norm(p):
    if p is None: return None
    if p[0] == "C": return ("cut", M[p[1]])
    return p
def tod(p):
    if p is None or p[0] != "cut": return p
    return ("C", {v: k for k, v in M.items()}[p[1]])
R = H.solve(C.rule_moves)
cnt = collections.Counter(); ex = {}
for s in R["seen"]:
    lm, mm = C.rule_moves(*s)
    ld, md = D.rule_moves(*s[:3], tod(s[3]))
    A = {(a, b, p) for a, b, p in mm}; B = {(a, b, norm(p)) for a, b, p in md}
    if A != B:
        key = (lm, ld); cnt[key] += 1
        ex.setdefault(key, (s, A, B))
for key, n in cnt.most_common():
    s, A, B = ex[key]
    f = lambda S: sorted((chess.square_name(a), chess.square_name(b), str(p)) for a, b, p in S)
    print(n, key, H.fen(s).split()[0], s[3], "\n    mine", f(A), "\n    designer", f(B))
