# Gemini/AGY independent KRK half-board review — 2026-11-01

**In progress: the initial prose account is frozen; independent implementation,
games, measurement and comparison are not complete. No review verdict or
publication-readiness result is claimed.**

Daniel requested this review through the Gemini command line and confirmed
KRK half-board using the existing AGY setup. The coordinator pulled
`codex/knight-push` before freezing inputs; it was already up to date.

## Frozen candidate and supplied inputs

- Instruction candidate: `6255fe187a0732a7cf51142f736231f7d09d9383`.
- Associated runtime identity: `c3c95484962c1848`, coordinator-only so far.
- Method: core KRK half-board; the optional optimization is outside this review.
- Supplied instruction SHA-256, UTF-8 LF:
  `ef657f657acda977c252396d5537e5a15bd202da9ed5aa2f609126884d09fc0c`.
- [Staged packet manifest](evidence/gemini-krk-half-review-2026-11-01/packet/manifest.json).
- [Frozen first prose account and access record](evidence/gemini-krk-half-review-2026-11-01/reading-account/manifest.json).

Only `instructions.md` and `prompt.md` were supplied as method inputs. The
excerpt includes Plan of play, definitions and playing instructions, excluding
explanations, examples and optional optimization. Later measurement/comparison
requests and author source remain coordinator-only and unmounted.

## Tool, models and isolation

The installed Windows AGY 1.4.12 lists Argon High and Flash High. Review
execution uses the previously verified Linux AGY 1.4.7 binary, SHA-256
`40349135371a8ed1f1af1e9f8b741de99174ae9fce6380b96c2d1f543480af7a`,
with explicit high effort and model IDs confirmed in its own inventory.

The generic Argon isolation probe succeeded. Its terminal could not see
`/mnt/c`. It also established that the nested terminal dropped the outer
PYTHONPATH; the actual review therefore has a read-only copy of ordinary
python-chess 1.11.2 inside its workspace. That library supplies mechanics only.

The actual Argon reading request returned an individual-quota error before
writing any reading artifacts, reporting a reset in about 35 hours. Daniel's
standing preference authorizes `gemini-3.8-flash-high` when Argon is unavailable.
The model handoff and all requested IDs/effort are retained; this is one review
with operational attempts, not two independent AI reviews.

An initial Flash attempt began enumerating board placements before saving its
first account, contrary to the bounded first-turn request. It was stopped and
is excluded as the qualifying first reading. Its original private logs and
workspace remain retained outside the repository. No finding or numerical
claim is adopted from that attempt.

The qualifying retry uses a fresh profile, project, context and filesystem/PID
namespace. Only the OAuth sign-in token was copied into the profile; previous
history, memory, knowledge items, configurations and other review workspaces
were not copied. No author checkout, Windows filesystem, other review or
cancelled-trial workspace is mounted. Credentials are excluded from evidence.

For the initial account turn, terminal execution, URL tools and MCP tools were
denied. The recorded tools are read_file and write_file. The account was frozen
before enabling bounded computation. During implementation, terminal access is
enabled inside the same namespace while the frozen account and initial inputs
are read-only. URL/MCP tools remain denied. Provider API networking is shared;
this is filesystem/PID isolation, not network isolation. Project retrieval is
prohibited and tool accesses are retained for audit.

## Initial prose account

Gemini Flash High saved `reading.md` and `access.md`. It gives a per-rule
account, terms, inferences, findings, wording points and an implementation plan.
It reports a claimed phase-two stalemate and concerns including references to
omitted optional rules and target definition scope. These remain **unvalidated
reviewer claims** at this checkpoint. The coordinator has not supplied a
resolution or author implementation. The original prose will remain unchanged;
any later coding/chess corrections require separate errata.

The [first-account snapshot](evidence/gemini-krk-half-review-2026-11-01/reading-account/manifest.json)
retains its exact artifacts and public conversation/tool trace with hashes.
Provider reasoning fields are omitted and account/credential data is excluded
or redacted. Raw originals remain private outside Git; public traces are not
claimed byte-identical to them. Available builtin skills are disclosed in
`access.md`; neither was activated or read.

## Remaining staged work

1. Complete and freeze the independent selector, API, bounded games, usability
   predictions and access addenda, preserving the initial account and any errata.
2. Supply only the measurement request. Freeze/commit the reviewer's harness
   before full execution; retain controls, failures, resource limits, original
   logs and every permitted-choice/reply result. Do not repair the method.
3. Freeze the independent measurement before exposing author code. Then compare
   paired candidate sets, replies and continuation memory, preserving all
   original findings and the distinction between chess success and compliance.

No adopted playing instruction has changed during this review. This is a
diagnostic development review, not evidence of practical usability.
