import pickle, numpy as np, scipy.sparse as sp, scipy.sparse.linalg as la, time, sys
sys.path.insert(0, "/Users/claudecode/krk-and-kqk/tools/checks")
import chess
t = time.time()
states, moves, dtm = pickle.load(open("graph.pkl", "rb"))
n = len(states); index = {s: i for i, s in enumerate(states)}
s0 = index[(chess.B1, chess.C2, chess.D3)]
best = [[[j for j in succ if dtm[j] == max(dtm[x] for x in succ)] if succ else [] for _, succ in ms] for ms in moves]
# states reachable from the start
seen = {s0}; stack = [s0]
while stack:
    i = stack.pop()
    for b in best[i]:
        for j in b:
            if j not in seen: seen.add(j); stack.append(j)
print(f"loaded {time.time()-t:.0f}s; reachable from start: {len(seen)} of {n}", flush=True)
def matrix(choice):
    rows, cols, vals = [], [], []
    for i, ms in enumerate(choice):
        if not ms: continue
        p = 1.0 / len(ms)
        for reps in ms:
            for j, q in reps:
                rows.append(i); cols.append(j); vals.append(p * q)
    return sp.csr_matrix((vals, (rows, cols)), shape=(n, n))
def solve(P, E=None):
    A = (sp.identity(n, format="csr") - P).tocsr()
    b = np.ones(n); b[np.array([not ms for ms in moves])] = 0
    E, info = la.gmres(A, b, x0=E, rtol=1e-13, atol=0, restart=200, maxiter=5000)
    return E, info, np.abs(A @ E - b).max()
uniform = [[[(j, 1 / len(b)) for j in b] for b in bs] for bs in best]
E, info, res = solve(matrix(uniform))
print(f"Black uniform among tablebase-best replies: start {E[s0]:.6f}, max {E.max():.2f}, mean {E.mean():.2f}  residual {res:.1e} info {info} ({time.time()-t:.0f}s)", flush=True)
np.save("E_uniform.npy", E)
for it in range(50):
    pol = [[[(max(b, key=lambda j: E[j]), 1.0)] if b else [] for b in bs] for bs in best]
    E2, info, res = solve(matrix(pol), E)
    print(f"  worst-case iteration {it+1}: start {E2[s0]:.6f} residual {res:.1e}", flush=True)
    if np.allclose(E2, E, rtol=1e-10, atol=1e-8): break
    E = E2
print(f"Black worst case among tablebase-best replies: start {E2[s0]:.6f}, max {E2.max():.2f}, mean {E2.mean():.2f}", flush=True)
np.save("E_worst.npy", E2)
