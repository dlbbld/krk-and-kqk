"""Scan a method graph for slack: missed mates and moves that are cheaper by one-move lookahead.

Usage: python3 scan.py <graph.tsv> <Q|R> <out.pickle>
For every (position, memory) node of the method, every legal White move is valued as
1 + the method's own value, from a fresh start, of the worst position Black can reach.
That is compared with the node's value under the method.
"""
import sys, collections, pickle

INF = 10**6
F = lambda s: s & 7
R = lambda s: s >> 3
ADJ = [[t for t in range(64) if t != s and abs(F(s)-F(t)) <= 1 and abs(R(s)-R(t)) <= 1] for s in range(64)]
ADJSET = [set(a) for a in ADJ]
DIRS_R = [(1,0),(-1,0),(0,1),(0,-1)]
DIRS_B = [(1,1),(1,-1),(-1,1),(-1,-1)]

def rays(s, dirs):
    out = []
    for df, dr in dirs:
        ray = []
        f, r = F(s)+df, R(s)+dr
        while 0 <= f < 8 and 0 <= r < 8:
            ray.append(r*8+f); f += df; r += dr
        out.append(ray)
    return out

def tables(piece):
    dirs = DIRS_R + (DIRS_B if piece == 'Q' else [])
    RAYS = [rays(s, dirs) for s in range(64)]
    BETW = [[None]*64 for _ in range(64)]
    for s in range(64):
        for ray in RAYS[s]:
            for i, t in enumerate(ray):
                BETW[s][t] = frozenset(ray[:i])
    return RAYS, BETW

def parse_fen(fen):
    k = p = b = None
    rows = fen.split()[0].split('/')
    for i, row in enumerate(rows):
        f = 0
        for ch in row:
            if ch.isdigit(): f += int(ch); continue
            s = (7-i)*8+f
            if ch == 'K': k = s
            elif ch == 'k': b = s
            else: p = s
            f += 1
    return k, p, b

SQ = lambda s: 'abcdefgh'[F(s)] + str(R(s)+1)

def main():
    path, piece, out = sys.argv[1:4]
    RAYS, BETW = tables(piece)
    nodes = {}; edges = collections.defaultdict(list)
    for line in open(path):
        f = line.rstrip('\n').split('\t')
        if f[0] == 'node': nodes[f[1]] = (f[2] == '1', int(f[4]), parse_fen(f[5]), f[6])
        elif f[0] == 'edge': edges[f[1]].append((f[3], f[5], f[6]))
    root = {nodes[n][2]: nodes[n][1] for n in nodes if nodes[n][0]}

    def attacked(p, k, t):          # piece on p attacks t, our king on k may block
        bw = BETW[p][t]
        return bw is not None and k not in bw

    def value(k, p, b):
        """1 + worst fresh-start value after Black's reply; 1 for mate; INF for stalemate or a lost piece"""
        worst = 0; any_move = False
        for t in ADJ[b]:
            if t in ADJSET[k] or t == k: continue
            if t == p:
                if p in ADJSET[k]: continue
                return INF
            if attacked(p, k, t): continue
            any_move = True
            v = root[(k, p, t)]
            if v > worst: worst = v
        if not any_move:
            return 1 if attacked(p, k, b) else INF
        return 1 + worst

    def white_moves(k, p, b):
        for t in ADJ[k]:
            if t != p and t not in ADJSET[b] and t != b: yield (t, p)
        for ray in RAYS[p]:
            for t in ray:
                if t == k or t == b: break
                yield (k, t)

    rows = []
    for n, (is_root, v, (k, p, b), mem) in nodes.items():
        es = edges[n]
        if not es: continue
        label = es[0][2]
        permitted = {e[0] for e in es}
        mating = {e[0] for e in es if e[1] == '-'}
        best = INF; best_moves = []; mate_moves = []
        for (k2, p2) in white_moves(k, p, b):
            q = value(k2, p2, b)
            uci = (SQ(k)+SQ(k2)) if k2 != k else (SQ(p)+SQ(p2))
            if q == 1: mate_moves.append(uci)
            if q < best: best, best_moves = q, [uci]
            elif q == best: best_moves.append(uci)
        rows.append((n, is_root, v, (k, p, b), mem, label, sorted(permitted), sorted(mating), best, best_moves, mate_moves))
    pickle.dump(rows, open(out, 'wb'))
    # summary
    by = collections.defaultdict(lambda: [0, 0, 0, 0, 0, 0])
    nroots = sum(1 for r in rows if r[1])
    for n, is_root, v, pos, mem, label, perm, mating, best, bm, mm in rows:
        a = by[label]
        a[0] += 1
        gain = max(0, v - best)
        a[1] += gain
        a[2] += gain >= 1
        a[3] += bool(mm) and len(mating) < len(perm)      # a mate exists, a permitted move does not mate
        if is_root:
            a[4] += 1; a[5] += gain
    print(f'{path}: nodes {len(rows)}, starts {nroots}')
    print(f'{"rule":46} {"nodes":>8} {"meangain":>8} {"gain>=1":>8} {"missed#":>8} {"starts":>8} {"start gain/all starts":>10}')
    for label, a in sorted(by.items()):
        print(f'{label[:46]:46} {a[0]:8} {a[1]/a[0]:8.3f} {a[2]:8} {a[3]:8} {a[4]:8} {a[5]/nroots:10.4f}')

if __name__ == '__main__':
    main()
