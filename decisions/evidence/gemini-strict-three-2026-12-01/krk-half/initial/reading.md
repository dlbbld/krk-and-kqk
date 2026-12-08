# Independent First Reading: KRK Half-Board (`instructions.md`)

This document records a literal, zero-prior-knowledge reading of [instructions.md](file:///work/instructions.md) per [prompt.md](file:///work/prompt.md). It is written incrementally phase by phase before any selector code is written.

---

## 1. Rule Account

### 1.0 Global Control Flow, Candidate Selection, and Method Memory

- **Domain and initial state:**
  - Quote: *"We play White's king and rook against Black's king, with White to move in any legal position without castling rights."* / *"We assume that the halfmove clock is zero in the starting position."* ([instructions.md](file:///work/instructions.md#L3-L8))
- **Initial phase entry and phase progression:**
  - Quote: *"Start with the first phase. Enter it only if its entry condition holds; otherwise proceed to the next phase. Whenever you proceed to a phase, including when a rule tells you to do so, check its entry condition. If it does not hold, proceed to the next phase and apply the same check."* ([instructions.md](file:///work/instructions.md#L89-L92))
  - Note text (non-instructional): *"Note: Phases go forward only. Once you leave or skip a phase, the instructions never lead you back to it."* ([instructions.md](file:///work/instructions.md#L94-L95)) and *"Text introduced by **Note** provides explanation outside the playing instructions."* ([instructions.md](file:///work/instructions.md#L12-L13))
- **Rule checking within a phase and direct rule referrals:**
  - Quote: *"On entering a phase, check its rules in order and use the first one that supplies a candidate. If it supplies several candidates, any may be chosen."* ([instructions.md](file:///work/instructions.md#L103-L104))
  - Quote: *"When an instruction refers you to a rule, resume checking at the rule you are referred to, without rechecking the phase's entry condition. This applies both within the current phase and when a rule in the current phase refers you to a rule in a later phase. From there, check the rules in order and use the first one that supplies a candidate."* ([instructions.md](file:///work/instructions.md#L97-L101))
- **Manoeuvres:**
  - Quote: *"A **manoeuvre** is a sequence of numbered White moves, with a Black reply between successive moves. Perform its steps in order before resuming the rule checks as instructed."* ([instructions.md](file:///work/instructions.md#L76-L78))
  - Quote: *"The numbered steps in 0.1, 0.2 and the trap-mate manoeuvres for 2.R5 and 2.F5 are the moves of a manoeuvre."* ([instructions.md](file:///work/instructions.md#L86-L87))
- **Headings, `(*)` marks, and Exit states:**
  - Quote: *"Each rule and each manoeuvre step begins with a bold heading that describes its purpose. The headings add no instruction."* ([instructions.md](file:///work/instructions.md#L80-L81))
  - Quote: *"An instruction marked (\*) allows exactly one move when it applies. This applies to positions reached by following the method and adds no check for the player."* ([instructions.md](file:///work/instructions.md#L111-L113))
  - Quote: *"**Exit state** describes the position in which a phase is left: after Black's reply to the phase's last White move, or immediately after that White move if it delivers the phase's prescribed checkmate. A phase that can end the game says so in its exit state. It adds no check for the player."* ([instructions.md](file:///work/instructions.md#L115-L118))
- **Summary of method memory required across moves:**
  1. **Current execution pointer / continuation state:** Whether White is starting fresh (initial turn: test Phase zero entry), proceeding to a named phase (test that phase's entry condition), resuming at a referred rule (e.g. `1.1`, `2.R1`, `2.F1` without rechecking phase entry), awaiting a post-Black-reply conditional branch (`2.R5` / `2.F5` check whether rank/file cage still exists), or executing a numbered step (`1`, `2`, `3`) of an active manoeuvre (`0.1`, `0.2`, `2.R5` trap mate, `2.F5` trap mate).
  2. **Chosen playing direction in Phase two (`rank` or `file`):** Set once upon entering Phase two (*"Before your first move in this phase, select the playing direction ... Keep the chosen playing direction for the rest of the game."*, [instructions.md](file:///work/instructions.md#L175-L183)).

---

### 1.1 Phase Zero: Rare Corner Start

- **Phase entry condition:**
  - Quote: *"**Enter if:** Black's king is in a corner, the kings are in opposition, and either the kings share a file and the rook stands on the neighbouring file, or the kings share a rank and the rook stands on the neighbouring rank."* ([instructions.md](file:///work/instructions.md#L124-L126))
  - Supporting definition: *"**Opposition.** The kings share a rank or file with one square between them."* ([instructions.md](file:///work/instructions.md#L19))
- **Stated exit state:**
  - Quote: *"**Exit state:** checkmate."* ([instructions.md](file:///work/instructions.md#L128))
- **Memory read / set on phase entry:**
  - Reads: Whether this is the initial move of the game (or a phase-entry check at Phase zero).
  - Sets: Enters Phase zero if the condition holds; otherwise proceeds to Phase one (checking Phase one's entry condition).

#### Rule `0.1` — Kings sharing a file (3-move manoeuvre)
- **Rule condition:**
  - Quote: *"If the kings share a file, perform this three-move manoeuvre:"* ([instructions.md](file:///work/instructions.md#L129-L130))
- **Multiplicity mark:** Each step `0.1.1`, `0.1.2`, `0.1.3` is marked `*` (claims exactly one move per step). No choice at rule or step level.
- **Step `0.1.1` (Prepare rook waiting move, marked `*`):**
  - **Condition:** Active when `0.1` is selected.
  - **Candidate set & ties:** *"Move the rook to file c if the kings are on file a, or to file f if the kings are on file h. \*"* ([instructions.md](file:///work/instructions.md#L132-L133)). Because a rook changes file only along its current rank, at most one legal rook move reaches the target file (`c` or `f`) on the rook's current rank. No ties if legal and unobstructed (both kings are on file `a` or `h`, rook starts on `b` or `g`).
  - **Memory read / set:** Sets continuation state to `0.1` step 2 after Black's reply.
  - **Continuation:** *"After Black's reply"* proceed to step `0.1.2`. (Note: Could step `0.1.1` end the game before Black replies? On `a8`/`a6`, the rook starts on `b1..b7`; moving to `c1..c7` never attacks `a8` and always leaves `b8` unattacked, so Black always has `Kb8`.)
- **Step `0.1.2` (Rook waiting move, marked `*`):**
  - **Condition:** Active on White's turn following `0.1.1` and Black's reply.
  - **Candidate set & ties:** *"After Black's reply, move the rook one square along its file farther from Black's king's rank. If that would leave the board, move it one square the other way instead. \*"* ([instructions.md](file:///work/instructions.md#L134-L136)). Single target square along the rook's current file (`c` or `f`).
  - **Memory read / set:** Reads active manoeuvre step `0.1.2`; sets active manoeuvre step to `0.1.3`.
  - **Continuation:** *"After Black's reply"* proceed to step `0.1.3`.
- **Step `0.1.3` (Rank mate, marked `*`):**
  - **Condition:** Active on White's turn following `0.1.2` and Black's reply.
  - **Candidate set & ties:** *"After Black's reply, move the rook onto Black's king's rank: mate. \*"* ([instructions.md](file:///work/instructions.md#L137-L138)). Single target square on the rook's current file (`c` or `f`) and Black's king's rank (`1` or `8`).
  - **Memory read / set:** Reads active manoeuvre step `0.1.3`; manoeuvre ends.
  - **Result / continuation:** Prescribed checkmate (*": mate."*, matching `Exit state: checkmate`). Notice that `How to follow the instructions` says *"Perform its steps in order before resuming the rule checks as instructed"*, while `0.1.3` gives no further rule referral because it states `: mate.` (if a position ever failed to be mate after `0.1.3`, there is no post-`0.1` continuation specified).

#### Rule `0.2` — Kings sharing a rank (3-move manoeuvre)
- **Rule condition:**
  - Quote: *"**0.2 Kings sharing a rank.** Perform this three-move manoeuvre:"* ([instructions.md](file:///work/instructions.md#L139-L140)).
  - Note on literal wording: Because bold headings *"add no instruction"* ([instructions.md](file:///work/instructions.md#L81)), `0.2` has no explicit `If ...` clause in its instructional text; it is reached within Phase zero whenever `0.1` does not supply a candidate (which under Phase zero's entry condition means the kings share rank 1 or rank 8 and the rook stands on rank 2 or rank 7).
- **Multiplicity mark:** Each step `0.2.1`, `0.2.2`, `0.2.3` is marked `*` (claims exactly one move per step). No choice.
- **Step `0.2.1` (Prepare rook waiting move, marked `*`):**
  - **Condition:** Active when `0.2` is selected.
  - **Candidate set & ties:** *"Move the rook to rank 3 if the kings are on rank 1, or to rank 6 if the kings are on rank 8. \*"* ([instructions.md](file:///work/instructions.md#L142-L143)). Single target square along the rook's current file.
  - **Memory read / set:** Sets active manoeuvre step to `0.2.2`.
  - **Continuation:** *"After Black's reply"* proceed to step `0.2.2`.
- **Step `0.2.2` (Rook waiting move, marked `*`):**
  - **Condition:** Active on White's turn following `0.2.1` and Black's reply.
  - **Candidate set & ties:** *"After Black's reply, move the rook one square along its rank farther from Black's king's file. If that would leave the board, move it one square the other way instead. \*"* ([instructions.md](file:///work/instructions.md#L144-L146)). Single target square along the rook's current rank (`3` or `6`).
  - **Memory read / set:** Reads active manoeuvre step `0.2.2`; sets active manoeuvre step to `0.2.3`.
  - **Continuation:** *"After Black's reply"* proceed to step `0.2.3`.
- **Step `0.2.3` (File mate, marked `*`):**
  - **Condition:** Active on White's turn following `0.2.2` and Black's reply.
  - **Candidate set & ties:** *"After Black's reply, move the rook onto Black's king's file: mate. \*"* ([instructions.md](file:///work/instructions.md#L147-L148)). Single target square on the rook's current rank (`3` or `6`) and Black's king's file (`a` or `h`).
  - **Memory read / set:** Reads active manoeuvre step `0.2.3`; manoeuvre ends.
  - **Result / continuation:** Prescribed checkmate (*": mate."*, matching `Exit state: checkmate`). No post-manoeuvre rule referral is given.

---

### 1.2 Phase One: Build a Half Cage

- **Phase entry condition:**
  - Quote: *"**Enter if:** there is no half cage."* ([instructions.md](file:///work/instructions.md#L152))
  - Supporting definitions:
    - *"**Rank cage.** A rank cage exists when the kings are on opposite sides of the rook's rank. It consists of all ranks from the rook's rank to the edge rank on Black's king's side (rank 1 or 8), including both."* ([instructions.md](file:///work/instructions.md#L32-L34))
    - *"**File cage.** A file cage exists when the kings are on opposite sides of the rook's file. It consists of all files from the rook's file to the edge file on Black's king's side (the a-file or h-file), including both."* ([instructions.md](file:///work/instructions.md#L36-L38))
    - *"**Half cage.** A rank cage or a file cage."* ([instructions.md](file:///work/instructions.md#L40))
    - *"**Depth.** The number of ranks in a rank cage or files in a file cage. A smaller half cage has a smaller depth."* ([instructions.md](file:///work/instructions.md#L42-L43))
- **Stated exit state:**
  - Quote: *"**Exit state:** a half cage."* ([instructions.md](file:///work/instructions.md#L154))
- **Memory read / set on phase entry:**
  - Reads: Current phase progression check (reached when Phase zero's entry condition did not hold).
  - Sets: Enters Phase one if neither a rank cage nor a file cage exists; otherwise proceeds to Phase two.

#### Rule `1.1` — Half cage now
- **Rule condition:**
  - Quote: *"If the rook can make a half cage by moving to a square that Black's king does not attack or that our king guards,"* ([instructions.md](file:///work/instructions.md#L155-L156))
  - Supporting definitions:
    - *"**Square guarded by our king.** A square next to our king, including diagonally."* ([instructions.md](file:///work/instructions.md#L21-L22))
    - *"**Square attacked by Black's king.** A square next to Black's king, including diagonally."* ([instructions.md](file:///work/instructions.md#L24-L25))
- **Multiplicity mark:** Unmarked — **allows a choice** (up to 2 moves: one smallest rank-cage move and one smallest file-cage move).
- **Candidate set & ties:**
  - Quote: *"make the smallest rank cage or the smallest file cage such a move can make. If both can be made, either may be chosen, even when their depths differ"* ([instructions.md](file:///work/instructions.md#L156-L158)).
  - Candidate determination:
    1. Filter legal rook moves to destination squares `(f, r)` that are either not adjacent (orthogonally or diagonally) to Black's king or are adjacent (orthogonally or diagonally) to White's king.
    2. Among such moves whose destination creates a rank cage (`(r_WK - r) * (r_BK - r) < 0`), take the move(s) minimizing rank-cage depth (`r` if `r_BK < r`, else `9 - r`). Because a rook starting without a half cage can only change its rank by moving along its current file, each target rank has at most one legal rook move and distinct target ranks have distinct depths, so at most one move achieves the smallest rank cage.
    3. Among such moves whose destination creates a file cage (`(f_WK - f) * (f_BK - f) < 0`), take the move(s) minimizing file-cage depth (`f` if `f_BK < f`, else `9 - f`, using 1-based file indices). By the symmetric argument along the rook's current rank, at most one move achieves the smallest file cage.
    4. Take the union of the minimal-depth safe rank-cage move (if any) and the minimal-depth safe file-cage move (if any). Both are returned as tied candidates when both exist, even if one has smaller depth than the other.
- **Memory read / set:**
  - Reads: Current rule pointer (`1.1`, either on entering Phase one or via continuation from `1.2`, `1.3`, or `1.4`).
  - Sets: Continuation after Black's move to `"proceed to phase two"`.
- **Result / continuation:**
  - Quote: *"- Then after any Black move, proceed to phase two."* ([instructions.md](file:///work/instructions.md#L158-L159)).
  - Note: Phase one's exit state is `a half cage` (not `checkmate`), and `1.1` assumes the game continues (*"after any Black move, proceed to phase two"*).

#### Rule `1.2` — Reach the edge
- **Rule condition:**
  - Quote: *"If the rook is off the edge,"* ([instructions.md](file:///work/instructions.md#L160)) (and `1.1` supplied no candidate).
- **Multiplicity mark:** Unmarked — **allows a choice**.
- **Candidate set & ties:**
  - Quote: *"move it to any edge square that Black's king does not attack"* ([instructions.md](file:///work/instructions.md#L160-L161)).
  - Candidate determination: All legal rook moves to an edge square (file `a`, file `h`, rank `1`, or rank `8`) that is not adjacent (including diagonally) to Black's king. Notice that unlike `1.1`, `1.2` does **not** include `"or that our king guards"`. Any such move may be chosen (up to 4 candidates).
- **Memory read / set:**
  - Sets: Continuation after Black's reply to rule `1.1` (*"continue with 1.1"*, which resumes at `1.1` without rechecking Phase one's entry condition per [instructions.md](file:///work/instructions.md#L97-L98)).
- **Result / continuation:**
  - Quote: *"- Then after any Black move, continue with 1.1."* ([instructions.md](file:///work/instructions.md#L161-L162)).

#### Rule `1.3` — Go to a corner
- **Rule condition:**
  - Quote: *"If the rook is not in a corner,"* ([instructions.md](file:///work/instructions.md#L163)) (and `1.1`–`1.2` supplied no candidate, so the rook is on an edge non-corner square).
- **Multiplicity mark:** Unmarked — **allows a choice**.
- **Candidate set & ties:**
  - Quote: *"move it to a corner where Black's king does not attack it"* ([instructions.md](file:///work/instructions.md#L163-L164)) — also *"On entering a phase, check its rules in order and use the first one that supplies a candidate. If it supplies several candidates, any may be chosen."* ([instructions.md](file:///work/instructions.md#L103-L104)).
  - Candidate determination: All legal rook moves whose destination is in `{a1, h1, a8, h8}` and is not adjacent (including diagonally) to Black's king. Neither `"or that our king guards"` nor any tie-breaker between two reachable safe corners is stated; up to 2 candidates.
- **Memory read / set:**
  - Sets: Continuation after Black's reply to rule `1.1`.
- **Result / continuation:**
  - Quote: *"- Then after any Black move, continue with 1.1."* ([instructions.md](file:///work/instructions.md#L164-L165)).

#### Rule `1.4` — Go to another corner
- **Rule condition:**
  - Unconditional in text (reached only when `1.1`–`1.3` supply no candidate, i.e., when the rook already stands in a corner).
- **Multiplicity mark:** Unmarked — **allows a choice**.
- **Candidate set & ties:**
  - Quote: *"Move the rook to another corner where Black's king does not attack it"* ([instructions.md](file:///work/instructions.md#L166-L167)).
  - Candidate determination: All legal rook moves to a corner in `{a1, h1, a8, h8}` (different from the rook's current square, automatic for any legal chess move) not adjacent to Black's king. Up to 2 candidates.
- **Memory read / set:**
  - Sets: Continuation after Black's reply to rule `1.1`.
- **Result / continuation:**
  - Quote: *"- Then after any Black move, continue with 1.1."* ([instructions.md](file:///work/instructions.md#L167)).

---

### 1.3 Phase Two: Shrink the Half Cage and Mate — Entry, Direction Selection, and Rank Play (`2.R1`–`2.R7`)

- **Phase entry condition:**
  - Quote: *"**Enter this phase whenever you reach it.**"* ([instructions.md](file:///work/instructions.md#L171))
- **Stated exit state:**
  - Quote: *"**Exit state:** checkmate."* ([instructions.md](file:///work/instructions.md#L173))
- **Direction selection on phase entry (`Select rank or file`):**
  - Quote:
    > *"Before your first move in this phase, select the playing direction:*
    > *- If only a rank cage exists, the playing direction is rank play.*
    > *- Otherwise, if only a file cage exists, it is file play.*
    > *- Otherwise, both half cages exist: choose either direction.*
    > *Keep the chosen playing direction for the rest of the game. Continue immediately with the corresponding rank or file instructions below and make a move."* ([instructions.md](file:///work/instructions.md#L177-L185))
  - **Candidate set & ties at direction selection:** If both a rank cage and a file cage exist on entering Phase two, **both** playing directions (`rank` and `file`) are permitted choices; the allowed candidates on that first Phase-two move are the union of the candidates produced by `2.R1`–`2.R7` (setting remembered direction = `rank`) and the candidates produced by `2.F1`–`2.F7` (setting remembered direction = `file`). (If neither half cage existed upon reaching Phase two, the third branch `"Otherwise, both half cages exist"` would fail its stated premise — an instruction-gap condition in code if ever reached.)
  - **Memory read / set:** Sets `playing_direction` (`rank` or `file`) permanently for the rest of the game.

#### Rule `2.R1` — Tighten the rank cage (marked `*`)
- **Rule condition:**
  - Quote: *"If you can tighten the rank cage by moving the rook to a square Black's king does not attack,"* ([instructions.md](file:///work/instructions.md#L188-L189))
  - Supporting definitions:
    - *"**Tightening.** Reducing the depth of a half cage."* ([instructions.md](file:///work/instructions.md#L45))
    - *"**Depth.** The number of ranks in a rank cage or files in a file cage. A smaller half cage has a smaller depth."* ([instructions.md](file:///work/instructions.md#L42-L43))
- **Multiplicity mark:** Marked `*` (claims exactly one move when applicable).
- **Candidate set & ties:**
  - Quote: *"tighten as much as possible"* ([instructions.md](file:///work/instructions.md#L189-L190)).
  - Candidate determination: Requires a rank cage to exist currently with depth $D_0$, and considers legal rook moves to squares `(f, r)` not adjacent (including diagonally) to Black's king such that a rank cage still exists after the move (`(r_WK - r) * (r_BK - r) < 0`) with new depth $D < D_0$. Because changing the rook's rank requires moving along its current file `f_R`, each candidate rank has at most one destination square and a distinct depth, so minimizing $D$ selects at most one move. Notice `"or that our king guards"` is **not** present in `2.R1` (unlike `1.1`).
- **Memory read / set:** Reads `playing_direction == rank`; sets continuation to `2.R1`.
- **Result / continuation:**
  - Quote: *"- Then after any Black move, continue with 2.R1."* ([instructions.md](file:///work/instructions.md#L190)).

#### Rule `2.R2` — Tightening square attacked (marked `*`)
- **Rule condition:**
  - Quote: *"If Black's king is a knight's move from the rook and there is one rank between them,"* ([instructions.md](file:///work/instructions.md#L191-L192)) — i.e., `|f_BK - f_R| == 1` and `|r_BK - r_R| == 2` (reached when `2.R1` supplied no candidate).
- **Multiplicity mark:** Marked `*` (claims exactly one move).
- **Candidate set & ties:**
  - Quote: *"move the rook to the edge file farthest from Black's king's file"* ([instructions.md](file:///work/instructions.md#L193-L194)).
  - Candidate determination: Because the board has 8 files, `|f_BK - a|` and `|f_BK - h|` are never equal (`f_BK` in `a..d` -> file `h`; `f_BK` in `e..h` -> file `a`). Moving the rook along its current rank to that edge file yields at most one legal move. (Since `|f_BK - f_R| == 1` while the farthest edge file has `|f_BK - f_edge| >= 4`, the rook never already occupies that edge file.)
- **Memory read / set:** Reads `playing_direction == rank`; sets continuation to `2.R1`.
- **Result / continuation:**
  - Quote: *"- Then after any Black move, continue with 2.R1."* ([instructions.md](file:///work/instructions.md#L194)).

#### Rule `2.R3` — Evade rook (marked `*`)
- **Rule condition:**
  - Quote: *"If Black's king attacks the rook (it does not matter whether our own king guards it or not),"* ([instructions.md](file:///work/instructions.md#L195-L196)) — i.e., Black's king is adjacent orthogonally or diagonally to the rook's current square (reached when `2.R1`–`2.R2` supplied no candidate).
- **Multiplicity mark:** Marked `*` (claims exactly one move).
- **Candidate set & ties:**
  - Quote: *"move the rook to the edge file farthest from Black's king's file"* ([instructions.md](file:///work/instructions.md#L196-L197)).
  - Candidate determination: Move the rook along its current rank to file `h` (if `f_BK` in `a..d`) or file `a` (if `f_BK` in `e..h`). Since `|f_BK - f_R| <= 1` and `|f_BK - f_edge| >= 4`, the rook is never already on `f_edge`.
- **Memory read / set:** Reads `playing_direction == rank`; sets continuation to `2.R1`.
- **Result / continuation:**
  - Quote: *"- Then after any Black move, continue with 2.R1."* ([instructions.md](file:///work/instructions.md#L197-L198)).

#### Rule `2.R4` — Check in king opposition (marked `*`)
- **Rule condition:**
  - Quote: *"If the kings stand in opposition,"* ([instructions.md](file:///work/instructions.md#L199)) — per definition, the kings share a rank or file with one square between them (reached when `2.R1`–`2.R3` supplied no candidate).
- **Multiplicity mark:** Marked `*` (claims exactly one move).
- **Candidate set & ties:**
  - Quote: *"move the rook onto Black's king's rank to check."* ([instructions.md](file:///work/instructions.md#L199-L200)).
  - Candidate determination: Legal rook move(s) along the rook's current file onto `(f_R, r_BK)` that deliver check. (Note: `"to check"` either describes the consequence of moving onto `r_BK` or filters to moves that deliver check; when `r_WK != r_BK` and `f_R != f_BK`, moving to `(f_R, r_BK)` always delivers check unless obstructed.)
- **Memory read / set:** Reads `playing_direction == rank`; if `r_BK` is neither rank 1 nor rank 8, sets continuation to `2.R1`; if `r_BK` is rank 1 or rank 8, expects terminal mate.
- **Result / continuation:**
  - Quote: *"A check on rank 1 or rank 8 is mate. If the check is on another rank, then after any Black move, continue with 2.R1."* ([instructions.md](file:///work/instructions.md#L200-L202)). Explicit termination authorization applies when the check is on rank 1 or rank 8.

#### Rule `2.R5` — Check with mate trap (marked `*`)
- **Rule condition:**
  - Quote: *"If our king, the rook and Black's king stand on three consecutive ranks with the rook on the middle one, Black's king is not on rank 1 or rank 8, and either our king is on file c with Black's king on file a or b, or our king is on file f with Black's king on file g or h,"* ([instructions.md](file:///work/instructions.md#L203-L207)) (reached when `2.R1`–`2.R4` supplied no candidate).
- **Multiplicity mark:** Marked `*` (claims exactly one move).
- **Candidate set & ties:**
  - Quote: *"move the rook onto Black's king's rank to check"* ([instructions.md](file:///work/instructions.md#L207)).
  - Candidate determination: Single rook move along `f_R` to `(f_R, r_BK)` delivering check.
- **Memory read / set:** Reads `playing_direction == rank`; sets a post-Black-reply conditional continuation (`post_2R5`): inspect whether a rank cage still exists after Black's reply.
- **Result / continuation:**
  - Quote: *"- Then after Black's reply, if we still have a rank cage, continue with 2.R1. Otherwise perform the [trap mate in rank play](#trap-mate-in-rank-play-2r5)."* ([instructions.md](file:///work/instructions.md#L207-L209)).

#### Rule `2.R6` — King approach (marked `*`)
- **Rule condition:**
  - Quote: *"Determine the king approach square anew from Black's king's current position. If our king is elsewhere,"* ([instructions.md](file:///work/instructions.md#L210-L211)) (reached when `2.R1`–`2.R5` supplied no candidate).
  - Supporting definitions:
    - *"**King approach square.** For rank play, this square is defined only when Black's king is on a rank immediately next to the rook's rank. Locate it in two steps. 1. Find the square on Black's king's file, on the rank immediately next to the rook's rank on the opposite side from Black's king. 2. From that square, count one square along the same rank towards file h if Black's king is on files a-d, or towards file a if Black's king is on files e-h. This is the king approach square."* ([instructions.md](file:///work/instructions.md#L49-L57))
    - *"**Moving our king towards a square.** Step towards it along the shared rank or file. If neither is shared, step diagonally, reducing both coordinate differences."* ([instructions.md](file:///work/instructions.md#L70-L72))
- **Multiplicity mark:** Marked `*` (claims exactly one move).
- **Candidate set & ties:**
  - Quote: *"move it towards that square"* ([instructions.md](file:///work/instructions.md#L211-L212)).
  - Candidate determination:
    - First, Black's king must be on a rank immediately next to `r_R` (`|r_BK - r_R| == 1`); otherwise the king approach square is **undefined** by the explicit `"defined only when"` clause (in code, reaching `2.R6` with `|r_BK - r_R| != 1` must raise a labelled instruction-gap result rather than inventing a target).
    - Second, if White's king already occupies the king approach square (`"If our king is elsewhere"` is false), `2.R6` does not apply and checking continues to `2.R7`.
    - Third, if White's king is elsewhere, the step `(sign(f_target - f_WK), sign(r_target - r_WK))` specifies a unique destination square for White's king.
- **Memory read / set:** Reads `playing_direction == rank`; sets continuation to `2.R1` (note: even if White's king arrives on the king approach square on this move, the continuation after Black's reply is `2.R1`, and if `2.R6` is reached again on a later turn, the king approach square is recomputed *"anew from Black's king's current position"*).
- **Result / continuation:**
  - Quote: *"- Then after any Black move, continue with 2.R1."* ([instructions.md](file:///work/instructions.md#L212)).

#### Rule `2.R7` — Rook waiting move (marked `*`)
- **Rule condition:**
  - Unconditional fallback of Rank Instructions (reached when `2.R1`–`2.R6` supply no candidate, in particular when White's king already occupies the king approach square).
- **Multiplicity mark:** Marked `*` (claims exactly one move).
- **Candidate set & ties:**
  - Quote: *"Move the rook to the edge file farthest from Black's king's file. If it is already on that file, move it one square inward instead"* ([instructions.md](file:///work/instructions.md#L213-L215)).
  - Supporting definition: *"**Inward.** Away from the specified board edge or edges, towards the board's interior."* ([instructions.md](file:///work/instructions.md#L27-L28)).
  - Candidate determination: Let `f_edge` be file `h` if `f_BK` in `a..d`, else file `a`. If `f_R != f_edge`, move the rook along `r_R` to `(f_edge, r_R)`; if `f_R == f_edge`, move the rook along `r_R` one square away from `f_edge` (`a -> b` or `h -> g`). Unique square.
- **Memory read / set:** Reads `playing_direction == rank`; sets continuation to `2.R1`.
- **Result / continuation:**
  - Quote: *"- Then after any Black move, continue with 2.R1."* ([instructions.md](file:///work/instructions.md#L215)).

---

### 1.4 Phase Two: File Play (`2.F1`–`2.F7`) and Trap Mate Manoeuvres (`2.R5`, `2.F5`)

#### Rule `2.F1` — Tighten the file cage (marked `*`)
- **Rule condition:**
  - Quote: *"If you can tighten the file cage by moving the rook to a square Black's king does not attack,"* ([instructions.md](file:///work/instructions.md#L218-L219)).
- **Multiplicity mark:** Marked `*` (claims exactly one move when applicable).
- **Candidate set & ties:**
  - Quote: *"tighten as much as possible"* ([instructions.md](file:///work/instructions.md#L219-L220)).
  - Candidate determination: Requires a file cage to exist currently with depth $D_0$, and selects the legal rook move along the rook's current rank `r_R` to a square `(f, r_R)` not adjacent (including diagonally) to Black's king such that `(f_WK - f) * (f_BK - f) < 0` and the new file-cage depth $D < D_0$ is minimized. Unique square when applicable; `"or that our king guards"` is absent.
- **Memory read / set:** Reads `playing_direction == file`; sets continuation to `2.F1`.
- **Result / continuation:**
  - Quote: *"- Then after any Black move, continue with 2.F1."* ([instructions.md](file:///work/instructions.md#L220)).

#### Rule `2.F2` — Tightening square attacked (marked `*`)
- **Rule condition:**
  - Quote: *"If Black's king is a knight's move from the rook and there is one file between them,"* ([instructions.md](file:///work/instructions.md#L221-L222)) — i.e., `|f_BK - f_R| == 2` and `|r_BK - r_R| == 1` (reached when `2.F1` supplied no candidate).
- **Multiplicity mark:** Marked `*` (claims exactly one move).
- **Candidate set & ties:**
  - Quote: *"move the rook to the edge rank farthest from Black's king's rank"* ([instructions.md](file:///work/instructions.md#L223-L224)).
  - Candidate determination: Move the rook along `f_R` to rank `8` (if `r_BK` in `1..4`) or rank `1` (if `r_BK` in `5..8`). Unique square.
- **Memory read / set:** Reads `playing_direction == file`; sets continuation to `2.F1`.
- **Result / continuation:**
  - Quote: *"- Then after any Black move, continue with 2.F1."* ([instructions.md](file:///work/instructions.md#L224)).

#### Rule `2.F3` — Evade rook (marked `*`)
- **Rule condition:**
  - Quote: *"If Black's king attacks the rook (it does not matter whether our own king guards it or not),"* ([instructions.md](file:///work/instructions.md#L225-L226)) (reached when `2.F1`–`2.F2` supplied no candidate).
- **Multiplicity mark:** Marked `*` (claims exactly one move).
- **Candidate set & ties:**
  - Quote: *"move the rook to the edge rank farthest from Black's king's rank"* ([instructions.md](file:///work/instructions.md#L226-L227)).
  - Candidate determination: Move the rook along `f_R` to rank `8` (if `r_BK` in `1..4`) or rank `1` (if `r_BK` in `5..8`). Unique square.
- **Memory read / set:** Reads `playing_direction == file`; sets continuation to `2.F1`.
- **Result / continuation:**
  - Quote: *"- Then after any Black move, continue with 2.F1."* ([instructions.md](file:///work/instructions.md#L227-L228)).

#### Rule `2.F4` — Check in king opposition (marked `*`)
- **Rule condition:**
  - Quote: *"If the kings stand in opposition,"* ([instructions.md](file:///work/instructions.md#L229)) (reached when `2.F1`–`2.F3` supplied no candidate).
- **Multiplicity mark:** Marked `*` (claims exactly one move).
- **Candidate set & ties:**
  - Quote: *"move the rook onto Black's king's file to check."* ([instructions.md](file:///work/instructions.md#L229-L230)).
  - Candidate determination: Single rook move along `r_R` to `(f_BK, r_R)` delivering check.
- **Memory read / set:** Reads `playing_direction == file`; if `f_BK` is not `a` or `h`, sets continuation to `2.F1`; if `f_BK` is `a` or `h`, expects terminal mate.
- **Result / continuation:**
  - Quote: *"A check on the a-file or h-file is mate. If the check is on another file, then after any Black move, continue with 2.F1."* ([instructions.md](file:///work/instructions.md#L230-L232)). Explicit termination authorization applies when the check is on the `a`-file or `h`-file.

#### Rule `2.F5` — Check with mate trap (marked `*`)
- **Rule condition:**
  - Quote: *"If our king, the rook and Black's king stand on three consecutive files with the rook on the middle one, Black's king is not on file a or file h, and either our king is on rank 3 with Black's king on rank 1 or 2, or our king is on rank 6 with Black's king on rank 7 or 8,"* ([instructions.md](file:///work/instructions.md#L233-L237)) (reached when `2.F1`–`2.F4` supplied no candidate).
- **Multiplicity mark:** Marked `*` (claims exactly one move).
- **Candidate set & ties:**
  - Quote: *"move the rook onto Black's king's file to check"* ([instructions.md](file:///work/instructions.md#L237)).
  - Candidate determination: Single rook move along `r_R` to `(f_BK, r_R)` delivering check.
- **Memory read / set:** Reads `playing_direction == file`; sets post-Black-reply conditional continuation (`post_2F5`) testing whether a file cage still exists after Black's reply.
- **Result / continuation:**
  - Quote: *"- Then after Black's reply, if we still have a file cage, continue with 2.F1. Otherwise perform the [trap mate in file play](#trap-mate-in-file-play-2f5)."* ([instructions.md](file:///work/instructions.md#L237-L239)).

#### Rule `2.F6` — King approach (marked `*`)
- **Rule condition:**
  - Quote: *"Determine the king approach square anew from Black's king's current position. If our king is elsewhere,"* ([instructions.md](file:///work/instructions.md#L240-L241)) (reached when `2.F1`–`2.F5` supplied no candidate).
  - Supporting definition: *"**King approach square.** ... For file play, this square is defined only when Black's king is on a file immediately next to the rook's file. Locate it in two steps. 1. Find the square on Black's king's rank, on the file immediately next to the rook's file on the opposite side from Black's king. 2. From that square, count one square along the same file towards rank 8 if Black's king is on ranks 1-4, or towards rank 1 if Black's king is on ranks 5-8. This is the king approach square."* ([instructions.md](file:///work/instructions.md#L59-L66)).
- **Multiplicity mark:** Marked `*` (claims exactly one move).
- **Candidate set & ties:**
  - Quote: *"move it towards that square"* ([instructions.md](file:///work/instructions.md#L241-L242)).
  - Candidate determination: Requires `|f_BK - f_R| == 1` (otherwise the king approach square is undefined -> labelled instruction-gap error in code). If White's king already occupies the king approach square, `2.F6` does not apply and checking continues to `2.F7`. Otherwise `Moving our king towards a square` yields a unique king step `(sign(f_target - f_WK), sign(r_target - r_WK))`.
- **Memory read / set:** Reads `playing_direction == file`; sets continuation to `2.F1`.
- **Result / continuation:**
  - Quote: *"- Then after any Black move, continue with 2.F1."* ([instructions.md](file:///work/instructions.md#L242)).

#### Rule `2.F7` — Rook waiting move (marked `*`)
- **Rule condition:**
  - Unconditional fallback of File Instructions (reached when `2.F1`–`2.F6` supply no candidate).
- **Multiplicity mark:** Marked `*` (claims exactly one move).
- **Candidate set & ties:**
  - Quote: *"Move the rook to the edge rank farthest from Black's king's rank. If it is already on that rank, move it one square inward instead"* ([instructions.md](file:///work/instructions.md#L243-L245)).
  - Candidate determination: Let `r_edge` be rank `8` if `r_BK` in `1..4`, else rank `1`. If `r_R != r_edge`, move the rook along `f_R` to `(f_R, r_edge)`; if `r_R == r_edge`, move the rook along `f_R` one square away from `r_edge` (`1 -> 2` or `8 -> 7`). Unique square.
- **Memory read / set:** Reads `playing_direction == file`; sets continuation to `2.F1`.
- **Result / continuation:**
  - Quote: *"- Then after any Black move, continue with 2.F1."* ([instructions.md](file:///work/instructions.md#L245)).

#### Trap Mate in Rank Play (`2.R5` Manoeuvre)
- **Entry condition:** Triggered from `2.R5`'s continuation after Black's reply when *"we still have a rank cage"* is false ([instructions.md](file:///work/instructions.md#L208-L209)).
- **Step `2.R5.1` (Rook waiting move, marked `*`):**
  - Quote: *"1. **Rook waiting move.** Move the rook to the edge file farthest from Black's king's file. If it is already on that file, move it one square inward instead. \*"* ([instructions.md](file:///work/instructions.md#L251-L253)).
  - Candidate set: Single rook move along `r_R` to `f_edge` (`h` if `f_BK` in `a..d`, `a` if `f_BK` in `e..h`), or if `f_R == f_edge`, one square inward (`a -> b`, `h -> g`).
  - Memory / continuation: Advances active manoeuvre state to `2.R5.2` after Black's reply.
- **Step `2.R5.2` (File mate, marked `*`):**
  - Quote: *"2. **File mate.** After Black's reply, move the rook onto Black's king's file: mate. \*"* ([instructions.md](file:///work/instructions.md#L254-L255)).
  - Candidate set: Single rook move along `r_R` to `(f_BK, r_R)`.
  - Result / continuation: Prescribed checkmate (*": mate."*, matching Phase two's `Exit state: checkmate`). No post-manoeuvre referral is stated.

#### Trap Mate in File Play (`2.F5` Manoeuvre)
- **Entry condition:** Triggered from `2.F5`'s continuation after Black's reply when *"we still have a file cage"* is false ([instructions.md](file:///work/instructions.md#L238-L239)).
- **Step `2.F5.1` (Rook waiting move, marked `*`):**
  - Quote: *"1. **Rook waiting move.** Move the rook to the edge rank farthest from Black's king's rank. If it is already on that rank, move it one square inward instead. \*"* ([instructions.md](file:///work/instructions.md#L261-L263)).
  - Candidate set: Single rook move along `f_R` to `r_edge` (`8` if `r_BK` in `1..4`, `1` if `r_BK` in `5..8`), or if `r_R == r_edge`, one square inward (`1 -> 2`, `8 -> 7`).
  - Memory / continuation: Advances active manoeuvre state to `2.F5.2` after Black's reply.
- **Step `2.F5.2` (Rank mate, marked `*`):**
  - Quote: *"2. **Rank mate.** After Black's reply, move the rook onto Black's king's rank: mate. \*"* ([instructions.md](file:///work/instructions.md#L264-L265)).
  - Candidate set: Single rook move along `f_R` to `(f_R, r_BK)`.
  - Result / continuation: Prescribed checkmate (*": mate."*, matching Phase two's `Exit state: checkmate`). No post-manoeuvre referral is stated.

#### Summary Table of Rules: Multiplicity (`*` vs Choice)
- **Allow a choice (unmarked):**
  - `1.1` (up to 2 moves: smallest safe rank cage and/or smallest safe file cage)
  - `1.2` (up to 4 moves: any unattacked reachable edge square)
  - `1.3` (up to 2 moves: any unattacked reachable corner)
  - `1.4` (up to 2 moves: any other unattacked reachable corner)
  - Phase two `Select rank or file` (not a numbered rule, but allows choosing `rank` or `file` direction when both half cages exist, taking the union of the selected `2.Rx` and `2.Fx` moves on the first Phase-two move)
- **Marked `*` (claim to allow exactly one move when applicable):**
  - `0.1` steps `1, 2, 3`; `0.2` steps `1, 2, 3`
  - `2.R1`, `2.R2`, `2.R3`, `2.R4`, `2.R5`, `2.R6`, `2.R7`, and `Trap mate in rank play` steps `1, 2`
  - `2.F1`, `2.F2`, `2.F3`, `2.F4`, `2.F5`, `2.F6`, `2.F7`, and `Trap mate in file play` steps `1, 2`

---

## 2. Terms (Undefined, Multiply Defined, or Used Differently from Definition)

1. **`first phase` vs `Phase zero` / `Phase one` (used differently from phase naming):**
   - *"Start with the first phase."* ([instructions.md](file:///work/instructions.md#L89)) refers to the first phase in document order — **Phase zero** (`### Phase zero: rare corner start`, [instructions.md](file:///work/instructions.md#L122)) — even though a different phase is titled **Phase one** (`### Phase one: build a half cage`, [instructions.md](file:///work/instructions.md#L150); cf. *"**1.1** is the first rule of phase one ... **0.1** and **0.2** are the rules of phase zero"*, [instructions.md](file:///work/instructions.md#L83-L85)).
2. **`Square attacked by Black's king` vs `"Black's king attacks / does not attack"` (grammatical shift between noun definition and verb use):**
   - Defined as a noun phrase: *"**Square attacked by Black's king.** A square next to Black's king, including diagonally."* ([instructions.md](file:///work/instructions.md#L24-L25)).
   - Used as an active verb in `1.1`, `1.2`, `1.3`, `1.4`, `2.R1`, `2.R3`, `2.F1`, `2.F3` (*"Black's king does not attack"*, *"Black's king attacks the rook"*). Rule `2.R3` / `2.F3` adds *"(it does not matter whether our own king guards it or not)"*, confirming that the verb refers to the purely geometric 8-neighbour definition rather than whether Black's king has a legal capture move onto that square.
3. **`Inward` and `"the specified board edge or edges"` (antecedent left implicit at point of use):**
   - Defined as: *"**Inward.** Away from the specified board edge or edges, towards the board's interior."* ([instructions.md](file:///work/instructions.md#L27-L28)).
   - Used in `2.R7`, `2.F7`, `2.R5` trap mate step 1, and `2.F5` trap mate step 1: *"Move the rook to the edge file [rank] farthest from Black's king's file [rank]. If it is already on that file [rank], move it one square inward instead"*. None of these rules uses the phrase *"inward from ..."*; the `"specified board edge"` must be read from `"that file"` (so `a -> b` or `h -> g` along the rook's current rank) or `"that rank"` (so `1 -> 2` or `8 -> 7` along the rook's current file).
4. **`opposite sides` (of the rook's rank or file) — undefined:**
   - Used in `Rank cage` ([instructions.md](file:///work/instructions.md#L32)) and `File cage` ([instructions.md](file:///work/instructions.md#L36)): *"when the kings are on opposite sides of the rook's rank [file]"*. Not separately defined; requires strict inequality `(r_WK - r_R) * (r_BK - r_R) < 0` (respectively `(f_WK - f_R) * (f_BK - f_R) < 0`), so neither king stands on the rook's rank/file.
5. **`edge`, `off the edge`, `edge square`, `corner` — undefined in `## Definitions`:**
   - `edge rank` (`rank 1 or 8`) and `edge file` (`the a-file or h-file`) are glossed parenthetically inside `Rank cage` and `File cage` ([instructions.md](file:///work/instructions.md#L33-L38)).
   - `corner` (`0.1`/`0.2` entry, `1.3`, `1.4`), `off the edge` (`1.2`), and `edge square` (`1.2`) are not defined. By standard chess geometry and the progression `1.2` (`off the edge`) -> `1.3` (`not in a corner`) -> `1.4` (`another corner`), `corner` = `{a1, h1, a8, h8}`, `edge square` = union of rank 1, rank 8, file a, and file h (28 squares including corners), and `off the edge` = `{b2..g7}` (36 interior squares).
6. **`neighbouring file` / `neighbouring rank` vs `immediately next to` — undefined:**
   - Phase zero's entry condition uses *"neighbouring file"* and *"neighbouring rank"* ([instructions.md](file:///work/instructions.md#L125-L126)), whereas `King approach square` uses *"a rank [file] immediately next to the rook's rank [file]"* ([instructions.md](file:///work/instructions.md#L50-L60)). Neither is defined; both mean coordinate difference `1`.
7. **`a knight's move from` — undefined:**
   - Used normatively in `2.R2` ([instructions.md](file:///work/instructions.md#L191)) and `2.F2` ([instructions.md](file:///work/instructions.md#L221)) (and non-normatively in the `Note` at line 68). Relies on standard chess knight movement (`{|df|, |dr|} == {1, 2}`). Notice `2.R2` also states *"and there is one rank between them"*, disambiguating which of the two knight geometries (`|df|=1, |dr|=2` vs `|df|=2, |dr|=1`) applies.
8. **`farther from` / `farthest from` (a rank or file) — undefined:**
   - Used in `0.1.2`, `0.2.2` (*"farther from Black's king's rank [file]"*) and `2.R2`, `2.R3`, `2.R7`, `2.F2`, `2.F3`, `2.F7`, and trap mates (*"edge file [rank] farthest from Black's king's file [rank]"*). Relies on 1D coordinate distance `|r - r_BK|` or `|f - f_BK|`.
9. **`coordinate differences` — undefined:**
   - Used in `Moving our king towards a square` (*"step diagonally, reducing both coordinate differences"*, [instructions.md](file:///work/instructions.md#L71-L72)). Refers to file distance `|f_target - f_WK|` and rank distance `|r_target - r_WK|`.

---

## 3. Inferences Required for Implementation

Each inference not explicitly stated in [instructions.md](file:///work/instructions.md) is classified below as **ordinary chess mechanics** or a **method choice / reading**:

1. **Candidate moves must be legal chess moves (ordinary chess mechanics):**
   - Rules such as `1.2` (*"move it to any edge square..."*), `1.3` (*"move it to a corner..."*), `0.1.1` (*"Move the rook to file c..."*), and `2.R6` (*"move it towards that square"*) do not restate that the piece must move legally (along an unobstructed rook ray, not onto a friendly piece, not moving White's king adjacent to Black's king, not making a null move). Filtering piece destinations through legal chess moves in the current position is ordinary chess mechanics permitted by [prompt.md](file:///work/prompt.md#L17-L18).
2. **`"Start with the first phase"` means start at Phase zero (method reading — clear):**
   - Inferred from document order (`Phase zero` precedes `Phase one`).
3. **Rule `0.2` applies only inside Phase zero when `0.1` does not apply (method reading — clear):**
   - Because bold headings add no instruction ([instructions.md](file:///work/instructions.md#L81)), `0.2` has no `If ...` guard in its body; its applicability relies on sequential rule checking within Phase zero after `0.1` (*"If the kings share a file"*).
4. **`edge square`, `off the edge`, and `corner` sets (ordinary chess mechanics):**
   - `corner` = `{a1, h1, a8, h8}`; `edge square` = `{sq : file(sq) in {a, h} or rank(sq) in {1, 8}}`; `off the edge` = complement of `edge square`. (Note: an interior rook `b2..g7` cannot reach a corner in one legal rook move anyway, so including or excluding corners in `"any edge square"` in `1.2` does not change `1.2`'s legal candidate set; including corners in `"the edge"` is necessary so a rook in a corner is not classified as `"off the edge"`.)
5. **`Inward` direction in `2.R7`, `2.F7`, and trap mates (method reading — clear):**
   - In `2.R7` and `2.R5` trap mate step 1, `"inward"` moves one file away from `"that file"` (`a -> b` or `h -> g`) on the rook's current rank. In `2.F7` and `2.F5` trap mate step 1, `"inward"` moves one rank away from `"that rank"` (`1 -> 2` or `8 -> 7`) on the rook's current file.
6. **Rule selection when a rule's condition holds vs when it supplies no candidate (method choice / error reporting):**
   - [instructions.md](file:///work/instructions.md#L103-L106) states both *"use the first one that supplies a candidate"* and *"The instructions guarantee that a rule whose condition holds supplies at least one move."* Per [prompt.md](file:///work/prompt.md#L36-L43), the implementation will evaluate each rule's explicit condition separately from its legal candidate set: if the explicit condition is false, advance to the next rule; if the explicit condition holds (or the rule is unconditional / an active manoeuvre step) and the candidate set is empty, return/raise a labelled instruction-gap / guarantee-violation result naming that rule rather than silently falling through.
7. **Meaning of `"to check"` in `2.R4`, `2.R5`, `2.F4`, `2.F5` and `": mate."` in `0.1.3`, `0.2.3`, `2.R5.2`, `2.F5.2` (method choice — unresolved as filter vs assertion, tracked explicitly):**
   - Per [prompt.md](file:///work/prompt.md#L18-L19) and [prompt.md](file:///work/prompt.md#L57-L58), chess outcome checks (`is_checkmate()`, `gives_check()`) must **not** silently filter out literal geometric moves onto Black's king's rank/file or silently excuse continuation mismatches. The implementation will select the legal rook move(s) onto Black's king's rank/file literally and separately check whether check / checkmate actually holds, flagging any discrepancy.
8. **State branching on tied choices in Phase two `Select rank or file` (method choice — representation):**
   - When both a rank cage and a file cage exist on entering Phase two, `"choose either direction"` allows two branches (`playing_direction = rank` and `playing_direction = file`). Each returned candidate transition pairs `(move, selecting_rule, next_state)` so that if both directions ever permit the same move on the entry turn, both resulting remembered directions remain distinct and available.

### Explicit Check of the Four Prompt Scenarios ([prompt.md](file:///work/prompt.md#L97-L98))
- **Arrival on a target:**
  - In `2.R6` / `2.F6` (`King approach`), arriving on the king approach square triggers no immediate mode switch; the continuation is still `"Then after any Black move, continue with 2.R1 [2.F1]"`, because Black's reply intervenes before White's next check. Similarly, arriving on an edge (`1.2`) or corner (`1.3`, `1.4`) simply continues with `1.1` after Black's move.
- **Already occupying a target:**
  - Explicitly guarded in `1.2` (*"If the rook is off the edge"*), `1.3` (*"If the rook is not in a corner"* -> falls through to `1.4` *"another corner"*), `2.R6`/`2.F6` (*"If our king is elsewhere"* -> falls through to `2.R7`/`2.F7`), and `2.R7`/`2.F7`/trap mates step 1 (*"If it is already on that file [rank], move it one square inward instead"*).
  - Unstated in `0.1.1`, `0.2.1`, `2.R2`, `2.R3`, `2.F2`, `2.F3`, `2.R4`, `2.F4`, `2.R5`, `2.F5`, and `: mate.` steps; analytical geometry shows the moving rook cannot already stand on the target file/rank when those rules' preconditions hold, though if a rook ever did, `"Move the rook to file X"` could match all 7 other squares along file X unless flagged.
- **Tied choices:**
  - Present in `1.1` (between smallest safe rank cage and smallest safe file cage, explicitly permitted even when depths differ), `1.2` (up to 4 unattacked edge squares), `1.3` (up to 2 unattacked corners), `1.4` (up to 2 other unattacked corners), and Phase two `Select rank or file` (between `rank` play and `file` play when both cages exist). No ties exist analytically inside `2.R1`/`2.F1` (distinct ranks/files along the rook's line have distinct depths) or inside `"edge file [rank] farthest from Black's king's file [rank]"` (an 8x8 board has no middle file or rank equidistant from both edges).
- **A goal reached by Black's reply:**
  - In Phase one, after `1.2`, `1.3`, or `1.4`, analytical ray geometry shows Black's reply cannot itself create a half cage across the rook's rank or file (corners have no beyond-edge squares; an edge rook attacks its entire interior line unless White's king already stands on that line, which prevents a cage on that line).
  - In Phase two, Black's reply frequently reaches a subgoal for White: stepping farther into the cage enables `2.R1`/`2.F1` tightening; stepping into opposition enables `2.R4`/`2.F4`; moving so that White's king now stands on the recomputed king approach square causes `2.R6`/`2.F6` (`"Determine the king approach square anew ... If our king is elsewhere"`) to skip to `2.R7`/`2.F7`; and in `2.R5`/`2.F5`, Black's reply determines whether a half cage still exists (`continue with 2.R1/2.F1`) or was escaped (`perform the trap mate`).

---

## 4. Findings (Analytical Reading and Stage-1 Small Checks)

1. **Conditional partial definition — `King approach square` (`2.R6`, `2.F6`):**
   - Quote: *"For rank play, this square is defined only when Black's king is on a rank immediately next to the rook's rank."* / *"For file play, this square is defined only when Black's king is on a file immediately next to the rook's file."* ([instructions.md](file:///work/instructions.md#L49-L50), [instructions.md](file:///work/instructions.md#L59-L60)).
   - Rules `2.R6` and `2.F6` instruct *"Determine the king approach square anew from Black's king's current position"* without repeating the adjacency guard. Analytically, if a half cage exists when `2.R1`–`2.R5` are checked, `|r_BK - r_R| >= 2` is intercepted either by `2.R1` (tightening to `r_R +/- 1`) or by `2.R2` (when Black's king attacks `(f_R, r_R +/- 1)` from a knight's move away; `f_BK == f_R` is impossible without Black already being in check). However, if `2.R6`/`2.F6` were ever reached with `|r_BK - r_R| != 1` (or `|f_BK - f_R| != 1`), the lookup is explicitly undefined and must raise a labelled instruction-gap error.
2. **Assumed invariant on Phase two entry (`Select rank or file`):**
   - Quote: *"If only a rank cage exists ... Otherwise, if only a file cage exists ... Otherwise, both half cages exist: choose either direction."* ([instructions.md](file:///work/instructions.md#L179-L181)).
   - There is no branch for `"neither half cage exists"`, despite Phase two's entry header saying *"Enter this phase whenever you reach it."* Analytically, skipping Phase one implies a half cage exists, and exiting Phase one via `1.1` creates an unattacked or king-guarded half cage whose line Black's king cannot cross on its reply. In code, reaching Phase two with neither half cage must still raise a labelled instruction-gap error rather than defaulting to `both`.
3. **Missing continuation if a prescribed `: mate.` move (`0.1.3`, `0.2.3`, `2.R4`/`2.F4` edge check, `2.R5.2`, `2.F5.2`) ever failed to deliver checkmate:**
   - [instructions.md](file:///work/instructions.md#L77-L78) says of manoeuvres: *"Perform its steps in order before resuming the rule checks as instructed."* None of `0.1`, `0.2`, `Trap mate in rank play (2.R5)`, or `Trap mate in file play (2.F5)` specifies a rule to resume at after its final `: mate.` step, nor does `2.R4`/`2.F4` when checking on rank 1/8 or file a/h. If any reachable position failed to end in checkmate on those moves, no next instruction exists.
4. **Unused cross-phase rule-referral clause in `How to follow the instructions`:**
   - Quote: *"This applies both within the current phase and when a rule in the current phase refers you to a rule in a later phase."* ([instructions.md](file:///work/instructions.md#L98-L100)).
   - No rule in Phase zero or Phase one actually refers to a numbered rule in a later phase (`1.1` says *"proceed to phase two"*, which checks Phase two's entry and direction selection rather than jumping to `2.R1`/`2.F1`). Harmless meta-instruction redundancy, noted for completeness.
5. **Materially different reading in `1.1` (`"make the smallest rank cage or the smallest file cage such a move can make"`):**
   - See Main Wording Point 1 below: scoping `"smallest"` over safe half-cage moves (`"such a move"`) vs over all geometric half-cage moves changes the move selected whenever the tightest geometric half-cage square is attacked by Black's king and unguarded by White's king (e.g., FEN `8/4k3/8/8/3K4/8/8/5R2 w - - 0 1`, where `Rf6` is attacked by `ke7` while `Rf5` safely builds a depth-4 rank cage).
6. **Unsupported / unverified playing assumptions in [instructions.md](file:///work/instructions.md):**
   - Universal win bound: *"Following the instructions leads to checkmate within 50 White moves, whichever permitted moves White chooses and however Black replies."* ([instructions.md](file:///work/instructions.md#L8-L10)) — unverified at this stage; no claim of universal success is made here.
   - Rule candidate guarantees: *"The instructions guarantee that a rule whose condition holds supplies at least one move. They also guarantee that, whenever you enter a phase or resume checking at the rule you are referred to, one pass through the applicable rules supplies a move."* ([instructions.md](file:///work/instructions.md#L106-L109)) — treated as testable claims, not silent fallbacks.
   - Single-move (`*`) marks ([instructions.md](file:///work/instructions.md#L111-L113)) — treated as testable claims on every `*`-marked rule and manoeuvre step.
7. **Status of `DEEP RED — INSTRUCTION/CONTINUATION MISMATCH` and `(*)` claims across Stage-1 checks:**
   - Every phase exit state (`Phase zero: checkmate`, `Phase one: a half cage`, `Phase two: checkmate`) and every `"Then after any Black move, continue/proceed ..."` continuation was checked analytically against checkmate and stalemate geometries during the initial reading, and checked programmatically on the 26 per-rule unit cases and the 5 sample games (54 White moves) in [games.md](file:///work/games.md) via `/work/run-games.sh` (exit status `0`).
   - Across those local checks and 5 sample games starting from `INITIAL` memory, zero `DEEP RED` continuation/termination mismatches, zero `(*)` multiplicity violations, and zero reachable `InstructionGap` errors occurred. Synthetic out-of-invariant `MethodMemory` checks confirmed that [selector.py](file:///work/selector.py) returns/raises labelled `InstructionGap` results (`PHASE_2_SELECT_DIRECTION` on `4k3/8/8/8/3K4/8/8/7R w - - 0 1` with `pointer=PHASE_2`; `2.R6` on `8/8/8/8/3K4/8/8/k6R w - - 0 1` with `pointer=RULE_2_R1, direction=rank`) rather than silently falling through.
   - Per [prompt.md](file:///work/prompt.md#L58-L67), no exhaustive enumeration of starting positions or full reply trees was performed in Stage 1, and **full instruction compliance over all positions is NOT declared** while the playing assumptions in Finding 6 remain unmeasured.

---

## 5. Main Wording Points (At Most Three)

1. **Scope of `"such a move"` in Rule `1.1` (resolved — clear on close reading, high practical impact if misread):**
   - **Phrase:** *"If the rook can make a half cage by moving to a square that Black's king does not attack or that our king guards, make the smallest rank cage or the smallest file cage such a move can make."* ([instructions.md](file:///work/instructions.md#L155-L157)).
   - **Chosen reading:** `"such a move"` refers to a legal rook move to a square that Black's king does not attack or that our king guards; White chooses the minimum-depth rank cage achievable among safe rank-cage moves and/or the minimum-depth file cage achievable among safe file-cage moves.
   - **Consequence of alternative reading:** Listed as an actual implementation check resolved from syntax: if `"the smallest rank cage"` were computed over *all* rook moves first and then rejected when Black's king attacks that square, `1.1` would fail to build a slightly deeper safe half cage (e.g., in `8/4k3/8/8/3K4/8/8/5R2 w - - 0 1`, rejecting safe `Rf5` because depth-3 `Rf6` is attacked by `ke7`, and retreating to a corner via `1.3` instead). The anaphora `"such a move"` makes the chosen reading clear.

2. **Interaction between `"use the first one that supplies a candidate"` and `"a rule whose condition holds supplies at least one move"` (genuine implementation decision resolved):**
   - **Phrase:** *"check its rules in order and use the first one that supplies a candidate."* ([instructions.md](file:///work/instructions.md#L103-L104)) alongside *"The instructions guarantee that a rule whose condition holds supplies at least one move."* ([instructions.md](file:///work/instructions.md#L106-L107)).
   - **Chosen reading:** Separate each rule's stated condition (`If ...`) from its move generator. When a rule's condition is false, advance to the next rule; when a rule's condition holds, generate all moves allowed by its wording and require the set to be non-empty (raising a labelled instruction-gap / guarantee failure if empty, rather than silently falling through).
   - **Consequence of alternative reading:** This was a genuine design question to resolve in light of [prompt.md](file:///work/prompt.md#L39-L43). A pure `"first non-empty candidate list"` loop would silently mask any case where a rule's condition held (`2.R2`, `2.R3`, `2.R4`, `2.R5`, `2.R6`, `1.2`, `1.3`) yet its target move was blocked or illegal, falling through to `1.4` or `2.R7` (`Rook waiting move`) instead of surfacing the broken guarantee.

3. **Commitment to `playing_direction` when tied at Phase two entry (`Select rank or file`) (genuine state-representation question resolved):**
   - **Phrase:** *"Otherwise, both half cages exist: choose either direction. Keep the chosen playing direction for the rest of the game. Continue immediately with the corresponding rank or file instructions below and make a move."* ([instructions.md](file:///work/instructions.md#L181-L185)).
   - **Chosen reading:** Direction selection is part of the first move decision in Phase two: when both cages exist, the selector evaluates both `rank` play (`2.R1`–`2.R7`) and `file` play (`2.F1`–`2.F7`) and returns every resulting `(move, selecting_rule, remembered_state)` candidate, where `remembered_state` records the chosen `playing_direction` (`rank` or `file`) for all subsequent turns.
   - **Consequence of alternative reading:** If candidates were deduplicated purely by chess move (`uci`) without preserving `(selecting_rule, playing_direction)`, any position where `2.R6` and `2.F6` (or another pair of rules) chose the same king move on Phase two entry would collapse two distinct future playing commitments (`rank` vs `file`) into one, losing one of the two legal continuations on subsequent turns.
