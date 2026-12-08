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


---

## 2. Terms

Every term below is either undefined in `instructions.md`, defined implicitly/ambiguously, or used in a way that differs from or extends its definition:

1. **"the first phase" (vs. "Phase zero" and "Phase one")**
   - *Where used:* Line 88 ("Start with the first phase.") vs. line 86 ("**1.1** is the first rule of phase one. **0.1** is the rule of phase zero.") and line 121 ("### Phase zero: corner mate").
   - *Issue:* "Phase zero" is the first phase in document order, whereas "Phase one" literally carries the ordinal name "one". Read in context with line 88 ("Start with the first phase. Enter it only if its entry condition holds; otherwise proceed to the next phase"), "the first phase" means the first phase in the document sequence (Phase zero), not Phase one.

2. **"the valid quarter cage" / "the same quarter cage corner" / "its quarter cage corner" / "the target cage"**
   - *Where used:*
     - Definitions (lines 32–39, 68–69) define *a* quarter cage, *a* valid quarter cage, and *a* target cage with respect to any of the four board corners (`a8, h8, a1, h1`).
     - Rules `2.1`, `2.2`, `3.4` refer to "keeping a valid quarter cage with the same quarter cage corner".
     - Rules `3.5` and `4.1` refer to "outside the valid quarter cage" / "would enter the valid quarter cage".
     - Phase three exit state and Phase four entry condition / preamble refer to "the target cage".
   - *Issue:* The definitions do not state or prove that at most one board corner can form a quarter cage (or valid quarter cage, or target cage) in a given position, yet the rules use singular definite articles ("the valid quarter cage", "the target cage"). Geometrically, because a quarter cage requires Black's king to lie in the rectangle between the queen and the corner without standing on the queen's rank or file, the queen's rank and file partition the rest of the board into four disjoint quadrants (NW containing only `a8`, NE containing only `h8`, SW containing only `a1`, SE containing only `h1`). Since Black's king occupies a single square, at most one corner can form a quarter cage at any instant. However, if *no* valid quarter cage (or *no* target cage) exists when a rule presupposing one is reached via direct rule referral (`continue with ...`), the definite reference fails (see Findings).

3. **"move the queen to a square ... (also if the queen is already at knight distance)" / Moving to a target already occupied**
   - *Where used:*
     - Rule `3.4`: "If you can move the queen to a square at knight distance, keeping a valid quarter cage with the same quarter cage corner, play it (also if the queen is already at knight distance)".
     - Rule `1.3`: "Move the queen to any free corner not attacked by Black's king" (reached when `1.2` does not apply, including when the queen is *already* in a corner).
     - Rule `2.2`: "Move the queen to a rank or file next to that of Black's king..." (when the queen may already lie on a rank or file next to Black's king's).
     - Rule `3.1`: "If Black's king is in a corner, move the queen to a queen cage lock square of that corner" (what if the queen is already on a queen cage lock square of that corner?).
   - *Issue:* Only `3.4` explicitly adds the parenthetical "(also if the queen is already at knight distance)" and `1.2` explicitly guards against already satisfying its goal ("If the queen is neither in a corner nor on a king-free edge line..."). Under standard chess mechanics, a move must change the queen's square (`from_square != to_square`), so moving "to a free corner" (`1.3`), "to a rank or file next to that of Black's king" (`2.2`), or "to a queen cage lock square" (`3.1`) means moving to a *different* square that satisfies the target description.

4. **"step along that line towards it" / "step diagonally towards the support mating square" / "take a straight step towards the support mating square along a rank or file"**
   - *Where used:* Rule `4.1` (lines 196–201).
   - *Issue:* "Towards" and "diagonally towards" / "straight step towards ... along a rank or file" are not formally defined in the `Definitions` section. In ordinary chessboard geometry, if the king is at $(f_K, r_K)$ and the support mating square is at $(f_S, r_S)$:
     - When $f_K = f_S$ or $r_K = r_S$ (sharing rank or file), "step along that line towards it" means the unique 1-square step $(f_K + \text{sgn}(f_S - f_K), r_K + \text{sgn}(r_S - r_K))$ that strictly reduces the distance along that shared line.
     - When $f_K \neq f_S$ and $r_K \neq r_S$, "step diagonally towards the support mating square" means the unique 1-square diagonal step $(f_K + \text{sgn}(f_S - f_K), r_K + \text{sgn}(r_S - r_K))$ that reduces both rank distance and file distance by 1.
     - "take a straight step towards the support mating square along a rank or file" means either of the two orthogonal 1-square steps $(f_K + \text{sgn}(f_S - f_K), r_K)$ (along the king's rank, reducing file distance to $S$) or $(f_K, r_K + \text{sgn}(r_S - r_K))$ (along the king's file, reducing rank distance to $S$).

5. **"enter the valid quarter cage" vs. "outside the valid quarter cage" / "outside the whole block"**
   - *Where used:* Definition of Quarter cage (line 35: "our king is outside the whole block"), Rule `3.5` (line 183: "Move our king to any square outside the valid quarter cage"), Rule `4.1` (lines 198–200: "If that step would enter the valid quarter cage, take a straight step ... staying outside the valid quarter cage").
   - *Issue:* "The valid quarter cage" denotes the rectangular block of squares whose opposite corners are the queen's square and the quarter cage's corner, including both boundary ranks and files. Since our king is currently outside that block (by definition of valid quarter cage), a king move "enters" the valid quarter cage if and only if its destination square belongs to that rectangular block (including its boundary), and stays "outside" if and only if its destination square does not belong to that rectangular block.

6. **"edge rank" and "edge file"**
   - *Where used:* Rule `3.2` ("If the queen stands on an edge rank") and Rule `3.3` ("If the queen stands on an edge file").
   - *Issue:* The `Definitions` section defines **King-free edge line** ("One of the four outer lines - rank 1, rank 8, the a-file or the h-file - with neither king standing on it"), but does not separately define "edge rank" or "edge file". From the definition of king-free edge line, the two outer ranks (rank 1 and rank 8) are the edge ranks, and the two outer files (the a-file and the h-file) are the edge files.

7. **"Rule whose condition holds"**
   - *Where used:* Line 105 ("The instructions guarantee that a rule whose condition holds supplies at least one move.").
   - *Issue:* Some rules have an explicit `If ...` clause stating a precondition on the current position (`1.2`, `3.1`, `3.2`, `3.3`, `4.1`), some combine an `If you can move ...` capability clause with the action (`1.1`, `2.1`, `3.4`), and some have no `If` clause at all (`0.1`, `1.3`, `2.2`, `3.5`, `4.2`). Thus "a rule whose condition holds" is clear for state-conditioned rules (`1.2`, `3.1`, `3.2`, `3.3`, `4.1`) and unconditional fallback rules (`0.1`, `1.3`, `2.2`, `3.5`, `4.2`), whereas for capability-conditioned rules (`1.1`, `2.1`, `3.4`) the condition *is* the existence of such a move.

---

## 3. Inferences

The implementation in `/work/selector.py` relies on the following inferences beyond explicit definitions in `instructions.md`:

1. **Chess legality of all candidate moves (Ordinary chess mechanics):**
   - *Inference:* Every phrase "move the queen to...", "If a queen move to...", "Move our king to..." is restricted to moves that are legal under the laws of chess (a piece cannot move through another piece, cannot land on a friendly piece, must move by at least one square, and the king cannot move into check).
   - *Classification:* Ordinary chess mechanics (explicitly permitted by `prompt.md`: "General chess libraries may supply chess legality and terminal position detection").

2. **Phase order starts at Phase zero (`0 -> 1 -> 2 -> 3 -> 4`) (Method reading):**
   - *Inference:* "Start with the first phase" (line 88) starts at `Phase zero: corner mate` and proceeds in document order `0, 1, 2, 3, 4`.
   - *Classification:* Method reading (supported by document order and line 86).

3. **Deferral of post-Black-move conditional continuations in `1.2` and `2.2` (Method reading):**
   - *Inference:* In `1.2` ("Then after Black's move, if there is a valid quarter cage, proceed to phase two. Otherwise, continue with 1.1") and `2.2` ("Then after any Black move, if the queen is at knight distance, proceed to phase three. Otherwise, continue with 2.1"), the `if` condition is evaluated *after* Black makes a reply move, whereas in `3.4` ("Then if after White's move there is a target cage, after any Black move, continue with 4.1. Otherwise, after any Black move, continue with 3.1"), the `if` condition is evaluated immediately *after White's move* (before Black's reply).
   - *Classification:* Direct literal reading of the word order in `1.2`, `2.2`, and `3.4`.

4. **Rule referral skips phase entry condition check (Method reading):**
   - *Inference:* When a rule continuation says `continue with 1.1`, `continue with 2.1`, `continue with 3.1`, or `continue with 4.1`, the next White turn starts checking directly at that rule *without* evaluating the enclosing phase's `Enter if:` condition, in contrast to `proceed to phase two` / `proceed to phase three`, which *do* evaluate the target phase's `Enter if:` condition and cascade forward if it does not hold.
   - *Classification:* Explicitly stated in lines 89–91 and 96–100.

5. **Preserving "the same quarter cage corner" in `2.1`, `2.2`, and `3.4` (Method reading):**
   - *Inference:* In `2.1`, `2.2`, and `3.4`, "keeping a valid quarter cage with the same quarter cage corner" means that for the corner $c$ of the valid quarter cage present before White's move, the position immediately after White's move still has a valid quarter cage with corner $c$. If no valid quarter cage is present before White's move when `2.1`, `2.2`, or `3.4` is evaluated, `/work/selector.py` does **not** invent a fallback; it raises an `InstructionGapError` naming the rule.
   - *Classification:* Method reading / strict no-fallback enforcement.

6. **Straight step towards the support mating square in `4.1` (Method reading):**
   - *Inference:* When $f_K \neq f_S$ and $r_K \neq r_S$ and the diagonal step $(f_K + \text{sgn}(f_S - f_K), r_K + \text{sgn}(r_S - r_K))$ lies inside the valid quarter cage rectangle, "take a straight step towards the support mating square along a rank or file, staying outside the valid quarter cage" allows any legal 1-square king move among the two orthogonal steps towards $S$ — $(f_K + \text{sgn}(f_S - f_K), r_K)$ and $(f_K, r_K + \text{sgn}(r_S - r_K))$ — that lies outside the valid quarter cage rectangle.
   - *Classification:* Ordinary chessboard geometry applied to "straight step towards ... along a rank or file".
