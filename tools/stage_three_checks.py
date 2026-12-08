"""Run full current technical verification in a clean committed Linux checkout.

Uses the documented evidence harness and live checkers without altering their
historical pins. Output stays under target/. No independent AI review runs.
"""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import time

from live_checks import GRAPHS, METHODS as LIVE_METHODS
from method_tools import SOURCE_FILES, source_digest

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT/'target/stage-three'
PY = sys.executable


def sha(path, normalize=False):
    data = path.read_bytes()
    return hashlib.sha256(data.replace(b'\r\n', b'\n') if normalize else data).hexdigest()


def steps():
    yield 'format', ['cargo', 'fmt', '--all', '--', '--check']
    yield 'clippy', ['cargo', 'clippy', '--all-targets', '--', '-D', 'warnings']
    yield 'evidence-harness', [PY, 'tests/evidence_harness.py']
    yield 'python-suite', [PY, '-m', 'unittest', 'discover', '-s', 'tests', '-p', 'test_*.py']
    yield 'live-checks', [PY, 'tools/live_checks.py']
    yield 'surface', [PY, 'tools/checks/method_surface_check.py', '--binary-dir', 'target/release',
                      '--output', str(OUT/'surface.json')]
    yield 'library', ['cargo', 'build', '--release', '--lib']
    yield 'illustrated-adapter', ['rustc', '--edition=2024', '-O', 'tools/checks/illustrated_game_moves.rs',
                                  '--extern', 'krk_and_kqk=target/release/libkrk_and_kqk.rlib',
                                  '-L', 'dependency=target/release/deps', '-o', str(OUT/'illustrated-moves')]
    yield 'illustrated-guides', [PY, 'tools/checks/illustrated_guides_check.py', '--controller',
                                 str(OUT/'illustrated-moves'), '--output', str(OUT/'illustrated-guides.json')]
    yield 'document-gates', [PY, 'tools/doc_gates.py']


def graphs():
    # Exactly the graphs the live checks export for the current methods; a
    # graph left behind by an earlier checkout is not read.
    result = {}
    for path in (GRAPHS/f'{name}.tsv' for name in sorted(LIVE_METHODS)):
        roots, values, nodes, edges, failed = 0, [], 0, 0, 0
        with path.open() as stream:
            assert stream.readline().strip() == 'source\t'+source_digest()
            for line in stream:
                fields = line.rstrip('\n').split('\t')
                if fields[0] == 'node':
                    nodes += 1
                    failed += int(fields[3] != '0' or fields[4] == '-')
                    if fields[2] == '1':
                        roots += 1
                        values.append(int(fields[4]))
                elif fields[0] == 'edge': edges += 1
        assert roots == (144508 if path.stem.startswith('kqk') else 175168) and failed == 0
        result[path.stem] = dict(legal_starts=roots, mating_starts=len(values),
                                maximum_white_moves=max(values), sum_root_white_moves=sum(values),
                                mean_white_moves=sum(values)/roots, nodes=nodes, reply_edges=edges,
                                failed_or_unresolved_nodes=failed, sha256=sha(path))
    assert set(result) == set(LIVE_METHODS), sorted(result)
    return result


def main():
    assert not subprocess.check_output(['git', 'status', '--porcelain'], cwd=ROOT).strip(), 'use a clean checkout'
    OUT.mkdir(parents=True, exist_ok=True)
    assert not (OUT/'summary.json').exists(), 'retain the old result; use a fresh checkout for another run'
    commit = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip()
    paths = subprocess.check_output(['git', 'ls-files', 'src', 'tools', 'tests', 'docs/methods',
                                     'Cargo.toml', 'Cargo.lock', 'AGENTS.md', 'PROJECT_DNA.md',
                                     'instruction-structure.md', 'docs/rule-numbering.md',
                                     'paper/generated', 'paper/tools', 'README.md'], cwd=ROOT, text=True).splitlines()
    result = dict(commit=commit, runtime_source_identity=source_digest(),
                  execution='Ubuntu/WSL; isolated committed checkout', independent_ai_reviews_started=0,
                  input_sha256_lf={p: sha(ROOT/p, True) for p in paths}, steps={},
                  # Overall success is recorded only after the graph aggregation below.
                  passed=False)
    started = time.monotonic()
    for name, command in steps():
        print('START', name, flush=True)
        step_start = time.monotonic()
        log = OUT/(name+'.log')
        with log.open('w') as stream:
            run = subprocess.run(command, cwd=ROOT, stdout=stream, stderr=subprocess.STDOUT)
        result['steps'][name] = dict(command=command, exit_code=run.returncode,
                                    seconds=round(time.monotonic()-step_start, 2), log_sha256=sha(log))
        result['seconds'] = round(time.monotonic()-started, 2)
        (OUT/'summary.json').write_text(json.dumps(result, indent=2)+'\n')
        print('PASS' if run.returncode == 0 else 'FAIL', name, result['steps'][name]['seconds'], 'seconds', flush=True)
        if run.returncode:
            print(log.read_text()[-6000:], flush=True)
            raise SystemExit(run.returncode)
    result['graphs'] = graphs()
    result['binary_sha256'] = {p.name: sha(p) for p in (ROOT/'target/release/krk_daniel', ROOT/'target/release/kqk_daniel')}
    result['runtime_source_files'] = list(SOURCE_FILES)
    result['passed'] = True
    (OUT/'summary.json').write_text(json.dumps(result, indent=2)+'\n')
    print('All stage-three checks passed.', flush=True)


if __name__ == '__main__':
    main()
