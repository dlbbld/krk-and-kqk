#!/usr/bin/env python3
"""Reproduce the selective half-board switch measurement and independent checks.

Build with cargo build --release --bins, then run:
python tools/measure_one_strip.py --output <folder> --verify-graph
"""
import argparse
from collections import Counter, defaultdict
import csv
import hashlib
import io
import json
import os
from pathlib import Path
import subprocess
import tempfile

import chess
from method_graph import verify
from method_tools import ROOT, artifact_identity, build_game, checked_run, command, records, render_games, source_digest
from method_validate import starts

BIN = ROOT / 'target/release' / ('krk_one_strip_experiment.exe' if os.name == 'nt' else 'krk_one_strip_experiment')
EXAMPLE = '8/8/8/8/7k/1R6/5K2/8 w - - 0 1'


def graph_choices(path):
    """Extract choices by full position and remembered state, ignoring reply duplicates."""
    nodes, choices = {}, defaultdict(set)
    with path.open(encoding='utf-8') as stream:
        for raw in stream:
            row = raw.rstrip('\n').split('\t')
            if row[0] == 'node':
                nodes[row[1]] = (row[5], row[6])
            elif row[0] == 'edge':
                choices[row[1]].add((row[3], row[6]))
    return {state: choices[index] for index, state in nodes.items()}


def check_selective_rule(baseline_path, experiment_path):
    """Independently derive the trigger from python-chess board coordinates.

    The changed choices must be precisely the baseline choices filtered by the
    selective mandate, retaining the free axis choice and every other rule.
    """
    baseline = graph_choices(baseline_path)
    experiment = graph_choices(experiment_path)
    assert baseline.keys() == experiment.keys(), 'reachable state sets differ'
    changed, depths = 0, Counter()
    for (fen, memory), original in baseline.items():
        expected = set(original)
        board = chess.Board(fen)
        king, black = board.king(chess.WHITE), board.king(chess.BLACK)
        rook = next(iter(board.pieces(chess.ROOK, chess.WHITE)))
        kf, kr = chess.square_file(king), chess.square_rank(king)
        bf, br = chess.square_file(black), chess.square_rank(black)
        rf, rr = chess.square_file(rook), chess.square_rank(rook)
        if 'quick: None' in memory and abs(kf-bf) == abs(kr-br) == 2:
            midpoint = chess.square((kf+bf)//2, (kr+br)//2)
            switch = chess.Move(rook, midpoint)
            for prefix, perpendicular, kc, rc, bc, wall, midwall in (
                ('CR', bf, kr, rr, br, rr, chess.square_rank(midpoint)),
                ('CF', br, kf, rf, bf, rf, chess.square_file(midpoint)),
            ):
                depth = (7-rc if bc > rc else rc) if (kc-rc)*(bc-rc) < 0 else 0
                group = {choice for choice in original if choice[1].startswith(prefix)}
                if (group and depth > 1 and perpendicular in (0, 7)
                        and wall == midwall and switch in board.legal_moves):
                    retained = {choice for choice in group if choice[0] == switch.uci()}
                    assert len(retained) == 1, 'switch absent or ambiguous in released choices'
                    expected.difference_update(group)
                    expected.update(retained)
                    depths[depth] += 1
        assert experiment[(fen, memory)] == expected, f'wrong policy at {fen} {memory}'
        changed += expected != original
    return {'states_checked': len(baseline), 'changed_states': changed,
            'triggered_axis_states_by_depth': dict(sorted(depths.items()))}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--verify-graph', action='store_true')
    parser.add_argument('--samples', type=int, default=400)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    identity = artifact_identity('half')
    assert checked_run([str(BIN), 'build-id']).strip() == source_digest(), 'stale experiment binary'
    exp_identity = (source_digest(), hashlib.sha256(BIN.read_bytes()).hexdigest())
    text = checked_run([str(BIN), 'compare'])
    (args.output / 'position-comparison.csv').write_text(text, encoding='utf-8')
    rows = list(csv.DictReader(io.StringIO(text)))
    assert len(rows) == 175168 and len({r['fen'] for r in rows}) == 175168
    before = [int(r['baseline']) for r in rows]
    after = [int(r['mandatory_one_strip']) for r in rows]
    deltas = [b-a for a, b in zip(before, after)]
    biggest = min(deltas)
    max_before, max_after = max(before), max(after)
    summary = {
        'release_commit': '64c6e0ecf4226fc1cbbf98f4ca5392d24e30fa64',
        'source_identity': identity[0], 'legal_starts': len(rows),
        'baseline': {'mean': sum(before)/len(before), 'maximum': max_before},
        'selective_switch': {'mean': sum(after)/len(after), 'maximum': max_after},
        'shorter': sum(d < 0 for d in deltas), 'same': sum(d == 0 for d in deltas),
        'longer': sum(d > 0 for d in deltas), 'delta_distribution': dict(sorted(Counter(deltas).items())),
        'largest_saving': -biggest,
        'largest_saving_starts': [r for r in rows if int(r['delta']) == biggest],
        'longest_baseline_starts': [r for r in rows if int(r['baseline']) == max_before],
        'longest_selective_starts': [r for r in rows if int(r['mandatory_one_strip']) == max_after],
    }
    special = list(dict.fromkeys([
        EXAMPLE, summary['longest_baseline_starts'][0]['fen'],
        summary['longest_selective_starts'][0]['fen'], summary['largest_saving_starts'][0]['fen'],
    ]))
    summary['example'] = next(r for r in rows if r['fen'] == EXAMPLE)
    sample_fens = list(starts('half', args.samples))
    for method, producer, ident in [('half', command('half', 'game'), identity),
                                     ('one-strip', [str(BIN), 'game'], exp_identity)]:
        replayed = records(checked_run(producer, '\n'.join(special + sample_fens)+'\n'), special + sample_fens)
        for fen, moves in replayed:
            build_game(fen, moves, method)
        (args.output / (method+'-longest-lines.pgn')).write_text(
            render_games(replayed[:len(special)], method, ident), encoding='utf-8')
        summary[method+'_replayed_games'] = len(replayed)
        print(f'{method}: {len(replayed)} longest lines replayed legally to mate', flush=True)
    if args.verify_graph:
        with tempfile.TemporaryDirectory() as folder:
            paths = []
            for method, producer in [('half', command('half', 'graph')), ('one-strip', [str(BIN), 'graph'])]:
                path = Path(folder) / (method+'.tsv')
                with path.open('w', encoding='utf-8') as stream:
                    subprocess.run(producer, stdout=stream, check=True)
                with path.open(encoding='utf-8') as stream:
                    result = verify(stream, method)
                assert result[0] == result[1] == 175168
                summary[method+'_independent_graph'] = result
                paths.append(path)
                print(f'{method}: complete independent graph check {result}', flush=True)
            summary['independent_policy_check'] = check_selective_rule(*paths)
            print(f"independent policy check: {summary['independent_policy_check']}", flush=True)
    (args.output / 'measurement-summary.json').write_text(json.dumps(summary, indent=2)+'\n', encoding='utf-8')
    print(json.dumps({k: summary[k] for k in ('baseline', 'selective_switch', 'shorter', 'same', 'longer', 'example')}, indent=2))


if __name__ == '__main__':
    main()
