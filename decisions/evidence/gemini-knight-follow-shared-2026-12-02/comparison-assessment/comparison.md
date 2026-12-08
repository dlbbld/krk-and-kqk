# Stage 3 Code-Aware Comparison Report: `KQK knight follow`

## Artifact Integrity and Source Identity

All Stage 1 and Stage 2 artifacts remain frozen and untouched. No Rust build was run (`03-compare.md`: *"Do not build the source unless a difference cannot be explained without running it"*, and there are zero behavioural differences to explain).

| Input / Artifact | Identity / SHA-256 |
| --- | --- |
| Frozen `/work/selector.py` | `dd872831c7227dd0929faccdb8a76fd39a75cc4555705783867a860dc4fdd9db` |
| Frozen `/work/reading.md` | `96151e63f293b92cdd3c26bd41dd6c078542fe24567431d48fecbe7effad9d7f` |
| `/work/instructions.md` | `3ae6200cd84cb068bdbd4c0638775f43c6193909f6ec18f28a0b2ee4129f12e0` |
| Comparison harness (`tools/review_paired_compare.py`) | `e922cffd327295e574f919f2e9aa721052d2ede8cc906f4851dba963fdc07ba7` |
| Author graph source commit/id (`paired.json` `graph.source`) | `443117dacc17f82e` (`"KQK knight follow method"`, `195,148` nodes) |
| `/work/03-author-source.zip` (package `krk-and-kqk` `0.8.0`) | `184b9bf84f6495747848a2059f5dabdcba467738574098b22e3025222ba5e27f` |
| `/work/author-source/src/kqk/knight_follow.rs` | `6c6dbc4793b02cb0e4efa79b51340abac888a872386698d98dedf59451187ceb` |
| `/work/comparison/paired.json` | `a2cdd217428e18cc513eee093996a2ccb8c6d32344e03b97ee8af32dfab1b798` |
| `/work/comparison/by-board.json` | `61b9cc575bba1f52476b0cf97fbde5491fbd906c63b2730b6771dbeb964be91d` |
| `/work/comparison/differences.jsonl` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` (`0` bytes) |

---

## 1. Analysis of Differences (`paired.json`, `by-board.json`, `differences.jsonl`)

### Behavioural Differences: None (`0` of every kind)

`/work/comparison/differences.jsonl` is empty (`0` bytes). Across all `144,508` legal starting positions and all `288,280` paired reachable states in `comparison/paired.json`, every one of the 14 difference categories is `0`:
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

Similarly, `comparison/by-board.json` reports `"passed": true`, `"rule_numbers_agree": true`, `"differences": []`, and `"rule_number_differences": {"kind": "same moves, another rule number", "count": 0, "examples": []}`, with identical per-start longest lines `L(s)` and identical `move_rule_pairs_by_rule` across all 16 rules (`0.1` through `4.4`).

### State-Space Cardinality Difference: Difference of Representation That Changes No Move

Although `0` behavioural differences occur on any paired state, `paired.json` shows different raw state cardinalities (`author nodes paired`: `195,148`, `selector states paired`: `285,496`, `paired states`: `288,280`). Reading `src/kqk/knight_follow.rs` alongside `selector.py` explains both directions as **a difference of representation that changes no move** (nor any rule number, step, reply set, or continuation):

1. **Initial memory (`start_memory` vs `Play::new`) — splits initial vs mid-game states in `selector.py`:**
   - **Instruction quotation (`instructions.md`, lines 79, 96–97):**
     > "Start with the first phase. Enter it only if its entry condition holds; otherwise proceed to the next phase."
     > "From every legal starting position, first check the entry condition of phase zero."
   - **`selector.py`:** `start_memory(board)` returns uniform `('enter_phase', 0)` on all `144,508` starting boards, and resolves the entry-condition cascade inside `decide(board, memory)`. After White's first move and Black's reply, `memory` becomes `('resume_rule', '1.1')`, `('enter_phase', 2)`, `('resume_rule', '2.1')`, `('enter_phase', 3)`, `('resume_rule', '3.1')`, or `('resume_rule', '4.1')`—never `('enter_phase', 0)` again. Thus a board reached on Move 2 has a different `memory` tuple in `selector.py` from that same board as a Move 1 starting position (`285,496` states across `144,508` boards).
   - **`knight_follow.rs` (`Play::new`, lines 101–109):** Eagerly resolves the starting phase into one of five `Phase` variants (`CornerMate`, `BuildCage`, `EstablishDistance`, `ReachFinalCage`, `Mate`), merging Move 1 starts with later states sharing the same `(board, Phase)` (`195,148` author nodes).

2. **Proceeding to Phase three vs continuing with `3.1` — splits `('enter_phase', 3)` vs `('resume_rule', '3.1')` in `selector.py`, and splits `EstablishDistance` vs `ReachFinalCage` in `knight_follow.rs`:**
   - **Concrete Example 1 (Phase one `1.3` -> `1.1`):**
     - **FEN:** `2k5/8/2K5/8/8/8/8/2Q5 w - - 0 1`, followed by `1. c1h1 c8d8` -> `3k4/8/2K5/8/8/8/8/7Q w - - 2 2`.
     - **Author memory:** `Play { phase: Phase::BuildCage }` on both Move 1 and Move 2.
     - **Selector memory:** `('enter_phase', 0)` on Move 1; `('resume_rule', '1.1')` on Move 2.
     - **Rule & moves on both sides:** Move 1 selects `1.3` (`c1a1`, `c1h1`); Move 2 selects `1.1` (`h1h7`).
     - **Exact instruction quotation (`instructions.md`, lines 136–138 & 87–88):**
       > "- **1.3 Go to a corner.** If the queen is not in a corner, move it to any free corner not attacked by Black's king - Then after any Black move, continue with 1.1."
       > "When an instruction refers you to a rule, resume checking at the rule you are referred to, without rechecking the phase's entry condition."
   - **Concrete Example 2 (Phase two `1.1 -> ('enter_phase', 2)` vs `3.3` edge inversion, explaining why `288,280 > 285,496` by `2,784` product pairs):**
     - **FEN:** `3k4/8/3K4/8/8/8/3Q4/8 w - - 0 1` -> `1. d2h6` (`1.2`) `d8e8` -> `2. h6h7` (`1.1`) `e8f8` -> `5k2/7Q/3K4/8/8/8/8/8 w - - 4 3`.
     - **Author memory at Move 3:** `Play { phase: Phase::EstablishDistance }` (from `Rule::C1 => Phase::EstablishDistance`, line 158; whereas starting directly at `5k2/7Q/3K4/8/8/8/8/8 w - - 0 1` produces `Play { phase: Phase::ReachFinalCage }` in `Play::new`).
     - **Selector memory at Move 3:** `('enter_phase', 2)` (whereas starting directly at `5k2/7Q/3K4/8/8/8/8/8 w - - 0 1` has `('enter_phase', 0)`, and arriving after `3.4`/`3.5` has `('resume_rule', '3.1')`).
     - **Rule & move on both sides:** Both skip Phase two because `knight_distance(h7, f8)` holds, enter Phase three, and select `3.3` (`h7d7`).

---

## 2. Rule-by-Rule Controller Reading Against `reading.md`

### Rule-by-Rule Correspondence (`src/kqk/knight_follow.rs` + `src/kqk/geometry.rs`)

| Rule in `instructions.md` | Author `Rule` / Function (`knight_follow.rs`) | Alignment with `reading.md` / `selector.py` |
| --- | --- | --- |
| Dispatch & Phase Entry | `Play::new`, `Play::moves`, `Play::advance`, `starting_phase` (lines 76–189) | Six-state `Phase` automaton (`CornerMate`, `BuildCage`, `EstablishDistance`, `ContinueDistance`, `ReachFinalCage`, `Mate`) matches `reading.md`'s forward-only cascade and the distinction between `EstablishDistance` (`('enter_phase', 2)`) and `ContinueDistance` (`('resume_rule', '2.1')`). |
| `0.1 Corner mate` (`*`) | `Rule::Z1` / `corner_mate` (lines 60, 103–107, 117–119, 193–208) | Identical logic: checks `is_corner(black)`, computes inward diagonal square `(1 or 6, 1 or 6)`, checks `adjacent(king, square)`, and returns legal queen move `(king, square)`. |
| `1.1 Build a valid quarter cage` | `Rule::C1` / `build_cage` + `cage_moves(..., true, ...)` (lines 61, 158, 232–239, 355–387) | Identical logic: tests every legal queen move `(king, next_queen)` with `allow_crossing = true`, `cage(king, next_queen, black).is_some()`, and `guarded_or_not_attacked(king, candidate.square, black)`, advancing to `Phase::EstablishDistance`. |
| `1.2 Reach the edge` | `Rule::C2` / `build_cage` (lines 62, 244–266, 270–272) | Identical on reachable states: when `C1` is empty and `!is_edge(queen)`, returns all legal queen moves to `is_edge(q)` with `!adjacent(q, black)` (also omitting `guarded by our king`, matching `reading.md` Finding 4.4!), keeping `Phase::BuildCage` which re-runs `starting_phase` after Black's reply. |
| `1.3 Go to a corner` | `Rule::C3` / `build_cage` (lines 63, 246–266) | Identical on reachable states: when `C1` is empty and `is_edge(queen) && !is_corner(queen)`, returns all legal queen moves to `is_corner(q)` with `!adjacent(q, black)`. |
| `1.4 Go to another corner` | `Rule::C4` / `build_cage` (lines 64, 248–266) | Identical on reachable states: when `C1` is empty and `is_corner(queen)`, returns all legal queen moves to `is_corner(q)` with `!adjacent(q, black)` (chess legality `q != queen` enforces `"other"` and `q != king && q != black` enforces `"free"`). |
| `2.1 Move to knight distance` | `Rule::A1` / `establish_distance` (lines 65, 159, 165–169, 274–283) | Identical on reachable states: filters `cage_moves(..., false, ...)` (keeping `same_side` and valid `cage`) by `knight_distance(c.square, black)`; sets `Phase::Mate` if `final_squares` holds immediately after the move, else `Phase::ReachFinalCage`. |
| `2.2 Move to an adjacent rank or file` | `Rule::A2` / `establish_distance` (lines 66, 128–131, 160, 284–295) | Identical on reachable states: filters `cage_moves(..., false, ...)` by `guarded_or_not_attacked` and inclusive `abs(dr) == 1 \|\| abs(df) == 1`; sets `Phase::ContinueDistance`, which advances to `Phase::ReachFinalCage` after Black's reply **only** `if knight_distance(queen, black)` (matching `reading.md` Finding 4.1 / Wording Point 1!). |
| `3.1 Corner finish` (`*`) | `Rule::F1` / `reach_final_cage` (lines 67, 165–169, 301–311) | Identical on reachable states: when `is_corner(black)`, computes both lock squares via `corner_finish_squares(black, true/false).cage_lock_square` and returns all legal queen moves to `locks`. |
| `3.2 Invert from edge rank` (`*`) | `Rule::F2` / `reach_final_cage` (lines 68, 312–322) | Identical on reachable states: when `!is_corner(black)`, `knight_distance(queen, black)`, and `matches!(rank_of(queen), 0 \| 7)`, returns legal queen moves along `file_of(q) == file_of(queen)` with `knight_distance(q, black)`. |
| `3.3 Invert from edge file` (`*`) | `Rule::F3` / `reach_final_cage` (lines 69, 312, 323–333) | Identical on reachable states: when `!is_corner(black)`, `knight_distance(queen, black)`, and `matches!(file_of(queen), 0 \| 7)` (and rank not `0\|7`), returns legal queen moves along `rank_of(q) == rank_of(queen)` with `knight_distance(q, black)`. |
| `3.4 Follow` | `Rule::F4` / `reach_final_cage` (lines 70, 165–169, 334–342) | Identical on reachable states: filters `cage_moves(..., false, ...)` (`same_side` + post-move valid `cage`, reading pre-move side directly from the board rather than a latched corner—matching `reading.md` Wording Point 2!) by `knight_distance`, and checks `final_squares` immediately after White's move to select `Phase::Mate` vs `Phase::ReachFinalCage`. |
| `3.5 Keep the queen in place` | `Rule::F5` / `reach_final_cage` + `geometry::king_steps` (lines 71, 343, `geometry.rs` 62–71) | Identical on reachable states: returns all legal White king moves `(k, queen)` with `!cage.contains(k)`. |
| `4.1 Mate` (`*`) | `Rule::M2` / `Play::moves` (lines 56, 138–145) | Identical: when `king == squares.support_mating_square`, returns legal queen moves `(king, squares.mating_square)`. (Internal enum name `M2` reflects a `2026-11-28` renumbering noted at line 54.) |
| `4.2 Approach along a rank or file` (`*`) | `Rule::M1` / `reach_support` (lines 57, 406–414) | Identical: when `king != target` and `file == file_of(target) \|\| rank == rank_of(target)`, steps one square via `signum()` along the shared line. |
| `4.3 Walk around the queen` (`*`) | `Rule::M3` / `reach_support` (lines 58, 415–437) | Identical on reachable states: when `is_edge(king)` and `abs(df) == 1 && abs(dr) == 1` to `queen`, steps one square orthogonally inward off that edge (with an extra corner-clearing guard `if off.len() != 1 { off.clear(); }`; see 2A.6 below). |
| `4.4 Approach diagonally` (`*`) | `Rule::M4` / `reach_support` (lines 59, 438–447) | Identical: steps to `(file + signum(df), rank + signum(dr))`, closer to both rank and file of `target`. |

---

### 2A. Conditions, Filters, Priorities, and Safeguards in `knight_follow.rs` (and `geometry.rs`) Not in `reading.md`

Even though zero reached moves differ, `knight_follow.rs` and `geometry.rs` contain the following conditions/safeguards that `instructions.md` and `reading.md` do not state:

1. **Dynamic 2-ply confinement + queen-safety characterization of Target Cage instead of lock-square table membership (`knight_follow.rs` lines 393–402; `geometry.rs` lines 54–60, 73–125):**
   - **Code:**
     ```rust
     pub fn valid_cage(king: u8, queen: u8, black: u8) -> Option<Cage> {
         let cage = Cage::new(queen, black)?;
         if cage.contains(king) || (adjacent(queen, black) && !adjacent(queen, king)) {
             return None;
         }
         (cage.size() > 6).then_some(cage)
     }
     // ...
     pub fn final_squares(king: u8, queen: u8, black: u8) -> Option<FinishSquares> {
         valid_cage(king, queen, black)?;
         let (corner, other) = corner_pair(king, queen, black)?;
         Some(corner_finish_squares(corner, rank_of(corner) == rank_of(other)))
     }
     ```
   - **Text (`instructions.md`, lines 68–69):**
     > "**Target cage.** A valid quarter cage with our queen on a queen cage lock square of its quarter cage corner."
   - **Comparison:** `reading.md` checks valid quarter cage + membership of `queen` in `LOCK_SQUARES[corner]`. The Rust code instead adds an en-prise guard `!(adjacent(queen, black) && !adjacent(queen, king))` in `valid_cage` and checks via `corner_pair` (`black_moves`) whether Black's king is confined to a two-square oscillation `{corner, other}` without checking `queen == cage_lock_square`. On legal White-to-move boards and post-`A1`/`F1`/`F4` positions, the two predicates coincide; on a Black-to-move position right after `2.2` plays `Qd7+` against `Kc8` (guarded by `Ke6`), `corner_pair` is `None` (because `b8`'s return move is `a8`, not `c8`), whereas `B(d7, a8)` is already a target cage under `instructions.md`.

2. **Pre-move valid quarter cage guard across *all* of Phase three, including `3.1`, `3.2`, and `3.3` (`knight_follow.rs` lines 297–300):**
   - **Code:**
     ```rust
     fn reach_final_cage(king: u8, queen: u8, black: u8, legal: &[Move]) -> (Rule, Vec<Move>) {
         if cage(king, queen, black).is_none() {
             return (Rule::F4, Vec::new());
         }
     ```
   - **Text (`instructions.md`, lines 169–178):**
     > "- **3.1 Corner finish.** * If Black's king is in a corner, move the queen to the reachable queen cage lock square of that corner..."
     > "- **3.2 Invert from edge rank.** * If the queen stands on either edge rank (1 or 8) and is at knight distance..."
     > "- **3.3 Invert from edge file.** * If the queen stands on either edge file (the a-file or the h-file) and is at knight distance..."
   - **Comparison:** Neither `3.1`, `3.2`, nor `3.3` states a pre-move valid-quarter-cage guard in `instructions.md` (`reading.md` checks pre-move valid quarter cage only at `3.4` and `3.5`). On reachable Phase-three states, `cage(king, queen, black)` is always `Some`, so line 298 never triggers.

3. **Rechecking Phase one's entry condition after `1.3` and `1.4`, and rechecking Phase three's entry condition (`final_squares`) on every `3.1` resumption (`knight_follow.rs` lines 120–123, 135–136, 161):**
   - **Code:**
     ```rust
     let phase = match self.phase {
         Phase::BuildCage => starting_phase(king, queen, black),
         phase => phase,
     };
     // ...
     if matches!(phase, Phase::ReachFinalCage | Phase::Mate)
         && let Some(squares) = final_squares(king, queen, black)
     ```
   - **Text (`instructions.md`, lines 87–88, 137–140, 175, 178, 185):**
     > "When an instruction refers you to a rule, resume checking at the rule you are referred to, without rechecking the phase's entry condition."
     > "Then after any Black move, continue with 1.1." / "Then after any Black move, continue with 3.1."
   - **Comparison:** `reading.md` skips Phase one's entry check on `('resume_rule', '1.1')` and skips Phase three's entry check on `('resume_rule', '3.1')`. The controller merges `1.3`/`1.4` continuations into `Phase::BuildCage` (re-running `starting_phase`) and checks `final_squares` on every `Phase::ReachFinalCage` turn. No reached move differs because a cornered queen after `1.3`/`1.4` never forms a valid quarter cage and `3.2`/`3.3`/non-target `3.4`/`3.5` never form a target cage.

4. **Post-move `final_squares` check on `3.1` (`Rule::F1`) before advancing to `Phase::Mate` (`knight_follow.rs` lines 164–170):**
   - **Code:**
     ```rust
     if matches!(rule, Rule::A1 | Rule::F1 | Rule::F4)
         && final_squares(action.movement.0, action.movement.1, black).is_some()
     {
         action.next_phase = Phase::Mate;
     }
     ```
   - **Text (`instructions.md`, line 169):**
     > "- **3.1 Corner finish.** * If Black's king is in a corner, move the queen to the reachable queen cage lock square of that corner - Then after any Black move, continue with 4.1."
   - **Comparison:** `3.1` unconditionally directs `"continue with 4.1"`, which `selector.py` encodes directly. The Rust controller keeps `next_phase = Phase::ReachFinalCage` unless `final_squares(...).is_some()` holds after the `3.1` move (which always holds in reachable play, per `3.1`'s explanatory Note).

5. **Corner-suppression safeguard in `4.3 Walk around the queen` (`knight_follow.rs` lines 419–436):**
   - **Code:**
     ```rust
     // 4.3: one square straight off the edge our king stands on. The rule
     // is marked as allowing exactly one move, so a corner supplies none.
     ...
     if off.len() != 1 {
         off.clear();
     }
     ```
   - **Text (`instructions.md`, lines 105–106, 199–201):**
     > "An instruction marked (*) allows exactly one move when it applies. These guarantees add no check for the player."
     > "- **4.3 Walk around the queen.** * If our king is on the edge of the board and diagonally next to our queen, move our king one square orthogonally off that edge."
   - **Comparison:** `knight_follow.rs` uses the `*` mark as an active filter clearing `off` if `king` stands in a corner (`off.len() == 2`). `reading.md` and `selector.py` treat `*` strictly as a claim to test (`"add no check for the player"`) and retain all inward orthogonal moves. No reached move differs because no lock square is diagonally adjacent to a board corner (`off.len()` is always `1` in Phase four).

6. **Explicit `legal_wtm` entry filter and move deduplication (`knight_follow.rs` lines 112–114, 194, 211–212):**
   - **Code:** `if !legal_wtm(king, queen, black) { return Vec::new(); }` and `moves.sort_unstable(); moves.dedup();`.
   - **Comparison:** `selector.py` verifies piece presence (`_pieces`) and relies on `python-chess` `board.legal_moves` (which already contains distinct legal moves on valid White-to-move KQK boards).

---

### 2B. Conditions, Filters, and Safeguards in `reading.md` (`selector.py`) Lacking in `knight_follow.rs`

1. **Pre-move valid quarter cage check in Phase two (`2.1` and `2.2`):**
   - **`reading.md` / `selector.py` (lines 257–263):** Checks `len(valid_quarter_cage_corners(wq, wk, bk)) == 1` before `2.1`/`2.2` (returning a `gap` if no valid quarter cage exists before White's move), grounded in:
     > `"keeping a valid quarter cage with the same quarter cage corner"` (`instructions.md`, lines 154–155, 160).
   - **`knight_follow.rs` (`establish_distance` + `cage_moves`, lines 274–295, 381–384, 450–453):** Checks only `same_side(queen, next_queen, black)` on the pre-move queen and `cage(king, next_queen, black)` on the post-move board, without verifying that `(king, queen, black)` was a *valid* quarter cage (e.g., `!cage.contains(king)` and `!matches!(size, 4 | 6)`) before White's move. (Always satisfied on reachable Phase-two states.)

2. **Fallthrough on zero-candidate conditional rules (`1.2`, `1.3`, `3.1`–`3.3`, `4.1`–`4.3`) with `notes` and explicit `gap` reporting:**
   - **`reading.md` / `selector.py`:** Following `"From there, check the rules in order and use the first one that supplies a candidate"` (`instructions.md`, lines 90–91, 93–94) and `selector-interface.md`, if an `If`-guarded rule's condition holds on an out-of-invariant board yet supplies zero legal moves, `selector.py` records a note and continues checking subsequent rules in that phase, returning `{'gap': rule, 'reason': ...}` if the phase supplies none.
   - **`knight_follow.rs` (`build_cage` lines 244–250, `reach_final_cage` lines 301–333, `Play::moves` lines 138–147, `reach_support` lines 412–441):** Uses mutually exclusive `if / else if / else` branches that return `(rule, Vec::new())` without falling through to later rules if a branch's `legal` filter is empty (for example, if `4.3` cleared `off` in a corner, `reach_support` returns `(Rule::M3, Vec::new())` rather than falling through to `4.4`). In reachable play from `start_memory`, every matched branch supplies at least one legal move, so fallthrough is never invoked.

3. **Direct geometric vs block-area validity test (`Valid quarter cage`):**
   - **`reading.md` / `selector.py` (lines 99–106):** Directly tests `is_diagonally_adjacent(wq, corner)` and `is_knight_move(wq, corner)` against `instructions.md` lines 38–39 (`"neither diagonally next to its corner nor a knight's move from its corner"`).
   - **`knight_follow.rs` (`cage`, line 357):** Tests `!matches!(cage.size(), 4 | 6)`. Because every `Cage::new` rectangle has width $\ge 2$ and height $\ge 2$, area $4 \iff 2 \times 2$ and area $6 \iff 2 \times 3$ or $3 \times 2$, so the two tests are algebraically identical on all $64^3$ triples.

---

## 3. Verdict: Complete Equivalence

All three requirements of `03-compare.md` for a **complete-equivalence verdict** are satisfied:

1. **Zero differences of every kind in `comparison/paired.json`:**
   - All 14 difference counts under `"differences"` equal `0`, `"examples"` is `{}`, and `comparison/differences.jsonl` contains `0` records (`0` bytes).
   - Supporting paired comparison counts: `144,508` starts paired; `288,280` paired states (`195,148` author nodes paired with `0` author nodes unreached; `285,496` selector states paired); `288,280` White move sets compared; `670,784` shared moves compared for rule number and `670,784` for manoeuvre step; `670,784` Black reply sets compared; `2,082,040` successors paired.

2. **Every entry under `established` in `comparison/paired.json` is `true`:**
   - `"no difference on any paired state": true`
   - `"at least one start paired": true`
   - `"every node of the author graph paired": true`
   - `"starts of the graph equal the expected starts": true` (`"expected starts": 144508`)
   - `"comparison complete": true` and `"complete equivalence on every paired state": true`

3. **Equal per-start longest lines (and board-level move/rule sets) in `comparison/by-board.json`:**
   - `"passed": true`, `"rule_numbers_agree": true`, `"differences": []`, and `"rule_number_differences"` count `0`.
   - Both `author` and `review` match identically on every start (`144,508` starts, `144,508` mating starts, maximum `L(s) = 31`, mean `L(s) = 14.381792012`), across all `144,508` reached boards and all `461,648` `(board, move)` pairs, and on every individual rule count in `move_rule_pairs_by_rule` (`0.1`: 192; `1.1`: 354,560; `1.2`: 936; `1.3`: 624; `1.4`: 48; `2.1`: 54,072; `2.2`: 36,184; `3.1`: 416; `3.2`: 1,152; `3.3`: 1,152; `3.4`: 28,888; `3.5`: 3,712; `4.1`: 16; `4.2`: 192; `4.3`: 16; `4.4`: 672).

**Verdict:** The frozen literal implementation `selector.py` derived independently from `instructions.md` is **completely equivalent** on every legal starting position, every reachable paired state, every permitted White move, every selecting rule label, every manoeuvre step (`None`), every Black reply set, every game termination, and every per-start longest mating length `L(s)` to the author's production Rust controller (`src/kqk/knight_follow.rs`, graph source `443117dacc17f82e`).
