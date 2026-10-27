"""Reanalysis R4b: continue the full-v1 twofold witness (start index 9) past its
last retained move with the frozen selector, to confirm the move quoted in
measurement.md section 4.2 (all candidates listed; Black's moves all listed)."""
import importlib.util
import re
import json
import chess
spec = importlib.util.spec_from_file_location('krk_method_frozen', '/work/src/krk_method.py')
km = importlib.util.module_from_spec(spec)
spec.loader.exec_module(km)
w = json.load(open('/work/full-v1/witnesses.json'))['flag:twofold_white_to_move']
board = chess.Board(w['start_fen'])
st = km.State()
cand = None
for tok in re.findall(r'\{[^}]*\}|\S+', w['pgn']):
    if tok.startswith('{') or re.match(r'^\d+\.+$', tok):
        continue
    mv = board.parse_san(tok)
    if board.turn == chess.WHITE:
        cand = next(c for c in km.candidates(board, st) if c.move == mv)
        board.push(mv)
    else:
        board.push(mv)
        st = km.after_black(board, cand)
print('position after retained witness:', board.fen(), '| memory:', st.describe())
cs = km.candidates(board, st)
for c in cs:
    b2 = board.copy(); b2.push(c.move)
    print('candidate', board.san(c.move), c.rule, 'checkmate' if b2.is_checkmate() else b2.fen())
