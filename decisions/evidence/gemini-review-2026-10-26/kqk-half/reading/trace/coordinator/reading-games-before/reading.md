# First Reading: KQK Half-Board (`instructions.md`)

## 1. Rule Account

### General Execution Rules and Method Memory

- **Starting / Phase progression:**
  - Quote: *"Start with the first phase. Enter a phase if its entry condition holds; otherwise skip it."*
  - Quote: *"Phases go forward only. Once you leave or skip a phase, never return to it."*
  - Quote: *"Check a phase's entry condition when starting the method or when told to proceed to that phase. When told to proceed to a phase, enter it only if its entry condition holds; otherwise continue to the next phase and apply the same check."*
- **Named rule continuation:**
  - Quote: *"When an instruction names a rule, continue at that rule without rechecking a phase's entry condition. This applies both within a phase and when continuing in a later phase. From there, check the rules in order and use the first one that supplies a candidate."*
- **Entering a phase and tie handling:**
  - Quote: *"On entering a phase, check its rules in order and use the first one that supplies a candidate. If it supplies several candidates, any may be chosen."*
- **Single-move marker (`*`) and Exit state:**
  - Quote: *"(*) When this instruction applies, it allows exactly one move. This describes positions reached by following the method and adds no check for the player."*
  - Quote: *"**Exit state** describes the position when a phase is left: after Black's reply to the phase's last White move, or at mate. It adds no check for the player."*
- **Memory model across the method:**
  - `current_phase`: Which phase White is currently in (`ZA`, `ZB`, `Phase1`, `Phase2`), or whether White is starting the method / proceeding to a phase.
  - `next_rule`: Which specific rule to start checking from on the next White turn when a rule specifies *"continue with <rule>"*, or `proceed_to_phase_two` when a rule specifies *"proceed to phase two"*.
  - `starting_corner` (Phase Zero B): *"The corner occupied by Black's king when phase zero B begins. Remember it throughout that phase."*
  - `play_direction` (Phase Two): *"Before your first move in this phase, select the playing direction ... Keep the chosen rank or file play."*

---

### Phase Zero A: Corner Opposition

- **Entry condition:**
  - Quote: *"**Enter if:** Black's king is in a corner and the kings are in opposition."*
- **Memory read/set:**
  - Reads board state only. Sets no persistent phase memory (terminal move).
- **Exit state:**
  - Quote: *"**Exit state:** mate."*

#### Rule ZA1 — Corner opposition mate
- **Single-move vs. Choice:** Choice allowed (not marked with `*`; says *"Play any mate in one"*).
- **Condition:** Implicitly holds whenever Phase Zero A is entered and a legal move delivers checkmate.
  - Quote: *"**ZA1 Corner opposition mate.** Play any mate in one."*
- **Candidate set & ties:** All legal White moves that immediately checkmate Black. Any may be chosen (*"Play any mate in one"* / *"If it supplies several candidates, any may be chosen"*).
- **Memory read/set:** None.
- **Result / Continuation:** Immediate checkmate (no subsequent Black move or continuation).

---

### Phase Zero B: Corner Finish

- **Entry condition:**
  - Quote: *"**Enter if:** Black's king is in a corner and our queen is at knight distance from Black."*
  - (Reached only if Phase Zero A was skipped because its entry condition did not hold.)
- **Memory read/set on entry:**
  - Sets `starting_corner` = the corner square (`a8`, `h8`, `a1`, or `h1`) occupied by Black's king on phase entry.
  - Quote: *"**Black's starting corner.** The corner occupied by Black's king when phase zero B begins. Remember it throughout that phase."*
  - Quote: *"Remember Black's starting corner throughout this phase."*
- **Exit state:**
  - Quote: *"**Exit state:** mate."*

#### Subgroup: Prepare the final cage
- Quote: *"Use the cage lock squares for Black's starting corner."*

##### Rule ZB1 — Create the final cage
- **Single-move vs. Choice:** Marked with `*` (*"allows exactly one move"* claim).
- **Condition & Candidate set:**
  - Quote: *"**ZB1 Create the final cage.** * If the queen can move to a cage lock square for Black's starting corner, creating the final cage, do so - Then after any Black move, continue with ZB5."*
  - Candidate set: Legal queen moves to either of the two cage lock squares listed in the table for `starting_corner` such that the resulting position has a **final cage** (with corner = `starting_corner`, i.e., a queen quarter cage with corner `starting_corner` and the queen on a cage lock square of `starting_corner`: Black's king is in the block `[queen_sq, starting_corner]` not on the queen's rank or file, White's king is outside the whole block, and the queen is not a knight's move from `starting_corner`).
  - Tie handling: General rule (*"If it supplies several candidates, any may be chosen"*), though marked `*` claiming at most/exactly one move when applicable.
- **Memory read/set:** Reads `starting_corner`; sets next rule pointer to `ZB5`.
- **Continuation:** *"Then after any Black move, continue with ZB5."*

##### Rule ZB2 — Prepare the queen
- **Single-move vs. Choice:** Marked with `*` (*"allows exactly one move"* claim).
- **Condition & Candidate set:**
  - Quote: *"**ZB2 Prepare the queen.** * Move the queen to the square two diagonal steps inward from Black's starting corner - Then after any Black move, continue with ZB3."*
  - Target square is `c6` (for `a8`), `f6` (for `h8`), `c3` (for `a1`), or `f3` (for `h1`).
  - Candidate set: The legal queen move to that target square (if legal).
- **Memory read/set:** Reads `starting_corner`; sets next rule pointer to `ZB3`.
- **Continuation:** *"Then after any Black move, continue with ZB3."*

##### Rule ZB3 — Create the final cage
- **Single-move vs. Choice:** Marked with `*` (*"allows exactly one move"* claim).
- **Condition & Candidate set:**
  - Quote: *"**ZB3 Create the final cage.** * If the queen can move to a cage lock square for Black's starting corner, creating the final cage, do so - Then after any Black move, continue with ZB5."*
  - Identical wording and candidate definition to ZB1.
- **Memory read/set:** Reads `starting_corner`; sets next rule pointer to `ZB5`.
- **Continuation:** *"Then after any Black move, continue with ZB5."*

##### Rule ZB4 — Prepare with the king
- **Single-move vs. Choice:** Marked with `*` (*"allows exactly one move"* claim).
- **Condition & Candidate set:**
  - Quote: *"**ZB4 Prepare with the king.** * Move our king one square along its file towards the queen's rank, or along its rank towards the queen's file - Then after any Black move, continue with ZB3."*
  - Candidate set: Legal moves of White's king one square along its current file reducing rank distance to the queen's rank, OR one square along its current rank reducing file distance to the queen's file.
- **Memory read/set:** Sets next rule pointer to `ZB3`.
- **Continuation:** *"Then after any Black move, continue with ZB3."*

#### Subgroup: Mate from the final cage
- Quote: *"The queen quarter cage here is the final cage."*
- Quote: *"Use the support mating square and mating square from the table row matching the cage lock square our queen stands on."*

##### Rule ZB5 — Reach the support mating square
- **Single-move vs. Choice:** Choice allowed (not marked with `*`).
- **Condition & Candidate set:**
  - Quote: *"**ZB5 Reach the support mating square.** If our king is not on the support mating square, move it to an available square outside the queen quarter cage with the smallest king distance to the support mating square - Then after any Black move, continue with ZB5."*
  - Condition: White's king is not currently on the support mating square (from the table row matching the cage lock square the queen stands on).
  - Candidate set: Among all legal king moves (`available square` for our king) whose destination square is strictly outside the rectangular block `[queen_sq, corner]`, select those that minimize Chebyshev distance (`king distance`) to the support mating square. Any tied move may be chosen.
- **Memory read/set:** Reads table row for the queen's current cage lock square (and `starting_corner` / final cage corner); sets next rule pointer to `ZB5`.
- **Continuation:** *"Then after any Black move, continue with ZB5."*

##### Rule ZB6 — Mate
- **Single-move vs. Choice:** Marked with `*` (*"allows exactly one move"* claim).
- **Condition & Candidate set:**
  - Quote: *"**ZB6 Mate.** * Move the queen to the mating square. This is mate."*
  - Reached when ZB5 does not apply (our king is on the support mating square).
  - Candidate set: Legal queen move to the `mating square` from the table row matching the cage lock square the queen stands on (`b7`, `g7`, `b2`, or `g2`).
- **Memory read/set:** Reads table row for the queen's current cage lock square; terminal move.
- **Result / Continuation:** *"This is mate."*

---

### Phase One: Build a Half Cage

- **Entry condition:**
  - Quote: *"**Enter if:** there is no half cage."*
  - (Reached only if Phase Zero A and Phase Zero B were not entered on turn 1.)
- **Memory read/set:**
  - Sets `current_phase = Phase1` upon entry.
- **Exit state:**
  - Quote: *"**Exit state:** a half cage, or checkmate."*

#### Rule B1 — Half cage now
- **Single-move vs. Choice:** Choice allowed (not marked with `*`; explicitly allows choice between smallest rank cage and smallest file cage, or tied squares producing the same minimum depth).
- **Condition & Candidate set:**
  - Quote:
    > **B1 Half cage now.** First exclude queen destinations a knight's move from a corner if Black's king is in that corner or at king distance one from it.
    >
    > If the queen can make a half cage by moving to a remaining square that Black's king does not attack or that our king guards, then:
    > - If only rank cages can be made, make the smallest rank cage.
    > - If only file cages can be made, make the smallest file cage.
    > - If both rank and file cages can be made, make either the smallest rank cage or the smallest file cage.
    >
    > Then if this move produces mate, we are finished. Otherwise, after any Black move, proceed to phase two.
  - Step 1 (Corner-knight exclusion): For each of the 4 board corners (`a1`, `a8`, `h1`, `h8`), if Black's king has Chebyshev distance $\le 1$ to that corner (`in that corner or at king distance one from it`), exclude all squares at knight's move distance $(1,2)$ or $(2,1)$ from that corner.
  - Step 2 (Safety filter): Consider legal queen moves to remaining squares `sq` such that either `sq` is not attacked by Black's king ($d_{\infty}(sq, K_B) > 1$) OR `sq` is guarded by White's king ($d_{\infty}(sq, K_W) == 1$).
  - Step 3 (Half-cage creation and minimization):
    - A move to `sq` makes a **rank cage** if `K_B` and `K_W` lie on strictly opposite sides of `rank(sq)`; its depth is the number of ranks on `K_B`'s side of `rank(sq)`.
    - A move to `sq` makes a **file cage** if `K_B` and `K_W` lie on strictly opposite sides of `file(sq)`; its depth is the number of files on `K_B`'s side of `file(sq)`.
    - Let $R$ be the set of filtered moves that create a rank cage, and $R_{\min} \subseteq R$ those minimizing rank-cage depth.
    - Let $F$ be the set of filtered moves that create a file cage, and $F_{\min} \subseteq F$ those minimizing file-cage depth.
    - If $R \neq \emptyset$ and $F = \emptyset$, candidates are $R_{\min}$.
    - If $F \neq \emptyset$ and $R = \emptyset$, candidates are $F_{\min}$.
    - If $R \neq \emptyset$ and $F \neq \emptyset$, candidates are $R_{\min} \cup F_{\min}$ (*"make either the smallest rank cage or the smallest file cage"* — see also Findings/Wording Points regarding moves that simultaneously create both a rank cage and a file cage).
- **Memory read/set:** Sets transition to *"proceed to phase two"* (unless the move delivers mate).
- **Result / Continuation:** *"Then if this move produces mate, we are finished. Otherwise, after any Black move, proceed to phase two."*

#### Rule B2 — Enter an empty edge line
- **Single-move vs. Choice:** Choice allowed (not marked with `*`; says *"move it to any such square"*).
- **Condition & Candidate set:**
  - Quote: *"**B2 Enter an empty edge line.** If the queen is not on an empty edge line and can move to an empty edge line where the black king does not attack it, move it to any such square - Then after Black's move, if there is a half cage, proceed to phase two. Otherwise, continue with B1."*
  - Condition: The queen does not currently stand on any `empty edge line` (an outer line—rank 1, rank 8, file a, or file h—with neither king standing on it), and there is at least one legal queen move to a square on an `empty edge line` that is not attacked by Black's king.
  - Candidate set: All legal queen moves to a square `sq` such that `sq` lies on at least one `empty edge line` and `sq` is not attacked by Black's king. (See Findings/Wording Points on whether a corner square at the intersection of an empty edge line and a non-empty edge line counts as *"on an empty edge line"*).
- **Memory read/set:** Sets a conditional continuation after Black's reply: if a half cage exists after Black's move, proceed to Phase Two; otherwise continue with `B1`.
- **Continuation:** *"Then after Black's move, if there is a half cage, proceed to phase two. Otherwise, continue with B1."*

#### Rule B3 — Go to a corner
- **Single-move vs. Choice:** Choice allowed by general rule if multiple corners are reachable and unattacked (not marked with `*`).
- **Condition & Candidate set:**
  - Quote: *"**B3 Go to a corner.** The queen is not in a corner: move it to a corner where the black king does not attack it - Then after any Black move, continue with B1."*
  - Condition: The queen is not currently on `a1`, `a8`, `h1`, or `h8`, and can legally move to at least one corner not attacked by Black's king.
  - Candidate set: All legal queen moves to a corner square (`a1`, `a8`, `h1`, `h8`) not attacked by Black's king.
- **Memory read/set:** Sets next rule pointer to `B1`.
- **Continuation:** *"Then after any Black move, continue with B1."*

#### Rule B4 — Go to another corner
- **Single-move vs. Choice:** Choice allowed by general rule if multiple corners are reachable and unattacked (not marked with `*`).
- **Condition & Candidate set:**
  - Quote: *"**B4 Go to another corner.** Move the queen to another corner where the black king does not attack it - Then after any Black move, continue with B1."*
  - Condition: Reached when B1–B3 do not apply (the queen is already in a corner).
  - Candidate set: All legal queen moves to a corner square (`a1`, `a8`, `h1`, `h8`) not attacked by Black's king.
- **Memory read/set:** Sets next rule pointer to `B1`.
- **Continuation:** *"Then after any Black move, continue with B1."*

---

### Phase Two: Shrink the Half Cage and Mate

- **Entry condition:**
  - Quote: *"**Enter if:** there is a half cage."*
- **Exit state:**
  - Quote: *"**Exit state:** mate."*
- **Direction Selection & Memory (`Select rank or file`):**
  - Quote:
    > Before your first move in this phase, select the playing direction:
    > - If only a rank cage exists, choose rank play.
    > - If only a file cage exists, choose file play.
    > - If both half cages exist, choose either direction.
    >
    > Keep the chosen rank or file play. On the same turn, follow the rank or file instructions below and make a move.
  - Sets `play_direction` $\in \{\text{rank}, \text{file}\}$ before the first move in Phase Two and preserves it for the remainder of Phase Two. When both a rank cage and a file cage exist on entry to Phase Two, both directions are permitted choices; a selector returning all permitted candidates must evaluate both `rank` and `file` branches on that first turn (tagging each candidate with the chosen `play_direction` memory).

#### Rank Instructions (`play_direction == rank`)

##### Rule FR1 — Tighten the half cage
- **Single-move vs. Choice:** Choice allowed (not marked with `*`; multiple moves along the target rank may achieve the same minimum depth).
- **Condition & Candidate set:**
  - Quote: *"**FR1 Tighten the half cage.** If the queen can tighten the rank cage by moving to an unattacked square, without moving to knight distance from Black when Black is in a corner, do so as far as possible. Diagonal queen moves are allowed - Then after any Black move, continue with FR1."*
  - Condition & Candidates: Legal queen moves (along a file or diagonal; moving along a rank does not change depth) to a square `sq` such that:
    1. After the move, a **rank cage** exists (`K_B` and `K_W` are on strictly opposite sides of `rank(sq)`) with depth strictly less than the current rank cage depth (`tighten the rank cage`);
    2. `sq` is not attacked by Black's king ($d_{\infty}(sq, K_B) > 1$);
    3. If `K_B` is currently in a corner (`a1`, `a8`, `h1`, `h8`), `sq` is not at knight distance from `K_B`.
    4. Among all moves satisfying (1)–(3), select those that minimize the resulting rank cage depth (*"do so as far as possible"*). Any tied move achieving the minimum resulting depth may be chosen.
- **Memory read/set:** Preserves `play_direction = rank`; sets next rule pointer to `FR1`.
- **Continuation:** *"Then after any Black move, continue with FR1."*

##### Rule FR2 — Half-cage tightening square attacked
- **Single-move vs. Choice:** Marked with `*` (*"allows exactly one move"* claim).
- **Condition & Candidate set:**
  - Quote: *"**FR2 Half-cage tightening square attacked.** * Moving the queen one square along its file towards Black would tighten the half cage, but that square is attacked: move the queen along its rank to the edge file farthest from the black king's file - Then after any Black move, continue with FR1."*
  - Condition: Let `step_sq` be the square one step from the queen along the queen's current file towards Black's king's rank. The condition holds if:
    1. Putting the queen on `step_sq` would form a rank cage of strictly smaller depth (i.e., `K_B`'s rank is strictly beyond `rank(step_sq)` from `K_W`'s side, so $|rank(Q) - rank(K_B)| \ge 2$), AND
    2. `step_sq` is attacked by Black's king ($d_{\infty}(step\_sq, K_B) \le 1$).
  - Candidate set: Move the queen along its current rank to the edge file (`a`-file or `h`-file) that maximizes $|file\_idx(edge) - file\_idx(K_B)|$. (Since $K_B$ is on files a–d or e–h, the farthest edge file is uniquely `h` if $K_B \in \{a,b,c,d\}$ and `a` if $K_B \in \{e,f,g,h\}$).
- **Memory read/set:** Preserves `play_direction = rank`; sets next rule pointer to `FR1`.
- **Continuation:** *"Then after any Black move, continue with FR1."*

##### Rule FR3 — Diagonal check
- **Single-move vs. Choice:** Marked with `*` (*"allows exactly one move"* claim).
- **Condition & Candidate set:**
  - Quote: *"**FR3 Diagonal check.** * If the kings stand in opposition on an edge file, Black's king is one square from a corner, and the queen is two squares diagonally inward from that corner, move the queen one square diagonally onto Black's rank, away from Black's file - Then after any Black move, continue with FR1."*
  - Condition:
    1. The kings stand in opposition on an edge file (`a`-file or `h`-file), with one square between them (and in rank play, *"In rank play the kings share a file"*);
    2. Black's king is at distance 1 from a corner `C` (and since $K_B$ is on an edge file and $K_W$ is on the same file two squares away, $K_B$ is on `a2`, `a7`, `h2`, or `h7` adjacent to corner `C` = `a1`, `a8`, `h1`, or `h8`);
    3. The queen stands on the square two steps diagonally inward from `C` (`c3`, `c6`, `f3`, or `f6`).
  - Candidate set: Move the queen one square diagonally onto `rank(K_B)`, away from `file(K_B)` (e.g., for $C=a8, K_B=a7, Q=c6$, move $Q$ to $d7$).
- **Memory read/set:** Preserves `play_direction = rank`; sets next rule pointer to `FR1`.
- **Continuation:** *"Then after any Black move, continue with FR1."*

##### Rule FR4 — Straight check
- **Single-move vs. Choice:** Marked with `*` (*"allows exactly one move"* claim).
- **Condition & Candidate set:**
  - Quote: *"**FR4 Straight check.** * If the kings stand in opposition, move the queen one square along its file onto Black's rank to check. A check on rank 1 or rank 8 is mate. If the check is on another rank, then after any Black move, continue with FR1."*
  - Condition: The kings stand in opposition (in rank play, sharing a file with one square between them; see Terms/Inferences on whether general opposition or rank-play opposition applies), and the queen can legally move one square along its current file onto Black's rank to give check.
  - Candidate set: The legal move of the queen one square along its file onto `rank(K_B)` giving check.
- **Memory read/set:** Preserves `play_direction = rank`; if not on rank 1 or 8, sets next rule pointer to `FR1`.
- **Result / Continuation:** *"A check on rank 1 or rank 8 is mate. If the check is on another rank, then after any Black move, continue with FR1."*

##### Rule FR5 — King approach
- **Single-move vs. Choice:** Marked with `*` (*"allows exactly one move"* claim).
- **Condition & Candidate set:**
  - Quote: *"**FR5 King approach.** * If our king is not on the king approach square, move it towards that square - Then after any Black move, continue with FR1."*
  - Definitions used:
    - **King approach square (rank play):** *"For rank play: defined only when Black is on the rank immediately next to the queen's rank. It lies on the rank immediately next to the queen's rank on our king's side, a knight's move from the black king, towards file h if Black is on files a-d, or towards file a if Black is on files e-h."*
    - **Moving our king towards a square:** *"Step towards it along the shared rank or file. If neither is shared, step diagonally, reducing both coordinate differences."*
  - Condition: The king approach square is defined (Black is on the rank immediately next to the queen's rank) and White's king is not currently on that square.
  - Candidate set: The single king step (orthogonal if sharing a rank or file with the king approach square, diagonal reducing both coordinate differences otherwise) towards the king approach square, if legal.
- **Memory read/set:** Preserves `play_direction = rank`; sets next rule pointer to `FR1`.
- **Continuation:** *"Then after any Black move, continue with FR1."*

##### Rule FR6 — Wait
- **Single-move vs. Choice:** Marked with `*` (*"allows exactly one move"* claim).
- **Condition & Candidate set:**
  - Quote: *"**FR6 Wait.** * Move the queen along its rank to the edge file farthest from the black king's file. If already there, move it one square inward instead - Then after any Black move, continue with FR1."*
  - Condition: Reached when FR1–FR5 do not supply a move.
  - Candidate set: Let `far_file` be the edge file (`a` or `h`) farthest from `file(K_B)`. If the queen is not on `far_file`, move the queen along its current rank to `(far_file, rank(Q))`. If the queen is already on `far_file`, move the queen one square inward along its current rank (`b`-file if on `a`-file, `g`-file if on `h`-file).
- **Memory read/set:** Preserves `play_direction = rank`; sets next rule pointer to `FR1`.
- **Continuation:** *"Then after any Black move, continue with FR1."*

#### File Instructions (`play_direction == file`)
The file instructions (`FF1` through `FF6`) are the exact rank/file transpose of `FR1` through `FR6`:
- **FF1 Tighten the half cage** (choice allowed): Legal queen moves (including diagonal) to an unattacked square tightening the file cage as far as possible, excluding squares at knight distance from Black when Black is in a corner; continue with `FF1`.
- **FF2 Half-cage tightening square attacked** (`*`): Moving the queen one square along its rank towards Black would tighten the half cage, but that square is attacked; move the queen along its file to the edge rank (`1` or `8`) farthest from Black's rank; continue with `FF1`.
- **FF3 Diagonal check** (`*`): Kings in opposition on an edge rank, Black's king one square from a corner, queen two squares diagonally inward from that corner; move queen one square diagonally onto Black's file, away from Black's rank; continue with `FF1`.
- **FF4 Straight check** (`*`): Kings in opposition; move queen one square along its rank onto Black's file to check. A check on the a-file or h-file is mate; if on another file, after any Black move continue with `FF1`.
- **FF5 King approach** (`*`): If our king is not on the file-play king approach square, move it towards that square; continue with `FF1`.
- **FF6 Wait** (`*`): Move the queen along its file to the edge rank (`1` or `8`) farthest from Black's rank, or if already there, one square inward (`rank 2` or `rank 7`) along its file; continue with `FF1`.

---

## 2. Terms

Every term that is undefined, defined in more than one way, or used differently from its definition:

1. **Opposition:**
   - Defined in two layers under *Distances and squares*:
     - Paragraph 1: *"**Opposition.** The kings share a rank or file with one square between them."*
     - Paragraph 2: *"In rank play the kings share a file; in file play they share a rank."*
   - In Phase Zero A (*"Black's king is in a corner and the kings are in opposition"*), neither rank play nor file play has been selected, so Paragraph 1 applies.
   - In Phase Two (`FR3`, `FR4`, `FF3`, `FF4`), White is in rank play or file play. In `FR3` (*"If the kings stand in opposition on an edge file"*), sharing a file is explicitly stated; in `FR4` (*"If the kings stand in opposition, move the queen one square along its file onto Black's rank to check"*), Paragraph 2 restricts *opposition* in rank play to sharing a file (with one rank between the kings), though moving the queen one square along its file onto Black's rank already requires Black's king to be one rank away from the queen.

2. **One-line cage / One-rank cage / One-file cage / Cage lock square of a one-line cage:**
   - Defined under *Queen quarter cages* and *Finishing squares*:
     - *"**One-line cage.** A queen quarter cage with exactly one interior rank or exactly one interior file. The queen's rank and file are not counted."*
     - *"**One-rank cage.** A one-line cage with exactly one interior rank."*
     - *"**One-file cage.** A one-line cage with exactly one interior file."*
     - *"**Cage lock square of a one-line cage.** For a one-rank cage, the cage lock square of its corner on the queen's rank. For a one-file cage, the one on the queen's file."*
     - *"**Support mating square.** The square in the table row of the one-line cage's cage lock square. It is a knight's move from the corner."*
   - **Unused / bypassed in the playing rules:** None of the playing rules (`ZA1`, `ZB1`–`ZB6`, `B1`–`B4`, `FR1`–`FR6`, `FF1`–`FF6`) ever mention `one-line cage`, `one-rank cage`, or `one-file cage`. Instead, `ZB1`/`ZB3` refer to *"`a cage lock square for Black's starting corner, creating the final cage`"* and *Mate from the final cage* says *"Use the support mating square and mating square from the table row matching the cage lock square our queen stands on."*
   - Furthermore, the definitions of *one-rank cage* and *one-file cage* overlap when a queen quarter cage has **both** one interior rank and one interior file (e.g., corner `a8`, queen on `c6`: interior rank is rank 7 and interior file is file b, so it has both one interior rank and one interior file; fortunately those definitions are never invoked by the playing rules).

3. **Final cage vs. `the queen quarter cage` in Phase Zero B:**
   - Defined under *Queen quarter cages*:
     - *"**Final cage.** A queen quarter cage with our queen on a cage lock square of its corner."*
   - Under *Mate from the final cage* (before `ZB5`), the text adds a local equivalence:
     - *"The queen quarter cage here is the final cage."*
   - However, a **queen quarter cage** by definition requires: *"when Black's king occupies a square of the block that is not on the queen's rank or file, our king is outside the whole block, and the queen is not a knight's move from the block's corner."*
   - What if `ZB5` is reached on the first turn of Phase Zero B when a final cage has **not** yet been created (or if our king is inside the block on turn 1 when `ZB1`–`ZB4` all fail)? See Findings below.

4. **Inward:**
   - Defined as: *"**Inward.** Away from the specified board edge or edges, towards the board's interior."*
   - Used in three contexts with slightly different implicit edge specifications:
     - *Mating square*: *"one step diagonally inward from the corner"* (away from both edges meeting at that corner, also given explicitly in the table).
     - `ZB2` / `FR3` / `FF3`: *"two diagonal steps inward from Black's starting corner"* / *"two squares diagonally inward from that corner"* (for `a8` -> `c6`, `h8` -> `f6`, `a1` -> `c3`, `h1` -> `f3`).
     - `FR6` / `FF6`: *"Move the queen along its rank to the edge file farthest from the black king's file. If already there, move it one square inward instead"* (here the specified edge is that farthest edge file in `FR6`, or farthest edge rank in `FF6`, and "one square inward" means one step along the queen's rank/file away from that edge file/rank, i.e., to file `b` from `a`, file `g` from `h`, rank `2` from `1`, or rank `7` from `8`).

5. **Attacked / Unattacked square:**
   - Not formally listed in *The words*, though *Square guarded by our king* is defined as *"A square next to our king, including diagonally."*
   - Used in `B1` (*"that Black's king does not attack or that our king guards"*), `B2`/`B3`/`B4` (*"where the black king does not attack it"*), `FR1`/`FF1` (*"to an unattacked square"*), and `FR2`/`FF2` (*"but that square is attacked"*). Since Black has only a king, an attacked square is unambiguously a square adjacent to Black's king ($d_{\infty}(\text{sq}, K_B) = 1$). Notice that in `FR1`/`FF1`, *"an unattacked square"* means strictly not attacked by Black's king ($d_{\infty}(\text{sq}, K_B) > 1$), even if guarded by White's king (unlike `B1`, which explicitly writes *"that Black's king does not attack or that our king guards"*).

6. **Smallest half cage / Tighten as far as possible:**
   - *Depth* is defined as the number of ranks (or files) on the black king's side, not counting the queen's rank (or file), and *"A smaller half cage has a smaller depth."*
   - *Tightening a half cage* is defined as *"Reducing its depth."*
   - In `FR1`/`FF1`, *"tighten the rank [file] cage ... as far as possible"* is not separately defined in *The words*, but from the definitions of *depth* and *smaller half cage* it means reducing the rank (or file) cage depth to the minimum depth achievable among valid tightening moves.

7. **On an empty edge line (at a corner square):**
   - *Empty edge line* is defined as: *"One of the four outer lines - rank 1, rank 8, the a-file or the h-file - with neither king standing on it."*
   - Each corner square (`a1`, `a8`, `h1`, `h8`) belongs to **two** outer lines (one edge rank and one edge file). If one of those two outer lines has a king on it and the other has neither king on it, is a queen on that corner *"on an empty edge line"* (for `B2`'s precondition *"If the queen is not on an empty edge line"*) and is moving to that corner *"moving to an empty edge line"*? Geometrically, a point lies on line $L$ if $p \in L$, so a corner square lies on an empty edge line whenever at least one of its two incident outer lines is an empty edge line. (Recorded in Wording Points and Findings below.)

---

## 3. Inferences

Points where an implementation must rely on an inference not explicitly stated in the text (categorized as **ordinary chess mechanics** vs. **method choice**):

1. **Legal moves only (`ordinary chess mechanics`):**
   - While *Available square* is defined as *"A square to which the named piece can legally move"* and used explicitly only in `ZB5`, all move instructions (`Move the queen...`, `Move our king...`, `if the queen can move...`) are inferred by ordinary chess mechanics to require chess-legal moves (sliding path unobstructed by either king, king not moving into check or adjacent to Black's king, destination not occupied by a friendly piece).

2. **Capturing the black king is impossible / queen cannot move onto Black's king (`ordinary chess mechanics`):**
   - In legal chess positions with White to move, Black is not already in check, so the queen never captures Black's king.

3. **Whether a half cage or final cage is evaluated in the position *after* the candidate queen move (`ordinary chess mechanics` / grammatical reading):**
   - In `ZB1`/`ZB3` (*"If the queen can move to a cage lock square for Black's starting corner, creating the final cage"*) and `B1` (*"If the queen can make a half cage by moving to a remaining square"*), and `FR1`/`FF1` (*"tighten the rank [file] cage by moving to an unattacked square"*), the existence and depth of the resulting cage are evaluated at the destination square `sq` (with the queen on `sq`).

4. **Whether `FR1`/`FF1` ("tighten the rank/file cage") requires a rank/file cage to exist *after* the move (`method reading`):**
   - Because *tightening a half cage* is defined as *reducing its depth*, and *depth* is defined for a rank cage or file cage (where Black's king and White's king are on strictly opposite sides of the queen's rank/file), a move tightens the rank (or file) cage only if the resulting queen position still has White's king and Black's king on strictly opposite sides of the queen's rank (or file) and has strictly smaller depth than before the move.

5. **Whether `FR2`/`FF2` ("Moving the queen one square along its file [rank] towards Black would tighten the half cage, but that square is attacked") checks geometric tightening regardless of legality of moving into attack (`method reading`):**
   - A queen can legally move to a square attacked by Black's king, so chess legality is not blocked by Black's king attacking the square; the condition checks whether the square one step along the queen's file (in `FR2`) or rank (in `FF2`) towards Black's king's rank/file would form a smaller-depth rank/file cage (i.e. Black's king is on the far side of that new rank/file, and that step is not blocked by White's king) AND that square is attacked by Black's king ($d_{\infty}(\text{step\_sq}, K_B) = 1$).

6. **How `FR4`/`FF4` ("If the kings stand in opposition, move the queen one square along its file [rank] onto Black's rank [file] to check") applies (`method reading`):**
   - In `FR4`, moving the queen one square along its file onto Black's rank is only possible when the queen's rank is adjacent to Black's king's rank ($|\text{rank}(Q) - \text{rank}(K_B)| = 1$), the target square `(file(Q), rank(K_B))` is a legal queen move, and placing the queen there delivers check to Black's king (i.e., `file(Q) != file(K_B)` and White's king is not between `(file(Q), rank(K_B))` and `K_B` on `rank(K_B)`).
   - Regarding *opposition* in `FR4`/`FF4`: under *The words*, *"In rank play the kings share a file; in file play they share a rank."* Thus in `FR4` (rank play), *opposition* means the kings share a file with one square between them ($|\text{rank}(K_W) - \text{rank}(K_B)| = 2, \text{file}(K_W) = \text{file}(K_B)$). In `FF4` (file play), *opposition* means the kings share a rank with one square between them.

7. **Tie-breaking when a rule marked `(*)` allows more than one move or zero moves (`prompt compliance`, no silent repair):**
   - As instructed by `prompt.md`, no tie-breaker or fallback is inferred when a `(*)` rule yields 0 moves or $>1$ moves: if it yields $>1$ moves, all permitted moves are returned and the `(*)` violation is recorded; if no rule in the active pass supplies a candidate, an explicit instruction-gap failure is raised/returned.

---

## 4. Findings

Below are the findings from the first reading and targeted local checks of the rules, organized by category. For each concrete position, we give the FEN, required method memory, selecting rule, exact instruction quotation, and a concrete line showing the behavior under the competing or literal readings.

### F1. Unused Definitions and Overlapping Sub-definitions in *Queen quarter cages* and *Finishing squares*
- **Exact quotation:**
  - *"**One-line cage.** A queen quarter cage with exactly one interior rank or exactly one interior file. The queen's rank and file are not counted."*
  - *"**One-rank cage.** A one-line cage with exactly one interior rank."*
  - *"**One-file cage.** A one-line cage with exactly one interior file."*
  - *"**Cage lock square of a one-line cage.** For a one-rank cage, the cage lock square of its corner on the queen's rank. For a one-file cage, the one on the queen's file."*
  - *"**Support mating square.** The square in the table row of the one-line cage's cage lock square. It is a knight's move from the corner."*
- **Finding:**
  1. None of the playing instructions (`ZA1`, `ZB1`–`ZB6`, `B1`–`B4`, `FR1`–`FR6`, `FF1`–`FF6`) ever reference *one-line cage*, *one-rank cage*, or *one-file cage*. Instead, `ZB1`/`ZB3` use *"a cage lock square for Black's starting corner, creating the final cage"*, and the *Mate from the final cage* header explicitly instructs: *"Use the support mating square and mating square from the table row matching the cage lock square our queen stands on."*
  2. Furthermore, when the queen stands on `c6` with Black's king in corner `a8` and White's king outside `a8..c6` (after `ZB2`), the block `a8..c6` has **both** one interior rank (rank 7) and one interior file (file b). If *Cage lock square of a one-line cage* were used to define the target of `ZB3`, it would be ambiguous whether `a8..c6` is a one-rank cage (selecting `d7`) or a one-file cage (selecting `b5`). Because `ZB3` instead tests which cage lock square for Black's starting corner creates the final cage after Black's reply (`1... Kb8` leaves `BK` on rank 8 so only `d7` creates a final cage; `1... Ka7` leaves `BK` on file a so only `b5` creates a final cage), the playing rules avoid this overlap.
- **Representative FEN & line:**
  - Starting FEN: `k7/8/1Q6/1K6/8/8/8/8 w - - 0 1`
  - Memory: `phase = ZB`, `starting_corner = a8`, `next_rule = entry`
  - Selecting rule: `ZB2` (`1. Qc6`), since `ZB1` cannot create a final cage (`WK` on `b5` blocks `Qb5` and is inside `[a8, b5]`). After `1. Qc6 Ka7`, the block `[a8, c6]` has one interior rank (7) and one interior file (b), and at `ZB3` (`next_rule = ZB3`), `Qd7+` is rejected because `BK = a7` lies on rank 7 (violating *Queen quarter cage*) while `Qb5` is blocked by `WK = b5`, so `ZB4` plays `2. Kc5`.

### F2. Restrictive vs. Non-restrictive Reading of *"creating the final cage"* in `ZB1` and `ZB3`
- **Exact quotation:**
  - *"**ZB1 Create the final cage.** * If the queen can move to a cage lock square for Black's starting corner, creating the final cage, do so - Then after any Black move, continue with ZB5."*
  - *"**ZB3 Create the final cage.** * If the queen can move to a cage lock square for Black's starting corner, creating the final cage, do so - Then after any Black move, continue with ZB5."*
  - *"**Final cage.** A queen quarter cage with our queen on a cage lock square of its corner."*
  - *"**Queen quarter cage.** ... We call such a block a queen quarter cage when Black's king occupies a square of the block that is not on the queen's rank or file, our king is outside the whole block, and the queen is not a knight's move from the block's corner."*
- **Finding:**
  - **Reading A (Implemented — restrictive condition):** *"creating the final cage"* is part of the condition of `ZB1` and `ZB3`: the queen move to a cage lock square is permitted only if the resulting position actually forms a *final cage* (meaning Black's king is inside the block and not on the queen's new rank or file, and White's king is strictly outside the block). Under Reading A, `ZB1` and `ZB3` always allow at most one move (`*` holds whenever the rule applies) and never create an invalid final cage.
  - **Reading B (Alternative — descriptive/non-restrictive participle):** If a reader treats *"creating the final cage"* as merely a commentary label and only checks whether the queen can legally move to a cage lock square (`d7` or `b5` for `a8`), then:
    1. In `k7/8/1Q6/K7/8/8/8/8 w - - 0 1` (`BK = a8, Q = b6, WK = a5`, memory: `phase = ZB, starting_corner = a8`), `ZB1` would play `1. Qb5` even though `WK = a5` is inside the block `[a8, b5]`, violating the definition of *Queen quarter cage* / *Final cage*.
    2. In `k7/8/2Q5/K7/8/8/8/8 b - - 1 1` after `1... Ka7` (`8/k7/2Q5/K7/8/8/8/8 w - - 2 2`, memory: `phase = ZB, starting_corner = a8, next_rule = ZB3`), from `c6` the queen can legally move to **both** `d7` and `b5` (`2. Qd7+` and `2. Qb5`), violating the `(*)` single-move claim on `ZB3` and failing to form a quarter cage (`2. Qd7+` puts the queen on Black's rank 7; `2. Qb5` has `WK = a5` inside the block).

### F3. Corner Square on One Empty Edge Line and One Occupied Edge Line in `B2` vs. `B4`
- **Exact quotation:**
  - *"**Empty edge line.** One of the four outer lines - rank 1, rank 8, the a-file or the h-file - with neither king standing on it."*
  - *"**B2 Enter an empty edge line.** If the queen is not on an empty edge line and can move to an empty edge line where the black king does not attack it, move it to any such square - Then after Black's move, if there is a half cage, proceed to phase two. Otherwise, continue with B1."*
  - *"**B4 Go to another corner.** Move the queen to another corner where the black king does not attack it - Then after any Black move, continue with B1."*
- **Finding:**
  - A corner square (`a1`, `a8`, `h1`, `h8`) lies at the intersection of two outer lines. When one of those two outer lines has a king on it and the other has neither king on it:
    - **Reading A (Implemented — standard set membership):** A square is *"on an empty edge line"* if it belongs to at least one outer line that has neither king standing on it. Under Reading A, any queen standing in a corner in a legal White-to-move position is always on at least one empty edge line (because if both incident edge lines contained kings, the queen in the corner would already be giving check to Black's king), so `B2` is skipped whenever the queen is in a corner, making `B4` reachable on positions where `Q` is in a corner and `B1` supplies no move.
    - **Reading B (Alternative — both incident edge lines required empty at a corner, or only non-corner edge squares):** If a queen at a corner `C` is treated as *not* on an empty edge line whenever one of `C`'s two outer lines contains a king, then `B2` intercepts every such position before `B4` can be reached.
- **Concrete FEN & line:**
  - FEN: `QK6/3k4/8/8/8/8/8/8 w - - 0 1` (`BK = d7, WK = b8, Q = a8`)
  - Memory: `phase = Phase1, next_rule = entry`
  - Here `B1` supplies no move (`BK = d7` and `WK = b8` have no rank between ranks 7 and 8, and only file `c` between files `b` and `d`; from `a8`, `c8` is blocked by `WK = b8` and `c6` is attacked by `BK = d7` and unguarded).
  - Outer lines: Rank 8 has `WK = b8` (not empty), while File `a`, File `h`, and Rank 1 have neither king (empty).
  - Under Reading A, `Q = a8` is on File `a` (an empty edge line), so `B2` is skipped, `B3` is skipped (`Q` is in a corner), and **`B4`** selects `1. Qa1` or `1. Qh1` (continuing with `B1` after Black's move).
  - Under Reading B, if `a8` were deemed not on an empty edge line because Rank 8 is occupied by `WK = b8`, **`B2`** would fire instead and allow any unattacked move along File `a` or the `a8-h1` diagonal (`1. Qa7, Qa6, Qa5, Qa4, Qa3, Qa2, Qa1, Qe4, Qf3, Qg2, Qh1`).

### F4. Multi-Direction Candidates and Dual-Cage Moves in `B1` and Phase Two Entry
- **Exact quotation:**
  - Rule `B1`:
    > - If only rank cages can be made, make the smallest rank cage.
    > - If only file cages can be made, make the smallest file cage.
    > - If both rank and file cages can be made, make either the smallest rank cage or the smallest file cage.
  - Phase Two (`Select rank or file`):
    > Before your first move in this phase, select the playing direction:
    > - If only a rank cage exists, choose rank play.
    > - If only a file cage exists, choose file play.
    > - If both half cages exist, choose either direction.
    >
    > Keep the chosen rank or file play. On the same turn, follow the rank or file instructions below and make a move.
- **Finding:**
  1. **Union vs. global minimum in `B1`:** When both rank cages and file cages can be made in `B1`, *"make either the smallest rank cage or the smallest file cage"* literally permits the union $R_{\min} \cup F_{\min}$ (any move achieving the minimum possible rank-cage depth, or any move achieving the minimum possible file-cage depth), even when $\min_{R} \text{depth} \neq \min_{F} \text{depth}$. An alternative reading that restricts candidates to $\min(\min_R \text{depth}, \min_F \text{depth})$ would drop the larger-depth direction's moves.
  2. **Move in `B1` creating a smallest cage in one direction and a non-smallest cage in the other direction, followed by Phase Two direction choice:** Suppose a move $m \in R_{\min}$ in `B1` creates the smallest rank cage (say depth 1), and simultaneously places the queen on a file between the two kings, thereby also creating a file cage of larger depth (say depth 5). When Phase Two begins after Black's reply, *"If both half cages exist, choose either direction"* allows choosing **file play** even though `B1` selected $m$ only because it was the smallest *rank* cage.
  3. **Phase Two entry with both cages:** When entering Phase Two on a position where both a rank cage and a file cage exist, a complete candidate selector must evaluate **both** `play_direction = rank` (`FR1`–`FR6`) and `play_direction = file` (`FF1`–`FF6`) on that first turn in Phase Two, returning the union of candidates together with their respective remembered `play_direction`.
- **Concrete FEN & line:**
  - FEN: `k7/8/8/3K4/8/8/8/7Q w - - 0 1` (`BK = a8, WK = d5, Q = h1`)
  - Memory: `phase = Phase1, next_rule = entry` (on Turn 1)
  - In `B1`, `b6` and `c7` are excluded (knight moves from `a8`).
    - Smallest rank cage: moving `Q` to rank 7 (`h1 -> h7` or `h1 -> b7`, depth 1). Notice `1. Qb7#` is immediate checkmate, whereas `1. Qh7` creates only a rank cage of depth 1, and what about `1. Qc6`? `c6` creates **both** a rank cage (depth 2) and a file cage (depth 2).
    - Smallest file cage: moving `Q` to file `b` (`h1 -> b1` or `h1 -> b7`, depth 1).
  - For a pure Phase Two entry with both cages:
    - FEN: `k7/8/2Q5/3K4/8/8/8/8 w - - 0 1` (`BK = a8, Q = c6, WK = d5`)
    - Memory: `phase = Phase2, next_rule = entry, play_direction = unset`
    - Both a rank cage (depth 2, ranks 7–8) and a file cage (depth 2, files a–b) exist.
    - If `play_direction = rank` is chosen: `FR1` tightens the rank cage to rank 7 via `1. Qd7` or `1. Qc7`? No, `c7` is excluded (*"without moving to knight distance from Black when Black is in a corner"*), so `FR1` allows `1. Qd7` (diagonal) or wait: `b7` is attacked by `a8`, so **`1. Qd7`** is the unique `FR1` move!
    - If `play_direction = file` is chosen: `FF1` tightens the file cage to file `b` (excluding `b6` at knight distance from `a8` and `b7` attacked by `a8`), so **`1. Qb5`** is the unique `FF1` move!

### F5. Examination of Prompt Focus Cases: Arrival on a Target, Already Occupying It, Tied Choices, and Goal Reached by Black's Reply
- **Arrival on a target (`ZB5`, `FR5`, `FF5`):**
  - In `ZB5` (*"If our king is not on the support mating square, move it to an available square outside the queen quarter cage with the smallest king distance to the support mating square - Then after any Black move, continue with ZB5"*), when White's king steps **onto** the support mating square (distance $0$), the continuation still loops back to `ZB5` after Black's reply rather than jumping directly to `ZB6`. Only on the next White turn does `ZB5`'s precondition (*"If our king is not on the support mating square"*) evaluate to false and advance to `ZB6 Mate`.
  - Concrete example: `k7/8/1Q1K4/8/8/8/8/8 w - - 0 1` (`phase = ZB, starting_corner = a8`): `1. Qb5` (`ZB1`) `Ka7 2. Kc7` (`ZB5`, arriving on support mating square `c7`, continuation `continue with ZB5`) `Ka8 3. Qb7#` (`ZB5` skipped because `WK` now occupies `c7`; `ZB6` mates).
  - Similarly, in `FR5` / `FF5` (*"If our king is not on the king approach square, move it towards that square - Then after any Black move, continue with FR1 [FF1]"*), arriving on the king approach square continues with `FR1`/`FF1` after Black's move.
- **Already occupying a target (`ZB1`–`ZB5`, `B2`–`B4`, `FR5`–`FR6`, `FF5`–`FF6`):**
  - In `k7/2K5/1Q6/8/8/8/8/8 w - - 0 1` (`BK = a8, WK = c7, Q = b6`), `WK` already occupies the support mating square `c7` on entry to Phase Zero B. Turn 1 `ZB1` plays `1. Qb5 Ka7`; on Turn 2 at `ZB5`, `WK` is already on `c7`, so `ZB5` is skipped and `ZB6` plays `2. Qb7#`.
  - In `k7/8/1Q6/1K6/8/8/8/8 w - - 0 1` (`BK = a8, WK = b5, Q = b6`), `WK` already occupies the cage lock square `b5`. `ZB1` cannot move `Q` to `b5`, so `ZB2` plays `1. Qc6`. If Black plays `1... Ka7`, `ZB3` still cannot move `Q` to `b5` (occupied by `WK`) or `d7` (same rank as `BK = a7`), so `ZB4` moves `WK` off the cage lock square (`2. Kc5`), allowing `ZB3` on Turn 3.
  - In `k7/2K5/8/8/8/8/8/1Q6 w - - 0 1` (`BK = a8, WK = c7, Q = b1`), Phase Two (file play) is entered on Turn 1 with `WK` already occupying the king approach square `c7`; `FF1`–`FF5` all fail to apply and `FF6 Wait` plays `1. Qb2` (since `Q = b1` already occupies the farthest edge rank 1, moving one square inward to `b2`).
- **Tied choices:**
  - Rules not marked `(*)` (`ZA1`, `ZB5`, `B1`, `B2`, `B3`, `B4`, `FR1`, `FF1`, plus Phase Two's initial direction choice when both cages exist) frequently allow multiple tied candidates:
    - `ZA1`: e.g., `k7/8/K7/8/8/8/8/1Q6 w - - 0 1` allows `1. Qb7#` and `1. Qb8#`.
    - `ZB5`: e.g., after `k7/8/1Q6/8/4K3/8/8/8 w - - 0 1` -> `1. Qb5 Ka7`, from `e4` White's king has Chebyshev distance 3 to `c7`, and both `2. Kd5` and `2. Ke5` (distance 2 to `c7`, outside `[a8, b5]`) tie for smallest king distance.
    - `FR1` / `FF1`: when tightening the cage along a rank/file and along a diagonal both reach the same new rank/file (e.g., `3k4/8/8/2Q5/8/3K4/8/8 w - - 0 1` in `FR1`: from `c5`, moving to rank 6 has unattacked squares `c6` along the file and `b6` along the diagonal, tying at depth 2).
- **Goal reached by Black's reply (`B2`, `ZB2`, `FR5`/`FR6`):**
  - In `B2`: e.g., `2k5/8/1K6/8/8/8/3Q4/8 w - - 0 1` (`BK = c8, WK = b6, Q = d2`): `B1` has no moves; `B2` allows `1. Qc1+` (to empty edge line rank 1, giving check on file `c`). Neither king was separated by the queen before Black's move (`BK = c8` is on the queen's file), but Black's forced reply `1... Kd8` (or `1... Kd7`) puts `BK` on file `d` opposite `WK = b6` (file `b`), so **the half cage is created by Black's reply**, triggering `B2`'s branch *"if there is a half cage, proceed to phase two"*.
  - In `B2` / `B3` when Black's reply creates corner opposition (`Phase Zero A`'s entry condition): e.g., `2KQ4/k7/8/8/8/8/8/8 w - - 0 1` (`BK = a7, WK = c8, Q = d8`): `B1` has no moves (`c8` blocks `b8`, `b6` is knight-excluded); `B2` allows `1. Qh8` (`d8h8`). If Black replies `1... Ka8`, Black's king is now in a corner (`a8`) in opposition to `WK = c8`. Because *"Phases go forward only. Once you leave or skip a phase, never return to it"*, White does **not** enter Phase Zero A (`ZA1`), but continues with `B1` (`2. Qb2`, making a depth-1 file cage).

---

## 5. Main Wording Points

At most three wording points that most affected confidence in implementing the method:

### Wording Point 1: *"creating the final cage"* in `ZB1` and `ZB3` (Clear after checking definitions, resolved in implementation)
- **Quoted phrase:**
  - *"**ZB1 Create the final cage.** * If the queen can move to a cage lock square for Black's starting corner, creating the final cage, do so - Then after any Black move, continue with ZB5."* (And identical wording in `ZB3`.)
- **Chosen reading:**
  - The participial clause *"creating the final cage"* is a required post-condition of the candidate move: the move to a cage lock square for `starting_corner` is valid only if the resulting position satisfies the definition of **Final cage** (and hence **Queen quarter cage**: Black's king is inside the block `[queen_sq, starting_corner]` and not on the queen's rank or file, White's king is outside the whole block, and the queen is not at knight distance from the corner).
- **Practical consequence of another reading:**
  - This was an actual interpretive check required during implementation. If *"creating the final cage"* were read as non-restrictive flavor text (checking only chess legality of moving the queen to `d7` or `b5` for corner `a8`), then:
    1. When White's king starts inside the target block (e.g., `WK = a5` with `BK = a8, Q = b6`), `ZB1` would play `1. Qb5` instead of `ZB2` (`1. Qc6`), leaving White's king inside the quarter cage.
    2. After `ZB2` (`1. Qc6`) and Black's reply (`1... Ka7` or `1... Kb8`), `ZB3` from `c6` would allow moving to *both* `d7` and `b5` (violating `*` and delivering an invalid check on Black's rank/file instead of locking the cage).
  - With the chosen reading, `ZB1`–`ZB6` are completely consistent and every `(*)` claim in Phase Zero B holds.

### Wording Point 2: *"If the queen is not on an empty edge line and can move to an empty edge line"* at a corner square in `B2` (Alternative listed for completeness; geometric reading is clear)
- **Quoted phrase:**
  - *"**Empty edge line.** One of the four outer lines - rank 1, rank 8, the a-file or the h-file - with neither king standing on it."*
  - *"**B2 Enter an empty edge line.** If the queen is not on an empty edge line and can move to an empty edge line where the black king does not attack it, move it to any such square"*
- **Chosen reading:**
  - Each of the four outer lines is evaluated independently; a square lies *"on an empty edge line"* if and only if at least one outer line containing that square has neither king standing on it.
- **Practical consequence of another reading:**
  - At a board corner (`a1`, `a8`, `h1`, `h8`), two outer lines meet. If one outer line contains a king and the other does not (e.g., `QK6/3k4/8/8/8/8/8/8 w - - 0 1`, where `Q = a8`, `WK = b8` occupies rank 8, and file `a` is empty), under the chosen reading `a8` lies on the empty `a`-file, so `B2` is skipped and `B4` (*"Go to another corner"*) is reached and plays `1. Qa1` or `1. Qh1`. Under an alternative reading where a corner is not considered "on an empty edge line" unless both of its outer lines are empty (or where corners are excluded from `B2` targets), `B2` would fire instead of `B4` on `QK6/3k4/8/8/8/8/8/8 w - - 0 1` (and would exclude corners like `a1` in `1k6/8/K7/Q7/8/8/8/8 w - - 0 1` from `B2`'s destinations).

### Wording Point 3: *"make either the smallest rank cage or the smallest file cage"* in `B1` (Alternative listed for completeness; literal union reading is clear)
- **Quoted phrase:**
  - *"- If both rank and file cages can be made, make either the smallest rank cage or the smallest file cage."*
- **Chosen reading:**
  - Let $R_{\min}$ be the set of valid `B1` queen moves that create a rank cage of minimum achievable rank-cage depth among valid `B1` rank-cage moves, and let $F_{\min}$ be the set of valid `B1` queen moves that create a file cage of minimum achievable file-cage depth among valid `B1` file-cage moves. When both $R_{\min}$ and $F_{\min}$ are non-empty, the permitted candidate set is $R_{\min} \cup F_{\min}$.
- **Practical consequence of another reading:**
  - If a reader instead required global depth minimization across both directions ($\min(d_r, d_f)$, i.e., keeping only whichever of $R_{\min}$ or $F_{\min}$ has the smaller depth number), roughly half of the two-direction choices in `B1` would be pruned whenever the minimum achievable rank depth and minimum achievable file depth differ. Similarly, if a move in $R_{\min}$ happens also to form a non-minimal file cage, excluding it on the grounds that its file cage is not minimal would shrink $R_{\min}$. The phrasing *"make either the smallest rank cage or the smallest file cage"* contrasts with *"make the smallest half cage"* and supports $R_{\min} \cup F_{\min}$.

---

## 6. Plan for Independent Implementation

In the next step of this first-reading stage, we will write an independent Python module (e.g., `kqk_selector.py`) using `/work/chess` (`python-chess` 1.11.2) strictly for board representation, legal move generation, attack/check queries, and terminal state detection (`is_checkmate`, `is_stalemate`, etc.):

1. **Explicit Method Memory (`MethodState`):**
   - Track `phase` (`None` at game start, `"ZA"`, `"ZB"`, `"Phase1"`, `"Phase2"`), `next_rule` (`None` when checking phase entry, or a specific rule ID such as `"ZB3"`, `"ZB5"`, `"B1"`, `"B2_post"`, `"FR1"`, `"FF1"`), `starting_corner` (for Phase Zero B), and `play_direction` (`"rank"` or `"file"` for Phase Two).
2. **Literal Rule Evaluators:**
   - Implement each phase entry check and each rule (`ZA1`, `ZB1`–`ZB6`, `B1`–`B4`, `FR1`–`FR6`, `FF1`–`FF6`) directly from its wording in `instructions.md`, returning **all** permitted `(move, selecting_rule, next_state, flags)` tuples (including all tied moves and both direction choices when Phase Two is entered with both cages).
3. **Diagnostic & Gap Reporting (No Silent Fallbacks):**
   - Flag any case where a `(*)` rule applies and returns $>1$ moves, or where a pass through a phase's rules returns $0$ moves (raising/returning an explicit `INSTRUCTION_GAP` result naming the phase/rule), or where a rule whose continuation specifies *"Then after any Black move, continue/proceed..."* produces an immediate terminal position (checkmate or stalemate) without explicit termination authorization in that rule.
4. **Controlled Game Traces (`games.md`), `usability.md`, and `access.md`:**
   - Generate 3–5 complete games from chosen starting positions exercising phase transitions, edges/corners, tied choices, stalemate avoidance, and long defence, then write `usability.md` and `access.md`.
