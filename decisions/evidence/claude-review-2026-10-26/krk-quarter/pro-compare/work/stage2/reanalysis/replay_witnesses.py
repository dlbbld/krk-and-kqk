"""Reanalysis R4: replay the retained full-v1 witness lines against the frozen
selector directly (no harness code).  For every White move: the move must be
among candidates(board, memory) with the recorded rule; the memory is carried
by after_black exactly as the method requires.  Prints the FEN, memory, rule
and number of candidates before every White move, the end of the line, and
for repetition witnesses every position that occurs more than once, with the
method memories at each occurrence.

  python3 /work/stage2/reanalysis/replay_witnesses.py
"""
import collections
import importlib.util
import json
import re

import chess

spec = importlib.util.spec_from_file_location('krk_method_frozen', '/work/src/krk_method.py')
km = importlib.util.module_from_spec(spec)
spec.loader.exec_module(km)

W = json.load(open('/work/full-v1/witnesses.json'))


def tokens(pgn):
    out = []
    for tok in re.findall(r'\{[^}]*\}|\S+', pgn):
        if tok.startswith('{'):
            out[-1] = (out[-1][0], tok[1:-1])
        elif re.match(r'^\d+\.+$', tok):
            continue
        else:
            out.append((tok, None))
    return out


def replay(name, w):
    print(f'=== {name}: start {w["start_fen"]} (index {w["i"]})')
    board = chess.Board(w['start_fen'])
    st = km.State()
    cand = None
    seen = collections.defaultdict(list)
    seen[board.board_fen() + ' w'].append(('start', st.describe()))
    ok = True
    wm = 0
    for san, rule in tokens(w['pgn']):
        if board.turn == chess.WHITE:
            cands = km.candidates(board, st)
            mv = board.parse_san(san)
            match = [c for c in cands if c.move == mv]
            good = len(match) == 1 and match[0].rule == rule
            ok &= good
            wm += 1
            print(f'{wm:2d}. {board.fen():40s} mem[{st.describe()}] -> {san} {{{rule}}} '
                  f'candidates={len(cands)} {"" if good else "NOT A CANDIDATE / RULE MISMATCH"}')
            cand = match[0] if match else None
            board.push(mv)
            seen[board.board_fen() + ' b'].append((f'after W{wm}', f'{cand.state.describe()}; cont={cand.cont}; rule={cand.rule}'))
        else:
            mv = board.parse_san(san)
            assert mv in board.legal_moves
            board.push(mv)
            st = km.after_black(board, cand)
            seen[board.board_fen() + ' w'].append((f'after B{wm}', st.describe()))
    print(f'end: {board.fen()} checkmate={board.is_checkmate()} stalemate={board.is_stalemate()} '
          f'white moves={wm} all moves selector candidates with recorded rule: {ok}')
    for p, occ in seen.items():
        if len(occ) > 1:
            print(f'  position "{p}" occurs {len(occ)} times:')
            for when, mem in occ:
                print(f'     {when}: {mem}')
    return ok


allok = True
for name in ('longest_success', 'flag:twofold_white_to_move', 'flag:twofold_black_to_move'):
    allok &= replay(name, W[name])
print('ALL REPLAYS CONSISTENT' if allok else 'REPLAY INCONSISTENCY')
