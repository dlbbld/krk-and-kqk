# Publication readiness

**Status: NOT READY FOR FURTHER PUBLICATION.**

Policy established by Daniel on 2026-10-07. No candidate has yet been certified
under this policy. Release 0.2.0 verification remains historical technical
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

**Two-independent-review milestone completed and reconciled, 2026-11-19.**
Daniel accepts Gemini and Grok's completed reviews of each article method.
The [version reconciliation](decisions/two-independent-reviews-2026-11-19.md)
checks all six actual instruction packets: three match the current excerpt
exactly; three differ only in the approved descriptive exit-state definition.
All runtime sources match. The record preserves reviewer errors and other
qualifications, including Gemini half-board's selecting-rule attribution
discrepancies; completion is not a claim of six discrepancy-free reviews.
The accepted Knight Follow phase-two mate changes no instruction and does not
restart this milestone. Final-candidate technical checks, the remaining gate
items and Daniel's publication-readiness decision still apply.

**Knight Follow changed after its reviews, 2026-11-23.** Daniel adopted one
support mating square per corner
([record](decisions/kqk-knight-follow-support-square-2026-11-23.md)). This
changes the finishing table and its note in the instruction excerpt. Gemini's
and Grok's Knight Follow reviews cover the excerpt before this change, with
its 32-move maximum. Daniel stated on 2026-11-23 that the independent AI
review of the changed instructions is still to come; until it is recorded,
the completed milestone does not cover the current Knight Follow excerpt.
The KRK half-board and KRK quarter-board excerpts are unchanged.

On 2026-11-24 Daniel merged Knight Follow's 3.4 Restore knight distance and
3.5 Follow into one rule, 3.4 Follow, and the king waiting move became 3.5
([record](decisions/kqk-knight-follow-follow-merge-2026-11-24.md)). No
permitted move changes, but the instruction excerpt does. The independent AI
review of the changed instructions has to cover this wording as well.

On 2026-11-25 Daniel changed the phases before phase three
([record](decisions/kqk-knight-follow-establish-knight-distance-2026-11-25.md)):
a corner mate as phase zero, a valid quarter cage that excludes the block
with the queen diagonally next to its corner, and a phase two that
establishes knight distance in place of the one largest shrink. This changes
permitted moves. Gemini's and Grok's Knight Follow reviews do not cover
phase zero, the revised phase-one build and its exit, the changed cage
definition or phase two. The next instruction-first review must cover them.

On 2026-11-26 Daniel added the definition of a square attacked by Black's
king to Knight Follow's definitions
([record](decisions/kqk-knight-follow-wording-after-grok-2026-11-26.md)), after Grok's
high-level review of 2026-11-25 noted that rules 1.1, 1.2, 1.3 and 2.2 used
the words undefined. He also removed the redundant clause "staying outside
the valid quarter cage" from the first sentence of 4.1. No permitted move
changes, but the instruction excerpt does. The next instruction-first review
covers this text.

Grok reviewed this text instruction-first on 2026-11-26
([record](decisions/grok-kqk-knight-follow-review-2026-11-26.md)): its own
program mates from all 144,508 legal starts, with a longest line of 31 White
moves, and matches the author's program on every reached state. Its findings
are wording points not reached in play and are open for Daniel's decision.
The second independent review of this text is open; until it is recorded,
the completed milestone does not cover the current Knight Follow excerpt.

Daniel accepts the later descriptive exit-state clarification as preserving
the completed reviews (2026-11-18). Record the actual reviewed versions and
the basis for carrying their evidence forward. Grok's new KRK half-board
review was completed later on 2026-11-18
([record](decisions/grok-krk-half-review-2026-11-18.md)). Gemini and Grok
have now each completed an instruction-first review of all three article
methods. The current instruction versions are now reconciled as recorded above;
any later candidate changes must be assessed, and Daniel's readiness decision
remains open. See the
[current status record](decisions/author-play-testing-and-review-status-2026-11-18.md).

Since 2026-10-14, clearly labelled development releases are permitted without
this evidence, as [PROJECT_DNA.md](PROJECT_DNA.md) records. Their technical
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
references/dependencies when cleaning up. No cleanup is requested yet. Freezing
inputs and findings during an active round remains required; it is not a
requirement to retain every superseded round indefinitely.

### High-level review: a development check, not a qualifying review

On 2026-11-15 Daniel added a second, faster level of independent AI review
for use during development. The reviewer receives the whole method document
and the illustrated companion, without program, tests or measured figures;
implements the method; plays every permitted game; and returns result files
that a program compares with the author's graph. It also checks the
companion. The [procedure](docs/high-level-review.md) describes it.

Because the reviewer sees explanations and examples, this review cannot show
that the instructions stand alone. It does not count as one of the two
independent reviews required here, and it does not replace the isolated
instruction-first procedure below.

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
  playing instructions initially. Record the exact supplied text, its identity,
  the initial prompt and every later input, explanation or author clarification.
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
the status consistently in this file, PROJECT_DNA.md, AGENTS.md, CLAUDE.md,
README.md and RELEASING.md. This certifies only that candidate, not future
versions.

Before submitting, tagging or announcing, compare the actual artifacts with the
reviewed identities again. Changes to rules, priorities, allowed choices, state,
instruction meaning or material claims require renewed affected reviews and
verification. For purely editorial changes, document why existing evidence still
applies. Keep earlier reports and corrections; do not overwrite their history.
