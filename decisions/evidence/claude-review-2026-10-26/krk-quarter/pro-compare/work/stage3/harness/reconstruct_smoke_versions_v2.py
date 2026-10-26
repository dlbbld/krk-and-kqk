"""v2: as v1, plus a snapshot of every distinct intermediate version.

Reconcile a stage-two missing-evidence claim ("earlier smoke-run harness
versions are retained only as hashes") against the retained trace
coordinator-provenance/measurement-stream.jsonl.

Replays, in trace order, only the Write payloads and the python heredoc edits
that touched krk_exhaust.py / run_controls.py, in a scratch directory, and
hashes the result after each step. Nothing in /work/stage2 is touched.
Usage: python3 reconstruct_smoke_versions.py SCRATCH_DIR
"""
import hashlib
import json
import os
import re
import sys

TRACE = '/work/coordinator-provenance/measurement-stream.jsonl'
KNOWN = {
    'a7f4ca0328db323439d2a8ed7d68a8e3f05cce6e03c042ed3897cb5344d8c548': 'krk_exhaust.py SMOKE (smoke_harness_sha256.txt)',
    'b7aacbccbadff1f022e851e4e7a11e032713067bb4a62a21c0076652fb389b13': 'krk_exhaust.py COMMITTED (full run)',
    'f5d809913e61afa6e90b1c5c14475586baa81134e97dc73983131e5b284c0b79': 'run_controls.py SMOKE (smoke_harness_sha256.txt)',
    'b9f54e59d3cc7b119a0c7bbc77c8fa94109827a74092e4f16af5b5796737dacf': 'run_controls.py COMMITTED',
}
root = sys.argv[1]
os.makedirs(os.path.join(root, 'harness'), exist_ok=False)
os.makedirs(os.path.join(root, 'controls'))
TARGETS = {'/work/stage2/harness/krk_exhaust.py': 'harness/krk_exhaust.py',
           '/work/stage2/controls/run_controls.py': 'controls/run_controls.py'}
# (trace line, cwd relative to scratch root) for the heredoc edits identified by
# inspection: line 395 runs with cwd /work/stage2/harness (p='krk_exhaust.py');
# the others with cwd /work/stage2.
EDITS = {395: 'harness', 519: '.', 563: '.', 637: '.', 644: '.'}


def h(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def report(n, what):
    for rel in TARGETS.values():
        p = os.path.join(root, rel)
        if os.path.exists(p):
            d = h(p)
            print(f'after line {n} ({what}): {rel} {d[:16]} {KNOWN.get(d, "")}')
            snap = os.path.join(root, 'snapshots', f'{os.path.basename(rel)}.{d[:16]}')
            os.makedirs(os.path.dirname(snap), exist_ok=True)
            if not os.path.exists(snap):
                with open(snap, 'wb') as f:
                    f.write(open(p, 'rb').read())


for n, line in enumerate(open(TRACE)):
    d = json.loads(line)
    if d.get('type') != 'assistant':
        continue
    for c in d['message'].get('content', []):
        if c.get('type') != 'tool_use':
            continue
        if c['name'] == 'Write' and c['input']['file_path'] in TARGETS:
            with open(os.path.join(root, TARGETS[c['input']['file_path']]), 'w') as f:
                f.write(c['input']['content'])
            report(n, 'Write')
        elif c['name'] == 'Bash' and n in EDITS:
            for code in re.findall(r"python3 - <<'EOF'\n(.*?)\nEOF", c['input']['command'], re.S):
                if 'brute.py' in code and 'run_controls' not in code:
                    continue
                cwd = os.getcwd()
                os.chdir(os.path.join(root, EDITS[n]))
                try:
                    # brute.py edits in the same block are applied to a scratch copy only if present
                    if "p='controls/brute.py'" in code and not os.path.exists('controls/brute.py'):
                        code = code.split("p='controls/run_controls.py'", 1)
                        code = "p='controls/run_controls.py'" + code[1]
                    exec(compile(code, f'trace-line-{n}', 'exec'), {})
                finally:
                    os.chdir(cwd)
            report(n, 'python heredoc edit')
