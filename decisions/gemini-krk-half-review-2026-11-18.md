# Gemini independent KRK half-board review — 2026-11-18

**Status: in progress; no completed independent-review verdict.**

Candidate commit: `8cd7d8c8a512ec7efbe200151825634d2599ccd5`.
Associated runtime source identity: `f22ca3c8c77ccf8d`.
Branch: `codex/post-0.7.0`.

Daniel requested a fresh independent Gemini review, then interrupted and
resumed the coordinator after changing its model. No reviewer had been
launched before that interruption. The current method remains unchanged.

The [packet manifest](evidence/gemini-krk-half-review-2026-11-18/packet/manifest.json)
pins the exact committed instructions, templates and builder. The staged
builder's obsolete inclusion of the informal plan was corrected before export;
six instruction-export tests passed. The initial packet contains only the
starting domain, definitions, reading guidance and playing instructions,
including the Note convention. Explanations, companion, examples and results
are excluded. Later measurement and author-comparison inputs remain outside
the reviewer workspace.

The rechecked inventory lists Argon High and Flash High. Argon High returned
HTTP 429 (individual quota exhausted) before reading any files or producing
artifacts. The standing approved fallback, `gemini-3.8-flash-high`, runs with
explicit high effort. This is one review with an operational fallback, not
two independent reviews.

Linux AGY 1.4.7 runs in a fresh profile with only the existing OAuth token
copied; no previous conversations, project configuration or memories are
copied. The filesystem/PID namespace excludes Windows mounts, the host home
and repository. The [probe](evidence/gemini-krk-half-review-2026-11-18/isolation-probe.json)
and [environment record](evidence/gemini-krk-half-review-2026-11-18/environment.json)
retain the boundary and binary/library identities. Provider networking is
available; this is not network isolation. URL/MCP access is denied and project
retrieval is prohibited. Initial terminal execution is denied so that the
prose reading can be frozen before bounded implementation work.

The live WSL directory is
`/home/danie/independent-reviews/gemini-2026-11-18-krk-half`.
Its coordinator status file is live; repository snapshots are historical.
Credentials and private model reasoning are excluded from repository evidence.
The coordinator scripts and exact prompts are retained in the evidence tree.

The [initial prose account](evidence/gemini-krk-half-review-2026-11-18/reading-account/manifest.json)
is frozen before enabling terminal execution. It includes unverified alleged
stalemates and hypothetical boundary concerns, not established method failures.
The next prompt asks the same reviewer to implement literally and check its own
claims using ordinary chess mechanics, preserving corrections as a separate
erratum. No intended resolution or author evidence is supplied. The reviewer's
UTC date is November 17; the coordinator's Zurich review date is November 18.

The [complete first stage](evidence/gemini-krk-half-review-2026-11-18/first-stage/manifest.json)
retains the selector, four annotated games, player-burden predictions and
access addendum. Gemini independently retracted the alleged stalemates after
checking ordinary king attack geometry. Initial artifacts remain unchanged.
The coordinator found that `select_moves` defaults to rank play when both
directions are permitted. A separate reviewer correction and executable game
replay have been requested before measurement. This concerns the independent
implementation, not a correction to the adopted playing instructions.

The [selector revision and replay](evidence/gemini-krk-half-review-2026-11-18/selector-v2/manifest.json)
are frozen separately. The reviewer's direction control exposes both choices
with distinct successor memories. Its four-game replay reports correct moves
and two FEN transcription errors in Game 2, preserved in a separate erratum.
These are bounded reviewer checks, not exhaustive verification or a coordinator
rerun. The same isolated context is now preparing its measurement harness and
controls, with an explicit stop before full enumeration for a Git source freeze.

Pending: independently derived measurement with committed harness and
controls; frozen results; later full paired-state comparison and final Gemini
assessment. Practical usability remains untested. This review does not itself
clear the publication gate or adopt a playing-rule correction.
