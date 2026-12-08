# First Reading and Literal Account: KRK Half-Board

**Prior-knowledge disclosure.** I had no prior memory or knowledge of this KRK half-board method, its author, repository, earlier drafts, or prior reviews. This reading and `selector.py` were produced solely from `prompt.md`, `instructions.md`, and `selector-interface.md` in an isolated workspace. Only one selector (`selector.py`) was implemented; competing readings identified during reading are recorded below.

---

## 1. Rule account

### 1.1 Memory representation and phase/rule selection mechanics

`selector.py` keeps only the continuation state that `instructions.md` requires a player to remember between White moves:

- `None` (returned by `start_memory(board)`): before White's first move; no phase, playing direction, rule referral, or manoeuvre step has yet been established.
- `('manoeuvre', rule, step)`: performing step `step` (`2` or `3` for `0.1`/`0.2`; `1` or `2` for the trap-mate manoeuvres of `2.R5`/`2.F5`) of a multi-move manoeuvre:
  > "A **manoeuvre** is a sequence of numbered White moves, with a Black reply between successive moves. Perform its steps in order before resuming the rule checks as instructed."
- `('rule', '1.1')`: resuming rule checks at `1.1` in phase one without rechecking phase one's entry condition:
  > "When an instruction refers you to a rule, resume checking at the rule you are referred to, without rechecking the phase's entry condition."
- `('phase', 2)`: proceeding to phase two after `1.1` and Black's reply, before choosing the playing direction on the first move in phase two:
  > "Whenever you proceed to a phase, including when a rule tells you to do so, check its entry condition. If it does not hold, proceed to the next phase and apply the same check."
- `('rule', '2.R1')` and `('rule', '2.F1')`: resuming rule checks at `2.R1` (with remembered playing direction = rank play) or `2.F1` (with remembered playing direction = file play):
  > "Keep the chosen playing direction for the rest of the game."
  > "When an instruction refers you to a rule, resume checking at the rule you are referred to, without rechecking the phase's entry condition. ... From there, check the rules in order and use the first one that supplies a candidate."
- `('ended', rule, step)`: marker produced only if `after_reply` is ever called on a move whose `expect` is `'mate'`; if `decide` is called with this state, it returns `{'gap': rule, ...}` rather than inventing a continuation.
- Internal transition tokens `('after_2.R5',)` and `('after_2.F5',)` are returned in `token` for the initial check moves of `2.R5` and `2.F5` so `after_reply(board, token)` can inspect `board` after Black's reply and produce either `('rule', '2.R1')`/`('rule', '2.F1')` or `('manoeuvre', '2.R5', 1)`/`('manoeuvre', '2.F5', 1)`.

At the start of the game (`memory is None`), phases are checked in sequence (`Phase zero` $\to$ `Phase one` $\to$ `Phase two`), entering the first whose entry condition holds, and within a phase checking rules in order and using the first rule that supplies a candidate:

> "Start with the first phase. Enter it only if its entry condition holds; otherwise proceed to the next phase."
> "On entering a phase, check its rules in order and use the first one that supplies a candidate. If it supplies several candidates, any may be chosen."

Single-move vs choice marking rests on:

> "An instruction marked (*) allows exactly one move when it applies. This applies to positions reached by following the method and adds no check for the player."

---

### 1.2 Phase zero: rare corner start

- **Entry condition:**
  > "**Enter if:** Black's king is in a corner, the kings are in opposition, and either the kings share a file and the rook stands on the neighbouring file, or the kings share a rank and the rook stands on the neighbouring rank."
- **Memory read:** `None` (checked only at the start of the game; `"Note: Phases go forward only. Once you leave or skip a phase, the instructions never lead you back to it."`).
- **Stated exit state:**
  > "**Exit state:** checkmate."

#### Rule `0.1` — Kings sharing a file (three-move manoeuvre)

- **Rule condition (step 1):**
  > "- **0.1 Kings sharing a file.** If the kings share a file, perform this three-move manoeuvre:"
- **Step 1 (`rule='0.1'`, `step=1`, `one_move=True`, `expect='reply'`):**
  - *Move / candidate set:* Legal rook moves landing on file `c` (if both kings stand on file `a`) or file `f` (if both kings stand on file `h`). No tie handling stated; marked `*` (allows exactly one move).
    > "1. **Prepare rook waiting move.** Move the rook to file c if the kings are on file a, or to file f if the kings are on file h. *"
  - *Memory read / set:* Reads `None` (on entering phase zero); sets `('manoeuvre', '0.1', 2)` after Black's reply.
  - *Selector fields and supporting sentences:*
    - `rule = '0.1'`: `"0.1 and 0.2 are the rules of phase zero."` and `"- 0.1 Kings sharing a file."`
    - `step = 1`: `"The numbered steps in 0.1, 0.2 and the trap-mate manoeuvres for 2.R5 and 2.F5 are the moves of a manoeuvre."` and `"1. Prepare rook waiting move."`
    - `one_move = True`: trailing `"*"` on step 1 together with `"An instruction marked (*) allows exactly one move when it applies."`
    - `expect = 'reply'`: `"A manoeuvre is a sequence of numbered White moves, with a Black reply between successive moves."` and step 2's `"After Black's reply, move the rook..."`

- **Step 2 (`rule='0.1'`, `step=2`, `one_move=True`, `expect='reply'`):**
  - *Condition:* Unconditional manoeuvre step reached after Black's reply to step 1.
  - *Move / candidate set:* Legal rook moves along its current file by 1 rank increasing `|r - r_B|`, or by 1 rank in the opposite direction along its file if stepping farther from `r_B` would leave ranks `1..8`. Marked `*` (allows exactly one move; no tie clause).
    > "2. **Rook waiting move.** After Black's reply, move the rook one square along its file farther from Black's king's rank. If that would leave the board, move it one square the other way instead. *"
  - *Memory read / set:* Reads `('manoeuvre', '0.1', 2)`; sets `('manoeuvre', '0.1', 3)` after Black's reply.
  - *Selector fields and supporting sentences:*
    - `rule = '0.1'`: `"- 0.1 Kings sharing a file."`
    - `step = 2`: `"2. Rook waiting move."` and `"The numbered steps in 0.1, 0.2 ... are the moves of a manoeuvre."`
    - `one_move = True`: trailing `"*"` on step 2.
    - `expect = 'reply'`: `"A manoeuvre is a sequence of numbered White moves, with a Black reply between successive moves."` and step 3's `"After Black's reply, move the rook onto Black's king's rank: mate. *"`

- **Step 3 (`rule='0.1'`, `step=3`, `one_move=True`, `expect='mate'`):**
  - *Condition:* Unconditional manoeuvre step reached after Black's reply to step 2.
  - *Move / candidate set:* Legal rook moves from a different rank onto Black's king's rank (`r_R != r_B` and `rank(to_sq) == r_B`). Marked `*` (allows exactly one move; no tie clause).
    > "3. **Rank mate.** After Black's reply, move the rook onto Black's king's rank: mate. *"
  - *Memory read / set:* Reads `('manoeuvre', '0.1', 3)`; terminal (`token = ('ended', '0.1', 3)`).
  - *Selector fields and supporting sentences:*
    - `rule = '0.1'`: `"- 0.1 Kings sharing a file."`
    - `step = 3`: `"3. Rank mate."`
    - `one_move = True`: trailing `"*"` on step 3.
    - `expect = 'mate'`: `"After Black's reply, move the rook onto Black's king's rank: mate. *"` and `"Exit state: checkmate."`

#### Rule `0.2` — Kings sharing a rank (three-move manoeuvre)

- **Rule condition (step 1):** Unconditional fallback rule in phase zero when `0.1` does not supply a candidate (in phase zero, when the kings share rank 1 or rank 8):
  > "- **0.2 Kings sharing a rank.** Perform this three-move manoeuvre:"
  (Note: `"The headings add no instruction"`, so `Kings sharing a rank.` is not itself a condition; ordering after `0.1` inside phase zero guarantees that the kings share a rank.)
- **Step 1 (`rule='0.2'`, `step=1`, `one_move=True`, `expect='reply'`):**
  - *Move / candidate set:* Legal rook moves landing on rank 3 (if kings are on rank 1) or rank 6 (if kings are on rank 8). Marked `*` (allows exactly one move).
    > "1. **Prepare rook waiting move.** Move the rook to rank 3 if the kings are on rank 1, or to rank 6 if the kings are on rank 8. *"
  - *Memory read / set:* Reads `None`; sets `('manoeuvre', '0.2', 2)` after Black's reply.
  - *Selector fields and supporting sentences:* `rule = '0.2'` (`"- 0.2 Kings sharing a rank."`), `step = 1` (`"1. Prepare rook waiting move."`), `one_move = True` (trailing `"*"`), `expect = 'reply'` (manoeuvre definition + step 2's `"After Black's reply..."`).
- **Step 2 (`rule='0.2'`, `step=2`, `one_move=True`, `expect='reply'`):**
  - *Move / candidate set:* Legal rook moves 1 square along its current rank increasing `|f - f_B|`, or 1 square the other way along its rank if that would leave files `a..h`. Marked `*` (allows exactly one move).
    > "2. **Rook waiting move.** After Black's reply, move the rook one square along its rank farther from Black's king's file. If that would leave the board, move it one square the other way instead. *"
  - *Memory read / set:* Reads `('manoeuvre', '0.2', 2)`; sets `('manoeuvre', '0.2', 3)` after Black's reply.
  - *Selector fields and supporting sentences:* `rule = '0.2'`, `step = 2` (`"2. Rook waiting move."`), `one_move = True` (trailing `"*"`), `expect = 'reply'` (step 3's `"After Black's reply..."`).
- **Step 3 (`rule='0.2'`, `step=3`, `one_move=True`, `expect='mate'`):**
  - *Move / candidate set:* Legal rook moves from a different file onto Black's king's file. Marked `*` (allows exactly one move).
    > "3. **File mate.** After Black's reply, move the rook onto Black's king's file: mate. *"
  - *Memory read / set:* Reads `('manoeuvre', '0.2', 3)`; terminal (`token = ('ended', '0.2', 3)`).
  - *Selector fields and supporting sentences:* `rule = '0.2'`, `step = 3` (`"3. File mate."`), `one_move = True` (trailing `"*"`), `expect = 'mate'` (`"move the rook onto Black's king's file: mate. *"`).

---

### 1.3 Phase one: build a half cage

- **Entry condition:**
  > "**Enter if:** there is no half cage."
  Checked when `memory is None` and phase zero's entry condition failed; bypassed when resuming via `('rule', '1.1')` (`"resume checking at the rule you are referred to, without rechecking the phase's entry condition"`).
- **Stated exit state:**
  > "**Exit state:** a half cage."

All four rules in phase one (`1.1`–`1.4`) are unmarked (`one_move = False`) and allow a choice whenever multiple moves satisfy their wording (`"If it supplies several candidates, any may be chosen"`).

#### Rule `1.1` — Half cage now (allows a choice; unmarked)

- **Condition:** At least one legal rook move lands on a square `s` not attacked by Black's king or guarded by White's king such that a rank cage or a file cage exists with the rook on `s`:
  > "- **1.1 Half cage now.** If the rook can make a half cage by moving to a square that Black's king does not attack or that our king guards, make the smallest rank cage or the smallest file cage such a move can make. If both can be made, either may be chosen, even when their depths differ - Then after any Black move, proceed to phase two."
- **Candidate set & tie handling:** Among safe rook moves (`not attacked_by_bk(s) or guarded_by_wk(s)`) that create a rank cage, take those minimizing rank-cage depth; among safe rook moves that create a file cage, take those minimizing file-cage depth; return the union of both sets (`"If both can be made, either may be chosen, even when their depths differ"`).
- **Memory read / set:** Reads `None` (on entering phase one) or `('rule', '1.1')`; sets `('phase', 2)` after Black's reply.
- **Result / continuation:** `"Then after any Black move, proceed to phase two."`
- **Selector fields and supporting sentences:**
  - `rule = '1.1'`: `"Rule numbers identify the phase and the rule within it: 1.1 is the first rule of phase one."` and `"- 1.1 Half cage now."`
  - `step = None`: single-move rule, not a numbered manoeuvre (`"The numbered steps in 0.1, 0.2 and the trap-mate manoeuvres for 2.R5 and 2.F5 are the moves of a manoeuvre."`).
  - `one_move = False`: no `*` mark (`"If both can be made, either may be chosen"`).
  - `expect = 'reply'`: `"Then after any Black move, proceed to phase two."`

#### Rule `1.2` — Reach the edge (allows a choice; unmarked)

- **Condition:** Checked when `1.1` supplies no candidate and the rook is not on rank 1, rank 8, file `a`, or file `h`:
  > "- **1.2 Reach the edge.** If the rook is off the edge, move it to any edge square that Black's king does not attack - Then after any Black move, continue with 1.1."
- **Candidate set & tie handling:** Every legal rook move to an edge square (`file in {a, h}` or `rank in {1, 8}`) not attacked by Black's king (`"any edge square"`, `"If it supplies several candidates, any may be chosen"`).
- **Memory read / set:** Reads `None` or `('rule', '1.1')`; sets `('rule', '1.1')` after Black's reply.
- **Result / continuation:** `"Then after any Black move, continue with 1.1."`
- **Selector fields and supporting sentences:** `rule = '1.2'` (`"- 1.2 Reach the edge."`), `step = None` (single-move rule), `one_move = False` (no `*` mark; `"move it to any edge square"`), `expect = 'reply'` (`"Then after any Black move, continue with 1.1."`).

#### Rule `1.3` — Go to a corner (allows a choice; unmarked)

- **Condition:** Checked when `1.1` and `1.2` supply no candidate and `wr not in {a1, h1, a8, h8}`:
  > "- **1.3 Go to a corner.** If the rook is not in a corner, move it to a corner where Black's king does not attack it - Then after any Black move, continue with 1.1."
- **Candidate set & tie handling:** Every legal rook move to a corner (`a1, h1, a8, h8`) not attacked by Black's king (`"If it supplies several candidates, any may be chosen"`).
- **Memory read / set:** Reads `None` or `('rule', '1.1')`; sets `('rule', '1.1')` after Black's reply.
- **Result / continuation:** `"Then after any Black move, continue with 1.1."`
- **Selector fields and supporting sentences:** `rule = '1.3'` (`"- 1.3 Go to a corner."`), `step = None` (single-move rule), `one_move = False` (no `*` mark), `expect = 'reply'` (`"Then after any Black move, continue with 1.1."`).

#### Rule `1.4` — Go to another corner (allows a choice; unmarked)

- **Condition:** Unconditional fallback after `1.1`–`1.3` (reached when the rook already stands in a corner):
  > "- **1.4 Go to another corner.** Move the rook to another corner where Black's king does not attack it - Then after any Black move, continue with 1.1."
- **Candidate set & tie handling:** Every legal rook move to a corner other than the rook's current square not attacked by Black's king (`"If it supplies several candidates, any may be chosen"`).
- **Memory read / set:** Reads `None` or `('rule', '1.1')`; sets `('rule', '1.1')` after Black's reply.
- **Result / continuation:** `"Then after any Black move, continue with 1.1."`
- **Selector fields and supporting sentences:** `rule = '1.4'` (`"- 1.4 Go to another corner."`), `step = None` (single-move rule), `one_move = False` (no `*` mark), `expect = 'reply'` (`"Then after any Black move, continue with 1.1."`).

---

### 1.4 Phase two: shrink the half cage and mate

- **Entry condition:**
  > "**Enter this phase whenever you reach it.**"
- **Stated exit state:**
  > "**Exit state:** checkmate."
- **Direction selection (`Select rank or file` — allows a choice when both cages exist):**
  > "Before your first move in this phase, select the playing direction:
  > - If only a rank cage exists, the playing direction is rank play.
  > - Otherwise, if only a file cage exists, it is file play.
  > - Otherwise, both half cages exist: choose either direction.
  >
  > Keep the chosen playing direction for the rest of the game. Continue immediately with the corresponding rank or file instructions below and make a move."
  - *Memory read / set:* Executed when entering phase two for the first time (`memory is None` after skipping phases zero and one, or `memory == ('phase', 2)` after `1.1`). When both half cages exist, `selector.py` evaluates both `2.R1..2.R7` and `2.F1..2.F7` and returns the candidates from both branches, each carrying its own direction's continuation token (`('rule', '2.R1')` / `('after_2.R5',)` vs `('rule', '2.F1')` / `('after_2.F5',)`).

Every individual rank rule (`2.R1`–`2.R7`), file rule (`2.F1`–`2.F7`), and trap-mate step is marked `*` (`one_move = True`, claimed to allow exactly one move when it applies).

#### Rank instructions (`2.R1`–`2.R7` and `Trap mate in rank play (2.R5)`)

Each rule below is checked in order `2.R1` $\to$ `2.R7` whenever entering rank play from `Select rank or file` (`memory is None` or `('phase', 2)`) or resuming via `memory == ('rule', '2.R1')`.

1. **Rule `2.R1` — Tighten the rank cage (`*`, single move)**
   - *Condition & candidate set:* Requires an existing rank cage of depth `d_cur` and at least one legal rook move to a square `s` not attacked by Black's king with resulting rank-cage depth `d < d_cur`; returns all such safe rook moves minimizing `d`.
     > "- **2.R1 Tighten the rank cage.** * If you can tighten the rank cage by moving the rook to a square Black's king does not attack, tighten as much as possible - Then after any Black move, continue with 2.R1."
   - *Memory set / continuation:* `('rule', '2.R1')` after Black's reply (`"Then after any Black move, continue with 2.R1."`).
   - *Selector fields:* `rule = '2.R1'` (`"- 2.R1 Tighten the rank cage. *"`), `step = None` (single-move rule), `one_move = True` (`"*"`), `expect = 'reply'` (`"Then after any Black move, continue with 2.R1."`).

2. **Rule `2.R2` — Tightening square attacked (`*`, single move)**
   - *Condition & candidate set:* `|f_B - f_R| == 1` and `|r_B - r_R| == 2`; legal rook moves landing on the edge file farthest from `f_B` (file `h` if `f_B` is `a..d`, file `a` if `f_B` is `e..h`).
     > "- **2.R2 Tightening square attacked.** * If Black's king is a knight's move from the rook and there is one rank between them, move the rook to the edge file farthest from Black's king's file - Then after any Black move, continue with 2.R1."
   - *Memory set / continuation:* `('rule', '2.R1')` (`"Then after any Black move, continue with 2.R1."`).
   - *Selector fields:* `rule = '2.R2'`, `step = None`, `one_move = True` (`"*"`), `expect = 'reply'` (`"Then after any Black move, continue with 2.R1."`).

3. **Rule `2.R3` — Evade rook (`*`, single move)**
   - *Condition & candidate set:* Black's king attacks the rook's square (`max(|f_B - f_R|, |r_B - r_R|) == 1`); legal rook moves landing on the edge file farthest from `f_B`.
     > "- **2.R3 Evade rook.** * If Black's king attacks the rook (it does not matter whether our own king guards it or not), move the rook to the edge file farthest from Black's king's file - Then after any Black move, continue with 2.R1."
   - *Memory set / continuation:* `('rule', '2.R1')` (`"Then after any Black move, continue with 2.R1."`).
   - *Selector fields:* `rule = '2.R3'`, `step = None`, `one_move = True` (`"*"`), `expect = 'reply'` (`"Then after any Black move, continue with 2.R1."`).

4. **Rule `2.R4` — Check in king opposition (`*`, single move)**
   - *Condition & candidate set:* Kings stand in opposition; legal rook moves from outside `r_B` onto `r_B`.
     > "- **2.R4 Check in king opposition.** * If the kings stand in opposition, move the rook onto Black's king's rank to check. A check on rank 1 or rank 8 is mate. If the check is on another rank, then after any Black move, continue with 2.R1."
   - *Memory set / continuation:* If `r_B` is rank 1 or rank 8, terminal (`token = ('ended', '2.R4', None)`); if `r_B` is ranks 2–7, sets `('rule', '2.R1')` after Black's reply.
   - *Selector fields:* `rule = '2.R4'`, `step = None`, `one_move = True` (`"*"`), and:
     - `expect = 'mate'` when landing on rank 1 or rank 8 (`"A check on rank 1 or rank 8 is mate."`);
     - `expect = 'reply'` when landing on ranks 2–7 (`"If the check is on another rank, then after any Black move, continue with 2.R1."`).

5. **Rule `2.R5` — Check with mate trap (`*`, single move, plus two-move trap-mate manoeuvre)**
   - *Initial check (`rule='2.R5'`, `step=None`, `one_move=True`, `expect='reply'`):*
     - *Condition & candidate set:* `|r_W - r_R| == 1`, `|r_B - r_R| == 1`, `r_W != r_B`, `r_B not in {rank 1, rank 8}`, and either `(f_W == c and f_B in {a, b})` or `(f_W == f and f_B in {g, h})`; legal rook moves onto `r_B`.
       > "- **2.R5 Check with mate trap.** * If our king, the rook and Black's king stand on three consecutive ranks with the rook on the middle one, Black's king is not on rank 1 or rank 8, and either our king is on file c with Black's king on file a or b, or our king is on file f with Black's king on file g or h, move the rook onto Black's king's rank to check - Then after Black's reply, if we still have a rank cage, continue with 2.R1. Otherwise perform the trap mate in rank play (2.R5)."
     - *Memory set / continuation:* `token = ('after_2.R5',)`; `after_reply(board, ('after_2.R5',))` returns `('rule', '2.R1')` if a rank cage exists on `board`, otherwise `('manoeuvre', '2.R5', 1)`.
     - *Selector fields:* `rule = '2.R5'`, `step = None` (not one of the numbered manoeuvre moves: `"The numbered steps in 0.1, 0.2 and the trap-mate manoeuvres for 2.R5 and 2.F5 are the moves of a manoeuvre"`), `one_move = True` (`"*"`), `expect = 'reply'` (`"Then after Black's reply..."`).
   - *Trap mate in rank play (`2.R5`) step 1 (`rule='2.R5'`, `step=1`, `one_move=True`, `expect='reply'`):*
     - *Condition & candidate set:* Reached when `memory == ('manoeuvre', '2.R5', 1)`; legal rook moves to the edge file farthest from `f_B`, or if `f_R` is already that edge file (`a` or `h`), 1 square inward along its rank (`b` or `g`).
       > "### Trap mate in rank play (2.R5)
       > Perform this two-move manoeuvre:
       > 1. **Rook waiting move.** Move the rook to the edge file farthest from Black's king's file. If it is already on that file, move it one square inward instead. *"
     - *Memory read / set:* Reads `('manoeuvre', '2.R5', 1)`; sets `('manoeuvre', '2.R5', 2)` after Black's reply.
     - *Selector fields:* `rule = '2.R5'` (`"### Trap mate in rank play (2.R5)"`), `step = 1` (`"1. Rook waiting move."`), `one_move = True` (`"*"`), `expect = 'reply'` (step 2's `"After Black's reply..."`).
   - *Trap mate in rank play (`2.R5`) step 2 (`rule='2.R5'`, `step=2`, `one_move=True`, `expect='mate'`):*
     - *Condition & candidate set:* Reached when `memory == ('manoeuvre', '2.R5', 2)`; legal rook moves from outside `f_B` onto `f_B`.
       > "2. **File mate.** After Black's reply, move the rook onto Black's king's file: mate. *"
     - *Memory read / set:* Reads `('manoeuvre', '2.R5', 2)`; terminal (`token = ('ended', '2.R5', 2)`).
     - *Selector fields:* `rule = '2.R5'`, `step = 2` (`"2. File mate."`), `one_move = True` (`"*"`), `expect = 'mate'` (`"move the rook onto Black's king's file: mate. *"`).

6. **Rule `2.R6` — King approach (`*`, single move)**
   - *Condition & candidate set:* Locate the rank-play king approach square `kas` from `(wr, bk)` (returning `{'gap': '2.R6', ...}` if undefined); if `wk != kas`, legal king moves to `_king_step_towards(wk, kas)`.
     > "- **2.R6 King approach.** * Determine the king approach square anew from Black's king's current position. If our king is elsewhere, move it towards that square - Then after any Black move, continue with 2.R1."
   - *Memory set / continuation:* `('rule', '2.R1')` (`"Then after any Black move, continue with 2.R1."`).
   - *Selector fields:* `rule = '2.R6'`, `step = None`, `one_move = True` (`"*"`), `expect = 'reply'` (`"Then after any Black move, continue with 2.R1."`).

7. **Rule `2.R7` — Rook waiting move (`*`, single move)**
   - *Condition & candidate set:* Unconditional fallback after `2.R1`–`2.R6`; legal rook moves to the edge file farthest from `f_B`, or if `f_R` is already that edge file, 1 square inward along its current rank (`a` $\to$ `b` or `h` $\to$ `g`).
     > "- **2.R7 Rook waiting move.** * Move the rook to the edge file farthest from Black's king's file. If it is already on that file, move it one square inward instead - Then after any Black move, continue with 2.R1."
   - *Memory set / continuation:* `('rule', '2.R1')` (`"Then after any Black move, continue with 2.R1."`).
   - *Selector fields:* `rule = '2.R7'`, `step = None`, `one_move = True` (`"*"`), `expect = 'reply'` (`"Then after any Black move, continue with 2.R1."`).

#### File instructions (`2.F1`–`2.F7` and `Trap mate in file play (2.F5)`)

Checked in order `2.F1` $\to$ `2.F7` when entering file play from `Select rank or file` or resuming via `memory == ('rule', '2.F1')`:

1. **Rule `2.F1` (`rule='2.F1'`, `step=None`, `one_move=True`, `expect='reply'`):**
   > "- **2.F1 Tighten the file cage.** * If you can tighten the file cage by moving the rook to a square Black's king does not attack, tighten as much as possible - Then after any Black move, continue with 2.F1."
   Requires an existing file cage and at least one safe rook move reducing file-cage depth; minimizes resulting file-cage depth; sets `('rule', '2.F1')`.
2. **Rule `2.F2` (`rule='2.F2'`, `step=None`, `one_move=True`, `expect='reply'`):**
   > "- **2.F2 Tightening square attacked.** * If Black's king is a knight's move from the rook and there is one file between them, move the rook to the edge rank farthest from Black's king's rank - Then after any Black move, continue with 2.F1."
   Condition `|r_B - r_R| == 1 and |f_B - f_R| == 2`; moves rook to rank 8 (`r_B` in `1..4`) or rank 1 (`r_B` in `5..8`); sets `('rule', '2.F1')`.
3. **Rule `2.F3` (`rule='2.F3'`, `step=None`, `one_move=True`, `expect='reply'`):**
   > "- **2.F3 Evade rook.** * If Black's king attacks the rook (it does not matter whether our own king guards it or not), move the rook to the edge rank farthest from Black's king's rank - Then after any Black move, continue with 2.F1."
   Condition `_attacked_by_bk(wr, bk)`; moves rook to farthest edge rank; sets `('rule', '2.F1')`.
4. **Rule `2.F4` (`rule='2.F4'`, `step=None`, `one_move=True`, `expect='mate'` on `a`/`h`-file else `'reply'`):**
   > "- **2.F4 Check in king opposition.** * If the kings stand in opposition, move the rook onto Black's king's file to check. A check on the a-file or h-file is mate. If the check is on another file, then after any Black move, continue with 2.F1."
   Condition `_in_opposition(wk, bk)`; moves rook from outside `f_B` onto `f_B`; `expect = 'mate'` (terminal) if `f_B` is `a` or `h`, else `expect = 'reply'` setting `('rule', '2.F1')`.
5. **Rule `2.F5` and `Trap mate in file play (2.F5)`:**
   - *Initial check (`rule='2.F5'`, `step=None`, `one_move=True`, `expect='reply'`):*
     > "- **2.F5 Check with mate trap.** * If our king, the rook and Black's king stand on three consecutive files with the rook on the middle one, Black's king is not on file a or file h, and either our king is on rank 3 with Black's king on rank 1 or 2, or our king is on rank 6 with Black's king on rank 7 or 8, move the rook onto Black's king's file to check - Then after Black's reply, if we still have a file cage, continue with 2.F1. Otherwise perform the trap mate in file play (2.F5)."
     Moves rook onto `f_B`; `after_reply` sets `('rule', '2.F1')` if a file cage still exists after Black's reply, else `('manoeuvre', '2.F5', 1)`.
   - *Step 1 (`rule='2.F5'`, `step=1`, `one_move=True`, `expect='reply'`):*
     > "1. **Rook waiting move.** Move the rook to the edge rank farthest from Black's king's rank. If it is already on that rank, move it one square inward instead. *"
     Reads `('manoeuvre', '2.F5', 1)`; moves rook to farthest edge rank (`1` or `8`), or 1 square inward along its file (`2` or `7`) if already on that rank; sets `('manoeuvre', '2.F5', 2)`.
   - *Step 2 (`rule='2.F5'`, `step=2`, `one_move=True`, `expect='mate'`):*
     > "2. **Rank mate.** After Black's reply, move the rook onto Black's king's rank: mate. *"
     Reads `('manoeuvre', '2.F5', 2)`; moves rook from outside `r_B` onto `r_B`; terminal (`token = ('ended', '2.F5', 2)`).
6. **Rule `2.F6` (`rule='2.F6'`, `step=None`, `one_move=True`, `expect='reply'`):**
   > "- **2.F6 King approach.** * Determine the king approach square anew from Black's king's current position. If our king is elsewhere, move it towards that square - Then after any Black move, continue with 2.F1."
   Computes file-play king approach square (or returns `{'gap': '2.F6', ...}` if undefined); if `wk != kas`, steps `wk` towards `kas`; sets `('rule', '2.F1')`.
7. **Rule `2.F7` (`rule='2.F7'`, `step=None`, `one_move=True`, `expect='reply'`):**
   > "- **2.F7 Rook waiting move.** * Move the rook to the edge rank farthest from Black's king's rank. If it is already on that rank, move it one square inward instead - Then after any Black move, continue with 2.F1."
   Unconditional fallback; moves rook to farthest edge rank or 1 square inward along its file if already there; sets `('rule', '2.F1')`.

---

### 1.5 Interpretation of mating instructions and checklist cases

- **Mating instructions (`0.1.3`, `0.2.3`, `2.R4`, `2.F4`, `2.R5.2`, `2.F5.2`).** No rule delegates an unspecified mating search (such as "deliver mate in one"). Every mating rule specifies the piece and target rank or file (`"move the rook onto Black's king's rank: mate. *"`, `"move the rook onto Black's king's file: mate. *"`, and `"move the rook onto Black's king's rank to check. A check on rank 1 or rank 8 is mate."`). `selector.py` selects moves strictly from the positional movement wording (`rank == r_B` or `file == f_B` from outside that line) and records `: mate.` / `"is mate"` in `expect = 'mate'` without filtering candidates via `board.is_checkmate()`. Thus, if any position ever failed to be checkmate, the selector would expose the faulty move as a stated mate that is not mate rather than hiding it.
- **Arrival on a target and already occupying it:**
  - *Phase one (`1.2`–`1.4`):* `1.2` guards `"If the rook is off the edge"`, `1.3` guards `"If the rook is not in a corner"`, and `1.4` specifies `"another corner"`, explicitly routing around already occupying an edge or a corner; arriving on an edge/corner does not itself change phase, instead continuing at `1.1`.
  - *King approach (`2.R6`/`2.F6`):* `"If our king is elsewhere, move it towards that square"` skips `2.R6`/`2.F6` when our king already occupies the newly computed king approach square (passing to `2.R7`/`2.F7`), and arriving on the king approach square carries no special flag because `2.R6`/`2.F6` recomputes `"the king approach square anew from Black's king's current position"` on the next turn.
  - *Rook waiting moves (`2.R7`, `2.F7`, `2.R5.1`, `2.F5.1`) vs `2.R2`/`2.R3`/`2.F2`/`2.F3`:* The waiting moves explicitly provide `"If it is already on that file [rank], move it one square inward instead"`, whereas `2.R2`, `2.R3`, `2.F2`, and `2.F3` omit an already-occupying fallback because their preconditions (`|f_R - f_B| <= 1` or `|r_R - r_B| <= 1`) guarantee distance $\ge 3$ from the farthest edge file/rank.
- **Tied choices:**
  - `1.1`: Ties occur when both a safe rank cage and a safe file cage can be made (`"either may be chosen, even when their depths differ"`). Within a single cage orientation starting from no half cage, safe moves along the rook's file (for rank cages) or rank (for file cages) have distinct coordinates and hence distinct depths.
  - `1.2`, `1.3`, `1.4`: Return all legal unattacked rook moves to edge squares (`1.2`), corners (`1.3`), or other corners (`1.4`).
  - `Phase two` (`Select rank or file`): When both half cages exist upon entering phase two (either in the starting position or after `1.1` + a Black reply that steps across the rook's perpendicular line), both directions are evaluated and returned as separate entries.
  - `Farthest edge file/rank` (`2.R2`, `2.R3`, `2.R7`, `2.F2`, `2.F3`, `2.F7`, trap mates): On an $8 \times 8$ board, distances from `f_B` (or `r_B`) to `0` and `7` sum to `7` (odd), so they can never tie.
- **Goal reached by Black's reply:**
  - *Phase one (`1.2`–`1.4` $\to$ `1.1`):* All three rules say `"continue with 1.1"` (`"without rechecking the phase's entry condition"`), not `"proceed to phase one"`. Moreover, in any legal White-to-move position lacking a half cage, a rook move to an edge or corner followed by any legal Black reply cannot create a half cage: corners can never form a half cage, and if `1.2` moves an off-edge rook along file `f_R` (`b..g`) to rank `1` or `8` and Black's reply crosses `f_R` to form a file cage (`f'_B < f_R < f_W`), then before White's move `f_B` had to equal `f_R` with `f_W != f_R`, which means Black's king was already in check along file `f_R` on White's turn (illegal).
  - *Phase two (`2.R5`/`2.F5` continuation):* Explicitly branches on Black's reply (`"Then after Black's reply, if we still have a rank [file] cage, continue with 2.R1 [2.F1]. Otherwise perform the trap mate..."`).

---

## 2. Terms

### 2.1 Undefined terms (relied upon from ordinary chess/board geometry)

1. **`corner`** (`Phase zero`, `1.3`, `1.4`): Not defined in `## Definitions`; used for the four squares `a1`, `h1`, `a8`, `h8`.
2. **`edge` / `edge square` / `off the edge` / `board edge`** (`Inward`, `1.2`): `Rank cage` parenthetically notes `"the edge rank on Black's king's side (rank 1 or 8)"` and `File cage` parenthetically notes `"the edge file on Black's king's side (the a-file or h-file)"`, but `edge square` and `off the edge` (`1.2`) are not explicitly defined (squares with file `a`/`h` or rank `1`/`8`, including corners, vs interior squares `b2..g7`).
3. **`neighbouring file` / `neighbouring rank`** (`Phase zero`), **`immediately next to`** (`King approach square`), and **`next to`** (`Square guarded by our king`, `Square attacked by Black's king`): Three distinct phrases for adjacency by 1 unit without formal coordinate definitions.
4. **`knight's move`** (`King approach square` Note, `2.R2`, `2.F2`): Used in `2.R2` (`"If Black's king is a knight's move from the rook and there is one rank between them"`) and `2.F2` without definition in `## Definitions`.
5. **`opposite sides` / `the opposite side`** (`Rank cage`, `File cage`, `King approach square`): Not defined; relies on strict inequality `r_W < r_R < r_B` or `r_B < r_R < r_W` (excluding equality when a king stands on the rook's rank/file).
6. **`three consecutive ranks [files] with the rook on the middle one`** (`2.R5`, `2.F5`): Not defined in `## Definitions`; relies on rank/file adjacency (`|r_W - r_R| == 1`, `|r_B - r_R| == 1`, `r_W != r_B`).
7. **`farthest`** (`2.R2`, `2.R3`, `2.R7`, `2.F2`, `2.F3`, `2.F7`, trap mates) and **`farther from ... / leave the board / the other way`** (`0.1.2`, `0.2.2`): Despite the section heading `### Distances and squares`, coordinate distance between ranks or files (`|r_1 - r_2|`, `|f_1 - f_2|`) is not defined.

### 2.2 Terms used differently from their definitions or with structural mismatch

1. **`Inward`** (`## Definitions` vs `2.R7`, `2.F7`, `2.R5.1`, `2.F5.1`):
   - Defined as: `"Away from the specified board edge or edges, towards the board's interior."`
   - First, no rule in the document ever specifies multiple edges (`"or edges"` is unused). Second, none of the four rules using `inward` literally contains the phrase `"board edge"` in the clause containing `inward`: `2.R7` says `"Move the rook to the edge file farthest from Black's king's file. If it is already on that file, move it one square inward instead"`, requiring `"that file"` (an edge file) to supply `"the specified board edge"`.
2. **`Square attacked by Black's king` / `Square guarded by our king`** (`## Definitions` vs `1.3`, `1.4`, `2.R3`, `2.F3`):
   - Defined as predicates on a *square* (`"A square next to Black's king, including diagonally"`), then applied to *the rook* as a piece in `1.3`/`1.4` (`"where Black's king does not attack it"`) and `2.R3`/`2.F3` (`"If Black's king attacks the rook (it does not matter whether our own king guards it or not)"`, also varying `"our king"` to `"our own king"`).
3. **`Tightening` vs `tighten`** (`## Definitions` vs `2.R1`, `2.F1`):
   - Defined as a noun (`"Tightening. Reducing the depth of a half cage."`), used as an transitive/intransitive verb (`"tighten the rank cage"`, `"tighten as much as possible"`).
4. **`smaller` vs `smallest`** (`Depth` vs `1.1`):
   - `Depth` defines the comparative (`"A smaller half cage has a smaller depth."`), while `1.1` uses the superlative (`"the smallest rank cage or the smallest file cage"`).
5. **`the first phase` vs `Phase zero` / `Phase one`** (`How to follow the instructions` vs `Playing instructions`):
   - `"Start with the first phase"` uses ordinal numbering for the initial phase in sequence (`Phase zero: rare corner start`), whereas the second phase in sequence is named `"Phase one: build a half cage"`.

---

## 3. Inferences

Every inference relied upon by `selector.py` is listed below, classified as **ordinary chess mechanics** or **method choice / reading**:

1. **Legal move restriction (`board.legal_moves`) — *ordinary chess mechanics*.** Candidate moves of White's king or rook are restricted to legal chess moves (unobstructed rook paths, destination on board, kings never adjacent). No checkmate, stalemate, or piece-safety filter from `python-chess` is added.
2. **Orthogonal coordinate preservation on line-targeted rook moves (`0.1.1`, `0.1.3`, `0.2.1`, `0.2.3`, `2.R2`–`2.R5`, `2.R7`, `2.F2`–`2.F5`, `2.F7`, trap mates) — *ordinary chess mechanics*.** When a rook standing off a target rank or file is told to move `"to"` or `"onto"` that rank or file, a legal rook move changes only one coordinate, preserving the perpendicular coordinate; for `"onto"` (`0.1.3`, `0.2.3`, `2.R4`, `2.R5`, `2.F4`, `2.F5`, `2.R5.2`, `2.F5.2`), `selector.py` also requires the rook not already to stand on that rank/file (`rr != rb` / `fr != fb`).
3. **Direction of `"one square inward"` (`2.R7`, `2.F7`, `2.R5.1`, `2.F5.1`) — *ordinary chess mechanics + method reading*.** Combining `"Away from the specified board edge or edges, towards the board's interior"` with `"already on that file [rank]"` and orthogonal rook movement, moving one square inward steps from file `a` to `b` or `h` to `g` on the same rank (in rank play) and from rank `1` to `2` or `8` to `7` on the same file (in file play).
4. **Carrying the safety constraint into `"tighten as much as possible"` (`2.R1`, `2.F1`) — *method choice / reading*.** In `"If you can tighten the rank cage by moving the rook to a square Black's king does not attack, tighten as much as possible"`, `selector.py` maximizes depth reduction *among rook moves to squares Black's king does not attack* that still yield a rank/file cage, rather than maximizing over all rook moves including squares attacked by Black's king (see Finding 3 and Main Wording Point 1).
5. **Scope of `"such a move"` and `"If both can be made"` (`1.1`) — *method choice / reading*.** `selector.py` minimizes rank-cage depth over safe rook moves creating a rank cage, independently minimizes file-cage depth over safe rook moves creating a file cage, and returns both winners when both sets are non-empty.
6. **Mapping `"Start with the first phase"` to `Phase zero` — *method choice / reading*.** `Phase zero` is the first phase listed under `## Playing instructions`, and `"Phases go forward only"` would otherwise make `Phase zero` unreachable (see Finding 5).
7. **Strict separation in `"opposite sides"` (`Rank cage`, `File cage`) — *ordinary chess mechanics / geometry*.** Kings are on opposite sides of the rook's rank iff `r_W < r_R < r_B` or `r_B < r_R < r_W` (a king standing *on* the rook's rank/file is on neither side).
8. **Corners included in `"edge"`, excluded from `"off the edge"` (`1.2`–`1.4`) — *ordinary chess mechanics / geometry*.** An edge square is any square on file `a`, file `h`, rank `1`, or rank `8` (including corners), so a rook in a corner is not `"off the edge"` and passes `1.2` and `1.3` to reach `1.4`.
9. **Role of `"to check"`, `: mate.`, and `"is mate"` (`0.1.3`, `0.2.3`, `2.R4`, `2.R5`, `2.F4`, `2.F5`, `2.R5.2`, `2.F5.2`) — *method choice / interface mapping*.** Treated as descriptions of the move's effect / termination status (`expect = 'mate'` vs `'reply'`), not as `board.gives_check()` or `board.is_checkmate()` filters on legal moves onto the specified rank or file (see Main Wording Point 3).
10. **No silent fallbacks or defaults — *implementation discipline*.** Wherever an instruction relies on an invariant that could fail on an arbitrary `(board, memory)` input (`2.R6`/`2.F6` undefined king approach square, `Phase two` direction selection with no half cage, or `decide` called after `expect == 'mate'`), `selector.py` returns `{'gap': ...}` instead of falling through or guessing.

---

## 4. Findings

### Summary of chess success vs. instruction compliance (within Stage-1 scope)

- **Scope note:** Per `prompt.md`, no exhaustive enumeration of starting positions or full game-tree search was run in this stage; no claim is made about all starting positions before the external checker runs.
- **Chess success on local checks:** Across all five complete games in `games.md` and all 30 per-rule/step unit positions checked locally, `selector.py` produced legal moves leading to checkmate within 50 White moves without stalemate, rook loss, or repeated states.
- **DEEP RED and `(*)` check on local checks:** No DEEP RED mismatch (a rule with `expect = 'reply'` whose White move ends the game in checkmate or stalemate) and no reachable `(*)` multiplicity or empty-move case was found in our mathematical analysis or local checks.
- **Instruction-compliance findings:** Five specification/wording findings (implicit invariants, unguarded partial lookups, omitted qualifier in an optimization clause, meta-instruction discrepancies, and phase-numbering ambiguity) were identified and are documented below. Full instruction compliance is therefore **not** declared while these specification findings remain open for author review.

---

### Finding 1 — Unguarded partial lookup of `King approach square` in `2.R6` and `2.F6`

- **Selecting rule:** `2.R6` (and symmetrically `2.F6`)
- **Exact instruction quotations:**
  - Definition (`King approach square`):
    > "**King approach square.** For rank play, this square is defined only when Black's king is on a rank immediately next to the rook's rank. Locate it in two steps.
    > 1. Find the square on Black's king's file, on the rank immediately next to the rook's rank on the opposite side from Black's king."
  - Rule `2.R6`:
    > "- **2.R6 King approach.** * Determine the king approach square anew from Black's king's current position. If our king is elsewhere, move it towards that square - Then after any Black move, continue with 2.R1."
- **Analysis:** `King approach square` is explicitly undefined when `|r_B - r_R| != 1` (and Step 1 also leaves the board if `r_R` is rank 1 with `r_B` on rank 2, or `r_R` is rank 8 with `r_B` on rank 7), yet `2.R6` unconditionally instructs determining the king approach square without checking that `|r_B - r_R| == 1` and `1 <= r_R <= 6` (0-indexed).
  - *Why it holds on games from `start_memory`:* Along valid play, phase two rank play maintains a rank cage (`r_W < r_R < r_B` or `r_B < r_R < r_W`, forcing `1 <= r_R <= 6`). Whenever `|r_B - r_R| >= 2`, either `|f_B - f_R| >= 2` or `|r_B - r_R| >= 3` (caught by `2.R1`), or `|f_B - f_R| == 1` and `|r_B - r_R| == 2` (caught by `2.R2`), while `f_B == f_R` with `|r_B - r_R| == 2` and `WK` on the opposite side of `r_R` is illegal with White to move because `WR` would already be checking `BK`. Thus `2.R6` relies on a non-trivial invariant across `2.R1`, `2.R2`, rank-cage preservation, and chess legality.
- **Concrete demonstration (direct `decide` call outside the rank-cage invariant):**
  - **FEN:** `8/8/4k3/8/8/8/4K2R/8 w - - 0 1`
  - **Method memory:** `('rule', '2.R1')`
  - **Concrete outcome:** No rank cage exists (`WK e2`, `WR h2`, `BK e6`), so `2.R1` cannot tighten; `|f_B - f_R| = 3` and `|r_B - r_R| = 4`, so `2.R2`–`2.R5` do not apply; `2.R6` attempts to locate the king approach square with `|r_B - r_R| = 4 != 1`, which the definition leaves undefined. `selector.py` preserves this gap and returns `{'gap': '2.R6', 'reason': "King approach square is undefined in rank play (Black's king is not on a rank immediately next to the rook's rank, or the opposite adjacent rank is off the board)."}` rather than falling through to `2.R7`.

---

### Finding 2 — Unchecked half-cage existence assumption in `Phase two` entry and `Select rank or file`

- **Selecting rule:** `Phase two` (`Select rank or file`)
- **Exact instruction quotations:**
  > "**Enter this phase whenever you reach it.**"
  >
  > "Before your first move in this phase, select the playing direction:
  > - If only a rank cage exists, the playing direction is rank play.
  > - Otherwise, if only a file cage exists, it is file play.
  > - Otherwise, both half cages exist: choose either direction."
- **Analysis:** Phase two's entry condition checks nothing, while the third bullet (`"Otherwise, both half cages exist: choose either direction."`) assumes that at least one half cage exists whenever phase two is entered. From `start_memory`, this invariant holds because phase one's entry condition (`"there is no half cage"`) intercepts initial positions without a half cage, and when leaving phase one via `1.1`, the rook stands on a safe square creating an unobstructed rank or file barrier that Black's king cannot cross or capture on its single reply. However, as written, `Select rank or file` does not define what happens if neither half cage exists.
- **Concrete demonstration (direct `decide` call with `('phase', 2)`):**
  - **FEN:** `8/8/4k3/8/8/8/4K2R/8 w - - 0 1`
  - **Method memory:** `('phase', 2)`
  - **Concrete outcome:** Neither a rank cage nor a file cage exists (`WK e2`, `WR h2`, `BK e6`). Treating the third bullet `"Otherwise..."` as a blind `else` would falsely treat zero cages as `"both half cages exist"`; `selector.py` checks `has_rc and has_fc` explicitly and returns `{'gap': 'Phase two', 'reason': 'Phase two direction selection reached with neither a rank cage nor a file cage.'}`.

---

### Finding 3 — Safety qualifier omitted from the maximization clause in `2.R1` and `2.F1`

- **Selecting rule:** `2.R1` (and symmetrically `2.F1`)
- **Exact instruction quotations:**
  - Rule `2.R1`:
    > "- **2.R1 Tighten the rank cage.** * If you can tighten the rank cage by moving the rook to a square Black's king does not attack, tighten as much as possible - Then after any Black move, continue with 2.R1."
  - Contrast with Rule `1.1`:
    > "- **1.1 Half cage now.** If the rook can make a half cage by moving to a square that Black's king does not attack or that our king guards, make the smallest rank cage or the smallest file cage such a move can make."
- **Competing readings and concrete line:**
  - **FEN:** `8/8/8/6k1/8/8/7R/K7 w - - 0 1`
  - **Method memory:** `None` (or `('rule', '2.R1')`)
  - **Actual play under the two readings:** Here `WK a1`, `WR h2`, `BK g5` form a rank cage of depth 7 (ranks 2–8). Moving `h2h3` creates a rank cage of depth 6 on `h3`, which `BK g5` does not attack, so the `"If ..."` condition of `2.R1` holds. However, `h2h4` tightens the rank cage further to depth 5 on `h4`, which `BK g5` *does* attack (`1. Rh4? Kxh4`, losing the rook and leaving a drawn K vs K position that cannot fulfill Phase two's `"Exit state: checkmate"`).
  - **Chosen reading:** Whereas `1.1` explicitly wrote `"such a move"`, `2.R1` and `2.F1` rely on pragmatic English scope for `"tighten as much as possible"` to remain restricted to `"moving the rook to a square Black's king does not attack"`. `selector.py` implements this safe-move restriction (returning `h2h3`).

---

### Finding 4 — Meta-instructions in `How to follow the instructions` that have no counterpart in the playing rules

- **Selecting rules:** `0.1`, `0.2`, `2.R5` (trap mate), `2.F5` (trap mate), and `1.1`
- **Exact instruction quotations:**
  1. Manoeuvre resumption:
     > "A **manoeuvre** is a sequence of numbered White moves, with a Black reply between successive moves. Perform its steps in order before resuming the rule checks as instructed."
  2. Cross-phase rule referrals:
     > "When an instruction refers you to a rule, resume checking at the rule you are referred to, without rechecking the phase's entry condition. This applies both within the current phase and when a rule in the current phase refers you to a rule in a later phase."
- **Analysis and concrete demonstration:**
  1. None of the four manoeuvres in `instructions.md` (`0.1`, `0.2`, `Trap mate in rank play (2.R5)`, `Trap mate in file play (2.F5)`) instructs resuming rule checks after its final step; all four end in `: mate. *`. In valid play they deliver checkmate on their final step, so no continuation is needed. If `decide` is called artificially with terminal memory `('ended', '0.1', 3)` on e.g. `8/8/4k3/8/8/8/4K2R/8 w - - 0 1`, `selector.py` returns `{'gap': '0.1', 'reason': 'Rule 0.1 stated that its move was mate and defines no continuation after a Black reply.'}`.
  2. No rule in `instructions.md` refers directly to a *rule* in a later phase: `1.1` says `"proceed to phase two"` (governed by phase entry, not rule referral), and all rule referrals (`continue with 1.1`, `continue with 2.R1`, `continue with 2.F1`) stay within their own phase.

---

### Finding 5 — Ordinal phrase `"Start with the first phase"` vs. phase titled `"Phase one"`

- **Selecting rule:** `0.1` vs `1.1` at initial phase selection (`memory = None`)
- **Exact instruction quotations:**
  > "Start with the first phase. Enter it only if its entry condition holds; otherwise proceed to the next phase."
  > "**Note:** Phases go forward only. Once you leave or skip a phase, the instructions never lead you back to it."
  > "### Phase zero: rare corner start"
  > "### Phase one: build a half cage"
- **Competing readings and concrete line:**
  - **FEN:** `k7/8/K7/1R6/8/8/8/8 w - - 0 1`
  - **Method memory:** `None`
  - **Chosen reading (sequential order — implemented in `selector.py`):** `"the first phase"` is the first phase listed (`Phase zero: rare corner start`). Its entry condition holds (`BK a8` in corner, `WK a6` and `BK a8` in opposition on file `a`, `WR b5` on neighbouring file `b`), selecting `0.1` step 1: `1. b5c5 a8b8 2. c5c4 b8a8 3. c4c8#` (checkmate in 3 moves).
  - **Alternative nominal reading (matching `"first"` to `"Phase one"`):** Starting at `Phase one` skips `Phase zero` permanently (`"Phases go forward only"`). On `k7/8/K7/1R6/8/8/8/8 w - - 0 1`, there is no half cage, so `Phase one` enters `1.1`, which plays `1. b5b7` (rank cage of depth 2 on `b7`, guarded by `WK a6`). That move immediately **stalemates** Black's king on `a8` (`1/2-1/2`) while `1.1` states `"Then after any Black move, proceed to phase two"`.

---

## 5. Main wording points

At most three wording points are listed here, distinguishing points that required active interpretive verification from points that were clear in context.

### 1. Implicit safety constraint inside `"tighten as much as possible"` (`2.R1` and `2.F1`)

- **Quoted phrase:**
  > "If you can tighten the rank cage by moving the rook to a square Black's king does not attack, tighten as much as possible" (`2.R1`; analogously `2.F1`)
- **Chosen reading:** Maximize tightening (minimize resulting cage depth) *over legal rook moves to squares Black's king does not attack*, not over all rook moves.
- **Practical consequence of another reading:** If the `"If ..."` clause were treated purely as a boolean gate and `"tighten as much as possible"` maximized over all rook moves, White would blunder the rook onto a square adjacent to Black's king whenever a safe partial tightening and an unsafe deeper tightening coexist (e.g., `8/8/8/6k1/8/8/7R/K7 w - - 0 1`, playing `h2h4?` into `Kxh4` instead of `h2h3`).
- **Confidence classification:** **Clear in context, verified because of asymmetric drafting.** In ordinary English, `"If you can X by doing Y, X as much as possible"` scopes the maximization to means `Y`; it caught attention only because `1.1` explicitly added `"such a move"` whereas `2.R1`/`2.F1` omitted it.

### 2. Binding `"one square inward"` in rook waiting moves (`2.R7`, `2.F7`, `2.R5.1`, `2.F5.1`)

- **Quoted phrases:**
  > "**Inward.** Away from the specified board edge or edges, towards the board's interior."
  > "Move the rook to the edge file farthest from Black's king's file. If it is already on that file, move it one square inward instead" (`2.R7`, `2.R5` step 1; analogously `"edge rank"` / `"that rank"` in `2.F7`, `2.F5` step 1)
- **Chosen reading:** `"that file"` (the farthest edge file, `a` or `h`) is `"the specified board edge"`, so moving one square inward steps the rook orthogonally off that edge file onto file `b` or `g` while staying on its current rank (and in file play, from rank `1` to `2` or `8` to `7` on its current file).
- **Practical consequence of another reading:** If `"towards the board's interior"` were read as allowing a 1-square step *along* the edge file towards central ranks `4–5` (e.g. `h7h6` instead of `h7g7`), a rook move changing rank in rank play would alter or destroy the rank cage (or loosen it by 1 rank, inviting repetition when `2.R1` immediately tightens back to `h7`!).
- **Confidence classification:** **Genuine uncertainty resolved directly from the definition.** Checking `"Away from the specified board edge"` in `## Definitions` resolved this cleanly because stepping along file `h` (`h7h6`) remains *on* the specified edge file rather than moving *away* from it.

### 3. Role of `"to check"`, `: mate.`, and `"A check on ... is mate"` (`0.1.3`, `0.2.3`, `2.R4`, `2.R5`, `2.F4`, `2.F5`, `2.R5.2`, `2.F5.2`)

- **Quoted phrases:**
  > "If the kings stand in opposition, move the rook onto Black's king's rank to check. A check on rank 1 or rank 8 is mate. If the check is on another rank, then after any Black move, continue with 2.R1." (`2.R4`; analogously `2.F4`)
  > "After Black's reply, move the rook onto Black's king's rank: mate. *" (`0.1` step 3, `2.F5` step 2; analogously `0.2` step 3, `2.R5` step 2)
- **Chosen reading:** Candidate selection uses only the geometric movement specification (legal rook move from outside Black's king's rank/file onto Black's king's rank/file), while `"A check on rank 1 or rank 8 is mate"` / `: mate.` determines `expect = 'mate'` (vs `expect = 'reply'` on ranks `2–7` / files `b–g`) without invoking `board.gives_check()` or `board.is_checkmate()` to filter moves.
- **Practical consequence of another reading:** Filtering candidates by `board.is_checkmate()` would violate the rule against letting `python-chess` choose moves or add safety filters and would convert any hypothetical non-mating move from `"a stated mate that is not mate"` into `"no move"`. Conversely, returning `expect = 'either'` on `2.R4`/`2.F4` would ignore the explicit rank/file partition (`rank 1 or rank 8` vs `another rank`).
- **Confidence classification:** **Genuine interface-mapping decision resolved by geometric proof and `selector-interface.md`.** Because rank/file cages (and the consecutive-line condition in `2.R5`/`2.F5`) keep White's king off Black's king's line and `2.R3`/`2.F3` keeps the rook at distance $\ge 2$, the unique rook move onto Black's king's rank/file always checks and mates on the stated edge lines anyway, making both candidate sets identical on reachable positions.
