"""Run the isolated one-shot maximum-shrink entry measurement in Linux/WSL.

Pin all runtime sources to BASE, compile the retained Rust probe against that
unchanged library, and verify source/checker identities again when recording.
This measures a local entry property, not mate, repetition or human usability.
Usage: python3 tools/checks/kqk_max_shrink_entry.py --output PATH
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parents[2]
BASE = '9025d3aa6f2ebf121839a389f8505607e60aca2b'
CHECKERS = ['tools/checks/kqk_max_shrink_entry.py', 'tools/checks/kqk_max_shrink_entry.rs']


def git(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT)


def normalized(data):
    return data.replace(b'\r\n', b'\n')


def identities():
    lib = git('show', BASE + ':src/lib.rs').decode()
    names = re.findall(r'"([^"]+)"', lib.split('pub const SOURCE_FILES:', 1)[1].split('= [', 1)[1].split('];', 1)[0])
    assert len(names) == 22
    value = 0xcbf29ce484222325
    for name in names:
        committed = normalized(git('show', BASE + ':' + name))
        assert committed == normalized((ROOT / name).read_bytes()), 'runtime differs: ' + name
        for byte in committed:
            value = ((value ^ byte) * 0x100000001b3) & 0xffffffffffffffff
    checker_commit = git('log', '-1', '--format=%H', '--', *CHECKERS).decode().strip()
    hashes = {}
    for name in CHECKERS:
        committed = normalized(git('show', checker_commit + ':' + name))
        actual = normalized((ROOT / name).read_bytes())
        assert committed == actual, 'commit the exact checker before recording: ' + name
        hashes[name] = hashlib.sha256(actual).hexdigest()
    return dict(base_commit=BASE, runtime_source_identity=f'{value:016x}',
                checker_commit=checker_commit, checker_sha256_lf=hashes,
                hash_convention='SHA-256 of UTF-8 source bytes with CRLF normalized to LF')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    identity = identities()
    project = ROOT / 'target/kqk-max-shrink-entry'
    project.mkdir(parents=True, exist_ok=True)
    manifest = ('[package]\nname = "kqk-max-shrink-entry"\nversion = "0.0.0"\nedition = "2024"\n'
                '[workspace]\n[dependencies]\nkrk-and-kqk = { path = ' + json.dumps(str(ROOT)) + ' }\n'
                '[[bin]]\nname = "kqk-max-shrink-entry"\npath = ' + json.dumps(str(ROOT / CHECKERS[1])) + '\n')
    (project / 'Cargo.toml').write_text(manifest, encoding='utf-8')
    binary_dir = ROOT / 'target/wsl-tests'
    run = subprocess.run(['cargo', 'run', '--release', '--manifest-path', str(project / 'Cargo.toml'),
                          '--target-dir', str(binary_dir)], cwd=ROOT, check=True, capture_output=True, text=True)
    print(run.stderr, end='')
    result = json.loads(run.stdout)
    assert identity == identities(), 'source/checker identity changed during measurement'
    assert result['runtime_source_identity'] == identity['runtime_source_identity']
    result['identity'] = identity
    result['binary_sha256'] = hashlib.sha256((binary_dir / 'release/kqk-max-shrink-entry').read_bytes()).hexdigest()
    result['platform'] = 'Ubuntu through WSL; native Windows execution not claimed'
    result['source_reconstruction_verified_at_recording'] = True
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
