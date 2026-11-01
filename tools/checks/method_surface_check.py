"""Stage-one method consistency checks, with no games or complete graphs run.

Inspect current public names/numbers, CLI inventories, text continuations,
instruction-export boundaries, PGN rule annotations and generated appendices.
Only build-id, labels and help/retired-selector rejection are requested from
the built programs. This is preparation for deeper verification, not an
independent instruction-first AI review or a playing-correctness measurement.
"""
import argparse
import difflib
import hashlib
import json
from pathlib import Path
import re
import runpy
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT/'tools'), str(ROOT/'tools/checks')]
from make_instruction_litmus import METHODS, instruction_excerpt, package_files
from method_tools import source_digest
from rule_labels import MAPS, key
from explicit_continuations_check import DOCS, TEXT, maneuver_text_problems, text_problems
from example_games_check import method_of


def sha(data):
    return hashlib.sha256(data).hexdigest()


def compare_labels(method, document, output):
    """Pure comparison, including compulsory step labels without rule bullets."""
    play = re.split(r'^## Explanations?\b', document, maxsplit=1, flags=re.M)[0]
    bullets = re.findall(r'^- \*\*([\w.()]+) ([^*]+)\*\*', play, re.M)
    titles = {number:title.rstrip('.').strip() for number, title in bullets}
    rows = [line.split(' ', 1) for line in output.splitlines() if line and not line.startswith('Quick ')]
    numbers = [row[0] for row in rows]
    expected = set(MAPS[method].values())
    steps = {number for number in expected if '(' in number}
    problems = []
    if len(numbers) != len(set(numbers)): problems.append('duplicate CLI rule number')
    if set(numbers) != expected: problems.append('CLI numbers differ from current registry')
    if len(bullets) != len(titles): problems.append('duplicate document rule number')
    if set(titles) != expected-steps: problems.append('document rule numbers differ from current registry')
    for number in steps:
        if number not in play: problems.append('document omits compulsory-step identifier '+number)
    for number, title in rows:
        if number in titles and titles[number] != title.strip():
            problems.append(number+': document and CLI titles differ')
    return sorted(set(problems)), len(numbers), len(bullets)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--binary-dir', type=Path, default=ROOT/'target/wsl-tests/release')
    parser.add_argument('--output', type=Path, default=ROOT/'target/method-surface-check.json')
    args = parser.parse_args()
    identity = source_digest()
    commit = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip()
    result = dict(stage=1, kind='high-level pre-review verification', source_commit=commit,
                  runtime_source=identity, full_graphs_generated=0, games_run=0,
                  independent_ai_reviews_started=0, methods={}, issues=[])
    binary_dir = args.binary_dir.resolve()
    for name in ('krk_daniel', 'kqk_daniel'):
        actual = subprocess.check_output([binary_dir/name, 'build-id'], text=True).strip()
        assert actual == identity, ('stale binary', name, actual, identity)
    sources = {}
    for method in METHODS:
        document = (ROOT/'docs/methods'/method.source).read_text(encoding='utf-8')
        sources[method.key] = document
        binary = binary_dir/('krk_daniel' if method.piece == 'rook' else 'kqk_daniel')
        selector = '--'+method.key.split('-', 1)[1]
        if method.key == 'krk-half': selector = '--half-optimized'
        output = subprocess.check_output([binary, selector, 'labels'], text=True)
        problems, labels, rules = compare_labels(method.key, document, output)
        continuation = text_problems(document, TEXT[method.name])
        continuation += maneuver_text_problems(method.name, document)
        excerpt = instruction_excerpt(document, method)
        # Detect accidental loss/duplication/title drift without changing a
        # method or running its controller. Every mutation must be rejected.
        lines = output.splitlines()
        ordinary = next(i for i, line in enumerate(lines) if not line.startswith('Quick '))
        removed = '\n'.join(line for i, line in enumerate(lines) if i != ordinary)
        duplicated = output+'\n'+lines[ordinary]
        changed_title = '\n'.join(line+' WRONG' if i == ordinary else line for i, line in enumerate(lines))
        assert all(compare_labels(method.key, document, mutation)[0]
                   for mutation in (removed, duplicated, changed_title))
        result['methods'][method.key] = dict(source='docs/methods/'+method.source,
            public_labels=labels, rule_bullets=rules, label_problems=problems,
            text_continuation_problems=continuation,
            instruction_excerpt_sha256=sha(excerpt), negative_controls_rejected=3)
        # Listing order is a presentation advisory, not evidence about the
        # controller's playing priority. The rook's optional switches are
        # deliberately printed with their branch but documented separately.
        play = re.split(r'^## Explanations?\b', document, maxsplit=1, flags=re.M)[0]
        written = re.findall(r'^- \*\*([\w.()]+) ', play, re.M)
        actual_order = [line.split()[0] for line in output.splitlines() if line and not line.startswith('Quick ')]
        actual_parents = [n for n in actual_order if '(' not in n]
        if method.key == 'krk-half':
            written = [n for n in written if n not in ('2.R0', '2.F0')]
            actual_parents = [n for n in actual_parents if n not in ('2.R0', '2.F0')]
        if written != actual_parents:
            result['issues'].append(dict(kind='CLI listing order advisory', method=method.key,
                                         document_order=written, cli_order=actual_parents))
        if problems or continuation:
            result['issues'].append(dict(kind='method interface', method=method.key,
                                         problems=problems+continuation))
    rejected = {}
    for selector in ('--knight-approach', '--cage-knight'):
        probe = subprocess.run([binary_dir/'kqk_daniel', selector, 'labels'], capture_output=True, text=True)
        rejected[selector] = probe.returncode != 0
        if not rejected[selector]: result['issues'].append(dict(kind='retired selector accepted', selector=selector))
    result['retired_selectors_rejected'] = rejected
    annotations = bad_tags = tagged_games = 0
    for path in sorted((ROOT/'docs/methods/examples').glob('*.pgn')):
        text = path.read_text(encoding='utf-8')
        labels = re.findall(r'\[%rule ([\w.()]+)\]', text)
        if labels: tagged_games += 1
        method = key(method_of(path.name))
        allowed = set(MAPS[method].values()) | ({'Quick'} if method == 'krk-quarter' else set())
        bad = sorted(set(labels)-allowed)
        annotations += len(labels)
        if bad:
            bad_tags += 1
            result['issues'].append(dict(kind='PGN rule annotation', file=path.relative_to(ROOT).as_posix(), labels=bad))
    result['annotation_inventory'] = dict(tagged_games=tagged_games, annotations=annotations,
                                           games_with_unknown_labels=bad_tags, move_legality_checked=False)
    # Exercise the pure package builder in memory only. No input workspace,
    # sealed packet or AI reviewer is created during stage one.
    bundle = package_files(sources, 'Read {{METHOD_NAME}}.', 'Measure {{METHOD_NAME}}.', commit)
    heading = bundle['README.md'].decode().splitlines()[0]
    result['packet_readme_heading'] = heading
    if heading != '# Six-method instruction litmus test':
        result['issues'].append(dict(kind='packet metadata', file='tools/make_instruction_litmus.py',
                                     actual=heading, expected='# Six-method instruction litmus test'))
    converter = runpy.run_path(str(ROOT/'paper/tools/instructions_to_tex.py'))
    appendices = {}
    for method in METHODS:
        if method.key not in converter['PAPER_METHODS']: continue
        excerpt = instruction_excerpt(sources[method.key], method)
        header = (f'% Generated by paper/tools/instructions_to_tex.py from docs/methods/{method.source}.\n'
                  f'% Exact excerpt SHA-256 (as in the review packets): {sha(excerpt)}\n'
                  '% Do not edit; regenerate after changing the instructions.\n')
        expected = header+converter['convert'](excerpt.decode())
        path = ROOT/'paper/generated'/('instructions-'+method.key+'.tex')
        actual = path.read_text(encoding='utf-8')
        appendices[method.key] = actual == expected
        if actual != expected:
            result['issues'].append(dict(kind='generated appendix drift', file=path.relative_to(ROOT).as_posix(),
                diff=list(difflib.unified_diff(actual.splitlines(), expected.splitlines(),
                                              fromfile='saved', tofile='current instructions'))))
    result['generated_appendices_current'] = appendices
    result['all_method_interfaces_passed'] = all(not row['label_problems'] and not row['text_continuation_problems']
                                               for row in result['methods'].values())
    result['passed_without_findings'] = not result['issues']
    result['checker_sha256_lf'] = sha(Path(__file__).read_bytes().replace(b'\r\n', b'\n'))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2)+'\n', encoding='utf-8')
    print(json.dumps(result, indent=2), flush=True)
    raise SystemExit(0 if not result['issues'] else 1)


if __name__ == '__main__':
    main()
