# Development tasks

The aim is a method a reader can understand and remember with as little effort
as possible. These are development tasks, not approval to publish. Publication
requirements remain in [publication readiness](publication-readiness.md).
Completed and superseded tasks are removed; their history remains in Git and
the permanent decision records.

## Queen versions of the rook methods

- [ ] Remove the KQK half-board method's global stalemate prohibition and replace
  it with concrete playing rules that guide the player around the specific
  stalemate moves. Daniel specified this goal on 2026-10-14: checking for
  stalemate globally puts too much burden on the player and leaves the work of
  designing that guidance undone. Identify the actual stalemate patterns and
  verify their replacements under every permitted choice and Black reply.
  The [development baseline](docs/methods/kqk-half-board-method.md) and independent
  Rust controller are now implemented with the global prohibition, no phase
  zero and FR3/FF3 removed. [Simplification verification](decisions/kqk-half-remove-evade.md)
  checks every allowed choice and reply: all 144,508 starts mate within 47
  White moves. Retain this evidence as the filtered baseline; the replacement
  must work without a global stalemate check, including during cage selection
  and king approach.
  Measured on 2026-10-15, reviewed by Claude and Codex: every stalemate the
  unfiltered rules would offer has Black in a corner and our queen a knight's
  move from it, such as Qb6 or Qc7 against Ka8. The queen gives that stalemate
  on its own. Two local restrictions together reproduce the current move set
  exactly, with zero rule, move or continuation differences in all 194,492
  states, maximum 47:
  1. In B1, FR1 and FF1, exclude queen destinations a knight's move from Black
     in a corner, before choosing the smallest cage.
  2. In FR5 and FF5, skip the king approach when Black is in a corner and the
     queen already stands a knight's move from it. FR6/FF6 then waits.

  The queen restriction alone is not enough: it leaves 188 stalemating FR5 and
  188 FF5 king moves, for example Ka1/Qc7 v Ka8, Kb2. A broader alternative
  skips the king approach whenever Black is on any edge with the queen a
  knight's move away. In an experimental model it also mates from every start,
  maximum 48. It removes 2,296 safe king approaches per axis, so it is a
  different method rather than an equivalent one. Daniel decides which
  wording, if either, to adopt. Neither is implemented. Codex's review checker
  for these figures is retained at `880a3f6`/`7f97bd4` in the exchange folder.
  Re-measure with a permanent checker before adoption.
- [ ] Fix two KQK half-board wording points from the 2026-10-14 review:
  - The **king target square** exists only when Black stands on the line next
    to the queen's line, but the definition does not say so. FR5/FF5 are never
    reached otherwise: in all 194,492 states, FR1/FF1 or FR2/FF2 supply a move
    first. Either say this in the phase-three explanation, or begin the
    definition with "With Black on the line next to the queen".
  - **Vocabulary.** "King distance" is defined but never used. "Final cage" is
    used only in phase three's heading. "Remain on our king's side of the chosen
    queen boundary" uses an undefined term, and the clause is redundant: a step
    towards the target never crosses the queen's line.
- [ ] Investigate further KQK half-board simplification. Every remaining rule
  fires in the checked graph; this does not establish that each is necessary
  under a redesigned method. Validate complete move sets and remembered
  continuations after each adopted change.
- [ ] Compare the queen half-board baseline with the rook half-board and queen
  cage-knight methods, distinguishing worst-case length, allowed choices and
  human playability. The written instructions need independent interpretation
  and actual human practice before the publication gate can be satisfied.
- [ ] Remove the KQK quarter-board proposal's global stalemate prohibition and
  replace it with concrete playing rules for the specific stalemate moves.
  Daniel specified the same goal for this method on 2026-10-14: the instructions
  must guide the player rather than burden them with checking every move for
  stalemate. Address the connection cases where all direct connecting moves
  stalemate, including the 208 positions identified by the
  [connection check](decisions/kqk-quarter-connection.md), and investigate later
  phases for further patterns. Verify that every permitted choice and Black
  reply remains covered without a global stalemate check.
- [ ] Continue the queen quarter-board investigation beyond phase one. The
  [connection check](decisions/kqk-quarter-connection.md) verifies C2--C4 with the
  global stalemate filter and without C1: every unconnected start connects or
  mates within three White moves. Discuss C4's necessary entry wording: it must
  remain available when all direct connections would stalemate; the literal
  unfiltered test leaves 208 move gaps. Check cage building, reduction, final
  cage and mating before settling whether the whole method can omit phase zero.
  Compare both queen variants with each other and with cage-knight, including
  instruction simplicity and human playability. No full quarter-board adoption
  is implied by the phase-one result.
- [ ] Develop the queen quarter-board route into the cage-knight final cage,
  followed by its target-band king march and mate-in-one phase, as Daniel
  specified on 2026-10-14. For a8, the queen targets are d7 or b5; the old rook
  targets c7/b6 are too close. The [bounded check](decisions/kqk-quarter-final-cage.md)
  verifies final construction from guarded one-line cages with at least three
  interior squares: stop at the new queen target, and guide our king toward
  c6 while guarding the queen and staying outside the cage. All 576 nonfinal
  entries finish within seven White moves without a global stalemate filter.
  Earlier phases must still deliver that entry: prevent or explicitly handle
  too-small cages, and check R1's shrink choices and R3--R2 restoration.
  R4 is unused under the original queen reduction priorities and can be omitted
  there; recheck the complete reduction after adapting its stopping conditions.
  No whole-method or human-usability guarantee follows from this bounded check.
- [ ] Resolve the queen quarter-board two-line transition. Daniel's
  [Qd7--Qe7 example and Kf6 stalemate](decisions/kqk-quarter-two-line.md) are
  verified. Prefer creating the final cage directly, then a safe one-line cage;
  the queen may be unguarded if unattacked. Discuss the blanket R3 ban: under
  the remaining rules it permits repetition from 424 of 1,352 two-line starts.
  The tested queen-first variant retains ordinary R1 and R3--R2 when needed,
  and succeeds from all 1,352 starts within thirteen White moves, using the
  temporary global stalemate filter. This refinement needs Daniel's decision.
  Check the subsequent finish for unguarded nonfinal one-line exits; the earlier
  guarded-entry proof does not cover them. Retain the separate task of replacing
  the global stalemate prohibition with concrete guidance.

## KRK half-board: wording

- [ ] FF2's bare rule carries "(never increases distance to mate)", added on
  2026-10-14 without a recorded check, an undefined metric and no matching
  statement on FR2. Remove the parenthetical, or verify it, define the measure
  and state it for both FR2 and FF2 in the explanations. Daniel decides; the
  wording shipped unchanged in development release 0.3.0.

## KRK quarter-board: continued simplification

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
