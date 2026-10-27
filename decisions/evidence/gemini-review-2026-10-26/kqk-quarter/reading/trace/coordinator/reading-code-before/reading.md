# First Reading Report (`reading.md`)

## 1. Rule Account

### General Execution and Selection Rules
- **Starting and Phase Entry:**
  - *Quote:* "Start with the first phase. Enter a phase if its entry condition holds; otherwise skip it." / "Phases go forward only. Once you leave or skip a phase, never return to it." / "Check a phase's entry condition when starting the method or when told to proceed to that phase. When told to proceed to a phase, enter it only if its entry condition holds; otherwise continue to the next phase and apply the same check."
  - *Rule-named continuation:* "When an instruction names a rule, continue at that rule without rechecking a phase's entry condition. This applies both within a phase and when continuing in a later phase. From there, check the rules in order and use the first one that supplies a candidate."
  - *Within a phase on entry:* "On entering a phase, check its rules in order and use the first one that supplies a candidate. If it supplies several candidates, any may be chosen."
  - *Single-move mark (`*`):* "(*) When this instruction applies, it allows exactly one move. This describes positions reached by following the method and adds no check for the player." (Treated as a claim to test per `prompt.md`, not a filter.)
  - *Exit state:* "**Exit state** describes the position when a phase is left: after Black's reply to the phase's last White move, or at mate. It adds no check for the player."

---

### Phase zero A: corner opposition
- **Entry condition:** "Black's king is in a corner and the kings are in opposition."
- **Exit state:** "mate."
- **Rule ZA1 (`ZA1 Corner opposition mate`)** — *Choice (unmarked; "any")*:
  - *Condition:* Implicitly holds whenever Phase zero A is entered (if a mate in one exists).
  - *Candidate set & ties:* "Play any mate in one." Every legal White move that delivers immediate checkmate; ties are left open ("any may be chosen").
  - *Memory read/set:* None.
  - *Result / continuation:* No continuation after Black's move is stated; the move itself delivers mate ("Exit state: mate").

---

### Phase zero B: corner finish
- **Entry condition:** "Black's king is in a corner and our queen is at knight distance from Black."
- **Exit state:** "mate."
- **Phase-level memory definition:** "**Black's starting corner.** The corner occupied by Black's king when phase zero B begins. Remember it throughout that phase."
- **Rule ZB1 (`ZB1 Shift the queen`)** — *Marked `*` (claims 1 move)*:
  - *Condition:* "If the cage lock square of Black's corner on the queen's rank or file and its orthogonal neighbour on the board edge are both unoccupied"
  - *Candidate set & ties:* "move the queen one square along its rank or file away from the corner, to that cage lock square"
  - *Memory read/set:* Reads Black's corner (or Black's current corner). Does not explicitly set a rule-specific variable beyond the phase-level `Black's starting corner`.
  - *Result / continuation:* "Then after any Black move, continue with ZB4."
- **Rule ZB2 (`ZB2 Leave the blocked line`)** — *Marked `*` (claims 1 move)*:
  - *Condition:* "Our king occupies either the cage lock square of Black's corner on the queen's rank or file, or its orthogonal neighbour on the board edge."
  - *Candidate set & ties:* "Move the queen one square perpendicularly away from the nearer board edge."
  - *Memory read/set:* "Remember Black's starting corner for ZB3" (sets/confirms `Black's starting corner`).
  - *Result / continuation:* "Then after any Black move, continue with ZB3."
- **Rule ZB3 (`ZB3 Create the final cage`)** — *Marked `*` (claims 1 move)*:
  - *Condition:* Reached via continuation from ZB2 (or fallthrough if ZB1 and ZB2 do not apply on entry). No explicit "If..." clause.
  - *Candidate set & ties:* "Move diagonally to the other cage lock square of Black's starting corner" (implicitly a queen move).
  - *Memory read/set:* Reads `Black's starting corner`.
  - *Result / continuation:* "Then after any Black move, continue with ZB4."
- **Subsection header (`Mate from the final cage`):** "Use the support mating square and mating square of the final cage."
- **Rule ZB4 (`ZB4 Reach the support mating square`)** — *Choice (unmarked)*:
  - *Condition:* "If our king is not on the support mating square"
  - *Candidate set & ties:* "move it to an available square outside the queen quarter cage with the smallest king distance to the support mating square". Ties among legal king moves outside the queen quarter cage minimizing Chebyshev distance to the support mating square are all returned.
  - *Memory read/set:* Reads the final cage's `support mating square` (and `queen quarter cage`).
  - *Result / continuation:* "Then after any Black move, continue with ZB4."
- **Rule ZB5 (`ZB5 Mate`)** — *Marked `*` (claims 1 move)*:
  - *Condition:* Reached when ZB4 does not supply a candidate (e.g., our king is already on the support mating square).
  - *Candidate set & ties:* "Move the queen to the mating square."
  - *Memory read/set:* Reads the final cage's `mating square`.
  - *Result / continuation:* "This is mate."

---

### Phase one: build the queen quarter cage
- **Entry condition:** "there is no queen quarter cage."
- **Exit state:** "a queen quarter cage."
- **Rule B1 (`B1 Build with the queen`)** — *Choice (unmarked)*:
  - *Condition & Candidate set:* "If the queen can move to a square guarded by our king or a square not attacked by Black, making a queen quarter cage, play it" (any legal queen move to a square adjacent to WK or not adjacent to BK such that the resulting position has a queen quarter cage).
  - *Memory read/set:* None.
  - *Result / continuation:* "Then after any Black move, proceed to phase two."
- **Rule B2 (`B2 Enter an empty edge line`)** — *Choice (unmarked)*:
  - *Condition & Candidate set:* "If the queen is not on an empty edge line and can move to an empty edge line where the black king does not attack it, move it to any such square"
  - *Memory read/set:* None.
  - *Result / continuation:* "Then after Black's move, if there is a queen quarter cage, proceed to phase two. Otherwise, continue with B1."
- **Rule B3 (`B3 Go to a corner`)** — *Choice (unmarked)*:
  - *Condition & Candidate set:* "The queen is not in a corner: move it to a corner where the black king does not attack it"
  - *Memory read/set:* None.
  - *Result / continuation:* "Then after any Black move, continue with B1."
- **Rule B4 (`B4 Go to another corner`)** — *Choice (unmarked)*:
  - *Condition & Candidate set:* "Move the queen to another corner where the black king does not attack it"
  - *Memory read/set:* None.
  - *Result / continuation:* "Then after any Black move, continue with B1."

---

### Phase two: shrink the queen quarter cage as much as possible
- **Entry condition:** "there is a queen quarter cage and a queen move to a square guarded by our king or a square not attacked by Black can make a smaller queen quarter cage with the same corner."
- **Exit state:** "a smaller queen quarter cage."
- **Rule A1 (`A1 Shrink as much as possible`)** — *Choice (unmarked)*:
  - *Condition & Candidate set:* "Move the queen along its rank, file or diagonal to a square guarded by our king or a square not attacked by Black to make the smallest queen quarter cage available with the same corner" (all legal queen moves that preserve a queen quarter cage with the same corner, land on a square guarded by WK or unattacked by BK, and minimize resulting quarter cage size; must also be smaller than the current cage per phase entry condition).
  - *Memory read/set:* Reads current cage's corner and size.
  - *Result / continuation:* "Then if this move produces mate, we are finished. Otherwise, after any Black move, proceed to phase three."

---

### Phase three: reduce the queen quarter cage to one line
- **Entry condition:** "there is no one-line cage."
- **Exit state:** "a one-line cage, possibly already the final cage."
- **Rule R1 (`R1 Make the one-line cage`)** — *Marked `*` (claims 1 move)*:
  - *Condition & Candidate set:* "If the queen can create a one-line cage by moving one square along its rank, file or diagonal to a square guarded by our king or a square not attacked by Black, create the smallest such queen quarter cage"
  - *Memory read/set:* Reads current cage (if same corner is implied; see Terms/Inferences/Findings).
  - *Result / continuation:* "Then after any Black move, continue with M1 if there is a final cage; otherwise continue with L1."
- **Rule R2 (`R2 Shrink by one square`)** — *Choice (unmarked)*:
  - *Condition & Candidate set:* "If you can move the queen one square along its rank or file towards Black, to a square guarded by our king or a square not attacked by Black, retaining the queen quarter cage with the same corner, do so"
  - *Memory read/set:* Reads current cage corner.
  - *Result / continuation:* "Then after any Black move, continue with R1."
- **Rule R3 (`R3 Approach a queen shrink target`)** — *Choice (unmarked)*:
  - *Condition & Candidate set:* "If our king is at king distance greater than one from a nearest queen shrink target, move our king to a square outside the queen quarter cage that reduces its king distance to that target"
  - *Memory read/set:* Reads current cage and its `queen shrink targets`.
  - *Result / continuation:* "Then after any Black move, continue with R1."
- **Rule R4 (`R4 Keep supporting a queen shrink target`)** — *Choice (unmarked)*:
  - *Condition & Candidate set:* "If our king is at king distance one from the nearest queen shrink target, move it to another square outside the queen quarter cage that continues to guard the same queen shrink target"
  - *Memory read/set:* Reads current cage and its `queen shrink targets`.
  - *Result / continuation:* "Then after any Black move, continue with R1."

---

### Phase four: reach the final cage
- **Entry condition:** "there is a one-line cage that is not the final cage."
- **Exit state:** "the final cage."
- **Rule L1 (`L1 Reach the cage lock square`)** — *Marked `*` (claims 1 move)*:
  - *Condition & Candidate set:* "If you can move the queen to a square guarded by our king or a square not attacked by Black, reaching the cage lock square of the one-line cage and retaining the one-line cage with the same corner, do so"
  - *Memory read/set:* Reads current one-line cage, its corner, and its `cage lock square`.
  - *Result / continuation:* "Then after any Black move, continue with M1."
- **Rule L2 (`L2 Follow along the line`)** — *Marked `*` (claims 1 move)*:
  - *Condition & Candidate set:* "If you can move the queen along its rank or file to a square guarded by our king or a square not attacked by Black, reducing its king distance to the cage lock square of the one-line cage and retaining the one-line cage with the same corner, do so, reducing that distance as much as possible"
  - *Memory read/set:* Reads current one-line cage, its corner, and its `cage lock square`.
  - *Result / continuation:* "Then after any Black move, continue with L1."
- **Rule L3 (`L3 Approach the support mating square`)** — *Choice (unmarked)*:
  - *Condition & Candidate set:* "Move our king to an available square outside the queen quarter cage with the smallest king distance to the support mating square. If our king is already on the support mating square, move it to an available square outside the queen quarter cage at king distance one from the support mating square"
  - *Memory read/set:* Reads current one-line cage and its `support mating square`.
  - *Result / continuation:* "Then after any Black move, continue with L1."

---

### Phase five: mate
- **Entry condition:** "the final cage is present."
- **Exit state:** "checkmate."
- **Phase-level directive:** "Use the support mating square and mating square of the final cage."
- **Rule M1 (`M1 Reach the support mating square`)** — *Choice (unmarked)*:
  - *Condition & Candidate set:* "If our king is not on the support mating square, move it to an available square outside the queen quarter cage with the smallest king distance to the support mating square"
  - *Memory read/set:* Reads the final cage's `support mating square` (and `queen quarter cage`).
  - *Result / continuation:* "Then after any Black move, continue with M1."
- **Rule M2 (`M2 Mate`)** — *Marked `*` (claims 1 move)*:
  - *Condition & Candidate set:* Reached when M1 does not apply (our king is on the support mating square). "Move the queen to the mating square."
  - *Memory read/set:* Reads the final cage's `mating square`.
  - *Result / continuation:* "This is mate."


---

## 2. Terms

Every term below is either undefined in `instructions.md`, defined in more than one way, or used in a way that requires reconcilement with its definition:

1. **`interior rank` / `interior file` (in *One-line cage*, *One-rank cage*, *One-file cage*, *Queen shrink targets*):**
   - *Text:* "**One-line cage.** A queen quarter cage with exactly one interior rank or exactly one interior file. The queen's rank and file are not counted."
   - *Issue:* "Interior rank" and "interior file" are not separately defined. In ordinary geometry, "interior" of a rectangle excludes both boundary edges (which would exclude both the queen's line and the board-edge line containing the corner). However, the second sentence ("The queen's rank and file are not counted") and the table of `Cage lock squares` (e.g., `d7` and `b5` for corner `a8`) show that "interior ranks/files" of a queen quarter cage means all ranks/files of the rectangular block *except the queen's own rank and file* (i.e., the board-edge rank and file containing the corner *are* counted). Under this reading, a block spanning `|r_Q - r_C| + 1` ranks and `|f_Q - f_C| + 1` files has `|r_Q - r_C|` interior ranks and `|f_Q - f_C|` interior files.

2. **`perpendicularly away from the nearer board edge` (in *ZB2 Leave the blocked line*):**
   - *Text:* "Move the queen one square perpendicularly away from the nearer board edge."
   - *Issue:* "Nearer board edge" is not explicitly defined in *The words*, though in Phase zero B the queen is at knight distance from a corner (so its distances to the two edges of that corner are 1 and 2, making the edge at distance 1 uniquely the nearer board edge). Moving "perpendicularly away from" that edge means moving 1 step orthogonal to that edge line, inward (so from distance 1 to distance 2 from that edge).

3. **`towards Black` (in *Queen shrink targets* and *R2 Shrink by one square*):**
   - *Text:* "The squares next to the queen towards Black that reduce a dimension still larger than one..." (Queen shrink targets) and "move the queen one square along its rank or file towards Black..." (R2).
   - *Issue:* Not formally defined in *The words*. Because Black's king is inside the queen quarter cage (strictly on the corner's side of both the queen's rank and the queen's file), "next to the queen towards Black" along a rank or file means stepping 1 square along the rank or file in the direction of Black's king (equivalently, towards the cage's corner, reducing the cage's file or rank span by 1).

4. **`the cage lock square of Black's corner on the queen's rank or file` and `its orthogonal neighbour on the board edge` (in *ZB1* and *ZB2*):**
   - *Text:* "If the cage lock square of Black's corner on the queen's rank or file and its orthogonal neighbour on the board edge are both unoccupied..."
   - *Issue:* Each corner has two cage lock squares in the table (for `a8`: `d7` and `b5`). When the queen is at knight distance from `a8` (i.e. on `c7` or `b6`), `c7` shares rank 7 with `d7` and `b6` shares file b with `b5`. The "orthogonal neighbour on the board edge" of `d7` is `d8` (and of `b5` is `a5`), since the other orthogonal neighbours (`c7, e7, d6` for `d7`) are not on the board edge.

5. **`the other cage lock square of Black's starting corner` (in *ZB3*):**
   - *Text:* "Move diagonally to the other cage lock square of Black's starting corner"
   - *Issue:* Refers to the cage lock square of `Black's starting corner` that is *not* the one on the queen's initial rank/file from ZB2 (e.g., if ZB2 started with Q on `c7` where `d7` was the cage lock square on the queen's rank, the "other" cage lock square of `a8` is `b5`, which is indeed 1 diagonal step from `c6`).

6. **`the support mating square and mating square of the final cage` (in *Phase zero B* and *Phase five*) vs. *Support mating square* definition:**
   - *Text:* "**Support mating square.** The square in the table row of the one-line cage's cage lock square." / "Use the support mating square and mating square of the final cage." (in ZB4/ZB5 and M1/M2) / "Move our king to an available square outside the queen quarter cage with the smallest king distance to the support mating square." (in L3, ZB4, M1).
   - *Issue:* In ZB4/ZB5 and M1/M2, as our king moves around or if the queen has just created the final cage, the support mating square and mating square are determined by the table row whose `Corner` is the cage's corner and whose `Cage lock square` is the queen's square (in a final cage) or the one-line cage's cage lock square (in L3).

7. **`a nearest queen shrink target` vs. `the nearest queen shrink target` (in *R3* and *R4*):**
   - *Text:* R3: "If our king is at king distance greater than one from a nearest queen shrink target, move our king to a square outside the queen quarter cage that reduces its king distance to that target". R4: "If our king is at king distance one from the nearest queen shrink target, move it to another square outside the queen quarter cage that continues to guard the same queen shrink target".
   - *Issue:* When a queen quarter cage has two dimensions larger than one, there are two queen shrink targets (say $T_1, T_2$). "Nearest" means minimizing king distance from our king to $T_i$. If both targets are at the same king distance from our king (a tie for nearest), R3 says "a nearest queen shrink target" (allowing reducing distance to either tied nearest target), while R4 says "the nearest queen shrink target" (if one is at distance 1 and the other is at distance $\ge 1$). See Findings for the case where one target is at distance 1 and another is at distance $>1$, or both are at distance 1.

---

## 3. Inferences

The following points are where any literal implementation must note what the text leaves implicit, distinguishing ordinary chess mechanics from method-level choices:

1. **Legal moves only (Ordinary chess mechanics):**
   - Although **Available square** ("A square to which the named piece can legally move") is only explicitly used in rules ZB4, L3, and M1, all candidate moves in every rule must be legal chess moves according to standard chess mechanics (`python-chess`).

2. **"Square not attacked by Black" and "Square guarded by our king" evaluated for the destination square (Ordinary chess mechanics / Method wording):**
   - In B1, B2, B3, B4, A1, R1, R2, L1, L2, a destination square $s$ is "guarded by our king" if $s$ is adjacent (king distance 1) to White's king, and "not attacked by Black" if $s$ is not adjacent (king distance $>1$) to Black's king.

3. **Condition for creating/retaining a cage on a move (Method reading):**
   - When B1 says "making a queen quarter cage", A1 says "to make the smallest queen quarter cage available with the same corner", R1 says "create a one-line cage ... create the smallest such queen quarter cage", R2 says "retaining the queen quarter cage with the same corner", and L1/L2 say "retaining the one-line cage with the same corner", the cage properties (that BK is in the block not on Q's new rank/file, WK is outside the new block, Q is not at knight distance from the corner, and the corner/one-line property holds) are evaluated in the position *immediately after the candidate White move* (before Black's reply).

4. **Same corner in R1 (Method reading — see Findings):**
   - R1 states: "If the queen can create a one-line cage by moving one square along its rank, file or diagonal to a square guarded by our king or a square not attacked by Black, create the smallest such queen quarter cage". Unlike A1, R2, L1, and L2, R1 does not explicitly print the words "with the same corner". However, since Black's king is inside the existing cage (and only one corner's block can contain Black's king not on the queen's rank/file), any queen quarter cage formed before Black moves necessarily has the corner of the quadrant containing Black's king (which is the same corner).

5. **Piece moved in ZB3 (Method reading):**
   - ZB3 states: "Move diagonally to the other cage lock square of Black's starting corner". It does not name the piece ("the queen"), unlike ZB1, ZB2, and ZB5. Since ZB2 moved the queen to a square one diagonal step away from the other cage lock square, moving the queen is the intended reading.


---

## 4. Findings

Below are the concrete findings identified from reading `instructions.md` and `prompt.md`, categorized by type. (Exhaustive measurement over all positions is deferred to a later stage per `prompt.md`.)

### Finding F1 — Single-Move Mark (`*`) Violation in Rule `R1` (Multiple Tied Candidates on Path Reached by Method)
- **Rule & Quotation:**
  - Rule `R1 Make the one-line cage`:
    > `- **R1 Make the one-line cage.** * If the queen can create a one-line cage by moving one square along its rank, file or diagonal to a square guarded by our king or a square not attacked by Black, create the smallest such queen quarter cage - Then after any Black move, continue with M1 if there is a final cage; otherwise continue with L1.`
  - Definition of `*`:
    > `(*) When this instruction applies, it allows exactly one move. This describes positions reached by following the method and adds no check for the player.`
- **FEN:** `k7/8/2Q5/8/8/8/8/7K w - - 2 2` (reached from starting position `1k6/8/8/3Q4/8/8/8/7K w - - 0 1` via Phase two `A1`: `1. Qc6 Ka8`).
- **Required Method Memory:** Current phase = Phase three, current rule = `R1` (entered after `A1` continuation "proceed to phase three").
- **Concrete Line & Explanation:**
  1. Start from `1k6/8/8/3Q4/8/8/8/7K w - - 0 1` (BK on `b8`, WQ on `d5`, WK on `h1`). The current queen quarter cage is `a8..d5` (size $4 \times 4 = 16$).
  2. Phase zero A, zero B, and one are skipped. Phase two (`A1`) applies: the smallest available queen quarter cage with corner `a8` is `a8..c6` (size $3 \times 3 = 9$), reached by `1. Qc6`.
  3. Black replies `1... Ka8`, reaching `k7/8/2Q5/8/8/8/8/7K w - - 2 2`.
  4. Following `A1` ("Otherwise, after any Black move, proceed to phase three"), Phase three's entry condition ("there is no one-line cage") holds because `a8..c6` has 2 interior ranks and 2 interior files. We check `R1`.
  5. From `c6`, moving one square along the `a4-f8` diagonal to **`b5`** (`2. Qb5`) creates the one-file cage `a8..b5` of size $2 \times 4 = 8$ (unattacked by `Ka8`), and moving one square along the same diagonal to **`d7`** (`2. Qd7`) creates the one-rank cage `a8..d7` of size $4 \times 2 = 8$ (also unattacked by `Ka8`). Notice `b7` is attacked by `Ka8` and unguarded by `Kh1`, while `b6` and `c7` are at knight distance from `a8` and thus not queen quarter cages.
  6. Both `2. Qb5` and `2. Qd7` satisfy `R1` and tie for the smallest quarter cage size ($8$). Thus `R1` allows **two** moves, contradicting its `*` mark.

---

### Finding F2 — Single-Move Mark (`*`) Violation in Rule `L2` (Multiple Tied Moves Reducing King Distance to Cage Lock Square)
- **Rule & Quotation:**
  - Rule `L2 Follow along the line`:
    > `- **L2 Follow along the line.** * If you can move the queen along its rank or file to a square guarded by our king or a square not attacked by Black, reducing its king distance to the cage lock square of the one-line cage and retaining the one-line cage with the same corner, do so, reducing that distance as much as possible - Then after any Black move, continue with L1.`
- **Analysis of Wording vs. Geometry:**
  - In a one-line cage (say a one-rank cage with corner `a8`, so Q is on rank 7 at `f7`, `g7`, or `h7`, and the cage lock square is `d7`), moving the queen "along its rank or file" to retain the one-rank cage with corner `a8` requires staying on rank 7 (since moving along file `f` off rank 7 either moves to rank 8, where Q is on the corner's rank or loses BK if BK is on rank 8, or moves to rank $\le 6$, which is no longer a one-rank cage unless it becomes a one-file cage on file `b`!).
  - Wait: can a queen on a one-rank cage move along its *file* to turn a one-rank cage into a *one-file* cage? No, because in a one-rank cage with corner `a8`, Q is on rank 7 at file $\ge d$ (`c7` is knight distance, `b7` is too close), so moving along file $\ge d$ cannot have 1 interior file! Thus along its rank or file, only moves along the one-line cage's line retain the one-line cage, and reducing distance to the cage lock square (`d7`) as much as possible on that single line is unique *unless* the queen could overshoot `d7` to `c7` or `b7` with the same distance reduction:
    - Wait: if Q is on `f7` (distance 2 from `d7`) and `d7` is attacked by BK on `c8` (and unguarded by WK), while `e7` (distance 1 from `d7`) AND `c7` (distance 1 from `d7`) are examined: `c7` is at knight distance from `a8` (not a cage), and `b7` is attacked by `c8`. What if BK is on `d8` (attacking `d7` and `e7` and `c7`), so Q on `f7` cannot move to `e7` or `d7`, could Q jump over to `b7`? No, if BK is on `d8`, moving Q to `b7` puts BK (`d8`, file d) *outside* the `a8..b7` block!
  - Therefore, on a single rank/file, Q cannot move past BK's file/rank while keeping BK inside the corner block, so all valid destination squares lie on one side of the cage lock square, making the minimum distance unique when a move exists.

---

### Finding F3 —DEEP RED Candidate Check: Rules Without Terminal-Checkmate Exception (`B1`, `R1`, `R2`, `L1`, `ZB1`, `ZB3`)
- **Quotation (`instructions.md`):**
  - Only `ZA1`, `ZB5`, `A1` ("Then if this move produces mate, we are finished. Otherwise, after any Black move, proceed to phase three"), and `M2` explicitly acknowledge checkmate termination.
  - Rules `B1`, `R1`, `R2`, `L1`, `L2`, `ZB1`, and `ZB3` state unconditionally: `Then after any Black move, proceed/continue with ...`.
- **Structural Mechanism & Check:**
  - In any queen quarter cage, Black's king is strictly inside the block (not on the queen's rank or file) and White's king is strictly outside the whole block.
  - Consequently, a move that creates or retains a queen quarter cage (`B1`, `R1`, `R2`, `L1`, `L2`, `ZB1`, `ZB3`) can only check Black's king *diagonally* (since BK is not on Q's new rank or file).
  - Can such a diagonal check be immediate checkmate while White's king is strictly outside the new queen quarter cage?
    - For BK to be in diagonal check from Q (at distance $d \ge 1$ along the diagonal towards the corner), BK has adjacent squares inside the block that lie closer to the corner along the queen's rank/file projections (for instance, if Q is at $(f_Q, r_Q)$ and checks BK at $(f_Q - 1, r_Q + 1)$ towards corner `a8`, the square $(f_Q - 2, r_Q + 1)$ — or if $f_Q - 1 = a$, i.e. file `a` and Q is on file `b`, then $(a, r_Q + 2)$ — is adjacent to BK, is not attacked by Q, and has coordinates strictly inside the cage at distance $\ge 2$ from at least one outer boundary of the cage unless the cage is $2 \times 2$ or $3 \times 2$, which is forbidden by the knight-distance exclusion!).
    - Because of the knight-distance exclusion ("and the queen is not a knight's move from the block's corner"), any valid queen quarter cage has size at least $4 \times 2$ or $3 \times 3$. We will verify in code and local checks during the next turn whether any legal position allows `B1`, `R1`, `R2`, `L1`, `L2`, `ZB1`, or `ZB3` to deliver immediate mate.

---

### Finding F4 — Potential Instruction Gap / Ambiguity in `R3` and `R4` When Queen Shrink Targets Have Unequal Distances or Restricted King Squares
- **Quotation (`instructions.md` lines 213–221):**
  > `- **R3 Approach a queen shrink target.** If our king is at king distance greater than one from a nearest queen shrink target, move our king to a square outside the queen quarter cage that reduces its king distance to that target - Then after any Black move, continue with R1.`
  > `- **R4 Keep supporting a queen shrink target.** If our king is at king distance one from the nearest queen shrink target, move it to another square outside the queen quarter cage that continues to guard the same queen shrink target - Then after any Black move, continue with R1.`
- **Wording Issues & Edge Cases:**
  1. **Tie between two nearest shrink targets at distance 1 (`R4`):**
     Suppose the cage has two queen shrink targets $T_1, T_2$ (e.g., for `d6` with corner `a8`, $T_1 = \text{c6}$ and $T_2 = \text{d7}$), and our king stands on **`d5`**? No, `d5` is at distance 1 from `c6` and distance 2 from `d7`. What if our king stands on a square at distance 1 from *both* $T_1$ and $T_2$?
     Wait: $T_1 = (f_Q \pm 1, r_Q)$ and $T_2 = (f_Q, r_Q \pm 1)$. The ONLY two squares on the chessboard at king distance 1 from both $T_1$ and $T_2$ are:
     - $(f_Q, r_Q)$ (occupied by the queen itself!), and
     - $(f_Q \pm 1, r_Q \pm 1)$ (which is *inside* the queen quarter cage!).
     Since our king is outside the queen quarter cage and cannot occupy the queen's square, **our king can NEVER be at king distance 1 from both queen shrink targets simultaneously!** Thus, whenever the minimal distance to a shrink target is 1, there is a *unique* nearest shrink target ("the nearest queen shrink target" in `R4` is always unambiguous!).
  2. **Tie between two nearest shrink targets at distance $> 1$ (`R3`):**
     When our king is equidistant (at distance $d > 1$) from both $T_1$ and $T_2$, `R3` says "from a nearest queen shrink target, move our king to a square outside the queen quarter cage that reduces its king distance to that target". Under this wording, any legal king move outside the cage that reduces king distance to $T_1$ OR reduces king distance to $T_2$ is a valid candidate.
  3. **Legality ("available square") omitted in `R3` and `R4`:**
     Unlike `ZB4`, `L3`, and `M1` (which say "move our king to an available square outside the queen quarter cage..."), `R3` and `R4` say "move our king to a square outside the queen quarter cage..." / "to another square outside the queen quarter cage...". Ordinary chess mechanics requires the square to be an available (legal) king move.

---

### Finding F5 — Wording of `L3` When Our King Is Already on the Support Mating Square vs. Not on It
- **Quotation (`instructions.md` lines 237–242):**
  > `- **L3 Approach the support mating square.** Move our king to an available square outside the queen quarter cage with the smallest king distance to the support mating square. If our king is already on the support mating square, move it to an available square outside the queen quarter cage at king distance one from the support mating square - Then after any Black move, continue with L1.`
- **Issue:**
  - Read literally as two sequential sentences, the first sentence applies unconditionally ("Move our king to an available square outside the queen quarter cage with the smallest king distance to the support mating square"), and when our king is already on the support mating square (distance 0), every legal king move goes to a square at king distance 1 from the support mating square, so both sentences yield the exact same candidate set!

---

### Finding F6 — Phase Zero B Entry with `ZB1` / `ZB2` Exhaustiveness and Corner Memory
- **Quotation (`instructions.md` lines 59–60, 137–156):**
  > `**Black's starting corner.** The corner occupied by Black's king when phase zero B begins. Remember it throughout that phase.`
  > `- **ZB1 Shift the queen.** * If the cage lock square of Black's corner on the queen's rank or file and its orthogonal neighbour on the board edge are both unoccupied, move the queen one square along its rank or file away from the corner, to that cage lock square - Then after any Black move, continue with ZB4.`
  > `- **ZB2 Leave the blocked line.** * Our king occupies either the cage lock square of Black's corner on the queen's rank or file, or its orthogonal neighbour on the board edge. Move the queen one square perpendicularly away from the nearer board edge. Remember Black's starting corner for ZB3 - Then after any Black move, continue with ZB3.`
- **Consistency Check:**
  - When Phase zero B is entered, Black's king occupies a corner (say `a8`) and our queen is at knight distance from Black (`c7` or `b6`).
  - The cage lock square of `a8` on the queen's rank/file (`d7` for `c7`; `b5` for `b6`) and its orthogonal neighbour on the board edge (`d8` for `c7`; `a5` for `b6`) can only be occupied by our king (since Black's king is on `a8` and our queen is on `c7` or `b6`).
  - Therefore, `ZB1` (both unoccupied) and `ZB2` (our king occupies one of the two) partition all legal Phase zero B starting positions!
  - Furthermore, in `ZB1`, our king cannot occupy any other square of the new `a8..d7` (or `a8..b5`) block except possibly `c8` (or `a6`), which would put the kings in opposition (`a8` and `c8`, or `a8` and `a6`) and therefore enter **Phase zero A** instead of Phase zero B! Thus `ZB1` always forms a valid final cage (`a8..d7` or `a8..b5`) with our king outside the cage.

---

## 5. Main Wording Points (At Most Three)

1. **Definition of `One-line cage` ("interior rank" / "interior file"):**
   - *Quoted phrase:* `"**One-line cage.** A queen quarter cage with exactly one interior rank or exactly one interior file. The queen's rank and file are not counted."` (`instructions.md`, lines 41–43) and `"**Queen shrink targets.** ... when more than one interior file remains ... when more than one interior rank remains."` (lines 49–52).
   - *Chosen reading:* The "interior ranks" (respectively, "interior files") of a queen quarter cage are all ranks (files) of the cage's rectangular block *except the queen's rank (file)* — so the board-edge rank and file containing the cage's corner *are* counted. Equivalently, a cage with corner $(f_C, r_C)$ and queen $(f_Q, r_Q)$ has $|r_Q - r_C|$ interior ranks and $|f_Q - f_C|$ interior files.
   - *Practical consequence of another reading:* If "interior rank/file" were read as strictly between the queen's line and the board edge (excluding *both* the queen's line and the board edge), then a one-line cage would have $|r_Q - r_C| = 2$ or $|f_Q - f_C| = 2$ (e.g. rank 6 or file c for corner `a8`), which would directly contradict the `Cage lock squares` table (`d7` on rank 7 and `b5` on file b for `a8`) and break Phases three, four, and five.
   - *Classification:* A point that was clear once cross-checked against the second sentence ("The queen's rank and file are not counted") and the `Cage lock squares` table, listed here because the word "interior" initially pulls against counting the board edge.

2. **Target selection in `R3 Approach a queen shrink target` when two shrink targets exist:**
   - *Quoted phrase:* `"If our king is at king distance greater than one from a nearest queen shrink target, move our king to a square outside the queen quarter cage that reduces its king distance to that target"` (`instructions.md`, lines 213–216).
   - *Chosen reading:* Find all current queen shrink targets $T$ (one or two targets) that minimize `king_distance(WK, T)`. Let this minimum distance be $d_{\min}$. If $d_{\min} > 1$, then for any target $T^*$ achieving $d_{\min}$, any legal king move to a square $s$ outside the current queen quarter cage with `king_distance(s, T^*) < d_{\min}` is a permitted candidate move.
   - *Practical consequence of another reading:* An alternative reading of "a nearest queen shrink target" might treat "a ... target" loosely as *any* queen shrink target at distance $> 1$ (even the further one when two targets have unequal distances, e.g., when one target is already at distance 1 and the other is at distance 2). Under that alternative reading, in positions like `8/1k2K3/3Q4/8/8/8/8/8 w - - 0 1` (where `d7` is at distance 1 and `c6` is at distance 2), `R3` would fire to approach `c6` instead of `R4` firing to keep supporting `d7`. Our chosen reading strictly respects the superlative "nearest".
   - *Classification:* An actual wording uncertainty we had to resolve carefully for implementation.

3. **Implicit "with the same corner" and cage retention in `R1 Make the one-line cage`:**
   - *Quoted phrase:* `"If the queen can create a one-line cage by moving one square along its rank, file or diagonal to a square guarded by our king or a square not attacked by Black, create the smallest such queen quarter cage"` (`instructions.md`, lines 204–207).
   - *Chosen reading:* Any legal 1-step queen move to a square guarded by our king or not attacked by Black that results in a position with a one-line cage (and decreases/minimizes quarter cage size among such 1-step moves creating a one-line cage). Because Black's king does not move during White's half-move and already lies in the quadrant of the existing cage's corner, any one-line cage created by White's move automatically has the same corner as the existing cage.
   - *Practical consequence of another reading:* Whether "with the same corner" is enforced explicitly or omitted in `R1`, the candidate set is identical because at most one board corner can ever lie in the same queen-quadrant as Black's king. However, `R1` does *not* say "smaller than the current cage", only "create the smallest such queen quarter cage"; as shown in Finding F1 (`k7/8/2Q5/8/8/8/8/7K w - - 2 2`), a 1-step diagonal move (`c6` to `b5` or `d7`) can reduce one dimension from 2 to 1 while increasing the other from 2 to 3 (changing size from $3 \times 3 = 9$ to $2 \times 4 = 8$, which is still smaller, and creating two tied one-line cages of size 8).
   - *Classification:* Clear once the quadrant geometry of a queen quarter cage is verified.

---

## 6. Implementation Plan (for Next Turn in First-Reading Stage)

In the immediately following turn of this first-reading stage (before any exhaustive measurement or author access), we will implement the independent move selector and complete the remaining first-reading deliverables:

1. **Independent Python Implementation (`/work/kqk.py`):**
   - Use `/work/chess` (`python-chess` 1.11.2) strictly for board representation, legal move generation, and checkmate/stalemate detection.
   - Represent method state (`MethodState`) explicitly:
     - `phase`: current phase (`ZERO_A`, `ZERO_B`, `ONE`, `TWO`, `THREE`, `FOUR`, `FIVE`, or ` uninitialized/initial`).
     - `next_rule`: optional rule label (`ZB3`, `ZB4`, `B1`, `R1`, `L1`, `M1`, etc.) when the previous rule's continuation names a specific rule ("continue with X"), versus `proceed_to_phase` when the continuation says "proceed to phase Y".
     - `starting_corner`: `Black's starting corner` remembered in Phase zero B.
   - Implement exact geometric predicates matching *The words*:
     - `king_distance(sq1, sq2)`, `in_opposition(wk, bk)`, `guarded_by_wk(sq, wk)`, `attacked_by_bk(sq, bk)`, `is_knight_distance(sq1, sq2)`.
     - `get_queen_quarter_cage(board)`: checks all four corners (`a8, h8, a1, h1`) for the rectangular block `[corner, wq]`, verifying BK is in the block not on Q's rank/file, WK is outside the block, and Q is not at knight distance from the corner. Returns the cage descriptor (`corner`, `size`, `interior_ranks`, `interior_files`, `is_one_rank`, `is_one_file`, `is_one_line`, `is_final`, `shrink_targets`, `cage_lock_square`, `support_mating_square`, `mating_square`).
   - Implement each phase and rule (`ZA1`, `ZB1`–`ZB5`, `B1`–`B4`, `A1`, `R1`–`R4`, `L1`–`L3`, `M1`–`M2`) returning:
     - `selecting_rule`: the rule ID that selected the move(s).
     - `candidates`: the complete list of all legal moves allowed by the rule's wording (preserving all ties, without filtering `*`-marked rules to a single move).
     - `next_state_fn`: function computing the updated `MethodState` after a chosen White move and subsequent Black reply, and flagging any instruction-gap failure (if a phase/rule continuation fails to supply any candidate move) or DEEP RED continuation mismatch (if a rule with "Then after any Black move, continue/proceed..." delivers immediate checkmate).
   - Provide a clean CLI runner command to inspect candidate moves for a FEN + state or play out complete traced games.

2. **Complete Sample Games (`/work/games.md`):**
   - Generate and document 3 to 5 complete games from chosen starting positions exercising:
     - Phase zero A / zero B (including `ZB1` and `ZB2` $\to$ `ZB3` $\to$ `ZB4` $\to$ `ZB5`),
     - Full progression through Phases one, two, three, four, and five (`B1`/`B2`/`B3`/`B4` $\to$ `A1` $\to$ `R1`–`R4` $\to$ `L1`–`L3` $\to$ `M1`–`M2`),
     - Tied choices (including Finding F1's `R1` tie and `R3`/`B1`/`ZB4` ties),
     - Edges, corners, stalemate risks, and long resistive Black defences (explaining how Black's replies are chosen).
   - Record before each White move: FEN, chosen move (and any tied alternatives), selecting rule, and remembered state.

3. **Human Usability Predictions (`/work/usability.md`):**
   - For each phase, document the mental checks, geometric calculations, and remembered facts required of a human player, their cognitive difficulty, plausible human errors, and simpler equivalent rule wordings, explicitly marking every statement as a prediction.
