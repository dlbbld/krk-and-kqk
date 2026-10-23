# Reading: KQK Quarter-Board Method (Revision 02)

This document provides the revised account of priorities, remembered state, calculations, and wording interpretations for the KQK quarter-board method described in `instructions.md`.

---

## 1. Priorities and Remembered State

### Priorities

1. **Phase Sequence:**
   Phases are ordered from 0 through 5:
   - Phase 0: Finish from corner starting pictures
   - Phase 1: Build the cage
   - Phase 2: Shrink the cage as much as possible
   - Phase 3: Reduce the cage to one line
   - Phase 4: Reach the cage lock square
   - Phase 5: Mate

   At the start of the method, Phase 0 is checked first. A phase is entered if its entry condition holds; otherwise it is skipped, proceeding sequentially through the phases until an applicable one is found.

2. **Rule Evaluation within a Phase:**
   Rules within any phase are evaluated strictly in written order. The first rule that supplies one or more candidate moves is used ("Use the first rule in the phase that supplies a candidate"). If a rule supplies several candidates, any may be chosen; all valid candidates must be reported.

### Remembered State and Flow Transitions

The instructions define two distinct types of transitions across half-moves:

1. **"Proceed to phase X":**
   Used by `B1` (phase 2), `A1` (phase 3), `Z2` / `Z4` / `L1` (phase 5), and conditionally by `B2` (phase 2 if cage) and `R1` (phase 5 if final cage, else phase 4).
   Upon White's next turn, White evaluates entry conditions starting at the designated phase X. If phase X's entry condition holds, it is entered; if not, subsequent phases are checked sequentially.

2. **"Continue with [Rule]":**
   Used by `Z3` (continue with `Z4`), `B3` (continue with `B1`), `R2` / `R3` / `R4` (continue with `R1`), `L2` / `L3` (continue with `L1`), and `M1` (continue with `M1`).
   Upon White's next turn, White resumes evaluation directly at the specified rule without rechecking phase entry conditions, evaluating that rule and any subsequent rules in that phase.

3. **Remembered Fact (`original_corner`):**
   In Phase 0, the text explicitly mandates: *"Remember the original corner."*
   This memory is required because in rule `Z3`, White moves the queen to `c6` giving check; Black's reply moves Black's king off the corner square (e.g. `Ka8-b8` or `Ka8-a7`). In `Z4`, the rule references `"with Ka8, Qc6-b5 if our king occupies d7 or d8..."`. Since Black's king is no longer on `a8` when `Z4` is executed, White must recall the original corner remembered upon entry into Phase 0.

---

## 2. Checks, Calculations, and Memory Demanded of a Player

### Memory Demanded of a Player
- **Finishing Squares Table:** The player must memorize or reconstruct the 8 configurations of `(Corner, Cage lock square, Support mating square, Mating square)` from the table.
- **Phase Flow & Active Continuation:** The player must remember which continuation rule or phase transition was instructed after playing their move, across Black's reply.
- **Phase 0 Original Corner:** The player must retain the corner square that triggered Phase 0 until the sequence `Z3` $\to$ `Z4` completes.

### Checks and Calculations Demanded of a Player
- **Cage Identification and Block Geometry:** For a candidate queen square and corner $C$, the player must verify whether Black's king is in the block, whether Black's king is off the queen's rank and file, and whether White's king is strictly outside the entire block.
- **Cage Sizing and Forbidden Filter:** The player must count cage size $(W_{int}+1)(H_{int}+1)$ and verify it is not equal to 6 (forbidden cage).
- **Square Safety:** The player must verify whether candidate queen squares are unattacked by Black ($\text{dist} > 1$) or guarded by White's king ($\text{dist} = 1$).
- **Shrink Target Route Distance:** In Phase 3 (`R3`), the player cannot simply use Chebyshev distance; they must calculate the shortest king route whose intermediate steps remain strictly outside the cage to guard the target.
- **Boundary Constraint:** The player must check that queen moves do not cross or go past Black's rank or file.

### Specific Tactical & Positional Situations

- **Arrival on a Target:**
  In `R3`, the king's route distance endpoint is the queen shrink target, but the king never occupies it; arriving at distance 1 means guarding the target from outside the cage. In `L1`, the queen moves onto the cage lock square. In `M1`, the king moves onto the support mating square; on the subsequent move, `M1` finds the king already there and `M2` plays mate.

- **Already Occupying a Target:**
  - In Phase 0 (`Z2` vs `Z3`): if White's king already occupies the cage lock square or its edge neighbour, `Z2` is bypassed and `Z3` executes a detour via `c6`.
  - In Phase 1 (`B2` vs `B3`): if the queen is already on an empty edge line or corner, `B2` is bypassed, falling through to `B3`.
  - In Phase 3 (`R3` vs `R4`): if White's king is already at distance 1 guarding the shrink target, `R3` does not apply; `R4` maintains guard while waiting for Black.
  - In Phase 4 (`L3`): if White's king is already on the support mating square before the queen reaches the lock square, `L3` steps White's king to an adjacent square at distance 1 outside the cage.
  - In Phase 5 (`M1` vs `M2`): if White's king already occupies the support mating square, `M1` supplies no moves and `M2` delivers immediate mate.

- **Tied Choices:**
  When multiple candidates satisfy a rule (e.g. multiple minimum-size cages in `A1`, multiple king steps reducing route distance in `R3`, or tied moves in `B1`, `B2`, `B3`, `L3`, `M1`), the player is free to choose any candidate. All tied choices are valid under the method.

- **Goal Reached by Black's Reply:**
  After `B2`, Black's reply may step into a cage, or White's move may have created one; `B2` explicitly tests whether a cage exists after Black's move. After `R1`, Black's reply determines whether a final cage is present (leading to Phase 5) or not (leading to Phase 4). In Phases 4 and 5, Black is confined to edge squares and cannot escape the cage.

### Usability Caveat
Automated computer play verifies mathematical and logical termination within the rule set, but programmatic execution does not establish human cognitive usability. Calculating route distances outside rectangular cage boundaries and tracking multi-turn continuation rules under time pressure require non-trivial mental bookkeeping for a human player.

---

## 3. Critical Wording Points

### Point 1: Phase 4 Rule L1 — `"without going past Black's rank or file"`

- **Quotation:**
  > *"If you can move the queen to the cage lock square and that square is unattacked or guarded by our king, without going past Black's rank or file, do so - Then after any Black move, proceed to phase five."* (lines 193–196)

- **Revised Reading:**
  The phrase `"without going past Black's rank or file"` means that moving to the cage lock square must not cross strictly beyond Black's rank or file in the direction of movement. Landing *on* Black's rank or file (reaching it) is permitted. For example, moving along rank 7 from `f7` to `d7` when Black's king occupies `d8` reaches file `d` without going past it (files `c`, `b`, `a` would be past file `d`).

- **Correction of Initial Reading Discrepancy:**
  In the initial frozen reading, an extra prohibition against *reaching* Black's rank or file was imported from rules like R2 (`"without reaching or crossing"`) and L2 (`"retaining a one-line cage"`). That initial reading was based on an analytical error regarding board geometry: the mistaken belief that a queen on `d7` with Black on `d8` would leave `e8` unattacked and allow `Kd8-e8` to escape the cage.
  In reality:
  1. A queen on `d7` attacks `e8` diagonally (`d7-e8`), as well as `c8`, `c7`, `d8`, and `e7`.
  2. In positions such as `Kc6, Qf7, Kd8` (`3k4/5Q2/2K5/8/8/8/8/8 w - - 0 1`), `Qf7-d7` is legal, guarded by White's king on `c6`, does not go past Black's file `d`, and delivers immediate checkmate (`Qd7#`).
  3. The extra prohibition against reaching Black's file does not follow from L1's written words (`"without going past Black's rank or file"`). In fact, the author deliberately distinguished `"without reaching or crossing"` in R2 from `"without going past"` in L1. The initial exclusion of reaching was an implementation/interpretation discrepancy, now corrected in Revision 02.

- **Practical Consequence of the Competing Readings:**
  Under the revised literal reading, `Qf7-d7#` is immediately played under L1, delivering mate in one. Under the earlier restrictive reading, L1 rejected `Qf7-d7#` because `d7` reached file `d`, falling back to `L3: Kc6-b6` and needlessly delaying mate.

- **Status:**
  An implementation/interpretation discrepancy identified and resolved in Revision 02.

---

### Point 2: Cages of Four Squares ($2 \times 2$ blocks) and the Definition of Forbidden Cages

- **Quotation:**
  > *"**Cage.** Consider the rectangular blocks of board squares whose opposite corners are the queen's square and a board corner, including both. We call such a block a **cage** when Black's king occupies a square of the block that is not on the queen's rank or file, and our king is outside the whole block."* (lines 29–34)
  > *"**Forbidden cage.** A cage of six squares. For example, Black's king on a8 and our queen on c7."* (lines 41–42)

- **Chosen Reading:**
  Under the literal text, a 4-square block ($2 \times 2$) is not a forbidden cage (which is defined strictly as a cage of six squares). Geometrically, a 4-square cage occurs only when Black's king is in a corner (e.g. `a8`) and the queen moves to the mating square (`b7`) guarded by White's king. Because `b7` gives check, this move is immediate checkmate (`Qb7#`). Under the literal reading, if such a move is available in Phase 2, `A1` selects `Qb7#` as a valid smaller cage.

- **Practical Consequence of Another Reading:**
  If one assumes that "cage" was intended only for non-checking confinement boxes and that 4-square cages should be excluded alongside 6-square cages, then starting positions such as `Ka8, Qd7, Kb6` skip Phase 2 and are mated by Phase 5 `M2` instead of Phase 2 `A1`. Furthermore, from `Ka8, Qd7, Kc6`, an excluded 4-square reading would take two moves (`M1: Kc6-b6` followed by `M2: Qd7-b7#`) instead of mating in one with `A1: Qd7-b7#`.

- **Status:**
  An uncertainty actually resolved during implementation.

---

### Point 3: Application of Finishing Squares Table in Phase 4

- **Quotation:**
  > *"**Cage lock square.** The queen's square in the final cage... Use the row matching the final cage's corner and queen square."* (lines 61–71)

- **Chosen Reading:**
  Although the definition introduces the table as matching "the final cage's corner and queen square", in Phase 4 the position is not yet the final cage. The chosen reading matches the current one-line cage's corner and the queen's line (rank or file) to uniquely identify the cage lock square and support mating square in Phase 4.

- **Practical Consequence of Another Reading:**
  A hyper-literal reading where the table's rows can only be identified once the final cage is already reached would leave Phase 4 rules `L1`, `L2`, and `L3` with undefined target squares, stalling the procedure.

- **Status:**
  Clear from geometric context and intent, but represents a minor structural ordering ambiguity in the definitions.
