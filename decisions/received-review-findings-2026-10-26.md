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

**Final-rule wording approved on 2026-10-27:** MR2/MF2 now give only the rook
move, without a condition or statement about Black's position. Their existing
continuations with MR1/MF1 are unchanged.

## 3. KQK knight approach — reviewed by Claude

Sources: [initial wording points](evidence/claude-review-2026-10-26/kqk-knight-approach/cloud-reading/work/reading.md),
[comparison reconciliation](evidence/claude-review-2026-10-26/kqk-knight-approach/cloud-comparison/work/comparison.md),
[usability predictions](evidence/claude-review-2026-10-26/kqk-knight-approach/cloud-reading/work/usability.md).

1. **Done — K1 when Black's reply has already established knight distance**
   (R-13). In the reviewed version, K2 continued with K1 even when Black's
   reply had already put the queen at knight distance.
   **Changed at Daniel's request on 2026-10-27:** K2's continuation now
   says that if the queen is at knight distance after Black's move, proceed
   to phase three; otherwise continue with K1. The final-cage branch is
   unchanged. All starts still mate and the maximum stays 33 White moves.
   See the [change record](kqk-k2-knight-distance-2026-10-27.md).
2. **Done / closed — A starred rule with a true condition but no candidate**
   (R-09; interpretive question on unreachable hand-set memories). The reviewer
   implemented both fall-through and strict-gap readings; they coincide in
   all reached play.
   **Closed at Daniel's confirmation on 2026-10-27:** no further instruction
   change is requested for this point. The current instructions already say
   to use the first rule supplying a candidate and scope the star guarantee
   to positions reached by following the method. No new fallback or strict-star
   playing instruction is adopted by this status update.
3. **“The same corner” / “the queen quarter cage” without a current cage**
   (F-10; actual lookup question, only on unreachable hand-set memories).
   The phase history supplies the missing premise in real play. Explain that
   premise; do not add another definition or a hidden cage test after every move.

Additional usability predictions concern K2's dense condition and the former
F2's straight move off the edge. **Implemented at Daniel's request on
2026-10-27:** F2 is now "Invert from edge rank", moving along the queen's file;
F3 is "Invert from edge file", moving along its rank. Both require knight
distance and continue with F1 after Black replies. Follow is now F4 and King
march F5. The original reports retain their original numbering.
See the [split and focused verification](kqk-knight-inversion-split-2026-10-27.md).
The old “interior” wording in the shared one-line definitions
has been replaced by explicit total rank/file counts, as recorded in section 5,
item 3. The proposed directed king move in former F4 (now F5) would change the method and is
not an adopted wording correction. Further usability work remains deferred.

**Final-rule wording approved on 2026-10-27:** K3 states "There is a one-line
cage", then gives the queen move. This is an unconditional final rule, not
an additional player check; its move and M1 continuation are unchanged.

## 4. KQK half-board — reviewed by Gemini

Sources: [Argon first reading](evidence/gemini-review-2026-10-26/kqk-half/reading/work/reading.md),
[usability predictions](evidence/gemini-review-2026-10-26/kqk-half/reading/work/usability.md),
[example errata](evidence/gemini-review-2026-10-26/kqk-half/reading-supplement/work/first-stage-errata.md).
Flash's later handoff is a continuation of this review, not another independent reading.

1. **Done — ZB1/ZB3: “creating the final cage” is a move requirement** (F2).
   **Obsolete following the approved removal of phase zero B:** ZB1/ZB3 and
   the whole corner-finish procedure no longer belong to this method. There
   is no remaining wording change to make here. See
   [the removal record](kqk-half-no-zero-b-2026-10-27.md).
2. **Done — B1's separate rank/file minima** (F4). Daniel confirmed completion
   on 2026-10-27. Current B1 separately lists the smallest queen rank cage and
   smallest queen file cage, permitting either when both can be made. All ties
   remain permitted under the shared candidate-choice instruction; no overall
   minimum across the two directions is required. The reviewer had already
   considered this literal reading clear.
3. **Done — A corner can lie on an empty edge line while its other edge is occupied**
   (F3). B2 now explicitly permits a corner of the selected empty edge line,
   whether the other edge line through that corner is empty or occupied by
   either king. Daniel confirmed completion on 2026-10-27. This matches the
   already permitted moves; no explanation change remains to make here.

Phase zero B's predicted finishing-table and continuation-memory burdens are
obsolete following its removal. Further explanation and usability work remains
deferred; it is not open instruction work for these three completed findings.

## 5. KQK quarter-board — reviewed by Gemini

Sources: [Argon first reading](evidence/gemini-review-2026-10-26/kqk-quarter/reading/work/reading.md),
[ranked usability wording points](evidence/gemini-review-2026-10-26/kqk-quarter/reading/work/usability.md),
[retractions and errata](evidence/gemini-review-2026-10-26/kqk-quarter/reading-supplement/work/first-stage-errata.md).
The full measurement and author comparison are incomplete.

1. **Done — R3: explicitly compare both queen shrink targets** (F4).
   **Wording set by Daniel on 2026-10-27:** R3 applies when our king is at
   king distance greater than one from both targets. Choose the nearer one
   by king distance, or either of the two if tied, then move our king outside
   the queen quarter cage to reduce its king distance to that target. After
   any Black move, continue with R1. This prevents a farther target from
   triggering approach while another target is already guarded. No new move
   verification was requested or run for this wording update.
   **R4 wording approved on 2026-10-27:** the final rule states "Our king is
   at king distance one from a queen shrink target", then gives the supporting
   king move, without an "If". R3/R4 order and their continuations are unchanged.
2. **Done — ZB3: “the other cage lock square” needs an explicit reference**.
   **Obsolete following the approved removal of phase zero B:** ZB2, ZB3
   and their blocked-lock lookup no longer belong to this method. Daniel
   confirmed completion on 2026-10-27. See
   [the removal record](kqk-quarter-no-zero-b-2026-10-27.md).
3. **Done — Replace “interior” with total cage dimensions.** Approved by
   Daniel on 2026-10-27: define a one-rank cage as a quarter cage whose squares
   lie on exactly two ranks, and a one-file cage with exactly two files.
   Define one-line cage afterwards as a one-rank cage or a one-file cage.
   The glossary and all three methods using these shared definitions agree.
   Queen shrink targets use more than two total files/ranks instead of more
   than one interior file/rank, preserving the same target squares. This is
   an equivalent definition change; no controller or explanation is changed.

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

Discuss only findings not marked done or closed: shared exit-state/continuation
wording, knight-approach cage references, and quarter-board minimum-distance
wording. The completed changes and removed-rule findings
above are not reopened by this list. Explanation and teaching work, including
the retained KRK quarter-board mate-within-three task, remains deferred.

Except for the explicitly recorded adoptions above, these remain discussion
recommendations. All source reports, rejected findings and unresolved
limitations remain available.
