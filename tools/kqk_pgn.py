#!/usr/bin/env python3
"""Read KQK FENs, or complete `fen | uci` records, and produce checked PGNs."""
import sys
import argparse
from method_tools import artifact_identity, checked_run, command, position, records, render_games


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument('--half', action='store_true')
    group.add_argument('--quarter', action='store_true')
    group.add_argument('--knight-push', action='store_true')
    args = parser.parse_args()
    method = ('queen-half' if args.half else 'queen-quarter' if args.quarter else
              'queen-push' if args.knight_push else 'queen')
    lines = [line.strip() for line in sys.stdin if line.strip()]
    if not lines:
        raise ValueError('provide starting FENs or game records')
    identity = artifact_identity(method)
    if all(' | ' in line for line in lines):
        rows = records('\n'.join(lines))
        # A supplied record must be the current producer's longest line.
        fens = [fen for fen, _ in rows]
        current = records(checked_run(command(method, 'game'), '\n'.join(fens) + '\n'), fens)
        if current != rows:
            raise ValueError('supplied games differ from the current longest-line output')
    elif any(' | ' in line for line in lines):
        raise ValueError('do not mix FENs and game records')
    else:
        for fen in lines:
            position(fen, method)
        rows = records(checked_run(command(method, 'game'), '\n'.join(lines) + '\n'), lines)
    print(render_games(rows, method, identity), end='')


if __name__ == '__main__':
    try:
        main()
    except (ValueError, OSError) as error:
        sys.exit(f'kqk_pgn.py: {error}')
