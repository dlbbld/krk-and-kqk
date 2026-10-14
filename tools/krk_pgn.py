#!/usr/bin/env python3
"""Read KRK FENs and render independently replayed longest-line PGNs."""
import argparse
import sys
from method_tools import artifact_identity, checked_run, command, position, records, render_games


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    method = parser.add_mutually_exclusive_group()
    method.add_argument('--half', '--daniel', action='store_true')
    method.add_argument('--half-optimized', action='store_true')
    method.add_argument('--quarter', action='store_true')
    parser.add_argument('--half-board-examples', action='store_true')
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--json', action='store_true')
    args = parser.parse_args()
    if args.half_board_examples:
        from krk_half_board_examples import main as examples
        examples(as_json=args.json, check=args.check)
        return
    if args.check or args.json:
        parser.error('--check and --json apply to --half-board-examples')
    method = 'quarter' if args.quarter else 'half-optimized' if args.half_optimized else 'half'
    fens = [line.strip() for line in sys.stdin if line.strip()]
    if not fens:
        raise ValueError('provide at least one starting FEN')
    for fen in fens:
        position(fen, method)
    identity = artifact_identity(method)
    output = checked_run(command(method, 'game'), '\n'.join(fens) + '\n')
    print(render_games(records(output, fens), method, identity), end='')


if __name__ == '__main__':
    try:
        main()
    except (ValueError, OSError) as error:
        sys.exit(f'krk_pgn.py: {error}')
