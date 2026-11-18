"""Provide only the frozen comparison execution to the same reviewer."""
from pathlib import Path
import json,hashlib,shutil
repo=Path.cwd();local=repo/'target/independent-krk-half-gemini-2026-11-18'
r=Path('/home/danie/independent-reviews/gemini-2026-11-18-krk-half')
e=repo/'decisions/evidence/gemini-krk-half-review-2026-11-18'
label='full-comparison'
src=e/label
assert (src/'manifest.json').exists()
assert json.loads((src/'status.json').read_text())['exit_code']==0
dest=r/'work/comparison-results';dest.mkdir(exist_ok=False)
for p in src.rglob('*'):
 if p.is_file():
  out=dest/p.relative_to(src);out.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,out)
(dest/'input-hashes.json').write_text(json.dumps({p.relative_to(dest).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in dest.rglob('*') if p.is_file()},indent=2))
(local/'final-assessment.txt').write_text('''The coordinator has executed your frozen committed comparator. Its actual retained outputs, source identity and execution status are now in /work/comparison-results. Inspect them and complete the review now. Keep all frozen selectors and reports unchanged. Write comparison.md and final-review.md, a final access addendum, and a rule-labelled longest-game.pgn generated from your corrected independent longest witness. Verify the PGN is legal and ends in mate; preserve the small conversion/check script. The PGN is a witness, not a separate exhaustive test.

The final review must begin with candidate commit 8cd7d8c8a512ec7efbe200151825634d2599ccd5 and runtime source identity f22ca3c8c77ccf8d. Give separate verdicts for understanding, independent play/derivation, and readability/player obligations. Cite actual complete-comparison coverage/mismatch counts and exact all-start sum, denominator, maximum and mean. State precisely whether the full traversal compares every allowed White choice, every legal Black reply, terminal outcome and successor memory, not only per-root lengths. Report every remaining difference or limitation honestly. Retain the initial 10 findings and 3 wording points' dispositions, distinguish your own implementation/measurement/chess errors, and give concrete unadopted editorial suggestions for genuinely remaining wording observations. Do not propose new method rules to repair a reviewer bug.

Correct these factual overstatements in the final report without changing frozen earlier artifacts: the live Gemini workspace retains provider networking (filesystem/PID isolated, URL/MCP denied); ONLY the coordinator's frozen-program executions are network-disabled. Your access-assessment.md incorrectly called the live workspace network-disabled. A single replay verifies that witness, not universal success; universality comes from the complete graph. The method permits choices, so do not describe it as deterministic. No human usability experiment establishes that no player could be misled. The 240 twofold flags mean a second occurrence is reachable somewhere in the permitted tree, not necessarily on a longest line. Initial Phase 0 starts do not all enter Phase 2. Use execution logs for timings and peak RSS (Linux ru_maxrss/1024 in MiB), not inconsistent prose estimates. Explain that 18.1436 is the mean of per-start WORST permitted line lengths, not average game length under human/random play. Use the exact quoted instructions for wording suggestions, not loose quotations from your harness dictionary.

State practical usability is untested. This is development review evidence for this exact candidate, not certification of publication readiness. Keep comparison code separate from independent derivation. Finish all final deliverables in this turn; do not launch background work or leave a next-stage plan instead of the report. No browsing, model switch, delegation or new optimizations. Record the final inputs/hashes and completed status.''')
print('Prepared final assessment with frozen comparison outputs.')
