"""Reproduce the half-board target and CF4-continuation experiments in WSL.

Historical driver for runtime source 2e054edc95ffb422; it refuses other checkouts.

Production source is read only. Throw-away variants and graphs live in target/.
Run with Ubuntu's Python and Rust toolchain. --reuse uses existing variant graphs.
"""

from historical_scope import require_checkout_source
import argparse
from collections import Counter
from functools import lru_cache
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import chess

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
import method_tools
import method_graph


def prepare(folder):
    variant = ROOT / 'target' / folder / 'variant'
    variant.mkdir(parents=True, exist_ok=True)
    shutil.copytree(ROOT / 'src', variant / 'src', dirs_exist_ok=True)
    for name in ('Cargo.toml', 'Cargo.lock'):
        shutil.copy2(ROOT / name, variant / name)
    path = variant / 'src/krk/half.rs'
    text = path.read_text()
    if folder == 'half-king-target':
        start = text.index('        let step = square_at(', text.index('    if king_in_frame != target'))
        end = text.index('\n    }\n    let king_between', start)
        text = text[:start] + '''        let target = back(target);
        let distance = |square| {
            (file_of(square) - file_of(target)).abs()
                .max((rank_of(square) - rank_of(target)).abs())
        };
        return actions(
            legal.iter().copied().filter(|&(next_king, next_rook)| {
                next_rook == rook
                    && distance(next_king) < distance(king)
                    && cage(next_king, rook, black, axis).is_some()
                    && rook_safe(rook, black, next_king)
            }),
            cage_rule(axis, 5),
            Some(axis),
        );''' + text[end:]
    else:
        replacements = [
            ('    quick: Option<(usize, u8)>,', '    quick: Option<(usize, u8)>,\n    after_check: bool,'),
            ('            axis: sole_axis(king, rook, black),', '            after_check: false,\n            axis: sole_axis(king, rook, black),'),
            ('Self { axis, quick: None }', 'Self { axis, quick: None, after_check: false }'),
            ('    pub fn advance(&mut self, action: Action) {', '    pub fn advance(&mut self, action: Action) {\n        self.after_check = action.rule == Rule::CF4;'),
            ('        allowed_moves(king, rook, black, self.axis)', '''        if self.after_check {
            let Some((_, orientation)) = cage(king, rook, black, Axis::File) else { return Vec::new(); };
            let k = north_frame(orientation, king);
            let r = north_frame(orientation, rook);
            let b = north_frame(orientation, black);
            let target = square_at(file_of(b) + if file_of(b) <= 3 { 1 } else { -1 }, rank_of(r) - 1);
            let step = square_at(file_of(k) + (file_of(target) - file_of(k)).signum(),
                                 rank_of(k) + (rank_of(target) - rank_of(k)).signum());
            let movement = (from_north_frame(orientation, step), rook);
            return actions(legal_moves(king, rook, black).into_iter().filter(|&m| m == movement
                && rook_safe(rook, black, m.0) && cage(m.0, rook, black, Axis::File).is_some()),
                Rule::CF5, Some(Axis::File));
        }
        allowed_moves(king, rook, black, self.axis)'''),
        ]
        for old, new in replacements:
            assert text.count(old) == 1, old
            text = text.replace(old, new)
    path.write_text(text)
    env = dict(os.environ, CARGO_TARGET_DIR=str(variant.parent / 'build'))
    subprocess.run(['cargo', 'build', '--release', '--bin', 'krk_daniel'], cwd=variant, env=env, check=True)
    binary = variant.parent / 'build/release/krk_daniel'
    with (variant.parent / 'graph.tsv').open('w') as out:
        subprocess.run([str(binary), '--half', 'graph'], stdout=out, check=True)


def summarize(graph):
    values = []
    states = failures = 0
    identity = None
    for line in graph.open():
        row = line.rstrip('\n').split('\t')
        if row[0] == 'source':
            identity = row[1]
        elif row[0] == 'node':
            states += 1
            failures += row[3] == '1'
            if row[2] == '1':
                values.append(None if row[4] == '-' else int(row[4]))
    mating = [v for v in values if v is not None]
    return dict(source=identity, starts=len(values), mating_starts=len(mating),
                failing_starts=len(values)-len(mating), states=states, local_failures=failures,
                maximum=max(mating), mean=sum(mating)/len(mating))


def after_check_counts(graph):
    outgoing = {}; checks = []
    for line in graph.open():
        row = line.rstrip('\n').split('\t')
        if row[0] == 'edge':
            outgoing.setdefault(row[1], set()).add(row[-1])
            if row[-1] == 'CF4 Check' and row[5] != '-':
                checks.append(row[5])
    counts = Counter(tuple(sorted(outgoing[child])) for child in checks)
    return {' / '.join(labels): count for labels, count in counts.items()}


def check_definition(graph):
    nodes = {}; seen = set(); counts = Counter()
    for line in graph.open():
        row = line.rstrip('\n').split('\t')
        if row[0] == 'node':
            nodes[row[1]] = row[5]

    @lru_cache(None)
    def expected(fen, label):
        board = chess.Board(fen)
        k = board.king(chess.WHITE)
        r, = board.pieces(chess.ROOK, chess.WHITE)
        b = board.king(chess.BLACK)
        kx, ky = chess.square_file(k), chess.square_rank(k)
        rx, ry = chess.square_file(r), chess.square_rank(r)
        bx, by = chess.square_file(b), chess.square_rank(b)
        sign = lambda n: (n > 0) - (n < 0)
        if label.startswith('CR'):
            tx, ty = bx + (1 if bx <= 3 else -1), ry + sign(ky-ry)
        else:
            tx, ty = rx + sign(kx-rx), by + (1 if by <= 3 else -1)
        assert sorted((abs(tx-bx), abs(ty-by))) == [1, 2]
        target = chess.square(tx, ty)
        dest = chess.square(kx + sign(tx-kx), ky + sign(ty-ky))
        move = chess.Move(k, dest)
        assert move in board.legal_moves
        assert chess.square_distance(dest, target) < chess.square_distance(k, target)
        return move.uci()

    for line in graph.open():
        row = line.rstrip('\n').split('\t')
        if row[0] != 'edge' or row[-1] not in ('CR6 King approach', 'CF5 King approach'):
            continue
        key = (row[1], row[2])
        if key in seen:
            continue
        seen.add(key)
        assert row[3] == expected(nodes[row[1]], row[-1])
        counts[row[-1]] += 1
    board = chess.Board('8/8/8/8/8/K1k5/8/1R6 w - - 0 1')
    for move in ('b1c1', 'c3d2', 'a3b3', 'd2c1'):
        assert chess.Move.from_uci(move) in board.legal_moves
        board.push_uci(move)
    assert not board.pieces(chess.ROOK, chess.WHITE)
    return dict(counts)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--reuse', action='store_true')
    parser.add_argument('--skip-replay', action='store_true')
    args = parser.parse_args()
    require_checkout_source('2e054edc95ffb422', 'half-board target experiment', missing_snapshot=True)
    baseline = ROOT / 'target/half-startup-split/rank-split.tsv'
    if not args.reuse:
        baseline.parent.mkdir(parents=True, exist_ok=True)
        env = dict(os.environ, CARGO_TARGET_DIR=str(ROOT / 'target/wsl-tests'))
        subprocess.run(['cargo', 'build', '--release', '--bin', 'krk_daniel'], cwd=ROOT, env=env, check=True)
        with baseline.open('w') as out:
            subprocess.run([str(ROOT / 'target/wsl-tests/release/krk_daniel'), '--half', 'graph'], stdout=out, check=True)
    results = {'baseline': summarize(baseline)}
    assert results['baseline']['source'] == method_tools.source_digest()
    results['after_cf4'] = after_check_counts(baseline)
    results['definition'] = check_definition(baseline)
    try:
        for folder in ('half-king-target', 'half-check-follow'):
            if not args.reuse:
                prepare(folder)
            graph = ROOT / 'target' / folder / 'graph.tsv'
            method_tools.ROOT = ROOT / 'target' / folder / 'variant'
            results[folder] = summarize(graph)
            assert results[folder]['source'] == method_tools.source_digest()
            if not args.skip_replay:
                with graph.open() as stream:
                    results[folder]['independent_replay'] = method_graph.verify(stream, 'half')
    finally:
        method_tools.ROOT = ROOT
    print(json.dumps(results, indent=2))


if __name__ == '__main__':
    main()
