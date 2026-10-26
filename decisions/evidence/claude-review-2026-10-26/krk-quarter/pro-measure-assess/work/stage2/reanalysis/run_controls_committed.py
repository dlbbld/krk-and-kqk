"""Reanalysis R2: execute the *committed* control definitions
(stage2/controls/run_controls.py, sha256 b9f54e59...) without modifying them.
The committed file's main() would overwrite the original controls_result.json
(produced by an earlier, uncommitted version of run_controls.py); this wrapper
calls the same CONTROLS / run_one / hook_identity and writes to a separate file.

  PYTHONPATH=<python-chess> python3 /work/stage2/reanalysis/run_controls_committed.py
"""
import hashlib
import json
import os
import sys

CTRL = '/work/stage2/controls'
sys.path.insert(0, '/work/stage2/harness')
sys.path.insert(0, CTRL)
import run_controls as rc  # noqa: E402

h = hashlib.sha256(open(os.path.join(CTRL, 'run_controls.py'), 'rb').read()).hexdigest()
print('run_controls.py sha256', h)
results = [rc.run_one(*c[:3], c[3]) for c in rc.CONTROLS]
hid = rc.hook_identity()
for r in results:
    print(('PASS ' if r['pass'] else 'FAIL ') + r['control'], r['hW'], r['flags'],
          r.get('brute', {}).get('first3_sides', ''), r['problems'])
    for k, v in r.items():
        if k.startswith('witness_'):
            print('    ', k, ':', v)
for x in hid:
    print(('PASS ' if x['identical'] else 'FAIL ') + 'hook identity ' + x['fen'])
ok = all(r['pass'] for r in results) and all(x['identical'] for x in hid)
print('ALL CONTROLS PASS' if ok else 'SOME CONTROLS FAILED')
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'controls_committed_result.json')
with open(out, 'w') as f:
    json.dump(dict(run_controls_sha256=h, controls=results, hook_identity=hid, all_pass=ok),
              f, indent=1, default=str)
sys.exit(0 if ok else 1)
