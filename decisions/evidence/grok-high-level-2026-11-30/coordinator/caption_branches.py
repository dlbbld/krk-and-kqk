#!/usr/bin/env python3
"""Coordinator recheck of Grok's quarter-board caption finding.

usage: caption_branches.py <games dir>
For every PGN comment that contains "staying outside the valid quarter cage", report the position
before the move, the lock square the comment names, and which branch of 4.R4 / 4.F4 selects the move
(read from the written rule: 1 = king on the lock square's rank/file, 2 = king on the rook's rank/file,
3 = otherwise). Chooses no move.
"""
import sys, re, pathlib
import chess, chess.pgn

for path in sorted(pathlib.Path(sys.argv[1]).glob('*.pgn')):
    game = chess.pgn.read_game(open(path, encoding='utf-8'))
    def walk(node):
        for child in node.variations:
            c = child.comment
            if 'staying outside the valid quarter cage' in c:
                b = node.board()
                rule = re.search(r'%rule ([0-9A-Z.]+)', c).group(1)
                lock = chess.parse_square(re.search(r'lock square, ([a-h][1-8])', c).group(1))
                k, r = b.king(chess.WHITE), next(iter(b.pieces(chess.ROOK, chess.WHITE)))
                line = chess.square_rank if rule == '4.R4' else chess.square_file
                branch = 1 if line(k) == line(lock) else 2 if line(k) == line(r) else 3
                mv = child.move
                step = 'diagonal' if chess.square_file(mv.from_square) != chess.square_file(mv.to_square) and chess.square_rank(mv.from_square) != chess.square_rank(mv.to_square) else 'straight'
                print(f'{path.name}\t{b.fullmove_number}.{b.san(mv)}\t{rule} branch {branch}\t{step}\tlock {chess.square_name(lock)}\t{b.board_fen()}')
            walk(child)
    walk(game)
