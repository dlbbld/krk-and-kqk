"""Coordinator metadata completion after Argon quota interruption; no reviewer-source edits."""
import datetime
import hashlib
import json
from pathlib import Path

base=Path('/home/danie/independent-reviews/gemini-2026-10-26-2d007c8')
coord=base/'coordinator/kqk-quarter';work=base/'work/kqk-quarter/reading'
meta=json.loads((coord/'measurement-audit-preparation-access.json').read_text())
assert meta['exit_code']==3 and meta['frozen_inputs_unchanged']
stderr=(coord/'measurement-audit-preparation-stderr.log').read_text()
assert 'Individual quota reached' in stderr
controls=json.loads((work/'measurement/controls_output_v3.json').read_text())
assert controls['all_controls_passed'] and controls['total_controls']==8
assert (work/'audit-cache-correction.md').is_file()
source_names=['measurement/harness.py','measurement/controls.py','measurement/controls_output_v3.json',
    'measurement/measurement-plan.md','measurement/audit-cache-correction.md','audit-cache-correction.md']
digests={('/work/'+name):hashlib.sha256((work/name).read_bytes()).hexdigest() for name in source_names}
record={'stage':'coordinator-readiness-after-reviewer-quota-interruption',
    'timestamp_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
    'full_run_started':False,'readiness_author':'Coordinator, not Gemini',
    'reviewer_model':'gemini-4-argon-high','reviewer_effort':'high','flash_fallback':False,
    'reviewer_interruption':'CLI exit 3, provider HTTP 429 individual quota; source, 8 controls and correction report saved, final readiness/access addendum unfinished',
    'coordinator_changes':'No selector, harness, controls or playing instruction edited. Only this readiness metadata and dated access note added.',
    'author_code_exposed':False,'harness_and_control_files':digests,
    'commands':{'control_command':'python3 /work/measurement/controls.py',
      'intended_full_run_command':'python3 /work/measurement/harness.py --full --progress-every 10000 --max-cache-entries 20000 --save-per-start /work/measurement/full_per_start_audit.jsonl --output-json /work/measurement/full_results_audit.json > /work/measurement/full_run_audit.stdout.log 2>&1'}}
path=work/'measurement/coordinator-audit-ready.json';assert not path.exists();path.write_text(json.dumps(record,indent=2)+'\n')
note=work/'measurement/coordinator-access-after-quota.md';assert not note.exists()
note.write_text('# Coordinator access after Argon interruption\n\nDate UTC: '+record['timestamp_utc']+'\n\n'
    'Gemini stopped with provider quota HTTP 429 after saving the audit-clean memo correction, '
    'eight passing controls, smoke output and correction report. It did not finish readiness '
    'or the requested final access addendum. Original streams, partial versions and stale '
    'measurement-ready.json copies remain intact. This note and coordinator-audit-ready.json '
    'are coordinator additions, not reviewer attestations. No model call, selector/harness '
    'edit or author-code disclosure occurred while completing this metadata. The measured '
    'source must be committed and controls rerun before any full traversal. Gemini assessment '
    'and author-code comparison remain pending until Argon access returns.\n')
folder=Path(__file__).parent
freezer=(folder/'freeze-agy-measurement-prep-v4.py').read_text()
freezer=freezer.replace("ready_paths=sorted(work.rglob('measurement-ready.json'));assert ready_paths", "ready_paths=[work/'measurement/coordinator-audit-ready.json'];assert ready_paths[0].exists()")
freezer=freezer.replace("'readiness':ready,'files':files", "'readiness':ready,'readiness_author':'Coordinator after Gemini quota interruption','reviewer_readiness_incomplete':True,'files':files")
(folder/'freeze-agy-measurement-prep-v4-coordinator.py').write_text(freezer)
print('Added coordinator-only readiness metadata; reviewer sources unchanged')
