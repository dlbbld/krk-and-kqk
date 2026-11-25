from pathlib import Path
import shutil
local=Path.cwd()/'target/independent-krk-half-gemini-2026-11-18'
r=Path('/home/danie/independent-reviews/gemini-2026-11-18-krk-half')
shutil.copyfile(local/'packet/02-measure.md',r/'work/02-measure.md')
prompt='''Your independent artifacts and separately identified selector correction are frozen. Read /work/02-measure.md, which supplies the measurement requirements. No author source, results, explanations or intended resolutions are available. Keep all existing artifacts unchanged. Prepare an independent generic measurement harness for both the frozen original selector and its separate revised version, labelling their different scopes. Do not silently repair either selector.

OPERATIONAL CHECKPOINT: implement the harness and run only bounded smoke checks and positive/negative controls now. STOP BEFORE full-domain enumeration, so the exact harness can be frozen and committed first. Save run-plan.md with the exact full command, estimated memory, bounded resource/cache strategy and output paths. Provide incremental per-start output and progress logs, machine-readable exact totals and replayable witnesses. Every permitted White choice and Black reply must be included, with method memory. Test failed-choice propagation, illegal/missing moves, instruction gaps, one-move claims, phase-result and continuation mismatches independently of chess outcome, both-turn board repetition across distinct method states (second versus third occurrence), cycles and the fifty-move boundary. Test cached ancestors and any pruning/eviction so audit events and failures cannot disappear or inherit another start's prefix. A failing/incomplete run has undefined all-start maximum and mean. Retain exact integer sums and denominator. A full paired-state author comparison will follow only after independent measurement is frozen; do not fetch or anticipate author data.

Save controls and their outputs, source hashes, a measurement access addendum and preparation report. Do not delegate, browse or switch models. No clarification is available; preserve uncertainty as a finding. Stop with source ready for the coordinator to freeze before full execution.'''
(local/'measurement-preparation-prompt.txt').write_text(prompt)
print('Measurement prompt staged; not launched.')
