"""Own minimal retrograde DTM solver for KQK and KRK (written from chess rules only).

DTM counted in White moves including the mating move. Captures of the lone
piece and stalemates are draws. Reports: legal White-to-move positions (Black not
in check, kings apart, distinct squares), how many are won, the maximum DTM and
how many positions attain it, and the DTM of the document's start positions.
"""
import sys

def sq(f, r): return r * 8 + f
def fr(s): return s % 8, s // 8

KING = [[sq(f + df, r + dr) for df in (-1, 0, 1) for dr in (-1, 0, 1)
         if (df or dr) and 0 <= f + df < 8 and 0 <= r + dr < 8]
        for s in range(64) for f, r in [fr(s)]]
ADJ = [set(k) for k in KING]
ROOK_D = [(1, 0), (-1, 0), (0, 1), (0, -1)]
QUEEN_D = ROOK_D + [(1, 1), (1, -1), (-1, 1), (-1, -1)]


def rays(s, dirs, blockers):
    f, r = fr(s)
    out = []
    for df, dr in dirs:
        x, y = f + df, r + dr
        while 0 <= x < 8 and 0 <= y < 8:
            t = sq(x, y)
            out.append(t)
            if t in blockers:
                break
            x += df; y += dr
    return out


def solve(dirs):
    def attacked_by_piece(p, target, blockers):
        return target in rays(p, dirs, blockers)

    W = {}   # (wk,p,bk) -> list of black-to-move successors (wk,p,bk)
    B = {}   # (wk,p,bk) -> ('mate'|'draw'|list of white-to-move successors)
    for wk in range(64):
        for p in range(64):
            if p == wk: continue
            for bk in range(64):
                if bk in (wk, p) or bk in ADJ[wk]: continue
                # Black to move position (legal regardless of check)
                moves, draw = [], False
                for t in KING[bk]:
                    if t == wk or t in ADJ[wk]: continue
                    if t == p:
                        if p in ADJ[wk]: continue          # protected
                        draw = True; break                  # captures lone piece
                    if attacked_by_piece(p, t, {wk}):       # bk removed (x-ray)
                        continue
                    moves.append((wk, p, t))
                check = attacked_by_piece(p, bk, {wk})
                if draw:
                    B[(wk, p, bk)] = 'draw'
                elif not moves:
                    B[(wk, p, bk)] = 'mate' if check else 'draw'
                else:
                    B[(wk, p, bk)] = moves
                if check:
                    continue                               # not a legal White-to-move position
                succ = []
                for t in KING[wk]:
                    if t != p and t not in ADJ[bk]:
                        succ.append((t, p, bk))
                for t in rays(p, dirs, {wk, bk}):
                    if t not in (wk, bk):
                        succ.append((wk, t, bk))
                W[(wk, p, bk)] = succ
    # layered retrograde
    bval = {k: 0 for k, v in B.items() if v == 'mate'}
    wval = {}
    n = 0
    while True:
        n += 1
        new_w = [w for w, s in W.items() if w not in wval and any(bval.get(b) == n - 1 for b in s)]
        for w in new_w: wval[w] = n
        new_b = []
        for b, v in B.items():
            if b in bval or not isinstance(v, list): continue
            if all(x in wval for x in v):
                new_b.append((b, max(wval[x] for x in v)))
        for b, m in new_b: bval[b] = m
        if not new_w and not new_b:
            break
    return W, wval


for name, dirs, start in (("KQK", QUEEN_D, (sq(0, 0), sq(1, 1), sq(5, 4))),
                          ("KRK", ROOK_D, (sq(1, 0), sq(2, 1), sq(3, 2)))):
    W, wval = solve(dirs)
    mx = max(wval.values())
    print(f"{name}: legal White-to-move = {len(W)}, won = {len(wval)}, max DTM = {mx}, "
          f"positions at max = {sum(v == mx for v in wval.values())}, start DTM = {wval[start]}")
    sys.stdout.flush()
