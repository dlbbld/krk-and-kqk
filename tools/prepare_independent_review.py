"""Prepare one frozen, staged instruction-only review from committed sources.

The coordinator directory contains later inputs. Only 01-initial.zip is for
the initial reviewer workspace. No AI review or measurement is run here.

The reviewer writes a selector in the form of docs/litmus/selector-interface.md
and no measuring or comparing program. The coordinator runs
tools/review_checker.py on the frozen selector for stage two and
tools/review_paired_compare.py against the author's graph for stage three.

Stage four is optional and no part of the qualifying review: after stage
three is frozen, the reviewer checks the explanations and the illustrated
companion with its frozen selector.
"""
import argparse
import json
from pathlib import Path
import subprocess

from make_instruction_litmus import METHODS, ROOT, archive_bytes, instruction_excerpt, render, sha256
from method_tools import SOURCE_FILES, source_digest
from prepare_high_level_review import committed_material, packet_files

COMPARISON = {
    'krk-half': ('src/krk/half.rs', 'krk_daniel --half'),
    'krk-quarter': ('src/krk/quarter.rs', 'krk_daniel --quarter'),
    'kqk-knight-follow': ('src/kqk/knight_follow.rs', 'kqk_daniel'),
}
INTERFACE = 'docs/litmus/selector-interface.md'
REVIEW_TOOLS = ('tools/review_checker.py', 'tools/review_paired_compare.py')
STAGE_FOUR = '04-explanations-and-companion.md'


def git(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT)


def build(method_key, ref, date, *, with_companion=False):
    commit = git('rev-parse', '--verify', '--end-of-options', ref + '^{commit}').decode().strip()
    method = next(m for m in METHODS if m.key == method_key)
    path = 'docs/methods/' + method.source
    blob = lambda name: git('show', commit + ':' + name)
    for name in ('tools/prepare_independent_review.py', 'tools/make_instruction_litmus.py', 'tools/method_tools.py',
                 'tools/prepare_high_level_review.py', 'tools/high_level_review_compare.py',
                 INTERFACE, *REVIEW_TOOLS):
        assert blob(name).replace(b'\r\n', b'\n') == (ROOT / name).read_bytes().replace(b'\r\n', b'\n'), (
            'Use the exact committed builder and dependencies for this packet', name)
    source = blob(path).decode('utf-8')
    if commit == git('rev-parse', 'HEAD').decode().strip():
        assert source.replace('\r\n', '\n').encode() == (ROOT / path).read_bytes().replace(b'\r\n', b'\n')
    instructions = instruction_excerpt(source, method)
    prompts = {name: blob('docs/litmus/' + name).decode('utf-8').replace('\r\n', '\n')
               for name in ('01-implement.md', '02-measure.md')}
    initial = {'instructions.md': instructions, 'prompt.md': render(prompts['01-implement.md'], method),
               'selector-interface.md': blob(INTERFACE).replace(b'\r\n', b'\n')}
    files = {'01-initial.zip': archive_bytes(initial),
             '02-measure.md': render(prompts['02-measure.md'], method)}
    value = 0xcbf29ce484222325
    for name in SOURCE_FILES:
        for byte in blob(name).replace(b'\r\n', b'\n'):
            value = ((value ^ byte) * 0x100000001b3) & 0xffffffffffffffff
    identity = f'{value:016x}'
    if commit == git('rev-parse', 'HEAD').decode().strip():
        assert identity == source_digest()
    controller, command = COMPARISON[method_key]
    files['03-compare.md'] = f'''# Assess the comparison with the author's program: {method.name}

Your reading, your selector and your assessment of the blind result are
frozen. The coordinator has now compared your frozen `selector.py` with the
author's program, state by state, using a program you did not write. You do
not write a comparing program.

Both sides were followed from every legal start. From a paired state, the same
White move followed by the same Black reply leads to the next paired state on
both sides, whatever each side remembers. At every paired state the permitted
White moves, the rule number of each shared move, the manoeuvre step, the
legal Black replies and the ending of the game were compared. The longest
line L(s) of every start was compared as well.

## New inputs

- `comparison/paired.json`: the number of starts and states paired, the
  number of compared move sets, rule numbers, steps, reply sets and
  successors, the number of differences of each kind with up to five
  examples, and under `established` what the comparison covered: whether
  the graph's starts are every legal start, whether at least one start and
  every node of the author's graph were paired, and whether any paired state
  differs. A step number that only one side gives is a difference. Where a
  move has several continuations under one rule, they were paired by the
  play that follows from them, whatever each side remembers.
- `comparison/differences.jsonl`: every difference, one record each, with the
  board, both memories and both answers.
- `comparison/by-board.json`: starts, per-start longest lines and permitted
  moves compared by board.
- `03-author-source.zip`: the committed production source. The controller to
  read is {controller}; the command line is {command}.

## What to do

1. **Every difference.** For each kind of difference, reproduce an example
   with your selector, read the controller at the rule concerned, and say
   which of these it is: an ambiguity of the prose, a coding mistake of
   yours, an error of the author's program, or a difference of representation
   that changes no move. Give the FEN, both memories, the rule and the exact
   instruction quotation. Keep your selector unchanged.
2. **The controller against your reading.** Read {controller} once against
   your `reading.md`. List every condition, filter, priority or safeguard in
   it that your reading of the text does not contain, and every one your
   reading contains that it lacks, also where no reached move differs. Quote
   the code and the text. Do not build the source unless a difference cannot
   be explained without running it.
3. **Verdict.** Write `comparison.md`. A complete-equivalence verdict
   requires zero differences of every kind in `comparison/paired.json`, every
   entry under `established` true, and equal per-start longest lines in
   `comparison/by-board.json`. Name the counts that support the verdict.
   Equal aggregate figures do not establish equivalence.
4. **Access.** Supply a dated access addendum listing every new input, tool,
   explanation and source identity.

Preserve your original reading and results; do not silently repair either
implementation. This is a code-aware stage, not another blind reading or
evidence of human learners.
'''.encode()
    source_paths = git('ls-tree', '-r', '--name-only', commit, 'Cargo.toml', 'Cargo.lock', 'src').decode().splitlines()
    source_files = {name: blob(name) for name in source_paths}
    files['03-author-source.zip'] = archive_bytes(source_files)
    files['README.md'] = f'''# {method.name}: independent review — {date}

Coordinator guide. Give each reviewer only 01-initial.zip, or its three files:
prompt.md, instructions.md and selector-interface.md. Do not give this entire
directory to a reviewer at the initial stage. No AI review or measurement has
been run by this export.

Review order for every round: KRK half-board, KRK quarter-board, KQK Knight
Follow. Do not change the method instructions during a round.

The reviewer writes a selector and no measuring or comparing program. You run
both programs; manifest.json names their hashes at the packet's commit. Use
exactly those versions for every reviewer of the round.

1. Use separate fresh Gemini and Grok contexts and workspaces. Copy the three
   files into a new, empty folder outside every repository and away from
   earlier review workspaces; never point a reviewer at files inside the
   author's checkout. Start each CLI from that folder in a new session, one
   per method and reviewer. Do not reuse the prior method's conversation,
   code, review or results. If prior project knowledge remains, disclose it
   and choose a fresh context; asking an AI to forget does not establish
   independence.
   Before launch, inspect the CLI's persistent memory, knowledge items and
   session store; record what is there and clear or disable anything about
   this project. Disable web search and fetch tools where the CLI allows it;
   the project is public. Prefer one non-interactive prompt per stage. Answer
   any clarification request only with this recorded sentence: "No
   clarification is available; record the uncertainty as a finding."
   Keep the CLI's own transcript or tool log where it provides one.
2. Initially supply only the three files inside 01-initial.zip. They contain
   the Starting domain, definitions (including definition tables), reading
   guidance and playing instructions, with the Note convention where present,
   and the method-neutral form of the selector. Explanations, example games,
   author code/tests, history and prior measurements are excluded. Both
   reviewers receive identical initial bytes. Keep their outputs, questions
   and any author replies separate; never give one reviewer's findings to the
   other as part of an independent first reading.
3. Retain reading.md, selector.py, games.md, usability.md, access.md, every
   supplied input and the complete conversation/tool trace if available.
   Snapshot and hash these artifacts.
4. Run the checker on the frozen selector, outside the reviewer's workspace:
   python tools/review_checker.py --selector <frozen>/selector.py --piece {'Q' if method.piece == 'queen' else 'R'} --output <blind-result>
   Freeze the result. Copy summary.json, per-start.tsv, reached.tsv and
   findings.jsonl into the reviewer's workspace as blind-result/, then
   supply 02-measure.md. The checker always ends: it follows no line beyond
   fifty moves and stops at its state limit with a failure.
   A second reading or a corrected selector is a separately identified run.
5. Freeze the reviewer's assessment. If blind exploration was incomplete, record
   the result as inconclusive, keep the frozen selector and stop before pairing.
   Otherwise export the author's graph at the
   packet's commit ({command} graph) and run, outside the reviewer's
   workspace:
   python tools/review_paired_compare.py --selector <frozen>/selector.py --piece {'Q' if method.piece == 'queen' else 'R'} --graph <graph> --blind-summary <blind-result>/summary.json --output paired.json --states comparison-states.jsonl --differences differences.jsonl
   Use fresh output paths for each run. If paired.json is missing or unreadable,
   stop and record the program error. If pairing exits 2, record the reason in paired.json, retain any partial traces
   and stop. A work limit is inconclusive. Continue only with exit 0 or 1
   and a result that records a completed comparison. Then run:
   python tools/high_level_review_compare.py --graph <graph> --per-start <blind-result>/per-start.tsv --reached <blind-result>/reached.tsv --output by-board.json
   Freeze the results. Only then copy paired.json, differences.jsonl and
   by-board.json into the reviewer's workspace as comparison/ and provide
   03-compare.md and 03-author-source.zip. Keep original findings when
   reconciling differences. Do not infer human usability from machine
   success.
   Freeze the reviewer's comparison report and access addendum.

manifest.json identifies the exact committed source, runtime identity, extraction
boundaries, templates, review programs and input/archive hashes. This
preparation is development review work, not publication certification. Later
prompts and author source are
coordinator-only until their stage. Existing review packets remain unchanged.
'''.encode()
    manifest = {
        'schema_version': 1, 'date': date, 'method': method.name,
        'purpose': 'Fresh instruction-only review preparation; no AI run performed.',
        'source_commit': commit, 'runtime_source_identity': identity,
        'runtime_source_files_in_hash_order': list(SOURCE_FILES),
        'source_document': path, 'source_document_sha256_lf': sha256(source.replace('\r\n', '\n').encode()),
        'extraction_start': method.start, 'excluded_end': method.end,
        'initial_access': list(initial), 'initial_inputs_sha256_lf': {name: sha256(data) for name, data in initial.items()},
        'templates_sha256_lf': {name: sha256(text.replace('\r\n', '\n').encode()) for name, text in prompts.items()},
        'review_programs_sha256_lf': {name: sha256(blob(name).replace(b'\r\n', b'\n')) for name in REVIEW_TOOLS},
        'builder_path': 'tools/prepare_independent_review.py',
        'builder_sha256_lf': sha256(Path(__file__).read_bytes().replace(b'\r\n', b'\n')),
        'excerpt_zip_builder_path': 'tools/make_instruction_litmus.py',
        'excerpt_zip_builder_sha256_lf': sha256(blob('tools/make_instruction_litmus.py').replace(b'\r\n', b'\n')),
        'file_sha256_raw': {name: sha256(data) for name, data in files.items()},
        'comparison_source_list_git_command': ['git', 'ls-tree', '-r', '--name-only', commit, 'Cargo.toml', 'Cargo.lock', 'src'],
        'comparison_source_sha256_raw': {name: sha256(data) for name, data in source_files.items()},
        'hash_convention': 'Instruction/prompt text UTF-8 LF; archives use exact Git blob bytes and deterministic ZIP metadata.',
    }
    if with_companion:
        add_companion_stage(method_key, method, commit, instructions, files, manifest)
        manifest['file_sha256_raw'] = {name: sha256(data) for name, data in files.items()}
    files['manifest.json'] = (json.dumps(manifest, indent=2) + '\n').encode()
    return initial, files


def add_companion_stage(method_key, method, commit, instructions, files, manifest):
    def blob(path):
        return git('show', commit + ':' + path)

    request = blob('docs/litmus/' + STAGE_FOUR).decode('utf-8').replace('\r\n', '\n')
    manifest['templates_sha256_lf'][STAGE_FOUR] = sha256(request.encode())
    material = committed_material(method_key, commit)
    written = packet_files(material['packet'], material['method'], material['companion'],
                           material['images'], material['games'], None, None)
    assert written['method.md'].count(instructions.split(b'## Definitions', 1)[1]) == 1, (
        'The method document of stage four must contain the reviewed instructions unchanged')
    files[STAGE_FOUR] = render(request, method)
    files['04-written-material.zip'] = archive_bytes(written)
    manifest['stage_four'] = {
        'status': 'Optional check of the explanations and the companion; no part of the qualifying review.',
        'source_paths': material['sources'], 'image_folder': material['image_folder'],
        'sources_sha256_lf': {name: sha256(blob(path).replace(b'\r\n', b'\n'))
                              for name, path in material['sources'].items()},
        'removed_sections': list(material['packet'].removed_sections),
        'games': sorted(material['games']),
        'written_material_sha256': {name: sha256(data) for name, data in sorted(written.items())},
    }
    files['README.md'] += (
        f'\nAfter the comparison report is frozen, supply {STAGE_FOUR} and '
        '04-written-material.zip. Freeze both written assessments and the access addendum.\n'
    ).encode()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--method', choices=[m.key for m in METHODS], required=True)
    parser.add_argument('--ref', default='HEAD')
    parser.add_argument('--date', required=True, help='Coordinator/client date YYYY-MM-DD')
    parser.add_argument('--output', type=Path, required=True, help='New coordinator directory')
    parser.add_argument('--with-companion', action='store_true',
                        help='Include the optional fourth stage when explicitly requested.')
    args = parser.parse_args()
    if args.output.exists():
        parser.error('Refusing to overwrite an existing review packet.')
    _, files = build(args.method, args.ref, args.date, with_companion=args.with_companion)
    args.output.mkdir(parents=True)
    for name, data in files.items():
        (args.output / name).write_bytes(data)
    print(f'Prepared {args.method}: {args.output}')
    print('Give only 01-initial.zip to each fresh reviewer initially.')


if __name__ == '__main__':
    main()
