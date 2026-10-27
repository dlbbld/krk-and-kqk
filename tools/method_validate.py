"""Independent sample replay, with an optional complete exported-graph check."""
import argparse
from pathlib import Path
import random
import subprocess
import tempfile
import chess
from method_tools import artifact_identity, build_game, checked_run, command, position, records


def starts(method, count):
    randomizer = random.Random(0)
    seen = set()
    piece = chess.QUEEN if method in ('queen', 'queen-push', 'queen-half', 'queen-quarter') else chess.ROOK
    while len(seen) < count:
        king, queen, black = randomizer.sample(range(64), 3)
        board = chess.Board(None)
        for square, kind, color in [(king, chess.KING, chess.WHITE),
                                     (queen, piece, chess.WHITE), (black, chess.KING, chess.BLACK)]:
            board.set_piece_at(square, chess.Piece(kind, color))
        fen = board.fen()
        if board.is_valid() and fen not in seen:
            position(fen, method)
            seen.add(fen)
            yield fen


def run(default):
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument('--half', '--daniel', action='store_true')
    group.add_argument('--half-optimized', action='store_true')
    group.add_argument('--quarter', action='store_true')
    parser.add_argument('--n', type=int, default=400)
    parser.add_argument('--graph', action='store_true', help='check every exported state, choice and reply')
    args = parser.parse_args()
    if default == 'queen-push' and any((args.half, args.half_optimized, args.quarter)):
        parser.error('the Knight Push validator selects only Knight Push')
    if args.n < 1 or args.n > 144508:
        parser.error('--n must be between 1 and 144508')
    if default == 'queen' and args.half_optimized:
        parser.error('use krk_validate.py to choose a KRK method')
    method = ('queen-half' if default == 'queen' and args.half else
              'queen-quarter' if default == 'queen' and args.quarter else
              'quarter' if args.quarter else 'half-optimized' if args.half_optimized else default)
    artifact_identity(method)
    if args.graph:
        from method_graph import verify
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'graph.tsv'
            with path.open('w', encoding='utf-8') as output:
                result = subprocess.run(command(method, 'graph'), stdout=output,
                                        stderr=subprocess.PIPE, text=True)
            if result.returncode or result.stderr.strip():
                raise ValueError(f'graph producer failed: {result.stderr!r}')
            with path.open(encoding='utf-8') as stream:
                total, converted, longest = verify(stream, method)
            print(f'{method}: graph checked; {converted}/{total} exported roots mate; longest {longest}')
            if converted != total:
                raise ValueError('some starting positions do not mate under every allowed choice')
    fens = list(starts(method, args.n))
    output = checked_run(command(method, 'game'), '\n'.join(fens) + '\n')
    for fen, moves in records(output, fens):
        build_game(fen, moves, method)
    print(f'{method}: {len(fens)} complete longest-line games replayed legally to mate')
