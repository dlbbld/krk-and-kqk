# Independent Reading and Structural Specification: KQK Knight Follow

## 1. Document Overview and Scope
The review evaluates the KQK Knight Follow method described in `/work/method.md` and illustrated in `/work/companion/companion.md`.
The inputs used are solely:
- `method.md` (Definitions, How to follow the instructions, Playing instructions, Explanations, Details and examples)
- `companion/companion.md`, accompanied by its SVG diagrams and PGN games
- Mechanics from `python-chess` 1.11.2 (used strictly for board representations, legal moves, and checkmate/stalemate checks).

No author code, previous test suites, or prior review outputs exist in the workspace.

## 2. Geometric and Board Definitions

### 2.1 Distances and Squares
- **Chebyshev Distance:** $d_\infty((x_1, y_1), (x_2, y_2)) = \max(|x_1 - x_2|, |y_1 - y_2|)$.
- **Guarded by our king:** A square $s$ such that $d_\infty(K_W, s) = 1$.
- **Attacked by Black's king:** A square $s$ such that $d_\infty(K_B, s) \le 1$.
- **Free corner:** Any corner $c \in \{\text{a1}, \text{a8}, \text{h1}, \text{h8}\}$ with no piece currently occupying it.
- **Knight distance:** $Q$ is at knight distance from $K_B$ iff $\{|x_Q - x_{K_B}|, |y_Q - y_{K_B}|\} = \{1, 2\}$.

### 2.2 Quarter Cages
Let board corners be $C \in \{\text{a1}, \text{a8}, \text{h1}, \text{h8}\}$.
For White queen at $Q = (q_x, q_y)$ and corner $C = (c_x, c_y)$, define the rectangular block:
$$\text{Block}(Q, C) = \{ (x, y) \mid \min(q_x, c_x) \le x \le \max(q_x, c_x) \land \min(q_y, c_y) \le y \le \max(q_y, c_y) \}$$

A block $\text{Block}(Q, C)$ is a **quarter cage** iff:
1. $K_B \in \text{Block}(Q, C)$.
2. $x_{K_B} \ne q_x$ and $y_{K_B} \ne q_y$ ($K_B$ is not on the queen's rank or file).
3. $K_W \notin \text{Block}(Q, C)$ ($K_W$ is strictly outside the entire rectangular block, including its boundaries/walls).

- **Quarter cage corner:** The corner $C$ of the block.
- **Uniqueness:** Because $x_{K_B} \ne q_x$ and $y_{K_B} \ne q_y$, $K_B$ falls into exactly one quadrant relative to $Q$. Thus, in any board position, there is **at most one** quarter cage corner $C$, and at most one quarter cage.
- **Valid quarter cage:** A quarter cage where the queen is *not* a knight's move from corner $C$.
- **Invalid quarter cage:** A quarter cage where the queen *is* a knight's move from corner $C$.
  (Such blocks have dimensions $2 \times 3$ or $3 \times 2$, i.e., 6 squares).
- **Quarter cage size:** Total number of squares in $\text{Block}(Q, C)$, given by $(|q_x - c_x| + 1) \times (|q_y - c_y| + 1)$.
- **One-line quarter cage:**
  - **One-rank quarter cage:** A valid quarter cage whose squares span exactly 2 ranks ($|q_y - c_y| + 1 = 2$).
  - **One-file quarter cage:** A valid quarter cage whose squares span exactly 2 files ($|q_x - c_x| + 1 = 2$).

### 2.3 Finishing Squares and Target Cages
Each corner has two queen cage lock squares:
- **a8:** d7 (rank lock, 1-rank cage), b5 (file lock, 1-file cage)
- **h8:** e7 (rank lock, 1-rank cage), g5 (file lock, 1-file cage)
- **a1:** d2 (rank lock, 1-rank cage), b4 (file lock, 1-file cage)
- **h1:** e2 (rank lock, 1-rank cage), g4 (file lock, 1-file cage)

Table of correspondence:
| Corner | Queen cage lock square | Support mating square | Mating square |
| :---: | :---: | :---: | :---: |
| a8 | d7 | b6 | b7 |
| a8 | b5 | c7 | b7 |
| h8 | e7 | g6 | g7 |
| h8 | g5 | f7 | g7 |
| a1 | d2 | b3 | b2 |
| a1 | b4 | c2 | b2 |
| h1 | e2 | g3 | g2 |
| h1 | g4 | f2 | g2 |

- **Target cage:** A valid quarter cage where $Q$ is on a queen cage lock square of its quarter cage corner $C$.

### 2.4 King-Free Edge Lines
The four board edge lines are: Rank 1, Rank 8, File a, File h.
An edge line is **king-free** iff neither $K_W$ nor $K_B$ stands on it (checking all 8 squares of the line).

---

## 3. Execution Model and State Machine

### 3.1 Remembered State Transitions
The method specifies forward-only phase progression and explicit rule referral directives:
- When starting from a fresh start: evaluation begins at Phase 1 entry check (`START`).
- When a rule specifies "proceed to phase $P$": White checks the entry condition of phase $P$. If it holds, White enters phase $P$ and tests its rules in order. If it fails, White proceeds to phase $P+1$ and checks its entry condition.
- When an instruction specifies "continue with $X.Y$": White resumes checking at rule $X.Y$ *without* rechecking any phase entry condition, testing rules in sequence from $X.Y$ onwards until a rule provides candidate moves.
- Phases never regress: once skipped or exited, earlier phases are never re-evaluated.

Thus, the remembered state at the beginning of White's turn is one of:
1. `START` (entry check Phase 1 $\to$ Phase 2 $\to$ Phase 3 $\to$ Phase 4)
2. `PROCEED_PHASE_2` (entry check Phase 2 $\to$ Phase 3 $\to$ Phase 4)
3. `PROCEED_PHASE_3` (entry check Phase 3 $\to$ Phase 4)
4. `CONTINUE_1_1` (resume check at 1.1 $\to$ 1.2 $\to$ 1.3)
5. `CONTINUE_3_1` (resume check at 3.1 $\to$ 3.2 $\to$ 3.3 $\to$ 3.4 $\to$ 3.5 $\to$ 3.6)
6. `CONTINUE_4_1` (resume check at 4.1 $\to$ 4.2)

### 3.2 Detailed Phase and Rule Logic

#### Phase 1: Build a quarter cage
- **Entry condition:** There is no quarter cage OR there is an invalid quarter cage (equivalent to: no valid quarter cage exists).
- **Exit state:** A valid quarter cage, or checkmate.
- **Rule 1.1 (Build a quarter cage):**
  - For every legal queen move $Q \to s$:
    - Check safety: $s$ is guarded by $K_W$ OR not attacked by $K_B$.
    - Check post-move geometry: resulting position has a valid quarter cage.
  - If any such moves exist: return all tied moves with label `1.1`.
  - Continuation: if move delivers checkmate, finished. Otherwise, after Black's reply, proceed to Phase 2 (`PROCEED_PHASE_2`).
- **Rule 1.2 (Reach a king-free edge line):**
  - Condition: $Q$ is neither in a corner nor on a king-free edge line.
  - Moves: legal queen move $Q \to s$ where $s$ is on a king-free edge line (including a corner) and not attacked by $K_B$.
  - Continuation: after Black's reply, if resulting board has a valid quarter cage, proceed to Phase 2 (`PROCEED_PHASE_2`); otherwise continue with 1.1 (`CONTINUE_1_1`).
- **Rule 1.3 (Reach a corner):**
  - Moves: legal queen move $Q \to s$ where $s$ is any free corner not attacked by $K_B$.
  - Continuation: after Black's reply, continue with 1.1 (`CONTINUE_1_1`).

#### Phase 2: Shrink the quarter cage as much as possible
- **Entry condition:** There is a valid quarter cage (corner $C$, size $S_{cur}$) AND at least one legal queen move $Q \to s$ (with $s$ guarded by $K_W$ or not attacked by $K_B$) makes a smaller valid quarter cage with the same corner $C$ (new size $S_{new} < S_{cur}$).
- **Exit state:** A smaller valid quarter cage, or checkmate.
- **Rule 2.1 (Shrink as much as possible):**
  - Among all legal queen moves along rank, file, or diagonal to a guarded or safe square that yield a valid quarter cage with corner $C$, find the minimum size $S_{min}$.
  - Return all moves achieving $S_{min}$ with label `2.1`.
  - Continuation: if move delivers checkmate, finished. Otherwise, after Black's reply, proceed to Phase 3 (`PROCEED_PHASE_3`).

#### Phase 3: Reach the target cage
- **Entry condition:** There is no target cage.
- **Exit state:** The target cage.
- **Rule 3.1 (*) (Corner finish):**
  - Condition: $K_B$ is in a corner $C_{KB} \in \{\text{a1}, \text{a8}, \text{h1}, \text{h8}\}$.
  - Moves: legal queen move $Q \to s$ where $s$ is a queen cage lock square of $C_{KB}$.
  - Continuation: after Black's reply, continue with 4.1 (`CONTINUE_4_1`).
- **Rule 3.2 (*) (Invert from edge rank):**
  - Condition: $Q$ stands on an edge rank (rank 1 or 8) AND $Q$ is at knight distance from $K_B$.
  - Moves: legal queen move along its file ($x_s = x_Q$) to a square $s$ at knight distance from $K_B$.
  - Continuation: after Black's reply, continue with 3.1 (`CONTINUE_3_1`).
- **Rule 3.3 (*) (Invert from edge file):**
  - Condition: $Q$ stands on an edge file (file a or h) AND $Q$ is at knight distance from $K_B$.
  - Moves: legal queen move along its rank ($y_s = y_Q$) to a square $s$ at knight distance from $K_B$.
  - Continuation: after Black's reply, continue with 3.1 (`CONTINUE_3_1`).
- **Rule 3.4 (Restore knight distance):**
  - Condition: $Q$ is NOT at knight distance from $K_B$.
  - Moves: legal queen move $Q \to s$ to knight distance from $K_B$ that keeps a valid quarter cage with the same corner $C$.
  - Continuation: evaluated on the board immediately after White's move:
    - If target cage is present: after Black's reply, continue with 4.1 (`CONTINUE_4_1`).
    - Otherwise: after Black's reply, continue with 3.1 (`CONTINUE_3_1`).
- **Rule 3.5 (*) (Follow):**
  - Condition: $Q$ IS at knight distance from $K_B$.
  - Moves: legal queen move $Q \to s$ to another square at knight distance from $K_B$ that keeps a valid quarter cage with the same corner $C$.
  - Continuation: evaluated immediately after White's move:
    - If target cage is present: after Black's reply, continue with 4.1 (`CONTINUE_4_1`).
    - Otherwise: after Black's reply, continue with 3.1 (`CONTINUE_3_1`).
- **Rule 3.6 (King waiting move):**
  - Condition: Rules 3.1–3.5 supply no move.
  - Moves: legal White king move $K_W \to s$ such that $s \notin \text{Block}(Q, C)$ (outside the rectangular block of the valid quarter cage).
  - Continuation: after Black's reply, continue with 3.1 (`CONTINUE_3_1`).

#### Phase 4: Mate
- **Entry condition:** The target cage is present.
- **Exit state:** Checkmate.
- **Rule 4.1 (*) (Reach the support mating square):**
  - Condition: $K_W$ is not on the support mating square $S$.
  - Move selection:
    1. If $K_W$ shares $S$'s rank ($y_{KW} = y_S$) or file ($x_{KW} = x_S$): take a 1-square step along that line towards $S$.
    2. Otherwise ($x_{KW} \ne x_S$ and $y_{KW} \ne y_S$):
       - Let diagonal step be $\Delta = (\text{sgn}(x_S - x_{KW}), \text{sgn}(y_S - y_{KW}))$, candidate $s_{diag} = K_W + \Delta$.
       - If $s_{diag} \notin \text{Block}(Q, C)$: play $s_{diag}$.
       - If $s_{diag} \in \text{Block}(Q, C)$: test straight steps towards $S$: along file $(x_{KW}, y_{KW} + \Delta_y)$ and along rank $(x_{KW} + \Delta_x, y_{KW})$. Select the straight step staying outside $\text{Block}(Q, C)$.
  - Continuation: after Black's reply, continue with 4.1 (`CONTINUE_4_1`).
- **Rule 4.2 (*) (Mate):**
  - Move: legal queen move $Q \to M$ (the mating square).
  - Checkmate delivered; game ends.

---

## 4. Verification and Measurement Architecture

### 4.1 Enumeration of Legal Starting Positions
- White has King and Queen; Black has King.
- Total board configurations: $64 \times 63 \times 62 = 249{,}984$.
- Legality filters:
  - Kings cannot be adjacent ($d_\infty(K_W, K_B) \ge 2$).
  - Black king cannot be in check (since White is to move, Black could not have legally left their king in check).
  - Halfmove clock is set to zero.

### 4.2 Game Tree Exploration and Exact History Constraints
- From each start $s$, every permitted White move and every legal Black reply must be explored.
- **Start Success:** A start succeeds iff every branch terminates in checkmate. Any branch encountering stalemate, queen capture, illegal move, instruction-gap, cycle, repetition, or exceeding the 50-move limit (100 plies) causes start $s$ to fail.
- **Repetition Detection:** Checked on actual game history on **both sides' turns** (White to move boards and Black to move boards) across remembered states. Three occurrences of the same board configuration on the same side's turn constitutes a threefold repetition draw.
- **Fifty-Move Clock:** Zero halfmove clock at start; White moves increment the clock. Reaching 50 White moves without mate fails.
- **State Caching vs. History Dependence:**
  - A state in the state graph is a pair `(board_fen_turn, remembered_state)`.
  - Whether a state is intrinsically mating and its worst-case path length $L$ can be computed via retrograde analysis or memoized DFS on the state graph, **provided that**:
    1. Cycles in the state graph are detected and flagged as non-terminating failures.
    2. Any board repetition along the actual game history prefix is verified.
    3. Caches never conflate history-dependent cycle/depth failures with intrinsic state results.
- **Exports:**
  - `per-start.tsv`: `FEN \t L \t moves` for all legal starting positions.
  - `reached.tsv`: `FEN \t move:rule ...` for every board occurring with White to move across any permitted game from any start.
