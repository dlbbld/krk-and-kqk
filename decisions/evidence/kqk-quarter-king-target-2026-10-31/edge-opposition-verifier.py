"""Check Daniel's edge-opposition replacement against a fully replayed graph.

This is a focused equivalence measurement, not a fresh full graph replay.
Prepare/build orthogonal-edge-opposition with the king-target experiment driver
first. The reference graph and receipt must be the retained, independently
replayed orthogonal-exclusion experiment. No production source is edited.
"""
import argparse
import json
from pathlib import Path
import subprocess
import sys
import tempfile

import chess

from kqk_quarter_king_target_experiment import (
    BASE, EVIDENCE, ROOT, WORK, analyze, arrivals, edge_opposition, git,
    pieces, reconstruct, sha,
)

VARIANT = 'orthogonal-edge-opposition'


def fallback_check(graph):
    nodes = {}
    rejected_nodes = set()
    rejected_steps = checked_fallbacks = 0
    example = None
    with graph.open(encoding='utf-8') as stream:
        for line in stream:
            f = line.rstrip('\n').split('\t')
            if f[0] == 'node':
                nodes[int(f[1])] = f[5]
            elif f[0] == 'edge' and f[6].startswith(('3.3 ', '3.4 ')):
                index = int(f[1])
                board = chess.Board(nodes[index])
                rejected = arrivals(board) - arrivals(board, VARIANT)
                if not rejected:
                    continue
                # A legal target step starts next to that target. If forbidden
                # by edge opposition, the unchanged support rule must move the
                # king outside the cage while guarding that same target.
                assert f[6].startswith('3.4 '), (board.fen(), f[6])
                k, q, b = pieces(board)
                move = chess.Move.from_uci(f[3])
                assert move.from_square == k
                targets = {chess.Move.from_uci(m).to_square for m in rejected}
                assert all(chess.square_distance(k, t) == 1 for t in targets)
                assert all(chess.square_distance(move.to_square, t) == 1 for t in targets)
                assert all(edge_opposition(t, b) for t in targets)
                if index not in rejected_nodes:
                    rejected_nodes.add(index)
                    rejected_steps += len(rejected)
                    checked_fallbacks += 1
                    if example is None:
                        example = dict(fen=board.fen(), excluded=sorted(rejected),
                                       fallback=move.uci(), rule=f[6])
    assert rejected_steps == 72 and checked_fallbacks == 72
    return dict(rejected_source_states=len(rejected_nodes), rejected_target_steps=rejected_steps,
                same_target_support_source_states_checked=checked_fallbacks, example=example)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--reuse', action='store_true')
    parser.add_argument('--output', type=Path, default=EVIDENCE/(VARIANT+'-results.json'))
    args = parser.parse_args()
    source = WORK/VARIANT/'source'
    binary = WORK/VARIANT/'build/release/kqk_daniel'
    sys.path.insert(0, str(source/'tools'))
    import method_tools as mt
    assert mt.ROOT == source
    identity = mt.source_digest()
    assert subprocess.check_output([binary, 'build-id'], text=True).strip() == identity
    graph = WORK/VARIANT/'graph.tsv'
    if not args.reuse:
        with graph.open('w', encoding='utf-8') as stream:
            subprocess.run([binary, '--quarter', 'graph'], stdout=stream, check=True)
    current = graph.read_bytes()
    header, _, payload = current.partition(b'\n')
    assert header == ('source\t'+identity).encode()
    reference = (WORK/'orthogonal-exclusion/graph.tsv').read_bytes()
    receipt_data = (EVIDENCE/'orthogonal-exclusion-results.json').read_bytes()
    receipt = json.loads(receipt_data)
    assert sha(reference) == receipt['graph_sha256_lf']
    assert reference.partition(b'\n')[0] == ('source\t'+receipt['runtime_source']).encode()
    assert receipt['independent_replay'] == [144508, 144508, 30]
    assert payload == reference.partition(b'\n')[2], 'Graph changed: run full independent replay instead'
    print('Entire graph payload is byte-identical to the independently replayed reference.', flush=True)
    roots, summary = analyze(graph, VARIANT)
    assert summary['history'] == receipt['summary']['history']
    fallback = fallback_check(graph)
    # Reconstruct the exact variant again at recording time, and keep the
    # production tree equal to its retained Git base.
    with tempfile.TemporaryDirectory(prefix='edge-opposition-recording-', dir=WORK) as temporary:
        other = Path(temporary)/'source'
        reconstruct(other, VARIANT)
        for name in mt.SOURCE_FILES:
            expected = (source/name).read_bytes().replace(b'\r\n', b'\n')
            assert (other/name).read_bytes().replace(b'\r\n', b'\n') == expected
            assert (ROOT/name).read_bytes().replace(b'\r\n', b'\n') == git('show', BASE+':'+name).replace(b'\r\n', b'\n')
    baseline = json.loads((WORK/'baseline/roots.json').read_text(encoding='utf-8'))
    assert set(roots) == set(baseline)
    comparisons = dict(shorter=sum(n < baseline[f] for f, n in roots.items()),
                       same=sum(n == baseline[f] for f, n in roots.items()),
                       longer=sum(n > baseline[f] for f, n in roots.items()))
    patch = EVIDENCE/(VARIANT+'.patch')
    driver = ROOT/'tools/checks/kqk_quarter_king_target_experiment.py'
    result = dict(base_commit=BASE, adopted=False, variant=VARIANT, execution='Ubuntu/WSL',
                  runtime_source=identity, reconstructed_runtime_source=identity,
                  reconstruction_checked_at_recording=True,
                  checker_sha256_lf=sha(Path(__file__).read_bytes().replace(b'\r\n', b'\n')),
                  driver_sha256_lf=sha(driver.read_bytes().replace(b'\r\n', b'\n')),
                  patch_sha256_lf=sha(patch.read_bytes().replace(b'\r\n', b'\n')),
                  binary_sha256=sha(binary.read_bytes()), graph_sha256_lf=sha(current),
                  graph_payload_sha256=sha(payload),
                  verification='exact complete graph equality to independently replayed reference; full replay not repeated',
                  reference_runtime_source=receipt['runtime_source'],
                  reference_receipt_sha256=sha(receipt_data),
                  summary=summary, fallback_check=fallback,
                  versus_baseline_per_start_longest=comparisons,
                  production_runtime_files_unchanged=True)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2)+'\n', encoding='utf-8')
    print(json.dumps(result, indent=2), flush=True)


if __name__ == '__main__':
    main()
