# Grok KQK cage-knight first-stage receipt

Received source/reading/access snapshot commit:
`b1768523d1cd97235047d67dae436927449d6977`.
Candidate instruction/source commit: `269baeaec63e8bda4b00f47995ec394b0c8ea486`.
Candidate runtime source identity: `01a53fb57392c40c`, unchanged in this review.
Independent selector raw SHA-256:
`9fd13a5a4dea8d81d0a52d3d52149dbfdd61a48107654a4a3f4c64e181c85fc6`.
Codex, 2026-10-20. Declared-reading/source inspection only; no selector execution,
patched production build or exhaustive measurement is described here.

## GK1 — Queen-wall definition

Grok chose queen rank/file, with next to meaning distance exactly one. It
regarded the absence of an explicit wall definition as a real choice. Source
spot-checks match that reading. This is retained wording feedback, not an
adopted instruction change.

## GK2 — K2/F3 branch timing differs from Gemini

Grok stores a deferred final-cage test and resolves it after Black's reply.
Gemini tests after White's move. Preserve both original choices for measurement;
do not silently align them or infer a reachable failure from the difference.
No additional playing condition or correction is proposed or adopted here.

## GK3 — Nearest edge and rule-level examples

Grok chooses every tied nearest edge to the queen and an orthogonal one-square
step. Its alternative considers only the edges of Black's corner. The supplied
Qd4/Ka8 example assumes phase-three continuation memory without a full preceding
method line, so does not yet establish a reachable failure.

## Other declared readings and limits

K1/F3 require a valid cage before and after the move. Crossing means passing
strictly over the line; separate cage conditions exclude landing on it. The
final cage is derived from the two-square Black mobility test, with finishing
squares/rectangle remembered during phase four. M2 plays the fixed mating-square
move, reporting rather than filtering out a nonmate. Missing moves remain gaps.
These are source spot-checks, not an exhaustive author-code comparison.

The source parses without execution. Reported tests, geometry/uniqueness claims
and model/tool identities remain reported evidence. Access history discloses
loaded metadata and unknown pre-session history; no complete trace was supplied.
The received inputs match the frozen packet at both reported locations.

Permanent artifacts, exact hashes, findings and next steps are in
`decisions/kqk-cage-knight-independent-2026-10-20.md`. TASKS.md records the pending
measurement of each unchanged selector and later comparison. Next send only
the existing measurement prompt, preserving separate reviewer choices and inputs.
No AI play establishes human usability or the fifty-move claim at this stage.
