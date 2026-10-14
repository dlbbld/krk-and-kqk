"""Measure R1's smallest guarded cage, with crossings permitted; other rules fixed.

Historical driver for runtime source ed05c9b06ff01c97; it refuses other checkouts.

Derive the graph independently, then confirm all choices/replies/values using an
isolated Rust variant. Production source and instructions are not edited.
"""

from historical_scope import require_checkout_source
import hashlib
import json
import os
from pathlib import Path
import re
import shlex
import shutil
import subprocess
import sys

import chess

import krk_quarter_noncrossing_shrink_check as research
from runtime_tools import linux_path, run_binary

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
from method_tools import SOURCE_FILES, source_digest

SCRATCH = ROOT / 'target/quarter-smallest-shrink'
ordinary_choices = research.choices


def choices(m, state, policy):
    if policy != 'smallest':
        return ordinary_choices(m, state, policy)
    k, r, b, active, remaining, restore = state
    if not active and not restore and m['adj'](k, r) and m['finish'](k, r, b) is None:
        size = m['cage_size'](k, r, b)
        if size is not None and min(m['cage_shape'](r, b)) > 1:
            shrinks = research.shrinking(m, k, r, b)
            if shrinks:
                minimum = min(m['cage_size'](*v, b) for v in shrinks)
                return [('R1', *v) for v in shrinks if m['cage_size'](*v, b) == minimum]
            return research.king_reduction(m, k, r, b)
    return ordinary_choices(m, state, 'baseline')


def confirm_runtime(result):
    variant = SCRATCH / 'runtime'
    variant.mkdir(parents=True, exist_ok=True)
    shutil.copy2(ROOT / 'Cargo.toml', variant / 'Cargo.toml')
    shutil.copy2(ROOT / 'Cargo.lock', variant / 'Cargo.lock')
    shutil.copytree(ROOT / 'src', variant / 'src', dirs_exist_ok=True)
    path = variant / 'src/krk/quarter.rs'
    source_text = path.read_text(encoding='utf-8')
    before = 'return result(Rule::R1, shrinks);'
    assert source_text.count(before) == 1
    path.write_text(source_text.replace(before,
        'return result(Rule::R1, smallest_cages(&shrinks, black));'), encoding='utf-8')
    build_dir = SCRATCH / 'wsl-tests'
    command = ['cargo', 'build', '--release', '--offline', '--bin', 'krk_daniel',
               '--target-dir', str(build_dir)]
    if os.name == 'nt':
        command = ['wsl', '-d', 'Ubuntu', '--cd', linux_path(variant), '--', 'sh', '-lc',
                   'cargo build --release --offline --bin krk_daniel --target-dir ' + shlex.quote(linux_path(build_dir))]
    print('Building isolated smallest-cage Rust variant.', flush=True)
    with (SCRATCH / 'build.log').open('w') as log:
        subprocess.run(command, cwd=variant, stdout=log, stderr=subprocess.STDOUT, check=True)
    binary = build_dir / 'release/krk_daniel'
    variant_source = run_binary(binary, 'build-id', capture_output=True, text=True).stdout.strip()
    digest = 0xcbf29ce484222325
    for name in SOURCE_FILES:
        for byte in (variant / name).read_bytes().replace(b'\r\n', b'\n'):
            digest = ((digest ^ byte) * 0x100000001b3) & 0xffffffffffffffff
    assert variant_source == f'{digest:016x}'
    graph = SCRATCH / 'runtime.tsv'
    with graph.open('w', encoding='utf-8') as out:
        run_binary(binary, 'graph', stdout=out)
    import pickle
    with (SCRATCH / 'smallest.pickle').open('rb') as stream:
        nodes, edges, bad, values = pickle.load(stream)
    index = {s: i for i, s in enumerate(nodes)}
    runtime_nodes, runtime_edges, roots = [], [], []
    for row in graph.open(encoding='utf-8'):
        f = row.rstrip('\n').split('\t')
        if f[0] == 'source':
            assert f[1] == variant_source
        elif f[0] == 'node':
            assert int(f[1]) == len(runtime_nodes)
            board = chess.Board(f[5])
            s = (board.king(True), next(iter(board.pieces(chess.ROOK, True))),
                 board.king(False), 'quick_task: true' in f[6],
                 int(re.search(r'quick_remaining: (\d+)', f[6]).group(1)),
                 'restore_cage: true' in f[6])
            i = index[s]
            assert (f[3] == '1') == bad[i]
            assert (None if f[4] == '-' else int(f[4])) == values[i]
            runtime_nodes.append(i)
            runtime_edges.append([])
            if f[2] == '1':
                roots.append(i)
        elif f[0] == 'edge':
            runtime_edges[int(f[1])].append((f[3], f[4], None if f[5] == '-' else int(f[5])))
    assert len(runtime_nodes) == len(nodes) and len(set(runtime_nodes)) == len(nodes)
    assert set(roots) == set(range(175168))
    for j, i in enumerate(runtime_nodes):
        mapped = [(w, b, None if c is None else runtime_nodes[c]) for w, b, c in runtime_edges[j]]
        assert len(mapped) == len(edges[i]) and set(mapped) == set(edges[i]), (j, i)
    result['runtime_confirmation'] = {'variant_source': variant_source,
        'platform': 'Ubuntu/WSL' if os.name == 'nt' else sys.platform,
        'executable_sha256': hashlib.sha256(binary.read_bytes()).hexdigest(),
        'states': len(nodes), 'reply_edges': sum(map(len, edges)),
        'all_choices_replies_values_match': True}


def main():
    require_checkout_source('ed05c9b06ff01c97', 'smallest-shrink experiment', missing_snapshot=True)
    SCRATCH.mkdir(parents=True, exist_ok=True)
    research.SCRATCH = SCRATCH
    research.choices = choices
    m = research.model()
    starts, baseline = research.read_baseline(m)
    result = research.build(m, starts, 'smallest', baseline)
    result['source'] = source_digest()
    confirm_runtime(result)
    dependencies = ['tools/checks/krk_quarter_noncrossing_shrink_check.py',
                    'tools/checks/krk_quarter_noncrossing_runtime_check.py',
                    'tools/checks/review12_check.py', 'tools/checks/kqk_f4_check.py']
    result['dependency_sha256'] = {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest()
                                   for p in dependencies}
    result['checker_sha256'] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    (ROOT / 'decisions/evidence/krk-quarter-smallest-shrink-results.json').write_text(
        json.dumps(result, indent=2, sort_keys=True)+'\n', encoding='utf-8')
    print(json.dumps(result, indent=2), flush=True)


if __name__ == '__main__':
    main()
