# Independent KRK DTM solver: own move generation, no python-chess.
import numpy as np, pickle, sys
INF = 999
def fr(s): return s % 8, s // 8
def adj(a, b):
    (fa, ra), (fb, rb) = fr(a), fr(b); return max(abs(fa-fb), abs(ra-rb)) <= 1 and a != b
def kmoves(s):
    f, r = fr(s)
    return [ (f+df)+8*(r+dr) for df in (-1,0,1) for dr in (-1,0,1) if (df or dr) and 0<=f+df<8 and 0<=r+dr<8]
def rook_targets(rk, blockers):
    f, r = fr(rk); out = []
    for df, dr in ((1,0),(-1,0),(0,1),(0,-1)):
        x, y = f+df, r+dr
        while 0<=x<8 and 0<=y<8:
            s = x+8*y
            out.append(s)
            if s in blockers: break
            x += df; y += dr
    return out
def rook_attacks(rk, sq, blockers):
    return sq in rook_targets(rk, blockers)
def idx(wk, wr, bk): return wk*4096 + wr*64 + bk
N = 262144
# legality of a placement (distinct squares, kings not adjacent)
valid = np.zeros(N, bool)
for wk in range(64):
    for wr in range(64):
        for bk in range(64):
            if len({wk,wr,bk})==3 and not adj(wk,bk): valid[idx(wk,wr,bk)] = True
# black-to-move: in check?; black moves -> white-to-move child or ESCAPE
wsucc = [[] for _ in range(N)]   # white to move -> black-to-move children
bsucc = [[] for _ in range(N)]   # black to move -> white-to-move children
bescape = np.zeros(N, bool); bmated = np.zeros(N, bool)
wlegal = np.zeros(N, bool)
for i in np.nonzero(valid)[0]:
    i = int(i); wk, wr, bk = i//4096, (i//64)%64, i%64
    check = rook_attacks(wr, bk, {wk, bk})
    # black to move
    moves = []; esc = False
    for t in kmoves(bk):
        if adj(t, wk) or t == wk: continue
        if t == wr:
            if not adj(wr, wk): esc = True
            continue
        if rook_attacks(wr, t, {wk}): continue   # black king removed as blocker
        moves.append(idx(wk, wr, t))
    if not moves and not esc:
        if check: bmated[i] = True
        else: bescape[i] = True   # stalemate
    if esc: bescape[i] = True
    bsucc[i] = moves
    # white to move: legal only if black not in check
    if not check:
        wlegal[i] = True
        ch = []
        for t in kmoves(wk):
            if t == wr or adj(t, bk): continue
            ch.append(idx(t, wr, bk))
        for t in rook_targets(wr, {wk, bk}):
            if t == wk or t == bk: continue
            ch.append(idx(wk, t, bk))
        wsucc[i] = ch
def pad(lst, fill):
    m = max(len(x) for x in lst); a = np.full((N, m), fill, np.int64)
    for i, x in enumerate(lst):
        if x: a[i, :len(x)] = x
    return a
WS = pad(wsucc, N); BS = pad(bsucc, N)
B = np.full(N+1, INF); W = np.full(N+1, INF)
B[N] = INF; W[N] = -1   # sentinel: W pad=-1 so max ignores; B pad=INF so min ignores
B[:N][bmated] = 0
bhas = np.array([len(x)>0 for x in bsucc])
while True:
    Wn = np.full(N+1, INF); Wn[N] = -1
    Wn[:N] = np.where(wlegal, 1 + B[WS].min(axis=1), INF); Wn[:N][Wn[:N] > INF] = INF
    Bn = B.copy()
    mx = Wn[BS].max(axis=1)
    upd = valid & ~bmated & ~bescape & bhas
    Bn[:N][upd] = mx[upd]
    if (Bn == B).all() and (Wn == W).all(): break
    B, W = Bn, Wn
W[:N][W[:N] >= INF] = INF
print("white wins:", int(((W[:N] < INF) & wlegal).sum()), "max W:", int(W[:N][(W[:N]<INF)&wlegal].max()),
      "max B:", int(B[:N][(B[:N]<INF)&valid].max()))
pickle.dump((W[:N].copy(), B[:N].copy(), wlegal, valid), open(sys.argv[1], 'wb'))
