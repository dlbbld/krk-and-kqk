# KQK Knight Push: one-line cage proceeds to a new phase four — specification

Status: **specification for implementation, not adopted.** Requested by Daniel
on 2026-10-30. The adopted Knight Push text and controller stay unchanged
until Daniel confirms the open decisions below. Practical usability is not
tested and not claimed.

## Problem

A queen one-line quarter cage is the goal of the earlier phases. Once it
exists, play should switch to instructions made for it. Knight Push has no
such instructions. A non-final one-line cage is handled by phase three's
knight-distance, inversion and waiting rules.

Example: our Kb2/Qa1 against Kd8.

1. 1.Qa7 (1.1) builds a queen one-rank quarter cage with corner h8
   (16 squares). Black plays 1...Kc8.
2. Phase two must still be checked although the cage is already one-rank:
   Qb6 would give 21 squares, so there is no shrink.
3. Phase three selects rank play. 3.R1 does not apply because the cage is
   already one-rank, and 3.R2 does not apply either. 3.R3 inverts with
   2.Qe7, an edge-file rule applied to a cage that is already one-line.

KQK quarter-board solves this with its phase four ("reach the final cage").
On 2026-10-30 its rule 1.1 was changed to proceed to phase four when it makes
a one-line cage ([decision](kqk-quarter-1-1-one-line-2026-10-30.md)). The same
structure is to be used in Knight Push.

## Target structure

| Phase | Name | Enter if | Exit state |
| --- | --- | --- | --- |
| 1 | Build a queen quarter cage | unchanged | unchanged |
| 2 | Shrink as much as possible | unchanged | unchanged |
| 3 | Create the queen one-line quarter cage | see change 3 | a queen one-line quarter cage, possibly already the final cage |
| 4 (new) | Reach the final cage | there is a queen one-line quarter cage that is not the final cage | the final cage |
| 5 (was 4) | Mate | the final cage is present | checkmate |

## Changes to the instructions

### Change 1: rule 1.1's continuation (as in KQK quarter-board)

Replace "Otherwise, after any Black move, proceed to phase two." with:

> Otherwise, after any Black move, proceed to phase four if there is a queen
> one-line quarter cage; otherwise proceed to phase two.

"Proceed to phase four" uses the existing entry rule: if the cage is already
the final cage, phase four is skipped and play continues in phase five.

### Change 2: new phase four, copied from KQK quarter-board

Insert after phase three, with the wording of KQK quarter-board phase four
(rules 4.1–4.4, including the (*) markers on 4.1 and 4.2):

> ### Phase four: reach the final cage
>
> **Enter if:** there is a queen one-line quarter cage that is not the final cage.
>
> **Exit state:** the final cage.
> - **4.1 Reach the cage lock square.** * If you can move the queen to a square
>   guarded by our king or a square not attacked by Black, reaching the cage lock
>   square of the queen one-line quarter cage and retaining the queen one-line
>   quarter cage with the same corner, do so - Then after any Black move,
>   continue with 5.1.
> - **4.2 Follow along the line.** * If you can move the queen along its rank or
>   file to a square guarded by our king or a square not attacked by Black,
>   reducing its king distance to the cage lock square of the queen one-line
>   quarter cage and retaining the queen one-line quarter cage with the same
>   corner, do so, reducing that distance as much as possible - Then after any
>   Black move, continue with 4.1.
> - **4.3 Approach the support mating square.** If our king is not on the support
>   mating square, move it to an available square outside the queen quarter cage
>   with the smallest king distance to the support mating square, even if it is
>   not closer than now - Then after any Black move, continue with 4.1.
> - **4.4 Temporarily leave the support mating square.** Move our king from the
>   support mating square to an available square outside the queen quarter cage
>   at king distance one from it - Then after any Black move, continue with 4.1.

Knight Push already defines every term these rules use: cage lock square of a
queen one-line quarter cage, support mating square, available square, king
distance. No new definition is needed. In phase four the support mating
square comes from the cage lock square of the queen one-line quarter cage,
which is how the current definition reads.

### Change 3: phase three is only for cages that are not yet one-line

Rename phase three "Create the queen one-line quarter cage" (open decision D3)
and change its entry to:

> **Enter if:** there is a queen quarter cage and no queen one-line quarter
> cage, and no playing direction has been chosen.

With this entry, Daniel's example skips phase three: 1.Qa7 Kc8 leads directly
to phase four, where 4.3 plays Kc2 or Kc3. Phase two's continuation ("proceed
to phase three") needs no change: a one-line result skips phase three and
proceeds to phase four, or to phase five if the cage is final.

### Change 4: phase-three continuations (open decision D1)

The new entry condition is checked only when play proceeds to phase three.
Rules that say "continue with 3.R1" resume without rechecking it. Without a
further change, a non-final one-line cage made inside phase three would still
be handled by 3.R2–3.R5. Recommended wording, following KQK quarter-board 3.1:

- **3.R1 / 3.F1:** "Then after any Black move, continue with 5.1 if there is a
  final cage; otherwise continue with 4.1."
- **3.R2 / 3.F2:** "Then if after White's move there is a final cage, after any
  Black move, continue with 5.1. Otherwise, after any Black move, continue with
  4.1 if there is a queen one-line quarter cage; otherwise continue with 3.R1."
  (3.F1 in file play.)
- 3.R3–3.R5 and 3.F3–3.F5 are king moves or the inversion. They do not create
  a one-line cage from a cage that is not one-line. King moves leave the queen
  and its cage unchanged, and Black's king cannot cross the queen's lines. An
  inversion from an edge file leaves a cage spanning at least three files, and
  a one-rank result arises only when the cage was already one-rank (reflected
  for file play). Their continuations stay "continue with 3.R1/3.F1". The
  implementation must confirm this claim over the full graph; if it is false,
  report it rather than add a rule.

### Change 5: renumber mate

Phase four "Mate" becomes phase five. 4.1 becomes 5.1 and 4.2 becomes 5.2,
with unchanged wording. Every "continue with 4.1" in phase three becomes
"continue with 5.1" (unless change 4 already replaces the sentence).

### Unchanged

Phase one rules 1.2 and 1.3, phase two, the rank/file selection, 3.R3–3.R5,
3.F3–3.F5, the waiting move target and all definitions. The deferred
rank/file-count definitions stay deferred. The proposed wider cage lock
squares are a separate topic and not part of this change.

## Open decisions for Daniel

- **D1.** Phase-three continuations as in change 4 (recommended), or only
  changes 1–3 and 5? Without change 4, the measured graph shows whether
  3.R3 inversions of one-line cages still occur.
- **D2.** Rule 1.2's continuation reads "if there is a queen quarter cage,
  proceed to phase two". Leave it as is (the same as KQK quarter-board), or
  also route a one-line cage to phase four?
- **D3.** Phase three's new name: "Create the queen one-line quarter cage", or
  keep "Create the final cage"? After the change it no longer always creates
  the final cage.
- **D4.** At the start of the method, an existing one-line cage still enters
  phase two when a smaller same-corner cage exists. This is unchanged in both
  methods; Daniel's change concerns 1.1 only.

## Implementation

1. **Method text** (`docs/methods/kqk-knight-push-method.md`): changes 1–5,
   plan of play (five goals), "Remember the four goals" → five, the phase
   explanations (phase two's note on phase three, the phase-four explanation
   renumbered to phase five, a short phase-four explanation using Daniel's
   example), the status header.
2. **Controller** (`src/kqk/knight_push.rs`): add phase ReachFinalCage and rules
   L1–L4 (public 4.1–4.4); M1/M2 become public 5.1/5.2. The behaviour must
   match KQK quarter-board's phase four exactly; reuse its functions only if
   they take the same inputs. Update continuations per changes 1, 3, 4 and 5,
   and the phase-three entry. Update `tools/rule_labels.py` (Knight Push map:
   L series phase 4, M series phase 5).
3. **Tests** (`tests/kqk_knight_push_instructions.rs`): Daniel's example
   (1.1 → AfterB1 → 4.3 with Kc2/Kc3); 1.1 without a one-line cage still enters
   phase two or three; 3.R1 non-final → 4.1; 4.1–4.4 in both directions;
   renumbered mate.
4. **Document model** (`tools/checks/kqk_knight_push_document_model.py`):
   rewrite the affected parts from the new text, not from the controller.
5. **Checkers:** explicit continuations (new branches and texts, with complete
   inversion controls), exit states (phase map 1–5), rule forms, skipped
   conditions, move-choice markers (4.1 and 4.2 marked), terminal choices
   (mating labels), knight-push review and orientation checks, rule numbering.
6. **Examples and companion:** rerun the five Knight Push PGNs and the
   illustrated games against the new controller; update labels and moves
   where play changes; rebuild the companion and run its checker.
7. **Paper and README:** "four phases" → five, Figure 4 caption if affected,
   results row, regenerated appendix.

## Verification and acceptance

- Full audit over all 144,508 legal starts: every permitted choice and Black
  reply mates. Report the longest line (now 30), mean longest line (now 12.99)
  and state count (now 216,992) before and after.
- Board-history check (no third repetition), document-model pairing, all live
  checks, Rust tests, example-game replay and companion check pass.
- Report how often play now enters phase four, and confirm that no 3.R3/3.F3
  inversion is applied to a queen one-line quarter cage.
- If any start fails or a rule supplies no move, stop and report the failing
  position. Do not add a rule, exclusion or continuation without Daniel's
  explicit agreement.
