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


# Rules whose every move is a numbered step: the program prints only their
# step labels, 0.1(1)-0.1(3), and no label for the rule itself.
# Quarter-board 1.1 and 2.1 perform the corner mating task; every move they
# select is a numbered, named step of the task.
STEP_ONLY = {'krk-half': {'0.1', '0.2'}, 'krk-quarter': {'1.1', '2.1'}}
# One public label carried by two internal rules, printed once for each:
# quarter-board FR1 and FR2 are both 4.R1, FF1 and FF2 are both 4.F1.
# One step number with several names: step 3 of the corner mating task is
# Rank mate or File mate; under 1.1 step 1 is Prepare rook waiting move, or the
# single mating move Rank mate or File mate.
SHARED = {'krk-quarter': {'4.R1': 2, '4.F1': 2, '1.1(1)': 3, '1.1(3)': 2, '2.1(3)': 2}}
# Rules whose numbered steps are written in a section of their own.
TASK_SECTION = {'krk-quarter': ('### Rare corner start mate', {'1.1', '2.1'})}
# KRK half-board since 2026-11-30: the two moves after 2.R5/2.F5 stand in the
# section "Trap mate", under "Rank play" and "File play". The program labels
# them 2.R5(1), 2.R5(2) and 2.F5(1), 2.F5(2).
TRAP_SECTION = {'krk-half': ('### Trap mate', {'2.R5': '#### Rank play', '2.F5': '#### File play'})}
BULLET = re.compile(r'^- \*\*([\w.()]+) ([^*]+)\*\*', re.M)


def playing_text(document):
    return re.split(r'^## Explanations?\b', document, maxsplit=1, flags=re.M)[0]


def rule_bodies(play):
    """Each rule bullet's own lines: the bullet line and its indented lines."""
    bodies = []
    for match in BULLET.finditer(play):
        lines = play[match.start():].split('\n')
        own = [lines[0]]
        for line in lines[1:]:
            if line.strip() and not line.startswith(' '): break
            own.append(line)
        bodies.append((match[1], '\n'.join(own)))
    return bodies


def numbered_steps(body):
    return [int(n) for n in re.findall(r'^  (\d+)\. ', body, re.M)]


def parents(numbers):
    """Rule numbers in listing order, a rule's steps and repeats folded in."""
    return list(dict.fromkeys(number.split('(')[0] for number in numbers))


def compare_labels(method, document, output):
    """Pure comparison of registry, program labels and rule bullets.

    A step label N(k) is the numbered step k inside rule N; the documents
    number the steps inside the rule and do not print N(k).
    """
    play = playing_text(document)
    bullets = BULLET.findall(play)
    titles = {number:title.rstrip('.').strip() for number, title in bullets}
    rows = [line.split(' ', 1) for line in output.splitlines() if line and not line.startswith('Quick ')]
    numbers = [row[0] for row in rows]
    # 2.R0/2.F0 label the experimental rank/file switch, outside the document.
    expected = set(MAPS[method].values()) - ({'2.R0', '2.F0'} if method == 'krk-half' else set())
    steps = {number for number in expected if '(' in number}
    allowed = {number:SHARED.get(method, {}).get(number, 1) for number in expected-STEP_ONLY.get(method, set())}
    problems = []
    if any(numbers.count(number) > allowed.get(number, 1) for number in numbers):
        problems.append('duplicate CLI rule number')
    if any(numbers.count(number) < count for number, count in allowed.items() if number in numbers):
        problems.append('shared CLI rule number listed too few times')
    if set(numbers) != set(allowed): problems.append('CLI numbers differ from current registry')
    if len(bullets) != len(titles): problems.append('duplicate document rule number')
    if set(titles) != expected-steps: problems.append('document rule numbers differ from current registry')
    last = {}
    for number in steps:
        parent, step = number[:-1].split('(')
        last[parent] = max(last.get(parent, 0), int(step))
    for number in STEP_ONLY.get(method, set()):
        if number+'(1)' not in steps: problems.append(number+': no step label for its first move')
    heading, task_rules = TASK_SECTION.get(method, ('', set()))
    for parent, body in rule_bodies(play):
        if parent in task_rules:
            # Parts A and B: each a three-move manoeuvre and one single move.
            section = play.split(heading, 1)[1] if heading in play else ''
            if [int(n) for n in re.findall(r'^(\d+)\. \*\*', section, re.M)] != [1, 2, 3, 1] * 2:
                problems.append(f'{parent}: the task section does not number and name its steps 1-3 and 1, twice')
            continue
        written = numbered_steps(body)
        trap_heading, trap_parts = TRAP_SECTION.get(method, ('', {}))
        if parent in trap_parts:
            section = play.split(trap_heading, 1)[1] if trap_heading in play else ''
            part = section.split(trap_parts[parent], 1)[1].split('#### ', 1)[0] if trap_parts[parent] in section else ''
            if written or not body.rstrip().endswith('perform the trap mate.'):
                problems.append(f'{parent}: the rule does not end by performing the trap mate')
            written = [int(n) for n in re.findall(r'^(\d+)\. \*\*', part, re.M)]
        if written != list(range(1, last.get(parent, 0)+1)):
            problems.append(f'{parent}: numbered steps {written} differ from step labels up to ({last.get(parent, 0)})')
    # These first moves keep the parent number but print their step name.
    if method == 'krk-quarter':
        bodies = dict(rule_bodies(play))
        for parent in ('3.2', '5.R2', '5.F2'):
            first = re.search(r'^  1\. \*\*([^*]+)\.\*\*', bodies[parent], re.M)
            if first:
                titles[parent] = first[1]
            else:
                problems.append(parent+': missing first-step name')
    # Check the names of all explicitly numbered moves against their text.
    for parent, body in rule_bodies(play):
        for step, title in re.findall(r'^  (\d+)\. \*\*([^*]+)\.\*\*', body, re.M):
            titles[f'{parent}({step})'] = title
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
        output = subprocess.check_output([binary, selector, 'labels'], text=True)
        problems, labels, rules = compare_labels(method.key, document, output)
        continuation = text_problems(document, TEXT[method.name])
        continuation += maneuver_text_problems(method.name, document)
        excerpt = instruction_excerpt(document, method)
        # Detect accidental loss/duplication/title drift without changing a
        # method or running its controller. Every mutation must be rejected
        # with its own finding.
        play = playing_text(document)
        written = [number for number, _ in BULLET.findall(play)]
        lines = output.splitlines()
        ordinary = next(i for i, line in enumerate(lines) if line.split(' ', 1)[0] in written)
        number = lines[ordinary].split(' ', 1)[0]
        removed = '\n'.join(line for i, line in enumerate(lines) if i != ordinary)
        duplicated = output+'\n'+lines[ordinary]
        changed_title = '\n'.join(line+' WRONG' if i == ordinary else line for i, line in enumerate(lines))
        controls = [(document, removed, 'CLI numbers differ from current registry'),
                    (document, duplicated, 'duplicate CLI rule number'),
                    (document, changed_title, number+': document and CLI titles differ')]
        stepped = [(parent, body) for parent, body in rule_bodies(play) if numbered_steps(body)]
        if stepped:
            parent, body = stepped[0]
            count = len(numbered_steps(body))
            unnumbered = document.replace(body, body.replace(f'\n  {count}. ', f'\n  {count}) '), 1)
            controls.append((unnumbered, output,
                             f'{parent}: numbered steps {list(range(1, count))} differ from step labels up to ({count})'))
        for shared in SHARED.get(method.key, {}):
            line = next(line for line in lines if line.split(' ', 1)[0] == shared)
            once = '\n'.join(l for i, l in enumerate(lines) if i != lines.index(line))
            controls.append((document, once, 'shared CLI rule number listed too few times'))
            controls.append((document, output+'\n'+line, 'duplicate CLI rule number'))
        for mutated_document, mutated_output, finding in controls:
            assert finding in compare_labels(method.key, mutated_document, mutated_output)[0], (method.key, finding)
        result['methods'][method.key] = dict(source='docs/methods/'+method.source,
            public_labels=labels, rule_bullets=rules, label_problems=problems,
            text_continuation_problems=continuation,
            instruction_excerpt_sha256=sha(excerpt), negative_controls_rejected=len(controls))
        # Listing order is a presentation advisory, not evidence about the
        # controller's playing priority.
        actual_order = [line.split()[0] for line in output.splitlines() if line and not line.startswith('Quick ')]
        actual_parents = parents(actual_order)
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
        allowed = set(MAPS[method].values())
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
