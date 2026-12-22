#!/usr/bin/env python3
"""Replay one KBBK development line with python-chess and optionally save a PGN.

This checks the moves and game history. The Rust controller supplies the rule
labels and chooses the line. This replay does not establish a worst-case bound.
"""
import argparse
import hashlib
import os
from pathlib import Path
import re
import subprocess
import sys

import chess
import chess.pgn


ROOT = Path(__file__).resolve().parents[1] / 'kbbk'
BINARY = ROOT / 'target' / 'release' / ('kbbk_daniel.exe' if os.name == 'nt' else 'kbbk_daniel')
# Same order and CRLF normalisation as the standalone Rust build-id.
SOURCES = ('Cargo.toml', 'src/lib.rs', 'src/position.rs', 'src/controller.rs',
           'src/audit.rs', 'src/bin/kbbk_daniel.rs')


def source_digest():
    value = 0xcbf29ce484222325
    for name in SOURCES:
        for byte in (ROOT / name).read_bytes().replace(b'\r\n', b'\n'):
            value = ((value ^ byte) * 0x100000001b3) & 0xffffffffffffffff
    return f'{value:016x}'


def run(binary, *args):
    result = subprocess.run([binary, *args], capture_output=True, encoding='utf-8')
    if result.returncode or result.stderr.strip():
        raise ValueError(f'KBBK producer failed (exit {result.returncode}) {result.stderr.strip()}')
    return result.stdout


def position(fen):
    board = chess.Board(fen)
    bishops = board.pieces_mask(chess.BISHOP, chess.WHITE)
    if (board.fen() != fen or not board.is_valid() or board.turn != chess.WHITE
            or board.halfmove_clock != 0 or board.occupied.bit_count() != 4
            or not bishops & chess.BB_DARK_SQUARES or not bishops & chess.BB_LIGHT_SQUARES):
        raise ValueError(f'expected a legal KBBK start with White to move and clock zero, got {fen!r}')
    return board


def build_game(output, expected_fen=None):
    """Require a complete TSV line, including a fresh six-field FEN before every ply."""
    lines = output.splitlines()
    if len(lines) < 2 or lines[0] != 'fen\tmove\trule\tname':
        raise ValueError('missing KBBK header or moves')
    # Starting with White, the 50th White move is ply 99.
    if len(lines) - 1 > 99:
        raise ValueError('line extends beyond the 50th White move')
    start = lines[1].split('\t', 1)[0]
    if expected_fen is not None and start != expected_fen:
        raise ValueError('producer returned a different starting FEN')
    board = position(start)
    game = chess.pgn.Game()
    game.setup(board)
    game.headers['Event'] = 'KBBK development'
    game.headers['White'] = 'King and two bishops'
    game.headers['Black'] = 'Lone king'
    node = game
    for ply, line in enumerate(lines[1:], 1):
        fields = line.split('\t')
        if len(fields) != 4:
            raise ValueError(f'malformed KBBK record at ply {ply}')
        fen, token, rule, name = fields
        if fen != board.fen():
            raise ValueError(f'FEN mismatch at ply {ply}, expected {board.fen()}')
        move = chess.Move.from_uci(token)
        if move not in board.legal_moves:
            raise ValueError(f'illegal move {token!r} at ply {ply}')
        node = node.add_variation(move)
        if board.turn == chess.WHITE:
            if (not re.fullmatch(r'1\.(?:1[abc]|7a)|\d+\.[A-Z]?\d+(?:\(\d+\))?', rule)
                    or not name.strip() or name == '-' or '{' in name or '}' in name):
                raise ValueError(f'invalid White rule or name at ply {ply}')
            node.comment = f'[%rule {rule}] {name}.'
        elif (rule, name) != ('-', '-'):
            raise ValueError(f'unexpected Black rule at ply {ply}')
        board.push(move)
        if board.is_stalemate():
            raise ValueError(f'stalemate after ply {ply}')
        if board.turn == chess.BLACK:
            # A defender could choose a different reply from the one recorded.
            if any(board.generate_legal_captures()):
                raise ValueError(f'Black can capture a bishop after ply {ply}')
            if board.can_claim_threefold_repetition():
                raise ValueError(f'Black can claim threefold repetition after ply {ply}')
    if board.turn != chess.BLACK or not board.is_checkmate():
        raise ValueError(f'line does not end in White checkmate at {board.fen()}')
    game.headers['Result'] = '1-0'
    game.headers['WhiteMoveCount'] = str(len(lines) // 2)
    return game


def validate(binary, fen=None):
    if fen is not None:
        position(fen)
    expected = source_digest()
    if run(binary, 'build-id').strip() != expected:
        raise ValueError('KBBK source identity mismatch, rebuild the executable')
    output = run(binary, 'longest') if fen is None else run(binary, 'line', fen)
    game = build_game(output, fen)
    game.headers['Source'] = expected
    game.headers['BinarySHA256'] = hashlib.sha256(binary.read_bytes()).hexdigest()
    return game


def central_pair(board):
    """Read each edge as the top. White's king may be inside the cage."""
    king = board.king(chess.BLACK)
    bishops = set(board.pieces(chess.BISHOP, chess.WHITE))

    def turn(square):
        return chess.square(7 - chess.square_rank(square), chess.square_file(square))

    for _ in range(4):
        x, y = chess.square_file(king), chess.square_rank(king)
        if y > x and x + y > 7:
            return (bishops == {chess.D4, chess.E4} or
                    (bishops == {chess.D5, chess.E5} and
                     king in (chess.D7, chess.E7, chess.C8, chess.D8, chess.E8, chess.F8)))
        king = turn(king)
        bishops = {turn(s) for s in bishops}
    return False


def flag_setup(game, label):
    """Warn in the replay and the exported score, even if the game mates."""
    board = game.board()
    for node in game.mainline():
        if board.turn == chess.WHITE:
            if node.comment.startswith('[%rule 0.1]'):
                return
            # Check the board after Black's reply. A newly chosen rule
            # number alone cannot signal that the central pair is ready.
            if central_pair(board):
                return
            move = f'{board.fullmove_number}.{board.san(node.move)}'
            if board.piece_type_at(node.move.from_square) == chess.KING:
                node.comment += ' This king move conflicts with the bishop-only setup objective.'
                print(f'{label} {move} moves the king before the pair')
            elif move.endswith('#'):
                print(f'{label} {move} is an early bishop mate')
        board.push(node.move)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--fen', help='start with White to move and clock zero (default: longest line)')
    parser.add_argument('--binary', type=Path, default=BINARY, help='path to kbbk_daniel')
    parser.add_argument('--pgn', type=Path, help='save the checked line with White rule comments')
    args = parser.parse_args()
    game = validate(args.binary.resolve(), args.fen)
    flag_setup(game, 'KBBK')
    if args.pgn:
        exporter = chess.pgn.StringExporter(headers=True, variations=False, comments=True)
        args.pgn.write_text(game.accept(exporter) + '\n', encoding='utf-8')
    count = (len(list(game.mainline_moves())) + 1) // 2
    unit = 'move' if count == 1 else 'moves'
    print(f'KBBK {game.headers["Source"]} replayed to mate in {count} White {unit}')


if __name__ == '__main__':
    try:
        main()
    except (ValueError, OSError) as error:
        sys.exit(f'kbbk_validate.py: {error}')
