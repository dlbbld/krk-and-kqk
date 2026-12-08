# Independent Rule-by-Rule Reading: KQK Knight Follow

## 1. Rule Account

### Control Flow, Dispatch, and Memory Model

Before examining individual phases, the general execution rules in **How to follow the instructions** establish how phases and rules are entered and remembered across moves:

- **Initial entry:**
  > "Start with the first phase. Enter it only if its entry condition holds; otherwise proceed to the next phase."
  > "From every legal starting position, first check the entry condition of phase zero."
  At the start of play (`start_memory(board)`), the player has not yet entered or skipped any phase, so dispatch begins by checking the entry condition of Phase zero (`('enter_phase', 0)`).

- **Proceeding to a phase (entry-condition cascade):**
  > "Whenever you proceed to a phase, including when a rule tells you to do so, check its entry condition. If it does not hold, proceed to the next phase and apply the same check."
  > "On entering a phase, check its rules in order and use the first one that supplies a candidate. If it supplies several candidates, any may be chosen."

- **Resuming at a specified rule (skipping phase entry condition):**
  > "When an instruction refers you to a rule, resume checking at the rule you are referred to, without rechecking the phase's entry condition. This applies both within the current phase and when a rule in the current phase refers you to a rule in a later phase. From there, check the rules in order and use the first one that supplies a candidate."
  Wait-free rule referrals therefore require the player (and `memory`) to distinguish between **proceeding to phase $P$** (which checks phase $P$'s entry condition and may cascade to $P+1, \dots$) and **continuing with rule $P.r$** (which bypasses phase $P$'s entry condition and tests rules in order starting at $P.r$).

- **Non-instructional text (no player obligation to verify):**
  - Notes: `"Text introduced by **Note** provides explanation outside the playing instructions."`
  - Rule headings: `"Each rule begins with a bold heading that describes its purpose. The heading adds no instruction."`
  - Guarantees and `*` marks: `"Whenever you enter a phase or resume at a specified rule, one pass through the applicable rules supplies a move. When you reach a rule whose condition holds, it supplies at least one move. An instruction marked (*) allows exactly one move when it applies. These guarantees add no check for the player."`
  - Exit states: `"**Exit state** describes the position in which a phase is left: after Black's reply to the phase's last White move, or immediately after that White move if it gives checkmate. A phase that can end the game says so in its exit state. It adds no check for the player."`

---

### Phase zero: corner mate

- **Entry condition:**
  > "**Enter if:** Black's king is in a corner, our king guards the square diagonally next to that corner, and the queen can move to that square."
  - Checked only on White's first move (`('enter_phase', 0)`), because phases only advance forward and no rule refers back to Phase zero.
  - Holds iff:
    1. Black's king stands on `a1`, `a8`, `h1`, or `h8`;
    2. White's king stands next to (orthogonally or diagonally) the unique board square diagonally adjacent to that corner (`b2`, `b7`, `g2`, or `g7` respectively); and
    3. White's queen has a legal chess move to that diagonally adjacent square.
  - If this entry condition does not hold, proceed to Phase one (`('enter_phase', 1)`).

- **Stated exit state:**
  > "**Exit state:** checkmate."

- **Player obligations on Phase zero entry:**
  - Check whether Black's king occupies a board corner.
  - Identify the unique diagonally adjacent square (`b2`/`b7`/`g2`/`g7`).
  - Check whether White's king is adjacent (including diagonally) to that square.
  - Check whether White's queen can legally reach that square along an unobstructed rank, file, or diagonal.
  - No post-move check for checkmate is obligated by the exit state or `"This is mate."`

#### Rule `0.1` — Corner mate (`*` — marked as allowing exactly one move)

- **Supporting text:**
  > "- **0.1 Corner mate.** * Move the queen to that guarded square diagonally next to Black's king. This is mate."

- **Condition:**
  - Unconditional once Phase zero is entered (and `0.1` is never jumped to directly by another rule). `"that guarded square diagonally next to Black's king"` refers to the corner-adjacent diagonal square verified in Phase zero's entry condition (since Black's king is in a corner, only one board square is diagonally next to Black's king).

- **Candidate set and ties:**
  - **Marked multiplicity:** Exactly one move (`*`).
  - **Actual candidate set from wording:** All legal queen moves to that single square (`b2`, `b7`, `g2`, or `g7`). Because White has one queen and there is one target square, and Phase zero was entered only because `"the queen can move to that square"`, the wording permits **exactly one move** whenever `0.1` is reached. No ties can occur.

- **Memory read and set:**
  - **Reads:** Dispatch state `('enter_phase', 0)` (start of game). Within the same move decision, uses the square identified in Phase zero's entry condition.
  - **Sets:** None / terminal (`None`), as the game ends immediately in checkmate.

- **Result / continuation:**
  - `"This is mate."` Always delivers actual checkmate in chess: Black's king is in the corner (`a8`, say), the queen on `b7` gives check and attacks both adjacent edge squares (`a7`, `b8`), and White's king guards `b7` so Black's king cannot capture the queen.

- **Selector return values:**
  - `rule`: `'0.1'` — `"**0.1** is the rule of phase zero."` / `"- **0.1 Corner mate.** *"`
  - `step`: `None` — Single-move instruction (`"Move the queen to that guarded square diagonally next to Black's king."`).
  - `one_move`: `True` — Marked with `*` (`"An instruction marked (*) allows exactly one move when it applies."`).
  - `expect`: `'mate'` — `"This is mate."`

---

### Phase one: build a valid quarter cage

- **Entry condition:**
  > "**Enter if:** there is no valid quarter cage."
  - By the definitions of **Quarter cage** and **Valid quarter cage**:
    > "**Quarter cage.** Consider the rectangular blocks of board squares whose opposite corners are the queen's square and a board corner, including both. We call such a block a quarter cage when Black's king occupies a square of the block that is not on the queen's rank or file and our king is outside the whole block. The block's board corner is the quarter cage's corner."
    > "**Valid quarter cage.** A quarter cage in which the queen is neither diagonally next to its corner nor a knight's move from its corner."
  - Note a structural property of this geometry: for any positions of White's queen $(f_Q, r_Q)$ and Black's king $(f_{BK}, r_{BK})$ with $f_{BK} \neq f_Q$ and $r_{BK} \neq r_Q$, at most one board corner $C \in \{\text{a1}, \text{h1}, \text{a8}, \text{h8}\}$ can contain $(f_{BK}, r_{BK})$ in the rectangle $B(Q, C)$, namely $f_C = \text{a}$ if $f_{BK} < f_Q$ else $\text{h}$, and $r_C = 1$ if $r_{BK} < r_Q$ else $8$. Thus at most one quarter cage (and at most one valid quarter cage) can exist on any board.
  - If no valid quarter cage exists, enter Phase one and check rules `1.1`–`1.4` in order; otherwise proceed to Phase two (`('enter_phase', 2)`).

- **Stated exit state:**
  > "**Exit state:** a valid quarter cage, or checkmate by 1.2."

- **Player obligations in Phase one:**
  - On phase entry (and after Black's reply to `1.2`), determine whether a valid quarter cage currently exists (checking that Black's king is off the queen's rank and file, White's king is strictly outside the rectangle between the queen and the unique candidate corner, and the queen is neither diagonally adjacent to nor a knight's move from that corner).
  - For candidate queen moves in `1.1`, mentally test the resulting board after the queen move for a valid quarter cage and verify that the destination square is either next to White's king or not next to Black's king.
  - Remember after White's move whether to `"proceed to phase two"` (`1.1`, or `1.2` if Black's reply leaves a valid quarter cage) or `"continue with 1.1"` (`1.2` otherwise, `1.3`, `1.4`).
  - The Note after `1.4` (`"Rules 1.3 and 1.4 are played at most once in total..."`) and the Exit state add no check for the player.

#### Rule `1.1` — Build a valid quarter cage (allows a choice)

- **Supporting text:**
  > "- **1.1 Build a valid quarter cage.** If a queen move to a square guarded by our king or a square not attacked by Black's king can build a valid quarter cage, play it - Then after any Black move, proceed to phase two."

- **Condition:**
  - There exists at least one legal queen move $Q \to q'$ such that:
    1. $q'$ is guarded by White's king (next to White's king, including diagonally) **or** $q'$ is not attacked by Black's king (not next to Black's king, including diagonally); and
    2. in the position resulting from $Q \to q'$, there is a valid quarter cage.

- **Candidate set and ties:**
  - **Marked multiplicity:** Choice allowed (unmarked).
  - **Candidate set:** Every legal queen move satisfying (1) and (2). All tied candidates are permitted (`"If it supplies several candidates, any may be chosen."`).

- **Memory read and set:**
  - **Reads:** `('enter_phase', 1)` or `('resume_rule', '1.1')`.
  - **Sets:** After Black's reply, `('enter_phase', 2)` (`"Then after any Black move, proceed to phase two."`).

- **Result / continuation:**
  - Expects a legal Black reply, after which Phase two's entry condition is checked. (Because every valid quarter cage leaves Black's king with at least one unattacked square inside the cage away from White's outside king and off the queen's single diagonal ray, `1.1` cannot deliver checkmate or stalemate.)

- **Selector return values:**
  - `rule`: `'1.1'` — `"**1.1** is the first rule of phase one."` / `"- **1.1 Build a valid quarter cage.**"`
  - `step`: `None` — Single-move instruction.
  - `one_move`: `False` — Unmarked instruction.
  - `expect`: `'reply'` — `"Then after any Black move, proceed to phase two."`

#### Rule `1.2` — Reach the edge (allows a choice)

- **Supporting text:**
  > "- **1.2 Reach the edge.** If the queen is off the edge, move it to any edge square that Black's king does not attack, including a corner. If this move gives checkmate, the game is over. After any Black reply, proceed to phase two if there is a valid quarter cage. Otherwise, continue with 1.1."

- **Condition:**
  - Reached when `1.1` supplies no candidate and White's queen currently stands off the board edge (on one of the 36 interior squares `b2`–`g7`).

- **Candidate set and ties:**
  - **Marked multiplicity:** Choice allowed (unmarked).
  - **Candidate set:** Every legal queen move to a perimeter square (rank `1` or `8`, or file `a` or `h`, including corners) that is **not** next to Black's king (orthogonally or diagonally). Unlike `1.1`, `1.2` does not permit an edge square attacked by Black's king even when guarded by White's king. All qualifying moves are returned.

- **Memory read and set:**
  - **Reads:** `('enter_phase', 1)` or `('resume_rule', '1.1')` (after `1.1` supplies no move).
  - **Sets:** If the move gives checkmate, game terminates; otherwise `token` marks a `1.2` transition so `after_reply(board, token)` inspects `board` after Black's reply and returns `('enter_phase', 2)` if `board` has a valid quarter cage, or `('resume_rule', '1.1')` otherwise.

- **Result / continuation:**
  - Explicitly authorizes termination if the move gives checkmate (`"If this move gives checkmate, the game is over."`), and otherwise branches after Black's reply depending on whether a valid quarter cage exists after that reply.

- **Selector return values:**
  - `rule`: `'1.2'` — `"- **1.2 Reach the edge.**"`
  - `step`: `None` — Single-move instruction.
  - `one_move`: `False` — Unmarked instruction.
  - `expect`: `'either'` — `"If this move gives checkmate, the game is over. After any Black reply, proceed to phase two if there is a valid quarter cage. Otherwise, continue with 1.1."`

#### Rule `1.3` — Go to a corner (allows a choice)

- **Supporting text:**
  > "- **1.3 Go to a corner.** If the queen is not in a corner, move it to any free corner not attacked by Black's king - Then after any Black move, continue with 1.1."

- **Condition:**
  - Reached when `1.1` and `1.2` supply no candidate and White's queen is not currently on `a1`, `h1`, `a8`, or `h8`.

- **Candidate set and ties:**
  - **Marked multiplicity:** Choice allowed (unmarked).
  - **Candidate set:** Every legal queen move to an unoccupied corner (`a1`, `h1`, `a8`, `h8`) that is not next to Black's king (orthogonally or diagonally). Any tied corner moves are all permitted.

- **Memory read and set:**
  - **Reads:** `('enter_phase', 1)` or `('resume_rule', '1.1')` (falling through `1.1` and `1.2`).
  - **Sets:** After Black's reply, `('resume_rule', '1.1')` (`"Then after any Black move, continue with 1.1."`). (With the queen in a corner, no quarter cage can exist after Black's reply because the only rectangle containing interior squares is the full $8\times 8$ board, which also contains White's king.)

- **Result / continuation:**
  - Expects a Black reply, then resumes checking at `1.1` without rechecking Phase one's entry condition.

- **Selector return values:**
  - `rule`: `'1.3'` — `"- **1.3 Go to a corner.**"`
  - `step`: `None` — Single-move instruction.
  - `one_move`: `False` — Unmarked instruction.
  - `expect`: `'reply'` — `"Then after any Black move, continue with 1.1."`

#### Rule `1.4` — Go to another corner (allows a choice)

- **Supporting text:**
  > "- **1.4 Go to another corner.** Move the queen to any other free corner not attacked by Black's king - Then after any Black move, continue with 1.1."

- **Condition:**
  - Reached when `1.1`, `1.2`, and `1.3` supply no candidate (in normal play, when the queen already occupies one of the four corners).

- **Candidate set and ties:**
  - **Marked multiplicity:** Choice allowed (unmarked).
  - **Candidate set:** Every legal queen move from its current corner to a different unoccupied corner (`a1`, `h1`, `a8`, `h8`) not next to Black's king. All tied moves are permitted. (If `1.4` were ever reached with the queen not in a corner because `1.3`'s condition held while `1.3` supplied zero moves, `"other free corner"` would lack a referent current corner; see Findings.)

- **Memory read and set:**
  - **Reads:** `('enter_phase', 1)` or `('resume_rule', '1.1')` (falling through `1.1`–`1.3`).
  - **Sets:** After Black's reply, `('resume_rule', '1.1')` (`"Then after any Black move, continue with 1.1."`).

- **Result / continuation:**
  - Expects a Black reply, then resumes checking at `1.1`.

- **Selector return values:**
  - `rule`: `'1.4'` — `"- **1.4 Go to another corner.**"`
  - `step`: `None` — Single-move instruction.
  - `one_move`: `False` — Unmarked instruction.
  - `expect`: `'reply'` — `"Then after any Black move, continue with 1.1."`

---

### Phase two: establish knight distance

- **Entry condition:**
  > "**Enter if:** there is no target cage and the queen is not at knight distance."
  - Supporting definitions:
    > "**Knight distance.** Our queen is at knight distance from Black's king when a knight on our queen's square would attack Black's king."
    > "**Target cage.** A valid quarter cage with our queen on a queen cage lock square of its quarter cage corner."
    (Queen cage lock squares from the table: `a8 -> d7, b5`; `h8 -> e7, g5`; `a1 -> d2, b4`; `h1 -> e2, g4`.)
  - Whenever Phase two is reached (either initially after skipping Phases zero and one, or via `"proceed to phase two"` after `1.1` or `1.2`), a valid quarter cage already exists on the board.
  - Phase two is entered iff that valid quarter cage is **not** a target cage and White's queen is **not** at knight distance ($\{|f_Q - f_{BK}|, |r_Q - r_{BK}|\} \neq \{1, 2\}$). Otherwise, skip Phase two and proceed to Phase three (`('enter_phase', 3)` — which in turn cascades to Phase four if there is already a target cage).

- **Stated exit state:**
  > "**Exit state:** a valid quarter cage in which the queen is at knight distance after Black's move, or in which the queen's last move went to knight distance. Either 2.1 or 2.2 can already have built the target cage. In that case, skip phase three and proceed to phase four."
  - Note on how the rules realize the target-cage skip without an extra check: `2.1` ends with `"proceed to phase three"`, and when `2.2` builds a target cage (for example `Qd3-d7` with corner `a8` and Black's king on `a8` or `c8`), the only unattacked square remaining in the cage for Black's reply is `b8` (at knight distance from `d7`), so `2.2`'s `"if the queen is at knight distance, proceed to phase three"` also triggers `"proceed to phase three"`. By the general rule `"Whenever you proceed to a phase, including when a rule tells you to do so, check its entry condition. If it does not hold, proceed to the next phase and apply the same check"`, Phase three's entry condition (`"there is no target cage"`) fails and play proceeds directly to Phase four.

- **Player obligations in Phase two:**
  - On phase entry, check whether the current valid quarter cage already has the queen on one of its corner's two lock squares, and check whether the queen is currently a knight's move from Black's king.
  - Identify the current valid quarter cage corner before White's move, and verify that any candidate queen move preserves a valid quarter cage with that **same** corner.
  - In `2.2`, check rank/file adjacency to Black's king, destination safety (guarded by White's king or not attacked by Black's king), and—after Black's reply—whether the queen now stands at knight distance from Black's king.
  - Remember after White's move whether to `"proceed to phase three"` (`2.1`, or `2.2` when Black's reply leaves the queen at knight distance) or `"continue with 2.1"` (`2.2` otherwise).

#### Rule `2.1` — Move to knight distance (allows a choice)

- **Supporting text:**
  > "- **2.1 Move to knight distance.** If you can move the queen to a square at knight distance, keeping a valid quarter cage with the same quarter cage corner, play it - Then after any Black move, proceed to phase three."

- **Condition:**
  - There exists at least one legal queen move $Q \to q'$ such that:
    1. $q'$ is at knight distance from Black's king ($\{|f_{q'} - f_{BK}|, |r_{q'} - r_{BK}|\} = \{1, 2\}$); and
    2. in the position after $Q \to q'$, there is a valid quarter cage whose corner is the same as the valid quarter cage corner before White's move.
  - (A square at knight distance from Black's king is never adjacent to Black's king, so it cannot be captured.)

- **Candidate set and ties:**
  - **Marked multiplicity:** Choice allowed (unmarked).
  - **Candidate set:** Every legal queen move satisfying (1) and (2) (up to two knight-distance squares can keep the same quarter cage corner). All qualifying moves are permitted.

- **Memory read and set:**
  - **Reads:** `('enter_phase', 2)` or `('resume_rule', '2.1')`. Reads the current valid quarter cage corner from the board before White's move.
  - **Sets:** After Black's reply, `('enter_phase', 3)` (`"Then after any Black move, proceed to phase three."`).

- **Result / continuation:**
  - Expects a Black reply (valid quarter cage guarantees Black has at least one legal move), then checks Phase three's entry condition (cascading to Phase four if a target cage is already present).

- **Selector return values:**
  - `rule`: `'2.1'` — `"- **2.1 Move to knight distance.**"`
  - `step`: `None` — Single-move instruction.
  - `one_move`: `False` — Unmarked instruction.
  - `expect`: `'reply'` — `"Then after any Black move, proceed to phase three."`

#### Rule `2.2` — Move to an adjacent rank or file (allows a choice)

- **Supporting text:**
  > "- **2.2 Move to an adjacent rank or file.** Move the queen to a square on a rank next to Black's king's rank or on a file next to Black's king's file. The queen may move along such a rank or file if she is already on it. Choose a square guarded by our king or not attacked by Black's king, keeping a valid quarter cage with the same quarter cage corner. After any Black move, if the queen is at knight distance, proceed to phase three. Otherwise, continue with 2.1."

- **Condition:**
  - Reached when `2.1` supplies no candidate. Requires a legal queen move $Q \to q'$ such that:
    1. $|r_{q'} - r_{BK}| = 1$ or $|f_{q'} - f_{BK}| = 1$ (inclusive `or`: squares diagonally adjacent to Black's king satisfy both, which is why the safety clause is nontrivial—among cage-preserving squares off Black's king's rank and file, only squares with $|f_{q'} - f_{BK}| = 1$ and $|r_{q'} - r_{BK}| = 1$ are attacked by Black's king);
    2. $q'$ is guarded by White's king or not attacked by Black's king; and
    3. in the position after $Q \to q'$, there is a valid quarter cage with the same quarter cage corner as before White's move.

- **Candidate set and ties:**
  - **Marked multiplicity:** Choice allowed (unmarked).
  - **Candidate set:** All legal queen moves satisfying (1)–(3), including moves along an adjacent rank or file when the queen already stands on one. Any tied candidates may be chosen.

- **Memory read and set:**
  - **Reads:** `('enter_phase', 2)` or `('resume_rule', '2.1')` (falling through when `2.1` supplies no move); reads the current quarter cage corner from the board before White's move.
  - **Sets:** `token` marks a `2.2` transition; `after_reply(board, token)` inspects `board` after Black's reply and returns `('enter_phase', 3)` if White's queen is now at knight distance from Black's king, or `('resume_rule', '2.1')` otherwise.

- **Result / continuation:**
  - Expects a Black reply, then either proceeds to Phase three (checking Phase three's entry condition) if Black's reply placed Black's king at knight distance from the queen, or resumes at `2.1`.

- **Selector return values:**
  - `rule`: `'2.2'` — `"- **2.2 Move to an adjacent rank or file.**"`
  - `step`: `None` — Single-move instruction.
  - `one_move`: `False` — Unmarked instruction.
  - `expect`: `'reply'` — `"After any Black move, if the queen is at knight distance, proceed to phase three. Otherwise, continue with 2.1."`

---

### Phase three: follow at knight distance until the target cage is reached

- **Entry condition:**
  > "**Enter if:** there is no target cage."
  - Checked when Phase three is reached via `"proceed to phase three"` (either initially after skipping Phases zero–two, or after `2.1` / `2.2`). If a target cage already exists on the board, skip Phase three and proceed to Phase four (`('enter_phase', 4)`).
  - Note that once inside Phase three, rules `3.2`, `3.3`, `3.4` (when no target cage was formed), and `3.5` all end with `"continue with 3.1"`, which by the general rule referral instruction resumes directly at `3.1` without rechecking Phase three's entry condition.

- **Stated exit state:**
  > "**Exit state:** the target cage."

- **Player obligations in Phase three:**
  - On phase entry, check whether the current valid quarter cage is already a target cage (queen on a lock square of its corner).
  - At `3.1`, check whether Black's king is in a corner and identify which of that corner's two queen cage lock squares the queen can legally reach.
  - At `3.2` and `3.3`, check whether the queen stands on rank `1`/`8` (`3.2`) or file `a`/`h` (`3.3`) at knight distance from Black's king, and find the other knight-distance square along the same file (`3.2`) or rank (`3.3`).
  - At `3.4`, find queen moves to knight distance that preserve a valid quarter cage with the **same** quarter cage corner (note that `3.2` and `3.3` invert the corner to the adjacent corner along the opposite edge, whereas `3.4` keeps the same corner), and **immediately after moving the queen** check whether the resulting position is a target cage in order to remember whether to continue with `4.1` or `3.1` after Black's reply.
  - At `3.5`, identify the boundary of the current valid quarter cage and choose any legal king move to a square strictly outside that rectangular block.
  - Remember across Black's reply whether to `"continue with 3.1"` or `"continue with 4.1"`.

#### Rule `3.1` — Corner finish (`*` — marked as allowing exactly one move)

- **Supporting text:**
  > "- **3.1 Corner finish.** * If Black's king is in a corner, move the queen to the reachable queen cage lock square of that corner - Then after any Black move, continue with 4.1."
  > "**Note:** In positions reached here, the queen can reach exactly one of the two queen cage lock squares, and this move creates the target cage."

- **Condition:**
  - Black's king currently occupies a board corner (`a1`, `h1`, `a8`, or `h8`).

- **Candidate set and ties:**
  - **Marked multiplicity:** Exactly one move (`*`).
  - **Actual candidate set from wording:** Every legal queen move to either of the two queen cage lock squares listed in the table for Black's king's corner (`a8 -> d7, b5`; `h8 -> e7, g5`; `a1 -> d2, b4`; `h1 -> e2, g4`).
  - **Verification of the `*` claim on reachable positions:** In all positions reachable at `3.1` from `start_memory`, Black's king has just stepped into the corner (say `a8`) from `a7`, `b8`, or `b7` while a valid non-target quarter cage existed and the queen stood within knight-follow geometry. Squares from which a queen could reach both `d7` and `b5` in one move are `c6`, `d5`, `b7` (all of which attack `a8`, making Black's move to `a8` illegal), `a4`, `e8` (not quarter cages with `a8`), and `d3`, `f5` (too far from `a7`/`b7`/`b8` to reach `3.1` with `BK = a8`). Thus in reachable play `3.1` supplies **exactly one move** (`c5 -> b5` or `d6 -> d7` up to symmetry). Following `prompt.md`, the implementation does not filter to one move by assumption; it returns all legal queen moves to the corner's two lock squares (and records a note if zero moves are available when `3.1`'s condition holds).

- **Memory read and set:**
  - **Reads:** `('enter_phase', 3)` or `('resume_rule', '3.1')`.
  - **Sets:** After Black's reply, `('resume_rule', '4.1')` (`"Then after any Black move, continue with 4.1."`).

- **Result / continuation:**
  - Creates the target cage; Black's king in `a8` (say, with queen on `d7` or `b5`) has the unique legal move `Kb8` (or `Ka7`), keeping the target cage intact, after which play continues at `4.1`.

- **Selector return values:**
  - `rule`: `'3.1'` — `"- **3.1 Corner finish.** *"`
  - `step`: `None` — Single-move instruction.
  - `one_move`: `True` — Marked with `*`.
  - `expect`: `'reply'` — `"Then after any Black move, continue with 4.1."`

#### Rule `3.2` — Invert from edge rank (`*` — marked as allowing exactly one move)

- **Supporting text:**
  > "- **3.2 Invert from edge rank.** * If the queen stands on either edge rank (1 or 8) and is at knight distance, move the queen along its file to knight distance from Black's king - Then after any Black move, continue with 3.1."

- **Condition:**
  - Reached when `3.1` does not apply (Black's king is not in a corner), White's queen stands on rank `1` or rank `8`, and White's queen is currently at knight distance from Black's king.

- **Candidate set and ties:**
  - **Marked multiplicity:** Exactly one move (`*`).
  - **Actual candidate set from wording:** Every legal queen move along the queen's current file ($f_{q'} = f_Q, r_{q'} \neq r_Q$) to a square at knight distance from Black's king.
  - **Verification of the `*` claim:** When a valid quarter cage exists with the queen on rank `1` (or `8`), the quarter cage corner lies on rank `8` (or `1`), so the rectangle $B(Q, C)$ spans all 8 ranks and White's king stands strictly outside its file range ($f_{WK}$ not on $f_Q$). Black's king is off file $f_Q$ at rank `2` or `3` (from rank `1`), so jumping across Black's king's rank along file $f_Q$ to rank `3` or `5` ($r' = 2 r_{BK}$) is always unobstructed and unique, producing **exactly one move** and inverting the valid quarter cage corner to the opposite edge (`a8 <-> a1` or `h8 <-> h1`, never landing on an invalid square or a lock square of the new corner).

- **Memory read and set:**
  - **Reads:** `('enter_phase', 3)` or `('resume_rule', '3.1')` (after `3.1` is false).
  - **Sets:** After Black's reply, `('resume_rule', '3.1')` (`"Then after any Black move, continue with 3.1."`).

- **Result / continuation:**
  - Inverts the valid quarter cage across Black's king; expects a Black reply, then resumes at `3.1`.

- **Selector return values:**
  - `rule`: `'3.2'` — `"- **3.2 Invert from edge rank.** *"`
  - `step`: `None` — Single-move instruction.
  - `one_move`: `True` — Marked with `*`.
  - `expect`: `'reply'` — `"Then after any Black move, continue with 3.1."`

#### Rule `3.3` — Invert from edge file (`*` — marked as allowing exactly one move)

- **Supporting text:**
  > "- **3.3 Invert from edge file.** * If the queen stands on either edge file (the a-file or the h-file) and is at knight distance, move the queen along its rank to knight distance from Black's king - Then after any Black move, continue with 3.1."

- **Condition:**
  - Reached when `3.1` and `3.2` do not apply (note that a queen in a corner cannot have a quarter cage because the opposite-corner block is the whole $8\times 8$ board containing White's king, so `3.2` and `3.3` are mutually exclusive in valid quarter cages), White's queen stands on file `a` or file `h`, and White's queen is at knight distance from Black's king.

- **Candidate set and ties:**
  - **Marked multiplicity:** Exactly one move (`*`).
  - **Actual candidate set from wording:** Every legal queen move along the queen's current rank ($r_{q'} = r_Q, f_{q'} \neq f_Q$) to a square at knight distance from Black's king.
  - **Verification of the `*` claim:** Symmetrically to `3.2`, $B(Q, C)$ spans all 8 files so White's king is strictly outside its rank range (never on $r_Q$), making the symmetric knight-distance square across Black's king's file along rank $r_Q$ unobstructed and unique (**exactly one move**), inverting the valid quarter cage corner (`h8 <-> a8` or `h1 <-> a1`).

- **Memory read and set:**
  - **Reads:** `('enter_phase', 3)` or `('resume_rule', '3.1')` (after `3.1`–`3.2` are false).
  - **Sets:** After Black's reply, `('resume_rule', '3.1')` (`"Then after any Black move, continue with 3.1."`).

- **Result / continuation:**
  - Inverts the valid quarter cage horizontally; expects a Black reply, then resumes at `3.1`.

- **Selector return values:**
  - `rule`: `'3.3'` — `"- **3.3 Invert from edge file.** *"`
  - `step`: `None` — Single-move instruction.
  - `one_move`: `True` — Marked with `*`.
  - `expect`: `'reply'` — `"Then after any Black move, continue with 3.1."`

#### Rule `3.4` — Follow (allows a choice)

- **Supporting text:**
  > "- **3.4 Follow.** If you can move the queen to a square at knight distance, keeping a valid quarter cage with the same quarter cage corner, play it (also if the queen is already at knight distance). Immediately after moving the queen, check whether there is a target cage. If so, continue with 4.1 after Black's reply. Otherwise, continue with 3.1 after Black's reply."

- **Condition:**
  - Reached when `3.1`–`3.3` supply no move, and there exists at least one legal queen move $Q \to q'$ to a square at knight distance from Black's king that maintains a valid quarter cage with the same quarter cage corner as before White's move.

- **Candidate set and ties:**
  - **Marked multiplicity:** Choice allowed (unmarked).
  - **Candidate set:** All legal queen moves $Q \to q'$ (including when $Q$ is already at knight distance, since $q' \neq Q$ by chess legality) that place the queen at knight distance from Black's king and preserve a valid quarter cage with the same corner. Up to two such squares can exist; all qualifying moves are permitted.

- **Memory read and set:**
  - **Reads:** `('enter_phase', 3)` or `('resume_rule', '3.1')`; reads the current valid quarter cage corner from the board before White's move.
  - **Sets:** Evaluated immediately on the board after White's move $Q \to q'$: if that position has a target cage, sets continuation after Black's reply to `('resume_rule', '4.1')`; otherwise sets continuation to `('resume_rule', '3.1')`.

- **Result / continuation:**
  - Expects a Black reply (valid quarter cage guarantees Black has a legal reply and cannot break the cage), then resumes at `4.1` or `3.1` as determined immediately after White's move.

- **Selector return values:**
  - `rule`: `'3.4'` — `"- **3.4 Follow.**"`
  - `step`: `None` — Single-move instruction.
  - `one_move`: `False` — Unmarked instruction.
  - `expect`: `'reply'` — `"If so, continue with 4.1 after Black's reply. Otherwise, continue with 3.1 after Black's reply."`

#### Rule `3.5` — Keep the queen in place (allows a choice)

- **Supporting text:**
  > "- **3.5 Keep the queen in place.** Move our king to any square outside the valid quarter cage - Then after any Black move, continue with 3.1."

- **Condition:**
  - Reached as fallback when `3.1`–`3.4` supply no candidate (for example, `8/1k6/3Q4/2K5/8/8/8/8 w - - 0 1`, where White's king on `c5` occupies the only other knight-distance square keeping corner `a8`).

- **Candidate set and ties:**
  - **Marked multiplicity:** Choice allowed (unmarked).
  - **Candidate set:** Every legal White king move $K \to k'$ whose destination square $k'$ lies strictly outside the rectangular block $B(Q, C)$ of the current valid quarter cage. All qualifying king moves are returned.

- **Memory read and set:**
  - **Reads:** `('enter_phase', 3)` or `('resume_rule', '3.1')`; reads the current valid quarter cage rectangle from the board.
  - **Sets:** After Black's reply, `('resume_rule', '3.1')` (`"Then after any Black move, continue with 3.1."`).

- **Result / continuation:**
  - Keeping the queen in place and moving White's king to another square outside $B(Q, C)$ preserves the valid quarter cage; Black's king is never adjacent to the queen in a legal White-to-move position and always has a legal move inside the cage. After Black's reply, play resumes at `3.1`.

- **Selector return values:**
  - `rule`: `'3.5'` — `"- **3.5 Keep the queen in place.**"`
  - `step`: `None` — Single-move instruction.
  - `one_move`: `False` — Unmarked instruction.
  - `expect`: `'reply'` — `"Then after any Black move, continue with 3.1."`

---

### Phase four: mate

- **Entry condition:**
  > "**Enter this phase whenever you reach it.**"
  - Unconditional (`True`) whenever dispatch reaches Phase four (`('enter_phase', 4)`), and also entered directly at `4.1` via `"continue with 4.1"` from `3.1`, `3.4`, or Phase four's own king-move loop.

- **Stated exit state:**
  > "**Exit state:** checkmate."

- **Phase-level setup instruction:**
  > "Use the support mating square and mating square of the target cage."
  > "After each king move and Black's reply, continue with 4.1."
  - Supporting definitions and table (lines 52–69):
    - `a8` (`d7` or `b5`): support mating square `c6`, mating square `b7`
    - `h8` (`e7` or `g5`): support mating square `f6`, mating square `g7`
    - `a1` (`d2` or `b4`): support mating square `c3`, mating square `b2`
    - `h1` (`e2` or `g4`): support mating square `f3`, mating square `g2`
  - Every path reaching Phase four (`('enter_phase', 4)` after Phase three's `"there is no target cage"` fails, or `('resume_rule', '4.1')` after `3.1`, `3.4`, or `4.2`–`4.4`) arrives with a unique target cage on the board. (If `decide` were ever invoked in Phase four on an artificial board without a target cage, `"the target cage"` would be undefined and must return a labelled `gap` rather than guessing a corner.)

- **Player obligations in Phase four:**
  - Identify (or keep in mind) the target cage's corner and its associated support mating square and mating square (either by geometric definition—two diagonal steps and one diagonal step from the corner—or from the table).
  - At `4.1`, check whether White's king stands on the support mating square.
  - At `4.2`, check whether White's king shares a rank or file with the support mating square and step one square towards it along that line.
  - At `4.3`, check whether White's king is on a board edge and diagonally adjacent to White's queen, and step one square orthogonally inward off that edge (needed e.g. on `e8` when the queen is on `d7`, where the diagonal step towards `c6` is blocked by `d7`).
  - At `4.4`, step one square diagonally reducing both rank distance and file distance to the support mating square.
  - After any king move (`4.2`, `4.3`, `4.4`) and Black's reply, resume checking at `4.1`.

#### Rule `4.1` — Mate (`*` — marked as allowing exactly one move)

- **Supporting text:**
  > "- **4.1 Mate.** * If our king is on the support mating square, move the queen to the mating square. This is mate."

- **Condition:**
  - White's king stands on the support mating square of the target cage (e.g., `c6` for corner `a8`).

- **Candidate set and ties:**
  - **Marked multiplicity:** Exactly one move (`*`).
  - **Actual candidate set from wording:** Every legal queen move to the mating square of the target cage (e.g., `Qd7-b7` or `Qb5-b7` for corner `a8`). Because the path from the lock square (`d7` or `b5`) to the mating square (`b7`) passes only through `c7` or `b6`—which lie on the queen's rank/file and outside White's king's square `c6`—the move is always unobstructed and unique (**exactly one move**).

- **Memory read and set:**
  - **Reads:** `('enter_phase', 4)` or `('resume_rule', '4.1')`; reads the target cage's support mating square and mating square from the board.
  - **Sets:** Terminal (`None`).

- **Result / continuation:**
  - `"This is mate."` Always delivers actual checkmate in chess: for corner `a8` with queen on `d7`, Black's king in a legal White-to-move position cannot stand on `c8` (which is already attacked diagonally by `Qd7`) and therefore stands on `a8` or `b8`, where `Qb7#` guarded by `Kc6` is checkmate (and symmetrically for `b5` and all other corners).

- **Selector return values:**
  - `rule`: `'4.1'` — `"- **4.1 Mate.** *"`
  - `step`: `None` — Single-move instruction.
  - `one_move`: `True` — Marked with `*`.
  - `expect`: `'mate'` — `"This is mate."`

#### Rule `4.2` — Approach along a rank or file (`*` — marked as allowing exactly one move)

- **Supporting text:**
  > "- **4.2 Approach along a rank or file.** * If our king shares the support mating square's rank or file, move our king one square along that line towards the support mating square."
  > "After each king move and Black's reply, continue with 4.1."

- **Condition:**
  - Reached when `4.1` is false (White's king is not on the support mating square), and White's king shares either the rank or the file of the support mating square.

- **Candidate set and ties:**
  - **Marked multiplicity:** Exactly one move (`*`).
  - **Actual candidate set from wording:** The single king step along that shared rank or file reducing distance to the support mating square. For corner `a8` (`d7`, support square `c6`), all outside squares on file `c` (`c1`–`c5`) and rank `6` (`a6`, `b6`, `d6`–`h6`) step to squares on rank $\le 6$, which are at distance $\ge 2$ from Black's king on `a8`/`b8` and unoccupied by the queen on `d7`, yielding **exactly one legal move** and preserving the target cage.

- **Memory read and set:**
  - **Reads:** `('enter_phase', 4)` or `('resume_rule', '4.1')` (after `4.1` is false).
  - **Sets:** After Black's reply, `('resume_rule', '4.1')` (`"After each king move and Black's reply, continue with 4.1."`).

- **Result / continuation:**
  - Preserves the target cage; Black's king alternates legally inside the two unattacked cage squares (`a8 <-> b8` for `d7`), then play resumes at `4.1`.

- **Selector return values:**
  - `rule`: `'4.2'` — `"- **4.2 Approach along a rank or file.** *"`
  - `step`: `None` — Single-move instruction.
  - `one_move`: `True` — Marked with `*`.
  - `expect`: `'reply'` — `"After each king move and Black's reply, continue with 4.1."`

#### Rule `4.3` — Walk around the queen (`*` — marked as allowing exactly one move)

- **Supporting text:**
  > "- **4.3 Walk around the queen.** * If our king is on the edge of the board and diagonally next to our queen, move our king one square orthogonally off that edge."
  > "After each king move and Black's reply, continue with 4.1."

- **Condition:**
  - Reached when `4.1` and `4.2` are false, White's king stands on an edge of the board (rank `1`, rank `8`, file `a`, or file `h`), and White's king is diagonally adjacent to White's queen ($|f_{WK} - f_Q| = 1$ and $|r_{WK} - r_Q| = 1$).

- **Candidate set and ties:**
  - **Marked multiplicity:** Exactly one move (`*`).
  - **Actual candidate set from wording:** Move White's king one square orthogonally off the board edge it occupies. In a target cage (for example `WQ = d7` with corner `a8`), the only outside edge square diagonally next to `d7` is `e8` (not a corner, because no lock square is diagonally next to a corner), so `"that edge"` is uniquely rank `8` and the unique orthogonal inward step is `Ke8-e7` (**exactly one legal move**), preserving the target cage.

- **Memory read and set:**
  - **Reads:** `('enter_phase', 4)` or `('resume_rule', '4.1')` (after `4.1`–`4.2` are false).
  - **Sets:** After Black's reply, `('resume_rule', '4.1')` (`"After each king move and Black's reply, continue with 4.1."`).

- **Result / continuation:**
  - Steps around the queen (`e8 -> e7` for `d7`, `a4 -> b4` for `b5`), preserving the target cage; after Black's reply, resumes at `4.1`.

- **Selector return values:**
  - `rule`: `'4.3'` — `"- **4.3 Walk around the queen.** *"`
  - `step`: `None` — Single-move instruction.
  - `one_move`: `True` — Marked with `*`.
  - `expect`: `'reply'` — `"After each king move and Black's reply, continue with 4.1."`

#### Rule `4.4` — Approach diagonally (`*` — marked as allowing exactly one move)

- **Supporting text:**
  > "- **4.4 Approach diagonally.** * Move our king one square diagonally, closer to both the support mating square's rank and its file."
  > "After each king move and Black's reply, continue with 4.1."

- **Condition:**
  - Reached when `4.1`–`4.3` are false (so White's king shares neither rank nor file with the support mating square, and is not on the single edge square blocked diagonally by the queen).

- **Candidate set and ties:**
  - **Marked multiplicity:** Exactly one move (`*`).
  - **Actual candidate set from wording:** The unique diagonal king step $(f_{WK} + \operatorname{sgn}(f_S - f_{WK}),\, r_{WK} + \operatorname{sgn}(r_S - r_{WK}))$ towards the support mating square $S = (f_S, r_S)$. Across all remaining outside squares (for corner `a8` and `WQ = d7`: `e7`–`h7`, `f8`–`h8`, `a1`–`b5`, `d1`–`h5`), that target square is never `d7` (`e8` was handled by `4.3` and `c6`/`e6` by `4.1`/`4.2`), lies outside $B(\text{d7}, \text{a8})$, and is at distance $\ge 2$ from Black's king on `a8`/`b8`, yielding **exactly one legal move**.

- **Memory read and set:**
  - **Reads:** `('enter_phase', 4)` or `('resume_rule', '4.1')` (after `4.1`–`4.3` are false).
  - **Sets:** After Black's reply, `('resume_rule', '4.1')` (`"After each king move and Black's reply, continue with 4.1."`).

- **Result / continuation:**
  - Preserves the target cage; after Black's reply, resumes at `4.1`.

- **Selector return values:**
  - `rule`: `'4.4'` — `"- **4.4 Approach diagonally.** *"`
  - `step`: `None` — Single-move instruction.
  - `one_move`: `True` — Marked with `*`.
  - `expect`: `'reply'` — `"After each king move and Black's reply, continue with 4.1."`

---

### Summary Table of Selector Return Values by Rule

| Rule | Marked `*`? | Multiplicity | `rule` | `step` | `one_move` | `expect` | Basis for `expect` |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `0.1` | Yes | Exactly 1 move | `'0.1'` | `None` | `True` | `'mate'` | `"This is mate."` |
| `1.1` | No | Choice | `'1.1'` | `None` | `False` | `'reply'` | `"Then after any Black move, proceed to phase two."` |
| `1.2` | No | Choice | `'1.2'` | `None` | `False` | `'either'` | `"If this move gives checkmate, the game is over. After any Black reply, ..."` |
| `1.3` | No | Choice | `'1.3'` | `None` | `False` | `'reply'` | `"Then after any Black move, continue with 1.1."` |
| `1.4` | No | Choice | `'1.4'` | `None` | `False` | `'reply'` | `"Then after any Black move, continue with 1.1."` |
| `2.1` | No | Choice | `'2.1'` | `None` | `False` | `'reply'` | `"Then after any Black move, proceed to phase three."` |
| `2.2` | No | Choice | `'2.2'` | `None` | `False` | `'reply'` | `"After any Black move, if the queen is at knight distance, ..."` |
| `3.1` | Yes | Exactly 1 move (claimed) | `'3.1'` | `None` | `True` | `'reply'` | `"Then after any Black move, continue with 4.1."` |
| `3.2` | Yes | Exactly 1 move | `'3.2'` | `None` | `True` | `'reply'` | `"Then after any Black move, continue with 3.1."` |
| `3.3` | Yes | Exactly 1 move | `'3.3'` | `None` | `True` | `'reply'` | `"Then after any Black move, continue with 3.1."` |
| `3.4` | No | Choice | `'3.4'` | `None` | `False` | `'reply'` | `"If so, continue with 4.1 after Black's reply. Otherwise, continue with 3.1 after Black's reply."` |
| `3.5` | No | Choice | `'3.5'` | `None` | `False` | `'reply'` | `"Then after any Black move, continue with 3.1."` |
| `4.1` | Yes | Exactly 1 move | `'4.1'` | `None` | `True` | `'mate'` | `"This is mate."` |
| `4.2` | Yes | Exactly 1 move | `'4.2'` | `None` | `True` | `'reply'` | `"After each king move and Black's reply, continue with 4.1."` |
| `4.3` | Yes | Exactly 1 move | `'4.3'` | `None` | `True` | `'reply'` | `"After each king move and Black's reply, continue with 4.1."` |
| `4.4` | Yes | Exactly 1 move | `'4.4'` | `None` | `True` | `'reply'` | `"After each king move and Black's reply, continue with 4.1."` |

---

## 2. Terms

### Undefined Terms
1. **`"board corner"` / `"corner"`** (used in **Free corner**, **Quarter cage**, Phase zero entry, `1.2`, `1.3`, `1.4`, `3.1`): Not defined in **Definitions**; means one of the four corner squares `a1`, `h1`, `a8`, `h8`.
2. **`"edge"` / `"off the edge"` / `"edge square"` / `"on the edge of the board"`** (`1.2`, `4.3`): Not given an entry in **Definitions**, though `3.2` and `3.3` parenthetically define `"either edge rank (1 or 8)"` and `"either edge file (the a-file or the h-file)"`, and `1.2` specifies `"any edge square ... including a corner"`. Together these identify the board edge as the 28 squares with rank in `{1, 8}` or file in `{a, h}`, and `"off the edge"` as the 36 interior squares `b2`–`g7`.
3. **Elementary board-step relations** — `"next to"` (squares in **Definitions**; ranks/files in `2.2`), `"diagonally next to"` (**Valid quarter cage**, **Mating square**, Phase zero, `4.3`), `"two diagonal steps from"` (**Support mating square**), `"a knight's move from"` (**Valid quarter cage**), `"orthogonally off that edge"` (`4.3`), `"shares ... rank or file"` (`4.2`), `"along that line towards"` (`4.2`), `"closer to both ... rank and its file"` (`4.4`): Relied on as standard chessboard geometry without standalone definitions.
4. **`"other free corner"`** (`1.4`): `"other"` is undefined in isolation and refers to a corner distinct from the corner White's queen currently occupies (relying on `1.3` having been skipped because the queen is already in a corner).
5. **`"reachable"`** (`3.1`, `"the reachable queen cage lock square of that corner"`): Not defined in **Definitions**; means reachable by a legal queen move on the current turn.
6. **`"build a valid quarter cage"`** (`1.1`, Phase two exit state) and **`"keeping a valid quarter cage"`** (`2.1`, `2.2`, `3.4`): Transition verbs over the static definition of **Valid quarter cage**—creating a post-move board state that has a valid quarter cage (`"build"`), or transitioning from a pre-move valid quarter cage to a post-move valid quarter cage (`"keeping"`).

### Terms Defined in More Than One Way
1. **Support mating square**: Defined both geometrically (`"The square two diagonal steps from the quarter cage corner"`) and by explicit corner-by-corner lookup in the **Finishing squares and cages** table (`a8 -> c6`, `h8 -> f6`, `a1 -> c3`, `h1 -> f3`). The two definitions agree on all four corners.
2. **Mating square**: Defined both geometrically (`"The square diagonally next to the quarter cage corner"`) and by explicit enumeration in the same table (`a8 -> b7`, `h8 -> g7`, `a1 -> b2`, `h1 -> g2`). The two definitions agree on all four corners.

### Terms Used Differently From Their Definition
1. **Knight distance**: Defined strictly as a predicate on White's queen (`"Our queen is at knight distance from Black's king when a knight on our queen's square would attack Black's king"`). In Phase two's entry condition, `2.2`, `3.2`, `3.3`, and `3.4`, `"from Black's king"` is left implicit; in `2.1` and `3.4` (`"move the queen to a square at knight distance"`), the phrase is applied to candidate destination squares rather than the queen's current square. (By contrast, **Valid quarter cage** writes `"a knight's move from its corner"` rather than `"at knight distance from its corner"`.)
2. **Quarter cage** (`"rectangular blocks of board squares whose opposite corners are the queen's square and a board corner"`): When the queen lies on the same rank or file as the board corner (or in that corner), the two squares are collinear or identical rather than opposite corners of a two-dimensional rectangle. Because the definition simultaneously requires Black's king to occupy `"a square of the block that is not on the queen's rank or file"`, all collinear and coincident cases are excluded regardless of whether $1 \times k$ and $1 \times 1$ blocks count as rectangular blocks.
3. **`"corner"`**: Used unqualified for any board corner (`a1`, `h1`, `a8`, `h8`) in Phase zero, `1.2`–`1.4`, and `3.1`, and via `"its corner"` in **Valid quarter cage** for the specific `"quarter cage's corner"` defined in **Quarter cage**.

---

## 3. Inferences

1. **Chess legality of candidate moves (ordinary chess mechanics):** Every queen or king move considered under `0.1`–`4.4` must be a legal chess move in the current position (valid piece motion, unblocked ray, non-null displacement to a different square, not capturing our own king, and not moving White's king adjacent to Black's king). No unstated safety, anti-stalemate, or anti-repetition filter is added.
2. **Purely geometric evaluation of `"guarded by our king"` and `"attacked by Black's king"` (method choice grounded in explicit definitions):** Evaluated strictly as Chebyshev distance $1$ ($0 < \max(|\Delta f|, |\Delta r|) = 1$) from the respective king, without asking whether Black's king could *legally* step onto that square against check. Because only queen moves invoke these predicates, pre-move and post-move king coordinates are identical.
3. **Inclusive disjunction (`or`) in `1.1` and `2.2` (method choice / standard logic):** Both `"guarded by our king or ... not attacked by Black's king"` (`1.1`, `2.2`) and `"on a rank next to Black's king's rank or on a file next to Black's king's file"` (`2.2`) use inclusive `or`. In particular, a square diagonally adjacent to Black's king ($|\Delta f| = 1$ and $|\Delta r| = 1$) satisfies both clauses of `2.2`'s rank/file condition and is permitted whenever guarded by White's king.
4. **Pre-move vs post-move board evaluation of `"build"` and `"keeping ... with the same quarter cage corner"` (method choice):** For `1.1`, `"can build a valid quarter cage"` tests whether the board immediately after White's move has a valid quarter cage. For `2.1`, `2.2`, and `3.4`, `"keeping a valid quarter cage with the same quarter cage corner"` reads the unique valid quarter cage corner from the board immediately before White's move and checks that the board immediately after White's move has a valid quarter cage with that identical corner, rather than caching an earlier corner in `memory` (which would break after `3.2`/`3.3` invert the corner).
5. **Timing of continuation checks in `3.4` vs `1.2` and `2.2` (method choice following literal wording):** `3.4`'s `"Immediately after moving the queen, check whether there is a target cage"` is evaluated on the board immediately after White's queen move (before Black's reply) and encoded in `token`; `1.2`'s valid-quarter-cage check and `2.2`'s knight-distance check (`"After any Black reply/move..."`) are evaluated in `after_reply(board, token)` on the position after Black's reply.
6. **Two-mode control state in `memory` (method choice following `"How to follow the instructions"`):** `memory` distinguishes `('enter_phase', P)` (used at start of play with `P = 0` and on every `"proceed to phase P"`, checking phase $P$'s entry condition and cascading forward on failure) from `('resume_rule', 'P.r')` (used on every `"continue with P.r"`, bypassing phase $P$'s entry condition and testing rules from `P.r` onward).
7. **Non-instructional status of Notes, headings, `*` marks, and Exit states (method choice required by `instructions.md` and `prompt.md`):** None of these is used to filter candidates, cap `*`-marked rules at one move, or add extra phase-exit transitions.
8. **Handling zero-candidate conditional rules and missing referents (method choice for `selector-interface.md`):** Following `"check the rules in order and use the first one that supplies a candidate"`, if a rule's explicit `If` condition holds on an out-of-invariant board yet yields zero legal moves, evaluation records a note in `notes` and continues to the remaining rules of the phase; if the entire pass through the phase supplies no move, or if an unguarded referent (`"the same quarter cage corner"`, `"the valid quarter cage"`, `"other free corner"`, `"the target cage"`) fails to exist on the board, `decide` returns `{'gap': rule, 'reason': ...}` with no fallback move.

---

## 4. Findings

In accordance with `prompt.md`, no exhaustive search over all starting positions was executed in this stage, and no claim of universal instruction compliance or chess success across all starting positions is made here. Below are the findings from our rule-by-rule reading and local geometric analysis.

### Finding 4.1 — Phase Two Exit State vs Rule `2.2` Continuation When `2.2` Builds a Target Cage (Materially Different Reading / Rule–Exit-State Tension)

- **Selecting rule:** `2.2`
- **FEN:** `k7/8/8/8/8/3Q4/5K2/8 w - - 0 1`
- **Required method memory:** `('enter_phase', 0)` (`start_memory`) — skips Phase zero (`Kf2` does not guard `b7`), skips Phase one ($B(\text{d3}, \text{a8})$ is already a valid quarter cage), and enters Phase two (`d3` is neither a lock square of `a8` nor at knight distance from `a8`). Rule `2.1` supplies no move because the only knight-distance squares from `a8` (`b6` and `c7`) are a knight's move from `a8` and therefore cannot form a valid quarter cage.
- **Exact instruction quotations:**
  - General Exit-state rule:
    > "**Exit state** describes the position in which a phase is left: after Black's reply to the phase's last White move, or immediately after that White move if it gives checkmate. A phase that can end the game says so in its exit state. It adds no check for the player."
  - Phase two Exit state:
    > "**Exit state:** a valid quarter cage in which the queen is at knight distance after Black's move, or in which the queen's last move went to knight distance. Either 2.1 or 2.2 can already have built the target cage. In that case, skip phase three and proceed to phase four."
  - Rule `2.2`:
    > "- **2.2 Move to an adjacent rank or file.** Move the queen to a square on a rank next to Black's king's rank or on a file next to Black's king's file. The queen may move along such a rank or file if she is already on it. Choose a square guarded by our king or not attacked by Black's king, keeping a valid quarter cage with the same quarter cage corner. After any Black move, if the queen is at knight distance, proceed to phase three. Otherwise, continue with 2.1."
- **Concrete line and analysis:**
  1. In `k7/8/8/8/8/3Q4/5K2/8 w - - 0 1`, `2.2` permits `1. Qd3-d7` (`d3d7`), since `d7` lies on rank `7` (next to Black's king's rank `8`), is not attacked by `Ka8`, and keeps a valid quarter cage with corner `a8`. Moreover, `d7` is a queen cage lock square of `a8`, so `1. Qd7` immediately builds the target cage (`k7/3Q4/8/8/8/8/5K2/8 b - - 1 1`).
  2. Notice that `2.2`'s explicit continuation tests **only** `"if the queen is at knight distance, proceed to phase three. Otherwise, continue with 2.1"`—it does **not** test `"if there is a target cage"`. Meanwhile, Phase two's Exit state directs `"In that case, skip phase three and proceed to phase four"` despite the general rule that Exit state `"adds no check for the player"`.
  3. In actual chess play from `k7/3Q4/8/8/8/8/5K2/8 b - - 1 1`, Black's **unique** legal reply is `1... Ka8-b8` (`a7` and `b7` are attacked by `Qd7`), reaching `1k6/3Q4/8/8/8/8/5K2/8 w - - 2 2`. Because `b8` is at knight distance from `d7` (and symmetrically if `BK` had started on `c8` with `WK` guarding `d7`, `1. Qd7+` forces `1... Kc8-b8`), `2.2`'s `"if the queen is at knight distance"` holds after Black's forced reply, triggering `"proceed to phase three"`, where Phase three's entry condition (`"there is no target cage"`) fails and cascades to Phase four.
  4. **Competing readings and chosen implementation:** Reading A (implemented) follows `"It adds no check for the player"` and implements `2.2` literally (`after_reply` checks only knight distance). Reading B treats Phase two's Exit state as adding an explicit post-reply target-cage check. Both readings produce identical transitions on legal replies in KQK, while diverging if `after_reply` is invoked on a synthetic board containing a target cage without knight distance.

### Finding 4.2 — Unguarded Referents Relying on Phase/Transition Invariants (`1.4`, `2.1`, `2.2`, `3.4`, `3.5`, and Phase Four)

- **Selecting rules:** `1.4`, `2.1`, `2.2`, `3.4`, `3.5`, and `4.1`–`4.4`
- **Exact instruction quotations:**
  - `1.4`: `"Move the queen to any other free corner not attacked by Black's king"`
  - `2.1`, `2.2`, `3.4`: `"keeping a valid quarter cage with the same quarter cage corner"`
  - `3.5`: `"Move our king to any square outside the valid quarter cage"`
  - Phase four: `"**Enter this phase whenever you reach it.** ... Use the support mating square and mating square of the target cage."`
- **Concrete out-of-invariant examples and analysis:**
  - Every path starting from `start_memory` (`('enter_phase', 0)`) establishes a valid quarter cage before entering Phase two or three, and establishes a target cage before entering Phase four (`('enter_phase', 4)` or `('resume_rule', '4.1')`). However, Phase four's entry header is unconditional (`"Enter this phase whenever you reach it"`), and rules `2.1`, `2.2`, `3.4`, `3.5`, and `1.4` do not locally re-guard the existence of `"the same quarter cage corner"`, `"the valid quarter cage"`, or the queen's current corner (`"other"`).
  - For example, on `8/8/8/8/4k3/2K5/1Q6/8 w - - 0 1` (no valid quarter cage and no target cage), if `decide` were called directly with `memory = ('enter_phase', 4)` or `('resume_rule', '4.1')`, `"the target cage"` does not exist; if called with `memory = ('resume_rule', '2.1')`, `"the same quarter cage corner"` does not exist; if called at `1.4` with the queen not in a corner, `"any other free corner"` has no current corner to exclude.
  - **Implementation choice:** Per `prompt.md` and `selector-interface.md`, no fallback corner or cage is invented; if any of these unguarded referents is absent when the rule is evaluated, `decide` returns `{'gap': rule, 'reason': ...}`.

### Finding 4.3 — Multiplicity Claim (`*`) on `3.1` (and `4.3`) Rests on Reachability Invariants Rather Than Local Wording Alone

- **Selecting rules:** `3.1` (and `4.3`)
- **Exact instruction quotations:**
  - Move guarantee: `"An instruction marked (*) allows exactly one move when it applies."`
  - `3.1`: `"- **3.1 Corner finish.** * If Black's king is in a corner, move the queen to the reachable queen cage lock square of that corner - Then after any Black move, continue with 4.1."`
  - `3.1` Note: `"**Note:** In positions reached here, the queen can reach exactly one of the two queen cage lock squares, and this move creates the target cage."`
  - `4.3`: `"- **4.3 Walk around the queen.** * If our king is on the edge of the board and diagonally next to our queen, move our king one square orthogonally off that edge."`
- **Concrete lines and analysis:**
  - **Reachable play:** From `8/1k6/3Q4/2K5/8/8/8/8 w - - 0 1` with `memory = ('enter_phase', 0)`, Phases zero–two are skipped and Phase three is entered; `3.1`–`3.4` supply no move (`Kc5` occupies the only other knight-distance square keeping `a8`), `3.5` permits `1. Kc5-c4`, and after `1... Kb7-a8` (`k7/8/3Q4/8/2K5/8/8/8 w - - 2 2`, `memory = ('resume_rule', '3.1')`), `3.1` applies and uniquely selects `2. Qd6-d7` (`d6` cannot reach `b5`). As shown in Section 1, no position reachable from `start_memory` arrives at `3.1` with `WQ` on `d3` or `f5` (the only non-checking cage squares attacking both `d7` and `b5`).
  - **Local wording outside reachable states:** If `decide` is called directly with `memory = ('resume_rule', '3.1')` on `k7/8/8/8/8/3Q4/8/7K w - - 0 1` (`BK = a8, WQ = d3, WK = h1`), `3.1`'s wording permits **two** moves (`d3d7` and `d3b5`); on `k7/8/8/8/8/5K2/8/7Q w - - 0 1` with `memory = ('resume_rule', '3.1')`, `3.1` permits **zero** moves. Similarly, `4.3` supplies uniquely one move whenever `WQ` is on a lock square (`e8 -> e7` for `d7`), whereas on an artificial board with `WQ = g7` and `WK = h8` in a corner, `"off that edge"` would face two orthogonal edges.
  - **Implementation choice:** Following `prompt.md`, `selector.py` implements `3.1` and `4.3` literally from their wording and returns every legal move matching the wording without capping multiplicity at one.

### Finding 4.4 — Queen-Safety Clause Asymmetry in `1.2` vs `1.1` and `2.2` (Literal Reading Check)

- **Selecting rule:** `1.2`
- **FEN:** `3k4/8/3K4/8/8/8/3Q4/8 w - - 0 1` (`BK = d8`, `WK = d6`, `WQ = d2`), `memory = ('enter_phase', 0)`:
  - Phase zero is false (`Kd8` is not in a corner); Phase one is entered (`Qd2` shares `Kd8`'s file); `1.1` supplies zero moves (`Kd6` lies inside every non-rank-7 rectangle with `a8` or `h8`, and `Qd2` cannot reach rank `7`); `1.2` applies and selects legal queen moves from `d2` to any edge square not attacked by `Kd8` (`d2d1`, `d2c1`, `d2e1`, `d2a2`, `d2h2`, `d2a5`, `d2h6`).
- **Exact instruction quotations:**
  - `1.1`: `"If a queen move to a square guarded by our king or a square not attacked by Black's king can build a valid quarter cage, play it"`
  - `1.2`: `"If the queen is off the edge, move it to any edge square that Black's king does not attack, including a corner."`
- **Analysis:** Unlike `1.1` and `2.2`, rule `1.2` omits `"guarded by our king or"`, forbidding edge squares next to Black's king even if guarded by White's king. (In `1.3` and `1.4`, no board corner can ever be simultaneously next to both kings in a legal chess position because the three squares adjacent to a corner are all mutually adjacent.) This is implemented strictly as written, without importing `"guarded by our king"` into `1.2`.

### Finding 4.5 — Deep Red (Instruction / Continuation Mismatch) Audit and Prompt Probe Summary

1. **Audit of continuations vs game termination (`DEEP RED`):**
   - **Explicitly mating rules (`expect = 'mate'`):** `0.1` and `4.1` both say `"This is mate."` In every legal White-to-move position satisfying their preconditions, the move delivers checkmate (`4.1` relies on chess legality of the White-to-move position excluding `BK = c8` when `WQ = d7`, since `Qd7` already attacks `c8`).
   - **Explicitly dual-outcome rule (`expect = 'either'`):** `1.2` explicitly authorizes termination on checkmate (`"If this move gives checkmate, the game is over. After any Black reply, ..."`), matching Phase one's Exit state (`"a valid quarter cage, or checkmate by 1.2"`).
   - **Reply-requiring rules (`expect = 'reply'`):** `1.1`, `1.3`, `1.4`, `2.1`, `2.2`, `3.1`–`3.5`, and `4.2`–`4.4` all specify a continuation `"after any Black move"` / `"after Black's reply"`. In our geometric analysis of reachable positions:
     - Every valid quarter cage (`1.1`, `2.1`, `2.2`, `3.1`–`3.5`, `4.2`–`4.4`) isolates Black's king at Chebyshev distance $\ge 2$ from White's outside king and leaves at least one cage square off the queen's orthogonal and single diagonal rays, preventing both checkmate and stalemate.
     - Neither `1.3` nor `1.4` was found to produce checkmate or stalemate in any reachable position analyzed (back-rank corner mates with `Qa8#` require `BK` on `c8`–`h8` and `WK` on rank `6`, where `1.1` builds $B(\text{a7}, \text{h8})$ or $B(\text{b7}, \text{h8})$ first).
   - No `DEEP RED` continuation-mismatch counterexample was found during reading; `selector.py` will preserve literal `expect` values so the external checker tests this across the full state space.

2. **Explicit check of the four prompt probes:**
   - **Arrival on a target:**
     - `1.1` arriving directly on a target cage or knight distance cascades through `proceed to phase two` (whose entry condition checks both) to Phase three or Phase four.
     - `2.1` or `2.2` arriving on a target cage reaches `proceed to phase three` (for `2.2`, via Black's forced move to the knight-distance square inside the target cage) and skips Phase three via Phase three's entry condition.
     - `3.1` arriving on a lock square explicitly continues with `4.1`; `3.4` explicitly checks `"Immediately after moving the queen, check whether there is a target cage. If so, continue with 4.1 after Black's reply."`
     - `4.2` or `4.4` arriving on the support mating square continues with `4.1` after Black's reply, where `4.1` immediately mates.
   - **Already occupying a target:**
     - Already having a valid quarter cage skips Phase one (`"Enter if: there is no valid quarter cage"`).
     - Already having knight distance or a target cage skips Phase two (`"Enter if: there is no target cage and the queen is not at knight distance"`).
     - Already having a target cage skips Phase three (`"Enter if: there is no target cage"`).
     - Already standing on the edge skips `1.2`; already standing in a corner skips `1.3` to `1.4`; already standing on an adjacent rank/file in `2.2` is explicitly allowed (`"may move along such a rank or file if she is already on it"`); already standing at knight distance on Phase three entry is explicitly allowed in `3.2`/`3.3` and in `3.4` (`"(also if the queen is already at knight distance)"`); already occupying the support mating square on Phase four entry is caught immediately by `4.1`.
   - **Tied choices:**
     - Explicitly governed by `"If it supplies several candidates, any may be chosen."` Rules `1.1`–`1.4`, `2.1`–`2.2`, `3.4`–`3.5` commonly produce multiple tied moves; all are returned by `decide`.
   - **Goal reached by Black's reply:**
     - After `1.2`, if Black's reply creates a valid quarter cage (and possibly also knight distance), `1.2` explicitly checks `"proceed to phase two if there is a valid quarter cage"`, which in turn checks Phase two's entry condition and skips to Phase three if Black's reply also established knight distance.
     - After `2.2`, if Black's reply establishes knight distance, `2.2` explicitly checks `"if the queen is at knight distance, proceed to phase three"`.
     - Across any legal Black reply to a valid quarter cage, Black's king cannot cross the queen's rank or file or move White's pieces, so Black's reply alone can never create or destroy a target cage.

---

## 5. Main Wording Points

1. **Phase two Exit state vs Rule `2.2`'s post-reply condition (uncertainty actually resolved during reading)**
   - **Quoted phrases:**
     - `"**Exit state** ... It adds no check for the player."`
     - Phase two Exit state: `"Either 2.1 or 2.2 can already have built the target cage. In that case, skip phase three and proceed to phase four."`
     - Rule `2.2`: `"After any Black move, if the queen is at knight distance, proceed to phase three. Otherwise, continue with 2.1."`
   - **Chosen reading:** Treat Phase two's Exit state strictly as non-instructional description (`"It adds no check for the player"`), implementing `2.2`'s post-reply transition solely by testing whether the queen is at knight distance after Black's move (and relying on `"proceed to phase three"` plus Phase three's entry condition `"there is no target cage"` to skip Phase three when a target cage is present).
   - **Practical consequence of another reading:** Adding an explicit `if is_target_cage(board)` branch inside `after_reply` for `2.2` would override the rule's stated condition using Exit-state text. On legal KQK play the two readings coincide—whenever `2.2` moves the queen onto a lock square (`d7`/`b5` etc.), Black's only legal reply inside the cage lands at knight distance from that lock square—whereas on synthetic post-reply states passed to `after_reply`, the alternative reading would jump to Phase four instead of resuming `2.1`.

2. **`"keeping a valid quarter cage with the same quarter cage corner"` in `2.1`, `2.2`, and `3.4` (uncertainty actually resolved for memory representation)**
   - **Quoted phrases:**
     - `"keeping a valid quarter cage with the same quarter cage corner"` (`2.1`, `2.2`, `3.4`)
     - `"move the queen along its file to knight distance from Black's king - Then after any Black move, continue with 3.1"` (`3.2`, and analogously `3.3`)
   - **Chosen reading:** `"the same quarter cage corner"` means the post-move valid quarter cage has the same board corner as the unique valid quarter cage present on the board immediately before White's move, rather than comparing against a corner stored in `memory` when Phase one exited.
   - **Practical consequence of another reading:** Because rules `3.2` and `3.3` invert the cage across Black's king to an adjacent board corner (`a8 <-> a1` or `h8 <-> h1`) without mentioning a corner update, storing a latched Phase-one corner in `memory` and requiring `3.4` to match that initial corner would cause `3.4` to reject every post-inversion follow move (falling through to `3.5` king moves instead of following the king). Reading the pre-move cage corner from the board makes `3.4` work seamlessly both before and after edge inversions.

3. **Interaction between `"use the first one that supplies a candidate"` and `"When you reach a rule whose condition holds, it supplies at least one move"` (listed for completeness; clear in reachable play)**
   - **Quoted phrases:**
     - `"From there, check the rules in order and use the first one that supplies a candidate."`
     - `"When you reach a rule whose condition holds, it supplies at least one move. An instruction marked (*) allows exactly one move when it applies. These guarantees add no check for the player."`
   - **Chosen reading:** In reachable play these two statements are consistent because every reached rule whose `If` condition holds supplies at least one legal candidate. In code, dispatch scans applicable rules in order and selects the first rule supplying at least one legal move; if an `If`-guarded rule's condition holds on an artificial out-of-invariant call to `decide` yet supplies zero legal moves, `decide` records a diagnostic in `notes` and continues scanning the remaining rules of the phase (returning `{'gap': ...}` if no rule in the phase supplies a move).
   - **Practical consequence of another reading:** Treating `"When you reach a rule whose condition holds, it supplies at least one move"` as a command to abort immediately with `{'gap': rule, ...}` on an empty `If`-branch would prevent subsequent fallback rules in that phase from being checked on synthetic unit-test positions, though on positions reachable from `start_memory` where the move guarantee holds both readings behave identically.

---

## 6. Selector Usage Command

Only one reading (`selector.py`, implementing the literal reading documented above) was saved. To print the permitted moves for a single position and memory state:

```bash
python3 -c "import chess, selector; b = chess.Board('k7/8/8/8/8/3Q4/5K2/8 w - - 0 1'); m = selector.start_memory(b); print(selector.decide(b, m))"
```

Or using the command-line entry point in `selector.py`:

```bash
python3 /work/selector.py "k7/8/8/8/8/3Q4/5K2/8 w - - 0 1" "('enter_phase', 0)"
```
