#!/usr/bin/env python3
"""End-to-end rehearsal of the driver under the real reviewer account, with a stand-in for the reviewer CLI.

No request reaches any reviewer. The method is KRK quarter-board, because a frozen selector of an earlier
review exists for it: Gemini's of 2026-12-01. Everything else is the real path of a review run: packet check,
proxy, outer sandbox, self-test, account check, giving, the gates, the checker and the comparison in the
reviewer account, freezing, access audit and closing. The settings are separate from the review's and name
the quarter-board graph by its own hash.

usage: rehearsal.py SETTINGS good            expect: four stages frozen (exit 0), then closed as complete
       rehearsal.py SETTINGS no-assessment   expect: stop with exit 8 at stage two, stage three never given, then closed as partial

SETTINGS is a review's settings file. The rehearsal takes from it the coordinator's folder, the programs with
their hashes and the source identity, and works under <root>/rehearsal.
"""
import sys
from pathlib import Path

import after_review
import run_review
import config
from config import Config

STAND = '/opt/homebrew/var/review-rehearsal-2026-12-02'
assert len(sys.argv) == 3 and sys.argv[2] in ('good', 'no-assessment'), __doc__
LIVE, mode = config.load(sys.argv[1])[0], sys.argv[2]
root = f'{LIVE.root}/rehearsal/{mode}'
cfg = Config(
    root=root, method='krk-quarter', piece='R',
    workspace=f'/Users/reviewer/rehearsal-2026-12-02/{mode}/grok/krk-quarter',
    run_folder=f'/Users/reviewer/rehearsal-2026-12-02/{mode}/coordinator/krk-quarter',
    packet=f'{LIVE.root}/rehearsal/packets/krk-quarter', programs=LIVE.programs, program_sha256=LIVE.program_sha256,
    graph=f'{LIVE.root}/rehearsal/krk-quarter-graph.tsv',
    graph_sha256='822dac9f753971651078f91aac29661d06830546fd42dd225bd7db3688f51912',
    graph_method='KRK quarter-board', source_identity=LIVE.source_identity, cli=f'{STAND}/stand_in_cli.py')
Path(STAND, 'mode').write_text(mode + '\n')
code = 0
try:
    run_review.drive(cfg)
except SystemExit as stopped:
    code = stopped.code
print(f'rehearsal {mode}: the driver ended with exit {code}', flush=True)
expected = {'good': 0, 'no-assessment': 8}[mode]
workspace = run_review.account.entries(cfg.workspace) or []
print('workspace at the end:', ' '.join(sorted(workspace)), flush=True)
if mode == 'no-assessment':
    reached = [name for name in ('03-compare.md', '03-author-source.zip', 'comparison') if name in workspace]
    print('author material in the workspace:', reached or 'none', flush=True)
    assert not reached and not Path(root, 'krk-quarter', 'paired-original').exists()
assert code == expected, f'expected exit {expected}'
after_review.main(cfg, ['--complete'] if mode == 'good' else ['--partial', 'rehearsal of a stage without its assessment'])
print(f'rehearsal {mode}: as expected', flush=True)
