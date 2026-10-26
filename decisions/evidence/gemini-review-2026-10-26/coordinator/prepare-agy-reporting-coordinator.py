"""Version the coordinator tools; never alter earlier retained scripts."""
from pathlib import Path

folder=Path(__file__).parent
source=(folder/'freeze-agy-measurement-prep.py').read_text()
source=source.replace("coord/'measurement-preparation-access.json'","coord/'measurement-preparation-followup-access.json'")
source=source.replace("target=parent/'measurement-preparation'","target=parent/'measurement-preparation-v2'")
source=source.replace("('measurement-preparation-access.json','measurement-preparation-stream.jsonl','measurement-preparation-stderr.log')", "('measurement-preparation-followup-access.json','measurement-preparation-followup-stream.jsonl','measurement-preparation-followup-stderr.log')")
source=source.replace('private-original-transcript-at-preparation-freeze.jsonl','private-original-transcript-at-preparation-v2-freeze.jsonl')
source=source.replace("parent/'reading-supplement/trace/public-transcript.jsonl'", "parent/'measurement-preparation/trace/public-transcript.jsonl'")
source=source.replace("'stage':'generic-measurement-preparation'", "'stage':'generic-measurement-preparation-v2-reporting-only'")
(folder/'freeze-agy-measurement-prep-v2.py').write_text(source)
runner=(folder/'run-agy-frozen-measurement-v2.py').read_text()
runner=runner.replace("/'measurement-execution-v2'","/'measurement-execution-v3'")
runner=runner.replace("('reading','reading-supplement','measurement-preparation')", "('reading','reading-supplement','measurement-preparation-v2')")
runner=runner.replace("manifests['measurement-preparation']", "manifests['measurement-preparation-v2']")
# Both independent control suites write the same fixed output filename.
# Preserve their preparation output; collect each committed rerun separately.
runner=runner.replace("if label=='controls' and method=='kqk-half':", "if label=='controls':")
(folder/'run-agy-frozen-measurement-v3.py').write_text(runner)
print('Created separate v2 freezer and v3 executor; earlier versions unchanged')
