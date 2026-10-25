# Instruction structure

Agreed with Daniel on 2026-10-25. This scheme governs the playing
instructions in all method documents under `docs/methods/`.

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
rule that supplies a candidate. For example, “continue with MR1” allows
MR2 to apply if MR1 does not.

Use the first rule appropriate to the established playing direction: MR1
for rank play, MF1 for file play. A direct continuation does not ask the
player to select the direction again.

The direction-selection row is an explicit exception to naming the first
rule when entry is guaranteed. Both half-board methods begin phase two
with “Select rank or file”. Retain the phase-two references from B1 and
from KQK B2's cage branch so the player makes that choice. Once selected,
ordinary FR1/FF1 restarts do not repeat it.

Rules explicitly say when to advance. Do not ask the player to recheck
the current phase's entry condition after every move or Black reply.
Preserve the stated timing of any conditional continuation: a test after
White's move is different from a test after Black's reply. A guarantee used
to name a destination rule must hold when that continuation takes effect,
including after every permitted Black reply if it follows Black's move.

Preserve explicit steps that carry memory, such as completing a selected
two-move manoeuvre or playing a prescribed mate after a waiting move.
These are not ordinary phase restarts. Mate ends play.

## Examples: KRK quarter-board

- C2 proceeds to phase three. Phase two is already unnecessary; phase three
  can itself be skipped if its entry condition does not hold.
- C3 proceeds to phase two. After Black's reply, that phase may apply or
  may need to be skipped because there is already a cage.
- FR3 continues with MR1, and FF3 with MF1. The final cage is established
  and persists after Black's reply, so phase five's entry need not be
  checked again.
- MR2 and MF2 retain “play MR1” and “play MF1”: they prescribe the mating
  step after the waiting move, rather than a new phase-entry check.

## Applying the scheme

Keep the shared reading guidance consistent across methods. Explain chess
properties that justify a guaranteed continuation in the method's
explanation; do not turn those properties into extra checks for the player.

The five-method walkthrough and consistency check are recorded in the
[structure check](decisions/instruction-structure-check.md). This scheme
is not approval to change moves, priorities, remembered steps or
conditional tests during future reviews.
