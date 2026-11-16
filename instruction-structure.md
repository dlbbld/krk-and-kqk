# Instruction structure

Agreed with Daniel on 2026-10-25. This scheme governs the playing
instructions in all method documents under `docs/methods/`.


For the three article methods, Daniel approved the 2026-11-16 structure:
introduction, plan of play, definitions, how to follow the instructions,
playing instructions, then explanations and verification. The introduction
states the domain, zero halfmove clock and mating guarantee. The common
reading guidance presents the move-availability guarantees as ordinary text.
Within a rule, only its number and name are bold.

KRK quarter-board 4.R4/4.F4 now give three exhaustive geometric cases. Their
initial If selects a movement within an unconditional final rule, as in 2.3.
The king shrink targets are determined at phase level before checking 3.2-3.4.

## Rule identifiers

Since 2026-10-30, all six methods use phase.rule numbers, with R/F for
rank/file branches. Descriptive titles carry the meaning; the number locates
the rule. Existing zero rules retain zero. A committed second step is a step
of its parent rule, not a new rule. See the [convention and former-label
lookup](docs/rule-numbering.md). This renaming changes no playing instruction.

## Continuations

Phases go forward only. Once you leave or skip a phase, never return to it.

Choose the continuation by what is known at the point when it takes effect:

| Situation | Wording | What the player does |
| --- | --- | --- |
| Restart the current phase or its selected rank/file direction | “continue with” its first playing rule | Scan from that rule, without rechecking phase entry or repeating direction selection. |
| A later phase is certain to apply | “continue with” its first appropriate playing rule | Enter directly at that rule, without rechecking the phase's entry condition. |
| A later phase may apply, but may also need to be skipped | “proceed to phase …” | Check that phase's entry condition; enter if it holds, otherwise skip forward and check the next phase. |
| A later phase begins with a required, unlabelled direction-selection step | “proceed to phase …” | Enter the phase and complete that selection before scanning the chosen direction's rules. |

Naming a rule identifies where the scan starts; it does not assert that the
rule supplies the next move. Check from there in order and use the first
rule that supplies a candidate. For example, “continue with 5.R1” allows
5.R2 to apply if 5.R1 does not.

Use the first rule appropriate to the established playing direction: 5.R1
for rank play, 5.F1 for file play. A direct continuation does not ask the
player to select the direction again.

The direction-selection row is an explicit exception to naming the first
rule when entry is guaranteed. Both half-board methods begin phase two
with “Select rank or file”. Retain the phase-two references from 1.1 and
from KQK 1.2's cage branch so the player makes that choice. Once selected,
ordinary 2.R1/2.F1 restarts do not repeat it.

Rules explicitly say when to advance. Do not ask the player to recheck
the current phase's entry condition after every move or Black reply.
Preserve the stated timing of any conditional continuation: a test after
White's move is different from a test after Black's reply. A guarantee used
to name a destination rule must hold when that continuation takes effect,
including after every permitted Black reply if it follows Black's move.

Preserve explicit steps that carry memory, such as completing a selected
two-move manoeuvre or playing a prescribed mate after a waiting move.
These are not ordinary phase restarts. Mate ends play.

## Rule conditions

Added at Daniel's request on 2026-10-27. Every playing rule has one of two
forms:

- **Conditional:** the condition starts with “If”: “If the queen is not in a
  corner, move it to a corner …”. Use this form for every condition the player
  must check.
- **Unconditional:** the rule gives the move: “Move the queen to another
  corner …”. A final rule may first state the guaranteed position when that
  identifies its target: Knight Push 3.R5/3.F5 state “Our king is on the waiting move target”;
  KQK quarter-board 3.5 states “Our king is at king distance one from a queen
  shrink target”. These are statements, not conditions for the player to
  check. Such a rule always supplies a move, so reading in order stops there.

An unconditional rule must be the last rule that can be reached by reading
in order. That is the last rule of a phase or of a selected direction, or a
rule whose following rules are reached only by a continuation that names them.
The rule before the last one therefore always starts with “If”. Daniel
clarified on 2026-10-27 that the last rule of a phase or selected direction
does not start with “If”. KRK quarter-board 5.R2/5.F2 give only their two rook
moves; they do not restate Black's position. Optional switch rules are conditional
extensions, not final rules of a phase.

Daniel allowed one exception on 2026-11-13. The template exists to avoid an
unnecessary “If”. KRK quarter-board 2.3 has a necessary one: the player must
see whether the rook is on our king's rank or on our king's file, and avoiding
“If” there would not read naturally. Its wording is “If the rook is on our
king's rank, move it one square along its file, in either direction. Otherwise
the rook is on our king's file: move it one square along its rank, in either
direction”. The sentence after “Otherwise” names the only remaining case; it
is not a second check. The rule still always supplies a move, so reading in
order stops there.

Do not disguise a condition the player must check as a fact before a colon or
as a separate sentence, as in “The queen is not in a corner: move it to a
corner”. The final-rule statements approved above describe a position already
guaranteed by reaching that rule. A preparatory step that the condition
needs may come first, as in KQK half-board 1.1's exclusion, KRK half-board
2.R6's “Determine the king approach square anew” or KQK
quarter-board 3.3's “Determine the queen shrink targets from the queen's
current square”; the condition that follows still starts with “If”.

## Examples: KRK quarter-board

- 1.2 proceeds to phase three. Phase two is already unnecessary; phase three
  can itself be skipped if its entry condition does not hold.
- 1.3 proceeds to phase two. After Black's reply, that phase may apply or
  may need to be skipped because there is already a cage.
- 4.R2 continues with 5.R1, and 4.F2 with 5.F1. The target cage is established
  and persists after Black's reply, so phase five's entry need not be
  checked again.
- 5.R2 and 5.F2 are two-move manoeuvres since 2026-11-13: the waiting move,
  then after Black's reply the mating move as step 2. No rule is named and no
  phase entry is checked between the two moves.

## Applying the scheme

Keep the shared reading guidance consistent across methods. Explain chess
properties that justify a guaranteed continuation in the method's
explanation; do not turn those properties into extra checks for the player.

The five-method walkthrough and consistency check are recorded in the
[structure check](decisions/instruction-structure-check.md). This scheme
is not approval to change moves, priorities, remembered steps or
conditional tests during future reviews.
