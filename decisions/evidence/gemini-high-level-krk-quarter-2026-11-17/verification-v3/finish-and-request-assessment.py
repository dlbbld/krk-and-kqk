"""One-shot coordinator: freeze completed independent results, request final prose.

No author graph, code, comparison or other review enters the reviewer workspace.
Does not change the selector/verifier, publish a verdict, or start another method.
"""
from pathlib import Path
import datetime
import hashlib
import json
import shutil
import subprocess
import time

ROOT = Path('/home/danie/independent-reviews/gemini-high-level-2026-11-17-d27452c-krk-quarter')
C = ROOT / 'coordinator'
STATUS = C / 'assessment-pipeline-status.json'

def now():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()

def save(stage, **extra):
    STATUS.write_text(json.dumps(dict(stage=stage, updated_utc=now(), **extra), indent=2) + '\n')

def main():
    save('waiting for frozen-source exhaustive execution')
    while True:
        state = json.loads((ROOT / 'full-v3/status.json').read_text())
        if state['status'] != 'running':
            break
        time.sleep(10)
    if state['status'] != 'completed' or state.get('exit_code') != 0 or not state.get('source_unchanged'):
        save('measurement failed; coordinator inspection required', measurement_status=state)
        return
    work = ROOT / 'work'
    for name, expected in state['source_sha256'].items():
        assert hashlib.sha256((work / name).read_bytes()).hexdigest() == expected, name
    result = json.loads((work / 'progress.json').read_text())
    assert result.get('complete') is True, 'Incomplete enumeration'
    frozen = ROOT / 'frozen-full-v3'
    frozen.mkdir(exist_ok=False)
    for name in ('per-start.tsv', 'reached.tsv', 'progress.json'):
        shutil.copyfile(work / name, frozen / name)
    for name in ('stdout.log', 'stderr.log', 'status.json', 'config.json'):
        shutil.copyfile(ROOT / 'full-v3' / name, frozen / name)
    manifest = dict(frozen_utc=now(), source_commit=state['source_commit'],
                    source_sha256=state['source_sha256'],
                    files_sha256={p.name: hashlib.sha256(p.read_bytes()).hexdigest()
                                  for p in frozen.iterdir() if p.is_file()})
    (frozen / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
    prompt = '''Your corrected v3 verifier and controls were frozen in Git before the coordinator ran the exhaustive command, unchanged, in a network-disabled namespace. Its complete outputs are now available READ-ONLY at /work/independent-results. These are outputs of YOUR independent program only. No author graph, author results, author implementation, other review or comparison is supplied.

Complete the high-level review using those outputs and the original packet. Verify the result-table counts/formats, exact sum and nine-decimal mean, and replay the longest witness with your own selector. Check failure, gap, one-move, continuation and both-turn repetition fields. Save measurement.md, final-measurement-assessment.md, final-text-gaps.md, final-companion-review.md and final-access.md as new files. Preserve every earlier artifact, source and result file. Do not launch another exhaustive enumeration.

Reassess your preliminary wording and companion findings against the actual text and diagram context. Distinguish verified errors, unresolved questions, optional wording improvements and coverage suggestions. Correct any factual mistake or overstatement in the earlier reports. A caption describing a particular pictured position is not automatically a universal definition; assess its actual context. Do not invent a finding to fill a category. For suggested examples verify their moves and rule labels with your own selector. Keep human-usability predictions distinct from verified facts. Give a concise verdict on each of the four tasks in prompt.md and state remaining limitations.

Report actual elapsed time and the worker RSS recorded in progress.json; the small outer-runner peak_rss_kib is not the nested Python worker's peak. Your earlier resource figures were estimates. This remains one review begun with Argon High and continued on the approved Gemini 3.8 Flash High fallback; record the model change. If the provider emits a stale cumulative quota error despite completed work, preserve it and distinguish it from actual file completion. Do not browse, delegate, switch models, inspect host paths, modify the chess method, or ask for intended resolutions. Save all final reports and stop.
'''
    (C / 'final-assessment-prompt.txt').write_text(prompt)
    base = json.loads((C / 'base-command.json').read_text())
    base += ['--ro-bind', str(frozen), '/work/independent-results']
    cmd = base + ['/agy', '--conversation', (C / 'conversation-id.txt').read_text().strip(),
                  '--add-dir', '/work', '--sandbox', '--mode', 'accept-edits',
                  '--disable-slash-commands', '--model', 'gemini-3.8-flash-high',
                  '--effort', 'high', '--output-format', 'stream-json',
                  '--print-timeout', '0', '--print', prompt]
    (C / 'final-command.json').write_text(json.dumps(cmd, indent=2) + '\n')
    save('final written assessment running', source_commit=state['source_commit'])
    with (ROOT / 'private/final-stream.jsonl').open('w') as out, (ROOT / 'private/final-stderr.log').open('w') as err:
        p = subprocess.run(cmd, stdin=subprocess.DEVNULL, stdout=out, stderr=err)
    reports = ['measurement.md', 'final-measurement-assessment.md', 'final-text-gaps.md',
               'final-companion-review.md', 'final-access.md']
    present = {name: (work / name).exists() for name in reports}
    for name, expected in manifest['files_sha256'].items():
        assert hashlib.sha256((frozen / name).read_bytes()).hexdigest() == expected, name
    save('assessment execution ended; coordinator inspection required', exit_code=p.returncode,
         reports_present=present, frozen_results_unchanged=True)

if __name__ == '__main__':
    try:
        main()
    except Exception as exc:
        save('pipeline error; coordinator inspection required', error=repr(exc))
        raise
