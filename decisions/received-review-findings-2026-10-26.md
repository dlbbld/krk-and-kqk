# Major instruction findings from the received reviews

Compiled 2026-10-26 after Daniel's full stop. Instruction candidate:
`2d007c8e884efe8bca06291231c2d8e6636bd5e8`, associated runtime
`228c59ff10688b16`. Later comparison candidate: `8778492432ca0435911caef249572f2a01650d99`,
runtime `e4e7d81c5b593e36`; the written inputs are identical between these commits.
No playing instruction or controller is changed by this report.

## Does "no errors were found" describe the results?

**Yes for reached playing failures in the completed exhaustive checks; no as an
unqualified statement about every instruction, implementation and review.**

The three completed Claude reviews found no reached chess failure, instruction
gap, starred-rule violation or continuation mismatch, and their full reachable
code comparisons found zero mismatches. Gemini's completed half-board
measurement also reports none. Wording uncertainties remain even where two
implementations made the same choice. The Claude comparisons also found genuine
code/text differences on artificially assigned, unreachable method memories.
Those are not counterexamples to play from legal starts.

Gemini quarter-board was stopped at Daniel's request. Its 108,231 saved results
contain no reported failure or audit flag, but the remaining starts and its
author-code comparison were not checked. An all-start verdict is unavailable.
Neither Gemini review received a final AI measurement assessment or code comparison.
Incorrect reviewer examples and real measurement-tool defects were found and are
listed separately below; they are not defects of the adopted playing methods.

| Review coordinated here | Received scope | Outcome relevant to this report |
| --- | --- | --- |
| Claude Opus 5.5 High: KRK half-board | Written derivation, complete measurement and comparison | All 175,168 starts mate; maximum 47; zero reachable comparison mismatches |
| Claude Opus 5.5 High: KRK quarter-board | Written derivation, complete measurement and comparison | All 175,168 starts mate; maximum 36; zero reachable comparison mismatches |
| Claude Opus 5.5 High: KQK knight approach | Cloud written derivation, both measured readings and complete comparison | All 144,508 starts mate; maximum 33; zero reachable comparison mismatches |
| Gemini: KQK half-board | Argon High derivation and harness; Flash High handoff; completed local measurement | All 144,508 starts mate; maximum 47; mean 19.258090; no reported audit flags; comparison pending |
| Gemini: KQK quarter-board | Argon High derivation and corrected harness; Flash High handoff; interrupted local measurement | 108,231 of 144,508 saved starts, no reported failures or flags; full outcome and comparison pending |

The Gemini stop/results evidence is [retained here](evidence/received-review-findings-2026-10-26/existing-result-status.json).
Half-board's exact length sum is 2,782,948, denominator 144,508, mean `99391/5161`.
Its source was frozen in `166181d`; quarter-board's corrected source in `b30002d`.
Both execution records confirm unchanged inputs. No model or measurement process
remained running when the stop evidence was collected. No resumption is scheduled.

## 1. Claude — KRK half-board

Sources: [initial findings](evidence/claude-review-2026-10-26/krk-half/pro-compare/work/reading.md),
[comparison and reachability reconciliation](evidence/claude-review-2026-10-26/krk-half/pro-compare/work/comparison.md),
[usability predictions](evidence/claude-review-2026-10-26/krk-half/pro-compare/work/usability.md).

1. **B1: minimum within each direction, rather than one overall minimum**
   (F8; actual implementation uncertainty). The reader may choose either the
   smallest rank cage or the smallest file cage even when their depths differ.
   Make the two separate comparisons explicit. A legal example in the report
   allows both a rank cage of depth 5 and a file cage of depth 4. Both codes agree.
2. **Attacked versus safely guarded** (F5; actual uncertainty, resolved from B1's
   wording). A square can be attacked by Black's king even when our king guards
   it. B1's safety condition and the stricter conditions in FR1/FF1 and B2–B4
   must not be mentally merged. A short explanation of this distinction would
   help a novice; ordinary chess already supplies the geometric attack meaning.
3. **B1 after a direct continuation when a cage already exists** (F1; actual
   uncertainty, now low practical priority). The literal reader stays at B1;
   the controller's position dispatch would enter reduction. Measurement found
   that this conflicting situation never occurs: all 18,416 reached B1
   continuation states are cage-free. Explain that invariant if useful; do not
   add a new phase jump or a repeated entry-condition check.

Additional usability point: the **king approach square is recalculated from
Black's current position**, rather than remembered as a fixed target (F18).
The wait rule's inward step remains on the rook's current rank/file (F7).
These are good candidates for a brief explanation or diagram. The reviewer
called the inward reading clear, not an actual unresolved choice.

## 2. Claude — KRK quarter-board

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
2. **R2 is a committed two-step manoeuvre with corner memory** (F4; resolved
   with moderate confidence). After the king step and Black's reply, complete
   the restoring rook step; do not restart the reduction rules. Make the
   remembered corner and the pending second step easy to see. No missing
   restoring move was found in reached play.
3. **B4's shared-line reference after a diagonal arrangement** (F1; actual
   uncertainty). B4 itself makes king and rook diagonal. On the next pass,
   earlier rules supply the move, so the undefined repeated-B4 case is never
   reached. Explain why that earlier rule intervenes, without adding a fallback.
4. **A 2×2 cage is both one-rank and one-file** (F3; real geometric overlap,
   unreachable with the disputed phase-four memory). The two finishing tables
   would give different targets. The early mating phase deals with these
   starts, and none reaches the disputed reduction/finishing state. Explain
   the scope rather than choosing an additional tie-breaking playing rule.

The longer R3 sidestep condition and FR4/FF4's apparently backward king step
are additional predicted reading burdens. Explain their purpose before
considering any rule merger. Short phase entry conditions rely on earlier
phases; they are not permission to start midway from an arbitrary board.

## 3. Claude — KQK knight approach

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

## 4. Gemini — KQK half-board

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
Do not count the report's erroneous c6 one-line-cage example as a valid finding
(see the exclusions below).

## 5. Gemini — KQK quarter-board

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

## 6. Additional received iMac reviews — summary-level evidence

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
- **2×2 overlap** is raised across the quarter-cage definitions. In rook play
  explain why phase zero removes the disputed later-phase state. For queens,
  distinguish the abstract lookup overlap from a legal reached White-to-move
  cage: a queen diagonally adjacent to the corner already checks the corner king.
  Do not add an orientation tie-breaker merely to handle an impossible state.
- **Different finishing-table reference wording** in half-board ZB5/ZB6 is a
  presentation-consistency question. Preserve the existing shared definitions
  and targets when discussing it.

## 7. Claims that must not become instruction fixes

- **Gemini quarter F1, alleged two R1 moves:** retracted. The witness has
  White to move while Qc6 already checks Ka8. The proposed Black move into
  that check is illegal. It does not disprove the starred rule.
- **Gemini quarter F2, alleged L2 tie:** the report's own analysis concludes
  that the supposed competing destinations do not produce two valid minima.
  Its alarming heading is not evidence of a defect.
- **Gemini half F1, Qc6/a8 “one-line overlap”:** this is not a one-line cage
  under the supplied definition. Excluding the queen's line but counting the
  edge gives two ranks and two files, not one. Do not use it to change the
  shared cage-lock definition or glossary.
- **Claude hand-set stalemates, missing moves and knight F1 two-move examples:**
  retain the findings, but the complete comparisons establish that those
  board-plus-memory states cannot be reached by the method from legal starts.
  They do not justify adding a general stalemate filter or a fallback move.
- **Tool/reviewer errors:** invalid example starts, a rejected full-run option,
  memory exhaustion, comparison-helper faults and quarter-board's lost
  descendant-audit flags were genuine errors in the review machinery. They
  were retained and corrected separately, without changing the adopted methods.
- **Half Flash handoff provenance:** it names `ced4899` as the active run's
  commit; the verified execution record names `166181d`. Also, the half cache
  suite contains **10** passing controls (including control 4b), not the nine
  previously stated in some coordinator prose/prompts. The handoff's count
  of ten is correct. Frozen inputs and reports remain unchanged.
- Claims about memory limits or learner ease based on code inspection are
  predictions/estimates, not observed human evidence or full-domain peak measurements.

## Suggested order of discussion

Start with the shared exit-state/continuation wording, quarter-board ZB3's
reference, knight-approach K1 after K2, and minimum-distance/nearest-target
wording. Then clarify final-cage requirements,
half-board per-direction minima and edge counting. Discuss the KRK quarter
mate-within-three teaching burden separately: replacing that task is a larger
decision than wording. Keep unreachable-state scope notes in explanations;
do not introduce repeated phase-entry checks or new playing safeguards.

These are discussion recommendations. All source reports, rejected findings
and unresolved limitations remain available; no instruction change is adopted.
