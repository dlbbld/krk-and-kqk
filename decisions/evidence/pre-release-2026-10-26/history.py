"""Run the committed acyclic-board-history library on all six retained graphs.

The source checkout is the isolated, committed candidate. Graphs were exported
by that candidate, and both identities are retained in the verification record.
No rule label or phase/context approximation is used to identify a chess board.
"""
from collections import defaultdict
import datetime
import hashlib
import json
from pathlib import Path
import sys
import time

ROOT = Path('/home/danie/codex-verification/pre-release-36b4601')
sys.path.insert(0, str(ROOT / 'tools/checks'))
from acyclic_board_history import controls, repetition_groups
from exit_state_check import Pos

OUT = ROOT / 'target/pre-release-results'
result = {'started_utc': datetime.datetime.now(datetime.timezone.utc).isoformat(),
          'controls': controls(), 'methods': {}}
for name in ('krk-half', 'krk-half-optimized', 'krk-quarter',
             'kqk-knight-approach', 'kqk-half', 'kqk-quarter'):
    start = time.monotonic()
    path = ROOT / 'target/pre-release-graphs' / (name + '.tsv')
    positions, lengths, children = [], [], []
    white, black = defaultdict(dict), defaultdict(dict)
    roots = 0
    with path.open() as stream:
        for line in stream:
            f = line.rstrip('\n').split('\t')
            if f[0] == 'source':
                assert f[1] == '228c59ff10688b16'
            elif f[0] == 'node':
                index = int(f[1])
                assert index == len(positions) and f[3] == '0' and f[4] != '-'
                p = Pos.from_fen(f[5])
                positions.append(p)
                lengths.append(int(f[4]))
                children.append(set())
                white[p.wk, p.wp, p.bk][index] = children[index]
                roots += f[2] == '1'
            elif f[0] == 'edge':
                parent = int(f[1])
                p = positions[parent].after(f[3])
                targets = black[p.wk, p.wp, p.bk].setdefault(parent, set())
                if f[5] != '-':
                    child = int(f[5])
                    children[parent].add(child)
                    targets.add(child)
    order = sorted(range(len(positions)), key=lambda i: -lengths[i])
    assert all(lengths[parent] > lengths[child]
               for parent, targets in enumerate(children) for child in targets)
    checked = {'white': repetition_groups(children, white, order),
               'black': repetition_groups(children, black, order)}
    checked['passed'] = all(row['groups_with_a_third_visit_on_one_path'] == 0
                            for row in checked.values())
    checked.update(states=len(positions), legal_starts=roots,
                   graph_sha256=hashlib.file_digest(path.open('rb'), 'sha256').hexdigest(),
                   seconds=round(time.monotonic() - start, 3))
    result['methods'][name] = checked
    (OUT / 'all-method-board-history.json').write_text(json.dumps(result, indent=2) + '\n')
    print(name + ': ' + json.dumps(checked), flush=True)
result['passed'] = all(row['passed'] for row in result['methods'].values())
(OUT / 'all-method-board-history.json').write_text(json.dumps(result, indent=2) + '\n')
raise SystemExit(0 if result['passed'] else 1)
