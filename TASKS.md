# Development tasks

The aim is a method a reader can understand and remember with as little effort
as possible. These are development tasks, not approval to publish. Publication
requirements remain in [publication readiness](publication-readiness.md).

## KRK half-board: instruction structure

- [x] Split the startup corner sequence into phase-zero Q1 for kings sharing
  a rank and Q2 for kings sharing a file, with the position check inside each
  rule. Preserve the prescribed three-move sequences and align labels and examples.
- [x] Name phase one "no cage yet" and the cage-playing phase "shrink cage
  and mate", with entry conditions and results. Put cage-building first as P1; P2 and
  P3 return to P1 after Black's reply, while P1 advances to phase two.
- [x] Extract phase two "choose rank or file" with S1 rank-only, S2 file-only
  and S3 either when both cages exist. Selection makes no move and advances
  directly to phase three "shrink cage and mate"; retain optional switches there.
- [x] Split rank play's first rule into CR1 Optional switch and CR2 Tighten
  cage, with later rules CR3–CR7. Retain switching when rank tightening is
  unavailable, and keep CF1–CF6 unchanged.
- [x] Put king distance first and king target square last under "The words";
  use the target in the approach/waiting rules. Make CF2–CF6's continuations explicit.
- [x] Check arbitrary target-distance reductions (maximum 59) and CF4-to-CF5
  (100,988 failing starts). Retain the existing approach steps and CF4-to-CF1;
  see the [research](decisions/krk-half-target-and-continuations.md).
- [x] Split rank waiting into CR7 on our king's side and CR8 on either side,
  both returning to CR1. Move the target-square introduction into the explanation.
- [x] Merge waiting back into CR7 with an explicit inward-step exception:
  go to the edge file furthest from Black, or one square inward when already
  there. Apply the same pattern to CF6; remove the king-between comparison.
  See the [equivalence check](decisions/krk-half-wait-edge-adoption.md).
- [x] Measure declining every optional switch: all starting bounds, maximum
  47 and mean 21.982188528 are unchanged. The shortcut can still shorten
  particular continuations. Daniel initially chose to retain CR1 on 2026-10-13 and
  streamline its comparison and existing-file condition. See the
  [research](decisions/krk-half-no-switch.md).

- [x] Move switches out of the core instructions into **Optional Optimization**,
  as CR0/CF0. Core rank and file play each have six rules. Measure the extension
  with switches applied first whenever available; maximum 47 → 31.

- [x] Align half-board names on 2026-10-14: phase one "build a cage",
  B1–B3; phase two "select rank or file", S1–S3. Update instructions,
  explanations, example games and implementation labels. Playing moves are unchanged.

- [x] Rename half-board phase three "build the final cage and mate" on
  2026-10-14, with FR1–FR6/FF1–FF6 and optional FR0/FF0. Define the final
  cage as a one-rank or one-file cage; align examples and runtime labels.

- [x] Address review15 R15-1/R15-2 on 2026-10-14: restore rook safety
  within FR0/FF0 before minimizing cage depth; move opposition's rank/file
  meaning into The words. Preserve guarded attacked switches. Add regression
  coverage for unsafe, guarded and smallest-safe choices in all eight symmetries;
  independently recheck both complete instruction alignments and all 40 examples.

## Queen versions of the rook methods

- [ ] Evaluate the half-board method with a queen: determine necessary rule
  changes, check queen-specific safety and stalemate, and measure the longest
  lines and moves saved compared with the rook version.
- [ ] Evaluate the quarter-board method with a queen in the same way. Compare
  both queen variants with each other and with the existing KQK method, including
  instruction simplicity and human playability. These are future studies.

## KRK quarter-board: continued simplification

- [x] Verify Claude Code's R5 equal-distance finding: both targets are two
  king moves away in all 1,600 positions. R5's two choices are exactly the
  guarded orthogonal king steps; see the [check](decisions/krk-quarter-r5-equal-targets.md).
- [x] Retain the visual king rules and simplify R5 to a guarded orthogonal
  king step, adopted on 2026-10-13. Keep target geometry in the explanations.
  Place B4's shared-line fact there without adding a geometric proof to
  the instructions; address review13's R13-2, R13-3 and R13-4.
- [x] Check reduce/keep/increase priority using Manhattan distance. It fills
  move gaps but still permits cycles; any reduction is insufficient.
- [x] Check choosing the smallest Manhattan distance among guarded king steps.
  The [equivalence](decisions/krk-quarter-minimum-manhattan.md) reproduces every
  current R3–R5 move set, all starting bounds and the 36-move maximum.
- [x] Decide the minimum-Manhattan proposal: Daniel chose the visual king
  rules with simplified R5 on 2026-10-13. Retain the equivalence research
  without adopting the Manhattan instruction.
- [x] Measure the guarded reduce-or-keep rule using Manhattan distance.
  The [check](decisions/krk-quarter-manhattan-distance.md) finds missing moves
  in 480 method states: a necessary king detour can increase this distance.
  Only 8,976 starts retain guaranteed mate. Keep the proposal unadopted.
- [x] Measure the guarded reduce-or-keep rule using shortest king routes
  that avoid the rook. The [check](decisions/krk-quarter-rook-route-distance.md)
  fixes the prior cycle but finds others; 166,224 starts still admit cycles.
  Keep this proposal unadopted.
- [x] Check Daniel's clarified guarded king rule: reduce distance to Black
  if possible, otherwise keep it unchanged. The
  [complete check](decisions/krk-quarter-king-distance-fallback.md) fills move
  gaps but permits cycles from 166,224 starts. Keep it unadopted.
- [x] Check replacing shrink-target king rules with strict king-distance
  reduction towards Black while guarding the rook. The
  [local check](decisions/krk-quarter-king-distance.md) finds 800 move gaps
  among 3,520 positions needing a king move; keep this proposal unadopted.
- [x] Measure R1 always choosing the smallest cage, crossing permitted.
  The [comparison](decisions/krk-quarter-smallest-shrink.md) preserves mate
  from every start and the 33-move maximum; mean longest line is 24.074.
- [x] Measure R1 shrinking to the smallest cage without crossing Black's
  rank or file, and investigate crossing as an optional shortcut. The
  [research](decisions/krk-quarter-noncrossing-shrink.md) guarantees all starts,
  maximum 36; crossing and non-crossing shrinks never coexist.
- [x] Adopt the blitz-oriented R1: smallest cage without crossing Black's
  rank or file. Reconcile instructions, implementation and examples; do
  not include crossing as an optional tip. See the
  [adoption verification](decisions/krk-quarter-noncrossing-adoption.md).
- [x] Remove C2's smallest-cage requirement and retain any guarded cage.
  The [combined adoption](decisions/krk-quarter-open-cage-task.md) preserves
  mate from all 175,168 starts and the 33-move maximum.
- [x] Define the complete three-White-move mating task once; Q1–Q3 refer
  to it, and C1/B1 directly follow Q1. Align every permitted sequence with
  the implementation's decreasing allowance and independent tablebase tests.
- [x] Add phase Results and move bounds under the explanations, distinguishing
  ordinary connection/building from the separate mating tasks.
- [x] Split the former R2 into restoration, target arrival, moving aside and
  target approach (R2–R5). Define the two shrink targets once. Restore after
  every R3 Black reply, and use R1's phase-four exit for R2 as well.
  The [five-rule check](decisions/krk-quarter-five-reduction-rules.md) confirms
  unique restoration in all 1,392 cases and unchanged permitted moves.
- [ ] Give the remaining ordinary rules explicit continuations, as Daniel
  intends to refine next; the B/R/FR/FF restarts and MR2/MF2 mating
  continuations are now stated. Keep the complete R3-to-R2 manoeuvre and all Black
  replies in scope; resolve any remaining completion exits before removing
  the general phase-Result check.
- [ ] Simplify the rank/file presentation in phases four and five, keeping
  their corresponding finishes clear. This remains a discussion task.

## KQK: an illustrated introduction

Existing candidates include the [three fastest forced games explained by phase](decisions/kqk-fastest-examples.md).
All three enter every phase; their explanations identify each move's rule and
the phase transitions.

- [ ] Select one complete game that actually enters all five phases. Check the
  existing complete game as a candidate; verify every move against the current
  instructions and every phase transition.
- [ ] Present that game before the formal instructions so readers can first see
  the full method in action. Explain each White move in plain chess language,
  showing why its instruction applies and how it advances the phase.
- [ ] Add accurate board images at the start, at phase transitions and at any
  move where the cage or choice is difficult to see. Make the queen's walls,
  the final cage and the target band clear without relying on colour alone.
- [ ] Use the game to demonstrate the scope of the instructions. Keep any
  additional examples needed for rules absent from the game separate; do not
  imply that one line demonstrates every allowed choice or Black reply.
- [ ] Check the introduction with readers: can they explain the phases and
  then play from the instructions? Record where they hesitate or misread.

## KQK: continued simplification

- [x] Check Daniel's 2026-10-12 [K1 knight / K2 adjacency / K3 final order](decisions/kqk-knight-adjacent-finish.md),
  retaining open C1. All 144,508 starts mate; overall maximum remains 32,
  mean cost is 0.063 White moves, and phase two takes at most three moves.
  K2 cannot itself reach knight distance. K3's finishing move is unique
  whenever selected; K2 can still repeat after Black removes adjacency.
- [x] Adopt that preparation order on 2026-10-12 at Daniel's request;
  reconcile its direct K2 continuation and final-cage exits, the instructions
  and examples, and the implementation. Area minimisation is removed.
  Publish it as development work; the formal publication gate stays pending.

- [ ] Make the extra cage-size validity check practical for play, as Daniel
  requested on 2026-10-12. Investigate explaining the tiny invalid cages
  with visible corner pictures and applying this extra check only when
  Black occupies a corner or a neighbouring edge square. Preserve the
  cage's king-outside and queen-safety conditions; distinguish these from
  excluding interior sizes one and two.

- [x] Check the 2026-10-11 [open-C1, three-rule preparation proposal](decisions/kqk-three-rule-preparation.md),
  including K2's no-crossing restriction and its knight-distance completion
  test before Black replies. Every rule supplies a move, but K2 permits
  repetition; 82,008 starts lose the guarantee. Keep the proposal unadopted.
- [ ] Find a progress condition for the proposed adjacent-wall K2 that avoids
  comparing cage areas; an orthogonal move restriction is an untested candidate.
- [x] Check [diagonal preference in F3](decisions/kqk-diagonal-follow.md), retaining
  the F4 distance rule at `97f4ad4`: every two-choice Follow has one diagonal and one straight move;
  guaranteed mate is retained and phase-three/overall maxima fall to 17/25.
- [ ] Decide whether to adopt the F3 diagonal preference; it is recorded as
  development research and is not yet a playing instruction.
- [x] Check the diagonal preference's local disadvantages and
  [game-length statistics](decisions/kqk-diagonal-follow-statistics.md): the
  mean-longest-line improvement is not an ordinary-game average; keep the
  optional-tip and mandatory-rule claims distinct.
- [ ] Decide the structure of optional optimization tips in the explanations
  and try the qualified F3 tip in human practice before changing the basic method.
- [x] Investigate F4 freedom on `97f4ad4`, including every White choice and
  Black reply: [any king step outside the cage](decisions/kqk-f4-king-freedom.md)
  preserves correctness and the 23/32-move bounds, with a mean longest-line
  cost of 0.370 White moves and up to six extra moves for individual starts.
- [x] Adopt that F4 simplification on 2026-10-10: any king step outside the
  cage. Align the instructions, examples, implementation and exhaustive check;
  see [adoption verification](decisions/kqk-f4-adoption.md).
- [x] Replace the four-picture valid-cage definition with interior cage size
  greater than two, adopted on 2026-10-10. Count Black's occupied square;
  exclude the queen's rank and file walls. K2 chooses the smallest valid
  interior size below the current size, retaining every tie.
- [x] Resolve review09's valid-cage wording discrepancy: the new size definition
  excludes the 20 omitted size-one cages and agrees with the former runtime
  validity test on all 80,980 safe cages. See the
  [cage-size verification](decisions/kqk-cage-size.md).
- [x] Resolve R8-1's move-order ambiguity: name the White pieces, start with
  phase-zero Z1, label phase results, and give each rule its continuation.
  Check results before selecting another move; a final cage reached by C1
  or K2 advances directly to phase four or five.
  The 2026-10-10 clarification checks entry conditions after Black's reply.
  Phase three now requires only no final cage; C1 queues phase two and checks
  its entry after Black's reply. Verified against all current graph choices
  and 94,880 earlier C1 successor states, with unchanged permitted moves.
- [ ] Resolve the remaining KQK instruction notes. F1's explicit corner step is
  adopted; F4's king-distance rule was superseded by freedom outside the cage on
  2026-10-10, and the valid-cage definition now uses interior size greater than
  two. Still open:
  - C1's safety clause parses two ways — "a valid cage with the queen not
    attacked by the black king or guarded by our king" can be read as
    "not (attacked or guarded)". L2 states it unambiguously; make C1 match L2.
  - The safety clause has no force in C1, C2, C3 and L2: a knight-distance
    square is never adjacent to Black, and H1's forced post is a knight's move
    from Black's other square. The implementation filters every queen move, so
    the test is redundant in four of eight cases — drop it or say why it is kept.
  - Q1 is checked only at the start and the document does not say why. The
    pattern does arise later: 64 reachable non-mating states have corner
    opposition and the method plays on past a mate in one.
  - The Q1 explanation's list of mates is not exhaustive: it omits the queen
    stepping between the kings. With our king on a3 against Ka1 and the queen on
    c2 the mates are Qb2, Qc1, Qd1 **and Qa2**. A listed pattern is always
    available in all 376 Q1 starts, so nothing breaks, but Q1 says "play the
    mate in one", so the list should not read as closed.
  - "Three squares opposite the final cage" is the wrong word for the band: it
    is parallel to Black's pair, two lines in, running away from the corner.
  - "Invert" carries no chess meaning.
- [x] Resolve review10 R10-1 and R10-2: restore first-applicable-rule order
  and freedom among permitted moves; K2 explicitly includes tied minima.
- [x] Record Daniel's decision to keep phases two and three separate after
  review10 R10-4. Explain that K1 and F3 share their queen-move test.
- [ ] Decide whether to reuse K1's label for F3; the continuations differ,
  and the current labels remain K1 and F3.
- [x] Investigate Daniel's K2 continuation example: [re-enter phase two](decisions/kqk-k2-phase-entry.md)
  after a non-final shrink. Every permitted K2 move and Black reply matches
  the implementation, which already rechecks phase entry; the written
  "continue with K1" does not state that check.
- [x] Daniel rejected K2's proposed "proceed to phase two" continuation on
  2026-10-10: returning to the current phase's entry is unnatural. Preserve
  that investigation as evidence of the former written continuation gap;
  the 2026-10-12 adoption stores the direct K1 restart explicitly.
- [x] Investigate Daniel's alternative: [one smallest valid shrink](decisions/kqk-one-shrink.md)
  in phase two, then phase three. Current F1 fails for 26,908 starts;
  stating its two-and-three placement condition preserves all 144,508 mates
  and the 23/32 bounds, with mean longest line 14.551. Also measure removing
  the knight-distance entry test; all results remain development research.
- [ ] Decide whether to adopt one-shrink preparation with a corresponding F1
  change. Compare the minimum-cage search and individual regressions in human
  practice; the current instructions remain unchanged. Daniel's subsequent
  adjacent-wall proposal addresses his objection to comparing cage areas.
- [x] Measure [adjacent-wall C1 with knight preparation removed](decisions/kqk-adjacent-cage.md),
  including every permitted move, Black reply and new reachable position.
  With the explicit F1 placement condition, all 144,508 starts mate; maxima
  remain 23/32, with mean longest-line cost 0.625 and individual cost up to 21.
  C2/C3 restart C1 directly, without silently rechecking phase entry.
- [ ] Decide whether to adopt the adjacent-wall C1 proposal and its F1 condition;
  reconcile the phase entry, examples, labels and implementation if adopted,
  and compare actual human playability with the current method.
- [x] Check Daniel's revision after requesting implementation: keep phase two
  with [K1 alone](decisions/kqk-adjacent-k1.md). Every needed non-corner preparation
  succeeds in one move, but non-final corners have no valid K1 move; 21,792
  starts lose the mating guarantee. He dislikes the conditional F1, so hold
  the implementation draft while the corner treatment is resolved.
- [x] Check the proposed [corner K1 followed by knight-distance K2](decisions/kqk-adjacent-corner-prep.md):
  K1 finishes uniquely in 2,440 preparation positions, but cannot finish in
  one move in 1,032; 14,048 starts lose the guarantee. A separate local check
  covers every failed position with a two-move adjacent-wall corner setup.
- [ ] Resume the full-method measurement of that two-move corner task only
  when Daniel requests it. He explicitly stopped further checking on
  2026-10-10; the draft checker has no completed global results.
- [ ] Resolve the smaller KQK presentation items:
  - Phases three, four and five have no Information paragraph, which
    PROJECT_DNA.md asks for. Measured: phase three at most **23** White moves,
    queen and king; phase four at most **6**, king only; phase five **1**, queen.
    Nothing states that 32 of 50 leaves 18 moves under the fifty-move rule.
  - Retired vocabulary in three places. Validity is now cage size, but the
    phase-three explanation still says "would leave only one unattacked square
    in the cage. Such a cage is invalid", the Qc7 example still says "a8 is the
    cage's only unattacked square", and the phase-three table is still headed
    "Queen positions leaving only one unattacked square". The phase-one
    explanation's use of "unattacked" is different and fine.
  - Z1's list of mates is not exhaustive. With Black on a1, our king on c1 and
    the queen on c2, Z1 permits **Qb1**, Qb2 and Qa4; with our king on a3 it
    permits **Qa2**, Qb2, Qc1 and Qd1. The explanation omits the queen stepping
    between the kings in both.
  - "Three squares opposite the final cage" still calls the band opposite when it
    is parallel to Black's pair, two lines in, running away from the corner.
  - "King distance" is now used only to define "target band distance". Folding it
    in — "the larger of the file and rank difference between our king and the
    nearest band square" — removes an entry from the Words.
- [x] Repair K2's final-cage exit and make F3's check timing explicit:
  check for the final cage immediately after White's move, then advance to
  phase four after Black's reply; otherwise restart K1 or F1 after that reply.
  K2 no longer blindly restarts K1 after establishing the final cage.
- [x] Adopt explicit completion and phase-exit instructions, so the player
  recognizes a finishing task before playing it, with continuations in each
  phase. The proposed corner-or-edge-neighbour trigger does
  not guarantee an immediate final cage; see the
  [verified counterexamples and counts](decisions/kqk-phase-three-near-corner-trigger.md).
- [ ] Review the remaining vocabulary. Keep only terms that help the reader;
  assume ordinary chess knowledge rather than defining familiar chess words.
- [ ] Read through each phase for clarity and consistent terminology. Keep
  playing rules, explanations and examples visibly distinct, with explanations
  and examples in phase order.
- [ ] Use reader feedback to simplify wording and presentation, and verify any
  proposed change to the playing rules before adopting it.
