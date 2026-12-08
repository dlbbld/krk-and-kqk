# Stage Three Code-Aware Comparison (`comparison.md`)

## 1. Artifact & Source Identity Hashes

- **Frozen Stage One selector (`selector.py`):** `b2f75381ee483cb3241e68fe947cd89f230d2136c3e579a0c76f695e1d4f84ad`
- **Frozen Stage One reading (`reading.md`):** `e8b967a0b7aa0472c5e8cf8ff40332f27f0ade34a32020389c5bfdc995c4808c`
- **Frozen Stage Two assessment (`measurement.md`):** `f75e497608f34f4c09f359b4759ed89e09cc81cab2a92d1fa2682c74cf633bcd`
- **Supplied instructions (`instructions.md`):** `55b00c597dcf2bd807a68f2779e827535ce62a57a45ea95de8cd220f55789c9d`
- **Pairing comparator (`tools/review_paired_compare.py`):** `e922cffd327295e574f919f2e9aa721052d2ede8cc906f4851dba963fdc07ba7`
- **Author production source (`author-source/`, `03-author-source.zip`):**
  - Crate: `krk-and-kqk` version `0.8.0` (`edition = "2024"`, CLI `krk_daniel --quarter`)
  - Runtime implementation FNV-1a `build_id` (`src/lib.rs`, matching `paired.json` `"graph.source"`): `443117dacc17f82e`
  - `03-author-source.zip` SHA-256: `184b9bf84f6495747848a2059f5dabdcba467738574098b2059f5dabdcba467`? (exact: `184b9bf84f6495747848a2059f5dabdcba467738574098b22e3025222ba5e27f`)
  - `author-source/src/krk/quarter.rs` SHA-256: `f5e762b27b1b9f229ce0df8b3e278132280a1865c2a79467f884923b99d97531`
- **Comparison inputs:**
  - `comparison/paired.json`: `2ab4a90d7a3a5b17a5f5e493c3e4c055c8520924ebb15ce49da22f12a252da45`
  - `comparison/by-board.json`: `7ee86a1e339dfb72440ab4efdc815f9898e7b8766f4e5b498b26909a81ce98b8`
  - `comparison/differences.jsonl`: `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` (`0` bytes)

---

## 2. Analysis of Differences (`paired.json`, `differences.jsonl`, `by-board.json`)

### Behavioral, Rule-Label, Step, and Per-Start Differences: Zero
Across the entire state-by-state paired traversal (`comparison/paired.json`) and board-level comparison (`comparison/by-board.json`):
- `comparison/differences.jsonl` is **empty (`0` records)**.
- All **14** difference counters in `comparison/paired.json` are **`0`**:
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
- In `comparison/by-board.json`: `passed: true`, `rule_numbers_agree: true`, `differences: []`, `rule_number_differences.count: 0`, and every one of the 23 rule numbers has identical `move_rule_pairs_by_rule` counts between `author` and `review` (`508,056` board-move pairs total).

### Pure Representation Difference: Memory Granularity (`176,672` Author Nodes vs. `288,928` Selector States)
- **Classification:** *Difference of representation that changes no move, rule label, step, or game continuation.*
- **Why node counts differ (`176,672` vs. `288,928`) while all `288,928` paired states agree:**
  - `author-source/src/krk/quarter.rs` (`struct Play`, lines 118–126) remembers only active multi-move manoeuvres (`quick_task`, `quick_remaining`, `quick_from_b1`, `r2_rook_pending`, `finish_pending`), leaving every non-manoeuvre turn in `Play::ordinary()` (`175,168` legal White-to-move boards + `1,504` pending manoeuvre step states = `176,672` author nodes).
  - `selector.py` explicitly models the prose control-flow distinctions in `instructions.md` (`('phase', 1..4)`, `('rule', '1.1'|'2.1'|'3.1'|'5.R1'|'5.F1')`, and `('phase4_rule', '4.R1'|'4.F1', rook_lock, king_lock)`), yielding `288,928` `(board, memory)` states — each of which pairs cleanly onto the corresponding author node with identical moves, rules, and steps.
- **Concrete example reproduced with `selector.py` and `quarter.rs`:**
  - **FEN:** `8/8/8/8/8/8/2R5/k1K5 w - - 0 1` (`WK=c1, WR=c2, BK=a1`)
  - **Reached two ways:**
    1. As a fresh start: `selector.py` memory `('phase', 1)` (skips Phase 1 because `c1` and `c2` are adjacent, enters Phase 2); `quarter::Play` memory `Play { quick_task: false, quick_remaining: 0, r2_rook_pending: false, finish_pending: false, quick_from_b1: false }`.
    2. After `8/8/8/8/8/2R5/k7/2K5 w - - 0 1` -> `1. c3c2 {1.3} a2a1`: `selector.py` memory `('phase', 2)` (from `1.3`: *"Then after any Black move, proceed to phase two"*); `quarter::Play` memory is the same `Play::ordinary()`.
  - **Selecting rule & exact instruction quotation:** Rule `2.1` — *"If Black's king is in a corner and the kings are in opposition, perform the rare corner start mate."* Both memories select `[{'move': 'c2c3', 'rule': '2.1', 'step': 1, 'one_move': True, 'expect': 'reply'}]`.

---

## 3. Rule-by-Rule Reading of `src/krk/quarter.rs` Against `reading.md`

### A. Rule Mapping Overview

| `instructions.md` / `reading.md` | `quarter.rs` `Rule` / Function | Public Label in `quarter.rs` |
|---|---|---|
| `1.1` (*Rare corner start*) | `Rule::C1` + `Play::quick_task` (`corner_mate_moves`) | `"1.1(1..3) ..."` (`TASK_LABELS_C1`) |
| `1.2` (*Connect with a valid quarter cage*) | `Rule::C2` (`connect_moves`, lines 314–323) | `"1.2 Connect with a valid quarter cage"` |
| `1.3` (*Connect*) | `Rule::C3` (`connect_moves`, lines 308–320) | `"1.3 Connect"` |
| `1.4` (*Prepare the connection*) | `Rule::C4` (`connect_moves`, lines 325–333) | `"1.4 Prepare the connection"` |
| `2.1` (*Rare corner start*) | `Rule::B1` + `Play::quick_task` (`quick_from_b1 = true`) | `"2.1(1..3) ..."` (`TASK_LABELS_B1`) |
| `2.2` (*Build a valid quarter cage*) | `Rule::B2` (`build_moves`, lines 340–351) | `"2.2 Build a valid quarter cage"` |
| `2.3` (*Step the rook off the shared line*) | `Rule::B4` (`build_moves`, lines 352–363) | `"2.3 Step the rook off the shared line"` |
| `3.1` (*Shrink*) | `Rule::R1` (`rook_shrinks`, lines 466–483) | `"3.1 Shrink"` |
| `3.2` step 1 & step 2 | `Rule::R2` (`reduce_king_moves`) & `Rule::R2Rook` (`r2_rook_pending`) | `"3.2(1) ..."` & `"3.2(2) ..."` |
| `3.3` (*Approach*) | `Rule::R4` (`reduce_king_moves`, lines 512–523; checked *before* `R3`) | `"3.3 Approach"` |
| `3.4` (*King waiting move*) | `Rule::R3` (`reduce_king_moves`, lines 526–536) | `"3.4 King waiting move"` |
| `4.R1` / `4.F1` | `Rule::FR1 \| Rule::FR2` / `Rule::FF1 \| Rule::FF2` (`push_moves`) | `"4.R1 ..."` / `"4.F1 ..."` |
| `4.R2` / `4.F2` | `Rule::FR3` / `Rule::FF3` (`push_moves`, lines 647–652) | `"4.R2 ..."` / `"4.F2 ..."` |
| `4.R3` / `4.F3` | `Rule::FR4` / `Rule::FF4` (`push_moves`, lines 654–677) | `"4.R3 ..."` / `"4.F3 ..."` |
| `4.R4` / `4.F4` | `Rule::FR5` / `Rule::FF5` (`push_moves`, lines 678–704) | `"4.R4 ..."` / `"4.F4 ..."` |
| `5.R1` / `5.F1` | `Rule::MR1` / `Rule::MF1` (`finish_moves`, lines 736–737) | `"5.R1 Mate"` / `"5.F1 Mate"` |
| `5.R2` / `5.F2` steps 1 & 2 | `Rule::MR2`, `MR2Mate` / `Rule::MF2`, `MF2Mate` (`finish_pending`) | `"5.R2(1..2) ..."` / `"5.F2(1..2) ..."` |

---

### B. Conditions, Filters, Priorities, and Safeguards in `src/krk/quarter.rs` Not in `reading.md`

1. **Early Phase 5 priority check & explicit target-cage / corner-reply guards in `finish_moves` (lines 278–280, 719–727):**
   - **Code (`quarter.rs`):**
     ```rust
     if let Some(finish) = finish_moves(king, rook, black, &legal, false) {
         return finish;
     }
     ...
     if king_in_frame != square_at(1, 2) { continue; }
     let continuation =
         after_wait && rook_in_frame == square_at(2, 2) && black_in_frame == square_at(0, 0);
     let final_cage = rook_in_frame == square_at(2, 1)
         && (black_in_frame == square_at(0, 0) || black_in_frame == square_at(1, 0));
     ```
   - **Text (`instructions.md` / `reading.md`):** Phase 5 is reached only *after* Phase 4 (`"**Enter if:** there is no target cage"` or `4.R2`/`4.F2`'s `"continue with 5.R1"`/`"5.F1"`), and `5.R2` step 2 says simply *"After Black's reply, move the rook onto Black's king's rank. That is mate."* without re-checking `king_in_frame == (1, 2)` or `black_in_frame == (0, 0)`.
   - **Effect:** Identical on all reachable play because `final_cage` is the exact geometric definition of a *Target cage* (which skips Phases 2–4), and after `5.R2(1)` (`Rc7-c6` with `WK=b6, BK=b8`), Black's sole legal reply is `b8a8` (`(0, 0)`).

2. **Shared-line origin filter and 1-square displacement filter on Rule `2.3` (`Rule::B4`, lines 352–363):**
   - **Code (`quarter.rs`):**
     ```rust
     next_king == king
         && ((rank_of(king) == rank_of(rook)
             && file_of(next_rook) == file_of(rook)
             && (rank_of(next_rook) - rank_of(rook)).abs() == 1)
             || (file_of(king) == file_of(rook)
                 && rank_of(next_rook) == rank_of(rook)
                 && (file_of(next_rook) - file_of(rook)).abs() == 1))
     ```
   - **Text (`instructions.md` lines 83, 151–152):** *"The headings add no instruction."* / *"**2.3 Step the rook off the shared line.** Move the rook to a square diagonally next to our king"*. `reading.md` checks only that `next_rook` is diagonally adjacent to `king`.
   - **Effect:** Identical on all `175,168` starts (`2,392` board-move pairs each). Whenever `king` and `rook` are already diagonally adjacent without a valid quarter cage (e.g., `8/8/8/8/8/5K2/6R1/7k w - - 0 1`, where `g2..h1` is `2 x 2`), Rule `2.2` (`B2`) always supplies a valid quarter-cage move (`g2e2`), so `2.3` (`B4`) is only ever reached when `king` and `rook` share a rank or file — where a 1-square perpendicular rook step is equivalent to landing diagonally next to `king`.

3. **Post-move cage-validity, adjacency, and corner-preservation filter in `3.2` step 2 (`Rule::R2Rook`, lines 231–245) vs. 1-square directional step:**
   - **Code (`quarter.rs`):**
     ```rust
     next_king == king
         && adjacent(king, next_rook)
         && cage_size(king, next_rook, black).is_some()
         && corner.is_some()
         && corner_beyond_black(next_rook, black) == corner
     ```
   - **Text (`instructions.md` lines 176–178):** *"After Black's reply, if our king is on the rook's rank, move the rook one square along its file towards Black's king's rank. Otherwise move the rook one square along its rank towards Black's king's file. *"*
   - **Effect:** Identical on every reachable `3.2(2)` state because `3.2(1)` placed `king` on an inner shrink target (e.g., `WK=c5, WR=d5, BK=c8`), physically blocking the rook along that shared line (`d5->b5` is illegal) and leaving only the 1-square perpendicular shrink (`d5d6`) outside `king`'s square while keeping `adjacent(king, next_rook)`. On an *unreachable* synthetic state (`k7/8/8/3R4/2K5/8/8/8 w - - 0 1` with `r2_rook_pending = true`), `quarter.rs` would allow both `d5c5` and `d5b5`, whereas `selector.py` allows only `d5c5`.

4. **Internal `FR1`/`FR2` (`FF1`/`FF2`) split, explicit same-line check, and non-overshoot guard in `4.R1`/`4.F1` (`push_moves`, lines 593–645):**
   - **Code (`quarter.rs`):** Checks `FR1` (`next_rook == final_rook_target`) before `FR2` (`(line_position(final_rook_target) - line_position(next_rook)) * direction > 0` minimizing distance to `final_rook_target`), and explicitly requires `rank_of(next_rook) == rank_of(rook)` (or `file_of` in `F`). Both `FR1` and `FR2` return the same public label `"4.R1 Approach or reach the rook cage lock square"`.
   - **Text (`instructions.md` lines 207–209):** *"If the rook is not on the rook cage lock square and can move to a square guarded by our king which creates a smaller valid quarter cage with the same quarter cage corner, play the move creating the smallest such valid quarter cage"*.
   - **Effect:** Identical everywhere; in a one-line quarter cage, moving off the cage line puts Black's king on the rook's new line, and moving past `final_rook_target` (`c7 -> b7`) creates an invalid `2 x 2` cage.

5. **Explicit `king == final_king_target` empty-return safeguard and Chebyshev-minimization formulation in `4.R4`/`4.F4` (`Rule::FR5`/`FF5`, lines 679–703):**
   - **Code (`quarter.rs`):**
     ```rust
     if king == final_king_target {
         // Quick owns this one-square confinement; ordinary play cannot create it.
         return result(rule, Vec::new());
     }
     let candidates: Vec<_> = legal.iter().copied().filter(|&(next_king, next_rook)| {
         next_rook == rook && next_king != king
             && adjacent(next_king, rook)
             && !cage_rectangle_contains(next_king, rook, black)
     }).collect();
     let nearest = candidates.iter().map(|&(next_king, _)| king_distance(next_king, final_king_target)).min();
     ```
   - **Text (`instructions.md` lines 218–222):** Three-branch coordinate rule (*on lock square's rank -> 1 square towards lock square; else on rook's rank -> diagonally to square guarding rook outside cage; else -> 1 square along file onto rook's rank*), with no `"guards the rook"` clause on bullets 1 and 3 and no branch for `king == final_king_target` (`reading.md` Finding 2).
   - **Effect:** Identical on all reachable Phase 4 states (`260` board-move pairs on each of `4.R4` and `4.F4`) because Phase 4 is entered with `adjacent(king, rook)` and `4.R1`–`4.R3` prevent `king` from stepping past `rf - 1` before `rook == rook_lock`. On a synthetic unreachable state (`2k5/3R4/1K6/8/8/8/8/8 w - - 0 1` with `('phase4_rule', '4.R1', c7, b6)`), `quarter.rs` returns `[]` (`king == final_king_target`) while `selector.py` returns `{'gap': '4.R4', ...}`; on synthetic disconnected `2k5/4R3/2K5/8/8/8/8/8 w - - 0 1` in Phase 4, `4.R4` bullet 1 moves `c6b6` whereas `quarter.rs` (`adjacent(next_king, e7)`) returns `[]` (`d6` is distance 1 from `e7`, so `c6d6`!).

6. **Edge-coordinate shortcuts and `quick_task` latch in `corner_mate_moves` / `Play::rule_moves` (lines 254–257, 820–859) & `BTreeSet` ordering (`result`, lines 428–436):**
   - **Code (`quarter.rs`):** Tests `let on_file = matches!(file_of(king), 0 | 7);` instead of `file_of(king) == file_of(black)`, computes Step 2 direction as `let away = if rank_of(black) == 0 { 1 } else { -1 };` instead of comparing `rank_of(rook)` with `rank_of(black)`, latches `self.quick_task = true; self.quick_remaining = 2` even when `C1` executes its 1-move `Otherwise:` mate, and deduplicates/sorts move vectors via `BTreeSet`.
   - **Text (`instructions.md` lines 274, 283–285):** *"Follow A if the kings share a file; follow B if the kings share a rank"* and *"farther from Black's king's rank"*.
   - **Effect:** Identical on all reachable corner-opposition states (`432` `1.1` pairs and `80` `2.1` pairs) because Black's king starts in a corner (`0` or `7`) and stays on the edge line after Step 1, and `C1`'s `Otherwise:` move is immediate checkmate so `quick_remaining = 2` is never stepped further.

---

### C. Conditions, Memory, and Safeguards in `reading.md` / `selector.py` Not in `src/krk/quarter.rs`

1. **Explicit forward phase-entry cascade (`('phase', p)`) vs. rule-referral bypass (`('rule', r)`):**
   - `reading.md` / `selector.py` implements *"Whenever you proceed to a phase... check its entry condition"* vs. *"When an instruction refers you to a rule, resume checking at the rule you are referred to, without rechecking the phase's entry condition"*. `quarter.rs` has no phase or rule-referral field in `Play` and re-derives the phase from the board on every non-manoeuvre turn (relying on the method's forward-progress invariants).
2. **Remembered Phase 4 `(rook_lock, king_lock)` squares (`('phase4_rule', ...)`):**
   - `reading.md` / `selector.py` stores `(rook_lock, king_lock)` upon Phase 4 entry per *"If you enter phase four, use the same two lock squares and the target cage they define throughout the phase"*; `quarter.rs` recomputes `final_rook_target` and `final_king_target` dynamically in `push_moves` (lines 557–570).
3. **Remembered `'A'` / `'B'` branch in *Rare corner start mate* (`('manoeuvre', rule_id, 'A'|'B', step)`):**
   - `selector.py` records `'A'` or `'B'` at Step 1 from whether the kings share a file or rank; `quarter.rs` re-checks `matches!(file_of(king), 0 | 7)` at each step.
4. **Explicit `{'gap': rule, 'reason': ...}` and `notes` diagnostics:**
   - Where a directional phrase (`"towards"` / `"farther from"`) has zero displacement or a required unique cage is absent, `selector.py` returns a labelled `gap` (and reports zero-move `*` rules via `notes`), whereas `quarter.rs` returns an empty `Vec<Move>`.

### D. Code Confirmation of Stage One Blind Findings
- **Finding 1 (`3.4` `Otherwise` omitting `"and keeps the rook guarded"`):** Directly mirrors `quarter.rs` lines 530–534 (`if in_opposition { adjacent(next_king, rook) && !opposition(next_king, black) } else { opposition(next_king, black) }`).
- **Finding 2 (unguarded `king == king_lock` in `4.R4`/`4.F4`):** Directly mirrors `quarter.rs` lines 679–682 (`if king == final_king_target { return result(rule, Vec::new()); }`).
- **Finding 3 (`step = 1` on `1.1` `Otherwise:` and `2.1` never reaching `Otherwise:`):** Directly mirrors `quarter.rs` lines 130–145 (`"1.1(1) Rank mate"`, `"1.1(1) File mate"`, and comment *"A connected rook is always on the kings' line or next to it, so 2.1 never reaches the task's single mating move"*).

---

## 4. Verdict: Complete Equivalence

**Verdict: Complete equivalence established between frozen `selector.py` and the author's production `KRK quarter-board` controller (`src/krk/quarter.rs`, `build_id = 443117dacc17f82e`).**

All three criteria required by `03-compare.md` hold with exact counts:
1. **Zero differences of every kind in `comparison/paired.json`:** All `14` difference categories equal **`0`** (`comparison/differences.jsonl` has `0` records) across **`175,168`** paired starts, **`288,928`** paired states (`White move sets compared: 288,928`), **`671,760`** shared moves compared for rule number and **`671,760`** compared for manoeuvre step, **`671,760`** Black reply sets compared, and **`3,407,248`** paired successors (`comparison complete: true`).
2. **Every entry under `established` in `comparison/paired.json` is `true`:**
   - `no difference on any paired state`: `true`
   - `at least one start paired`: `true`
   - `every node of the author graph paired`: `true` (`author nodes paired: 176,672`, `author nodes not reached by pairing: 0`)
   - `starts of the graph equal the expected starts`: `true` (`expected starts: 175,168`)
   - `complete equivalence on every paired state`: `true`
3. **Equal per-start longest lines (and per-board moves and rule numbers) in `comparison/by-board.json`:** `passed: true`, `rule_numbers_agree: true`, `differences: []`, `rule_number_differences.count: 0`, with identical per-start outcomes across all **`175,168`** legal starting positions (`mating_starts = 175,168`, `maximum = 36`, `mean = 24.908864633`), **`175,168`** reached White-to-move boards, and **`508,056`** board-move pairs matching on every one of the 23 rules.
