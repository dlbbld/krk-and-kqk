"""Coordinator checks of provisional review examples; no author controller used."""
import json
import chess
from kqk_knight_follow import FINISHING_TABLE, get_permitted_moves, get_quarter_cage

checked = detours = 0
for (corner, queen), (support, mate) in FINISHING_TABLE.items():
    qf, qr = chess.square_file(queen), chess.square_rank(queen)
    cf, cr = chess.square_file(corner), chess.square_rank(corner)
    def inside(sq):
        f, r = chess.square_file(sq), chess.square_rank(sq)
        return min(qf, cf) <= f <= max(qf, cf) and min(qr, cr) <= r <= max(qr, cr)
    for black in chess.SQUARES:
        for white in chess.SQUARES:
            if len({white, queen, black}) != 3:
                continue
            b = chess.Board(None)
            for sq, piece in [(white, chess.Piece(chess.KING, chess.WHITE)),
                              (queen, chess.Piece(chess.QUEEN, chess.WHITE)),
                              (black, chess.Piece(chess.KING, chess.BLACK))]:
                b.set_piece_at(sq, piece)
            b.turn = chess.WHITE
            status, actual_corner, _ = get_quarter_cage(b)
            if not b.is_valid() or status != 'VALID' or actual_corner != corner or white == support:
                continue
            checked += 1
            wf, wr = chess.square_file(white), chess.square_rank(white)
            sf, sr = chess.square_file(support), chess.square_rank(support)
            if wf == sf or wr == sr:
                continue
            df, dr = (1 if sf > wf else -1), (1 if sr > wr else -1)
            diagonal = chess.square(wf + df, wr + dr)
            if inside(diagonal):
                detours += 1
                straight = [chess.square(wf + df, wr), chess.square(wf, wr + dr)]
                outside = [sq for sq in straight if not inside(sq)]
                assert len(outside) == 1
                rule, moves = get_permitted_moves(b, 'CONTINUE_4_1')
                assert rule == '4.1' and [m.to_square for m, _ in moves] == outside

b = chess.Board('8/8/8/8/4K3/5Q2/8/k7 w - - 0 1')
rule, moves = get_permitted_moves(b, 'START')
assert rule == '2.1' and [m.uci() for m, _ in moves] == ['f3c3']
print(json.dumps({'phase_four_legal_geometries_checked': checked,
                  'detour_positions_with_exactly_one_outside_step': detours,
                  'suggested_invalid_cage_example': {'fen': b.fen(), 'actual_initial_rule': rule,
                      'actual_initial_moves': [b.san(m) for m, _ in moves]},
                  'selector_used': 'original frozen independent Gemini selector'}, indent=2))
