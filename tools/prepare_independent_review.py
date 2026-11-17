"""Prepare one frozen, staged instruction-only review from committed sources.

The coordinator directory contains later inputs. Only 01-initial.zip is for
the initial reviewer workspace. No AI review or measurement is run here.
"""
import argparse
import json
from pathlib import Path
import subprocess

from make_instruction_litmus import METHODS, ROOT, archive_bytes, instruction_excerpt, render, sha256
from method_tools import SOURCE_FILES, source_digest

COMPARISON = {
    'krk-half': ('src/krk/half.rs', 'krk_daniel --half'),
    'krk-quarter': ('src/krk/quarter.rs', 'krk_daniel --quarter'),
    'kqk-knight-follow': ('src/kqk/knight_follow.rs', 'kqk_daniel'),
    'kqk-knight-push': ('src/kqk/knight_push.rs', 'kqk_daniel --knight-push'),
    'kqk-half': ('src/kqk/half.rs', 'kqk_daniel --half'),
    'kqk-quarter': ('src/kqk/quarter.rs', 'kqk_daniel --quarter'),
}


def git(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT)


def build(method_key, ref, date):
    commit = git('rev-parse', '--verify', '--end-of-options', ref + '^{commit}').decode().strip()
    method = next(m for m in METHODS if m.key == method_key)
    path = 'docs/methods/' + method.source
    blob = lambda name: git('show', commit + ':' + name)
    for name in ('tools/prepare_independent_review.py', 'tools/make_instruction_litmus.py', 'tools/method_tools.py'):
        assert blob(name).replace(b'\r\n', b'\n') == (ROOT / name).read_bytes().replace(b'\r\n', b'\n'), (
            'Use the exact committed builder and dependencies for this packet', name)
    source = blob(path).decode('utf-8')
    if commit == git('rev-parse', 'HEAD').decode().strip():
        assert source.replace('\r\n', '\n').encode() == (ROOT / path).read_bytes().replace(b'\r\n', b'\n')
    instructions = instruction_excerpt(source, method)
    prompts = {name: blob('docs/litmus/' + name).decode('utf-8').replace('\r\n', '\n')
               for name in ('01-implement.md', '02-measure.md')}
    initial = {'instructions.md': instructions, 'prompt.md': render(prompts['01-implement.md'], method)}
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
    files['03-compare.md'] = f'''# Compare after freezing the independent stages: {method.name}

Do not open the author's source until the initial reading, independent selector,
access record, measurement harness, results, logs and games are retained in
separate snapshots with SHA-256 hashes. Preserve any incompleteness or failure;
do not replace an independent result with the author's result.

Then extract 03-author-source.zip into a separate comparison workspace. It
contains the committed production source and modules required to build it.
The controller to compare is {controller}; the CLI is {command}.
Build with cargo build --release --bins. On Windows, if Smart App Control
blocks executable validation, preserve security settings and use Ubuntu/WSL
with a separate CARGO_TARGET_DIR, reporting that environment accurately.

Compare every allowed White candidate and legal Black reply, priorities,
phase/rule continuations, target/other memory and any delegated mating task.
Compare equivalent states rather than identical memory layouts. Keep the
independent selector unchanged; add comparison harnesses separately.

A complete-equivalence verdict needs coverage from every legal start through
every reachable paired state: each candidate set, each Black reply and each
successor memory. Compare per-start longest lines L(s) when both sides have
them. Equal aggregate counts, maxima or means do not establish equivalence.
A comparison of roots, samples or a subset keeps that stated scope and is
not a complete-equivalence verdict.

Also write two machine-readable files, and base any equivalence verdict on them:

- comparison-states.jsonl: one JSON record per paired state reached from any
  legal start, with the FEN, side to move, both implementations' memories,
  both sorted candidate sets (White) or the legal replies (Black), each
  successor's paired memory, and whether everything matched. If the full file
  would be impractically large, write every mismatching record and a
  reproducible command that regenerates the full file, and say so.
- comparison-summary.json: starts, paired states, compared White candidate
  sets, Black replies and successor memories, and the number of mismatches
  of each kind, with the harness's SHA-256 and the command that produced it.

Write comparison.md with agreements, concrete differences, FENs and rule reasons.
State which counts in comparison-summary.json support each verdict. Without
those files, or with any compared item missing, do not give a
complete-equivalence verdict.
Separate prose ambiguity from code errors, measurement errors and representation
differences. Preserve the original reading and results; do not silently repair
either implementation. Supply a dated access addendum listing every new input,
tool, explanation and source identity. This is a code-aware stage, not another
blind reading or evidence of human learners.
'''.encode()
    source_paths = git('ls-tree', '-r', '--name-only', commit, 'Cargo.toml', 'Cargo.lock', 'src').decode().splitlines()
    source_files = {name: blob(name) for name in source_paths}
    files['03-author-source.zip'] = archive_bytes(source_files)
    files['README.md'] = f'''# {method.name}: independent review — {date}

Coordinator guide. Give each reviewer only 01-initial.zip, or its two files,
prompt.md and instructions.md. Do not give this entire directory to a reviewer
at the initial stage. No AI review or measurement has been run by this export.

Review order for every round: KRK half-board, KRK quarter-board, KQK knight
approach, KQK half-board, KQK quarter-board. Do not change the method
instructions during a round.

1. Use separate fresh Gemini and Grok contexts and workspaces. Copy the two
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
2. Initially supply only the two files inside 01-initial.zip. They contain the
   Starting domain, definitions (including definition tables), reading guidance
   and playing instructions, with the Note convention where present.
   Explanations, example games, author code/tests, history and prior measurements
   are excluded. Both reviewers receive identical initial bytes. Keep their
   outputs, questions and any author replies separate; never give one reviewer's
   findings to the other as part of an independent first reading.
3. Retain reading.md, independent code, games.md, usability.md, access.md,
   every supplied input and the complete conversation/tool trace if available.
   Snapshot and hash these artifacts before supplying 02-measure.md. Stage two
   may continue the session or start a new one that reads only its own frozen
   stage-one files and 02-measure.md; record which.
4. Freeze the independent measurement separately, including exact selector and
   harness hashes, raw logs, result, games and the stage-two access addendum.
   Revised readings/selectors/harnesses remain separately identified runs.
5. Only then provide 03-compare.md and 03-author-source.zip for code comparison.
   Keep original findings when reconciling differences. Do not infer human
   usability from machine success.

manifest.json identifies the exact committed source, runtime identity, extraction
boundaries, templates and input/archive hashes. This preparation is development
review work, not publication certification. Later prompts and author source are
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
        'builder_path': 'tools/prepare_independent_review.py',
        'builder_sha256_lf': sha256(Path(__file__).read_bytes().replace(b'\r\n', b'\n')),
        'excerpt_zip_builder_path': 'tools/make_instruction_litmus.py',
        'excerpt_zip_builder_sha256_lf': sha256(blob('tools/make_instruction_litmus.py').replace(b'\r\n', b'\n')),
        'file_sha256_raw': {name: sha256(data) for name, data in files.items()},
        'comparison_source_list_git_command': ['git', 'ls-tree', '-r', '--name-only', commit, 'Cargo.toml', 'Cargo.lock', 'src'],
        'comparison_source_sha256_raw': {name: sha256(data) for name, data in source_files.items()},
        'hash_convention': 'Instruction/prompt text UTF-8 LF; archives use exact Git blob bytes and deterministic ZIP metadata.',
    }
    files['manifest.json'] = (json.dumps(manifest, indent=2) + '\n').encode()
    return initial, files


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--method', choices=[m.key for m in METHODS], required=True)
    parser.add_argument('--ref', default='HEAD')
    parser.add_argument('--date', required=True, help='Coordinator/client date YYYY-MM-DD')
    parser.add_argument('--output', type=Path, required=True, help='New coordinator directory')
    args = parser.parse_args()
    if args.output.exists():
        parser.error('Refusing to overwrite an existing review packet.')
    _, files = build(args.method, args.ref, args.date)
    args.output.mkdir(parents=True)
    for name, data in files.items():
        (args.output / name).write_bytes(data)
    print(f'Prepared {args.method}: {args.output}')
    print('Give only 01-initial.zip to each fresh reviewer initially.')


if __name__ == '__main__':
    main()
