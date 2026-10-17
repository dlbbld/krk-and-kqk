# Development tasks

The aim is a method a reader can understand and remember with as little effort
as possible. These are development tasks, not approval to publish. Publication
requirements remain in [publication readiness](publication-readiness.md).
Completed and superseded tasks are removed; their history remains in Git and
the permanent decision records.

## Queen versions of the rook methods

- [ ] Once the revised KQK quarter-board method works as a whole, align the
  KQK half-board phase zero with its improved corner preparation. Z2 requires
  both the cage lock square and its orthogonal neighbour on the board edge
  to be unoccupied. If either is occupied by our king, use Z3's perpendicular
  queen move followed by Z4's diagonal move to the other cage lock square,
  covering both the blocked destination and the former wall case. Adapt the
  local continuations to the half-board finish and verify the complete
  half-board method after the change. Defer this alignment until the
  quarter-board verification is complete; the bounded phase-zero check alone
  does not trigger it.
- [ ] Fix two KQK half-board wording points from the 2026-10-14 review:
  - The **king approach square** exists only when Black stands on the line next
    to the queen's line, but the definition does not say so. The approach rules (now FR6/FF6) are never
    reached otherwise in the reviewed 194,492-state baseline: FR1/FF1 or FR2/FF2 supply a move
    first. Either say this in the phase-three explanation, or begin the
    definition with "With Black on the line next to the queen".
  - **Vocabulary.** "Remain on our king's side of the chosen queen boundary"
    uses an undefined term, and the clause is redundant: a step
    towards the target never crosses the queen's line.
- [ ] Move the half-board explanation's development history (global-filter
  baseline and earlier implementations) into the existing decision
  records before presenting the document to learners. This is the remaining
  K4 cleanup, alongside the two wording points above.
- [ ] Investigate further KQK half-board simplification. Every remaining rule
  fires in the checked graph; this does not establish that each is necessary
  under a redesigned method. Validate complete move sets and remembered
  continuations after each adopted change.
- [ ] Compare the queen half-board baseline with the rook half-board and queen
  cage-knight methods, distinguishing worst-case length, allowed choices and
  human playability. The written instructions need independent interpretation
  and actual human practice before the publication gate can be satisfied.
- [ ] Check the complete one-line-cage route in the unconnected KQK
  quarter-board method. B1 proceeds to phase two, whose single queen move
  shrinks orthogonally or diagonally as much as possible. The merged phase
  three starts with R1, creating the smallest available non-forbidden one-line
  cage. Otherwise R2–R4 shrink or support shrinking, then retry R1 after
  Black's reply. Queen shrink targets exist for interior dimensions greater
  than one; R4 must keep supporting the same target. Phase four follows the
  line to the cage lock square; phase five performs the fixed-square finish.
  Include existing one-line cages and B1 handovers, especially Ka3/Qb2
  against Kd1 and Ka1/Qb1 against Ka3 with Qb2 Ka4. Phases two through five
  have a scoped implementation and check; the complete revised method
  remains untested. Report any missing instruction for Daniel's agreement
  rather than adding a hidden fallback. The old connected quarter-board
  method remains discarded.
- [ ] Verify the complete revised KQK quarter-board method and every
  explicit handover after its remaining rules are agreed. Include every
  permitted White choice and Black reply, legal starting cages, stalemate,
  queen capture, move gaps, repetition and the 50-move requirement with an
  initial half-move clock of zero. Keep the definition and timing questions
  in the cage-definition backlog separate from additional player tasks.

## KRK half-board: wording

- [ ] FF2's bare rule carries "(never increases distance to mate)", added on
  2026-10-14 without a recorded check, an undefined metric and no matching
  statement on FR2. Remove the parenthetical, or verify it, define the measure
  and state it for both FR2 and FF2 in the explanations. Daniel decides; the
  wording shipped unchanged in development release 0.3.0.

## KRK quarter-board: continued simplification

- [ ] Make the cage definition explicit and internally consistent. Distinguish
  the rectangle including the rook's bordering rank, file and square from the
  squares where Black's king may stand. Define "inside" and "outside" before
  using them: specify how the rook's rank, file and square, and the board-edge
  and corner squares, belong to the relevant sets. State Black's permitted
  region directly instead of implicitly defining it through the later sentence
  "There is no cage if Black stands on the rook's rank or file." Keep our
  king's outside condition, rook protection and cage-size counting consistent
  with those definitions. Check the corresponding queen cage definitions for
  the same ambiguity; distinguish wording clarification from any change to
  permitted play.
- [ ] Resolve when a cage is evaluated and what queen safety means in the KQK
  quarter-board definition. Distinguish phase entry with White to move, a
  proposed cage immediately after White's move with Black to move, and the
  position after Black's reply. Decide explicitly whether one position-based
  definition covers all three, and check whether every permitted Black reply
  preserves a cage established by White; do not leave these timing assumptions
  hidden in the controller or checker. In a legal White-to-move KQK position,
  Black's king cannot be adjacent to the queen, whereas White can move the
  queen next to Black's king with check and protection from our king. Explain
  this distinction accurately. Review the wording "unattacked or guarded" and
  consider the direct chess wording "Black cannot capture the queen"; verify
  its exact scope before adopting it. Keep this as definition work in the
  backlog, not an additional player check or an adopted playing-rule change.
- [ ] Simplify the rank/file presentation in phases four and five, keeping
  their corresponding finishes clear. This remains a discussion task.

## KQK: an illustrated introduction

Use the existing [complete 14-move game](docs/methods/kqk-cage-knight-method.md#a-complete-game),
starting with White Kf2/Qg2 against Kc4. Updated on 2026-10-15 for the support mating square: it enters phases one
through five, with C1, K1, F3, T1 and M1.
The [three fastest games explained by phase](decisions/kqk-fastest-examples.md)
are additional historical candidates; their recorded version should not be
mistaken for current validation.

- [ ] Present the selected game before the formal instructions so readers can
  first see the full method in action. Explain each White move in plain chess
  language, showing why its instruction applies and how it advances the phase.
- [ ] Add accurate board images at the start, at phase transitions and at any
  move where the cage or choice is difficult to see. Make the queen's walls,
  the final cage and the support mating square clear without relying on colour alone.
- [ ] Use the game to demonstrate the scope of the instructions. Keep any
  additional examples needed for rules absent from the game separate; do not
  imply that one line demonstrates every allowed choice or Black reply.
- [ ] Check the introduction with readers: can they explain the phases and
  then play from the instructions? Record where they hesitate or misread.

## KQK: continued simplification

- [ ] Make the extra cage-size validity check practical for play, as Daniel
  requested on 2026-10-12. The details already list the size-one/size-two corner
  configurations. Add visible board pictures and check the scope of applying
  the extra size test only when Black occupies a corner or a neighbouring edge
  square. Preserve the cage's king-outside and queen-safety conditions.
- [ ] Decide whether to adopt the F3 diagonal preference. The
  [investigation](decisions/kqk-diagonal-follow.md) measures an earlier version;
  it remains development research, not a current playing instruction. Verify
  the proposal against the current method before any adoption.
- [ ] Decide the structure of optional optimization tips and try the qualified
  F3 tip in human practice before changing the basic method. Keep the
  [game-length statistics](decisions/kqk-diagonal-follow-statistics.md) distinct
  from ordinary-game averages and distinguish optional from mandatory play.
- [ ] Decide whether to reuse K1's label for F3; the continuations differ,
  and the current labels remain K1 and F3.
- [ ] Resolve the remaining KQK presentation items:
  - Add phase information to the explanations of phases three, four and five.
    Measured: phase three at most **23** White moves, queen and king; phase four
    at most **7**, king only; phase five **1**, queen. Explain the 17-move margin
    between the method's 33-move maximum and the fifty-move limit, with the
    assumption of a starting half-move clock of zero made clear.
  - Update the three retired validity descriptions: the phase-three explanation
    says "would leave only one unattacked square in the cage. Such a cage is
    invalid", the Qc7 example says "a8 is the cage's only unattacked square",
    and the table is headed "Queen positions leaving only one unattacked
    square". Align these with interior cage size greater than two. The
    phase-one explanation's use of "unattacked" is different and fine.
  - Explain why Z1 is a startup check rather than a rule repeated during play.
    The startup-only scope is established; its reason is not explained there.
    Recount later corner-opposition positions under the fixed-square finish
    before illustrating how the method continues after startup.
  - Make Z1's list of mates explicitly illustrative or include the omitted
    queen moves between the kings: **Qb1** with our king c1, queen c2 and Black
    a1; **Qa2** with our king a3, queen c2 and Black a1.
- [ ] Review the remaining vocabulary. Keep only terms that help the reader;
  assume ordinary chess knowledge rather than defining familiar chess words.
  In particular, assess whether "Invert" helps a reader remember F2's action.
- [ ] Read through each phase for clarity and consistent terminology. Keep
  playing rules, explanations and examples visibly distinct, with explanations
  and examples in phase order.
- [ ] Use reader feedback to simplify wording and presentation, and verify any
  proposed change to the playing rules before adopting it.

## Checker maintenance

- [ ] Move the remaining live checkers' default result destinations from
  permanent evidence to ignored `target/`, with an explicit option for recording
  new evidence. Preserve historical files and update any output dependencies;
  the current KQK rule checker already follows this convention.

## Paused research

- [ ] Resume the full-method measurement of the
  [two-move corner task](decisions/kqk-adjacent-corner-prep.md) only when Daniel
  requests it. He explicitly stopped further checking on 2026-10-10; the draft
  checker has no completed global results. The subsequent K1–K2–K3 adoption
  did not resume this experiment.
