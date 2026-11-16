"""Independent replay, source identity and process checks for the fixed methods."""
import hashlib
import os
from pathlib import Path
import re
import subprocess

import chess
import chess.pgn

ROOT = Path(__file__).resolve().parents[1]
# Must mirror SOURCE_FILES in src/lib.rs, in the same order: the identity is
# an FNV-1a hash over these files' contents in exactly this sequence.
SOURCE_FILES = (
    'src/lib.rs', 'src/board.rs', 'src/core.rs',
    'src/krk.rs', 'src/krk/half.rs', 'src/krk/quarter.rs',
    'src/kqk.rs', 'src/kqk/knight_follow.rs', 'src/kqk/position.rs',
    'src/bin/support/measurement.rs', 'src/bin/support/cli.rs',
    'src/bin/krk_daniel.rs', 'src/bin/krk_multi.rs', 'src/bin/kqk_daniel.rs',
    'src/krk/half_one_strip.rs', 'src/bin/krk_one_strip_experiment.rs',
    'src/kqk/half.rs', 'src/kqk/geometry.rs',
    'src/kqk/quarter.rs',
    'src/kqk/knight_push.rs', 'src/kqk/knight_push/geometry.rs',
    'src/kqk/knight_push/position.rs',
)
METHODS = {'half': 'KRK half-board',
           'half-optimized': 'KRK half-board optional optimization',
           'one-strip': 'KRK half-board mandatory one-strip switch',
           'quarter': 'KRK quarter-board',
           'queen': 'KQK knight follow method',
           'queen-push': 'KQK knight push method',
           'queen-half': 'KQK half-board',
           'queen-quarter': 'KQK quarter-board development draft'}


def executable(method):
    name = {'queen': 'kqk_daniel', 'queen-push': 'kqk_daniel', 'queen-half': 'kqk_daniel', 'queen-quarter': 'kqk_daniel', 'one-strip': 'krk_one_strip_experiment'}.get(method, 'krk_daniel')
    # WSL validation keeps its artifacts separate from native Windows builds.
    directory = Path(os.environ.get('METHOD_BINARY_DIR', ROOT / 'target/release'))
    return directory / (name + ('.exe' if os.name == 'nt' else ''))


def command(method, mode):
    args = [str(executable(method))]
    if method in ('queen-half', 'queen-quarter'):
        args.append('--half' if method == 'queen-half' else '--quarter')
    elif method == 'queen-push':
        args.append('--knight-push')
    elif method not in ('queen', 'one-strip'):
        args.append('--' + method)
    return args + [mode]


def checked_run(args, input_text=''):
    result = subprocess.run(args, input=input_text, capture_output=True,
                            text=True, cwd=ROOT)
    if result.returncode or result.stderr.strip():
        raise ValueError(f'producer failed (exit {result.returncode}): {result.stderr.strip()!r}')
    return result.stdout


def source_digest():
    value = 0xcbf29ce484222325
    for name in SOURCE_FILES:
        for byte in (ROOT / name).read_bytes().replace(b'\r\n', b'\n'):
            value = ((value ^ byte) * 0x100000001b3) & 0xffffffffffffffff
    return f'{value:016x}'


def checked_graph_source(text, method):
    """Bind a model comparison to the current source and requested method.

    This checks the producer's identity headers, not chess legality or graph
    completeness. Those remain the independent graph verifier's job.
    """
    first = text.split('\n', 2)
    expected = source_digest()
    if (len(first) < 2 or first[0].rstrip('\r') != 'source\t' + expected
            or first[1].rstrip('\r') != 'method\t' + METHODS[method]):
        raise ValueError('graph identity or method mismatch; rebuild the selected binary')
    return expected


def artifact_identity(method):
    reported = checked_run(command(method, 'build-id')).strip()
    expected = source_digest()
    if reported != expected:
        raise ValueError(f'stale executable: source {reported!r}, checkout {expected!r}; rebuild')
    return expected, hashlib.sha256(executable(method).read_bytes()).hexdigest()


def position(fen, method):
    board = chess.Board(fen)
    piece = chess.QUEEN if method in ('queen', 'queen-push', 'queen-half', 'queen-quarter') else chess.ROOK
    expected = {(chess.KING, chess.WHITE): 1, (piece, chess.WHITE): 1,
                (chess.KING, chess.BLACK): 1}
    actual = {(kind, color): len(board.pieces(kind, color))
              for kind in chess.PIECE_TYPES for color in chess.COLORS
              if board.pieces(kind, color)}
    if (not board.is_valid() or board.turn != chess.WHITE or actual != expected
            or board.castling_rights or board.ep_square is not None):
        raise ValueError(f'invalid {METHODS[method]} White-to-move position: {fen!r}')
    return board


def records(output, expected_fens=None):
    rows = []
    for line in output.splitlines():
        if not line.strip():
            continue
        parts = line.split(' | ')
        if len(parts) != 2:
            raise ValueError(f'malformed game record: {line!r}')
        fen, moves = parts
        moves = moves.split()
        if not moves or any(not re.fullmatch('[a-h][1-8][a-h][1-8]', move) for move in moves):
            raise ValueError(f'missing or malformed moves: {line!r}')
        rows.append((fen, moves))
    if expected_fens is not None and [fen for fen, _ in rows] != list(expected_fens):
        raise ValueError('missing, extra, reordered or mismatched starting positions')
    if not rows:
        raise ValueError('producer returned no games')
    return rows


def build_game(fen, moves, method):
    board = position(fen, method)
    game = chess.pgn.Game()
    game.setup(board)
    game.headers['Event'] = METHODS[method]
    game.headers['Site'] = 'All permitted White choices and legal Black replies'
    game.headers['White'] = METHODS[method]
    game.headers['Black'] = 'Longest permitted continuation'
    node = game
    for token in moves:
        move = chess.Move.from_uci(token)
        if move not in board.legal_moves:
            raise ValueError(f'illegal move {token!r} at {board.fen()}')
        if board.turn == chess.BLACK and board.is_capture(move):
            raise ValueError('the method permits capture of the mating piece')
        node = node.add_variation(move)
        board.push(move)
    if not board.is_checkmate():
        raise ValueError(f'line does not end in checkmate: {board.fen()}')
    game.headers['Result'] = '1-0'
    return game


def render_games(rows, method, identity):
    games = []
    for fen, moves in rows:
        game = build_game(fen, moves, method)
        source, binary = identity
        game.headers['Source'] = source
        game.headers['BinarySHA256'] = binary
        game.headers['Annotator'] = 'Source identity checked; executable digest observed'
        games.append(game.accept(chess.pgn.StringExporter(
            headers=True, variations=False, comments=False)))
    return '\n\n'.join(games) + '\n'
