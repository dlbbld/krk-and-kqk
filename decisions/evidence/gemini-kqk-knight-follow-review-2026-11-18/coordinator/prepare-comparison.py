from pathlib import Path
import json,hashlib,gzip,shutil,zipfile,subprocess
repo=Path.cwd();local=repo/'target/independent-kqk-knight-follow-gemini-2026-11-18'
r=Path('/home/danie/independent-reviews/gemini-2026-11-18-kqk-knight-follow')
e=repo/'decisions/evidence/gemini-kqk-knight-follow-review-2026-11-18'
assert (e/'independent-assessment/manifest.json').exists()
subprocess.check_call(['git','cat-file','-e','HEAD:decisions/evidence/gemini-kqk-knight-follow-review-2026-11-18/independent-assessment/manifest.json'])
dest=r/'work/author-comparison';dest.mkdir(exist_ok=False)
src=r/'author-comparison-only'
for name in ('03-author-source.zip','03-compare.md'):shutil.copyfile(local/'packet'/name,dest/name)
with zipfile.ZipFile(dest/'03-author-source.zip') as z:z.extractall(dest/'source')
data=(src/'author-graph.txt').read_bytes();(dest/'author-graph.tsv.gz').write_bytes(gzip.compress(data,mtime=0))
for name in ('build-identity.json','build.log'):shutil.copyfile(src/name,dest/name)
(dest/'input-hashes.json').write_text(json.dumps({p.relative_to(dest).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in dest.rglob('*') if p.is_file()},indent=2))
(local/'comparison-preparation.txt').write_text("""Your initial reading, independent selector, exhaustive checker, measurements and independent assessment are now frozen and committed. This is the first author-source disclosure and is a code-aware comparison, not another independent reading. Read /work/author-comparison/03-compare.md. This directory contains the exact candidate source, a source-verified complete production graph and WSL build identity/log. No prior reviewer report is supplied.

Keep your frozen selector unchanged. Implement comparison.py and actual positive/negative controls. Traverse every paired reachable state from EVERY independently enumerated legal start, comparing all White candidate variants, selecting rules, every legal Black reply, terminal results, successor boards AND successor method memories. Compare semantics across representations; don't assume identical raw memory names or initialization timing. Preserve every identical-move/different-memory candidate rather than choosing matching[0]. Check legal domain completeness, require the author graph's source identity to match build-identity.json, validate edge destinations and boards, and ensure no unreachable or unexamined author nodes are silently counted as coverage. Also compare every root L(s) from your independent measurements to its author root value. Do not infer equivalence from lengths alone.

Outputs must include comparison-summary.json and comparison-states.jsonl, either full paired records or ALL mismatches with an exact command to regenerate full records. Records include both memories, candidate sets, legal replies, each successor pair and mismatch kinds. Keep comparison coverage and mismatches distinct: follow common corresponding branches even when a memory or label discrepancy is found, and report any unpaired portions honestly. Full-run completeness must account for all roots, nodes, candidate variants, replies and successors; root iteration alone is insufficient.

Controls must invoke the real comparator to detect missing/extra White choices, omitted Black replies, wrong successor board or memory, wrong root/domain correspondence, wrong/missing source identity, and terminal inconsistencies. Include the phase-one reply-dependent continuation, phase-two skip, phase-three target-cage transition and phase-four king detour, and identical-move/different-memory variants. Run bounded controls, save comparison-plan.md and access-comparison.md, then STOP before the full run so this exact source can be committed. Use the supplied graph directly and the frozen selector; don't rebuild Rust or redo the independent exhaustive measurement. Keep all previous files unchanged, save source incrementally, and avoid unbounded probe loops. No browsing, delegation or model switch.""")
print('First author disclosure prepared after committed independent assessment.')
