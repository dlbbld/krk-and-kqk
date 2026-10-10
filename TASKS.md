# Development tasks

The aim is a method a reader can understand and remember with as little effort
as possible. These are development tasks, not approval to publish. Publication
requirements remain in [publication readiness](review/publication-readiness.md).

## KQK: an illustrated introduction

Existing candidates include the [three fastest forced games explained by phase](review/kqk-fastest-examples.md).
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

- [x] Check [diagonal preference in F3](review/kqk-diagonal-follow.md), retaining
  the F4 distance rule at `97f4ad4`: every two-choice Follow has one diagonal and one straight move;
  guaranteed mate is retained and phase-three/overall maxima fall to 17/25.
- [ ] Decide whether to adopt the F3 diagonal preference; it is recorded as
  development research and is not yet a playing instruction.
- [x] Check the diagonal preference's local disadvantages and
  [game-length statistics](review/kqk-diagonal-follow-statistics.md): the
  mean-longest-line improvement is not an ordinary-game average; keep the
  optional-tip and mandatory-rule claims distinct.
- [ ] Decide the structure of optional optimization tips in the explanations
  and try the qualified F3 tip in human practice before changing the basic method.
- [x] Investigate F4 freedom on `97f4ad4`, including every White choice and
  Black reply: [any king step outside the cage](review/kqk-f4-king-freedom.md)
  preserves correctness and the 23/32-move bounds, with a mean longest-line
  cost of 0.370 White moves and up to six extra moves for individual starts.
- [x] Adopt that F4 simplification on 2026-10-10: any king step outside the
  cage. Align the instructions, examples, implementation and exhaustive check;
  see [adoption verification](review/kqk-f4-adoption.md).
- [x] Replace the four-picture valid-cage definition with interior cage size
  greater than two, adopted on 2026-10-10. Count Black's occupied square;
  exclude the queen's rank and file walls. K2 chooses the smallest valid
  interior size below the current size, retaining every tie.
- [x] Resolve review09's valid-cage wording discrepancy: the new size definition
  excludes the 20 omitted size-one cages and agrees with the former runtime
  validity test on all 80,980 safe cages. See the
  [cage-size verification](review/kqk-cage-size.md).
- [x] Resolve R8-1's move-order ambiguity: name the White pieces, start with
  phase-zero Z1, label phase results, and give each rule its continuation.
  Check results before selecting another move; a final cage reached by C1
  or K2 advances directly to phase four or five.
  The 2026-10-10 clarification checks entry conditions after Black's reply.
  Phase three now requires only no final cage; C1 queues phase two and checks
  its entry after Black's reply. Verified against all current graph choices
  and 94,880 earlier C1 successor states, with unchanged permitted moves.
- [ ] Review the remaining [review08 findings](review/review08.md). F1's explicit
  corner step is adopted; F4's king-distance rule was superseded by freedom
  outside the cage on 2026-10-10. The valid-cage
  definition now uses interior size greater than two.
- [x] Resolve review10 R10-1 and R10-2: restore first-applicable-rule order
  and freedom among permitted moves; K2 explicitly includes tied minima.
- [x] Record Daniel's decision to keep phases two and three separate after
  review10 R10-4. Explain that K1 and F3 share their queen-move test.
- [ ] Decide whether to reuse K1's label for F3; the continuations differ,
  and the current labels remain K1 and F3.
- [ ] Review the smaller presentation suggestions in
  [review10](review/review10.md#r10-5-smaller-items): missing phase Information,
  validity explanations, Z1's mating examples, band wording and vocabulary.
- [x] Repair K2's final-cage exit and make F3's check timing explicit:
  check for the final cage immediately after White's move, then advance to
  phase four after Black's reply; otherwise restart K1 or F1 after that reply.
  K2 no longer blindly restarts K1 after establishing the final cage.
- [x] Adopt explicit completion and phase-exit instructions, so the player
  recognizes a finishing task before playing it, with continuations in each
  phase. The proposed corner-or-edge-neighbour trigger does
  not guarantee an immediate final cage; see the
  [verified counterexamples and counts](review/kqk-phase-three-near-corner-trigger.md).
- [ ] Review the remaining vocabulary. Keep only terms that help the reader;
  assume ordinary chess knowledge rather than defining familiar chess words.
- [ ] Read through each phase for clarity and consistent terminology. Keep
  playing rules, explanations and examples visibly distinct, with explanations
  and examples in phase order.
- [ ] Use reader feedback to simplify wording and presentation, and verify any
  proposed change to the playing rules before adopting it.
