from pathlib import Path
import json,hashlib,shutil,subprocess
repo=Path.cwd();local=repo/'target/independent-krk-quarter-gemini-2026-11-18'
r=Path('/home/danie/independent-reviews/gemini-2026-11-18-krk-quarter'); e=repo/'decisions/evidence/gemini-krk-quarter-review-2026-11-18'
src=e/'full-comparison';assert json.loads((src/'status.json').read_text())['exit_code']==0
subprocess.check_call(['git','cat-file','-e','HEAD:decisions/evidence/gemini-krk-quarter-review-2026-11-18/full-comparison/manifest.json'])
dest=r/'work/comparison-results';dest.mkdir(exist_ok=False)
for p in src.rglob('*'):
 if p.is_file():
  out=dest/p.relative_to(src);out.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,out)
(dest/'input-hashes.json').write_text(json.dumps({p.relative_to(dest).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in dest.rglob('*') if p.is_file()},indent=2))
(local/'final-assessment.txt').write_text("""The frozen committed full comparator has completed. Its retained actual results, command and source identity are now in /work/comparison-results. The actual summary is /work/comparison-results/work/comparison-summary.json and its mismatch-only records are comparison-states.jsonl in the same directory. Inspect them and finish comparison.md, final-review.md and access-final.md. Include the v2 supplemental diagnostic and rule-3.4 cardinality counts, explicitly identifying them as the later code-aware audit that closes the original measurement reporting limitation; do not retroactively attribute them to the original independent sweep. Also save longest-game.pgn with each White move's exact selecting rule, plus a reproducible generator/check script verifying legality, selected candidates, complete move count and mate. Derive this game from your frozen independent longest witness, not a newly chosen author line.

Begin the final review with candidate commit c9922e39205d9abded8891f7731d46b849c5af11 and runtime source identity f22ca3c8c77ccf8d. Give separate verdicts for understanding; independent play and derivation; and readability/player obligations. Cite actual full-run and comparison coverage, exact sum, denominator, maximum, rational mean and every discrepancy by type. Full equivalence requires all roots, all reachable paired states, every candidate variant, legal Black reply, successor board/memory and terminal outcome, plus all root lengths. Distinguish rule-label formatting from actual selecting-rule differences; preserve any genuine discrepancy. Do not infer coverage from a single complete flag. Explain each final finding with concrete source or result evidence and limitations, preserving original observations and their dispositions.

Audit your own wording proposals before recommending them. A suggestion to add a move restriction, alter priority, omit a check, or recalculate fixed targets is not established as equivalent by passing the original method. Do not present such suggestions as approved changes. Numerical predictions about human speed or ease are untested; no practical usability experiment was conducted. The mean is the mean of per-start longest permitted lines, not average human or random game length. Do not call a method with permitted choices deterministic. Live Gemini had provider networking under filesystem/PID isolation; only coordinator frozen-program runs were network-disabled.

State clearly that this is development review evidence, not publication certification. Keep all frozen source and earlier reports unchanged, complete every final deliverable now, and stop. No new exhaustive run, method edits, browsing, delegation or model switching.""")
print('Supplied committed full-comparison outputs for final assessment.')
