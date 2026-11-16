"""Replay both complete graphs independently and check their longest-line bounds.

Run after building: python tools/checks/krk_half_optional_optimization_check.py
For WSL builds, add --bin target/wsl-tests/release/krk_daniel.

Fresh results go to ignored target/half-optional-optimization/results.json,
with the two longest games beside them. To record new evidence, name its
destination with --output. An existing file under decisions/evidence/ is
never overwritten: choose a new name for a new record.
"""
import argparse
import gc
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
from method_graph import verify
from method_tools import executable, source_digest, build_game


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--bin', type=Path, default=executable('half'))
    parser.add_argument('--output', type=Path, default=ROOT/'target/half-optional-optimization/results.json',
                        help='Destination for fresh results; name a new file under decisions/evidence/ to record evidence.')
    args = parser.parse_args()
    games = {method: args.output.parent/('krk-'+method+'-longest.pgn') for method in ('half', 'half-optimized')}
    for path in (args.output, *games.values()):
        assert not ((ROOT/'decisions/evidence').resolve() in path.resolve().parents and path.exists()), \
            f'Refusing to overwrite recorded evidence: {path}'
    args.output.parent.mkdir(parents=True, exist_ok=True)
    binary = args.bin.resolve()
    source = source_digest()
    assert subprocess.check_output([binary, 'build-id'], text=True).strip() == source
    scratch = ROOT/'target/half-optional-optimization'
    scratch.mkdir(parents=True, exist_ok=True)
    results = {'source': source, 'validation': 'Linux/WSL; independent python-chess graph replay', 'methods': {}}
    all_bounds = {}
    for method, maximum in [('half', 37), ('half-optimized', 31)]:
        graph = scratch/(method+'.tsv')
        with graph.open('w', encoding='utf-8') as stream:
            subprocess.run([binary, '--'+method, 'graph'], stdout=stream, check=True)
        print(f'{method}: exported graph; checking every choice and reply', flush=True)
        with graph.open(encoding='utf-8') as stream:
            checked = verify(stream, method)
        assert checked == (175168, 175168, maximum), checked
        bounds = {}
        states = edges = 0
        with graph.open(encoding='utf-8') as stream:
            for line in stream:
                v = line.rstrip('\n').split('\t')
                if v[0] == 'node':
                    states += 1
                    if v[2] == '1': bounds[v[5]] = int(v[4])
                elif v[0] == 'edge': edges += 1
        all_bounds[method] = bounds
        start = next(fen for fen, value in bounds.items() if value == maximum)
        line = subprocess.check_output([binary, '--'+method, 'game', start], text=True).strip()
        fen, moves = line.split(' | ')
        game = build_game(fen, moves.split(), method)
        assert (len(moves.split())+1)//2 == maximum
        games[method].write_text(str(game)+'\n', encoding='utf-8')
        results['methods'][method] = dict(legal_starts=175168, mating_starts=175168,
            states=states, edges=edges, maximum=maximum,
            mean_longest_line=sum(bounds.values())/len(bounds), longest_start=start)
        print(f'{method}: all starts verified, maximum {maximum}', flush=True)
        gc.collect()
    core, optimized = all_bounds['half'], all_bounds['half-optimized']
    assert core.keys() == optimized.keys()
    results['starts_with_shorter_bound'] = sum(optimized[fen] < bound for fen, bound in core.items())
    results['starts_with_equal_bound'] = sum(optimized[fen] == bound for fen, bound in core.items())
    results['starts_with_longer_bound'] = sum(optimized[fen] > bound for fen, bound in core.items())
    results['comparison_scope'] = ('The existing axis-switch variant skips the mate trap check; '
                                  'its lower maximum does not imply every starting bound is lower.')
    args.output.write_text(json.dumps(results, indent=2)+'\n', encoding='utf-8')
    print(json.dumps(results, indent=2), flush=True)


if __name__ == '__main__':
    main()
