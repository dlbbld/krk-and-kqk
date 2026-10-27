"""Comparable all-start means and maxima for the four KQK controllers.

The mean weights each legal starting position equally, taking its longest
permitted continuation over every White choice and Black reply. It is not
a random-play mean. Require committed sources and a matching executable.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
from method_tools import SOURCE_FILES, source_digest

SELF = 'tools/checks/kqk_length_summary.py'
METHODS = [('half-board', '--half'), ('quarter-board', '--quarter'),
           ('knight-approach', '--knight-approach'), ('knight-push', '--knight-push')]


def snapshot():
    commit = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip()
    hashes = {}
    for name in (*SOURCE_FILES, 'tools/method_tools.py', SELF):
        committed = subprocess.check_output(['git', 'show', commit + ':' + name], cwd=ROOT)
        actual = (ROOT / name).read_bytes().replace(b'\r\n', b'\n')
        assert actual == committed.replace(b'\r\n', b'\n'), 'Uncommitted measurement source: ' + name
        hashes[name] = hashlib.sha256(actual).hexdigest()
    return commit, hashes


def measure(binary, method):
    name, selector = method
    raw = subprocess.check_output([str(binary), selector, 'audit'], cwd=ROOT, text=True)
    mates, legal = map(int, re.search(r'(\d+)/(\d+) legal starting positions', raw).groups())
    mean = re.search(r'mean longest line over mating starts: ([0-9.]+) White moves', raw)[1]
    maximum, failures = map(int, re.search(r'longest line: (\d+) White moves; failing starts: (\d+)', raw).groups())
    assert mates == legal == 144508 and failures == 0, (name, raw)
    return dict(method=name, legal_starts=legal, mating_starts=mates,
                mean_longest_white_moves=float(mean), maximum_white_moves=maximum,
                raw_audit=raw)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--binary-dir', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    before = snapshot()
    binary = args.binary_dir.resolve() / 'kqk_daniel'
    identity = source_digest()
    assert subprocess.check_output([str(binary), 'build-id'], text=True).strip() == identity
    with ThreadPoolExecutor(max_workers=4) as pool:
        rows = list(pool.map(lambda method: measure(binary, method), METHODS))
    assert snapshot() == before and source_digest() == identity
    result = dict(source_commit=before[0], runtime_source_identity=identity,
                  source_sha256_lf=before[1], binary_sha256=hashlib.sha256(binary.read_bytes()).hexdigest(),
                  metric='Equal-weight mean of the per-start longest permitted game; White moves including mate',
                  platform='Ubuntu through WSL; separate target/wsl-tests build; native Windows execution not claimed',
                  methods=rows)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({k:v for k,v in result.items() if k != 'source_sha256_lf'}, indent=2))


if __name__ == '__main__':
    main()
