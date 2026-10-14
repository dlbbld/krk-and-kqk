"""Compare edge/inward waiting with the previous king-between waiting algorithm.

Default: run in WSL to build the current method and a throw-away legacy copy.
Alternatively pass --before and --after to compare existing complete graphs.
"""
import argparse
from collections import Counter
from itertools import zip_longest
import json
import os
from pathlib import Path
import shutil
import subprocess
import chess

ROOT = Path(__file__).resolve().parents[2]
LEGACY = '''    let king_between = (file_of(rook_in_frame) < file_of(king_in_frame)
        && file_of(king_in_frame) < file_of(black_in_frame))
        || (file_of(black_in_frame) < file_of(king_in_frame)
            && file_of(king_in_frame) < file_of(rook_in_frame));
    let waiting: Vec<_> = along
        .into_iter()
        .filter(|&(_, next_rook)| {
            !king_between
                || (file_of(north_frame(orientation, next_rook)) - file_of(black_in_frame)).signum()
                    == (file_of(rook_in_frame) - file_of(black_in_frame)).signum()
        })
        .collect();
    let farthest = waiting
        .iter()
        .map(|&(_, next_rook)| {
            (file_of(north_frame(orientation, next_rook)) - file_of(black_in_frame)).abs()
        })
        .max();
    actions(
        waiting.into_iter().filter(|&(_, next_rook)| {
            Some((file_of(north_frame(orientation, next_rook)) - file_of(black_in_frame)).abs())
                == farthest
        }),
        cage_rule(axis, 6),
        Some(axis),
    )
}
'''


def build_graph(project, target, graph):
    env = dict(os.environ, CARGO_TARGET_DIR=str(target))
    subprocess.run(['cargo', 'build', '--release', '--bin', 'krk_daniel'],
                   cwd=project, env=env, check=True)
    with graph.open('w') as out:
        subprocess.run([str(target / 'release/krk_daniel'), '--half', 'graph'],
                       stdout=out, check=True)


def prepare():
    scratch = ROOT / 'target/half-wait-edge-adoption'
    legacy = scratch / 'legacy'
    legacy.mkdir(parents=True, exist_ok=True)
    shutil.copytree(ROOT / 'src', legacy / 'src', dirs_exist_ok=True)
    for name in ('Cargo.toml', 'Cargo.lock'):
        shutil.copy2(ROOT / name, legacy / name)
    path = legacy / 'src/krk/half.rs'
    text = path.read_text()
    marker = '    let edge = if file_of(black_in_frame) <= 3'
    assert text.count(marker) == 1
    start = text.index(marker)
    assert text[start:].count('\n}\n') == 1, 'waiting must end the final function'
    path.write_text(text[:start] + LEGACY)
    before, after = scratch / 'legacy.tsv', scratch / 'adopted.tsv'
    build_graph(legacy, scratch / 'legacy-build', before)
    build_graph(ROOT, ROOT / 'target/wsl-tests', after)
    return before, after


def compare(before, after):
    nodes = {}; seen = set(); counts = Counter(); records = 0
    sources = []; roots = []; states = 0
    with before.open() as old_stream, after.open() as new_stream:
        for old, new in zip_longest(old_stream, new_stream):
            assert old is not None and new is not None, 'record count changed'
            a, b = old.rstrip('\n').split('\t'), new.rstrip('\n').split('\t')
            if a[0] == 'source':
                assert b[0] == 'source'
                sources = [a[1], b[1]]
                continue
            if a[0] == 'edge' and a[-1] in ("CR7 Wait on our king's side", 'CR8 Wait along the rank'):
                a[-1] = 'CR7 Wait'
            assert a == b, (a, b)
            records += 1
            if b[0] == 'node':
                nodes[b[1]] = b[5]
                states += 1
                if b[2] == '1':
                    assert b[3] == '0' and b[4] != '-'
                    roots.append(int(b[4]))
            elif b[0] == 'edge' and b[-1] in ('CR7 Wait', 'CF6 Wait'):
                key = (b[1], b[2])
                if key in seen:
                    continue
                seen.add(key)
                board = chess.Board(nodes[b[1]])
                rook, = board.pieces(chess.ROOK, chess.WHITE)
                black = board.king(chess.BLACK)
                axis = 'rank' if b[-1] == 'CR7 Wait' else 'file'
                coordinate = chess.square_file if axis == 'rank' else chess.square_rank
                edge = 7 if coordinate(black) <= 3 else 0
                target = edge if coordinate(rook) != edge else (1 if edge == 0 else 6)
                move = chess.Move.from_uci(b[3])
                assert move in board.legal_moves
                assert coordinate(move.to_square) == target
                perpendicular = chess.square_rank if axis == 'rank' else chess.square_file
                assert perpendicular(move.to_square) == perpendicular(rook)
                counts[axis + ('_edge' if coordinate(rook) != edge else '_inward')] += 1
    assert len(roots) == 175168
    return dict(before_source=sources[0], after_source=sources[1], identical_records=records,
                states=states, mating_starts=len(roots), maximum=max(roots),
                mean=sum(roots)/len(roots), waiting_choices=dict(counts))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--before', type=Path)
    parser.add_argument('--after', type=Path)
    args = parser.parse_args()
    if bool(args.before) != bool(args.after):
        parser.error('pass both --before and --after, or neither')
    before, after = (args.before, args.after) if args.before else prepare()
    print(json.dumps(compare(before, after), indent=2))


if __name__ == '__main__':
    main()
