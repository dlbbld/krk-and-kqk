from pathlib import Path
import json,shutil,gzip,hashlib,subprocess
repo=Path.cwd(); local=repo/'target/independent-kqk-knight-follow-gemini-2026-11-18'
r=Path('/home/danie/independent-reviews/gemini-2026-11-18-kqk-knight-follow')
e=repo/'decisions/evidence/gemini-kqk-knight-follow-review-2026-11-18'
for label in ('full-independent','frozen-controls'):
 assert json.loads((e/label/'status.json').read_text())['exit_code']==0
 subprocess.check_call(['git','cat-file','-e','HEAD:'+str((e/label/'manifest.json').relative_to(repo))])
out=r/'work/independent-results';out.mkdir(exist_ok=False)
for label in ('full-independent','frozen-controls'):
 for p in (e/label).rglob('*'):
  if p.is_file():
   dest=out/label/p.relative_to(e/label);dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,dest)
(out/'input-hashes.json').write_text(json.dumps({p.relative_to(out).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in out.rglob('*') if p.is_file()},indent=2))
(local/'independent-assessment.txt').write_text("""The coordinator executed your exact committed checker and unchanged frozen selector in a network-disabled environment with a 6 GiB address-space limit. The full run and the rerun of your 11 controls are complete and committed. Their original outputs, per-start records and source identities are now under /work/independent-results. No author code, results, graph, prior reviews or intended interpretations are supplied.

Read the actual outputs and write measurement.md and independent-measurement-assessment.md. Give the exact scope, success/failure/audit counts, integer sum and denominator, maximum, rational mean and draw-check completeness. Reconcile ALL SIX ORIGINAL findings in reading.md and all three wording points, using stable identifiers; reading-addendum.md's item 5 changed topic, so explicitly also address the original phase-four header/lock-square observation and original finding 6. Distinguish hypothetical unreachable concerns, valid permitted choices, ordinary chess or reviewer coding mistakes, confirmed instruction defects and remaining editorial observations. Preserve the original files. Do not infer practical usability or apply proposed wording changes.

Replay the independent longest witness with the frozen selector and ordinary chess, saving replay-independent.py and replay-independent.json. Verify every recorded White choice, Black reply, method memory, length and final checkmate. Report any limitation the summary or harness cannot establish. A witness replay supports that witness, while universality comes from the complete measurement. Save access-assessment.md, then STOP. This completes the independent assessment; author comparison follows only AFTER these artifacts are frozen. No further full enumeration, new selector changes, browsing, delegation or model switch. Save reports incrementally and finish these deliverables in this turn.""")
print('Supplied only committed independent measurements and controls for assessment.')
