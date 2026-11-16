"""Pinned, isolated rejection controls for the frozen KQK methods.

This experiment deliberately breaks five instructions in a copy of the
retained base. It never edits the adopted controller. Each mutant must
compile and fail its named test; a compile error or zero selected tests
does not count as detection. Run under Linux/WSL, with a fresh output folder.
This is a pinned review experiment, not a current-source live check.
"""
import argparse
import difflib
import hashlib
import io
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tarfile

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
from method_tools import SOURCE_FILES

BASE = '408d20bee32ac98df7289bcf71f6a2fae1091715'
MUTATIONS = (
    ('half-ignore-knight-preference', 'src/kqk/half.rs',
     'if best.iter().any(|&(_, q)| knight_distance(q, black)) {',
     'if false && best.iter().any(|&(_, q)| knight_distance(q, black)) {',
     'kqk_half_instructions', 'tightening_prefers_knight_distance_only_among_equally_small_cages'),
    ('quarter-allow-edge-opposition', 'src/kqk/quarter.rs',
     'q == queen && targets.contains(&k) && !edge_opposition(k, black)',
     'q == queen && targets.contains(&k)',
     'kqk_quarter_reduction', 'edge_opposition_keeps_support_for_the_same_target_in_every_frame'),
    ('quarter-forget-queen-restoration', 'src/kqk/quarter.rs',
     'Rule::R5 => Next::RestoreQuarter,', 'Rule::R5 => Next::R1,',
     'kqk_quarter_reduction', 'king_target_manoeuvre_remembers_the_queen_step_in_every_frame'),
    ('push-drop-equal-span-rank-choice', 'src/kqk/knight_push.rs',
     'if here.ranks() <= here.files() {', 'if here.ranks() < here.files() {',
     'kqk_knight_push_instructions', 'a1_shrinks_once_and_equal_spans_permit_either_direction'),
    ('push-require-strict-span-reduction', 'src/kqk/knight_push.rs',
     'next.corner() == here.corner() && span(&next) <= span(&here)',
     'next.corner() == here.corner() && span(&next) < span(&here)',
     'kqk_knight_push_instructions', 'reaching_knight_distance_never_increases_the_span'),
)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def source_identity(root):
    value = 0xcbf29ce484222325
    for name in SOURCE_FILES:
        for byte in (root / name).read_bytes().replace(b'\r\n', b'\n'):
            value = ((value ^ byte) * 0x100000001b3) & 0xffffffffffffffff
    return f'{value:016x}'


def run_controls(output, build_dir):
    """Run the pinned controls and retain patches, logs and source identities."""
    if os.name == 'nt':
        raise ValueError('Run this checker under Linux/WSL; preserve Windows security settings.')
    # SOURCE_FILES is shared metadata, not a model or a controller. Keep its
    # retained version exact instead of silently adapting this pinned check.
    metadata = subprocess.check_output(['git', 'show', f'{BASE}:tools/method_tools.py'], cwd=ROOT)
    if metadata != (ROOT / 'tools/method_tools.py').read_bytes().replace(b'\r\n', b'\n'):
        raise ValueError(f'Pinned checker requires method_tools.py from {BASE}')
    output.mkdir(parents=True, exist_ok=False)
    work = output / 'work'
    work.mkdir()
    archive = subprocess.check_output(
        ['git', 'archive', BASE, 'Cargo.toml', 'Cargo.lock', 'src', 'tests'], cwd=ROOT)
    with tarfile.open(fileobj=io.BytesIO(archive)) as bundle:
        bundle.extractall(work, filter='data')
    original_identity = source_identity(work)
    assert original_identity == '37070183f472de43'
    env = dict(os.environ, CARGO_TARGET_DIR=str(build_dir.resolve()))
    suites = ('kqk_half_instructions', 'kqk_quarter_phases',
              'kqk_quarter_reduction', 'kqk_knight_push_instructions')
    baseline = ['cargo', 'test', '--release']
    for suite in suites:
        baseline += ['--test', suite]
    result = subprocess.run(baseline, cwd=work, env=env, text=True, stdout=subprocess.PIPE,
                            stderr=subprocess.STDOUT)
    (output / 'baseline.log').write_text(result.stdout, encoding='utf-8')
    passed = sum(map(int, re.findall(r'test result: ok\. (\d+) passed; 0 failed', result.stdout)))
    if result.returncode != 0 or passed != 66:
        raise ValueError('The unmodified baseline must pass all 66 focused tests')
    rows = []
    for name, path, before, after, suite, test in MUTATIONS:
        target = work / path
        original = target.read_text(encoding='utf-8')
        if original.count(before) != 1:
            raise ValueError(f'{name}: mutation anchor is not unique at the pinned base')
        changed = original.replace(before, after, 1)
        patch = ''.join(difflib.unified_diff(original.splitlines(keepends=True),
                                           changed.splitlines(keepends=True),
                                           fromfile='a/' + path, tofile='b/' + path))
        (output / (name + '.patch')).write_text(patch, encoding='utf-8')
        try:
            target.write_text(changed, encoding='utf-8')
            mutated_identity = source_identity(work)
            command = ['cargo', 'test', '--release', '--test', suite, test, '--', '--exact']
            result = subprocess.run(command, cwd=work, env=env, text=True,
                                    stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
            (output / (name + '.log')).write_text(result.stdout, encoding='utf-8')
            detected = (result.returncode == 101 and 'running 1 test' in result.stdout
                        and f'test {test} ... FAILED' in result.stdout
                        and '0 passed; 1 failed;' in result.stdout)
            rows.append({'name': name, 'source_file': path, 'test_suite': suite, 'test': test,
                         'command': command, 'patch_sha256_lf': sha(patch.encode()),
                         'mutated_source_identity_fnv1a': mutated_identity,
                         'mutated_file_sha256_lf': sha(changed.encode()),
                         'exit_code': result.returncode, 'detected_by_test': detected})
            print(f'{"DETECTED" if detected else "NOT DETECTED"}: {name}', flush=True)
        finally:
            target.write_text(original, encoding='utf-8')
        assert source_identity(work) == original_identity
    result = {'base_commit': BASE, 'base_source_identity_fnv1a': original_identity,
              'checker_commit': subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT,
                                                        text=True).strip(),
              'checker_sha256_lf': sha(Path(__file__).read_bytes().replace(b'\r\n', b'\n')),
              'baseline_tests_passed': passed, 'mutations': rows,
              'passed': all(row['detected_by_test'] for row in rows),
              'scope': 'Isolated test mutations, never adopted playing instructions.'}
    (output / 'results.json').write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output-dir', type=Path, required=True)
    parser.add_argument('--build-dir', type=Path, default=ROOT / 'target/wsl-midlevel-mutants')
    args = parser.parse_args()
    return 0 if run_controls(args.output_dir.resolve(), args.build_dir)['passed'] else 1


if __name__ == '__main__':
    sys.exit(main())
