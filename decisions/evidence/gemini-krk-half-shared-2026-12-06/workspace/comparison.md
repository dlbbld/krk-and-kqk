# Stage-Three Comparison with the Author's Program: KRK Half-Board

## 1. Verdict: Complete Equivalence

**Verdict:** **Complete equivalence** is established between the frozen Stage-1 `selector.py` (`SHA-256: 39572975d943811bf2881753f939285203262f2db7369f75c722ecc7f599d378`) and the author's production controller `src/krk/half.rs` (`krk_daniel --half`, source build ID `443117dacc17f82e`).

Per `03-compare.md`, equal aggregate figures (`maximum = 37`, `mean = 18.143610705`) do not by themselves establish equivalence; the verdict rests on the state-by-state and board-by-board counts in `comparison/paired.json`, `comparison/differences.jsonl`, and `comparison/by-board.json`:

1. **Zero differences of every kind in `comparison/paired.json` (`comparison/differences.jsonl` = `0` bytes, `"examples": {}`):**
   - `expected starts missing from the graph`: `0`
   - `starts of the graph that are not expected`: `0`
   - `selector exception`: `0`
   - `selector reports a gap`: `0`
   - `selector result that cannot be read`: `0`
   - `White move sets that differ`: `0`
   - `rule numbers that differ on a shared move`: `0`
   - `continuations of one move under one rule that differ`: `0`
   - `manoeuvre steps that differ`: `0`
   - `Black reply sets or game endings that differ`: `0`
   - `game ends where the selector expects a reply`: `0`
   - `selector states mate where the game continues`: `0`
   - `selector states mate at stalemate`: `0`
   - `reply without a successor`: `0`
2. **Every entry under `established` in `comparison/paired.json` is `true`:**
   - `"no difference on any paired state": true`
   - `"at least one start paired": true`
   - `"every node of the author graph paired": true` (`author nodes paired = 242840` of `242840`; `author nodes not reached by pairing = 0`)
   - `"starts of the graph equal the expected starts": true` (`expected starts = 175168`, `starts paired = 175168`)
   - `"complete equivalence on every paired state": true` (`comparison complete = true`, `paired states = 313984`, `selector states paired = 313312`, `White move sets compared = 313984`, `shared moves compared for rule number = 359936`, `shared moves compared for manoeuvre step = 359936`, `Black reply sets compared = 359936`, `successors paired = 1404656`, `moves with several continuations under one rule = 0`)
3. **Equal per-start longest lines $L(s)$ and board-level move/rule sets in `comparison/by-board.json`:**
   - `"passed": true` and `"rule_numbers_agree": true`
   - `"differences": []` (`0` boards with differing per-start longest line $L(s)$ or differing permitted move sets across all `175,168` boards; `board_move_pairs = 216344` for both `author` and `review`)
   - `"rule_number_differences": {"kind": "same moves, another rule number", "count": 0, "examples": []}` (identical `(board, move, rule)` counts across all 20 rules: `0.1: 80`, `0.2: 80`, `1.1: 103664`, `1.2: 7984`, `1.3: 3704`, `1.4: 400`, `2.R1/2.F1: 28000`, `2.R2/2.F2: 3360`, `2.R3/2.F3: 4700`, `2.R4/2.F4: 504`, `2.R5/2.F5: 380`, `2.R6/2.F6: 12984`, `2.R7/2.F7: 404`)

---

## 2. Analysis of differences (and state-representation granularity)

### 2.1 Behavioral differences

None (`0` records in `comparison/differences.jsonl`, `0` in every difference category of `comparison/paired.json`, and `0` in `comparison/by-board.json`). No Rust build or binary execution was required.

### 2.2 Pure representation differences that change no move (`242,840` author nodes vs. `313,312` selector states $\to$ `313,984` paired states)

Although zero moves, rules, steps, continuations, or game endings differ on any paired state, the state counts reflect **differences of memory representation that change no move**:

1. **Eager startup normalization in `Play::new` (`242,840` author nodes vs. `313,312` selector states):**
   - **Example FEN:** `8/8/4k3/8/8/7R/8/K7 w - - 0 1` (`WK a1, WR h3, BK e6` — only a rank cage exists; rule `2.R1` selects `h3h4`).
   - **Instruction quotations:**
     > "Start with the first phase. Enter it only if its entry condition holds; otherwise proceed to the next phase."
     > "Before your first move in this phase, select the playing direction:
     > - If only a rank cage exists, the playing direction is rank play."
   - **Both memories:**
     - Author (`Play::new`, `src/krk/half.rs` lines 118–131): `Play { axis: Some(Axis::Rank), optimized: false, phase: Phase::Reduce }` — identical to the `Play` value produced mid-game after any rank-play move (`Play::advance`, lines 200–209).
     - Reviewer (`selector.py`): `start_memory` returns `None` at game start and `('rule', '2.R1')` after a rank-play move and Black's reply. Both `decide(board, None)` and `decide(board, ('rule', '2.R1'))` select `[{'move': 'h3h4', 'rule': '2.R1', 'step': None, 'one_move': True, 'expect': 'reply', 'token': ('rule', '2.R1')}]`.
   - **Classification:** **Difference of representation that changes no move.** Merging start memory with mid-game continuation memory reduces the author's node count from `313,312` to `242,840`.

2. **Deferred `2.R5`/`2.F5` cage-survival check in `Phase::PushReply` (`313,984` paired states vs. `313,312` selector states — `+672` pairs):**
   - **Example FEN:** `8/8/1k6/7R/8/2K5/8/8 w - - 0 1` (`WK c3, WR h5, BK b6`, reached either after `1. h4h5+ {2.R5} b5b6` from `8/8/8/1k6/7R/2K5/8/8 w - - 0 1` or via ordinary rank play; rule `2.R6` selects `c3c4`).
   - **Instruction quotation:**
     > "- **2.R5 Check with mate trap.** * ... move the rook onto Black's king's rank to check - Then after Black's reply, if we still have a rank cage, continue with 2.R1. Otherwise perform the trap mate in rank play (2.R5)."
   - **Both memories:**
     - Author (`src/krk/half.rs` lines 173–179, 202): `Play::advance` advances state *before* Black's reply (`Rule::PushR => Phase::PushReply`), so after `1... b5b6` the author's memory is `Play { axis: Some(Axis::Rank), optimized: false, phase: Phase::PushReply }`, whereas when the same board is reached via ordinary rank play its memory is `Play { axis: Some(Axis::Rank), optimized: false, phase: Phase::Reduce }`.
     - Reviewer (`selector.py` lines 767–772): `after_reply` inspects the board *after* Black's reply (`if _rank_cage_depth(*pieces) is not None: return ('rule', '2.R1')`), immediately merging post-retreat `2.R5` states into `('rule', '2.R1')`. Thus one `selector.py` state `(board, ('rule', '2.R1'))` pairs with both `Phase::Reduce` and `Phase::PushReply` on those post-retreat positions (`313,984 - 313,312 = 672` additional pairs).
   - **Classification:** **Difference of representation that changes no move.** Evaluating `cage(...).is_none()` at the start of `Play::moves` vs. at the end of `after_reply` produces identical moves (`c3c4` under `2.R6`), rules, and continuations.

---

## 3. Reading `src/krk/half.rs` against `reading.md`

Below is every condition, filter, priority, or safeguard present in `src/krk/half.rs` that `reading.md` (and `selector.py`) does not contain, followed by every one present in `reading.md` (and `selector.py`) that `src/krk/half.rs` lacks, including those where no reachable move differs.

### 3.1 Present in `src/krk/half.rs`, absent from `reading.md`

1. **Experimental axis-switching rules and policies (`FR0`, `FF0`, `SwitchPolicy`, `Play::optimized`, `legacy_wait`):**
   - **Code (`src/krk/half.rs` lines 5, 32, 39, 67–68, 263–267, 285–290, 504–555):**
     ```rust
     //! FR0/FF0 are the experimental rank/file switch, not part of the written instructions.
     ...
     Self::FR0 => "2.R0 Switch to file play",
     Self::FF0 => "2.F0 Switch to rank play",
     ...
     Phase::TrapWait if legacy_wait => (2..8).filter(|&r| r != rank).map(|r| square_at(2, r)).collect(),
     ...
     if policy != SwitchPolicy::Never { ... }
     ```
   - **Text (`instructions.md` line 183):**
     > "Keep the chosen playing direction for the rest of the game."
   - **Effect:** Inactive when `optimized == false` (`SwitchPolicy::Never`), which is what `Play::new` (`krk_daniel --half`) uses.

2. **Full-board `corner_frame` template check on Phase-zero steps 2 and 3, and board-derived `0.1` vs `0.2` selection (`trap_moves`):**
   - **Code (`src/krk/half.rs` lines 240–259, 268–270):**
     ```rust
     let (black_square, rook_file, rank_rule, file_rule) = match step {
         Phase::Trap => (square_at(0, 0), 1, Rule::TrapStep, Rule::TrapStepF),
         Phase::TrapWait => (square_at(1, 0), 2, Rule::TrapWait, Rule::TrapWaitF),
         Phase::TrapMate => (square_at(0, 0), 2, Rule::TrapMate, Rule::TrapMateF),
         _ => return Vec::new(),
     };
     let Some(orientation) = (0..8).find(|&o| {
         corner_frame(o, black) == black_square
             && corner_frame(o, king) == square_at(0, 2)
             && file_of(corner_frame(o, rook)) == rook_file
     }) else {
         return Vec::new();
     };
     let corner = from_corner_frame(orientation, square_at(0, 0));
     let rule = if file_of(king) == file_of(corner) { file_rule } else { rank_rule };
     ...
     Phase::TrapWait => vec![square_at(2, if rank == 7 { 6 } else { rank + 1 })],
     _ => vec![square_at(2, 0)],
     ```
   - **Text (`instructions.md` lines 129–148):**
     > "- **0.1 Kings sharing a file.** If the kings share a file, perform this three-move manoeuvre:
     >   1. **Prepare rook waiting move.** Move the rook to file c if the kings are on file a, or to file f if the kings are on file h. *
     >   2. **Rook waiting move.** After Black's reply, move the rook one square along its file farther from Black's king's rank. If that would leave the board, move it one square the other way instead. *
     >   3. **Rank mate.** After Black's reply, move the rook onto Black's king's rank: mate. *"
   - **Comparison:** `trap_moves` does not store whether `0.1` or `0.2` is running (re-reading it from `file_of(king) == file_of(corner)`) and enforces exact square positions for all three pieces at Steps 2 and 3 (`black` at `b1` then `a1` in the corner frame, `king` at `a3`, `rook` on file `c`), returning `Vec::new()` outside that exact constellation. `reading.md` / `selector.py` remembers `'0.1'` vs `'0.2'` and computes Steps 2 and 3 directly from the rook's current line and Black's king's current rank/file. On reachable states from Phase zero, Black's replies are forced (`a1 -> b1 -> a1` in the corner frame), so both select identical moves.

3. **Explicit refusal-constellation safeguard in `Trap mate in rank/file play` (`refusal_moves`):**
   - **Code (`src/krk/half.rs` lines 696–714):**
     ```rust
     let Some(&o) = orientations
         .iter()
         .find(|&&o| rank_of(north_frame(o, king)) < rank_of(north_frame(o, rook)))
     else {
         return Vec::new();
     };
     ...
     let flank = (file_of(k) == 2 && file_of(b) == 0) || (file_of(k) == 5 && file_of(b) == 7);
     if !flank
         || rank_of(r) != rank_of(k) + 2
         || rank_of(b) != rank_of(k) + if finish { 0 } else { 1 }
     {
         return Vec::new(); // No fallback outside the prescribed refusal geometry.
     }
     ```
   - **Text (`instructions.md` lines 247–255):**
     > "### Trap mate in rank play (2.R5)
     > Perform this two-move manoeuvre:
     > 1. **Rook waiting move.** Move the rook to the edge file farthest from Black's king's file. If it is already on that file, move it one square inward instead. *
     > 2. **File mate.** After Black's reply, move the rook onto Black's king's file: mate. *"
   - **Comparison:** `refusal_moves` enforces four geometric guards (`k < r`, `flank` requiring Black's king on `a` or `h`, `r == k + 2`, and `b == k + 1` on Step 1 / `b == k` on Step 2) not stated in the two-move manoeuvre text or in `reading.md`. Along valid play after `2.R5`/`2.F5` when the cage is lost, Black's king is forced onto those exact squares, so no reached state differs.

4. **Attacked-advance formulation of `2.R2` / `2.F2` (`follow_cage_base`):**
   - **Code (`src/krk/half.rs` lines 583–588):**
     ```rust
     let advance = square_at(file_of(rook_in_frame), rank_of(rook_in_frame) + 1);
     let advance_tightens = on_board(file_of(rook_in_frame), rank_of(rook_in_frame) + 1)
         && rank_of(rook_in_frame) + 1 < rank_of(black_in_frame)
         && advance != king_in_frame
         && advance != black_in_frame;
     if advance_tightens && adjacent(advance, black_in_frame) {
     ```
   - **Text (`instructions.md` lines 191–194):**
     > "- **2.R2 Tightening square attacked.** * If Black's king is a knight's move from the rook and there is one rank between them, move the rook to the edge file farthest from Black's king's file - Then after any Black move, continue with 2.R1."
   - **Comparison:** `half.rs` tests whether stepping the rook 1 square toward Black's king (`advance`) would tighten the cage and land adjacent to Black's king (`|f_B - f_R| <= 1` and `r_B == r_R + 2` once `2.R1` has failed), whereas the prose and `reading.md` test knight's distance with one rank/file between them (`|f_B - f_R| == 1` and `|r_B - r_R| == 2`). The only geometric difference is `f_B == f_R` with `r_B == r_R + 2`, which inside a cage (`r_K < r_R < r_B`) means the rook is already checking Black's king on an unobstructed file/rank and is therefore illegal with White to move (`!legal_wtm`).

5. **Outer cage-existence gate on all Phase-two rules (`reduce_moves_policy`), axis-specific opposition check in `2.R4`/`2.F4`, post-hoc interception priority + `assert_eq!` in `2.R5`/`2.F5`, and `legal_wtm` guard:**
   - **Code (`src/krk/half.rs` lines 170–172, 367, 603–607, 657–690):**
     ```rust
     if !legal_wtm(king, rook, black) { return Vec::new(); }
     ...
     if let Some((depth, orientation)) = cage(king, rook, black, axis) { ... }
     ...
     if file_of(king_in_frame) == file_of(black_in_frame)
         && rank_of(black_in_frame) - rank_of(king_in_frame) == 2
         && rank_of(king_in_frame) < rank_of(rook_in_frame)
         && rank_of(rook_in_frame) < rank_of(black_in_frame)
     ...
     let ordinary = follow_cage_base(king, rook, black, axis, orientation, legal);
     if !matches!(ordinary.first().map(|a| a.rule), Some(Rule::FR5 | Rule::FR6 | Rule::FF5 | Rule::FF6)) {
         return ordinary;
     }
     ...
     assert_eq!(checking.len(), 1, "edge-push condition must supply its exact move");
     ```
   - **Text (`instructions.md` lines 19, 199, 203–207):**
     > "**Opposition.** The kings share a rank or file with one square between them."
     > "- **2.R4 Check in king opposition.** * If the kings stand in opposition, move the rook onto Black's king's rank to check."
   - **Comparison:** `half.rs` rejects boards where Black is already in check via `legal_wtm`, gates all of `2.R1`–`2.R7` on `cage(...).is_some()`, restricts `2.R4` to opposition across the rook's barrier line (`file_of(k) == file_of(b)` in the north frame, which is automatic whenever a cage exists because `r_K < r_R < r_B` precludes `r_K == r_B`), evaluates `2.R5`/`2.F5` by running `follow_cage_base` first and overriding `FR5`/`FR6` (`2.R6`/`2.R7`), checks only `rank_of(b) == 7` in `follow_cage` (since `0 <= r_K < r_R < r_B` already excludes `rank_of(b) == 0` in the north frame), and asserts `checking.len() == 1`.

---

### 3.2 Present in `reading.md` (and `selector.py`), absent from `src/krk/half.rs`

1. **Explicit domain check on `King approach square` in `2.R6` and `2.F6` (`gap` vs. unchecked subtraction):**
   - **Text (`instructions.md` lines 49–50, 210–211):**
     > "**King approach square.** For rank play, this square is defined only when Black's king is on a rank immediately next to the rook's rank."
     > "- **2.R6 King approach.** * Determine the king approach square anew from Black's king's current position."
   - **Our reading (`selector.py` lines 79–91, 499–512):** Explicitly verifies `abs(rb - rr) == 1` and on-board bounds, returning `{'gap': '2.R6', ...}` if violated.
   - **Author code (`src/krk/half.rs` lines 618–621):** Computes `rank_of(rook_in_frame) - 1` unconditionally without testing `rank_of(black_in_frame) - rank_of(rook_in_frame) == 1`, relying on the invariant that `cage`, `FR1`, `FR2`, and `legal_wtm` have eliminated all `r_B - r_R >= 2` cases.

2. **Explicit `expect` (`'mate'` vs. `'reply'`) classification, edge-line split in `2.R4`/`2.F4`, and post-mate `gap` safeguard:**
   - **Text (`instructions.md` lines 200–202):**
     > "A check on rank 1 or rank 8 is mate. If the check is on another rank, then after any Black move, continue with 2.R1."
   - **Our reading (`selector.py` lines 466–473, 752–760):** Distinguishes `rank in (0, 7)` (`expect = 'mate'`, `token = ('ended', '2.R4', None)`) from `rank in 1..6` (`expect = 'reply'`, `token = ('rule', '2.R1')`), and returns `{'gap': rule, ...}` if `decide` is ever called on `('ended', ...)`.
   - **Author code (`src/krk/half.rs` lines 200–209, 608–616):** `Action` does not distinguish mating checks from non-mating checks (`FR4`/`FF4` always sets `next_axis = Some(axis)` and `Play::advance` maps `_ => Phase::Reduce`), relying on the outer game tree (`black_moves` returning empty when in check) to recognize checkmate.

3. **Explicit `one_move` (`*`) metadata and fall-through + `notes` on empty candidate sets:**
   - **Text (`instructions.md` lines 103–104, 111):**
     > "On entering a phase, check its rules in order and use the first one that supplies a candidate."
     > "An instruction marked (*) allows exactly one move when it applies."
   - **Our reading (`selector.py`):** Sets `one_move = True/False` from the `*` marks, checks `if moves:` before returning on every conditional rule, and records a diagnostic note in `notes` if a `*` rule's condition ever held while supplying zero legal moves.
   - **Author code (`src/krk/half.rs` lines 588–633):** Has no `one_move` flag on `Rule`/`Action` and returns `actions(...)` directly inside each `if` branch of `follow_cage_base` without testing non-emptiness (relying on KRK geometry to guarantee a single legal move in each branch).

4. **Explicit non-empty half-cage check on Phase-two direction selection (`gap` vs. empty `Vec`):**
   - **Text (`instructions.md` lines 179–181):**
     > "- If only a rank cage exists, the playing direction is rank play.
     > - Otherwise, if only a file cage exists, it is file play.
     > - Otherwise, both half cages exist: choose either direction."
   - **Our reading (`selector.py` lines 677–692):** Checks `has_rc and has_fc` for the third branch and returns `{'gap': 'Phase two', ...}` if neither cage exists.
   - **Author code (`src/krk/half.rs` lines 363–375):** Filters `[Axis::Rank, Axis::File]` by `cage(...).is_some()`, returning `Vec::new()` if neither exists.

5. **Explicit `rr != rb` / `fr != fb` ("onto") and `m.to_square != wr` ("another corner") predicates:**
   - **Text (`instructions.md` lines 166, 199):** `"Move the rook to another corner..."` (`1.4`), `"move the rook onto Black's king's rank..."` (`0.1.3`, `2.R4`, `2.R5`, `2.F5.2`).
   - **Our reading (`selector.py`):** Explicitly writes `m.to_square != wr` (`1.4`) and `rr != rb` / `fr != fb` (`onto`), whereas `src/krk/half.rs` relies on `white_moves` (`d != rook`) and surrounding cage/frame invariants (`r_R < r_B`, `rook_file == 2 != 0`) to imply non-occupancy.
