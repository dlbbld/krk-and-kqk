#!/usr/bin/env python3
"""Run the project's coordinator computations, unchanged, for Gemini's KRK half-board review of 2026-12-06.

Uses tools/review_coordinator/coordinator_run.py of the cleared commit, imported from a checkout of that commit.
The settings are built here because config.load() admits only the Grok and Codex CLIs; coordinator_run.py and
gates.py do not depend on the CLI. The Gemini run itself is coordinated by hand (run_agy.sh).

usage: coord.py CHECKOUT ROOT blind STAGE SELECTOR_FILE NAME | coord.py CHECKOUT ROOT compare BLIND_NAME NAME
ROOT is a folder name under the coordinator folder: runs for the review, rehearsal for a rehearsal.
"""
import sys
CHECKOUT = sys.argv[1]
sys.path.insert(0, CHECKOUT + '/tools/review_coordinator')
import coordinator_run
from config import Config

R = '/Users/claudecode/review-krk-half-gemini-2026-12-06'
cfg = Config(
    review="Gemini's independent AI review of KRK half-board, 2026-12-06, coordinated by hand by Claude Code",
    root=R + '/' + sys.argv[2], method='krk-half', piece='R',
    workspace='/Users/reviewer/review-2026-12-06/gemini/krk-half',
    run_folder='/Users/reviewer/coordinator-2026-12-06/krk-half',
    packet=R + '/packet', programs=R + '/programs',
    program_sha256={
        'review_checker.py': 'f379ab58556ea259924e435280ce9874f08f48a9d75bed2b72c2b7680b7b561c',
        'review_paired_compare.py': 'e922cffd327295e574f919f2e9aa721052d2ede8cc906f4851dba963fdc07ba7',
        'review_board_compare.py': 'c676155828a31141bcd5f5c5be592fc0ed12808f38156398f7ed9fe22c93f504'},
    graph=R + '/stage3-prep/krk-half-graph.tsv',
    graph_sha256='d1360df93efb45070bf6165fac7969617e90042449f3f6f16f8af69697ae8ed2',
    graph_method='KRK half-board', source_identity='443117dacc17f82e',
    cli='/opt/homebrew/bin/agy', reviewer='gemini', model='gemini-4-carbon-high', effort='high', stages=3,
    proxy_allow=('googleapis.com', 'google.com'), expected_refusals=())
assert sys.argv[2] in ('runs', 'rehearsal')
if sys.argv[3] == 'blind':
    print(coordinator_run.blind(cfg, sys.argv[4], sys.argv[5], sys.argv[6]))
elif sys.argv[3] == 'compare':
    print(coordinator_run.compare(cfg, sys.argv[4], sys.argv[5]))
else:
    raise SystemExit('unknown step')
