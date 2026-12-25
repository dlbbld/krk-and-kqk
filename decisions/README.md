# Research records

For the current instructions and results, start with the [three article methods](../README.md). The records in this directory identify the exact instructions or implementation measured in each study. Use the commit and runtime source identity in the record when reproducing a result.

## Random winning play

[Expected time to mate in KQK, KRK, KBNK, KBBK and KRRK](random-measure.md) compares random winning moves against longest tablebase defence, including two policies for keeping the rooks.

The [1.1.0 verification record](release-1.1.0-verification.md) compares all six means and the reachable checkmate counts with the stored results.

## Evidence used in the paper

| Question | Where to look |
| --- | --- |
| Which domains, continuations and endings are checked? | [Verification methodology](../docs/verification-methodology.md), the [whole-method verification of 2026-12-05](whole-method-verification-2026-12-05.md) and [release 0.8.0 verification](release-0.8.0-verification.md) |
| What difference does the half-board check with mate trap make? | [Controlled comparison and per-start results](krk-half-edge-push-2026-11-01.md) and [integration into the method](krk-half-mate-trap-integration-2026-11-01.md) |
| What was proved in Lean? | [Theorems, witnesses, trust assumptions and build commands](../proof/README.md) |
| Who measures and compares in an independent AI review? | [Shared checker: pilot and adoption of 2026-12-01](shared-review-checker-2026-12-01.md) |
| Which instructions did independent reviewers receive? | [Review procedure](../docs/instruction-litmus-test.md), [reconciliation of the six November reviews](two-independent-reviews-2026-11-19.md) and the instruction-first reviews of the revised Knight Follow by [Grok](grok-kqk-knight-follow-review-2026-11-26.md) and [Gemini](gemini-kqk-knight-follow-strict-2026-11-26.md) |
| Did the shared checkers reproduce KRK quarter-board from Gemini’s independent reading? | [Timed review of the revised instructions, results and token use](gemini-krk-quarter-shared-2026-12-02.md) |
| Did Grok independently reproduce KRK half-board from the same instructions as Gemini, and what did it find in the explanations and the companion? | [Four-stage review with the shared checker, checked findings, open proposals, time and token use](grok-krk-half-shared-2026-12-02.md) |
| Did Grok independently reproduce KRK quarter-board from the same instructions as Gemini? | [Four-stage review with the shared checker, checked findings, open proposals, time and token use](grok-krk-quarter-shared-2026-12-02.md) |
| Did Grok independently reproduce KQK Knight Follow from the same instructions as Gemini? | [Four-stage review with the shared checker, the coordinator’s checks of each finding, open proposals, time and token use](grok-knight-follow-shared-2026-12-02.md) |
| Did Gemini independently reproduce Knight Follow from the revised wording of 3.1 and 4.3? | [Frozen Knight Follow review, author decision and full token accounting](gemini-knight-follow-shared-2026-12-02.md) |
| Which reviews cover the publication candidate? | [Publication status](../publication-readiness.md). |
| Did Gemini independently reproduce the three November 30 methods and check their companions? | [Three-method high-level review, with frozen evidence and positional corrections](gemini-high-level-three-methods-2026-11-30.md) |
| Did Grok independently reproduce the three methods after the November 30 companion corrections? | [Three-method high-level review, with frozen evidence, checked positions and wording proposals](grok-high-level-three-methods-2026-11-30.md) |

Measured data, frozen inputs and transcripts live in [evidence](evidence/). Records link to their own data and, where applicable, to a checker under [tools/checks](../tools/checks/). A measurement for an earlier version describes that version.

## Development history and working material

- [King-Pursuit with rook cuts](krk-king-pursuit-rook-cuts-2026-12-25.md) records the adoption of 25 December 2026, the results against the earlier rules, the old and new rule numbers and the checks.
- [KBBK six-square entry](kbbk-six-square-entry-2026-12-22.md) checks the early six, the choice after Black leaves e7 and the outstanding bishop-only cases. The earlier [KBBK corner entry](kbbk-corner-entry-2026-12-22.md) checks Bc5 or Bd6 in all 768 starts under rule 1.7a and records the remaining conflicts outside the corners. Previous checks cover [Daniel's original Bc5 and the bishop-only objective](kbbk-bishop-only-2026-12-22.md), [entry squares](kbbk-entry-squares-2026-12-22.md), [phase zero for 96 starts](kbbk-phase-zero-2026-12-22.md), the [long-diagonal opening](kbbk-long-diagonals-2026-12-22.md), [cages and Jerry's demonstration](kbbk-cages-2026-12-22.md), [direct corner finish](kbbk-direct-finish-2026-12-21.md), [single-step advance with a slide](kbbk-single-step-2026-12-21.md) and [initial procedure](kbbk-central-pair-2026-12-21.md).

- [How many games reach each method’s maximum?](longest-games-up-to-symmetry-2026-12-03.md) counts starting positions and complete games up to rotation and reflection.
- [Full project decision log](development/project-decisions.md), [publication review history](development/publication-review-history.md) and [implementation verification history](development/implementation-verification-history.md)
- [Earlier releases](../CHANGELOG.md), [axis-switch comparison](krk-half-switching-comparison.md) and [experimental drafts](drafts/)
- [Potential improvements to the methods](experiments-not-adopted-2026-11-23-to-25.md), including the November 27 Follow and rook-preparation results and the earlier scan of free choices
- [Teaching-material editorial requirements](development/method-books/method-book-requirements.md) the [check of the closing chapters “Why the method works”](method-books-why-the-method-works-check-2026-11-28.md), and book review notes for [half-board](development/method-books/krk-half-board-method-book-notes.md), [quarter-board](development/method-books/krk-quarter-board-method-book-notes.md) and [Knight Follow](development/method-books/kqk-knight-follow-method-book-notes.md)
- [Superseded review rounds removed on 2026-12-04](superseded-review-rounds-removed-2026-12-04.md): what was removed, what was kept and where the removed files can still be read.
- [Remaining development work](../TASKS.md). Temporary correspondence belongs in `review-process/`; lasting findings have their own records here.
