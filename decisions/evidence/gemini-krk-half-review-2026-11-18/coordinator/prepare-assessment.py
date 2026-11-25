from pathlib import Path
import json,shutil,gzip,hashlib
repo=Path.cwd();local=repo/'target/independent-krk-half-gemini-2026-11-18'
r=Path('/home/danie/independent-reviews/gemini-2026-11-18-krk-half')
out=r/'work/independent-results';out.mkdir(exist_ok=False)
inputs={}
for label in ('full-original-v4','full-revised-v2-v4','full-corrected-v4'):
 run=r/'executions'/label
 assert json.loads((run/'status.json').read_text())['exit_code']==0
 assert (repo/'decisions/evidence/gemini-krk-half-review-2026-11-18'/label/'manifest.json').exists()
 d=out/label;d.mkdir()
 for name in ('summary.json','per-start.jsonl'):
  data=(run/'work'/name).read_bytes()
  target=d/(name+'.gz' if name.endswith('jsonl') else name)
  target.write_bytes(gzip.compress(data,mtime=0) if name.endswith('jsonl') else data)
  inputs[target.relative_to(out).as_posix()]=hashlib.sha256(target.read_bytes()).hexdigest()
 for name in ('stdout.log','stderr.log'):
  shutil.copyfile(run/name,d/name);inputs[(d/name).relative_to(out).as_posix()]=hashlib.sha256((d/name).read_bytes()).hexdigest()
(out/'inputs.json').write_text(json.dumps(inputs,indent=2))
(local/'independent-assessment.txt').write_text('''The coordinator executed your exact committed v4 checker and all three frozen selector versions in separate network-disabled environments. Their complete outputs and source identities have been frozen before any author access. Your own results are now in /work/independent-results, with summaries, losslessly compressed per-start records and original execution logs. No author code, graph, results or intended interpretation is supplied.

Read those actual outputs and save independent-measurement-assessment.md. Report each scope separately, universal success/failures, exact sums and denominator, maximum/mean with the defined scope, instruction audits and remaining verification limitations. Reconcile every initial finding (1–10) and the original three wording points using the supplied text, your original artifacts and your own results. Separate real instruction gaps, hypothetical states not shown reachable, explicit permitted choices, ordinary chess mistakes, reviewer coding errors and unresolved readability observations. Do not claim full-domain success for the original faulty selectors or claim human usability was tested. If an original allegation is retracted, explicitly say why and retain it historically. Do not repair the instructions or selectors.

Replay the corrected longest witness and representative failures from the earlier versions using ordinary chess and the exact corresponding frozen selector; save a small replay program and its output. Recheck one-move and phase/continuation findings from the actual summaries; identify any claim that the harness does not establish. Save an access addendum. Keep every existing artifact unchanged. This turn completes the independent measurement assessment only; author comparison follows AFTER this assessment is frozen. Save incrementally, no additional full enumeration, no external retrieval/delegation/model change. Stop when these reports and replay artifacts are written.''')
print('Supplied only frozen independent results for assessment.')
