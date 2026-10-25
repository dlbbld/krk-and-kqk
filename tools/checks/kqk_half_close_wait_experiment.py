"""Reconstruct and verify the isolated FR2/FR7 close-wait experiment.

The permanent patch, rather than this script, defines the experimental source.
Reconstruction requires a new empty directory under target/. Build that source
with cargo into a separate target directory before running this checker.
The graph must be exported by that experimental binary with --half graph.
The retained base verifier independently replays every move and Black reply.
No production source or adopted playing instruction is edited.
"""

import argparse
import hashlib
import io
import json
from pathlib import Path
import re
import subprocess
import sys
import zipfile

ROOT = Path(__file__).resolve().parents[2]
BASE = '111d58c152d99e340395f57b1ce57f264dde217f'
EVIDENCE = ROOT / 'decisions/evidence/kqk-half-close-wait'


def reconstruct(destination, patch):
    destination = destination.resolve()
    relative = destination.relative_to(ROOT).as_posix()
    assert relative.startswith('target/'), destination
    assert not destination.exists(), 'Choose a new reconstruction directory'
    destination.mkdir(parents=True)
    archive = subprocess.check_output(['git', 'archive', '--format=zip', BASE,
        'src', 'Cargo.toml', 'Cargo.lock', 'tools/method_graph.py',
        'tools/method_tools.py'], cwd=ROOT)
    with zipfile.ZipFile(io.BytesIO(archive)) as stream:
        stream.extractall(destination)
    subprocess.run(['git', 'apply', '--directory=' + relative,
        str(patch.resolve())], cwd=ROOT, check=True)
    return destination


def digest(data):
    return hashlib.sha256(data).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--reconstruct', type=Path)
    parser.add_argument('--patch', type=Path, default=EVIDENCE / 'variant.patch')
    parser.add_argument('--source-dir', type=Path,
                        default=ROOT / 'target/half-close-wait-reconstructed')
    parser.add_argument('--binary', type=Path,
                        default=ROOT / 'target/half-close-wait-build/release/kqk_daniel.exe')
    parser.add_argument('--graph', type=Path,
                        default=ROOT / 'target/half-close-wait-experiment/graph.tsv')
    parser.add_argument('--output', type=Path,
                        default=ROOT / 'target/half-close-wait-results.json')
    args = parser.parse_args()
    if args.reconstruct:
        print(reconstruct(args.reconstruct, args.patch))
        return
    source = args.source_dir.resolve()
    sys.path.insert(0, str(source / 'tools'))
    from method_tools import source_digest
    from method_graph import verify
    identity = source_digest()
    binary = args.binary.resolve()
    actual = subprocess.check_output([str(binary), '--half', 'build-id'], text=True).strip()
    assert actual == identity, (actual, identity)
    print('Base plus permanent patch reconstructs runtime identity ' + identity, flush=True)
    with args.graph.open(encoding='utf-8') as stream:
        header = stream.readline().strip()
    assert header == 'source\t' + identity, header
    audit = subprocess.check_output([str(binary), '--half', 'audit'], text=True)
    counts = re.search(r'(\d+)/(\d+) legal starting positions', audit)
    maximum = re.search(r'longest line: (\d+) White moves', audit)
    expected = (int(counts[2]), int(counts[1]), int(maximum[1]))
    print(audit, end='', flush=True)
    print('Independent Python replay and all-successor fixpoint check started.', flush=True)
    with args.graph.open(encoding='utf-8') as stream:
        independent = verify(stream, 'queen-half')
    assert independent == expected, (independent, expected)
    result = {
        'base_commit': BASE,
        'patch': str(args.patch.resolve().relative_to(ROOT)).replace('\\', '/'),
        'patch_sha256_lf': digest(args.patch.read_bytes().replace(b'\r\n', b'\n')),
        'reconstructed_runtime_source_identity': identity,
        'measured_runtime_source_identity': actual,
        'execution': 'native Windows' if sys.platform == 'win32' else sys.platform,
        'binary_sha256': digest(binary.read_bytes()),
        'graph_sha256': digest(args.graph.read_bytes()),
        'checker_sha256_lf': digest(Path(__file__).read_bytes().replace(b'\r\n', b'\n')),
        'base_verifier_sha256_lf': {
            path: digest((source / path).read_bytes().replace(b'\r\n', b'\n'))
            for path in ('tools/method_graph.py', 'tools/method_tools.py')
        },
        'independent_graph_replay': {
            'legal_starts': independent[0], 'universally_mating_starts': independent[1],
            'failing_starts': independent[0] - independent[1],
            'maximum_white_moves_over_successful_starts_only': independent[2],
        },
        'audit': audit.splitlines(),
        'adopted': False,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    print('Independent replay agrees -> ' + str(args.output), flush=True)


if __name__ == '__main__':
    main()
