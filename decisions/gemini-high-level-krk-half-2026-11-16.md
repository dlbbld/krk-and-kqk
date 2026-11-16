# Gemini high-level review of KRK half-board

**Status: initial independent implementation frozen; full measurement pending.**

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

Pending: freeze the independent source; execute all-start verification;
freeze reports and result tables; compare `per-start.tsv` and `reached.tsv`
with the author's graph; assess every finding without changing the adopted
method. No independent correctness or readiness verdict is claimed yet.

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
