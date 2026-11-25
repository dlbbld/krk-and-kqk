from pathlib import Path
import json,hashlib,gzip,shutil,zipfile
repo=Path.cwd();local=repo/'target/independent-krk-half-gemini-2026-11-18'
r=Path('/home/danie/independent-reviews/gemini-2026-11-18-krk-half')
assert (repo/'decisions/evidence/gemini-krk-half-review-2026-11-18/independent-assessment/manifest.json').exists()
dest=r/'work/author-comparison';dest.mkdir(exist_ok=False)
src=r/'author-comparison-only'
for name in ('03-author-source.zip','03-compare.md'):
 shutil.copyfile(local/'packet'/name,dest/name)
with zipfile.ZipFile(dest/'03-author-source.zip') as z:z.extractall(dest/'source')
data=(src/'author-graph.txt').read_bytes()
(dest/'author-graph.tsv.gz').write_bytes(gzip.compress(data,mtime=0))
for name in ('build-identity.json','build.log'):shutil.copyfile(src/name,dest/name)
manifest={p.relative_to(dest).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in dest.rglob('*') if p.is_file()}
(dest/'input-hashes.json').write_text(json.dumps(manifest,indent=2))
(local/'comparison-preparation.txt').write_text('''Your initial reading, all independent selector versions, exhaustive measurements and independent measurement assessment are frozen before this first author disclosure. This is now the code-aware comparison stage, not a new independent reading. Read /work/author-comparison/03-compare.md. The exact candidate's committed source and the coordinator's source-verified production graph are now supplied under /work/author-comparison. The build identity and build log record the WSL build. No prior reviewer report is supplied.

Implement a complete paired-state comparator against your corrected frozen krk_v3.py (and report the earlier versions' known differences separately). The authoritative author graph contains every root and reachable method state; its source header must match build-identity.json. Your own graph-metadata export contains only a 500-node sample, so it is NOT sufficient for equivalence. Traverse all author/independent paired states from every legal start, comparing all White candidates, selecting rules, every legal Black reply and their successor memories. Compare behaviors across representations rather than assuming identical memory layouts. Keep both implementations unchanged. Do not infer equivalence from aggregate or per-start lengths alone. Also compare each independently measured L(s) against its author root value.

Save comparison.py, actual positive/negative controls, comparison-plan.md and an access addendum naming the first author exposure. Controls must detect missing/extra White choices, an omitted Black reply, wrong successor memory and wrong root correspondence; include manoeuvre and direction branches. Run bounded controls now. STOP before the full comparison so source can be frozen and committed. The coordinator will run it immediately after validation. Full comparison must output comparison-summary.json with complete coverage/mismatch counts and comparison-states.jsonl (all paired records, or all mismatches with an exact command to regenerate full records). If using mismatch-only output, state that explicitly. Do not return a final equivalence verdict until the full run actually finishes.

Use the already supplied graph and frozen selector directly; avoid rebuilding Rust or redoing exhaustive measurements. Write source incrementally, keep controls bounded, and make a practical full-run command. Do not browse, delegate or switch models. Preserve independent findings and distinguish instruction uncertainty, reviewer coding errors and actual project differences.''')
print('Code-aware inputs prepared after frozen independent assessment.')
