"""KRK graph with White's permitted moves (no rook loss, no stalemate), DTM, saved for later steps."""
import sys, pickle, time
sys.path.insert(0, "/Users/claudecode/krk-and-kqk/tools/checks")
import chess
import krk_king_pursuit_all_starts as k
t = time.time()
states = []
for K in chess.SQUARES:
    for R in chess.SQUARES:
        for B in chess.SQUARES:
            if len({K, R, B}) == 3 and chess.square_distance(K, B) > 1 and k.position(K, R, B).is_valid():
                states.append((K, R, B))
index = {s: i for i, s in enumerate(states)}
# moves[i] = list of (bpos_key, successors list of state indices, or [] for mate)
moves = []
for (K, R, B) in states:
    out = []
    for (k2, r2), replies in k.moves(K, R, B).items():
        if replies is None:
            continue
        out.append(((k2, r2, B), [index[(k2, r2, b2)] for b2 in replies]))
    moves.append(out)
print(len(states), "states", sum(len(m) for m in moves), "permitted moves", round(time.time() - t), "s")
# DTM by value iteration from below (levels)
INF = 10**9
dtm = [INF] * len(states)
level = 0
changed = True
while changed:
    changed = False
    level += 1
    new = dtm[:]
    for i, ms in enumerate(moves):
        if dtm[i] < INF:
            continue
        for _, succ in ms:
            if not succ:
                v = 1
            else:
                w = max(dtm[j] for j in succ)
                v = w + 1 if w < INF else INF
            if v <= level:
                new[i] = level; changed = True; break
    dtm = new
print("max DTM", max(dtm), "unsolved", sum(d == INF for d in dtm), round(time.time() - t), "s")
pickle.dump((states, moves, dtm), open("/private/tmp/claude-506/s/995144866266/scratchpad/random/graph.pkl", "wb"))
s0 = index[(chess.B1, chess.C2, chess.D3)]
print("start DTM", dtm[s0], "moves", len(moves[s0]))
