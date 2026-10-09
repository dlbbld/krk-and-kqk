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

- [x] Adopt the [four-picture valid-cage definition](review/kqk-geometric-valid-cage.md):
  queen at knight distance from a corner, with Black either in that corner or
  diagonally adjacent on a neighbouring edge square. Verified exhaustively.
  M1 has no cage condition on its mating move; earlier phases gain no mate override.
- [ ] Review the remaining [review08 findings](review/review08.md), beginning
  with R8-1: clarify when phase goals are checked after Black's reply and how a
  final cage reached in an earlier phase advances the method. H1's explicit
  corner step, H4's use of king distance and the four-picture valid-cage
  definition are adopted.
- [ ] Investigate explicit completion and phase-exit instructions, so the player
  recognizes a finishing task before playing it. Start with phase three, then
  review the other phases. The proposed corner-or-edge-neighbour trigger does
  not guarantee an immediate final cage; see the
  [verified counterexamples and counts](review/kqk-phase-three-near-corner-trigger.md).
- [ ] Review the remaining vocabulary. Keep only terms that help the reader;
  assume ordinary chess knowledge rather than defining familiar chess words.
- [ ] Read through each phase for clarity and consistent terminology. Keep
  playing rules, explanations and examples visibly distinct, with explanations
  and examples in phase order.
- [ ] Use reader feedback to simplify wording and presentation, and verify any
  proposed change to the playing rules before adopting it.
