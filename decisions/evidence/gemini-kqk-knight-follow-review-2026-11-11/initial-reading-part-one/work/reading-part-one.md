# Instruction-Only Review — Part One (Plan, Definitions, Shared Instructions, Phases 1–2)

## Prior Project Knowledge Disclosure

I start from zero prior knowledge of the "KQK knight follow" project, its rules, implementations, or previous reviews. This analysis relies solely on `prompt.md`, `instructions.md`, and ordinary chess mechanics, recording ambiguities and gaps without repairing them.

---

## 1. Plan of Play (`## Plan of play`)

### Account
The plan summarizes the method in three steps:
1. *"Build a valid quarter cage, then shrink it as much as possible."* (Corresponds to Phases 1 and 2.)
2. *"Follow Black with queen moves to knight distance until Black is confined to two neighbouring edge squares."* (Corresponds to Phase 3.)
3. *"Bring our king to support the mate, then mate."* (Corresponds to Phase 4.)

### Uncertainties and Findings
- **Non-operative summary vs. phase rules**: The plan has three numbered steps whereas `## How to play` defines four phases. Step 2 describes Phase 3's goal as confining Black *"to two neighbouring edge squares"*, whereas Phase 3's operative entry/exit conditions are defined purely by whether a *"final cage"* (queen on a corner's cage lock square) exists.
- **Single-move shrinking vs. iterative shrinking**: Step 1 says *"shrink it as much as possible"*, which could suggest repeated shrinking, but Phase 2 executes at most one White move before proceeding to Phase 3.

---

## 2. Definitions (`## The words`)

### Defined Terms
- **Square guarded by our king**: *"A square next to our king, including diagonally."* Chebyshev distance 1 from White's king.
- **Free corner**: *"An unoccupied board corner"* (`a1`, `a8`, `h1`, `h8` without any piece).
- **Knight distance**: *"Our queen is two squares along a rank and one along a file from the black king, or two along a file and one along a rank"* ($\{|\Delta f|, |\Delta r|\} = \{1, 2\}$).
- **Quarter cage**: For a board corner and the queen's square as opposite inclusive corners of a rectangular block of squares, that block is a quarter cage when:
  1. Black's king is inside the block and not on the queen's rank or file; and
  2. White's king is *"outside the whole block"*.
  The board corner is the quarter cage's corner.
- **Valid / Invalid quarter cage**: Valid if the queen is *not* a knight's move from the quarter cage's corner; invalid if the queen *is* a knight's move from that corner (which creates a $2\times 3$ or $3\times 2$ block where Black's king in the corner has no legal moves).
- **Quarter cage size**: *"The number of squares in the quarter cage. A smaller quarter cage has fewer squares."* ($w \times h$ where $w, h \ge 2$).
- **One-rank / One-file / One-line quarter cage**: A valid quarter cage whose squares lie on *"exactly two ranks"* (one-rank), *"exactly two files"* (one-file), or either (one-line).
- **Final cage**: *"A valid quarter cage with our queen on a cage lock square of its corner."*
- **Cage lock squares / Support mating square / Mating square**: Listed in the 8-row table (two rows per corner: e.g., for `a8`, lock `d7` with support `b6` and mate `b7`, and lock `b5` with support `c7` and mate `b7`). For a one-rank cage, its cage lock square is the one for its corner on the queen's rank; for a one-file cage, the one on the queen's file.
- **Empty edge line**: Rank 1, rank 8, a-file, or h-file *"with neither king standing on it"* (the queen may stand on it).

### Undefined Terms, Overlaps, and Uncertainties
- **"attacked by the black king" / "attacked by Black"**: Used interchangeably in Rules 1.1–1.3 and 2.1; not explicitly defined, relying on ordinary chess mechanics (squares at Chebyshev distance 1 from Black's king).
- **Unused `R` and `F` labels**: Line 84 states *"**R** and **F**, where present, identify rank and file play"*, but no rule in `instructions.md` uses `R` or `F`.
- **Uniqueness of quarter cage corner**: Because the queen's rank and file divide the rest of the board into at most four quadrants and Black's king can occupy only one, at most one board corner can form a quarter cage in any position.
- **$2\times 2$ valid quarter cage overlap**: If the queen stands diagonally adjacent to a corner (e.g., `b7` for corner `a8`, guarded by White's king, with Black's king on `a8`), the $2\times 2$ block is a valid quarter cage (since `b7` is not a knight's move from `a8`) and lies on *both* two ranks and two files. Thus it is simultaneously a one-rank and a one-file quarter cage, giving two different "cage lock squares of a one-line quarter cage" (`d7` and `b5`) and two support mating squares (`b6` and `c7`).
- **"Table row of the one-line quarter cage's cage lock square" vs. "Support mating square ... of the final cage"**: Phase 4 line 190 refers to *"the support mating square and mating square of the final cage"*, whereas the definition section defines *"Support mating square"* via a *"one-line quarter cage's cage lock square"*. Since every cage lock square is on the 2nd rank or file from its corner, any final cage is a one-line quarter cage ($2\times 4$ or $4\times 2$) and uniquely identifies a table row.

---

## 3. Shared Instructions (`## How to play` & `### How to perform the instructions`)

- **Selection & Flow**:
  - Start at Phase 1. Check a phase's entry condition only when starting the method or when told to *"proceed to"* that phase. If the entry condition holds, enter the phase; otherwise skip to the next phase and check its entry condition.
  - *"Phases go forward only. Once you leave or skip a phase, never return to it."*
  - When told to *"continue with"* a named rule (e.g., `1.1`, `3.1`, `4.1`), jump directly to that rule **without** rechecking any phase entry condition, even across phases, and evaluate rules in order from that rule onward.
- **Allowed Choices & `(*)` Claim**:
  - Use the first rule in order that supplies a candidate. If it supplies several candidates, any may be chosen.
  - Rules marked `*` claim to allow *"exactly one move"* in positions reached by the method, adding *"no check for the player."* Per `prompt.md`, this is a testable claim, not a filter.
- **Remembered Facts**:
  - Between moves, the method must remember the continuation mode: either *"proceed to phase X"* (evaluate entry conditions forward from Phase X after Black's reply) or *"continue with rule X.Y"* (start rule evaluation directly at rule X.Y after Black's reply).
- **Uncertainties & Findings**:
  - **No fallback on rule exhaustion**: Line 117 notes that one pass through a phase's rules is designed to provide a move. If a pass starting from a phase entry or named rule yields no candidate, or if all remaining phases are skipped, the instructions provide no fallback (must be reported as an instruction-gap if reached).
  - **Implicit chess legality**: Candidates must be legal chess moves (e.g., the queen cannot jump over kings, and White's king cannot move into check or onto the queen's square).
- **Player Obligations**:
  - Track whether the next turn starts via phase-entry checking or direct rule continuation, evaluate rules strictly in order, and never backtrack to an earlier phase.

---

## 4. Phase One: Build a Quarter Cage

- **Entry Condition**: *"there is no quarter cage or there is an invalid quarter cage."*
- **Exit State**: *"a valid quarter cage."* (Descriptive state after Black's reply or at mate; adds no player check.)

### Rule 1.1 — Build a quarter cage
- **Selection**: Checked first on entering Phase 1, or when continuing at `1.1` from `1.2` or `1.3`. Applies if a legal queen move to a square guarded by our king or not attacked by the black king creates a valid quarter cage.
- **Allowed Choices**: Unmarked (multiple choices allowed). Any legal queen move satisfying the condition is permitted; no preference by corner or cage size is stated.
- **Continuation**: *"Then if this move produces mate, we are finished. Otherwise, after any Black move, proceed to phase two."*
- **Remembered Facts**: If not mate, remember to `proceed to phase two` after Black's move.
- **Uncertainties & Findings**:
  - **Stalemate / continuation mismatch check**: Rule 1.1 authorizes termination on mate (*"if this move produces mate, we are finished"*), and validity excludes knight-move cages ($2\times 3$ / $3\times 2$), preventing corner stalemates by the queen alone. However, if White's king outside the block plus the queen's new square ever left Black with no legal move without giving check, *"after any Black move"* would fail.
- **Player Obligations**: Inspect all legal queen moves; keep those landing on squares adjacent to White's king or non-adjacent to Black's king; check whether the resulting position forms a valid quarter cage for any corner.

### Rule 1.2 — Reach an empty edge line
- **Selection**: Checked when `1.1` supplies no candidate (for example, in `3k4/8/3K4/8/8/8/3Q4/8 w - - 0 1`, where `WK d6` blocks `WQ d2` from reaching rank 7 and every rectangle with corner `a8`/`h8` containing `BK d8` and a queen on ranks 1–6 also contains `WK d6`, so `1.1` has no moves). Applies if the queen is neither in a corner nor on an empty edge line.
- **Allowed Choices**: Unmarked (multiple choices allowed). Move the queen to any empty edge line, to a square *not attacked by the black king*, including a corner of that line even if the perpendicular edge line through that corner contains either king.
- **Continuation**: *"Then after Black's move, if there is a valid quarter cage, proceed to phase two. Otherwise, continue with 1.1."*
- **Remembered Facts**: Remember to check after Black's reply whether a valid quarter cage exists, branching to `proceed to phase two` if yes or `continue with 1.1` if no.
- **Uncertainties & Findings**:
  - **No king-guard permission**: Unlike `1.1` and `2.1`, Rule `1.2` requires a square *"not attacked by the black king"* without allowing a square attacked by Black's king even if guarded by White's king.
  - **Missing mate/termination clause (DEEP RED risk)**: Unlike `1.1` and `2.1`, Rule `1.2` does not say *"if this move produces mate, we are finished"* — it unconditionally states *"Then after Black's move..."*. If a move under `1.2` delivers checkmate (or stalemate), the continuation cannot occur.
- **Player Obligations**: Verify the queen is not already in a corner or on an empty edge line; identify edge lines with neither king; find legal queen moves onto those lines outside Black's king attack; after Black's reply, test whether a valid quarter cage has formed.

### Rule 1.3 — Reach a corner
- **Selection**: Checked when `1.1` and `1.2` supply no candidate (typically when the queen is already on an empty edge line, or if `1.2` has no legal safe move).
- **Allowed Choices**: Unmarked (multiple choices allowed). Move the queen to any free (unoccupied) board corner not attacked by the black king.
- **Continuation**: *"Then after any Black move, continue with 1.1."*
- **Remembered Facts**: Remember to `continue with 1.1` after Black's reply (bypassing Phase 1's entry check).
- **Uncertainties & Findings**:
  - **No precondition on current queen square**: Although normally reached when the queen is on an empty edge line, `1.3` has no `If` guard and would also match if `1.2` failed to reach an empty edge line safely while a free corner on two occupied edge lines was reachable.
  - **Missing mate/termination clause (DEEP RED risk)**: Like `1.2`, `1.3` assumes Black has a legal reply (*"Then after any Black move, continue with 1.1"*).
- **Player Obligations**: Find all unoccupied corners not adjacent to Black's king that the queen can legally reach; after Black's reply, resume at `1.1`.

---

## 5. Phase Two: Shrink the Quarter Cage as Much as Possible

- **Entry Condition**: *"there is a valid quarter cage and a queen move to a square guarded by our king or a square not attacked by Black can make a smaller valid quarter cage with the same corner."*
- **Exit State**: *"a smaller valid quarter cage."*

### Rule 2.1 — Shrink as much as possible
- **Selection**: Checked on entering Phase 2.
- **Allowed Choices**: Unmarked (multiple choices allowed on ties). Move the queen along its rank, file, or diagonal to a square guarded by our king or not attacked by Black that makes *"the smallest valid quarter cage available with the same corner"* (minimum number of squares $w \times h$ strictly smaller than the current cage's size). If multiple moves tie for the minimum square count (e.g., $2\times 4$ vs. $4\times 2$ cages of size 8), all tied moves are allowed.
- **Continuation**: *"Then if this move produces mate, we are finished. Otherwise, after any Black move, proceed to phase three."*
- **Remembered Facts**: Uses the pre-move valid quarter cage's corner and size to filter candidates; if not mate, remembers to `proceed to phase three` after Black's reply.
- **Uncertainties & Findings**:
  - **One-shot execution**: Because `2.1` proceeds directly to Phase 3 after Black's move and phases never go backward, Phase 2 shrinks the cage at most once, even if Black's reply would permit another shrink.
  - **"along its rank, file or diagonal"**: Redundant with legal queen movement in standard chess.
- **Player Obligations**: Determine the current valid quarter cage's corner and square count; evaluate all safe/king-guarded legal queen moves that preserve a valid quarter cage with that same corner; compute the resulting rectangle sizes $w \times h$ and select among those achieving the strict minimum.
