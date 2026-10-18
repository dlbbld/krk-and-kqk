#!/usr/bin/env python3
"""Check the core examples in the KRK half-board document against the
document-only model (krk_half_document_model.py), not the controller.

  python3 -X utf8 review-process/review/krk_half_document_examples.py
"""
import re
import sys
from pathlib import Path

import chess

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import krk_half_document_model as model  # noqa: E402

DOC = HERE.parents[1] / 'docs/methods/krk-half-board-method.md'


def pos_of(board):
    sq = lambda s: (chess.square_file(s), chess.square_rank(s))
    return (sq(board.king(chess.WHITE)), sq(next(iter(board.pieces(chess.ROOK, chess.WHITE)))),
            sq(board.king(chess.BLACK)))


text = DOC.read_text()
core = text.split('### Optional optimization: explanations and examples')[0]
core = core.split('### The rules in detail, with examples')[1]
bad = checked = 0
for block in re.split(r'\*\*Example — ', core)[1:]:
    title = block.split('**')[0]
    fen = re.search(r'\[FEN "([^"]+)"\]', block).group(1)
    axis = 'R' if 'Following **rank instructions**' in block else 'F' if 'Following **file instructions**' in block else None
    board = chess.Board(fen)
    pos = pos_of(board)
    if title.startswith('Q'):
        sans = re.findall(r'\*\*([^*]+)\*\*', block.split('White plays')[1])
        memory = ('start',)
        got = []
        for san in sans:
            cands = model.candidates(pos, memory)
            assert len(cands) == 1, (title, cands)
            m, rule, memory = cands[0]
            move = chess.Move.from_uci(model.uci(m))
            got.append(board.san(move))
            board.push(move)
            replies = list(board.legal_moves)
            if replies:
                assert len(replies) == 1, (title, 'Black reply not forced')
                board.push(replies[0])
                pos = pos_of(board)
        want = [s.rstrip('#') + ('#' if s.endswith('#') else '') for s in sans]
    else:
        memory = ('ax', axis, 1) if axis else ('start',)
        tail = block.split('White ')[-1]
        want = re.findall(r'\*\*([^*]+)\*\*', tail)
        got = [board.san(chess.Move.from_uci(model.uci(m))) for m, _, _ in model.candidates(pos, memory)]
    checked += 1
    if sorted(got) != sorted(want):
        bad += 1
        print('MISMATCH', title, fen, 'document:', want, 'model:', got)
print(f'{checked} core examples checked; {bad} mismatches')
