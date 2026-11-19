#!/usr/bin/env python3
"""Compare the positions taught in The KRK Half-Board Method Book with the program.

Written for the high-level review of commit 1405aa5f. The positions and the
moves the book gives for them were read off the PDF pages by hand; nothing
here is taken from the book's HTML source. Each position is put to
`krk_daniel --half` and the complete set of permitted White moves is compared
with the moves the book shows or names. The Black replies the book calls
forced or complete are checked with python-chess.

Run from the repository root:
    python3 review-process/review/krk_half_method_book_positions.py \
        --controller target/release/krk_daniel
"""
import argparse
import subprocess
import sys

import chess


def board(wk, rook, bk, white_to_move=True):
    b = chess.Board(None)
    b.set_piece_at(chess.parse_square(wk), chess.Piece.from_symbol('K'))
    b.set_piece_at(chess.parse_square(rook), chess.Piece.from_symbol('R'))
    b.set_piece_at(chess.parse_square(bk), chess.Piece.from_symbol('k'))
    b.turn = chess.WHITE if white_to_move else chess.BLACK
    assert b.is_valid(), (wk, rook, bk)
    return b


def permitted(controller, mode, b):
    """All permitted White moves. `start` treats the position as a new game."""
    args = [controller, '--half', 'moves'] if mode == 'start' else \
        [controller, '--half', 'half-moves', mode]
    out = subprocess.run(args, input=b.fen() + '\n', capture_output=True,
                         text=True, check=True).stdout
    moves = set()
    for line in out.strip().splitlines():
        for item in line.split('|')[1].split():
            moves.add(item.split(':')[0])
    return sorted(moves)


# page and diagram, mode, White king, rook, Black king, moves given in the book
WHITE = [
    ('p1/p5 king behind the fence', 'rank', 'c3', 'h5', 'c6', ['c3d4']),
    ('p1/p2 check in opposition', 'rank', 'd4', 'h5', 'd6', ['h5h6']),
    ('p1/p6 check with mate trap', 'rank', 'c3', 'h4', 'b5', ['h4h5']),
    ('p1/p3 mate on the edge', 'rank', 'f6', 'b7', 'f8', ['b7b8']),
    ('p4 tighten as far as possible', 'rank', 'a1', 'h2', 'd6', ['h2h5']),
    ('p4 tightening square attacked', 'rank', 'c3', 'a4', 'b6', ['a4h4']),
    ('p4 evade the attack', 'rank', 'e6', 'h7', 'g8', ['h7a7']),
    ('p5 walk along the rank', 'rank', 'b4', 'h5', 'c6', ['b4c4']),
    ('p5 walk along the file', 'rank', 'd2', 'h5', 'c6', ['d2d3']),
    ('p5 wait on the approach square', 'rank', 'd4', 'h5', 'c6', ['h5g5']),
    ('p6 other side of the board', 'rank', 'f3', 'a4', 'g5', ['a4a5']),
    ('p7 rook waiting move', 'rank-step2', 'c3', 'h5', 'a4', ['h5g5']),
    ('p7 file mate', 'rank-step3', 'c3', 'g5', 'a3', ['g5a5']),
    ('p7 resume with a smaller cage', 'rank', 'c3', 'h5', 'c6', ['c3d4']),
    ('p11 choose a rank or file cage', 'start', 'c4', 'd1', 'a6', ['d1d5', 'd1b1']),
    ('p11 build on a guarded square', 'start', 'b1', 'h1', 'd2', ['h1c1']),
    ('p11 both directions offered', 'start', 'a1', 'b2', 'e3', ['a1b1', 'b2c2']),
    ('p11 choose rank play', 'rank', 'a1', 'b2', 'e3', ['a1b1']),
    ('p11 choose file play', 'file', 'a1', 'b2', 'e3', ['b2c2']),
    ('p12 reach a king-free edge line', 'start', 'c3', 'b3', 'e2', ['b3a3', 'b3b8', 'b3b1']),
    ('p12 build the rank cage', 'none', 'c3', 'a3', 'd1', ['a3a2']),
    ('p12 go to a corner', 'none', 'c3', 'a3', 'f2', ['a3a1', 'a3a8']),
    ('p12 build the file cage', 'none', 'c3', 'a1', 'e3', ['a1d1']),
    ('p13 go to another corner', 'none', 'c3', 'a1', 'e2', ['a1h1', 'a1a8']),
    ('p13 build the file cage', 'none', 'c3', 'h1', 'f2', ['h1d1']),
    ('p14 0.1 first move', 'start', 'a3', 'b6', 'a1', ['b6c6']),
    ('p14 0.2 first move', 'start', 'c1', 'f2', 'a1', ['f2f3']),
    ('p14 rook starts on b8', 'start', 'a3', 'b8', 'a1', ['b8c8']),
    ('p15 file check with mate trap', 'file', 'c3', 'd8', 'e2', ['d8e8']),
    ('p15 file waiting move', 'file-step2', 'c3', 'e8', 'd1', ['e8e7']),
    ('p15 rank mate', 'file-step3', 'c3', 'e7', 'c1', ['e7e1']),
    ('p15 approach across the file fence', 'file', 'c3', 'e8', 'f3', ['c3d4']),
    ('p15 file check in opposition', 'file', 'd4', 'e8', 'f4', ['e8f8']),
    ('p17 A', 'rank', 'h1', 'a2', 'e6', ['a2a5']),
    ('p17 B', 'file', 'f3', 'd8', 'c3', ['f3e4']),
    ('p17 C', 'start', 'f3', 'g3', 'd2', ['g3h3', 'g3g1', 'g3g8']),
    ('p17 D', 'rank', 'e4', 'a5', 'e6', ['a5a6']),
    ('p17 E first move', 'rank-step2', 'f3', 'a5', 'h4', ['a5b5']),
    ('p17 E second move', 'rank-step3', 'f3', 'b5', 'h3', ['b5h5']),
    ('p17 F', 'start', 'h3', 'g6', 'h1', ['g6f6']),
]

# page, White king, rook, Black king (Black to move), every legal reply per the book
BLACK = [
    ('p2 after Rh6+', 'd4', 'h6', 'd6', ['Kc7', 'Kd7', 'Ke7']),
    ('p7 after Rg5', 'c3', 'g5', 'a4', ['Ka3']),
    ('p10 after 11.Rb7', 'f6', 'b7', 'g8', ['Kf8', 'Kh8']),
    ('p10 after 12.Kg6', 'g6', 'b7', 'h8', ['Kg8']),
    ('p14 after Rc6', 'a3', 'c6', 'a1', ['Kb1']),
    ('p14 after Rc7', 'a3', 'c7', 'b1', ['Ka1']),
    ('p14 after Rf3', 'c1', 'f3', 'a1', ['Ka2']),
    ('p14 after Rg3', 'c1', 'g3', 'a2', ['Ka1']),
    ('p15 after Re7', 'c3', 'e7', 'd1', ['Kc1']),
    ('p18 D after Ra6+', 'e4', 'a6', 'e6', ['Kd7', 'Ke7', 'Kf7']),
    ('p18 E after Rb5', 'f3', 'b5', 'h4', ['Kh3']),
    ('p23 after 12.Kf7', 'f7', 'g2', 'h8', ['Kh7']),
]

# complete games: start, the book's main line in coordinate moves
GAMES = [
    ('p8-10 rank game', 'f4', 'd5', 'g6',
     'd5d6 g6f7 f4e5 f7e8 d6a6 e8d7 a6h6 d7c7 e5d5 c7d8 h6h7 d8e8 d5d6 '
     'e8f8 d6e6 f8g8 h7a7 g8h8 e6f6 h8g8 a7b7 g8h8 f6g6 h8g8 b7b8'),
    ('p21-23 file game', 'd6', 'e4', 'f7',
     'e4f4 f7g6 d6e5 g6h5 f4f1 h5g4 f1f8 g4g3 e5e4 g3h4 f8g8 h4h5 e4f4 '
     'h5h6 f4f5 h6h7 g8g1 h7h8 f5f6 h8h7 g1g2 h7h8 f6f7 h8h7 g2h2'),
]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--controller', default='target/release/krk_daniel')
    args = parser.parse_args()
    bad = 0
    for name, mode, wk, rook, bk, book in WHITE:
        got = permitted(args.controller, mode, board(wk, rook, bk))
        if got != sorted(book):
            bad += 1
            print(f'DIFFERENT {name}: book {sorted(book)}, program {got}')
    for name, wk, rook, bk, book in BLACK:
        b = board(wk, rook, bk, white_to_move=False)
        got = sorted(b.san(m) for m in b.legal_moves)
        if got != sorted(book):
            bad += 1
            print(f'DIFFERENT {name}: book {sorted(book)}, legal {got}')
    for name, wk, rook, bk, line in GAMES:
        out = subprocess.run([args.controller, '--half', 'game'],
                             input=board(wk, rook, bk).fen() + '\n',
                             capture_output=True, text=True, check=True).stdout
        if out.strip().split('|')[1].split() != line.split():
            bad += 1
            print(f'DIFFERENT {name}: not the program\'s longest line')
    print(f'{len(WHITE)} White decisions, {len(BLACK)} reply claims, '
          f'{len(GAMES)} complete games; differences: {bad}')
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
