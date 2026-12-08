# First Reading and Rule Account: KRK Quarter-Board

This document records an independent first reading of `instructions.md` in accordance with `prompt.md` and `selector-interface.md`. No external sources, author materials, exhaustive state-space enumerations, or engine/tablebase searches were used.

---

## 1. Rule Account

### General Execution, Rule Selection, and Memory Model

- **Phase progression and entry checks:**
  > "Start with the first phase. Enter it only if its entry condition holds; otherwise proceed to the next phase. Whenever you proceed to a phase, including when a rule tells you to do so, check its entry condition. If it does not hold, proceed to the next phase and apply the same check."
- **Rule referrals bypass phase entry checks:**
  > "When an instruction refers you to a rule, resume checking at the rule you are referred to, without rechecking the phase's entry condition. This applies both within the current phase and when a rule in the current phase refers you to a rule in a later phase. From there, check the rules in order and use the first one that supplies a candidate."
- **Candidate selection and ties within a phase:**
  > "On entering a phase, check its rules in order and use the first one that supplies a candidate. If it supplies several candidates, any may be chosen."
- **Single-move (`*`) marker:**
  > "An instruction marked (*) allows exactly one move when it applies. This applies to positions reached by following the method and adds no check for the player."
  Per `prompt.md`, this marker is recorded as `one_move = True` and treated as a claim to test rather than a filter; every move permitted by the rule's wording is returned.
- **Manoeuvres:**
  > "A **manoeuvre** is a sequence of numbered White moves, with a Black reply between successive moves. Perform its steps in order before resuming the rule checks as instructed."
  > "The numbered steps in 3.2, 5.R2, 5.F2 and the rare corner start mate are the moves of a manoeuvre."
- **Remembered state (`memory`) across moves:**
  - At game start (`start_memory(board)`): initial state indicating phase-entry evaluation starting at Phase 1 (`("phase", 1)`), with no active manoeuvre and no locked Phase 4 squares.
  - Between moves (`after_reply(board, token)`):
    1. Whether White is mid-manoeuvre (and which rule/branch/step comes next, plus any square fixed by an earlier step), or
    2. Whether White was directed to **proceed to a phase** `P` (which checks entry conditions from phase `P` onward on `board` after Black's reply) vs. **continue with a specific rule** `R` (which resumes directly at rule `R` without rechecking the phase's entry condition), plus
    3. In Phase 4 (and when continuing from Phase 4 into `5.R1` / `5.F1`), the remembered lock squares / cage orientation fixed upon Phase 4 entry:
       > "Before deciding whether to enter phase four, identify the rook cage lock square and the king cage lock square for the current one-line quarter cage. These two squares define the target cage. If you enter phase four, use the same two lock squares and the target cage they define throughout the phase."

---

### Phase One: Connect King and Rook

- **Entry condition:**
  > "**Enter if:** our king and rook are not connected."
  Supporting definitions:
  > "**Connected.** Our rook is on a square guarded by our king."
  > "**Square guarded by our king.** A square next to our king, including diagonally."
- **Stated exit state:**
  > "**Exit state:** our king and rook connected, or checkmate."
- **Memory read on phase entry:** Reads that control is entering Phase 1 (`("phase", 1)`). When resumed via `1.4` (`"continue with 1.1"`), starts directly at `1.1` without rechecking Phase 1's entry condition.

#### Rule `1.1` — Rare corner start (delegates to *Rare corner start mate*)
- **Condition:**
  > "If Black's king is in a corner and the kings are in opposition, perform the rare corner start mate."
  Supporting definition:
  > "**Opposition.** The kings share a rank or file with one square between them."
- **Delegated task interpretation (*Rare corner start mate*):**
  > "Follow A if the kings share a file; follow B if the kings share a rank."
  Because Black's king is in a corner (`a1`, `a8`, `h1`, `h8`) and the kings are at distance 2 on a shared rank or file, exactly one of A (shared file `a` or `h`) or B (shared rank `1` or `8`) holds.
  - **Sub-branch A1 / B1 (three-move manoeuvre):**
    - Condition (A): `"If the rook is on the kings' file or an adjacent file, perform this three-move manoeuvre:"`
    - Condition (B): `"If the rook is on the kings' rank or an adjacent rank, perform this three-move manoeuvre:"`
    - **Step 1 (`Prepare rook waiting move`):** Marked `*` (claims one move).
      - A: `"1. **Prepare rook waiting move.** Move the rook to file c if the kings are on file a, or to file f if the kings are on file h. *"`
      - B: `"1. **Prepare rook waiting move.** Move the rook to rank 3 if the kings are on rank 1, or to rank 6 if the kings are on rank 8. *"`
      - Candidate set: All legal White rook moves landing on the specified file/rank.
      - Memory set & continuation: Remembers active manoeuvre `1.1` (branch A or B, step 2) for after Black's reply (`"2. **Rook waiting move.** After Black's reply, ..."`).
      - Selector fields: `rule = '1.1'`, `step = 1`, `one_move = True`, `expect = 'reply'` (resting on `"**1.1**"` + `"The numbered steps in ... the rare corner start mate are the moves of a manoeuvre"` + `"*"` + `"After Black's reply, ..."`).
    - **Step 2 (`Rook waiting move`):** Marked `*` (claims one move).
      - A: `"2. **Rook waiting move.** After Black's reply, move the rook one square along its file farther from Black's king's rank. If that would leave the board, move it one square the other way instead. *"`
      - B: `"2. **Rook waiting move.** After Black's reply, move the rook one square along its rank farther from Black's king's file. If that would leave the board, move it one square the other way instead. *"`
      - Candidate set: Legal White rook move of one square along the stated line in the stated direction (or opposite direction if off-board).
      - Memory set & continuation: Remembers active manoeuvre `1.1` (branch A or B, step 3) for after Black's reply (`"3. **Rank mate.** After Black's reply, ..."` / `"3. **File mate.** After Black's reply, ..."`).
      - Selector fields: `rule = '1.1'`, `step = 2`, `one_move = True`, `expect = 'reply'`.
    - **Step 3 (`Rank mate` / `File mate`):** Marked `*` (claims one move).
      - A: `"3. **Rank mate.** After Black's reply, move the rook onto Black's king's rank. This is mate. *"`
      - B: `"3. **File mate.** After Black's reply, move the rook onto Black's king's file. This is mate. *"`
      - Candidate set: Legal White rook move onto Black's king's rank (A) or file (B).
      - Memory set & continuation: None (game ends: `"This is mate."`).
      - Selector fields: `rule = '1.1'`, `step = 3`, `one_move = True`, `expect = 'mate'` (resting on `"This is mate."`).
  - **Sub-branch A2 / B2 (`Otherwise` immediate mate):** Marked `*` (claims one move).
    - Condition: `"Otherwise:"` (rook is not on the kings' file/rank or an adjacent file/rank).
    - Action (A): `"1. **Rank mate.** Move the rook onto Black's king's rank. This is mate. *"`
    - Action (B): `"1. **File mate.** Move the rook onto Black's king's file. This is mate. *"`
    - Candidate set: Legal White rook move onto Black's king's rank (A) or file (B).
    - Memory set & continuation: None (`"This is mate."`).
    - Selector fields: `rule = '1.1'`, `step = 1` (resting on `"The numbered steps in 3.2, 5.R2, 5.F2 and the rare corner start mate are the moves of a manoeuvre"` and the printed `"1."`; see Findings/Inferences for the `step = None` alternative under `selector-interface.md`), `one_move = True`, `expect = 'mate'` (resting on `"This is mate."`).

#### Rule `1.2` — Connect with a valid quarter cage
- **Move multiplicity:** Unmarked — allows a choice (`one_move = False`); ties broken freely (`"If it supplies several candidates, any may be chosen."`).
- **Condition & candidate set:**
  > "If the rook can move to a square guarded by our king so that there is a valid quarter cage, do so"
  All legal White rook moves to a square adjacent (orthogonally or diagonally) to White's king such that, in the resulting position after White's move, at least one board corner forms a **valid quarter cage** with the rook's new square.
- **Memory set & continuation:**
  > "- Then after any Black move, proceed to phase three."
  Sets memory to `("phase", 3)` so that after Black's reply, Phase 3's entry condition is checked (and if false, Phase 4's, etc.).
- **Selector fields:** `rule = '1.2'`, `step = None` (single-move rule), `one_move = False` (unmarked), `expect = 'reply'` (resting on `"Then after any Black move, proceed to phase three."`).

#### Rule `1.3` — Connect
- **Move multiplicity:** Unmarked — allows a choice (`one_move = False`); any candidate may be chosen.
- **Condition & candidate set:**
  > "If the rook can move to a square guarded by our king, do so"
  Checked only if `1.1` and `1.2` supplied no candidate. Returns all legal White rook moves to a square guarded by White's king.
- **Memory set & continuation:**
  > "- Then after any Black move, proceed to phase two."
  Sets memory to `("phase", 2)` (checks Phase 2's entry condition after Black's reply, advancing if false).
- **Selector fields:** `rule = '1.3'`, `step = None`, `one_move = False`, `expect = 'reply'` (resting on `"Then after any Black move, proceed to phase two."`).

#### Rule `1.4` — Prepare the connection
- **Move multiplicity:** Unmarked — allows a choice (`one_move = False`); any candidate may be chosen.
- **Condition & candidate set:**
  > "Move the rook to our king's file or an adjacent file, or to our king's rank or an adjacent rank, to a square not attacked by Black's king"
  Checked only if `1.1`–`1.3` supplied no candidate. Returns all legal White rook moves whose destination square `(f, r)` satisfies `(|f - kf| <= 1 or |r - kr| <= 1)` and `max(|f - bkf|, |r - bkr|) > 1` (not next to Black's king).
- **Memory set & continuation:**
  > "- Then after any Black move, continue with 1.1."
  Sets memory to `("rule", "1.1")` (resumes directly at rule `1.1` after Black's reply without rechecking Phase 1's entry condition).
- **Selector fields:** `rule = '1.4'`, `step = None`, `one_move = False`, `expect = 'reply'` (resting on `"Then after any Black move, continue with 1.1."`).

---

### Phase Two: Build a Valid Quarter Cage

- **Entry condition:**
  > "**Enter if:** there is no valid quarter cage."
  Supporting definitions:
  > "**Quarter cage.** Consider the rectangular blocks of board squares whose opposite corners are the rook's square and a board corner, including both. We call such a block a quarter cage when Black's king occupies a square of the block that is not on the rook's rank or file and our king is outside the whole block. The block's board corner is the quarter cage's corner."
  > "**Valid quarter cage.** A quarter cage that does not consist of two times two squares."
- **Stated exit state:**
  > "**Exit state:** a valid quarter cage, or checkmate."
- **Memory read on phase entry:** Reads `("phase", 2)` (or falls through from `("phase", 1)` when Phase 1's entry condition is false). When resumed via `2.3`'s `"Otherwise, continue with 2.1"`, reads `("rule", "2.1")` and starts at `2.1` without rechecking Phase 2's entry condition.

#### Rule `2.1` — Rare corner start (delegates to *Rare corner start mate*)
- **Condition:**
  > "If Black's king is in a corner and the kings are in opposition, perform the rare corner start mate."
- **Delegated task, candidate set, memory & continuation:** Identical to `1.1` (*Rare corner start mate* branches A and B), except the initiating rule is `2.1`. Every step in *Rare corner start mate* is marked `*` (claims one move).
- **Selector fields:**
  - Three-move manoeuvre (A1/B1):
    - Step 1: `rule = '2.1'`, `step = 1`, `one_move = True`, `expect = 'reply'` (resting on `"**2.1**"`, `"The numbered steps in ... the rare corner start mate are the moves of a manoeuvre"`, `"*"`, and `"After Black's reply, ..."`).
    - Step 2: `rule = '2.1'`, `step = 2`, `one_move = True`, `expect = 'reply'`.
    - Step 3: `rule = '2.1'`, `step = 3`, `one_move = True`, `expect = 'mate'` (resting on `"This is mate."`).
  - Single-move `Otherwise` branch (A2/B2):
    - `rule = '2.1'`, `step = 1` (resting on printed `"1."` and `"The numbered steps in ... the rare corner start mate are the moves of a manoeuvre"`; see Findings/Inferences for `step = None`), `one_move = True`, `expect = 'mate'` (resting on `"This is mate."`).

#### Rule `2.2` — Build a valid quarter cage
- **Move multiplicity:** Unmarked — allows a choice (`one_move = False`); any candidate may be chosen (`"If it supplies several candidates, any may be chosen."`).
- **Condition & candidate set:**
  > "If the rook can move to a square guarded by our king which builds a valid quarter cage, do so"
  Checked if `2.1` does not apply. Returns all legal White rook moves to a square guarded by White's king such that, after the move, a valid quarter cage exists.
- **Memory set & continuation:**
  > "- Then after any Black move, proceed to phase three."
  Sets memory to `("phase", 3)` (evaluates Phase 3's entry condition after Black's reply, advancing if false).
- **Selector fields:** `rule = '2.2'`, `step = None`, `one_move = False`, `expect = 'reply'` (resting on `"Then after any Black move, proceed to phase three."`).

#### Rule `2.3` — Step the rook off the shared line
- **Move multiplicity:** Unmarked — allows a choice (`one_move = False`); any candidate may be chosen.
- **Condition & candidate set:**
  > "Move the rook to a square diagonally next to our king"
  Checked if `2.1` and `2.2` supply no candidate. Per `"The headings add no instruction"`, the selector checks only the body condition (legal rook move to a square diagonally next to White's king), without adding an extra check from the heading *Step the rook off the shared line* (e.g., in `1k6/8/1K6/1R6/8/8/8/8 w - - 0 1`, `WR=b5` steps to `a5` or `c5`, diagonally next to `WK=b6`).
- **Memory set & continuation:**
  > "- Then after Black's move, if there is a valid quarter cage, proceed to phase three. Otherwise, continue with 2.1."
  Sets token instructing `after_reply(board, token)` to inspect `board` after Black's reply: if a valid quarter cage exists on `board`, memory becomes `("phase", 3)` (which checks Phase 3's entry condition and advances if already one-line/target); otherwise memory becomes `("rule", "2.1")`.
- **Selector fields:** `rule = '2.3'`, `step = None`, `one_move = False`, `expect = 'reply'` (resting on `"Then after Black's move, ..."`).

---

### Phase Three: Reduce the Quarter Cage to One Line

- **Entry condition:**
  > "**Enter if:** there is no one-line quarter cage."
  Supporting definitions:
  > "**One-rank quarter cage.** A valid quarter cage whose squares are contained on exactly two ranks."
  > "**One-file quarter cage.** A valid quarter cage whose squares are contained on exactly two files."
  > "**One-line quarter cage.** A one-rank quarter cage or a one-file quarter cage."
- **Stated exit state:**
  > "**Exit state:** a one-line quarter cage."
- **Phase setup instruction:**
  > "Before checking rules 3.2 and 3.3, determine the king shrink targets from the rook's current square."
  Supporting definition:
  > "**King shrink targets.** They exist only when there is a valid quarter cage. They are the two squares next to the rook towards the quarter cage's corner: one on the rook's file and one on the rook's rank."
- **Memory read on phase entry:** Reads `("phase", 3)` (or falls through from earlier phase entry checks), or `("rule", "3.1")` when referred back to `3.1`, or active manoeuvre state for `3.2` step 2.

#### Rule `3.1` — Shrink
- **Move multiplicity:** Marked `*` — claims exactly one move (`one_move = True`).
- **Condition & candidate set:**
  > "**3.1 Shrink.** * If the rook can move to a square guarded by our king which creates a smaller valid quarter cage with the same quarter cage corner, play the move creating the smallest such valid quarter cage."
  Supporting definition:
  > "**Quarter cage size.** The number of squares in the quarter cage. A smaller quarter cage has fewer squares."
  Among all legal White rook moves to squares guarded by White's king that form a valid quarter cage with the same corner as the current valid quarter cage and strictly smaller size, selects all moves achieving the minimum resulting quarter cage size.
- **Memory set & continuation:**
  > "Immediately after moving the rook, check whether there is a one-line quarter cage. If so, proceed to phase four after Black's reply. Otherwise, continue with 3.1 after Black's reply."
  Evaluated immediately on the board after White's rook move (before Black's reply): if the resulting valid quarter cage is a one-line quarter cage, sets memory after Black's reply to `("phase", 4)`; otherwise sets memory after Black's reply to `("rule", "3.1")`.
- **Selector fields:** `rule = '3.1'`, `step = None`, `one_move = True` (resting on `"*"`), `expect = 'reply'` (resting on `"after Black's reply"`).

#### Rule `3.2` — Shrink with king and rook (two-move manoeuvre)
- **Condition:**
  > "If our king can move to a king shrink target, perform this two-move manoeuvre:"
  Checked if `3.1` supplies no candidate, using the two king shrink targets of the current valid quarter cage.
- **Step 1 (`King to shrink target`):**
  - **Move multiplicity:** Marked `*` — claims one move (`one_move = True`).
  - **Candidate set:**
    > "1. **King to shrink target.** Move our king to that king shrink target. *"
    Returns every legal White king move onto a king shrink target of the current valid quarter cage (if both were legally reachable, one entry per target would be returned; geometrically at most one is reachable from outside a valid quarter cage).
  - **Memory set & continuation:** Sets memory to perform step 2 of `3.2` after Black's reply (`("manoeuvre", "3.2", 2)`).
  - **Selector fields:** `rule = '3.2'`, `step = 1`, `one_move = True` (resting on `"*"`), `expect = 'reply'` (resting on `"2. **Shrink with rook.** After Black's reply, ..."`).
- **Step 2 (`Shrink with rook`):**
  - **Move multiplicity:** Marked `*` — claims one move (`one_move = True`).
  - **Candidate set:**
    > "2. **Shrink with rook.** After Black's reply, if our king is on the rook's rank, move the rook one square along its file towards Black's king's rank. Otherwise move the rook one square along its rank towards Black's king's file. *"
    Reads manoeuvre state `("manoeuvre", "3.2", 2)` and returns the legal White rook move of one square along the specified line towards Black's king's rank/file.
  - **Memory set & continuation:**
    > "Immediately after moving the rook, check whether there is a one-line quarter cage. If so, proceed to phase four after Black's reply. Otherwise, continue with 3.1 after Black's reply."
    Checks on the board immediately after White's step-2 rook move: if a one-line quarter cage exists, sets memory after Black's reply to `("phase", 4)`; otherwise `("rule", "3.1")`.
  - **Selector fields:** `rule = '3.2'`, `step = 2`, `one_move = True` (resting on `"*"`), `expect = 'reply'` (resting on `"after Black's reply"`).

#### Rule `3.3` — Approach
- **Move multiplicity:** Unmarked, explicitly allows a two-way choice (`one_move = False`): `"Either move may be chosen."`
- **Condition & candidate set:**
  > "If our king is at king distance two from both king shrink targets, move our king along its rank onto the rook's file, or along its file onto the rook's rank. Either move may be chosen."
  Supporting definition:
  > "**King distance (Chebyshev distance).** Compare the file and rank differences. Use the greater number; if they are equal, use that value."
  Checked if `3.1` and `3.2` supply no candidate. Returns all legal White king moves (one square, per ordinary king movement) either horizontally onto the rook's file or vertically onto the rook's rank.
- **Memory set & continuation:**
  > "Then after any Black move, continue with 3.1."
  Sets memory to `("rule", "3.1")`.
- **Selector fields:** `rule = '3.3'`, `step = None`, `one_move = False` (unmarked; `"Either move may be chosen."`), `expect = 'reply'` (resting on `"Then after any Black move, continue with 3.1."`).

#### Rule `3.4` — King waiting move
- **Move multiplicity:** Marked `*` — claims one move (`one_move = True`).
- **Condition & candidate set:**
  > "**3.4 King waiting move.** * If the kings are in opposition, make the only king move that breaks opposition and keeps the rook guarded. Otherwise, move our king into opposition."
  Checked if `3.1`–`3.3` supply no candidate:
  - If the kings are currently in opposition: all legal White king moves after which the kings are not in opposition and the rook remains guarded by White's king.
  - Otherwise: all legal White king moves after which the kings are in opposition (note: literally the `Otherwise` sentence does not repeat `"and keeps the rook guarded"`, though in reachable Phase 3 positions only one legal king move enters opposition and it also keeps the rook guarded; see Findings/Inferences).
- **Memory set & continuation:**
  > "Then after any Black move, continue with 3.1."
  Sets memory to `("rule", "3.1")`.
- **Selector fields:** `rule = '3.4'`, `step = None`, `one_move = True` (resting on `"*"`), `expect = 'reply'` (resting on `"Then after any Black move, continue with 3.1."`).

---

### Phase Four: Build the Target Cage

- **Pre-entry setup & remembered lock squares:**
  > "Before deciding whether to enter phase four, identify the rook cage lock square and the king cage lock square for the current one-line quarter cage. These two squares define the target cage. If you enter phase four, use the same two lock squares and the target cage they define throughout the phase."
  Supporting definitions:
  > "**Rook cage lock square.** For a one-line quarter cage, the square of the quarter cage a knight's move from the quarter cage's corner."
  > "**King cage lock square.** For a one-line quarter cage, the square outside the quarter cage a knight's move from the quarter cage's corner."
  > "**Target cage.** A one-line quarter cage with our rook on the rook cage lock square and our king on the king cage lock square."
- **Entry condition:**
  > "**Enter if:** there is no target cage."
- **Stated exit state:**
  > "**Exit state:** the target cage."
- **Branching within Phase Four:**
  > "**For a one-rank quarter cage, follow 4.R1–4.R4.**"
  > "**Otherwise, follow 4.F1–4.F4.**"
- **Memory read / set:** Upon entering Phase 4, computes `(rook_lock, king_lock)` (and the quarter cage corner) from the current one-line quarter cage and stores them in `memory` throughout Phase 4 (`("rule", "4.R1", rook_lock, king_lock)` or `("rule", "4.F1", rook_lock, king_lock)`).

#### Rules `4.R1` / `4.F1` — Approach or reach the rook cage lock square
- **Move multiplicity:** Marked `*` — claims one move (`one_move = True`).
- **Condition & candidate set:**
  > "**4.R1 Approach or reach the rook cage lock square.** * If the rook is not on the rook cage lock square and can move to a square guarded by our king which creates a smaller valid quarter cage with the same quarter cage corner, play the move creating the smallest such valid quarter cage"
  (`4.F1` has identical wording.) Reads remembered `rook_lock` (and current valid quarter cage corner); if the rook is not on `rook_lock`, selects all legal White rook moves to squares guarded by White's king that form a strictly smaller valid quarter cage with the same corner, minimizing the resulting quarter cage size.
- **Memory set & continuation:**
  > "- Then after any Black move, continue with 4.R1." (`4.F1`: `"continue with 4.F1."`)
  Preserves `(rook_lock, king_lock)` and sets rule continuation to `4.R1` (resp. `4.F1`) without rechecking Phase 4's entry condition.
- **Selector fields:** `rule = '4.R1'` (resp. `'4.F1'`), `step = None`, `one_move = True` (resting on `"*"`), `expect = 'reply'` (resting on `"Then after any Black move, continue with 4.R1"` / `"4.F1"`).

#### Rules `4.R2` / `4.F2` — Build the target cage
- **Move multiplicity:** Marked `*` — claims one move (`one_move = True`).
- **Condition & candidate set:**
  > "**4.R2 Build the target cage.** * If the rook is on the rook cage lock square and our king can move onto the king cage lock square, do so"
  (`4.F2` has identical wording.) Checked if `4.R1` (resp. `4.F1`) did not apply. Reads remembered `(rook_lock, king_lock)` and returns the legal White king move onto `king_lock` if the rook is on `rook_lock` and moving the king to `king_lock` is legal.
- **Memory set & continuation:**
  > "- Then after any Black move, continue with 5.R1." (`4.F2`: `"continue with 5.F1."`)
  Sets memory after Black's reply to resume directly at `5.R1` (resp. `5.F1`) without rechecking Phase 5's entry condition.
- **Selector fields:** `rule = '4.R2'` (resp. `'4.F2'`), `step = None`, `one_move = True` (resting on `"*"`), `expect = 'reply'` (resting on `"Then after any Black move, continue with 5.R1"` / `"5.F1"`).

#### Rules `4.R3` / `4.F3` — King backward step to force shrinking
- **Move multiplicity:** Marked `*` — claims one move (`one_move = True`).
- **Condition & candidate set:**
  - `4.R3`:
    > "**4.R3 King backward step to force shrinking.** * If the kings share a file with one square between them, move our king onto the rook's file, guarding the rook"
  - `4.F3`:
    > "**4.F3 King backward step to force shrinking.** * If the kings share a rank with one square between them, move our king onto the rook's rank, guarding the rook"
  Checked if `4.R1`–`4.R2` (resp. `4.F1`–`4.F2`) supplied no candidate. Returns all legal White king moves onto the rook's file (resp. rank) that leave the rook guarded by White's king.
- **Memory set & continuation:**
  > "- Then after any Black move, continue with 4.R1." (`4.F3`: `"continue with 4.F1."`)
  Preserves `(rook_lock, king_lock)` and continues at `4.R1` (resp. `4.F1`).
- **Selector fields:** `rule = '4.R3'` (resp. `'4.F3'`), `step = None`, `one_move = True` (resting on `"*"`), `expect = 'reply'` (resting on `"Then after any Black move, continue with 4.R1"` / `"4.F1"`).

#### Rules `4.R4` / `4.F4` — Approach the king cage lock square
- **Move multiplicity:** Marked `*` — claims one move (`one_move = True`).
- **Condition & candidate set:**
  Checked if `4.R1`–`4.R3` (resp. `4.F1`–`4.F3`) supplied no candidate. Reads remembered `king_lock`:
  - `4.R4`:
    > "- If our king is on the king cage lock square's rank, move our king one square along that rank towards the king cage lock square.
    > - Otherwise, if our king is on the rook's rank, move our king diagonally to the square that guards the rook and is outside the valid quarter cage.
    > - Otherwise, move our king one square along its file onto the rook's rank."
  - `4.F4`:
    > "- If our king is on the king cage lock square's file, move our king one square along that file towards the king cage lock square.
    > - Otherwise, if our king is on the rook's file, move our king diagonally to the square that guards the rook and is outside the valid quarter cage.
    > - Otherwise, move our king one square along its rank onto the rook's file."
- **Memory set & continuation:**
  > "Then after any Black move, continue with 4.R1." (`4.F4`: `"Then after any Black move, continue with 4.F1."`)
  Preserves `(rook_lock, king_lock)` and continues at `4.R1` (resp. `4.F1`).
- **Selector fields:** `rule = '4.R4'` (resp. `'4.F4'`), `step = None`, `one_move = True` (resting on `"*"`), `expect = 'reply'` (resting on `"Then after any Black move, continue with 4.R1"` / `"4.F1"`).

---

### Phase Five: Mate

- **Entry condition:**
  > "**Enter this phase whenever you reach it.**"
- **Stated exit state:**
  > "**Exit state:** checkmate."
- **Branching within Phase Five:**
  > "**For a one-rank quarter cage, follow 5.R1–5.R2.**"
  > "**Otherwise, for a one-file quarter cage, follow 5.F1–5.F2.**"
- **Memory read:** Reached either by phase progression when Phase 4's entry condition (`there is no target cage`) fails, by direct rule referral from `4.R2` (`continue with 5.R1`) or `4.F2` (`continue with 5.F1`), or mid-manoeuvre on step 2 of `5.R2` / `5.F2`.

#### Rules `5.R1` / `5.F1` — Mate
- **Move multiplicity:** Marked `*` — claims one move (`one_move = True`).
- **Condition & candidate set:**
  - `5.R1`: `"**5.R1 Mate.** * If Black's king is in the quarter cage's corner, move the rook onto Black's king's rank. That is mate."`
  - `5.F1`: `"**5.F1 Mate.** * If Black's king is in the quarter cage's corner, move the rook onto Black's king's file. That is mate."`
  Returns the legal White rook move onto Black's king's rank (resp. file).
- **Memory set & continuation:** None (terminal mate).
- **Selector fields:** `rule = '5.R1'` (resp. `'5.F1'`), `step = None`, `one_move = True` (resting on `"*"`), `expect = 'mate'` (resting on `"That is mate."`).

#### Rules `5.R2` / `5.F2` — Wait and mate (two-move manoeuvre)
- **Condition:** Reached when `5.R1` (resp. `5.F1`) does not apply (Black's king is not in the quarter cage's corner).
- **Step 1 (`Rook waiting move`):**
  - **Move multiplicity:** Marked `*` — claims one move (`one_move = True`).
  - **Candidate set:**
    - `5.R2`: `"1. **Rook waiting move.** Move the rook one square along its file to the square guarded by our king. *"`
    - `5.F2`: `"1. **Rook waiting move.** Move the rook one square along its rank to the square guarded by our king. *"`
  - **Memory set & continuation:** Sets active manoeuvre state `("manoeuvre", "5.R2", 2)` (resp. `"5.F2"`).
  - **Selector fields:** `rule = '5.R2'` (resp. `'5.F2'`), `step = 1`, `one_move = True` (resting on `"*"`), `expect = 'reply'` (resting on `"2. **Rank mate.** After Black's reply, ..."` / `"2. **File mate.** After Black's reply, ..."`).
- **Step 2 (`Rank mate` / `File mate`):**
  - **Move multiplicity:** Marked `*` — claims one move (`one_move = True`).
  - **Candidate set:**
    - `5.R2`: `"2. **Rank mate.** After Black's reply, move the rook onto Black's king's rank. That is mate. *"`
    - `5.F2`: `"2. **File mate.** After Black's reply, move the rook onto Black's king's file. That is mate. *"`
  - **Memory set & continuation:** None (terminal mate).
  - **Selector fields:** `rule = '5.R2'` (resp. `'5.F2'`), `step = 2`, `one_move = True` (resting on `"*"`), `expect = 'mate'` (resting on `"That is mate."`).

---

## 2. Terms

Terms in `instructions.md` that are undefined in the text, defined via ordinary chess knowledge, or used in grammatical forms differing from their stated definitions:

1. **`next to ... including diagonally`** (*Distances and squares*):
   - Used to define *Square guarded by our king* and *Square attacked by Black's king*. Not further defined; relies on standard chessboard adjacency (Chebyshev distance `1`, excluding the king's own square).
2. **`guards the rook` / `guarding the rook` / `keeps the rook guarded`** (`3.4`, `4.R3`, `4.R4`, `4.F3`, `4.F4`):
   - Only the noun phrase **`Square guarded by our king`** (*"A square next to our king, including diagonally"*) is defined in *Definitions*, whereas `3.4`, `4.R3`, `4.R4`, `4.F3`, and `4.F4` apply active verbal forms to candidate **king** squares (*"keeps the rook guarded"*, *"guarding the rook"*, *"the square that guards the rook"*). These mean a square `k'` for White's king such that the rook's square is next to `k'` (including diagonally).
3. **`outside the whole block` / `outside the quarter cage` / `outside the valid quarter cage`** (*Quarter cage*, *King cage lock square*, `4.R4`, `4.F4`):
   - *Quarter cage* defines the block as the closed rectangle between the rook's square and a board corner (*"including both"*) and requires *"our king is outside the whole block"*. Boundary squares of the rectangle are therefore part of the block, and *"outside"* (also shortened to *"outside the quarter cage"* / *"outside the valid quarter cage"*) means strictly outside `[min_f..max_f] x [min_r..max_r]`.
4. **`a knight's move from`** (*Rook cage lock square*, *King cage lock square*):
   - Undefined in `instructions.md`; relies on ordinary chess movement (`{|df|, |dr|} == {1, 2}`).
5. **`builds a valid quarter cage`** (`2.2`) and **`creates a smaller valid quarter cage`** (`3.1`, `4.R1`, `4.F1`) vs. **`so that there is a valid quarter cage`** (`1.2`):
   - Neither *builds* nor *creates* is separately defined; both refer to the existence of a valid quarter cage (or a smaller valid quarter cage with the same corner) in the position immediately after White's rook move.
6. **`towards`** (*King shrink targets*, `3.2` step 2, `4.R4` bullet 1, `4.F4` bullet 1) and **`farther from ... the other way`** (*Rare corner start mate* A2/B2):
   - Undefined directional phrases; along a rank or file from coordinate `x` relative to reference coordinate `t` (`x != t`), *towards* steps to `x + sign(t - x)` and *farther from* steps to `x + sign(x - t)`.
7. **`in a corner` / `board corner`**, **`adjacent file` / `adjacent rank`**, **`checkmate` / `mate`**:
   - Undefined in `instructions.md`; standard chess concepts (`{a1, a8, h1, h8}`, file/rank index differing by `1`, and standard checkmate).

---

## 3. Inferences

Points where implementation relies on an inference not explicitly stated in `instructions.md`:

1. **Restriction to legal chess moves of the named White piece (Ordinary chess mechanics):**
   - Candidate moves for *"Move the rook ..."* or *"move our king ..."* are filtered by standard chess legality (`board.legal_moves` for that piece: non-null displacement, unblocked rook path, king not moving next to Black's king or onto White's rook). No unstated method safety filter is added.
2. **Board-timing of post-move predicates vs. post-reply continuations (Method reading from syntax, clear):**
   - Relative clauses qualifying White's move (`1.2`, `2.2`, `3.1`, `3.4`, `4.R1`, `4.R3`, `4.F1`, `4.F3`) and *"Immediately after moving the rook..."* (`3.1`, `3.2`) are evaluated on the board **immediately after White's move** before Black replies. Clauses after *"Then after Black's move..."* (`2.3`) and phase-entry checks triggered by *"proceed to phase ..."* are evaluated on the board **after Black's reply**.
3. **Uniqueness of the active quarter cage (Geometric consequence of definitions):**
   - Because the rook's rank and file divide off-line squares into at most four disjoint quadrants (one per board corner) and Black has a single king, at most one quarter cage exists in any position, and no valid (`!= 2x2`) quarter cage can have both two ranks and two files. Hence singular definite references (*"the valid quarter cage"*, *"the current one-line quarter cage"*, *"the quarter cage's corner"*) require no tie-breaking default.
4. **Remembering the initiating rule (`1.1` vs. `2.1`) and manoeuvre progress across Black's reply (Method/interface choice):**
   - Delegating from `1.1` or `2.1` to *Rare corner start mate* preserves `1.1` or `2.1` in `memory` so all manoeuvre steps report the selecting rule number. Similarly, in `5.R2` / `5.F2`, step 1 moves the rook one square off the lock square (temporarily forming a `3x3` cage), so step 2 runs directly from remembered manoeuvre state without re-checking Phase 5's one-rank/one-file header.
5. **`step` field for the single-move `Otherwise:` branch of *Rare corner start mate* (Interface-mapping choice — unresolved between two readings):**
   - Chosen `step = 1` based on printed `"1."` and `instructions.md` line 87; see Finding 3 and Main Wording Point 1 for the competing `step = None` reading.

### Check of Prompt Considerations (Targets, Occupancy, Ties, and Goals Reached by Black's Reply)

- **Arrival on a target:**
  - *Arriving directly at a one-line or target cage in Phase 3:* `3.1` and `3.2` check immediately after moving the rook whether there is a one-line quarter cage and, if so, *"proceed to phase four after Black's reply"*. If `3.2` arrives directly at the **target cage** itself (e.g., `1k6/8/2R5/1K6/8/8/8/8 w - - 0 1`: `1. Kb6 Ka8 2. Rc7`, leaving `WR=c7, WK=b6`), proceeding to Phase 4 after Black's reply (`2... Kb8`) checks Phase 4's entry condition (*"there is no target cage"*), finds it false, skips Phase 4, and enters Phase 5 (`5.R2`).
  - *Arriving at `rook cage lock square` in `4.R1` / `4.F1`:* Continues with `4.R1` / `4.F1`; on the next turn `4.R1`'s guard (*"If the rook is not on the rook cage lock square"*) is false, passing control to `4.R2` or `4.R4`.
  - *Arriving at `king cage lock square` in `4.R2` / `4.F2`:* Explicitly transitions via *"continue with 5.R1"* / *"5.F1"*.
- **Already occupying a target:**
  - *Phase goals already satisfied on entry:* Handled by cascading phase entry checks (`1.1`–Phase 5).
  - *Rook already occupying `rook cage lock square` on Phase 4 entry* (e.g., `k2K4/2R5/8/8/8/8/8/8 w - - 0 1`, `BK=a8, WR=c7, WK=d8`): `4.R1` explicitly checks *"If the rook is not on the rook cage lock square"*, so `4.R1` is skipped and `4.R4` (`1. Kd7`) applies.
  - *Rook already on our king's/adjacent rank or file in Phase 1:* Whenever `|rf - kf| <= 1` or `|rr - kr| <= 1` in a legal position with White to move, the rook has an unblocked move to an adjacent square of White's king (Black's king cannot stand on the rook's line without already being in check), so `1.2` or `1.3` applies before `1.4` is ever reached.
  - *Piece already occupying the reference coordinate in `"towards"` rules (`3.2` step 2, `4.R4`/`4.F4` bullet 1):* Unguarded in the rule wording itself; see Finding 2.
- **Tied choices:**
  - Unmarked rules (`1.2`, `1.3`, `1.4`, `2.2`, `2.3`, `3.3`) allow multiple candidates (e.g., in `k7/8/8/3K4/8/8/8/2R5 w - - 0 1`, `1.2` allows both `c1c5` and `c1c6`, creating valid `a5..c8` and `a6..c8` cages; `3.3` allows both rank and file king moves), and all candidates are returned.
  - Under `*` minimization rules (`3.1`, `4.R1`, `4.F1`: *"play the move creating the smallest such valid quarter cage"*), because White's king is outside `[min_f..max_f] x [min_r..max_r]`, it cannot simultaneously guard shrinking squares on both the rook's rank and the rook's file, and distinct squares along one line yield strictly distinct cage sizes; nevertheless, the selector returns all moves attaining the minimum size without arbitrary tie-breaking.
- **Goal reached by Black's reply:**
  - After `1.3` (*"proceed to phase two"*), if Black's reply steps off the rook's line and creates a valid quarter cage (or one-line / target cage), Phase 2's entry check sees *"there is no valid quarter cage"* is false and advances directly to Phase 3 / 4 / 5.
  - After `2.3` (e.g., `1k6/8/1K6/1R6/8/8/8/8 w - - 0 1`, `1. Ra5` or `1. Rc5`), `2.3` explicitly tests after Black's move whether a valid quarter cage now exists (*"if there is a valid quarter cage, proceed to phase three. Otherwise, continue with 2.1"*).
  - After `1.4` (*"continue with 1.1"*) or `2.3` (*"continue with 2.1"*), if Black's reply steps into a corner in opposition to White's king, `1.1` / `2.1` catches it immediately; after `4.R2` / `4.F2` (*"continue with 5.R1"* / *"5.F1"*), if Black's reply steps into the corner, `5.R1` / `5.F1` mates immediately.

---

## 4. Findings

Stage One uses close reading and local checks on individual positions only (no exhaustive starting-position enumeration or full game search). Universal instruction compliance over all positions is therefore **not** claimed in this stage. No **DEEP RED** instruction/continuation mismatch was triggered on the positions examined (every Phase 1–5 exit state matched the post-transition board, and no `reply` instruction delivered checkmate or stalemate in our geometric checks). The following findings are recorded:

### Finding 1 — Missing `"and keeps the rook guarded"` qualifier in Rule `3.4`'s `Otherwise` branch (Asymmetric wording / invariant reliance)
- **FEN:** `8/8/2k5/3R4/3K4/8/8/8 w - - 0 1`
- **Required method memory:** `("phase", 1)` (or `("rule", "3.1")`)
- **Selecting rule:** `3.4`
- **Exact quotation:**
  > "- **3.4 King waiting move.** * If the kings are in opposition, make the only king move that breaks opposition and keeps the rook guarded. Otherwise, move our king into opposition. Then after any Black move, continue with 3.1."
- **Concrete line & explanation:**
  From `8/8/2k5/3R4/3K4/8/8/8 w - - 0 1` (`BK=c6, WR=d5, WK=d4`, valid quarter cage `a5..d8`), `3.1` fails (`d5c5` puts `BK=c6` on the rook's file), `3.2` fails (`c5` is attacked by `c6`; `d6` is at king distance 2), and `3.3` fails (`d4` is at king distance 1 from `c5`). In `3.4`, the kings are not in opposition, so `"Otherwise, move our king into opposition"` applies and selects `1. Kc4` (followed e.g. by `1... Kb6 2. Rc5`, shrinking under `3.1`).
  - While `1. Kc4` keeps `d5` guarded and stays outside `a5..d8` (and geometrically this holds for all connected king positions outside a `>= 3x3` valid quarter cage when `3.1`–`3.3` fail), the text of the `Otherwise` branch omits both `"and keeps the rook guarded"` and `"outside the valid quarter cage"`. If `3.1` were ever resumed with `WK` not connected to `WR`, literal `3.4` could permit multiple opposition moves or leave the rook unguarded. Literal wording is preserved without an invented filter.

### Finding 2 — Undefined direction for `"towards"` if a piece already occupies the target line/square in `3.2` step 2 and `4.R4` / `4.F4` bullet 1 (Latent instruction gap if invariant fails)
- **FEN (illustrative reachable boundary case where invariant holds):** `8/2k5/8/3R4/3K4/8/8/8 w - - 0 1` (for `3.2` step 2) and `2k5/3R4/2K5/8/8/8/8/8 w - - 0 1` (for Phase 4 before `4.R4`)
- **Required method memory:** `("manoeuvre", "3.2", 2)` / `("rule", "4.R1", rook_lock, king_lock)`
- **Selecting rules:** `3.2` (step 2), `4.R4`, `4.F4`
- **Exact quotations:**
  - `3.2` step 2:
    > "2. **Shrink with rook.** After Black's reply, if our king is on the rook's rank, move the rook one square along its file towards Black's king's rank. Otherwise move the rook one square along its rank towards Black's king's file. *"
  - `4.R4` bullet 1 (and symmetrically `4.F4` bullet 1):
    > "- If our king is on the king cage lock square's rank, move our king one square along that rank towards the king cage lock square."
- **Concrete line & explanation:**
  - In `8/2k5/8/3R4/3K4/8/8/8 w - - 0 1`, `3.2` step 1 plays `1. Kc5` (temporarily blocking rank 5 so `a5, b5` are unattacked by `WR=d5`), and after `1... Kc8` (or `Kb7`/`Kb8`), `BK` cannot reach rank 5 in one move, so `3.2` step 2 plays `2. Rd6` towards rank 8 (`7`). If `3.2` step 2 were ever reached with `BK` on the rook's rank (when `WK` is on the rook's rank) or on the rook's file (otherwise), `"towards Black's king's rank/file"` would have zero direction and leave the move undetermined.
  - Similarly, in `2k5/3R4/2K5/8/8/8/8/8 w - - 0 1` (`BK=c8, WR=d7, WK=c6`), `4.R3` (`1. Kd6`) fires before `4.R4`, preventing `WK` from reaching `king_lock = b6` while `WR != c7`. If `4.R4` bullet 1 were ever reached with `WK == king_lock`, `"towards the king cage lock square"` would be undefined.
  - In `selector.py`, any zero-direction `"towards"` evaluation returns `{gap: rule, reason: ...}` rather than a fallback move.

### Finding 3 — Competing readings for `step` (`1` vs. `None`) in the `Otherwise:` immediate-mate branch of *Rare corner start mate* (`1.1` and `2.1`)
- **FEN:** `k7/2R5/K7/8/8/8/8/8 w - - 0 1`
- **Required method memory:** `("phase", 1)`
- **Selecting rule:** `1.1` (note: in `2.1`, king and rook are already connected so `|rf - kf| <= 1` and `|rr - kr| <= 1`, placing the rook on the kings' file/rank or an adjacent file/rank; hence `2.1` always enters the 3-move manoeuvre and never reaches `Otherwise:`)
- **Exact quotations:**
  - `instructions.md`:
    > "A **manoeuvre** is a sequence of numbered White moves, with a Black reply between successive moves."
    > "The numbered steps in 3.2, 5.R2, 5.F2 and the rare corner start mate are the moves of a manoeuvre."
    > "Otherwise:
    > 1. **Rank mate.** Move the rook onto Black's king's rank. This is mate. *"
  - `selector-interface.md`:
    > "`step` | The number of the move inside an instruction that consists of several moves; otherwise `None`."
- **Concrete line & explanation:**
  In `k7/2R5/K7/8/8/8/8/8 w - - 0 1` (`BK=a8, WK=a6, WR=c7`, disconnected), Phase 1 enters and `1.1` delegates to *Rare corner start mate* branch A (`kings sharing a file`). Since `WR=c7` is not on file `a` or `b`, the `Otherwise:` branch plays `1. Rc8#` (`c7c8`).
  - **Reading 1 (implemented, `step = 1`):** *Rare corner start mate* is a multi-move instruction overall, prints `"1."` on the `Otherwise` move, and `instructions.md` explicitly states *"The numbered steps in 3.2, 5.R2, 5.F2 and the rare corner start mate are the moves of a manoeuvre."*
  - **Reading 2 (`step = None`):** A manoeuvre has *"a Black reply between successive moves"* and `selector-interface.md` sets `step = None` unless inside *"an instruction that consists of several moves"*, which the 1-move `Otherwise` sub-branch alone does not.
  - Also notable (dead-branch observation for `2.1`): when `2.1` invokes *Rare corner start mate*, `WK` and `WR` are already connected (`|rf - kf| <= 1` and `|rr - kr| <= 1`), so `WR` is necessarily on the kings' file/rank or an adjacent file/rank; thus `2.1` always takes the 3-move manoeuvre and never reaches `Otherwise:`.

---

## 5. Main Wording Points

Overall, `instructions.md` was clear and unambiguous on phase transitions, cage geometry, and tie permissions. At most three wording points required deliberate interpretive attention:

1. **`step` metadata on the 1-move `Otherwise:` branch of *Rare corner start mate* (Genuine interface uncertainty we had to resolve)**
   - **Quoted phrases:** *"The numbered steps in 3.2, 5.R2, 5.F2 and the rare corner start mate are the moves of a manoeuvre."* and *"Otherwise: 1. **Rank mate.** Move the rook onto Black's king's rank. This is mate. *"* (`instructions.md`) vs. *"The number of the move inside an instruction that consists of several moves; otherwise `None`."* (`selector-interface.md`).
   - **Chosen reading:** `step = 1` whenever *Rare corner start mate* executes its numbered `"1."` `Otherwise` branch under `1.1`.
   - **Practical consequence of another reading:** Under `step = None`, every chess move (`c7c8`, etc.), `rule` (`1.1`), `one_move` (`True`), and `expect` (`mate`) are unchanged; only the `step` field reported to the harness differs on immediate disconnected corner-opposition mates.

2. **Unqualified `"Otherwise, move our king into opposition"` in Rule `3.4` (Alternative checked to decide whether a filter was implied; resolved literally)**
   - **Quoted phrase:** *"If the kings are in opposition, make the only king move that breaks opposition and keeps the rook guarded. Otherwise, move our king into opposition."*
   - **Chosen reading:** Literal implementation — select every legal White king move that puts the kings in opposition, without adding an unstated `"and keeps the rook guarded"` or `"outside the valid quarter cage"` filter.
   - **Practical consequence of another reading:** On valid Phase 3 positions with king and rook connected (such as `8/8/2k5/3R4/3K4/8/8/8 w - - 0 1` -> `d4c4`), adding `"and keeps the rook guarded"` selects the exact same move because `3.1`–`3.3` leave only configurations where a single legal king move enters opposition and also guards the rook. The readings would differ only if `3.1` were entered via synthetic memory with disconnected pieces.

3. **Persistence of Phase 4 lock squares vs. Phase 5 entry and waiting manoeuvre (`4.R1`–`4.R4` -> `5.R1`–`5.R2`) (Checked for completeness; text was clear once read together)**
   - **Quoted phrases:** *"If you enter phase four, use the same two lock squares and the target cage they define throughout the phase."* and *"1. **Rook waiting move.** Move the rook one square along its file to the square guarded by our king. * 2. **Rank mate.** After Black's reply, move the rook onto Black's king's rank. That is mate. *"*
   - **Chosen reading:** Store `(rook_lock, king_lock)` in `memory` throughout Phase 4; when `4.R2`/`4.F2` continues with `5.R1`/`5.F1` (or when Phase 4 is skipped directly to Phase 5), evaluate `5.R1`/`5.F1` against the target cage's corner on the board, and store active manoeuvre progress across `5.R2`/`5.F2` step 1 -> step 2.
   - **Practical consequence of another reading:** If an implementation failed to store manoeuvre progress across `5.R2` step 1 (e.g., `1k6/2R5/1K6/8/8/8/8/8 w - - 0 1`, `1. Rc6 Ka8`), re-evaluating Phase 5 from scratch after `1... Ka8` (`k7/8/1KR5/8/8/8/8/8 w - - 2 2`, where `a6..c8` is now `3x3`, neither a one-rank nor a one-file quarter cage!) would fail to find a one-line quarter cage on move 2 instead of completing step 2 (`2. Rc8#`). Following the manoeuvre rule literally avoids this completely.

---

## 6. Selector Usage Command

To print all permitted moves for a single position and remembered state using `selector.py`:

```bash
python3 /work/selector.py "k7/8/8/3K4/8/8/8/2R5 w - - 0 1" "('phase', 1)"
```

Omitting the second argument uses `selector.start_memory(board)` (`('phase', 1)`). Example output:

```python
FEN: k7/8/8/3K4/8/8/8/2R5 w - - 0 1
Memory: ('phase', 1)
[{'expect': 'reply',
  'move': 'c1c6',
  'one_move': False,
  'rule': '1.2',
  'step': None,
  'token': ('next', ('phase', 3))},
 {'expect': 'reply',
  'move': 'c1c5',
  'one_move': False,
  'rule': '1.2',
  'step': None,
  'token': ('next', ('phase', 3))},
 {'expect': 'reply',
  'move': 'c1c4',
  'one_move': False,
  'rule': '1.2',
  'step': None,
  'token': ('next', ('phase', 3))}]
```
