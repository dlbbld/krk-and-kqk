from pathlib import Path
folder=Path(__file__).parent
source=(folder/'optimize-agy-quarter-measurement.py').read_text()
source=source.replace('measurement-preparation-followup-access.json','measurement-cache-preparation-access.json')
source=source.replace("label='measurement-cache-preparation'", "label='measurement-audit-preparation'")
start=source.index('command[-1]=(');end=source.index('\nrecord=',start)
prompt=(
    'Continue the SAME isolated Gemini 4 Argon HIGH review, never Flash. Your cache preparation '
    'has been retained before execution; no author code/results or other reviews have been exposed. '
    'This turn is ONLY a generic measurement-audit correction. Your own measurement-plan.md '
    'Transparent Disclosure 2 says a memoized winning subtree can discard descendant starred-rule '
    'or DEEP RED events because only local events are stored. Disclosure alone is insufficient '
    'for a complete audit. Preserve the current harness, controls, plan/readiness and outputs '
    'under distinct names. Do not change the frozen selector, candidates, move priorities, '
    'continuations, board-history/repetition or fifty-move evaluation. Correct only audit '
    'preservation under subtree memoization: either conservatively refuse to cache any subtree '
    'containing an audit event, or propagate all descendant events correctly. Keep bounded '
    'between-start eviction and per-start reporting. Explain the exact invariant. Add a small '
    'meaningful negative control where an initially winning ancestor has a starred-rule or '
    'continuation warning at a deeper descendant, and a later different start reuses that ancestor. '
    'Show the old harness loses the flag, while the corrected harness preserves it and agrees '
    'with uncached traversal; test both event types. Preserve failed controls and all versions. '
    'Run prior controls and explicitly limited smoke only. Do NOT run any full traversal or '
    'background full run. Save audit-cache-correction.md and access-audit-prep.md, update all '
    'measurement-ready.json copies, exact raw source hashes and NEW full output paths, '
    'full_run_started=false. If this needs more than a generic audit fix, report it instead '
    'of silently changing the playing algorithm. STOP after preparation; coordinator will '
    'inspect and commit exact sources before a separate full execution.'
)
source=source[:start]+'command[-1]='+repr(prompt)+source[end:]
source=source.replace("'incomplete_result_commit':commit", "'prior_preparation_commit':commit")
(folder/'fix-agy-quarter-audit.py').write_text(source)
freezer=(folder/'freeze-agy-measurement-prep-v3.py').read_text()
freezer=freezer.replace('measurement-cache-preparation','measurement-audit-preparation')
freezer=freezer.replace("target=parent/'measurement-preparation-v3'", "target=parent/'measurement-preparation-v4'")
freezer=freezer.replace('private-original-transcript-at-preparation-v3-freeze','private-original-transcript-at-preparation-v4-freeze')
freezer=freezer.replace("parent/'measurement-preparation-v2/trace/public-transcript.jsonl'", "parent/'measurement-preparation-v3/trace/public-transcript.jsonl'")
freezer=freezer.replace('generic-measurement-preparation-v3-cache-bound','generic-measurement-preparation-v4-audit-preservation')
(folder/'freeze-agy-measurement-prep-v4.py').write_text(freezer)
runner=(folder/'run-agy-frozen-measurement-v4.py').read_text().replace('measurement-execution-v4','measurement-execution-v5').replace('measurement-preparation-v3','measurement-preparation-v4')
(folder/'run-agy-frozen-measurement-v5.py').write_text(runner)
freeze=(folder/'freeze-agy-execution-v4.py').read_text().replace('measurement-execution-v4','measurement-execution-v5')
(folder/'freeze-agy-execution-v5.py').write_text(freeze)
print('Created separate quarter audit-preparation and v5 execution tools')
