# Development tasks

The aim is a method a reader can understand and remember with as little effort
as possible. These are development tasks, not approval to publish. Publication
requirements remain in [publication readiness](publication-readiness.md).
Completed and superseded tasks are removed; their history remains in Git and
the permanent decision records.

## Queen versions of the rook methods

- [ ] Evaluate the half-board method with a queen: determine necessary rule
  changes, check queen-specific safety and stalemate, and measure the longest
  lines and moves saved compared with the rook version. Begin with startup and
  cage building; removing phase zero and always building a cage on the first
  queen move are proposals to investigate. Discuss the written adaptation before
  implementing a complete controller in `src/kqk/half.rs`. Keep its policy
  independent of the rook and cage-knight methods; extract genuinely shared
  mechanics into common modules with regression checks for all affected methods.
  The [startup investigation](decisions/kqk-half-startup.md) disproves the
  universal first-move cage claim and finds stalemate choices in a literal B1
  adaptation. With stalemate excluded before minimizing B1 depth, the
  [complete B1--B3 check](decisions/kqk-half-build.md) verifies cage building or
  checkmate within three White moves from every uncaged start. B3 cannot simply
  be deleted or replaced by unrestricted repeated edge-line moves. The
  [phase-zero check](decisions/kqk-half-no-quick.md) confirms that all 48 original
  startup shapes and all 376 corner-opposition starts mate without a startup
  override, within nine White moves. Daniel then requested a temporary global
  exclusion of stalemate candidates. The
  [global-exclusion check](decisions/kqk-half-no-stalemate.md) finds zero move
  gaps across 153,804 position-and-axis states and universal mate from all
  144,508 starts, with maximum 47 White moves. Filter before depth minimization
  and use the first rule with remaining candidates: FR1/FF1 can give way to
  FR2/FF2, and a rejected king approach can reach the existing waiting rule
  while the king is off its target. Next discuss the human-facing treatment
  of stalemate and whether visible geometry can reduce the burden of a global
  check. Draft the complete instructions before implementing the production
  controller; any changed selection or rule wording needs renewed validation.
- [ ] Evaluate the quarter-board method with a queen in the same way. Compare
  both queen variants with each other and with the existing KQK method, including
  instruction simplicity and human playability. These are future studies.

## KRK half-board: wording

- [ ] FF2's bare rule carries "(never increases distance to mate)", added on
  2026-10-14 without a recorded check, an undefined metric and no matching
  statement on FR2. Remove the parenthetical, or verify it, define the measure
  and state it for both FR2 and FF2 in the explanations. Daniel decides; the
  wording shipped unchanged in development release 0.3.0.

## KRK quarter-board: continued simplification

- [ ] Make the remaining phase-completion exits explicit before removing the
  general phase-Result check. Ordinary rules already state their continuations;
  in particular, FR1/FR2 and FF1/FF2 still restart their own phase even when the
  final cage has been reached, relying on that general check to advance to mate.
  Preserve the complete R3-to-R2 manoeuvre and all Black replies.
- [ ] Simplify the rank/file presentation in phases four and five, keeping
  their corresponding finishes clear. This remains a discussion task.

## KQK: an illustrated introduction

Use the existing [complete 13-move game](docs/methods/kqk-cage-knight-method.md#a-complete-game),
starting with White Kf2/Qg2 against Kc4. Checked against the current permitted
moves and phase-aware model on 2026-10-14: it enters phases one through five,
with C1, K1, F3, T2/T1 and M1, and ends in legal checkmate.
The [three fastest games explained by phase](decisions/kqk-fastest-examples.md)
are additional historical candidates; their recorded version should not be
mistaken for current validation.

- [ ] Present the selected game before the formal instructions so readers can
  first see the full method in action. Explain each White move in plain chess
  language, showing why its instruction applies and how it advances the phase.
- [ ] Add accurate board images at the start, at phase transitions and at any
  move where the cage or choice is difficult to see. Make the queen's walls,
  the final cage and the target band clear without relying on colour alone.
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
    at most **6**, king only; phase five **1**, queen. Explain the 18-move margin
    between the method's 32-move maximum and the fifty-move limit, with the
    starting move-counter assumption made clear.
  - Update the three retired validity descriptions: the phase-three explanation
    says "would leave only one unattacked square in the cage. Such a cage is
    invalid", the Qc7 example says "a8 is the cage's only unattacked square",
    and the table is headed "Queen positions leaving only one unattacked
    square". Align these with interior cage size greater than two. The
    phase-one explanation's use of "unattacked" is different and fine.
  - Explain why Z1 is a startup check rather than a rule repeated during play.
    The startup-only scope is established; its reason is not explained there.
    In the current graph, 64 reachable states outside Z1 have corner opposition
    and a mate in one: 56 play past that mate (24 C1, 32 K3), while 8 M1 states
    play the mate. Explain the startup scope without implying all 64 skip mate.
  - Make Z1's list of mates explicitly illustrative or include the omitted
    queen moves between the kings: **Qb1** with our king c1, queen c2 and Black
    a1; **Qa2** with our king a3, queen c2 and Black a1.
  - Replace "Three squares opposite the final cage" with wording matching the
    band's geometry: parallel to Black's pair, two lines inward.
  - Consider folding the king-distance definition into target band distance
    to remove an entry from The words; this is a choice, not an adopted change.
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
