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


---

## 4. Findings

In accordance with `prompt.md`, this section records every missing instruction, undefined lookup, materially different reading, unsupported playing assumption, single-move (`*`) claim issue, and continuation/exit-state discrepancy uncovered during the independent reading and local verification. We strictly separate:
- **(A) Concrete in-domain method findings** on valid starting positions (`board.is_valid() == True`, White to move, Black not already in check) and strictly legal play (`move in board.legal_moves` verified at every ply); and
- **(B) Out-of-reach / sub-state rule-wording audits** (where a rule's literal wording is tested in isolation or via direct `continue with ...` state entry on a valid board position that is not reached from Move 1).

### A. Concrete In-Domain Method Findings (Verified from Legal Starting Positions with Strictly Legal Moves)

#### Finding A1: Phase 2 entered with Black's king in a corner makes Rule `2.1` (`Move to knight distance`) geometrically impossible, and allows Phase 2 (`2.2` or `2.1`) to create the Target Cage directly and skip Phase 3 altogether
- **Starting FEN:** `1k6/8/8/1K6/4Q3/8/8/8 w - - 0 1` (`board.is_valid() == True`; White to move; Black king on `b8` not in check).
- **Required method memory at start:** `proceed_to_phase(0)` (initial game start).
- **Selecting rules & exact instruction quotations:**
  - **Rule `1.1`:**
    > "- **1.1 Build a valid quarter cage.** If a queen move to a square guarded by our king or a square not attacked by Black's king can build a valid quarter cage, play it - Then after any Black move, proceed to phase two."
  - **Phase two entry, exit state, and Rules `2.1` / `2.2`:**
    > "**Enter if:** there is a valid quarter cage, there is no target cage, and the queen is not at knight distance.
    > **Exit state:** a valid quarter cage in which the queen is at knight distance after Black's move, or in which the queen's last move went to knight distance.
    > - **2.1 Move to knight distance.** If you can move the queen to a square at knight distance, keeping a valid quarter cage with the same quarter cage corner, play it - Then after any Black move, proceed to phase three.
    > - **2.2 Move to an adjacent rank or file.** Move the queen to a rank or file next to that of Black's king, to a square guarded by our king or a square not attacked by Black's king, keeping a valid quarter cage with the same quarter cage corner - Then after any Black move, if the queen is at knight distance, proceed to phase three. Otherwise, continue with 2.1."
  - **Phase three entry and exit state:**
    > "### Phase three: follow at knight distance until the target cage is reached
    > **Enter if:** there is no target cage.
    > **Exit state:** the target cage."
- **Concrete verified line (`move in board.legal_moves` at every ply):**
  1. **Move 1 (White):** At `1k6/8/8/1K6/4Q3/8/8/8 w - - 0 1`, Phase 0 is false; Phase 1 enters (`no valid quarter cage`, as `Kb5` lies inside `a4..e8`). Rule `1.1` supplies `['e4h7', 'e4e7', 'e4g6', 'e4e6', 'e4c6']`. White plays the permitted candidate **`1. Qe4-e6`** (`e4e6`), building the valid quarter cage `[a8, e6]` (`a6..e8`, with `Kb5` outside).
  2. **Move 1 (Black):** From `1k6/8/4Q3/1K6/8/8/8/8 b - - 1 1`, Black plays the legal move **`1... Kb8-a8`** (`b8a8` in `board.legal_moves`, since `Qe6` does not attack `a8`).
  3. **Move 2 (White):** At `k7/8/4Q3/1K6/8/8/8/8 w - - 2 2` with remembered state `proceed_to_phase(2)`:
     - Phase 2's entry condition (`there is a valid quarter cage, there is no target cage, and the queen is not at knight distance`) **holds**.
     - Inside Phase 2, **Rule `2.1` (`Move to knight distance`) is geometrically impossible to satisfy**: Black's king is in the corner `a8`, so any square at knight distance from Black's king (`b6` or `c7`) is a knight's move from the corner `a8`, which is explicitly excluded by the definition of **Valid quarter cage** (`"A quarter cage in which the queen is neither diagonally next to its corner nor a knight's move from its corner"`). Thus `2.1` supplies `[]` (0 moves).
     - Play falls through to **Rule `2.2`**, which supplies `['e6f7', 'e6e7', 'e6d7']` (all on rank 7, adjacent to `Ka8`'s rank 8).
     - **Branch 2A (`2. Qe6-d7`):** If White chooses the permitted `2.2` candidate **`2. Qe6-d7`** (`e6d7`), White's move in Rule `2.2` **already creates the target cage `[a8, d7]`** (Even though `2.2` is a fallback rule of Phase 2 "establish knight distance", and `d7` is at distance `(3,1)`, *not* knight distance, from `Ka8`!). Black's only legal reply is **`2... Ka8-b8`** (`a8b8`), which steps into knight distance of `Qd7`. Rule `2.2`'s continuation (`"if the queen is at knight distance, proceed to phase three"`) then checks Phase 3's entry condition (`"Enter if: there is no target cage"`), finds it **false**, **skips Phase 3 completely**, and enters Phase 4 (`4.1`: `3. Kb5-c6 Ka8 4. Qd7-b7#`).
     - **Branch 2B (`2. Qe6-e7`):** As seen in Game 5 of `games.md`, if White chooses **`2. Qe6-e7`** (`e6e7`), Black's forced legal reply is **`2... Ka8-b8`** (`a8b8`), after which `Qe7` is *not* at knight distance from `Kb8`, so `2.2` continues with `2.1`. On Move 3 (`1k6/4Q3/8/1K6/8/8/8/8 w - - 4 3`), Rule `2.1` supplies the unique move **`3. Qe7-d7`**, which creates the target cage `[a8, d7]` inside Phase 2; after Black's reply (`3... Kb8-a8`), `proceed to phase three` again finds Phase 3's entry condition false, skips Phase 3 altogether, and enters Phase 4 (`4. Kb5-c6 Kb8 5. Qd7-b7#`).
- **Assessment:** Chess outcome is checkmate in 4–5 moves (chess success). Instruction-design finding: Phase 2 can directly construct the target cage (either on a non-knight-distance move in `2.2` when Black is forced out of the corner into knight distance, or via `2.1`), causing `proceed to phase three` to skip Phase 3 entirely via the general phase-entry rule (lines 89–91).

---

#### Finding A2: Asymmetry between `"proceed to phase ..."` (in Phases 1–2) and `"continue with 4.1"` (in Phase 3 Rules `3.1` and `3.4`), and pre-reply vs. post-reply condition evaluation in `3.4`
- **Exact instruction quotations:**
  - Lines 89–91:
    > "Whenever you proceed to a phase, including when a rule tells you to do so, check its entry condition. If it does not hold, proceed to the next phase and apply the same check."
  - Lines 96–99:
    > "When an instruction refers you to a rule, resume checking at the rule you are referred to, without rechecking the phase's entry condition. This applies both within the current phase and when a rule in the current phase refers you to a rule in a later phase."
  - Rule `3.1` (line 168):
    > "- **3.1 Corner finish.** * If Black's king is in a corner, move the queen to a queen cage lock square of that corner - Then after any Black move, continue with 4.1."
  - Rule `3.4` (lines 178–182):
    > "- **3.4 Follow.** If you can move the queen to a square at knight distance, keeping a valid quarter cage with the same quarter cage corner, play it (also if the queen is already at knight distance) - Then if after White's move there is a target cage, after any Black move, continue with 4.1. Otherwise, after any Black move, continue with 3.1."
- **Analysis:**
  1. **Timing of condition check:** Rules `1.2` (`"Then after Black's move, if there is a valid quarter cage..."`) and `2.2` (`"Then after any Black move, if the queen is at knight distance..."`) evaluate their branching condition *after* Black's reply, whereas Rule `3.4` (`"Then if after White's move there is a target cage, after any Black move, continue with 4.1"`) evaluates its branching condition *immediately after White's move* (before Black's reply), requiring the player/selector to store which continuation (`4.1` vs. `3.1`) was triggered by White's move.
  2. **Bypassing Phase 4's entry check:** Because `3.1` and `3.4` use `"continue with 4.1"` (a rule referral) instead of `"proceed to phase four"` (a phase transition), line 96 dictates that Phase 4's entry condition (`"Enter if: the target cage is present"`) is **not** checked when entering Phase 4 from Phase 3.

---

#### Finding A3: Forward-only phase lock prevents taking 1-move corner checkmate (`0.1` / `4.2`) when White's king already guards the mating square via a non-support square (`b6` or `c7` for `a8`)
- **Starting FEN:** `8/1k6/3Q4/2K5/8/8/8/8 w - - 0 1` (`board.is_valid() == True`; Game 4 in `games.md`).
- **Required method memory:** `proceed_to_phase(0)` -> enters Phase 3 (`3.5`).
- **Selecting rules & exact instruction quotations:**
  - Line 93:
    > "**Note:** Phases go forward only. Once you leave or skip a phase, the instructions never lead you back to it."
  - Rule `4.1` (lines 193–194):
    > "- **4.1 Reach the support mating square.** * If our king is not on the support mating square, move it one square."
- **Concrete verified line:**
  - In `8/1k6/3Q4/2K5/8/8/8/8 w - - 0 1`, if White plays the legal `3.5` waiting move **`1. Kc5-b5`** (`c5b5`) and Black replies **`1... Kb7-a8`** (`b7a8`), then on Move 2 (`k7/8/3Q4/1K6/8/8/8/8 w - - 2 2`), Rule `3.1` plays **`2. Qd6-d7`** (`d6d7`) and Black's only legal reply is **`2... Ka8-b8`** (`a8b8`), followed by `3. Kb5-c6 Ka8 4. Qd7-b7#`.
  - Similarly, if a target cage `[a8, d7]` is reached with White's king on **`b6`** (`k7/3Q4/1K6/8/8/8/8/8 w - - 0 1`, state `continue_with(4.1)` or `proceed_to_phase(0)`):
    - Even if `k7/3Q4/1K6/8/8/8/8/8 w - - 0 1` is a Move-1 starting position, notice that `Kb6` *already guards `b7`* and `Qd7` *can move to `b7`* (so on Move 1 Phase 0 enters and plays `1. Qb7#`).
    - However, if that exact same board position `k7/3Q4/1K6/8/8/8/8/8 w - - 2 2` is reached on Move 2+ via `continue_with(4.1)` (for example, starting from `1k6/8/1K1Q4/8/8/8/8/8 w - - 0 1`, where Move 1 is Phase 3 Rule `3.4` **`1. Qd6-d7`** creating target cage `[a8, d7]`, and Black replies **`1... Kb8-a8`** to reach `k7/3Q4/1K6/8/8/8/8/8 w - - 2 2` with state `continue_with(4.1)`!), White's king on `b6` *already guards `b7`* and `Qd7-b7#` is mate in 1, yet `continue_with(4.1)` requires White to play **`2. Kb6-c6`** (`b6c6`), allowing `2... Ka8-b8`, before **`3. Qd7-b7#`**!
- **Assessment:** Chess outcome is still checkmate well within 50 moves, and instruction compliance holds literally, but the method delays mate by 1 move because Phase 4 checks for the unique *support mating square* (`c6`) rather than whether our king already guards the mating square (`b7`).

---

#### Finding A4: Unstated geometric invariants required for single-move (`*`) uniqueness in Rules `3.1`, `3.2`, `3.3`, and `4.1`
- **Exact instruction quotations:**
  - Line 110:
    > "An instruction marked (*) allows exactly one move when it applies. This applies to positions reached by following the method and adds no check for the player."
  - Rule `3.1` and Note (lines 168–171):
    > "- **3.1 Corner finish.** * If Black's king is in a corner, move the queen to a queen cage lock square of that corner - Then after any Black move, continue with 4.1.
    > **Note:** In positions reached here, the queen can reach exactly one of the two queen cage lock squares, and this move creates the target cage."
  - Rule `4.1` (lines 198–201):
    > "- Otherwise, step diagonally towards the support mating square. If that step would enter the valid quarter cage, take a straight step towards the support mating square along a rank or file, staying outside the valid quarter cage."
- **Analysis:**
  1. **Rule `3.1` wording omits `"keeping a valid quarter cage with the same quarter cage corner"`:** Unlike `2.1`, `2.2`, and `3.4`, Rule `3.1` does not state that the move to a queen cage lock square must form a valid quarter cage (or target cage). In positions reached from Move 1 by following the method, `3.1` is only triggered right after Black's king steps into a corner (e.g. `a8`) from the diagonally adjacent square (`b7`) while White's queen stands at knight distance from `b7` inside the `a8` cage (`d6` or `c5`; note that `c6`, which is at knight distance from `b8` and `a7`, attacks `a8` along the diagonal and therefore prevents Black from legally moving to `a8`). From `d6` only `d7` is a legal queen move, and from `c5` only `b5` is a legal queen move, and in both cases `[a8, d7]` / `[a8, b5]` is a subset of `[a8, d6]` / `[a8, c5]` so White's king remains outside. Thus the `*` claim and the Note hold *only* because of an unstated reachability invariant (`Q in {d6, c5}` for `a8`), not from the wording of `3.1` itself.
  2. **Rule `4.1` straight-step fallback uniqueness:** When the diagonal king step towards the support mating square (`c6` for `a8`) would enter the target cage (`[a8, d7]` or `[a8, b5]`), `4.1` says `"take a straight step towards the support mating square along a rank or file, staying outside the valid quarter cage"`. In general, a square not sharing a rank or file with `c6` has *two* straight steps towards `c6` (one along its rank, one along its file). Uniqueness (`*`) holds in a target cage only because for `[a8, d7]` (`a7..d8`), **`e8`** is the unique square outside `a7..d8` not on file `c` or rank 6 whose diagonal step (`d7`) enters `a7..d8`, and from `e8` the rank step (`d8`) *also* enters `a7..d8`, leaving only the file step (`Ke8-e7`); symmetrically, for `[a8, b5]` (`a5..b8`), **`a4`** is the unique such square, and its file step (`a5`) enters `a5..b8`, leaving only the rank step (`Ka4-b4`).

---

### B. Out-of-Reach / Sub-State Rule-Wording Audits & First-Reading History

In accordance with the prompt instructions (*"Separate unreachable or out-of-domain illustrations from concrete method findings. Keep all previous observations in the first-reading history. Verify each claimed witness ply by checking membership in board.legal_moves before pushing it. Board.push by itself does not validate legality. Audit any tentative violation and distinguish a failing Chess test fixture from a finding about the method"*):

1. **Audit of tentative `1. Qc6 Ka8` test fixture from initial exploration:**
   - During initial exploration of whether Rule `3.1` could be reached with the queen on `c6` (from which both lock squares `d7` and `b5` of `a8` are 1 diagonal step away), an early ad-hoc one-liner pushed `b8a8` (`1... Ka8`) after `1. Qc4-c6` (`1k1K4/8/8/8/2Q5/8/8/8 w - - 0 1 -> 1. Qc6`) using raw `board.push(chess.Move.from_uci("b8a8"))` without checking `move in board.legal_moves`.
   - **Audit result (Failing test fixture, NOT an in-domain reachable line):** When the queen is on `c6`, it lies on the `a8-h1` diagonal and gives check to `a8`. Therefore, `b8a8` (`1... Ka8`) is **not** a legal chess move (`chess.Move.from_uci("b8a8") not in board.legal_moves`), and `k2K4/8/2Q5/8/8/8/8/8 w - - 0 1` has `board.is_valid() == False` because Black's king on `a8` would already be in check on White's turn.
2. **Direct sub-state evaluation of Rule `3.1` (`MethodState("rule", "3.1")`) on valid board positions where Black's king is in a corner (`board.is_valid() == True`):**
   - If Rule `3.1` is tested in isolation (via direct state `continue_with(3.1)`) on valid legal positions with `Ka8` (`board.is_valid() == True`, so the queen is not on rank 8, file `a`, or the `a8-h1` diagonal):
     - **Two moves supplied by `3.1` (`*` violation in isolated sub-state):** At FEN `k7/8/8/5Q2/8/8/8/4K3 w - - 0 1` (`board.is_valid() == True`, queen on `f5`, or similarly with queen on `d3`), `3.1` supplies **2 legal moves** (`Qf5-d7` and `Qf5-b5`). Furthermore, at FEN `k2K4/8/8/5Q2/8/8/8/8 w - - 0 1` (`board.is_valid() == True`, White king on `d8`, queen on `f5`) with state `continue_with(3.1)`, choosing `1. Qf5-d7` (`f5d7 in board.legal_moves`) forces Black's legal reply `1... Ka8-b8` (`a8b8 in board.legal_moves`) and transitions via `continue with 4.1` to `1k1K4/3Q4/8/8/8/8/8/8 w - - 2 2`, where `Kd8` is inside `[a8, d7]` so **no target cage exists** (`InstructionGapError` in `4.1`).
     - **Zero moves supplied by `3.1` (`*` and line-105 violation in isolated sub-state):** At FEN `k7/8/7Q/8/8/8/8/4K3 w - - 0 1` (`board.is_valid() == True`, queen on `h6`, or any of `c1, g1, c2, f2, h2, c3, e3, g3, f4, h4, f6, g6, h6`) with state `continue_with(3.1)`, `3.1`'s condition (`"If Black's king is in a corner"`) holds, yet neither `d7` nor `b5` is reachable in one legal queen move (`0` candidates).
     - **Why these valid board positions do not occur at `3.1` from Move 1:** Starting from Move 1 (`proceed_to_phase(0)`), any starting position with `Ka8` and `Q` on `f5, d3, h6`, etc. either has no valid quarter cage (entering Phase 1) or has a valid quarter cage with the queen *not* at knight distance from `Ka8` (entering Phase 2, not Phase 3). Line 110 explicitly scopes the `*` guarantee to *"This applies to positions reached by following the method"*, and the Note on line 170 scopes `3.1` to *"In positions reached here"*.

---

## 5. Main Wording Points (At Most Three)

Per `prompt.md`, this section lists at most three wording points that most affected confidence in implementing the method, quoting each phrase, stating the chosen reading, explaining the practical consequence of another reading, and distinguishing uncertainties actually resolved for implementation from alternatives listed for completeness.

### Wording Point 1: Whether `"a rule whose condition holds supplies at least one move"` (line 105) and `"*"` (line 110) forbid falling through when a state-conditioned rule supplies zero moves
- **Exact quotation:**
  > "On entering a phase, check its rules in order and use the first one that supplies a candidate." (lines 102–103)
  > "The instructions guarantee that a rule whose condition holds supplies at least one move. They also guarantee that, whenever you enter a phase or resume checking at the rule you are referred to, one pass through the applicable rules supplies a move." (lines 105–108)
  > "- **3.1 Corner finish.** * If Black's king is in a corner, move the queen to a queen cage lock square of that corner - Then after any Black move, continue with 4.1." (line 168)
- **Chosen reading:** In `/work/selector.py`, rule selection checks the rules of the active phase in order from the entry/referral rule and selects the first rule that supplies a non-empty candidate set (per lines 99–100 and 102–103), while separately checking whether any `*`-marked rule supplies $\neq 1$ candidates. For capability-conditioned rules (`1.1`, `2.1`, `3.4`: `"If a queen move ... can ..."`, `"If you can move ..."`), the condition *is* the existence of at least one qualifying move, so supplying 0 moves simply means the condition does not hold and checking proceeds to the next rule (`1.2`, `2.2`, `3.5`).
- **Practical consequence of another reading:** If one treated the absence of an `"If you can..."` clause in `1.2`, `3.1`, `3.2`, `3.3`, or `4.1` as requiring an immediate instruction-gap abort whenever the state precondition holds (e.g., `Black's king is in a corner` in `3.1`) even before checking later rules in the phase, then on reachable positions from Move 1 the behavior is identical (because in reachable positions `1.2`, `3.1`, `3.2`, `3.3`, `4.1` always supply a move when their state condition holds), whereas on unreachable sub-states (such as `continue_with(3.1)` with `Ka8` and `Qh6`) it determines whether `3.1` raises an immediate `3.1` failure or falls through to `3.4`/`3.5`.
- **Classification:** An uncertainty we actually had to resolve in designing the selector's rule loop vs. failure reporting.

### Wording Point 2: Meaning of `"take a straight step towards the support mating square along a rank or file, staying outside the valid quarter cage"` in Rule `4.1`
- **Exact quotation:**
  > "- Otherwise, step diagonally towards the support mating square. If that step would enter the valid quarter cage, take a straight step towards the support mating square along a rank or file, staying outside the valid quarter cage." (lines 198–201)
- **Chosen reading:** When White's king at $(f_K, r_K)$ shares neither rank nor file with the support mating square $S = (f_S, r_S)$, and the diagonal step $(f_K + \text{sgn}(f_S - f_K), r_K + \text{sgn}(r_S - r_K))$ lies inside (or on the boundary of) the target cage rectangle `[queen, corner]`, the candidate set consists of all legal 1-square orthogonal king steps among $(f_K + \text{sgn}(f_S - f_K), r_K)$ and $(f_K, r_K + \text{sgn}(r_S - r_K))$ that lie strictly outside the target cage rectangle.
- **Practical consequence of another reading:** If `"along a rank or file"` were read as permitting *any* orthogonal king move that does not increase Manhattan/Chebyshev distance to $S$, or if both orthogonal steps towards $S$ could simultaneously lie outside the cage without a specified priority between rank and file, Rule `4.1` (marked `*`) would return multiple candidates instead of 1. In actual target cages (`[a8, d7]` or `[a8, b5]` and their symmetries), the point turned out to be **clear and uniquely determined** once the geometry was checked, because only `e8` (for `[a8, d7]`) and `a4` (for `[a8, b5]`) trigger the fallback, and from each of those two squares one of the two orthogonal steps towards `c6` also enters the target cage, leaving a unique valid straight step.
- **Classification:** An uncertainty we had to verify geometrically during implementation; once verified against the target-cage rectangles, both readings yield the same unique move.

### Wording Point 3: `"Move the queen to a rank or file next to that of Black's king"` in Rule `2.2` when the queen already stands on an adjacent rank or file
- **Exact quotation:**
  > "- **2.2 Move to an adjacent rank or file.** Move the queen to a rank or file next to that of Black's king, to a square guarded by our king or a square not attacked by Black's king, keeping a valid quarter cage with the same quarter cage corner - Then after any Black move, if the queen is at knight distance, proceed to phase three. Otherwise, continue with 2.1." (lines 157–161)
- **Chosen reading:** Any legal queen move whose destination square $s$ lies on a rank adjacent to Black's king's rank ($|\text{rank}(s) - \text{rank}(K_B)| = 1$) or a file adjacent to Black's king's file ($|\text{file}(s) - \text{file}(K_B)| = 1$), satisfies the king-safety condition, and keeps a valid quarter cage with the same corner is a valid candidate — regardless of whether the queen's *starting* square already lay on an adjacent rank or file.
- **Practical consequence of another reading:** In contrast to Rule `1.2` (which explicitly states `"If the queen is neither in a corner nor on a king-free edge line..."`) and Rule `3.4` (which explicitly states `"(also if the queen is already at knight distance)"`), Rule `2.2` has neither an exclusion nor an `"also if..."` clause. If `"Move the queen to a rank or file next to that of Black's king"` were read as requiring the queen to *not already be* on an adjacent rank or file (or requiring the move to change to a *different* adjacent rank/file), then in positions like Game 5 Move 2 (`k7/8/4Q3/1K6/8/8/8/8 w - - 2 2`, where `Qe6` is not on an adjacent rank/file to `Ka8`, so `2.2` moves to rank 7) it makes no difference, whereas if `2.2` were ever reached with the queen already on an adjacent rank or file (e.g., `Q` on `b4` and `K_B` on `a8`, where `b4` is on file `b` next to file `a`), requiring the queen to not already be on an adjacent line would leave `2.2` with no moves or forbid moving along file `b` (`Qb4-b5`).
- **Classification:** Listed for completeness alongside `1.2` and `3.4`; the literal destination-based reading is clear and natural.
