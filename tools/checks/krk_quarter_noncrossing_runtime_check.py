"""Build an ignored R1-only Rust variant and compare its entire graph to research.

Historical driver for runtime source ed05c9b06ff01c97; it refuses other checkouts.

On Windows this uses the approved Ubuntu/WSL toolchain and target/wsl-tests.
Production source is copied and changed only below target/quarter-noncrossing-shrink.
Run after krk_quarter_noncrossing_shrink_check.py.
"""

from historical_scope import require_checkout_source
import hashlib
import json
import os
from pathlib import Path
import pickle
import re
import shlex
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
from method_tools import SOURCE_FILES, source_digest


def linux_path(path):
    path = path.resolve()
    return '/mnt/' + str(path)[0].lower() + '/' + str(path)[3:].replace('\\', '/') if os.name == 'nt' else str(path)


def run_binary(binary, mode, **kwargs):
    args = [str(binary), '--quarter', mode]
    if os.name == 'nt':
        args = ['wsl', '-d', 'Ubuntu', '--', linux_path(binary), '--quarter', mode]
    return subprocess.run(args, check=True, **kwargs)


def main():
    require_checkout_source('ed05c9b06ff01c97', 'non-crossing runtime experiment', missing_snapshot=True)
    scratch = ROOT / 'target/quarter-noncrossing-shrink'
    variant = scratch / 'runtime'
    variant.mkdir(parents=True, exist_ok=True)
    shutil.copy2(ROOT / 'Cargo.toml', variant / 'Cargo.toml')
    shutil.copy2(ROOT / 'Cargo.lock', variant / 'Cargo.lock')
    shutil.copytree(ROOT / 'src', variant / 'src', dirs_exist_ok=True)
    path = variant / 'src/krk/quarter.rs'
    text = path.read_text(encoding='utf-8')
    assert text.count('rook_shrinks(king, black, size, &legal)') == 1
    text = text.replace('rook_shrinks(king, black, size, &legal)',
                        'rook_shrinks(king, rook, black, size, &legal)')
    pattern = r'fn rook_shrinks\(.*?\n}\n'
    replacement = '''fn rook_shrinks(king: u8, rook: u8, black: u8, size: i32, legal: &[Move]) -> Vec<Move> {
    let shrinks: Vec<_> = legal
        .iter()
        .copied()
        .filter(|&(next_king, next_rook)| {
            next_king == king
                && cage_size(king, next_rook, black).is_some_and(|area| area < size)
                && (file_of(rook) - file_of(black)) * (file_of(next_rook) - file_of(black)) > 0
                && (rank_of(rook) - rank_of(black)) * (rank_of(next_rook) - rank_of(black)) > 0
        })
        .collect();
    if shrinks.is_empty() { shrinks } else { smallest_cages(&shrinks, black) }
}
'''
    text, count = re.subn(pattern, lambda _: replacement, text, count=1, flags=re.S)
    assert count == 1
    path.write_text(text, encoding='utf-8')
    build_dir = scratch / 'wsl-tests'
    command = ['cargo', 'build', '--release', '--offline', '--bin', 'krk_daniel',
               '--target-dir', str(build_dir)]
    if os.name == 'nt':
        command = ['wsl', '-d', 'Ubuntu', '--cd', linux_path(variant), '--', 'sh', '-lc',
                   'cargo build --release --offline --bin krk_daniel --target-dir ' + shlex.quote(linux_path(build_dir))]
    print('Building isolated non-crossing Rust variant.', flush=True)
    with (scratch / 'build.log').open('w') as log:
        subprocess.run(command, cwd=variant, stdout=log, stderr=subprocess.STDOUT, check=True)
    binary = build_dir / 'release/krk_daniel'
    source = run_binary(binary, 'build-id', capture_output=True, text=True).stdout.strip()
    digest = 0xcbf29ce484222325
    for name in SOURCE_FILES:
        for byte in (variant / name).read_bytes().replace(b'\r\n', b'\n'):
            digest = ((digest ^ byte) * 0x100000001b3) & 0xffffffffffffffff
    assert source == f'{digest:016x}'
    graph = scratch / 'runtime.tsv'
    with graph.open('w', encoding='utf-8') as out:
        run_binary(binary, 'graph', stdout=out)
    with (scratch / 'noncrossing.pickle').open('rb') as stream:
        nodes, edges, bad, values = pickle.load(stream)
    index = {s: i for i, s in enumerate(nodes)}
    runtime_nodes, runtime_edges, runtime_roots = [], [], []
    for row in graph.open(encoding='utf-8'):
        f = row.rstrip('\n').split('\t')
        if f[0] == 'source':
            assert f[1] == source
        elif f[0] == 'node':
            assert int(f[1]) == len(runtime_nodes)
            pieces = {}
            for rank, line in enumerate(f[5].split()[0].split('/')):
                file = 0
                for ch in line:
                    if ch.isdigit():
                        file += int(ch)
                    else:
                        pieces[ch] = file + 8*(7-rank)
                        file += 1
            s = (pieces['K'], pieces['R'], pieces['k'], 'quick_task: true' in f[6],
                 int(re.search(r'quick_remaining: (\d+)', f[6]).group(1)),
                 'restore_cage: true' in f[6])
            i = index[s]
            assert (f[3] == '1') == bad[i]
            assert (None if f[4] == '-' else int(f[4])) == values[i]
            runtime_nodes.append(i)
            runtime_edges.append([])
            if f[2] == '1':
                runtime_roots.append(i)
        elif f[0] == 'edge':
            runtime_edges[int(f[1])].append((f[3], f[4], None if f[5] == '-' else int(f[5])))
    assert len(runtime_nodes) == len(nodes) and len(set(runtime_nodes)) == len(nodes)
    assert set(runtime_roots) == set(range(175168))
    for j, i in enumerate(runtime_nodes):
        mapped = [(w, b, None if c is None else runtime_nodes[c]) for w, b, c in runtime_edges[j]]
        assert len(mapped) == len(edges[i]) and set(mapped) == set(edges[i]), (j, i)
    result_path = ROOT / 'decisions/evidence/krk-quarter-noncrossing-shrink-results.json'
    results = json.loads(result_path.read_text(encoding='utf-8'))
    assert results['source'] == source_digest()
    results['noncrossing_runtime_confirmation'] = {
        'variant_source': source, 'platform': 'Ubuntu/WSL' if os.name == 'nt' else sys.platform,
        'executable_sha256': hashlib.sha256(binary.read_bytes()).hexdigest(),
        'checker_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        'states': len(nodes), 'reply_edges': sum(map(len, edges)), 'all_choices_replies_values_match': True}
    result_path.write_text(json.dumps(results, indent=2, sort_keys=True)+'\n', encoding='utf-8')
    print(json.dumps(results['noncrossing_runtime_confirmation'], indent=2), flush=True)


if __name__ == '__main__':
    main()
