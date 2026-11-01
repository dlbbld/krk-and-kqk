# KQK Knight Push: one-line cage proceeds to a new phase four — specification

Status: **adopted and implemented on 2026-10-30.** Requested by Daniel on
2026-10-30; he decided D1–D5 and added change 6. Implemented in two measured
steps: changes 1–5 (commit `02de375`), then change 6 (commit `a01899d`). The
adopted method is the step-two method. The current instructions are in the
[method document](../docs/methods/kqk-knight-push-method.md); this record keeps
the design history. Rule numbers in changes 1–5 are those before change 6:
there, 3.R1/3.F1 is the one-square construction and 3.R2/3.F2 knight distance.

Step one was re-measured from its own commit for a retained
[receipt](evidence/knight-push-phase-four-step-one-2026-10-30.json) (runtime
source identity `5f774169dc628c59`). The step-two figures are verified,
with retained identities, in Codex's
[five-phase audit](knight-push-phase-four-review-2026-10-30.md).

| | Before | Step 1 (changes 1–5) | Step 2 (change 6, adopted) |
| --- | ---: | ---: | ---: |
| Starts mating | 144,508 | 144,508 | 144,508 |
| Longest line (White moves) | 30 | 30 | 30 |
| Mean longest line | 12.989869073 | 12.917928419 | 13.021673541 |
| Position-and-method states | 216,992 | 296,504 | 293,968 |
| Document-model paired states | 288,352 | 304,784 | 302,248 |

In both steps the document model, rewritten from the text, agrees with the
controller in every paired state; no phase-three rule is applied to a queen
one-line quarter cage; the continuation checker flags every conditional edge
when its condition is inverted. Phase four is implemented by calling KQK
quarter-board's phase-four function; both methods use the same cage and
finishing-square definitions. Practical usability is not
tested and not claimed.

## Problem (the four-phase method before this change)

A queen one-line quarter cage is the goal of the earlier phases. Once it
exists, play should switch to instructions made for it. The four-phase
Knight Push had no such instructions. A non-final one-line cage was handled by
phase three's knight-distance, inversion and waiting rules.

Example: our Kb2/Qa1 against Kd8.

1. 1.Qa7 (1.1) built a queen one-rank quarter cage with corner h8
   (16 squares). Black played 1...Kc8.
2. Phase two still had to be checked although the cage was already
   one-rank: Qb6 would give 21 squares, so there was no shrink.
3. Phase three selected rank play. 3.R1 (then the one-square construction)
   did not apply because the cage was already one-rank, and 3.R2 (then
   knight distance) did not apply either. 3.R3 inverted with 2.Qe7, an
   edge-file rule applied to a cage that was already one-line.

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

Rename phase three "Create the queen one-line quarter cage" (decision D3)
and change its entry to:

> **Enter if:** there is a queen quarter cage and no queen one-line quarter
> cage, and no playing direction has been chosen.

With this entry, Daniel's example skips phase three: 1.Qa7 Kc8 leads directly
to phase four, where 4.3 plays Kc2 or Kc3. Phase two's continuation ("proceed
to phase three") needs no change: a one-line result skips phase three and
proceeds to phase four, or to phase five if the cage is final.

### Change 4: phase-three continuations (rule numbers before change 6)

The new entry condition is checked only when play proceeds to phase three.
Rules that say "continue with 3.R1" resume without rechecking it.

- **3.R1 / 3.F1 (decision D1):** "Then after any Black move, continue with 5.1
  if there is a final cage; otherwise continue with 4.1."
- **3.R2 / 3.F2 (decision D5, option A adopted):** Daniel expected that these rules never
  create a queen one-line quarter cage. The current graph shows that they do,
  when the queen moves more than one square, which 3.R1/3.F1 cannot do.
  Distinct reached 3.R2/3.F2 choices by the resulting cage:

  | Rule | Final cage | One-rank, not final | One-file, not final | Not one-line |
  | --- | ---: | ---: | ---: | ---: |
  | 3.R2 | 2,140 | 2,968 | 772 | 23,684 |
  | 3.F2 | 2,140 | 772 | 2,968 | 23,684 |

  Counts are distinct (state, move, rule) choices; with equal spans the same
  queen move can be offered by both directions. The two rows mirror each
  other, as the method's rank/file symmetry requires.

  Example in rank play: our Ka1/Qb5 against Kd8. 3.R1 has no one-square move
  that makes a one-rank cage, so 3.R2 plays Qb7 (knight distance; cage b7–h8,
  one-rank, not final). After ...Ke8, play continues with 3.R1, and 3.R2 plays
  Qc7: the one-rank cage stays with the phase-three rules instead of phase
  four. The method text's own explanation already notes that 3.R2 can create
  a one-line cage.

  Option A (recommended): "Then if after White's move there is a final cage,
  after any Black move, continue with 5.1. Otherwise, after any Black move,
  continue with 4.1 if there is a queen one-line quarter cage; otherwise
  continue with 3.R1." (3.F1 in file play.)

  Option B: leave 3.R2/3.F2's continuation unchanged (final cage → 5.1,
  otherwise 3.R1/3.F1).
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

## Decisions

Decided by Daniel on 2026-10-30:

- **D1.** 3.R1/3.F1 send a non-final one-line cage to 4.1 (change 4).
- **D2.** Rule 1.2's continuation stays unchanged ("if there is a queen
  quarter cage, proceed to phase two"), as in KQK quarter-board.
- **D3.** Phase three is named "Create the queen one-line quarter cage".
- **D4.** Unchanged: at the start of the method, an existing one-line cage
  still enters phase two when a smaller same-corner cage exists.

- **D5.** Option A: 3.R2/3.F2 also send a non-final one-line cage to 4.1.

## Change 6 (second step): knight distance first

Daniel's request, 2026-10-30: reaching knight distance is the more natural
move of the method, so it becomes the first phase-three rule. The one-square
one-rank (one-file) construction becomes the second rule and only covers
making that cage when knight distance is not available. Its condition "If
there is no queen one-rank quarter cage" is removed: phase three is no
longer entered or continued with a one-line cage.

- 3.R1 Reach knight distance (former 3.R2), 3.R2 Make the queen one-rank
  quarter cage (former 3.R1), and the same for 3.F1/3.F2.
- Every "continue with 3.R1/3.F1" now names the knight-distance rule.
- Continuations and (*) markers move with their rules.

This step is measured separately from changes 1–5.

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
