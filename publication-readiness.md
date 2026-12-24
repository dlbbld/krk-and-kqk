# Publication readiness

**Status: RELEASE 1.0.0 READY FOR PUBLICATION.** Daniel's readiness decision of
2026-12-08 covers candidate `4bb074e3` only, as the
[completed report](decisions/readiness-1.0.0-2026-12-06.md) records. Later
scientific publication candidates need their own report. Ordinary
[software and research releases](RELEASING.md#release-scope) may carry
the published paper and books forward unchanged without a new certification.

Policy established by Daniel on 2026-10-07. The 1.0.0 candidate is the first
certified under this policy. Release 0.2.0 verification remains historical technical
evidence; it is not a completed publication-readiness review.

**Scope revised on 2026-10-29; framing approved on 2026-11-18.** Practical testing by chess players
and a mandatory human-practice record are no longer publication requirements.
Present the three article methods as explicit, step-by-step mating procedures
intended for human play, with computational verification of their mating
guarantees over the stated domain. Player-usability studies are outside the
publication scope, not an unfinished requirement. Do not require routine
"practical usability untested" disclaimers or substitute compulsory statements
about author testing or the absence of broader testing. Mention practical
experience only where relevant, describing what was actually done. Reader
feedback is welcome and may inform future revisions. Review concrete readability,
ambiguity, calculations, memory and other player obligations; support claims
with the appropriate evidence.

The other publication requirements remain in force.

## Review coverage through 6 December 2026

| Method | Independent AI reviews covering the current text |
| --- | --- |
| KRK half-board | [Gemini’s independent AI review](decisions/gemini-krk-half-shared-2026-12-06.md) of 6 December covers the reviewed text, including rule 1.2, “Reach the edge,” and the revised 2.R2 and 2.F2 conditions, at `ab28d64b`, with the shared checker: all 175,168 starts mated, the longest lengths agreed, including the 37-move maximum, and its selector matched the author’s program on every paired state. [Grok’s independent AI review](decisions/grok-krk-half-shared-2026-12-02.md) of 2 December covers the same instruction excerpt, byte for byte, with the shared checker: all 175,168 starts and their longest lengths agreed, including the 37-move maximum. Its comments on the companion are taken up, and on 5 December Daniel had its three points on the explanations fixed. |
| KRK quarter-board | [Gemini’s independent AI review](decisions/gemini-krk-quarter-shared-2026-12-02.md) covers the revised rule 2.3, its note, phase-two heading and entry, and headings of 1.2 and 2.2 at `65728fab`. [Grok’s independent AI review](decisions/grok-krk-quarter-shared-2026-12-02.md) of 2 December covers the same instruction excerpt, byte for byte: all 175,168 starts and their longest lengths agreed, including the 36-move maximum. Its comments on the companion are taken up, and on 4 December Daniel had the one sentence it questioned in the explanations removed. |
| KQK Knight Follow | [Gemini’s independent AI review](decisions/gemini-knight-follow-shared-2026-12-02.md) covers the revised 3.1 and 4.3 at `f82b7022`. All 144,508 starts and their longest lengths agreed, including the 31-move maximum. Daniel closed its wording observations. [Grok’s independent AI review](decisions/grok-knight-follow-shared-2026-12-02.md) of 2 December covers the same instruction excerpt, byte for byte: all 144,508 starts and their longest lengths agreed, including the 31-move maximum. Daniel kept the wording of the explanations against its two proposals. |

The [candidate record](decisions/readiness-1.0.0-2026-12-06.md#reviewed-playing-instructions)
explains why these reviews still apply after all three methods name their
starting phase explicitly.

The [dated review history](decisions/development/publication-review-history.md) identifies earlier Knight Follow versions and the changes that affected their coverage. Check the exact final candidate against the technical and authorship requirements below before recording a readiness decision.

Since 2026-10-14, clearly labelled development releases are permitted without
this evidence, as the [project decision log](decisions/development/project-decisions.md) records. Their technical
verification is not a readiness review, and a development release is never a
certified candidate under this checklist.

This is an evidence checklist for people and assistants, not an automated GitHub
permission control. [AGENTS.md](AGENTS.md), [PROJECT_DNA.md](PROJECT_DNA.md)
and [RELEASING.md](RELEASING.md) require checking it before publication.

## Candidate identity

For each proposed publication, create a dated report under `decisions/` using
the fields below, with its evidence under `decisions/evidence/`. Link it here.
Initially leave every outcome pending. Certification evidence must not live in
the exchange folder, which is throwaway and may be cleared at any time.

- Intended release, manuscript or deposit and the methods it covers:
- Candidate Git commit and exact instruction-document paths and hashes:
- Manuscript and other files to publish, with hashes:
- Corresponding implementation/source identity and verification reports:
- Review dates and evidence links:

Review must cover every method included in the publication. Do not reuse a verdict
from a different instruction version without documenting why it still applies.

See the [completed 1.0.0 candidate report](decisions/readiness-1.0.0-2026-12-06.md)
for the reviewed excerpts, file hashes, outcomes and Daniel's decision.

## Two independent AI reviews

Use at least two other AI reviewers, separate from the assistant that develops
the candidate. Record each model/provider/version when available and its review
date. Prefer different model families or providers for diversity; do not present
two sessions of the developing assistant as two other independent AIs.

### Iterative review and replacement

Daniel clarified on 2026-10-22 that the initial AI review round is diagnostic,
not final confirmation. Use its findings to improve the instructions, then
obtain a further independent round on the revised candidate. Successful mating
figures or implementation agreement in the first round do not finish this work.
Resolve findings and repeat further where needed; a later round's number alone
does not establish readiness. Each round still follows the isolated first-stage
procedure below for both reviewers.

After a replacement round has been received and its results recorded,
superseded first-round results and redundant review artifacts may be removed
from the current repository. Daniel does not require a permanent historical
collection of those results. Preserve current decisions, unresolved findings
and evidence still needed for the current candidate, and update affected
references/dependencies when cleaning up. On 2026-12-04 Daniel had the rounds older than the immediately
preceding one removed; the [removal record](decisions/superseded-review-rounds-removed-2026-12-04.md)
lists them. Freezing
inputs and findings during an active round remains required; it is not a
requirement to retain every superseded round indefinitely.

### One independent AI review

There is one review, the independent AI review. It checks the playing
instructions, and that is what this gate requires. Its
[procedure](docs/instruction-litmus-test.md) has three stages, each frozen
before the next: the reading, the blind result and the comparison with the
author's source. A check of the explanations and the method book is an
optional fourth stage, after the three stages are frozen. It is valuable, it
is not required here, and its absence leaves no gap in this gate. The
reviewer must not receive the explanations or method book before the comparison
stage is frozen.

From 2026-11-15 to 2026-12-02 the project also had a faster second level,
the high-level review, in which the reviewer received the explanations and
the companion from the start. It never counted for this gate. Daniel decided
on 2026-12-01 to have one review and removed the separate procedure on
2026-12-02; its dated records keep the name.

### Review without implementation knowledge

Daniel made this requirement explicit on 2026-10-15 after reviews missed hidden
general playing checks and wording that obscured arriving on a target square.
An AI must be able to understand, assess and independently implement the method
from its written instructions without seeing the project's implementation.
The object of each round's first stage is the written method; comparison with project
code is a subsequent step.

For each reviewer:

- Use a fresh context without candidate-development history or prior knowledge
  of the project's implementation. Supply only the candidate definitions and
  playing instructions initially, with the request and the method-neutral
  form in which the reviewer writes its selector. That form names no phase,
  rule, square or remembered fact of any method. Record the exact supplied
  text, its identity, the initial prompt and every later input, explanation
  or author clarification.
- Keep the implementation, project tests, implementation-derived checkers,
  measurement results, repository history and previous candidate reviews out of
  reach during this first stage. Use a separate workspace containing only the
  supplied material rather than giving the reviewer the whole repository and
  merely asking it not to look. Record the available tools and allowed inputs.
  Ordinary chess rules and general chess libraries may be used for mechanics;
  record their use. They must not supply undeclared move choices or safeguards.
- Explain the review concerns learned here: hidden general obligations, player
  memory burden, ambiguous language and boundary cases. Ask the reviewer to
  identify every check, calculation, remembered fact and continuation demanded
  of the player. Challenge arrival on a target, already occupying it, tied
  choices, and goals reached by Black's reply. Do not supply the candidate's
  intended resolutions or earlier verdicts before the independent reading.
- Flag **DEEP RED — INSTRUCTION/CONTINUATION MISMATCH** whenever actual play
  fails a stated phase result or continuation. In particular, checkmate under
  a rule that requires a Black reply must be flagged unless termination there
  is explicitly authorized. Require the FEN, method memory, selecting rule,
  exact quotation and witness line. Keep chess success separate from instruction
  compliance; neither winning nor agreement between implementations resolves
  the finding. Do not silently invent a terminal exception or filter out the
  prescribed move. Report every such finding, outside any cap on readability
  comments, and do not certify full instruction compliance while it is unresolved.
- Require literal interpretation and full play or an independently derived
  implementation. Record uncertainty and missing instructions instead of
  silently repairing them. A genuine gap that leaves the required candidates
  undetermined is an instruction-gap failure at that position and rule;
  documenting an invented repair does not make it part of the written method.
  Freeze the initial interpretation, findings, games
  and any derived code, with hashes, before revealing project code or intended
  resolutions. A claim of deriving code from the instructions is not sufficient
  evidence by itself; retain the inputs, access record and resulting artifact.
- The reviewer derives the selector; the coordinator measures it. Play every
  permitted game of the frozen selector with the project's shared checker,
  which contains ordinary chess and no rule of any method, and compare with
  the author's program on every paired state with the project's comparison
  program. Record the version of both programs and the result of their
  controls. Give the reviewer its own blind result to assess before any
  author material, and freeze that assessment. The reviewer writes no
  measuring or comparing program.
- Only then compare the independent interpretation and implementation with the
  project. Preserve the initial findings when explaining or resolving a
  difference. Reading project code before the first-stage artifacts are frozen
  disqualifies that run as a review without implementation knowledge; repeat
  that stage with a fresh reviewer context. It may still count as a code audit.

Earlier reviews qualify only to the extent their retained evidence establishes
these requirements; do not assume either compliance or undisclosed code access.
This requirement applies to both independent reviewers and every included method.

Each reviewer must address all three questions:

1. **Understanding:** restate the rules, priorities, phases and remembered facts;
   identify undefined terms and distinguish unique moves from permitted choices.
2. **Independent play and derivation:** derive a procedure or implementation from
   the prose and play full games. Include phase transitions, edge/corner cases,
   tied choices, stalemate traps and long defensive lines. Record actual positions,
   selected moves and rule reasons. No hidden engine moves or added safeguards.
   Subsequently compare with the intended instructions and implementation.
3. **Readability and player obligations:** assess the checks, memory burden,
   ambiguity and required calculations. Suggest clearer equivalent wording and
   distinguish predictions about human use from observations.

Review the player's obligations explicitly even when every permitted line mates.
Check that readers can identify each condition and perform each required action
from the instructions. Player studies are outside this review's required scope.

For both reviewers record the verdict on each question, the evidence, all findings,
their resolution and any re-review. A general statement that the method looks
good is insufficient. An author explanation that repairs a misunderstanding must
also be reflected in the instructions if readers would need that explanation.

## Claim scope, optional human observations and simplification

Player-usability studies are outside the publication scope. Do not treat their
absence as an incomplete task or require a disclaimer, an author-testing
statement or a statement that broader testing has not occurred. Practical
experience may be mentioned when relevant; describe the actual activity without
inventing a protocol or measured outcomes. Readers can assess the presentation
and share feedback for future revisions.

Maintain a short list of simplification questions and their disposition. Include
unique queen moves, redundant conditions, phase-specific corner handling, cage
entry choices and the cost/benefit of optional switches where relevant. Record
why each proposed change was adopted, rejected or deferred without compromising
readiness. Daniel must judge the instructions and evidence ready for the
scientific publication and its stated claims; learner certification is not sought.

## Technical and authorship evidence

- Verify the exact implementation against the final playing instructions, including
  all allowed choices, replies and method state. Retain reproducible full-domain
  evidence, failures if any, longest lines and the scope of the starting positions.
- Reconcile all quantitative claims, examples and manuscript statements with that
  evidence. Explain the move-count convention and assumptions when discussing
  reserve under the fifty-move rule; a measured maximum alone is not error tolerance.
- Prepare the paper, author/contribution statement, related-work references,
  significant AI-assistance disclosure and reproducibility materials described in
  the [publication plan](docs/authorship-and-publication.md).

## Gate decision and repeat checks

Record separate outcomes for AI reviewer 1, AI reviewer 2, claim-scope review,
simplification, technical verification and manuscript/attribution preparation.
No player study or author-testing statement is required. Assess the stated
claims against their supporting evidence.
Unresolved correctness or instruction-clarity findings block publication.
Missing evidence stays pending. Record Daniel's readiness decision for the
identified candidate; do not infer it from an earlier release or a generic request
to publish with missing checks.

When all requirements are satisfied, link the completed report here and update
the status consistently in this file, PROJECT_DNA.md, docs/publication-gate.md,
README.md, paper/README.md and RELEASING.md. This certifies only that candidate, not future
versions.

Before submitting, tagging or announcing, compare the actual artifacts with the
reviewed identities again. Changes to rules, priorities, allowed choices, state,
instruction meaning or material claims require renewed affected reviews and
verification. For purely editorial changes, document why existing evidence still
applies. Keep earlier reports and corrections; do not overwrite their history.
