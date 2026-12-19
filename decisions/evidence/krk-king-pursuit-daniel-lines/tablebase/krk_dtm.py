"""Independent KRK distance-to-mate solver (retrograde by levels) and PGN tree walker.

DTM = number of White moves to mate with best play (White fastest, Black longest).
W[idx]: White to move. B[idx]: Black to move, counted in White moves still needed
(0 = Black is checkmated). None = not a win (draw / rook lost / illegal).
idx = wk*4096 + bk*64 + wr.
"""
import sys, json, pickle, os
import chess, chess.pgn

def fr(s): return s & 7, s >> 3
def sq(f, r): return r * 8 + f
KDIR = [(-1,-1),(-1,0),(-1,1),(0,-1),(0,1),(1,-1),(1,0),(1,1)]
RDIR = [(-1,0),(1,0),(0,-1),(0,1)]
KN = [[sq(f+df, r+dr) for df, dr in KDIR if 0 <= f+df < 8 and 0 <= r+dr < 8] for f, r in (fr(s) for s in range(64))]
ADJ = [set(KN[s]) for s in range(64)]

def rook_targets(wr, blockers):
    f0, r0 = fr(wr); out = []
    for df, dr in RDIR:
        f, r = f0+df, r0+dr
        while 0 <= f < 8 and 0 <= r < 8:
            s = sq(f, r)
            out.append(s)
            if s in blockers: break
            f += df; r += dr
    return out

def rook_attacks(wr, wk, target):
    # does rook on wr attack target, with only wk as blocker?
    return target in rook_targets(wr, {wk})

def legal_base(wk, bk, wr):
    return wk != bk and wk != wr and bk != wr and bk not in ADJ[wk]

def black_moves(wk, bk, wr):
    """list of (dest, kind) kind: 'ok' or 'cap' (captures rook -> draw)"""
    att = set(rook_targets(wr, {wk}))
    res = []
    for t in KN[bk]:
        if t in ADJ[wk] or t == wk: continue
        if t == wr:
            res.append((t, 'cap'))  # wr not adjacent to wk already checked (t not in ADJ[wk])
            continue
        if t in att: continue
        res.append((t, 'ok'))
    return res

def white_moves(wk, bk, wr):
    res = []
    for t in KN[wk]:
        if t == wr or t in ADJ[bk] or t == bk: continue
        res.append(t*4096 + bk*64 + wr)
    for t in rook_targets(wr, {wk, bk}):
        if t == wk or t == bk: continue
        res.append(wk*4096 + bk*64 + t)
    return res

def solve():
    N = 64**3
    W = [None]*N; B = [None]*N
    legalW = []; legalB = []
    wsucc = {}; bsucc = {}
    for wk in range(64):
        for bk in range(64):
            for wr in range(64):
                if not legal_base(wk, bk, wr): continue
                i = wk*4096 + bk*64 + wr
                check = rook_attacks(wr, wk, bk)
                # Black to move position (any; White's king never in check)
                mv = black_moves(wk, bk, wr)
                if not mv:
                    if check: B[i] = 0
                    else: B[i] = 'draw'  # stalemate
                elif any(k == 'cap' for _, k in mv):
                    B[i] = 'draw'
                else:
                    bsucc[i] = [wk*4096 + t*64 + wr for t, _ in mv]
                    legalB.append(i)
                # White to move legal only if black not in check
                if not check:
                    wsucc[i] = white_moves(wk, bk, wr)
                    legalW.append(i)
    for i in range(N):
        if B[i] == 'draw': B[i] = None
    n = 0
    pendW = set(legalW); pendB = set(legalB)
    while True:
        n += 1
        newW = [i for i in pendW if any(B[j] == n-1 for j in wsucc[i])]
        for i in newW: W[i] = n; pendW.discard(i)
        newB = []
        for i in pendB:
            ok = True; m = 0
            for j in bsucc[i]:
                v = W[j]
                if v is None: ok = False; break
                if v > m: m = v
            if ok: newB.append((i, m))
        for i, m in newB: B[i] = m; pendB.discard(i)
        if not newW and not newB: break
    return W, B, legalW, legalB

def idx_of(board):
    wk = board.king(chess.WHITE); bk = board.king(chess.BLACK)
    rs = list(board.pieces(chess.ROOK, chess.WHITE))
    if len(rs) != 1 or len(board.piece_map()) != 3: return None
    return wk*4096 + bk*64 + rs[0]

def dtm(board, W, B):
    i = idx_of(board)
    if i is None: return None
    return W[i] if board.turn == chess.WHITE else B[i]

def main():
    cache = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tb.pkl')
    if os.path.exists(cache):
        W, B = pickle.load(open(cache, 'rb'))
    else:
        W, B, lw, lb = solve()
        pickle.dump((W, B), open(cache, 'wb'))
    maxW = max(v for v in W if v is not None)
    maxB = max(v for v in B if v is not None)
    nW = sum(1 for v in W if v is not None)
    print('max W', maxW, 'max B', maxB, 'won WTM', nW)

    pgnpath = sys.argv[1]
    game = chess.pgn.read_game(open(pgnpath))
    start = game.board()
    nodes = []; ends = []

    def wdtm_after(board):
        # board: after White's move, Black to move
        v = dtm(board, W, B)
        return None if v is None else v + 1

    def walk(node, path):
        board = node.board()
        if not node.variations:
            outcome = 'checkmate' if board.is_checkmate() else 'unfinished'
            mn = board.fullmove_number - (0 if board.turn == chess.BLACK else 1)
            ends.append({'path': path, 'result': outcome + (f' on White move {mn}' if outcome == 'checkmate' else ''),
                         'fen': board.fen(), 'dtm': dtm(board, W, B)})
            return
        for child in node.variations:
            mv = child.move
            san = board.san(mv)
            if board.turn == chess.WHITE:
                label = f'{board.fullmove_number}.{san}'
            else:
                label = (f'{board.fullmove_number}...{san}' if not path or path.split()[-1][0].isdigit() and '...' in path.split()[-1] or True else san)
            # build readable path: White moves "n.X", Black moves "n...Y"
            newpath = (path + ' ' + label).strip()
            before = dtm(board, W, B)
            if board.turn == chess.WHITE:
                b2 = board.copy(); b2.push(mv)
                after = wdtm_after(b2)
                best = None; bestv = None
                for m in board.legal_moves:
                    b3 = board.copy(); b3.push(m); v = wdtm_after(b3)
                    if v is not None and (bestv is None or v < bestv): bestv = v; best = board.san(m)
                alts = [board.san(m) for m in board.legal_moves if (lambda b3: (b3.push(m), wdtm_after(b3))[1])(board.copy()) == bestv]
                nodes.append({'path': newpath, 'side': 'white', 'move': san, 'dtm_before': before,
                              'dtm_after': after, 'keeps_win': after is not None,
                              'optimal': after is not None and after == before,
                              'loss': (after - before) if after is not None else None,
                              'best_alternative': ', '.join(alts)})
            else:
                b2 = board.copy(); b2.push(mv)
                after = dtm(b2, W, B)
                vals = {}
                for m in board.legal_moves:
                    b3 = board.copy(); b3.push(m); vals[board.san(m)] = dtm(b3, W, B)
                mx = max(v for v in vals.values() if v is not None) if all(v is not None for v in vals.values()) else None
                alts = [s for s, v in vals.items() if v == mx]
                nodes.append({'path': newpath, 'side': 'black', 'move': san, 'dtm_before': before,
                              'dtm_after': after, 'optimal': after == mx,
                              'loss': (mx - after) if (mx is not None and after is not None) else None,
                              'best_alternative': ', '.join(f'{s}({v})' for s, v in sorted(vals.items(), key=lambda x: -(x[1] or 0)))})
            walk(child, newpath)

    walk(game, '')
    out = {'start_dtm': dtm(start, W, B), 'max_dtm': maxW, 'nodes': nodes, 'ends': ends}
    # extra key positions
    def after_moves(sans):
        b = start.copy()
        for s in sans: b.push_san(s)
        return b
    kp = {}
    for name, sans in [('after 1.Rh1', ['Rh1']), ('after 1.Rf1', ['Rf1']),
                       ('after 3...Kb3', ['Rf1','Kb3','Kb1','Kc3','Rf8','Kb3']),
                       ('after 4.Rc8', ['Rf1','Kb3','Kb1','Kc3','Rf8','Kb3','Rc8']),
                       ('after 4.Ra8', ['Rf1','Kb3','Kb1','Kc3','Rf8','Kb3','Ra8'])]:
        b = after_moves(sans); v = dtm(b, W, B)
        kp[name] = {'fen': b.fen(), 'raw': v, 'white_moves_incl_last': (v + 1 if (v is not None and b.turn == chess.BLACK) else v)}
    out['key'] = kp
    json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'result.json'), 'w'), indent=1)
    print(json.dumps(kp, indent=1)); print('start', out['start_dtm'])

if __name__ == '__main__':
    main()
