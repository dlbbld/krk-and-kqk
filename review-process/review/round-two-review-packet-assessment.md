# Round-two review packet assessment

Reviewed commit: `d27da27238a54e090fc6b5c4178738c05f33329f`.
Runtime source identity: `3dff09a0c66ff190`, unchanged by this review.
Reviewer: Codex. Date: 2026-10-23. Branch: `further-ai-review`.

## Verdict

The current staged templates are a strong basis, with the principal lessons
from round one already incorporated. I recommend the focused changes below
and a separate Claude Code audit of the review protocol before issuing the
second-round packets. These are recommendations, not adopted prompt edits.
No playing instructions or production controller have been changed.

## What is already covered

`docs/litmus/01-implement.md` requires fresh isolated contexts, literal
implementation, every candidate of the first applicable rule, ties and
method memory, with no engine substitutes or added safeguards. It explicitly
forbids repairing genuine gaps, even if the invented instruction is disclosed,
and forbids treating a gap as ordinary rule inapplicability. Unexpected terminal
play is a DEEP RED instruction/continuation finding even when it is mate.
Player checks, calculations and remembered facts are requested separately from
machine success.

`docs/litmus/02-measure.md` freezes the selector, requires all starts, choices
and replies, checks repetition on actual board histories on both turns, keeps
chess success separate from instruction compliance, and requires harness
controls, identities and original logs. Failed or incomplete runs cannot
produce all-start maximum and mean figures.

`tools/prepare_independent_review.py` separates initial reading, measurement
and later source comparison. Initial inputs exclude author code, explanations,
prior reviews and measurements; both reviewers receive identical bytes.

## Recommendations

- **P1 — Separate substantive findings from the readability cap.** Stage one
  explicitly exempts DEEP RED findings from its three-wording-point limit,
  but should explicitly exempt every missing instruction, undefined lookup,
  materially different reading and unsupported playing assumption as well.
  Limit only optional readability observations. This is a potential ambiguity
  in the review request, not evidence that a current reviewer omitted findings.
- **P2 — Require an auditable interpretation account.** For each rule, ask
  for its condition, candidate set and tie handling, required memory, and
  result/continuation, with the supplied text supporting them. Account for
  any additional implementation filter, fallback or default. Distinguish
  ordinary chess mechanics from method choices and identify unresolved
  inferences rather than promoting them into instructions. The current prompt
  forbids invention but does not require this systematic accounting.
- **P3 — Bound stage-one checks.** Permit small local checks, but explicitly
  defer exhaustive censuses and extended game simulations until the initial
  artifacts are frozen and the measurement request is supplied. Save partial
  artifacts before long work or a blocker. The existing "Stop here" sentence
  separates deliverables but does not explicitly prevent exhaustive work during
  initial implementation. This addresses round one's prolonged initial runs.
- **P4 — Make stage-three completeness explicit.** The comparison request
  says to compare every candidate and equivalent memories. State directly that
  full equivalence requires coverage from every legal start through all
  reachable paired states, moves, replies and successor memories. Compare
  per-start lengths when available; aggregate counts, maximum and mean alone
  cannot establish behavioral equivalence. Any incomplete comparison retains
  its stated scope and is not a complete-equivalence verdict.

## Suggested Claude Code check

Ask Claude to audit the review procedure itself before launching Gemini and
Grok again. In particular, ask whether a reviewer could comply with these
prompts yet silently choose a missing table row, omit a permitted losing move,
invent a fallback, or report a mating run despite an unauthorized termination.
Require exact prompt quotations and concrete failure scenarios for proposed
changes. Challenge these recommendations as well; do not require agreement
or wording changes merely to produce findings. This meta-review may see the
project; it is not one of the isolated method readings.

## Verification and scope

Inspected the two stage templates, both packet builders, the coordinator
instructions and publication policy. Built all five staged packets in memory
from the reviewed commit. Each initial packet contains only `prompt.md` and
`instructions.md`, with the current plan, definitions and playing instructions.
The half-board corner-finish procedure is included. Later author sources and
comparison instructions remain outside the initial ZIPs. All six existing
instruction-packet tests pass.

No independent AI run or mathematical method verification was performed for
this assessment. Historical packets remain unchanged; future packets should
be generated anew from the committed revision selected for round two.
