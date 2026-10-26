"""Play the method from a FEN and label every White move.

  python3 /work/src/krk_play.py "FEN" [--white first|last|i,j,..] \
          [--black defend|uci1,uci2,...] [--max 80]

White: every allowed candidate is listed; the policy only picks among them
(sorted by UCI; 'first', 'last', or a list of indices per White move).
Black: 'defend' = my own simple heuristic (not part of the method):
  1. capture the rook if legal; 2. maximise king distance to the nearest
  corner; 3. maximise the number of Black king moves that would be legal
  in the resulting position if Black were to move again; 4. UCI order.
  A comma list of UCI moves forces Black's replies (then 'defend' once the
  list runs out).
"""
import argparse
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import chess
from krk_method import (State, InstructionGap, candidates, after_black, CORNERS,
                        kdist, men, the_cage)


def black_defend(board):
    best = None
    for m in sorted(board.legal_moves, key=lambda m: m.uci()):
        cap = board.is_capture(m)
        b = board.copy(stack=False)
        b.push(m)
        bk = b.king(chess.BLACK)
        cd = min(kdist(bk, c) for c in CORNERS)
        b.turn = chess.BLACK
        mob = sum(1 for _ in b.legal_moves)
        key = (cap, cd, mob)
        if best is None or key > best[0]:
            best = (key, m)
    return best[1]


def pick(cands, policy, ply_index):
    cs = sorted(cands, key=lambda c: c.move.uci())
    if policy == 'first':
        return cs[0]
    if policy == 'last':
        return cs[-1]
    if isinstance(policy, list):
        i = policy[ply_index] if ply_index < len(policy) else 0
        return cs[min(i, len(cs) - 1)]
    raise ValueError(policy)


def play(fen, white='first', black='defend', max_white=80, out=print):
    board = chess.Board(fen)
    st = State()
    forced = [] if black == 'defend' else black.split(',')
    log = []
    n = 0
    while True:
        if board.is_checkmate():
            out(f"RESULT: checkmate after {n} White moves")
            return 'mate', n, log
        if board.is_stalemate():
            out(f"RESULT: STALEMATE after {n} White moves")
            return 'stalemate', n, log
        if len(board.piece_map()) < 3:
            out(f"RESULT: rook captured after {n} White moves")
            return 'rook lost', n, log
        if n >= max_white:
            out(f"RESULT: stopped at move cap {max_white}")
            return 'cap', n, log
        fen_before = board.fen()
        try:
            cands = candidates(board, st)
        except InstructionGap as g:
            out(f"{n + 1}. FEN {fen_before}\n   {g}")
            out("RESULT: instruction gap")
            return 'gap', n, log
        c = pick(cands, white, n)
        alts = sorted(f"{x.move.uci()}" for x in cands)
        cg = the_cage(board)
        n += 1
        line = (f"{n}. {fen_before} | {board.san(c.move)} [{c.rule}] "
                f"{'cands=' + ','.join(alts) if len(alts) > 1 else ''}"
                f" | {c.note} | mem before: {st.describe()}"
                f" | cage before: {cg.describe() if cg else '-'}")
        board.push(c.move)
        log.append(dict(n=n, fen=fen_before, move=c.move.uci(), rule=c.rule,
                        cands=alts, note=c.note, mem=st.describe()))
        if board.is_game_over():
            out(line)
            continue
        if forced:
            bm = chess.Move.from_uci(forced.pop(0))
            assert bm in board.legal_moves, (bm, board.fen())
        else:
            bm = black_defend(board)
        line += f" | Black {board.san(bm)}"
        board.push(bm)
        st = after_black(board, c)
        out(line)
        log[-1]['black'] = bm.uci()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('fen')
    ap.add_argument('--white', default='first')
    ap.add_argument('--black', default='defend')
    ap.add_argument('--max', type=int, default=80)
    a = ap.parse_args()
    w = a.white if a.white in ('first', 'last') else [int(x) for x in a.white.split(',')]
    play(a.fen, w, a.black, a.max)


if __name__ == '__main__':
    main()
