"""Export instruction-only, two-stage AI litmus packets for the three methods.

No controller, project checker, review or measured result is exported. Read
definitions and core playing instructions from an exact Git commit. The
initial ZIP holds the instructions, the request and the method-neutral form
of the selector; the assessment request is separate.
"""
import argparse
from dataclasses import dataclass
import hashlib
import io
import json
from pathlib import Path
import re
import subprocess
import zipfile

ROOT = Path(__file__).resolve().parents[1]


@dataclass(frozen=True)
class Method:
    key: str
    name: str
    piece: str
    source: str
    start: str
    end: str


METHODS = (
    Method('krk-half', 'KRK half-board', 'rook', 'krk-half-board-method.md',
           '## Definitions', '## Explanations'),
    Method('krk-quarter', 'KRK quarter-board', 'rook', 'krk-quarter-board-method.md',
           '## Definitions', '## Explanations'),
    Method('kqk-knight-follow', 'KQK knight follow', 'queen', 'kqk-knight-follow-method.md',
           '## Definitions', '## Explanations'),
)


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def heading_anchor(heading):
    return re.sub(r'[^\w -]', '', heading.lower()).replace(' ', '-')


def heading_targets(markdown):
    return {'#' + heading_anchor(h) for h in re.findall(r'^#{1,6} (.+)$', markdown, re.M)}


def instruction_excerpt(source, method):
    """Keep the exact definitions/rules and their stated starting domain.

    The current introduction supplies the domain and clock assumption. Include
    those paragraphs and the Note convention, excluding the plan and informal
    usability assessment from instruction-first review inputs.
    """
    lines = source.replace('\r\n', '\n').splitlines(keepends=True)
    headings = [line.rstrip('\n') for line in lines]
    start_heading = method.start if method.start in headings else '## The words'
    if headings.count(start_heading) != 1 or headings.count(method.end) != 1:
        raise ValueError(f'{method.key}: instruction boundaries changed; inspect before exporting')
    start, end = headings.index(start_heading), headings.index(method.end)
    if start >= end:
        raise ValueError(f'{method.key}: reversed instruction boundaries')
    body = ''.join(lines[start:end]).rstrip() + '\n'
    if '## How to follow the instructions' in headings:
        introduction = ''.join(lines[:start])
        scope = re.search(r"(?ms)^We play White's king.*?(?=^The instructions are written in detail)", introduction)
        note = re.search(r'(?ms)^Text introduced by \*\*Note\*\*.*?(?=\n\n)', introduction)
        if scope is None or note is None:
            raise ValueError(f'{method.key}: introduction lacks scope or Note convention')
        body = scope[0].rstrip() + '\n\n' + note[0].rstrip() + '\n\n' + body
    if not re.search(r'^#{2,3} (?:The instructions|Instructions|The method|How to play|Playing instructions)$', body, re.M):
        raise ValueError(f'{method.key}: missing playing-instruction section')
    if not re.search(r'^#{3,4} Phase (?:zero|one)\b', body, re.M):
        raise ValueError(f'{method.key}: missing first phase')
    targets = heading_targets(body)
    checked = re.sub(r'(?<!!)\[([^\]\n]+)\]\((#[a-z0-9-]+)\)',
                     lambda m: m[1] if m[2] in targets else m[0], body)
    if re.search(r'\]\([^)]*\)|https?://', checked):
        raise ValueError(f'{method.key}: external input dependency; inspect before exporting')
    return f'# {method.name}\n\n{body}'.encode('utf-8')


def archive_bytes(files):
    """Stable input archives can be compared by hash across exports."""
    output = io.BytesIO()
    with zipfile.ZipFile(output, 'w', compression=zipfile.ZIP_DEFLATED) as archive:
        for name, data in sorted(files.items()):
            info = zipfile.ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            archive.writestr(info, data)
    return output.getvalue()


def render(template, method):
    return template.replace('{{METHOD_NAME}}', method.name).replace('{{PIECE}}', method.piece).encode('utf-8')


def package_files(sources, implementation_prompt, measurement_prompt, commit, interface):
    """Pure package builder; coordinator metadata never enters the initial ZIPs."""
    files, entries = {}, []
    for method in METHODS:
        source = sources[method.key].replace('\r\n', '\n')
        instructions = instruction_excerpt(source, method)
        initial = {'instructions.md': instructions,
                   'prompt.md': render(implementation_prompt, method),
                   'selector-interface.md': interface.replace('\r\n', '\n').encode('utf-8')}
        packet = archive_bytes(initial)
        files[f'{method.key}/01-initial.zip'] = packet
        files[f'{method.key}/02-measure.md'] = render(measurement_prompt, method)
        entries.append(dict(method=method.key, name=method.name,
                            source_path='docs/methods/' + method.source,
                            source_sha256_lf=sha256(source.encode('utf-8')),
                            start_heading=('## Definitions' if '## Definitions' in source.splitlines() else method.start), excluded_end_heading=method.end,
                            initial_zip_sha256=sha256(packet),
                            initial_inputs_sha256={name: sha256(data) for name, data in initial.items()},
                            measurement_prompt_sha256=sha256(files[f'{method.key}/02-measure.md'])))
    manifest = dict(schema_version=1, purpose='Instruction-only first test; no AI run performed.',
                    source_commit=commit, builder_sha256_lf=sha256(Path(__file__).read_bytes().replace(b'\r\n', b'\n')),
                    hash_convention='SHA-256; input text is UTF-8 with LF line endings.',
                    stage_one_access='Only the three files inside the selected initial ZIP.',
                    stage_two_access="The frozen first-stage artifacts, the coordinator's blind result and the assessment request.",
                    methods=entries)
    files['manifest.json'] = (json.dumps(manifest, indent=2) + '\n').encode('utf-8')
    rows = '\n'.join(f'| {m.name} | [{m.key}/01-initial.zip]({m.key}/01-initial.zip) | '
                     f'[{m.key}/02-measure.md]({m.key}/02-measure.md) |' for m in METHODS)
    files['README.md'] = ("""# Three-method instruction litmus test

This package prepares three independent tests. No AI review or measurement has
been run. Use a fresh AI context and a separate workspace for each method,
outside the author's repository, with access restricted to the supplied files.

1. Extract only the chosen `01-initial.zip` into that workspace. Give the AI
   `prompt.md`, `instructions.md` and `selector-interface.md`. Do not upload
   this entire bundle or give it repository, prior-chat, review or result
   access.
2. Save the complete initial response, interpretation, code, access record and
   every supplied input. Copy them to an immutable snapshot and record SHA-256
   hashes before continuing. Record any author clarification as another input;
   do not silently replace the independent reading.
3. Run `tools/review_checker.py` on the frozen `selector.py` yourself, freeze
   its result, copy it into the workspace as `blind-result/` and send that
   method's `02-measure.md`. Save the assessment and hashes. Keep the
   original selector frozen.
4. Only after both stages are frozen compare with the author's implementation.
   Keep disagreements and failures. Fill `comparison.md` from the reports.

| Method | Initial inputs only | Send after the initial snapshot |
| --- | --- | --- |
""" + rows + """

The initial ZIPs contain only definitions, core playing instructions, a
neutral implementation prompt and the method-neutral form of the selector. Explanations, example games, project code and
known measurements are excluded. Tables within the
definitions remain; explanatory tables do not become additional inputs. If
essential information is missing, that is a finding, not permission to fetch it.

`manifest.json` is for the coordinator. It identifies the source commit,
extraction boundaries and exact input hashes. Keep later responses and access
logs alongside it. Regenerating from changed instructions creates a new run.

This is a first test, not publication certification or evidence of human
usability. It can later contribute to the independent-review process if its
isolation and frozen-artifact requirements were actually followed.
""").encode('utf-8')
    comparison_rows = '\n'.join(f'| {m.name} | Pending | — | — | — | — | — |' for m in METHODS)
    files['comparison.md'] = ("""# First-test comparison

No independent runs have been performed. Record reviewer/model, date and
frozen artifact identities with each completed report. Never fill these cells
from the author's implementation or historical results.

| Method | Status | Legal starts | Always mate | Max White moves | Mean per-start longest | Findings/report |
| --- | --- | --- | --- | --- | --- | --- |
""" + comparison_rows + "\n").encode('utf-8')
    return files


def export(destination, ref='HEAD'):
    if destination.exists():
        raise ValueError(f'Refusing to overwrite existing test package: {destination}')
    commit = subprocess.check_output(['git', 'rev-parse', '--verify', '--end-of-options', ref + '^{commit}'],
                                     cwd=ROOT, text=True).strip()
    sources = {}
    for method in METHODS:
        path = 'docs/methods/' + method.source
        data = subprocess.check_output(['git', 'show', f'{commit}:{path}'], cwd=ROOT)
        if ref == 'HEAD' and data.replace(b'\r\n', b'\n') != (ROOT / path).read_bytes().replace(b'\r\n', b'\n'):
            raise ValueError(f'Uncommitted instructions in {path}; retain their commit before exporting')
        sources[method.key] = data.decode('utf-8')
    prompts = [(ROOT / 'docs/litmus' / name).read_text(encoding='utf-8')
               for name in ('01-implement.md', '02-measure.md')]
    interface = (ROOT / 'docs/litmus/selector-interface.md').read_text(encoding='utf-8')
    files = package_files(sources, *prompts, commit, interface)
    destination.mkdir(parents=True)
    for name, data in files.items():
        path = destination / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    bundle = destination / 'three-method-litmus.zip'
    bundle.write_bytes(archive_bytes(files))
    return bundle


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True, help='New coordinator package directory')
    parser.add_argument('--ref', default='HEAD', help='Exact committed instruction version; default HEAD')
    args = parser.parse_args()
    try:
        bundle = export(args.output.resolve(), args.ref)
    except (ValueError, subprocess.CalledProcessError) as exc:
        parser.exit(1, f'{exc}\n')
    print(f'Created three instruction-only test packets: {bundle}')
    print('No AI runs or method measurements have been performed.')


if __name__ == '__main__':
    main()
