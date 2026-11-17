# Gemini high-level review of KRK half-board

**Status: exhaustive execution and comparison passed; Gemini's final assessment pending.**

Daniel requested pulling the active branch, preparing the packet and starting
this review on the Windows notebook on 2026-11-16. The fast-forward pull reached
candidate `8d74408` on `codex/post-0.7.0`. No method changes are part of this run.

This follows the [high-level review procedure](../docs/high-level-review.md).
It includes explanations and the illustrated companion and does not count as
an instruction-first publication review.

## Inputs and identity

The [packet manifest](evidence/gemini-high-level-krk-half-2026-11-16/packet-build/manifest.json)
records the full candidate commit, source and packet hashes, exact removals,
builder identity and graph identity. The coordinator regenerated the author's
KRK half-board graph from that committed source before building the packet.
The graph and its figures remain outside the reviewer workspace.

The reviewer receives only the 54 files under the retained packet folder:
method document, prompt, illustrated companion, diagrams and annotated games.
The packet builder removes measurement and implementation sections, rewrites
external project links and checks for leakage of measured figures. The ordinary
python-chess 1.11.2 library supplies chess mechanics only.

## Reviewer and boundary

The installed inventory lists `gemini-4-argon-high`, requested with explicit
high effort. The session uses the previously verified Linux AGY binary under
Ubuntu/WSL. Its hash and library hashes are in the
[environment record](evidence/gemini-high-level-krk-half-2026-11-16/environment.json).
No fallback model has been requested at this checkpoint.

A fresh profile receives only the existing OAuth sign-in token, with no old
history, memories, configuration or project data. Credentials and raw private
model reasoning stay outside retained repository evidence. Read-only mounts
protect the packet and chess library; the reviewer writes its own outputs in
an otherwise isolated workspace. The
[isolation probe](evidence/gemini-high-level-krk-half-2026-11-16/isolation-probe.json)
confirms that Windows mounts, the host home and repository are unavailable.
Filesystem and PID namespaces are isolated. Provider networking remains
available; URL and MCP permissions are denied and browsing is prohibited.
This is not a claim of network isolation.

The local run directory is
`/home/danie/independent-reviews/gemini-high-level-2026-11-16-8d74408-krk-half`.
Its `coordinator/status.json` reports the live execution state. The retained
[launch record](evidence/gemini-high-level-krk-half-2026-11-16/status.json) is a
snapshot, not a live status indicator. The
[operational prompt](evidence/gemini-high-level-krk-half-2026-11-16/launch-prompt.txt)
contains no method clarification or measured result.

## Execution checkpoints

The first execution requests the independent reading, access record,
implementation, verification program, initial companion/text findings and
full-run plan. Bounded smoke checks and example replay are permitted. It must
stop before exhaustive enumeration so the coordinator can freeze and retain
the exact reviewer source in Git, as required by the existing reproducibility
procedure. Resume the same isolated context afterward for the exhaustive run.

Remaining work is tracked in the latest checkpoint below. No publication
readiness verdict is claimed by this development review.

## Initial checkpoint, 2026-11-17

The initial execution completed successfully at 2026-11-16 22:27 UTC. Gemini
saved its implementation, verification program, reading, access record,
companion review, text findings and run plan. The
[initial snapshot](evidence/gemini-high-level-krk-half-2026-11-16/initial-implementation/manifest.json)
freezes all eight artifacts before exhaustive execution. Every original packet
file still matches its recorded hash. The retained access-event export contains
tool metadata and omits model response/reasoning text. Observed tools were
read_file, write_file, edit_file and run_command.

Gemini reports passing bounded checks of the worked examples, companion games
and diagrams. Its initial text findings include phase-one checkmates under
rules that prescribe a later Black reply. These are reviewer findings pending
assessment; neither their proposed wording nor any method change is adopted.

Before full execution, the coordinator identified verification-program issues
requiring a reviewer follow-up: failure/repetition/fifty-move accounting,
failure witnesses, independently derived count reporting, empty move-set
exports, progress/resource handling and missing negative controls. The original
program and findings remain frozen; no author implementation, graph, measured
figures or intended method resolutions are supplied in that follow-up.

## Verification follow-up frozen, 2026-11-17

The original snapshot was committed as `03f9e48`. The same Argon High session
produced a separate v2 measurement program and standalone controls; all eight
initial artifacts and every packet input remain byte-identical. The
[v2 manifest](evidence/gemini-high-level-krk-half-2026-11-16/verification-v2/manifest.json)
retains that revision, its prompt, access events and coordinator runner.

Gemini's five control suites passed. A separate coordinator rerun in a
network-disabled namespace also passed all five suites (12 positive/negative
controls), including failure propagation, continuation audits, both-turn
repetition and cycles, pruned/unpruned agreement, move-bound boundaries,
incomplete exports and undefined overall statistics. See the
[control replay](evidence/gemini-high-level-krk-half-2026-11-16/verification-v2/coordinator-controls.json).
The earlier examples and 200-start smoke check were also independently
[replayed by the coordinator](evidence/gemini-high-level-krk-half-2026-11-16/initial-bounded-replay.json).

During its own controls Gemini found that its initial phase-one mate witnesses
were not mates: Black can play Kg8 after both cited checks. The v2 controls
record that correction. Preserve the initial finding as superseded for these
witnesses, pending the complete continuation audit; do not change the method.

The resource figures in Gemini's follow-up are estimates, not measured full-run
results. Their cited smoke-state counts do not match the retained execution
output. Use the coordinator's actual execution logs and peak RSS for reporting.
Full execution uses the frozen v2 program with its original move selector,
networking disabled, reduced CPU priority and a 5.5 GiB address-space limit.

## Exhaustive execution and comparison, 2026-11-17

The v2 verifier was committed as `26af487` before execution. The coordinator
ran that exact source and the unchanged initial selector in a separate
network-disabled namespace. The source bytes were reconstructed from the
commit and checked again when recording the results. All source/input hashes
were unchanged after execution. See the
[frozen output manifest](evidence/gemini-high-level-krk-half-2026-11-16/full-v2/manifest.json)
and [measurement](evidence/gemini-high-level-krk-half-2026-11-16/full-v2/measurement.md).
The TSV files are retained losslessly as gzip files with raw-file hashes.

- Legal starts and universally mating starts: 175,168 each.
- Maximum permitted line: 37 White moves; mean per-start longest line:
  18.143610705 White moves.
- Reached method states: 313,336 White states and 70,616 Black states.
- Instruction gaps, one-move-rule violations, terminal/continuation mismatches,
  threefold repetition and cycles: none.
- Twofold board repetition is reachable from 240 starts; it is not a draw.

After freezing those outputs, the coordinator compared them with the author's
graph for candidate `8d74408`, runtime identity `e5b9fdf83240b99e`. The
[comparison](evidence/gemini-high-level-krk-half-2026-11-16/full-v2/comparison.json)
agrees on every starting position's longest line and permitted initial moves,
all 216,224 board/move pairs across 175,168 White-to-move boards, and all rule
numbers. This is the high-level board-projection comparison, not an equivalence
proof between the two implementations' remembered-state representations.

The longest-line and twofold-repetition witnesses were replayed with chess
mechanics and the frozen independent selector by the
[retained coordinator checker](../tools/checks/krk_half_high_level_witness_check.py),
committed as `76a92ae` before its recorded run; both
[passed](evidence/gemini-high-level-krk-half-2026-11-16/full-v2/witness-replay-checked.json).

The full computation took approximately 56 seconds. The worker was observed
using 630,288 KiB RSS during output writing; its peak was not captured. The
small `peak_rss_kib` value in the outer runner's raw status is a launcher
accounting limitation and must not be reported as the nested Python worker's
peak memory. The fixed address-space limit remained 5.5 GiB.

Only the reviewer's own frozen output files and execution log were supplied
back to the same Gemini session for final assessment. The author's graph,
figures and comparison were not supplied. Final assessment and disposition of
remaining wording/companion suggestions are pending. No method change is adopted.
