#!/usr/bin/env python3
"""End-to-end rehearsal of the driver under the real reviewer account, with a stand-in for the reviewer CLI.

No request reaches any reviewer. The method is KRK quarter-board, because a frozen selector of an earlier
review exists for it: Gemini's of 2026-12-01. Everything else is the real path of a review run: packet check,
proxy, outer sandbox, self-test, account check, giving, the gates, the checker and the comparison in the
reviewer account, freezing, access audit and closing. The settings are separate from the review's and name
the quarter-board graph by its own hash. The stand-in speaks as the CLI the review's settings name, with
their model, effort, number of stages and proxy list.

usage: rehearsal.py SETTINGS good            expect: every stage frozen (exit 0), then closed as complete
       rehearsal.py SETTINGS no-assessment   expect: stop with exit 8 at stage two, stage three never given, then closed as partial
       rehearsal.py SETTINGS other-model     Codex only: the session file records another model than the settings name;
                                             expect: the request ended by the driver, stop with exit 13, nothing frozen, closed as partial

SETTINGS is a review's settings file. The rehearsal takes from it the coordinator's folder, the programs with
their hashes, the source identity and the reviewer CLI's kind, and works under <root>/rehearsal.
"""
import sys
from pathlib import Path

import after_review
import run_review
import config
from config import Config

STAND = '/opt/homebrew/var/review-rehearsal'     # readable inside the sandbox: the stand-in, its fixture and its mode
EXPECTED = {'good': 0, 'no-assessment': 8, 'other-model': 13}
assert len(sys.argv) == 3 and sys.argv[2] in EXPECTED, __doc__
LIVE, mode = config.load(sys.argv[1])[0], sys.argv[2]
assert mode != 'other-model' or LIVE.reviewer == 'codex', 'only the Codex CLI records the model in a session file'
root = f'{LIVE.root}/rehearsal/{mode}'
cfg = Config(
    root=root, method='krk-quarter', piece='R',
    workspace=f'/Users/reviewer/rehearsal/{mode}/{LIVE.reviewer}/krk-quarter',
    run_folder=f'/Users/reviewer/rehearsal/{mode}/coordinator/krk-quarter',
    packet=f'{LIVE.root}/rehearsal/packets/krk-quarter', programs=LIVE.programs, program_sha256=LIVE.program_sha256,
    graph=f'{LIVE.root}/rehearsal/krk-quarter-graph.tsv',
    graph_sha256='822dac9f753971651078f91aac29661d06830546fd42dd225bd7db3688f51912',
    graph_method='KRK quarter-board', source_identity=LIVE.source_identity, cli=f'{STAND}/stand_in_cli.py',
    proxy_port=LIVE.proxy_port, proxy_allow=LIVE.proxy_allow, expected_refusals=LIVE.expected_refusals,
    reviewer=LIVE.reviewer, model=LIVE.model, effort=LIVE.effort, stages=LIVE.stages)
Path(STAND, 'mode').write_text(mode + '\n')
code = 0
try:
    run_review.drive(cfg)
except SystemExit as stopped:
    code = stopped.code
print(f'rehearsal {mode}: the driver ended with exit {code}', flush=True)
workspace = run_review.account.entries(cfg.workspace) or []
print('workspace at the end:', ' '.join(sorted(workspace)), flush=True)
if mode == 'no-assessment':
    reached = [name for name in ('03-compare.md', '03-author-source.zip', 'comparison') if name in workspace]
    print('author material in the workspace:', reached or 'none', flush=True)
    assert not reached and not Path(root, 'krk-quarter', 'paired-original').exists()
if mode == 'other-model':
    frozen = sorted(path.name for path in Path(root, 'krk-quarter', LIVE.reviewer).glob('*-frozen'))
    print('frozen stages:', frozen or 'none', flush=True)
    assert not frozen and '02-measure.md' not in workspace
assert code == EXPECTED[mode], f'expected exit {EXPECTED[mode]}'
if mode == 'other-model':                         # Codex's audit C2: neither a restart nor a freeze by hand goes on
    for action, name in ((lambda: run_review.drive(cfg), 'restart'), (lambda: run_review.freeze_reviewed(cfg, 'stage1', 'rehearsal'), 'freeze by hand')):
        before = len(list(Path(root, 'krk-quarter', LIVE.reviewer).glob('*-launch.json')))
        try:
            action()
            again = 0
        except SystemExit as stopped:
            again = stopped.code
        after = len(list(Path(root, 'krk-quarter', LIVE.reviewer).glob('*-launch.json')))
        print(f'{name} after the stop: exit {again}, requests {after - before}', flush=True)
        assert again == 13 and after == before and not Path(root, 'krk-quarter', LIVE.reviewer, 'stage1-frozen').exists()
after_review.main(cfg, ['--complete'] if mode == 'good' else ['--partial', {
    'no-assessment': 'rehearsal of a stage without its assessment',
    'other-model': 'rehearsal of a session file that records another model'}[mode]])
print(f'rehearsal {mode}: as expected', flush=True)
