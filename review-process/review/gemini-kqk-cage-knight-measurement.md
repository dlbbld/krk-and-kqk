# Gemini KQK cage-knight completed measurement

Received artifact/trace snapshot commit:
`e12127ef2a58823f6bd70466449647f96d519b02`.
Receiver checker commit: `b7a2d98b6f40e660e25bce83f806419dcfe8dbe2`.
Candidate instruction/source commit: `269baeaec63e8bda4b00f47995ec394b0c8ea486`.
Runtime source identity: `01a53fb57392c40c`, unchanged during this review.
Codex, 2026-10-20. Frozen independent selector, not a patched method build.

## GM1 — Primary result confirms previous controller figures

Gemini reports all 144,508 starts mating, maximum 33 White moves and mean
560,577/36,127, matching the author controller. Original first-stage hashes
are unchanged. Final harness raw SHA-256 is
`a066916f600b1e01a4c84df1017db078485643ad30589d51cfe0cb5844cdd191`;
it matches the log and machine result. Prior failed harness-control attempts
remain retained; they were fixture errors, not method failures.

Raw logs, result, stage-two access addendum and two available session JSONL
traces are preserved. Trace collection does not certify a fully audited input
history or host isolation. Aggregate graph coverage/counts were not rerun by
the receiving assistant.

## GM2 — Independent receiving checks pass at their scope

The 33-move example replays every move, rule label and complete candidate list
against the unchanged selector, ending in mate without a board repeat. The
length and initial-rule distributions have consistent totals and exact mean.
All nine supplied history-evaluator controls reproduce. All 896 recognized
legal final-cage placements with CONT_M1 were checked; all 16 M2 terminal
positions give the prescribed actual mate.

## GM3 — Conditional graph-analyzer limitation

The supplied controls exercise a different evaluator from the full-domain
graph analyzer. Synthetic nonconsecutive White/Black third-occurrence paths
are still called successful by the graph analyzer, which detects second
occurrences but hardcodes its returned threefold counters to zero.

For the actual reported acyclic graph, zero second occurrences on both turns
excludes threefold independently. This limitation does not demonstrate an
actual draw or defeat the primary result, but must not be described as a
general successful test of the production analyzer on repeating histories.
No silent harness repair or replacement run was adopted.

## GM4 — Incorrect ancillary alternative-reading claim

The report's 40 alleged legal table-only extra starts use Black on the third
cage-lock strip square, such as Qd2 versus Kc1. That is already check to Black.
Every one of the 448 geometric extra placements tested has opposite-check
status; zero are legal White-to-move starts. This invalidates that ancillary
counterexample claim, not the main run under the frozen chosen interpretation.
Preserve the original and issue any corrected explanation as a separate addendum.

Permanent artifacts, exact identities, scope and reproduction are in
`decisions/kqk-cage-knight-independent-2026-10-20.md`. A diagnostic note is
prepared locally and has not been sent by a tool. TASKS.md retains Grok's
pending independent measurement and later comparison/wording work. No playing
instructions or controller changed; human usability remains a separate question.
