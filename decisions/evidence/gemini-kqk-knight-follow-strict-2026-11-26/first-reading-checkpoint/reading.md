# Independent First Reading of `instructions.md` (`KQK knight follow`)

## 1. Rule Account

### General Selection and Continuation Mechanics
- **Phase entry and forward progression:**
  > "Start with the first phase. Enter it only if its entry condition holds; otherwise proceed to the next phase. Whenever you proceed to a phase, including when a rule tells you to do so, check its entry condition. If it does not hold, proceed to the next phase and apply the same check."
  > "**Note:** Phases go forward only. Once you leave or skip a phase, the instructions never lead you back to it."
- **Rule referral (resuming at a rule without rechecking phase entry):**
  > "When an instruction refers you to a rule, resume checking at the rule you are referred to, without rechecking the phase's entry condition. This applies both within the current phase and when a rule in the current phase refers you to a rule in a later phase. From there, check the rules in order and use the first one that supplies a candidate."
- **Rule order and tie handling:**
  > "On entering a phase, check its rules in order and use the first one that supplies a candidate. If it supplies several candidates, any may be chosen."
- **Single-move mark (`*`):**
  > "An instruction marked (*) allows exactly one move when it applies. This applies to positions reached by following the method and adds no check for the player."
  *(Per `prompt.md`, this mark is treated as a testable claim rather than a filter restricting candidate generation.)*
- **Exit state:**
  > "**Exit state** describes the position in which a phase is left: after Black's reply to the phase's last White move, or immediately after that White move if it delivers the phase's prescribed checkmate. A phase that can end the game says so in its exit state. It adds no check for the player."

---

### Phase zero: corner mate
- **Phase entry condition:**
  > "**Enter if:** Black's king is in a corner, our king guards the square diagonally next to that corner, and the queen can move to that square."
- **Memory read or set on phase entry:** None (evaluates only the current board position).
- **Stated phase exit state:**
  > "**Exit state:** checkmate."

#### Rule `0.1 Corner mate.`
- **Single-move vs. choice mark:** Marked `*` (claims to allow exactly one move when it applies).
- **Condition:** Implicit from Phase zero entry (Black's king is in a corner and the queen can move to the square diagonally next to that corner).
  > "- **0.1 Corner mate.** * Move the queen to the square diagonally next to the corner of Black's king. This is mate."
- **Candidate set & tie handling:** Every legal queen move to the unique square diagonally adjacent to Black's king's corner (`b7` for `a8`, `g7` for `h8`, `b2` for `a1`, `g2` for `h1`). Since a corner has only one diagonally adjacent square, there is at most one such move (no ties possible).
- **Memory read or set:** Reads no memory; sets terminal termination ("This is mate.").
- **Result / continuation:**
  > "This is mate." (Immediate checkmate; game ends).

---

### Phase one: build a valid quarter cage
- **Phase entry condition:**
  > "**Enter if:** there is no valid quarter cage."
- **Memory read or set on phase entry:** None (evaluates current board position; reached when Phase zero entry condition does not hold and there is no valid quarter cage).
- **Stated phase exit state:**
  > "**Exit state:** a valid quarter cage."

#### Rule `1.1 Build a valid quarter cage.`
- **Single-move vs. choice mark:** Unmarked (allows a choice among tied candidates).
- **Condition & candidate set:**
  > "- **1.1 Build a valid quarter cage.** If a queen move to a square guarded by our king or a square not attacked by Black's king can build a valid quarter cage, play it - Then after any Black move, proceed to phase two."
  - Candidates: All legal queen moves to a destination square $s$ such that:
    1. $s$ is guarded by our king (adjacent, including diagonally, to White's king) **or** $s$ is not attacked by Black's king (not adjacent, including diagonally, to Black's king); and
    2. in the resulting position after the queen move to $s$, there is at least one valid quarter cage (a corner $c$ such that in the rectangle between $s$ and $c$ inclusive, Black's king is inside and not on the queen's rank or file, White's king is strictly outside the rectangle, and $s$ is neither diagonally adjacent to $c$ nor a knight's move from $c$).
  - Ties: Any candidate move satisfying the condition may be chosen ("If it supplies several candidates, any may be chosen").
- **Memory read or set:** Reads no memory beyond being at rule `1.1`. Sets continuation after Black's reply to: proceed to Phase two (which checks Phase two's entry condition, and if false, cascades to subsequent phases).
- **Result / continuation:**
  > "Then after any Black move, proceed to phase two."

#### Rule `1.2 Reach a king-free edge line.`
- **Single-move vs. choice mark:** Unmarked (allows a choice among tied candidates).
- **Condition & candidate set:**
  > "- **1.2 Reach a king-free edge line.** If the queen is neither in a corner nor on a king-free edge line, move it to any king-free edge line, to a square not attacked by Black's king, including a corner - Then after Black's move, if there is a valid quarter cage, proceed to phase two. Otherwise, continue with 1.1."
  - Checked only if `1.1` supplies no candidate.
  - Condition: In the current position (before White's move), the queen is not on a corner square (`a1, a8, h1, h8`) **and** the queen is not currently standing on any king-free edge line (where a king-free edge line is rank 1, rank 8, a-file, or h-file with neither White's king nor Black's king standing on that line).
  - Candidates: All legal queen moves to any square $s$ (including a corner square) that lies on a king-free edge line and is not attacked by Black's king.
  - Ties: Any such legal move may be chosen.
- **Memory read or set:** Sets continuation after Black's move: check whether a valid quarter cage exists; if yes, proceed to Phase two; otherwise resume at `1.1`.
- **Result / continuation:**
  > "Then after Black's move, if there is a valid quarter cage, proceed to phase two. Otherwise, continue with 1.1."

#### Rule `1.3 Reach a corner.`
- **Single-move vs. choice mark:** Unmarked (allows a choice among tied candidates).
- **Condition & candidate set:**
  > "- **1.3 Reach a corner.** Move the queen to any free corner not attacked by Black's king - Then after any Black move, continue with 1.1."
  - Checked only if `1.1` and `1.2` supply no candidate.
  - Candidates: All legal queen moves to an unoccupied corner square (`a1, a8, h1, h8`) that is not attacked by Black's king.
  - Ties: Any such move may be chosen.
- **Memory read or set:** Sets continuation after Black's move to resume checking at `1.1` (without rechecking Phase one's entry condition).
- **Result / continuation:**
  > "Then after any Black move, continue with 1.1."

---

### Phase two: establish knight distance
- **Phase entry condition:**
  > "**Enter if:** there is a valid quarter cage, there is no target cage, and the queen is not at knight distance."
- **Memory read or set on phase entry:** Evaluates current board position; also relies on which corner is "the" valid quarter cage's corner when preserving "the same quarter cage corner" in `2.1` and `2.2` (see Terms and Findings regarding multiple simultaneous valid quarter cages).
- **Stated phase exit state:**
  > "**Exit state:** a valid quarter cage in which the queen is at knight distance after Black's move, or in which the queen's last move went to knight distance."

#### Rule `2.1 Move to knight distance.`
- **Single-move vs. choice mark:** Unmarked (allows a choice among tied candidates).
- **Condition & candidate set:**
  > "- **2.1 Move to knight distance.** If you can move the queen to a square at knight distance, keeping a valid quarter cage with the same quarter cage corner, play it - Then after any Black move, proceed to phase three."
  - Candidates: All legal queen moves to a square $s$ at knight distance from Black's king such that, after the move, the quarter cage with the same corner $c$ as a currently present valid quarter cage remains a valid quarter cage. (Note: a queen move to knight distance from Black's king cannot give check, nor is $s$ attacked by Black's king).
  - Ties: Any such move may be chosen.
- **Memory read or set:** Reads current valid quarter cage corner(s); sets continuation after Black's move to: proceed to Phase three (checking Phase three's entry condition).
- **Result / continuation:**
  > "Then after any Black move, proceed to phase three."

#### Rule `2.2 Move to an adjacent rank or file.`
- **Single-move vs. choice mark:** Unmarked (allows a choice among tied candidates).
- **Condition & candidate set:**
  > "- **2.2 Move to an adjacent rank or file.** Move the queen to a rank or file next to that of Black's king, to a square guarded by our king or a square not attacked by Black's king, keeping a valid quarter cage with the same quarter cage corner - Then after any Black move, if the queen is at knight distance, proceed to phase three. Otherwise, continue with 2.1."
  - Checked only if `2.1` supplies no candidate.
  - Candidates: All legal queen moves to a square $s$ such that:
    1. $\text{rank}(s)$ is adjacent to Black's king's rank ($|\text{rank}(s) - \text{rank}(K_B)| = 1$) **or** $\text{file}(s)$ is adjacent to Black's king's file ($|\text{file}(s) - \text{file}(K_B)| = 1$);
    2. $s$ is guarded by our king **or** $s$ is not attacked by Black's king; and
    3. the move keeps a valid quarter cage with the same quarter cage corner $c$.
  - Ties: Any such move may be chosen.
- **Memory read or set:** Reads current valid quarter cage corner(s); sets post-Black-move continuation: if queen is at knight distance after Black's move, proceed to Phase three; otherwise resume at `2.1`.
- **Result / continuation:**
  > "Then after any Black move, if the queen is at knight distance, proceed to phase three. Otherwise, continue with 2.1."

---

### Phase three: follow at knight distance until the target cage is reached
- **Phase entry condition:**
  > "**Enter if:** there is no target cage."
- **Memory read or set on phase entry:** Evaluates whether a target cage exists. Within rules `3.4` and `3.5`, refers to "the valid quarter cage" / "the same quarter cage corner".
- **Stated phase exit state:**
  > "**Exit state:** the target cage."

#### Rule `3.1 Corner finish.`
- **Single-move vs. choice mark:** Marked `*` (claims to allow exactly one move when it applies).
- **Condition & candidate set:**
  > "- **3.1 Corner finish.** * If Black's king is in a corner, move the queen to a queen cage lock square of that corner - Then after any Black move, continue with 4.1."
  > "**Note:** In positions reached here, the queen can reach exactly one of the two queen cage lock squares, and this move creates the target cage."
  - Condition: Black's king is currently on one of the four corners (`a8, h8, a1, h1`).
  - Candidates: All legal queen moves to either of the two queen cage lock squares of that corner (from the table: `a8 -> d7, b5`; `h8 -> e7, g5`; `a1 -> d2, b4`; `h1 -> e2, g4`).
  - Ties: Marked `*`, claiming only one move is available; literal wording says "move the queen to a queen cage lock square of that corner", so every legal queen move to a lock square of that corner is returned (and tested against the `*` claim).
- **Memory read or set:** Sets continuation after Black's move to resume directly at rule `4.1` (without rechecking Phase four's entry condition, per line 96).
- **Result / continuation:**
  > "Then after any Black move, continue with 4.1."

#### Rule `3.2 Invert from edge rank.`
- **Single-move vs. choice mark:** Marked `*` (claims to allow exactly one move when it applies).
- **Condition & candidate set:**
  > "- **3.2 Invert from edge rank.** * If the queen stands on an edge rank and the queen is at knight distance, move the queen along its file to knight distance from Black's king - Then after any Black move, continue with 3.1."
  - Checked only if `3.1` supplies no candidate.
  - Condition: The queen stands on rank 1 or rank 8 ("an edge rank") **and** the queen is currently at knight distance from Black's king.
  - Candidates: All legal queen moves along the queen's current file (`file(s) == file(Q)`) to a square $s \neq Q$ that is at knight distance from Black's king.
  - Ties: Marked `*`; returned literally.
- **Memory read or set:** Sets continuation after Black's move to resume at `3.1`.
- **Result / continuation:**
  > "Then after any Black move, continue with 3.1."

#### Rule `3.3 Invert from edge file.`
- **Single-move vs. choice mark:** Marked `*` (claims to allow exactly one move when it applies).
- **Condition & candidate set:**
  > "- **3.3 Invert from edge file.** * If the queen stands on an edge file and the queen is at knight distance, move the queen along its rank to knight distance from Black's king - Then after any Black move, continue with 3.1."
  - Checked only if `3.1` and `3.2` supply no candidate.
  - Condition: The queen stands on the a-file or h-file ("an edge file") **and** the queen is currently at knight distance from Black's king.
  - Candidates: All legal queen moves along the queen's current rank (`rank(s) == rank(Q)`) to a square $s \neq Q$ that is at knight distance from Black's king.
  - Ties: Marked `*`; returned literally.
- **Memory read or set:** Sets continuation after Black's move to resume at `3.1`.
- **Result / continuation:**
  > "Then after any Black move, continue with 3.1."

#### Rule `3.4 Follow.`
- **Single-move vs. choice mark:** Unmarked (allows a choice among tied candidates).
- **Condition & candidate set:**
  > "- **3.4 Follow.** If you can move the queen to a square at knight distance, keeping a valid quarter cage with the same quarter cage corner, play it (also if the queen is already at knight distance) - Then if after White's move there is a target cage, after any Black move, continue with 4.1. Otherwise, after any Black move, continue with 3.1."
  - Checked only if `3.1`, `3.2`, and `3.3` supply no candidate.
  - Candidates: All legal queen moves to a square $s$ at knight distance from Black's king that keep a valid quarter cage with the same quarter cage corner $c$ as a currently valid quarter cage.
  - Ties: Any such move may be chosen.
- **Memory read or set:** Checks whether after White's move there is a target cage; if so, sets continuation after Black's move to `4.1`; otherwise sets continuation after Black's move to `3.1`.
- **Result / continuation:**
  > "Then if after White's move there is a target cage, after any Black move, continue with 4.1. Otherwise, after any Black move, continue with 3.1."

#### Rule `3.5 King waiting move.`
- **Single-move vs. choice mark:** Unmarked (allows a choice among tied candidates).
- **Condition & candidate set:**
  > "- **3.5 King waiting move.** Move our king to any square outside the valid quarter cage - Then after any Black move, continue with 3.1."
  - Checked only if `3.1` through `3.4` supply no candidate.
  - Candidates: All legal White king moves to any destination square $s$ that lies outside the current valid quarter cage rectangle.
  - Ties: Any such legal king move may be chosen.
- **Memory read or set:** Reads the current valid quarter cage; sets continuation after Black's move to resume at `3.1`.
- **Result / continuation:**
  > "Then after any Black move, continue with 3.1."

---

### Phase four: mate
- **Phase entry condition:**
  > "**Enter if:** the target cage is present."
- **Phase-level directive:**
  > "Use the support mating square and mating square of the target cage."
- **Memory read or set on phase entry / rule `4.1` entry:** Identifies the target cage (and its associated corner, support mating square, and mating square from the table).
- **Stated phase exit state:**
  > "**Exit state:** checkmate."

#### Rule `4.1 Reach the support mating square.`
- **Single-move vs. choice mark:** Marked `*` (claims to allow exactly one move when it applies).
- **Condition & candidate set:**
  > "- **4.1 Reach the support mating square.** * If our king is not on the support mating square, move it one square.
  >   - If our king shares the support mating square's rank or file, step along that line towards it.
  >   - Otherwise, step diagonally towards the support mating square. If that step would enter the valid quarter cage, take a straight step towards the support mating square along a rank or file, staying outside the valid quarter cage.
  >   Then after any Black move, continue with 4.1."
  - Condition: White's king is not currently on the target cage's support mating square (`c6` for `a8`, `f6` for `h8`, `c3` for `a1`, `f3` for `h1`).
  - Candidates:
    1. If $\text{rank}(K_W) = \text{rank}(S)$ or $\text{file}(K_W) = \text{file}(S)$ (where $S$ is the support mating square): the unique 1-square king step along that shared rank or file that reduces the distance to $S$ (if legal).
    2. Otherwise ($\text{rank}(K_W) \neq \text{rank}(S)$ and $\text{file}(K_W) \neq \text{file}(S)$): consider the unique 1-square diagonal step $(r_K + \text{sgn}(r_S - r_K), f_K + \text{sgn}(f_S - f_K))$ towards $S$.
       - If that diagonal destination square is **not** inside the valid quarter cage rectangle, the candidate is that diagonal king step (if legal).
       - If that diagonal destination square **would enter** the valid quarter cage rectangle, take a straight step towards $S$ along a rank or file, i.e., $(r_K + \text{sgn}(r_S - r_K), f_K)$ or $(r_K, f_K + \text{sgn}(f_S - f_K))$, that stays outside the valid quarter cage rectangle (and is legal).
  - Ties: Marked `*`, claiming at most one move is allowed; if both straight steps were outside the cage or if the move is illegal/blocked, we test whether 0, 1, or 2 moves are generated.
- **Memory read or set:** Reads the target cage (corner, support mating square, valid quarter cage rectangle); sets continuation after Black's move to resume at `4.1`.
- **Result / continuation:**
  > "Then after any Black move, continue with 4.1."

#### Rule `4.2 Mate.`
- **Single-move vs. choice mark:** Marked `*` (claims to allow exactly one move when it applies).
- **Condition & candidate set:**
  > "- **4.2 Mate.** * Move the queen to the mating square. This is mate."
  - Checked only if `4.1` does not apply (i.e., our king is already on the support mating square).
  - Candidates: The legal queen move to the target cage's mating square (`b7` for `a8`, `g7` for `h8`, `b2` for `a1`, `g2` for `h1`).
  - Ties: Unique target square (`*`).
- **Memory read or set:** Reads the target cage's mating square; terminates the game ("This is mate.").
- **Result / continuation:**
  > "This is mate."
