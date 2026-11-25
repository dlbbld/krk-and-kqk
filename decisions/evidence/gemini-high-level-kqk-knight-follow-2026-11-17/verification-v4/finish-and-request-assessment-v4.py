"""One-shot coordinator: freeze independent results and request final Gemini prose."""
from pathlib import Path
import datetime, hashlib, json, shutil, subprocess, time
ROOT = Path('/home/danie/independent-reviews/gemini-high-level-2026-11-17-4f07431-kqk-knight-follow')
C = ROOT/'coordinator'
STATUS = C/'assessment-pipeline-status.json'
def now(): return datetime.datetime.now(datetime.timezone.utc).isoformat()
def save(stage, **extra):
    STATUS.write_text(json.dumps(dict(stage=stage, updated_utc=now(), **extra), indent=2)+'\n')
def main():
    save('waiting for exhaustive execution')
    while True:
        state=json.loads((ROOT/'full-v4/status.json').read_text())
        if state['status']!='running': break
        time.sleep(10)
    if state['status']!='completed' or state.get('exit_code')!=0 or not state.get('source_unchanged'):
        save('measurement failed; coordinator inspection required', measurement_status=state);return
    work=ROOT/'work'
    for name,h in state['source_sha256'].items():
        assert hashlib.sha256((work/name).read_bytes()).hexdigest()==h,name
    resultdir=work/'output/full-v4'
    summary=json.loads((resultdir/'summary.json').read_text())
    assert summary['is_complete'], 'incomplete enumeration'
    frozen=ROOT/'frozen-full-v4';frozen.mkdir(exist_ok=False)
    for name in ['per-start.tsv','reached.tsv','progress.json','summary.json','measurement.md']:
        shutil.copyfile(resultdir/name,frozen/name)
    for name in ['stdout.log','stderr.log','status.json','config.json']:
        shutil.copyfile(ROOT/'full-v4'/name,frozen/name)
    manifest=dict(frozen_utc=now(),source_commit=state['source_commit'],source_sha256=state['source_sha256'],
        files_sha256={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in frozen.iterdir() if p.is_file()})
    (frozen/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    prompt='''Your v4 verifier and controls were frozen in Git before coordinator execution, unchanged and with networking disabled. Its complete outputs are now READ-ONLY at /work/independent-results. These are YOUR independent program's outputs only. No author graph, implementation, results, comparison, other review or intended interpretation is supplied.

Complete the high-level review using your outputs and original packet. Inspect the result-table formats/counts, exact sum and nine-decimal mean, failure/gap/one-move/continuation/repetition fields. Replay the longest witness with your selector, resolving Black transitions AFTER pushing the Black reply, and verify legal moves, memory and mate. Do not run another exhaustive enumeration. Preserve all prior sources/reports/results. Save NEW final-measurement.md, final-measurement-assessment.md, final-text-gaps.md, final-companion-review.md, final-access.md.

Reassess preliminary wording and companion findings against the actual text and diagrams. Distinguish verified errors, unresolved questions, optional wording improvements and coverage suggestions. Correct factual mistakes/overstatements from initial reports. Do not invent findings to fill a category. For every suggested example, check legal start, active rule, moves and continuation with your frozen selector. Explicit timing or priority in instructions is not a gap merely because an example reinforces it. If you needed examples to understand something, preserve that experience while identifying whether the instruction itself was already explicit. Keep predicted reader burden distinct from verified facts and practical usability (untested). Report the four requested tasks with evidence and limitations.

Use actual elapsed time and worker RSS from summary/progress; the outer runner's peak_rss_kib is not the nested worker's peak. Earlier resource estimates are not measurements. In particular a claimed full state-space upper bound smaller than the number of unique starting states is not justified. Record this as one fresh Gemini 3.8 Flash High review, selected under the standing fallback because Argon quota was unavailable; no Argon derivation occurred for Knight Follow. The maximum was visible in the permitted longest-defence example; start count/mean were hidden. This is high-level, not a qualifying instruction-first publication review. Do not browse, delegate, switch models, inspect host data, change the method, or ask for intended resolutions. Save final reports and stop.
'''
    (C/'final-assessment-prompt.txt').write_text(prompt)
    base=json.loads((C/'base-command.json').read_text())+['--ro-bind',str(frozen),'/work/independent-results']
    cmd=base+['/agy','--conversation',(C/'conversation-id.txt').read_text().strip(),'--add-dir','/work','--sandbox','--mode','accept-edits','--disable-slash-commands','--model','gemini-3.8-flash-high','--effort','high','--output-format','stream-json','--print-timeout','0','--print',prompt]
    (C/'final-command.json').write_text(json.dumps(cmd,indent=2)+'\n')
    save('final written assessment running',source_commit=state['source_commit'])
    with (ROOT/'private/final-stream.jsonl').open('w') as out,(ROOT/'private/final-stderr.log').open('w') as err:
        p=subprocess.run(cmd,stdin=subprocess.DEVNULL,stdout=out,stderr=err)
    reports=['final-measurement.md','final-measurement-assessment.md','final-text-gaps.md','final-companion-review.md','final-access.md']
    for n,h in manifest['files_sha256'].items():assert hashlib.sha256((frozen/n).read_bytes()).hexdigest()==h,n
    save('assessment execution ended; inspect reports',exit_code=p.returncode,
        reports_present={n:(work/n).exists() for n in reports},frozen_results_unchanged=True)
if __name__=='__main__':
    try:main()
    except Exception as exc:
        save('pipeline error',error=repr(exc));raise
