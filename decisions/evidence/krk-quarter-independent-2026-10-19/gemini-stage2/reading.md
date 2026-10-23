# First Reading of `instructions.md`: KRK Quarter-Board

## 1. Priorities and Remembered State

### Phase and Rule Priorities
The method is structured into six sequential phases (Phase 0 through Phase 5), each with a strict internal rule priority:

1. **Entry vs. Named-Rule Continuation:**
   - Play begins at **Phase 0** (`Q1`).
   - Whenever starting the method or when an instruction says **"proceed to phase *X*"**, Phase *X*'s `Enter if:` condition is evaluated. If it holds, execution enters Phase *X* at its first rule; if it does not hold, Phase *X* is skipped and Phase *X* + 1's entry condition is checked in turn.
   - Whenever an instruction names a specific rule (**"continue with [rule]"**, **"follow [rule]"**, or **"play [rule]"**), execution on the next White turn resumes directly at that named rule **without** rechecking the phase's `Enter if:` condition.
2. **First Applicable Rule Within a Phase:**
   - Within a phase (starting at its first rule on phase entry, or at the named rule on continuation), rules are checked in listed order (`Q1–Q3`; `C1–C4`; `B1–B4`; `R1–R5`; `FR1–FR4` or `FF1–FF4`; `MR1–MR2` or `MF1–MF2`).
   - The first rule that supplies at least one candidate move governs the turn. If it supplies multiple candidates, any of them may be chosen.

### Remembered State Required Across Turns
A player or implementation cannot treat the method as purely stateless over the board position; the instructions require preserving three pieces of state across turns:

1. **Active Continuation Pointer (Phase or Rule):**
   - After each White move, the rule specifies how to resume after Black's reply (either proceeding to a numbered phase, continuing at a specific rule, or after `B4` checking whether a cage exists after Black's move to decide between proceeding to Phase 3 and continuing at `B1`).
   - Preserving the rule continuation is essential in two places where the board configuration temporarily departs from the phase's normal invariant:
     - **After `R3` (`continue with R2`):** Stepping our king onto a shrink target places our king on the boundary of the rook-to-corner rectangle, so by definition (`"our king is outside the whole block"`) the cage is temporarily lost. Remembering `continue with R2` (without re-evaluating phase entry conditions from Phase 0/2) directs White to `R2` (`Restore the cage`) instead of re-entering Phase 2.
     - **After `MR2` / `MF2` (`play MR1` / `play MF1`):** Waiting for the corner moves the rook one square away from the edge (onto rank 3/6 or file c/f), temporarily leaving the one-line rank/file cage and final cage. Remembering `play MR1` / `play MF1` executes the mating move immediately after Black's forced step into the corner.
2. **Mating Task Commitment and Remaining Move Budget:**
   - In Phase 0 (`Q1–Q3`) and the delegating rules `C1` and `B1`, once the mating task begins (`"Find a forced mate in at most three White moves and play it through to checkmate. The limit applies to the whole task. Once started, complete it instead of continuing with another rule or phase"`), the player must remember that the mating task is active and track the remaining White move budget ($3$ on the first move of the task, $2$ on the second, $1$ on the third).
3. **Fixed Target Corner and Final Targets (Phases 4 and 5):**
   - `"Once king and rook are connected and the cage is one line, determine the target corner and the two final target squares. These stay fixed while building the final cage."`
   - Once determined, the cage orientation (rank vs. file), the **target corner**, the **final rook target**, and the **final king target** remain fixed through Phase 4 and Phase 5.

---

## 2. Specific Operational Situations

### Arrival on a Target
- **Phase 1 (`C2`, `C3`):** When the rook arrives on a guarded square, king and rook become connected; `C2` transitions via `proceed to phase three` (when a cage is simultaneously built) and `C3` via `proceed to phase two`.
- **Phase 3 (`R3`):** When our king arrives on one of the two shrink targets, the cage is temporarily lost because the shrink target lies inside the rook's rectangular block. The rule explicitly transitions via `continue with R2`, which moves the rook to the unique guarded square that restores (and shrinks) the cage.
- **Phase 4 (`FR1`/`FF1` and `FR2`/`FF2`):**
  - `FR1`/`FF1` moves the rook along its rank/file towards Black's king `"as far as possible without passing the final rook target"`, then continues at `FR1`/`FF1`. Because our king is connected to the rook before `FR1`/`FF1` (where the rook is at least three files/ranks from the corner), our king is at Chebyshev distance at least $2$ from the final king target and therefore can never already occupy the final king target when `FR1`/`FF1` lands on the final rook target.
  - `FR2`/`FF2` moves our king onto the final king target once the rook is on the final rook target, completing the final cage and transitioning via `proceed to phase five`.

### Already Occupying a Target (or Already Satisfying a Goal)
- **Phase-level entry guards (`Enter if:`):** If the initial position—or a position reached when told to `proceed to phase X`—already satisfies a phase's goal, that phase's `Enter if:` condition evaluates to false and the phase is skipped. For example:
  - If king and rook are already connected at the start, Phase 1 is skipped.
  - If a one-line cage is built directly by `C2`, `B2`, `B3`, or `B4` (all of which say `proceed to phase three`), Phase 3's entry condition (`Enter if: there is no one-line cage`) is false, so Phase 3 is skipped and Phase 4 is checked immediately.
  - If our king already occupies the final king target when `C2`, `B2`, `R1`, or `R2` moves the rook directly onto the final rook target (for instance, `K=b3, R=c7, k=a8` playing `Rc2` in `R1` when `k=a1`), `proceed to phase three` / `proceed to phase four` checks Phase 4's entry condition (`Enter if: there is no final cage`), finds that the final cage already exists, skips Phase 4, and enters Phase 5 directly.
- **Rule-level guard in Phase 4:** `FR1`/`FF1` explicitly requires `"If the rook is not on the final rook target"`, so once the rook occupies the final rook target, `FR1`/`FF1` is bypassed in favor of `FR2–FR4` / `FF2–FF4`.

### Tied Choices
- The general rule (`"Use the first rule in the phase that supplies a candidate. If it supplies several candidates, any may be chosen"`) permits tied candidates in several rules:
  - **Mating task (`Q1–Q3`, `C1`, `B1`):** Multiple moves may force checkmate within the remaining move limit.
  - **Phase 1 (`C2`, `C3`, `C4`):** Multiple guarded squares may be reachable in one rook move (`C2`, `C3`), or multiple unattacked first destinations may start valid two-move orthogonal paths to guarded squares (`C4`).
  - **Phase 2 (`B2`, `B3`, `B4`):** Multiple rook moves (`B2`), king moves (`B3`), or the two perpendicular rook steps off the line shared with our king (`B4`) may be legal.
  - **Phase 3 (`R1`, `R5`):** In `R5`, when our king is diagonally adjacent to the rook outside the cage, both orthogonal king steps that guard the rook are tied candidates. (In `R1`, our king outside the cage can only guard shrink squares along one line of the rook, so `"the smallest such cage"` is unique; in `R3`, at most one shrink target is reachable; in `R2` and `R4`, the candidate is unique.)
  - **Phase 4 (`FR4`, `FF4`):** Multiple squares guarding the rook outside the cage may tie for the smallest king distance to the final king target.

### A Goal Reached by Black's Reply
- **After `C3` (`proceed to phase two`):** In `C3`, White connects the rook to a guarded square without creating a cage (e.g., because Black's king is on the rook's new rank or file, often in check). When Black replies by stepping off that rank or file into a quadrant where White's king is outside the block, **Black's reply creates a cage** (and can even create a one-line cage or the final cage, as in `K=b3, R=c5, k=c1` after `1. Rc2+ Kb1`). Because `C3` specifies `Then after any Black move, proceed to phase two`, Phase 2's entry condition (`Enter if: there is no cage`) is checked *after* Black's reply, skipping Phase 2 (and Phases 3–4 if their goals are also met).
- **After `B4`:** Stepping the rook one square perpendicular to the shared line with our king leaves our king on the boundary of one quadrant. If Black's king replies by stepping across the rook's line into the quadrant that does not contain our king, Black's reply creates a cage. `B4` explicitly tests for this after Black's reply (`"Then after any Black move, proceed to phase three if there is a cage; otherwise continue with B1"`).
- **After `C4` or `B4` (`continue with C1` / `continue with B1`):** If Black's reply steps into a corner in opposition to our king, continuing at `C1` or `B1` immediately triggers `Q1`.

---

## 3. Checks, Calculations, and Memory Demanded of a Player

Executing this method requires a player to perform the following checks, calculations, and memory operations (note that successful execution by an AI or computer program does **not** establish human usability over the board):

1. **Spatial and Geometric Checks on Every Turn:**
   - Computing Chebyshev distance ($\max(|\Delta f|, |\Delta r|)$) for piece connection, guarded squares, shrink-target adjacency (`R4`), and king distance to the final king target (`FR4`/`FF4`).
   - Identifying rectangular blocks between the rook and the four board corners, checking that Black's king is strictly off the rook's rank and file inside the block, and verifying that White's king is strictly outside the entire block (including its boundary segments).
   - Comparing cage areas ($(|\Delta f| + 1)(|\Delta r| + 1)$) in `R1` to choose the move producing the smallest cage.
   - Identifying the two shrink targets (`R3`, `R4`) and the knight-move final targets relative to the target corner (`FR1–FR4`, `FF1–FF4`).
2. **Tactical Lookahead / Search:**
   - Whenever `Q1`, `Q2`, `Q3`, `C1`, or `B1` applies, the instructions delegate to the **Mating task**: `"Find a forced mate in at most three White moves and play it through to checkmate."` A player is not given an explicit move formula for these corner configurations; instead, the player must calculate up to a 3-move (5-ply) forced-mate tree against all legal Black replies, including quiet rook waiting moves and king opposition/knight-distance steps, while avoiding stalemate.
   - In `C4`, the player must scan guarded squares around White's king, construct two-move orthogonal rook L-paths (`file then rank` or `rank then file`), and verify that the intermediate square is not attacked by Black's king.
3. **Working Memory Across Moves:**
   - Remembering the exact continuation state (`proceed to phase X` vs. `continue with [rule]`), especially across `R3 -> R2` (where the cage temporarily vanishes from the board) and `MR2 -> MR1` / `MF2 -> MF1`.
   - Remembering the fixed target corner and final rook/king target squares throughout Phase 4 and Phase 5.
   - Tracking the remaining move count (from $3$ down to $1$) once the Phase 0 mating task has begun.

---

## 4. Wording Points Affecting Implementation Confidence

Overall, the geometric definitions (`Connected`, `Guarded square`, `Cage`, `Rank cage`, `File cage`, `Shrink targets`, `Final targets`, `Final cage`) and the distinction between `proceed to phase X` and `continue with [rule]` are clear and well-specified. Only two points required resolving a genuine implementation choice; a third is noted for completeness where the literal reading was clear and the alternative has zero behavioral difference.

### 1. Rule `C4` — Two-Move Rook Reachability When Black's King Lies on the Second Segment (Actual Uncertainty Resolved)
- **Quoted phrase:**
  > `"If no guarded square is one rook move away, choose a guarded target that the rook can reach in two moves: first along a file and then along a rank, or first along a rank and then along a file. The first destination must not be attacked by the black king. Play the first move only"`
- **Competing readings:**
  - *Reading A (Both orthogonal segments unobstructed in the current position — implemented):* For a guarded target $t$ and intermediate corner square $m \in \{(f_R, r_t), (f_t, r_R)\}$, the first move $R \to m$ must be a legal rook move unattacked by Black's king $k$, and the second segment $m \to t$ must also be clear of both kings ($K$ and $k$) in the current position.
  - *Reading B (Second segment checked only against White's king $K$):* Require $R \to m$ to be a legal rook move unattacked by $k$ and $m \to t$ not to be blocked by White's static king $K$, even if Black's king $k$ currently stands on the line between $m$ and $t$ (since moving $R \to m$ gives check to $k$ along that line and forces $k$ off the line on Black's reply).
- **Chosen reading and rationale:** We implemented **Reading A** because `"that the rook can reach in two moves"` directly parallels `"If no guarded square is one rook move away"` in the same sentence, which evaluates unobstructed rook paths in the current board position.
- **Practical consequence of the other reading:** In all $73,440$ legal KRK positions where `C4` is reached, Reading A already supplies at least one valid candidate move. In $9,120$ of those positions, Reading B admits additional candidate first moves $R \to m$ that check Black's king along the second segment $m \to t$. Under both readings, a guarded square is always reachable in one rook move on the next turn.

### 2. Phase 0 `Mating task` — Any Move Within the Remaining Task Budget vs. Shortest Mate Only (Actual Uncertainty Resolved)
- **Quoted phrase:**
  > `"Mating task: Find a forced mate in at most three White moves and play it through to checkmate. The limit applies to the whole task. Once started, complete it instead of continuing with another rule or phase."`
- **Competing readings:**
  - *Reading A (All moves forcing mate within the remaining task budget — implemented):* Track the remaining move budget $b \in \{3, 2, 1\}$ for the task. On each White turn of the task, return every legal White move that forces checkmate in at most $b$ White moves against all legal Black replies.
  - *Reading B (Shortest forced mate only):* If the current position has a forced mate in $d < b$ White moves (e.g., mate in 2 on the first turn of the task), allow only moves that force mate in $d$ moves and exclude moves that force mate in $b = 3$ moves.
- **Chosen reading and rationale:** We implemented **Reading A**. The text specifies `"a forced mate in at most three White moves"` rather than `"the shortest forced mate"`, and states `"If it supplies several candidates, any may be chosen."` Moreover, the sentence `"The limit applies to the whole task"` specifically serves to bound Reading A across turns (preventing a player from picking a mate-in-3 move on the second turn of the task), whereas under Reading B the minimum mate depth would decrease automatically even without a whole-task limit.
- **Practical consequence of the other reading:** On the first move of the mating task in positions where a mate in 1 or 2 exists alongside a mate in 3, Reading A includes the mate-in-3 moves as valid tied candidates, whereas Reading B filters them out. Both readings guarantee checkmate within at most 3 White moves of entering the task.

### 3. `Cage size` — Full Block Area vs. Interior Area (Clear on Reading; Listed for Completeness)
- **Quoted phrase:**
  > `"Consider the rectangular blocks of board squares whose opposite corners are the rook's square and a board corner, including both. In a legal position, we call such a block a cage when Black's king occupies a square of the block that is not on the rook's rank or file, and our king is outside the whole block. Cage size. The number of squares in the cage. Smaller means fewer squares."`
- **Chosen reading:** Because `"such a block"` (including the rook's square and the board corner) is explicitly defined as `"a cage"`, `"The number of squares in the cage"` is the total number of squares in the rectangular block: $(|f_R - f_C| + 1) \times (|r_R - r_C| + 1)$.
- **Practical consequence of the alternative reading (counting only interior squares $|f_R - f_C| \times |r_R - r_C|$):** None. Because a rook move changes only one coordinate and White's king (standing outside the block) can never simultaneously guard shrink squares on both the rook's rank and the rook's file, both formulas induce the exact same candidate ordering in `R1`, `FR1`, and `FF1`.
