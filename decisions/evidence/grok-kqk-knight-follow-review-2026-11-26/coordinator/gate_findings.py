"""Coordinator check of the points Grok left open, on every state its frozen selector reaches.

Written by the coordinator after the stage-three freeze. It walks every permitted game with
the reviewer's selector (kqk_knight_follow.py, unchanged) and counts, per decision:
  - the number of valid quarter cages when a rule of phases two to four decides;
  - rule 2.2: decisions with no candidate on a square next to Black's king (the narrow reading);
  - rule 4.1: step along a shared line, diagonal step, or straight step after a diagonal step
    that would enter the cage, with the number of straight steps that stay outside;
  - the exit-state sentence of each phase, where play leaves the phase.

usage: gate_findings.py <folder with kqk_knight_follow.py>
"""
import sys, collections
sys.path.insert(0, sys.argv[1]); sys.dont_write_bytecode = True
import chess
import kqk_knight_follow as K


def board_of(wk, wq, bk, white=True):
    b = chess.Board(None); b.set_piece_at(wk, chess.Piece(chess.KING, chess.WHITE))
    b.set_piece_at(wq, chess.Piece(chess.QUEEN, chess.WHITE)); b.set_piece_at(bk, chess.Piece(chess.KING, chess.BLACK))
    b.turn = chess.WHITE if white else chess.BLACK; return b


SUPPORT = {chess.A8: chess.C6, chess.H8: chess.F6, chess.A1: chess.C3, chess.H1: chess.F3}
f, r = chess.square_file, chess.square_rank
sgn = lambda x: (x > 0) - (x < 0)
start_mem = K.Memory.enter(0)
todo = []
for wk in range(64):
    for wq in range(64):
        for bk in range(64):
            if len({wk, wq, bk}) == 3 and board_of(wk, wq, bk).is_valid(): todo.append(((wk, wq, bk), start_mem))
seen = set(todo); c = collections.Counter(); ex = {}
while todo:
    (wk, wq, bk), mem = todo.pop()
    b = board_of(wk, wq, bk); sel = K.select(b, mem); assert isinstance(sel, K.Decision) and sel.candidates
    rule = sel.rule; cages = K.valid_cages(b)
    if rule[0] in '234':
        c[f'rule {rule}: decisions with {len(cages)} valid quarter cage(s)'] += 1
    if rule == '2.2':
        near = [x for x in sel.candidates if K.adjacent(x.move.to_square, bk)]
        c['2.2 decisions'] += 1
        if not near: c['2.2 decisions with no candidate next to Black\'s king'] += 1; ex.setdefault('2.2 narrow', b.fen())
        else: c['2.2 decisions with a candidate next to Black\'s king'] += 1
    if rule == '4.1':
        cage = cages[0]; s = SUPPORT[cage.corner]
        if f(wk) == f(s) or r(wk) == r(s): c['4.1 step along a shared rank or file'] += 1
        else:
            d = chess.square(f(wk) + sgn(f(s) - f(wk)), r(wk) + sgn(r(s) - r(wk)))
            if not cage.contains(d): c['4.1 diagonal step'] += 1
            else:
                straight = [chess.square(f(wk) + sgn(f(s) - f(wk)), r(wk)), chess.square(f(wk), r(wk) + sgn(r(s) - r(wk)))]
                out = [x for x in straight if not cage.contains(x)]
                c[f'4.1 diagonal step would enter the cage: {len(out)} straight step(s) outside'] += 1
        c[f'4.1 decisions with {len(sel.candidates)} move(s)'] += 1
    for cand in sel.candidates:
        b2 = b.copy(); b2.push(cand.move)
        if b2.is_checkmate():
            c[f'phase {rule[0]} left by mate under {cand.rule}'] += 1; continue
        for reply in b2.legal_moves:
            b3 = b2.copy(); b3.push(reply)
            nxt = cand.continuation.resolve_after_black(b3)
            q3 = next(iter(b3.pieces(chess.QUEEN, chess.WHITE))); k3 = b3.king(chess.BLACK)
            leaves = None
            if rule[0] == '1' and nxt == K.Memory.enter(2):
                leaves = 1; ok = bool(K.valid_cages(b3))
            elif rule[0] == '2' and nxt == K.Memory.enter(3):
                went = b.piece_type_at(cand.move.from_square) == chess.QUEEN and K.knight_distance(cand.move.to_square, bk)
                leaves = 2; ok = bool(K.valid_cages(b3)) and (K.knight_distance(q3, k3) or went)
            elif rule[0] == '3' and nxt == K.Memory.resume('4.1'):
                leaves = 3; ok = bool(K.target_cages(b3))
            if leaves:
                c[f'phase {leaves} left after {cand.rule}: exit state {"holds" if ok else "FAILS"}'] += 1
                if not ok: ex.setdefault(f'exit {leaves}', (b.fen(), mem.label(), cand.uci(), reply.uci()))
            child = ((b3.king(chess.WHITE), q3, k3), nxt)
            if child not in seen: seen.add(child); todo.append(child)
print('states', len(seen))
for k in sorted(c): print(f'{c[k]:>8}  {k}')
print('examples', ex)
