# Major instruction findings from the received reviews

Compiled by Codex on 2026-10-26 after Daniel's full stop.
Adoption updates below record Daniel's subsequent decisions.

The headings name the method and the AI that reviewed it. For sections 1–3,
Codex coordinated reviews performed by Claude; the findings below are Codex's
summary of Claude's reports. Claude first derived its own implementation from
the written instructions, then later compared it with the project's code.
For sections 4–5, Codex coordinated reviews performed by Gemini. Section 6
summarizes separate reviews performed by Codex and Grok, coordinated by
Claude Code on the iMac.

## 1. KRK half-board — reviewed by Claude

Sources: [initial findings](evidence/claude-review-2026-10-26/krk-half/pro-compare/work/reading.md),
[comparison and reachability reconciliation](evidence/claude-review-2026-10-26/krk-half/pro-compare/work/comparison.md),
[usability predictions](evidence/claude-review-2026-10-26/krk-half/pro-compare/work/usability.md).

1. **B1: minimum within each direction, rather than one overall minimum**
   (F8; actual implementation uncertainty). The reader may choose either the
   smallest rank cage or the smallest file cage even when their depths differ.
   Make the two separate comparisons explicit. A legal example in the report
   allows both a rank cage of depth 5 and a file cage of depth 4. Both codes agree.
   **Implemented with Daniel's approval on 2026-10-26:** B1 now explicitly
   compares depths separately, retains all tied minima within each direction,
   and permits either direction's minimum even when their depths differ.
   The controller is unchanged.
2. **Attacked versus safely guarded** (F5; actual uncertainty, resolved from B1's
   wording). A square can be attacked by Black's king even when our king guards
   it. B1's safety condition and the stricter conditions in FR1/FF1 and B2–B4
   must not be mentally merged. A short explanation of this distinction would
   help a novice; ordinary chess already supplies the geometric attack meaning.
   **Closed by Daniel on 2026-10-26:** retain the existing instructions for
   ease of play and memorization. The proposed controller and wording changes
   have been reverted.
3. **B1 after a direct continuation when a cage already exists** (F1;
   implementation discrepancy in the reviewed code). The instructions say
   to continue at B1, but the reviewed controller instead inferred the phase
   from the board and would enter reduction. The conflicting combination was
   not reached: all 18,416 reached B1-continuation states were cage-free.
   **Correction requested by Daniel on 2026-10-26:** the code must follow the
   written continuation regardless. The controller now remembers direct B1
   continuations separately from phase-two entry. It also no longer falls
   back from phase two to phase one. The playing instructions are unchanged.
   The [correction and verification](krk-half-continuations-2026-10-26.md)
   record the exact source and tests, including unchanged complete reached play.

Additional usability point: the **king approach square is recalculated from
Black's current position**, rather than remembered as a fixed target (F18).
**Implemented with Daniel's approval on 2026-10-26:** FR5 and FF5 explicitly
tell the player to determine that square anew from Black's current position.
The wait rule's inward step remains on the rook's current rank/file (F7).
Daniel deferred the suggested explanation and diagram work until the methods
work. The reviewer called the inward reading clear, not an actual unresolved
choice.

## 2. KRK quarter-board — reviewed by Claude

Sources: [initial findings](evidence/claude-review-2026-10-26/krk-quarter/pro-reading/work/reading.md),
[comparison reconciliation](evidence/claude-review-2026-10-26/krk-quarter/pro-compare/work/comparison.md),
[usability predictions](evidence/claude-review-2026-10-26/krk-quarter/pro-compare/work/usability.md).

1. **The delegated mate-within-three task** (F2; actual uncertainty and the main
   predicted player burden). Say whether any forced mate within the remaining
   three-White-move budget is permitted, rather than only the shortest mate.
   Both implementations use all permitted continuations with a decreasing
   3→2→1 budget. More substantially, a novice must solve the mating search:
   the instruction supplies a goal rather than a taught procedure. Explaining
   patterns is worth discussing; replacing this task would be a separate method decision.
   **Decision and clarification approved by Daniel on 2026-10-26:** keep the
   delegated task for now. The instructions now explicitly permit any forced
   mating sequence completed within the whole task's three-White-move budget,
   even if a shorter mate is available. Further teaching work is deferred so
   it does not distract from the main method. The controller already permits
   these choices.
2. **R2 is a committed two-step manoeuvre** (F4). After the king step and
   Black's reply, complete the restoring rook step; do not restart the
   reduction rules. The review described the corner as remembered.
   **Approved by Daniel on 2026-10-26:** instead identify the corner from the
   current board, on Black's side of both the rook's rank and file. R2's
   second step now states that lookup explicitly, and the controller uses it
   directly. The pending rook step is still remembered; the corner is not.
   The [adoption and verification](krk-quarter-r2-corner-2026-10-26.md)
   retain the source identity, exhaustive corner check and complete graph comparison.
3. **B4's shared-line reference after a diagonal arrangement** (F1; initial
   completeness question, with no demonstrated instruction gap). B4 makes
   king and rook diagonal, but its continuation says to proceed to phase
   three or restart at B1. It does not say to repeat B4. The completed checks
   found that the ordered instructions supply the next move. Both the text
   and the reviewed code give B4 no candidate when no line is shared.
   **Skipped and closed by Daniel on 2026-10-26:** no instruction, code or
   explanation change is requested for this finding. The initial concern
   justified checking completeness; it does not establish a defect to fix.
4. **A 2×2 cage is both one-rank and one-file** (F3).
   **Closed by Daniel on 2026-10-26:** use the one-rank instructions first;
   otherwise use the one-file instructions. "Otherwise" is now explicit
   in the file branches. The controller already gives rank play priority,
   so this clarification changes no playing logic. No further work is requested.

**FR4/FF4 title updated with Daniel's approval on 2026-10-26:** both are now
**Temporary backward step for king opposition**. Conditions, moves and
continuations are unchanged. The longer R3 sidestep condition remains a
predicted reading burden; explanation work is deferred. Short phase entry conditions rely on earlier
phases; they are not permission to start midway from an arbitrary board.

## 3. KQK knight approach — reviewed by Claude

Sources: [initial wording points](evidence/claude-review-2026-10-26/kqk-knight-approach/cloud-reading/work/reading.md),
[comparison reconciliation](evidence/claude-review-2026-10-26/kqk-knight-approach/cloud-comparison/work/comparison.md),
[usability predictions](evidence/claude-review-2026-10-26/kqk-knight-approach/cloud-reading/work/usability.md).

1. **K1 when Black's reply has already established knight distance** (R-13;
   actual, reached uncertainty). After K2 says to continue with K1, the reader
   might decide that the phase's goal has already been achieved and advance.
   The adopted reading instead continues at K1 and plays the prescribed queen
   move. This occurs in 3,528 reached positions from 37,520 starts. Both codes
   agree, but the alternative reading would play differently. This is a high
   priority wording clarification, not a reason to add a phase shortcut.
   **Changed at Daniel's request on 2026-10-27:** K2's continuation now
   says that if the queen is at knight distance after Black's move, proceed
   to phase three; otherwise continue with K1. The final-cage branch is
   unchanged. All starts still mate and the maximum stays 33 White moves.
   See the [change record](kqk-k2-knight-distance-2026-10-27.md).
2. **A starred rule with a true condition but no candidate** (R-09; actual
   interpretive question, only on unreachable hand-set memories). The reviewer
   implemented both fall-through and strict-gap readings; they coincide in
   all reached play. Do not turn this into a new player fallback. Explain the
   guarantee's scope if needed, retaining the requirement that an applicable
   reached rule supplies its prescribed move.
3. **“The same corner” / “the queen quarter cage” without a current cage**
   (F-10; actual lookup question, only on unreachable hand-set memories).
   The phase history supplies the missing premise in real play. Explain that
   premise; do not add another definition or a hidden cage test after every move.

Additional usability predictions concern K2's dense condition, F2's straight
move off the edge, and counting the board edge in “interior.” These do not
establish failures. The proposed directed king move in F4 would change the
method and is not an adopted wording correction.

## 4. KQK half-board — reviewed by Gemini

Sources: [Argon first reading](evidence/gemini-review-2026-10-26/kqk-half/reading/work/reading.md),
[usability predictions](evidence/gemini-review-2026-10-26/kqk-half/reading/work/usability.md),
[example errata](evidence/gemini-review-2026-10-26/kqk-half/reading-supplement/work/first-stage-errata.md).
Flash's later handoff is a continuation of this review, not another independent reading.

1. **ZB1/ZB3: “creating the final cage” is a move requirement** (F2; actual
   interpretive check). Merely reaching either tabled cage lock square is
   insufficient: the resulting position must satisfy the final-cage definition,
   including our king outside the block. Make that grammatical requirement
   explicit. Reading it as descriptive commentary changes candidates.
2. **B1's separate rank/file minima** (F4; the reviewer considered the literal
   reading clear and listed the alternative for completeness). Keep all ties
   within either minimum, rather than require a single overall smallest depth.
   This reinforces Claude's half-board concern, but is not a second actual
   implementation uncertainty for this reviewer.
3. **A corner can lie on an empty edge line while its other edge is occupied**
   (F3; clear geometric reading, alternative listed for completeness). B2 tests
   whether at least one containing edge line is empty. A compact explanation
   would prevent readers from requiring both edges to be empty.

The main predicted burden is phase zero B's finishing-table lookups and
continuation memory, followed by recomputing the moving king approach square.
These are candidates for explanatory diagrams, not evidence that the method fails.

## 5. KQK quarter-board — reviewed by Gemini

Sources: [Argon first reading](evidence/gemini-review-2026-10-26/kqk-quarter/reading/work/reading.md),
[ranked usability wording points](evidence/gemini-review-2026-10-26/kqk-quarter/reading/work/usability.md),
[retractions and errata](evidence/gemini-review-2026-10-26/kqk-quarter/reading-supplement/work/first-stage-errata.md).
The full measurement and author comparison are incomplete.

1. **R3: select a nearest shrink target before testing its distance** (F4;
   actual uncertainty). A farther target at distance 2 must not make R3 apply
   when another target is already guarded at distance 1. If targets tie for
   nearest, either tied target is eligible. Make the order of this choice clear.
2. **ZB3: “the other cage lock square” needs an explicit reference** (actual
   uncertainty in the usability report). ZB2 remembers Black's starting corner,
   but “other” contrasts with the blocked lock square/line from ZB2. At Qc6 for
   corner a8, both d7 and b5 are diagonal steps. The implementation recovers the
   blocked line from our king, which has not moved. Explain that reference;
   do not silently add another item of memory. The iMac Codex and Grok reviews
   independently raised the same point.
3. **“Interior” includes the board edge** (clear after checking the table;
   predicted human stumbling point). Count the cage's ranks/files except the
   queen's line, including the edge line. Ordinary “interior” can suggest
   excluding both boundaries, changing recognition of one-line cages and targets.

The L3 already-on-the-support-square clause can also be presented as an explicit
case distinction to avoid the impression of two king moves. Its current two
sentences yield the same candidates in the reviewer's analysis. The area
comparisons in A1/R1 and table lookups are additional predicted burdens;
removing those calculations would be a separate method proposal.

## 6. Reviews by Codex and Grok, coordinated by Claude Code on the iMac

The [received coordinator summary](evidence/received-review-findings-2026-10-26/imac-round-three-summary.md)
is extracted verbatim from commit `ae0d0e8`. A fuller
[instruction-findings list](evidence/received-review-findings-2026-10-26/imac-instruction-findings.md)
arrived during compilation in `812f8fb` and is also retained verbatim. Raw
reviewer archives remain on the iMac and were not inspected here. Treat the
following as reported findings, not newly verified evidence. The coordinator
labels the Codex readings diagnostic because Codex co-authored the methods.

| Reviewer / method | Major wording points available in the received summary |
| --- | --- |
| Codex — KRK half-board | Recompute the king approach square after Black moves; it is not a remembered fixed target. FR2/FF2 should name Black's king as the attacker. |
| Codex — KRK quarter-board | Explain the 2×2 one-rank/one-file overlap and early-phase handling. Clarify that the exit-state wording “or at mate” does not override a rule requiring Black's reply. Clarify the whole-task mate-within-three budget. |
| Codex — KQK knight approach | Explain that “interior” counts the edge line but excludes the queen's line. |
| Codex — KQK half-board | ZB4's “or” appears to name two steps despite its star; reached positions leave one legal step. Clarify exit-state “or at mate” versus required continuations, and the support-square lookup's abstract 2×2 orientation overlap. The earlier summary also reports ZB5's minimum-among-allowed-destinations concern. |
| Grok — KQK half-board | Forced phase-zero-B memories can produce multiple choices or occupied destinations; those examples concern the scope of the reached-position guarantee, not reached failures. FR6/FF6 “inward” stays on the queen's rank/file. Harmonize ZB5/ZB6's table-row reference with the other queen finishes where equivalent. |
| Codex — KQK quarter-board | ZB3's blocked-lock reference; nearest-target ties and the local meaning of R4's “same”; exit-state “or at mate” versus a rule requiring Black's reply. |
| Grok — KQK quarter-board | ZB3's blocked-lock reference; nearest-target ties; L3/M1/ZB4 minimize distance among permitted outside destinations, rather than demand a strict decrease from the current square. |

The summary reports zero reached comparison mismatches in all seven reviews.
That statement is preserved as the other coordinator's report; this compilation
does not replace the missing raw archives with an unqualified certification.

Cross-method points from the fuller list deserve explicit discussion:

- **Exit-state “or at mate” versus a required Black reply** appears in three
  reviews. Make the descriptive exit-state paragraph and individual rule
  continuations consistent in meaning. A successful mate does not by itself
  prove that an instruction requiring a reply was followed. No reached violation
  is reported here. Do not solve this by adding a hidden general playing check.
- **2×2 overlap** is raised across the quarter-cage definitions. Daniel closed
  the rook point by confirming rank-first priority, now explicit in the text.
  For queens,
  distinguish the abstract lookup overlap from a legal reached White-to-move
  cage: a queen diagonally adjacent to the corner already checks the corner king.
  Do not add an orientation tie-breaker merely to handle an impossible state.
- **Different finishing-table reference wording** in half-board ZB5/ZB6 is a
  presentation-consistency question. Preserve the existing shared definitions
  and targets when discussing it.

## Suggested order of discussion

Start with the shared exit-state/continuation wording, quarter-board ZB3's
reference, knight-approach K1 after K2, and minimum-distance/nearest-target
wording. Then clarify final-cage requirements,
half-board per-direction minima and edge counting. Discuss the KRK quarter
mate-within-three teaching burden separately: replacing that task is a larger
decision than wording. Keep unreachable-state scope notes in explanations;
do not introduce repeated phase-entry checks or new playing safeguards.

Except for the explicitly recorded adoptions above, these remain discussion
recommendations. All source reports, rejected findings and unresolved
limitations remain available.
