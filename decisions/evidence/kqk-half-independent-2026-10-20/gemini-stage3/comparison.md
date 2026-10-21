# Stage-Three Code-Aware Comparison: KQK Half-Board (`comparison.md`)

## 1. Frozen Snapshots and Source Identities

Before extracting or inspecting `03-author-source.zip`, all stage-one and stage-two artifacts were copied to `C:\temp\agy-kqk-half-board\snapshots\pre-compare` and verified by SHA-256:

| Artifact / Input | Path | Identity (SHA-256 / Build ID) |
| --- | --- | --- |
| Stage-1 prompt | `C:\temp\kqk-half-review-2026-10-20\01-initial\prompt.md` | `B56C63474AE9B9F5B711CB11FE4D9EC9835A048A4C20BAAEA8F902A3DF911178` |
| Method instructions | `C:\temp\kqk-half-review-2026-10-20\01-initial\instructions.md` | `CB19B37FDD5F0107DBE82A612ED31773E0A9101F476C49A752410C42CA60B93B` |
| Stage-2 prompt | `C:\temp\kqk-half-review-2026-10-20\02-measure.md` | `4D776FBEEE3EC9E0A15D71BEE0B3D16D6E3FBB22F8FF0B941459017114B7EC85` |
| Stage-3 prompt | `C:\temp\kqk-half-review-2026-10-20\03-compare.md` | `9065C9A616F5234158D66F73B72CA28717598BA454260247A0629DF0BC2573F8` |
| Author source archive | `C:\temp\kqk-half-review-2026-10-20\03-author-source.zip` | `D4C39A10B35A304C319578B2BE680007A0A5C4B6DB91D0938823F0A25341D1E4` |
| Author `kqk_daniel --half build-id` | `author-workspace\src\kqk\half.rs` (+ crate sources) | `cb118d80c3a47924` (FNV-1a over 19 source files) |
| Frozen stage-1 reading | `C:\temp\agy-kqk-half-board\reading.md` | `0DC337E4933F1736B57EBE28D7A63D5408887C887866648CB062BB347AA9CADA` |
| Frozen stage-1 selector | `C:\temp\agy-kqk-half-board\kqk_half_board.py` | `7B4D04FDC03234F966F24008172E30EFF6F98A8B73B0BB88AAA853A7FE29D2AD` |
| Frozen stage-1 access record | `C:\temp\agy-kqk-half-board\access.md` | `FE4C87C0384717133F772D85141870A50CFC70C18E129B90E5A7D98CD8B9DB6F` |
| Frozen stage-2 harness (`v1`) | `C:\temp\agy-kqk-half-board\measure_kqk.py` | `D1913D7AB15DA9708E764C3870CC1F94723A9E43CEDB6FF2DFDFAE710ED1B795` |
| Frozen stage-2 run log | `C:\temp\agy-kqk-half-board\measurement_run.log` | `1E9F348F5D11998B71FAB5D7DD6D8AC75C316E15E6F1F495FE6D395FEC0CF94D` |
| Frozen stage-2 JSON summary | `C:\temp\agy-kqk-half-board\measurement_summary.json` | `F774EA10E746C1115AE3CED3CB3B641F808A5D029C3C59FA5613F80F681871C0` |
| Frozen stage-2 report | `C:\temp\agy-kqk-half-board\measurement.md` | `8C6158E8EA978C40321FB7EA56298FA6DBE6D0E56402800F45D9CF13595B57C5` |
| Frozen stage-2 access addendum | `C:\temp\agy-kqk-half-board\access-02-measure.md` | `9447D1A7249D628F383BDFCD7D97D9F28A27165F89412912DD4573E54DB1209B` |

The author's crate was extracted to `C:\temp\agy-kqk-half-board\author-workspace` and built natively on Windows (`cargo 1.96.1 (356927216 2026-06-26)`) via `cargo build --release --bins`. Windows Smart App Control did not block execution of `target\release\kqk_daniel.exe`.

## 2. Executive Summary of Comparison

An exhaustive bisimulation comparison (`compare_kqk.py`) was run between the complete transition graph exported by `kqk_daniel.exe --half graph` and the frozen independent selector `kqk_half_board.py`, starting from all `144,508` legal White-to-move KQK positions and traversing every permitted White candidate move and every legal Black reply.

| Metric | Independent (`kqk_half_board.py` + `measure_kqk.py`) | Author (`src/kqk/half.rs` + `kqk_daniel --half`) | Agreement |
| --- | --- | --- | --- |
| Legal starting positions | `144,508` | `144,508` | Exact match |
| Starts mating under all choices & replies | `144,508` (`100.0%`) | `144,508` (`100.0%`) | Exact match |
| Failing starts | `0` | `0` | Exact match |
| Maximum $L(s)$ across all starts | `47` White moves | `47` White moves | Exact match |
| Sum of $L(s)$ across all starts | `2,782,956` | `2,782,956` | Exact match |
| Mean $L(s)$ across all starts | `19.258144878` (`695,739 / 36,127`) | `19.258144878` (`695,739 / 36,127`) | Exact match |
| Per-start $L(s)$ differences (out of 144,508) | `0` | `0` | Exact match on all 144,508 starts |
| Reported longest-start FEN | `8/8/8/8/8/7Q/2k5/K7 w - - 0 1` | `8/8/8/8/8/7Q/2k5/K7 w - - 0 1` | Exact match |
| Allowed White `(move, rule)` differences across all reachable states | `0` (across 249,576 verified state pairs) | `0` (across 202,836 author graph nodes) | **100% behavioral equivalence** |
| Legal Black reply differences across all reachable states | `0` | `0` | **100% behavioral equivalence** |
| Distinct reachable `(position, state)` nodes | `249,576` | `202,836` | Representation granularity difference (`46,740` state merges; see Section 4) |

**Headline conclusion:** On the reachable KQK domain from all `144,508` legal starting positions, `kqk_half_board.py` and `src/kqk/half.rs` are **100% behaviorally bisimilar**: at every reachable state, both implementations select the exact same rule code (`Z1`–`Z6`, `B1`–`B4`, `FR1`, `FR2`, `FR4`–`FR7`, `FF1`, `FF2`, `FF4`–`FF7`), permit the exact same set of White moves (including all tied choices and `S3` direction branches), face the exact same legal Black replies, and yield the exact same $L(s)$ for every start.

## 3. Rule-by-Rule and Phase-by-Phase Agreement

### 3.1 Phase Zero (`Z1`–`Z6`) and Delegated Mating Tasks

- **Entry condition:**
  - `kqk_half_board.py`: `bk in CORNERS and (is_opposition(wk, bk, direction=None) or is_knight_distance(wq, bk))`
  - `src/kqk/half.rs`: `corner_opposition(king, black) || corner_knight(queen, black)` (in `Play::new` and `Phase::Start`).
  - Both evaluate true on the exact same `832` starting positions.
- **Delegated mating tasks (`Z1`, `Z6`, `FR5`/`FF5`):**
  - **`Z1`:** `kqk_half_board.py` filters `board.legal_moves` for immediate checkmate (`board.is_checkmate()`); `half.rs` calls `mate_moves(black, &legal)`, which filters legal White moves for `replies.is_empty() && queen_hits(next_queen, black, next_king)`. Both return the exact same set of mating moves.
  - **`Z6`:** Both move the queen from the active cage lock square to the corner's `mating_square` (`b7`, `g7`, `b2`, or `g2`).
  - **`FR5` / `FF5`:** Both move the queen one step along its file onto Black's rank (`FR5`) or along its rank onto Black's file (`FF5`) when the kings stand in opposition, delivering mate when Black is on the edge rank/file.
- **Corner finish table (`Z2`–`Z5`):**
  - `kqk_half_board.py` stores the explicit 8-row `CORNER_TABLE` from `instructions.md`.
  - `src/kqk/geometry.rs` computes the same 8 rows via reflection from the corner (`corner_finish_squares(corner, along_rank)` with offsets `(3, 1), (1, 2), (1, 1)` for `along_rank = true` and `(1, 3), (2, 1), (1, 1)` for `along_rank = false`).
  - In `Z3`, both move the queen to the square `(2, 2)` diagonally inward from the corner (`c6` for `a8`, `f6` for `h8`, `c3` for `a1`, `f3` for `h1`) when our king occupies `Z2`'s destination, and in `Z4` both move the queen diagonally to the other cage lock square.
  - In `Z5`, both filter legal king steps to squares outside the corner rectangle (`is_outside_corner_rectangle` in Python vs. `((file_of(k) - file_of(queen)) * (file_of(corner) - file_of(queen)) < 0 || (rank_of(k) - rank_of(queen)) * (rank_of(corner) - rank_of(queen)) < 0)` in Rust) and pick those minimizing Chebyshev (`king_distance`) distance to `support_mating_square`.

### 3.2 Phase One (`B1`–`B4`) and the Stage-One `B1` Wording Point

- In `reading.md` (Section 6.1), the one genuine wording question identified during stage one was how `B1` combines minimal-depth rank cages and minimal-depth file cages when both can be made (and when a single move creates both simultaneously).
- Compare `kqk_half_board.py` (lines 398–408) with `src/kqk/half.rs` (`prepare`, lines 254–269):
  - `src/kqk/half.rs`:
    ```rust
    let mut smallest = Vec::new();
    for axis in [Axis::Rank, Axis::File] {
        if let Some(minimum) = safe
            .iter()
            .filter_map(|&(_, q)| cage(king, q, black, axis).map(|c| c.0))
            .min()
        {
            for &m in &safe {
                if cage(king, m.1, black, axis).map(|c| c.0) == Some(minimum)
                    && !smallest.contains(&m)
                {
                    smallest.push(m);
                }
            }
        }
    }
    ```
  - This is identical to the union reading implemented in `kqk_half_board.py`: each axis independently computes its minimum achievable cage depth over all safe, non-excluded queen moves, and `B1` returns the deduplicated union of moves achieving the minimum rank-cage depth and moves achieving the minimum file-cage depth, deferring axis choice to Phase two (`next_axis = None`, `next_phase = Phase::AfterBuild`).
- For `B2`, `B3`, and `B4`, both check `empty_edge` (`is_on_empty_edge_line`) and `is_corner`:
  - Neither on empty edge line nor in corner $\to$ `B2` (move to unattacked square on empty edge line);
  - Not in corner (so on an empty edge line) $\to$ `B3` (move to unattacked corner);
  - In corner $\to$ `B4` (move to another unattacked corner).

### 3.3 Phase Two (`S1`–`S3`) and Phase Three (`FR1`–`FR7`, `FF1`–`FF7`)

- **Axis selection (`S1`–`S3`):**
  - When a single cage exists, both lock in that axis (`Some(Axis::Rank)` / `direction="rank"`, or `Some(Axis::File)` / `direction="file"`).
  - When both a rank cage and a file cage exist (at game start or in `Phase::AfterBuild` / `continuation="PHASE_2"`), both evaluate `FR1`–`FR7` (producing actions with `next_axis = Some(Axis::Rank)`) and `FF1`–`FF7` (producing actions with `next_axis = Some(Axis::File)`), returning the combined candidate list.
- **Phase three rules (`FR1`, `FR2`, `FR4`, `FR5`, `FR6`, `FR7` and `FF*` counterparts):**
  - `kqk_half_board.py` writes out the Rank and File instructions explicitly using coordinates; `src/kqk/half.rs` normalizes coordinates via `north_frame(orientation, sq)` (where `orientation` $\in \{0, 1, 2, 3\}$ rotates/reflects the board so that the cage always faces north, i.e., `rank_of(k) < rank_of(q) < rank_of(b)`).
  - Under `north_frame`, every condition in `play_cage` (lines 321–400 of `half.rs`) is algebraically identical to `kqk_half_board.py`:
    - `FR1` / `FF1`: unattacked queen move (`!adjacent(q, black)`), not at knight distance from a cornered Black king (`!corner_knight(q, black)`), strictly reducing cage depth (`c.0 < depth`), minimizing new depth.
    - `FR2` / `FF2`: `rank_of(q) + 1 < rank_of(b) && adjacent(square_at(file_of(q), rank_of(q) + 1), b)` $\to$ move queen along its line to `far = if file_of(b) <= 3 { 7 } else { 0 }`.
    - `FR4` / `FF4`: `opposition` on the active axis, Black king at Manhattan distance 1 from a corner `c` (`|file(b) - file(c)| + |rank(b) - rank(c)| == 1`, which is identical to `on_edge and king_distance(bk, c) == 1`), and queen on `c`'s diagonal (`|file(q) - file(c)| == |rank(q) - rank(c)|`) $\to$ move queen diagonally one step onto Black's rank/file away from Black's file/rank.
    - `FR5` / `FF5`: `opposition` $\to$ move queen one step orthogonally onto Black's rank/file.
    - `FR6` / `FF6`: `target = square_at(file_of(b) + if file_of(b) <= 3 { 1 } else { -1 }, rank_of(q) - 1)`; if `k != target`, step king by `(signum(df), signum(dr))` toward `target`.
    - `FR7` / `FF7`: move queen along its line to `far` (`7` if Black is on `0..=3`, else `0`), or one square inward (`6` or `1`) if already at `far`.

## 4. Classification of Differences: Prose Ambiguity, Code Errors, Measurement Errors, and Representation Differences

### 4.1 Prose Ambiguities
- **None caused any divergence.** The only non-trivial interpretive point identified in `reading.md` (`B1` union of smallest rank cage and smallest file cage) was implemented identically in both `kqk_half_board.py` and `src/kqk/half.rs`.

### 4.2 Code Errors
- **Zero code errors** in either `kqk_half_board.py` or `src/kqk/half.rs`.

### 4.3 Measurement Errors and Harness Methodology Comparison
- **Zero measurement errors** in either `measure_kqk.py` or `src/bin/support/measurement.rs`. Both report `144,508 / 144,508` mating starts, `0` failures, $\max L(s) = 47$, and $\sum L(s) = 2,782,956$.
- **Methodological note on the two measurement harnesses:**
  - The author's harness (`src/bin/support/measurement.rs`) constructs the finite directed graph of `State { king, piece, black, memory }` nodes (`202,836` nodes) and propagates win values backward from terminal checkmate edges (`solve()`, lines 328–360). That bottom-up solver guarantees termination and detects any cycle in `(position, memory)` (since nodes in or reaching a cycle never have `remaining[parent]` reach `0`), stalemate, queen capture, or empty move list, but does not separately track board-only repetition history across distinct `memory` states or enforce a 50-move cap in `solve()`.
  - Our stage-two harness (`measure_kqk.py`) explicitly tracks actual board history `board_counts[(turn, wk, wq, bk)]` on both White's turn and Black's turn across distinct `MethodState` values and enforces `max_white_moves = 50`. Because the KQK half-board transition graph is a pure DAG with maximum line length $47 \le 50$ and no threefold board repetitions across distinct states, both harnesses arrive at identical numbers on every start.

### 4.4 Representation Differences (Explaining `249,576` vs. `202,836` Reachable Graph Nodes)

While the two implementations are 100% bisimilar on all reachable play, `kqk_half_board.py` has `249,576` reachable `(FEN, MethodState)` nodes whereas `src/kqk/half.rs` has `202,836` reachable `(FEN, Play)` nodes—a difference of `46,740` merged state nodes. All `46,740` merges come from four state-representation design choices where `kqk_half_board.py` records the literal rule-continuation label from `instructions.md` while `src/kqk/half.rs` normalizes equivalent states into `Phase::Ordinary` or `Phase::Finish`:

1. **Initial root state (`continuation="START"`) vs. `Play::new` pre-classification (`Phase::Ordinary`):**
   - **Difference:** `kqk_half_board.py` represents every root start with `MethodState(continuation="START", direction=None)` and evaluates phase entry inside `select_candidates`. In `src/kqk/half.rs`, `Play::new(king, queen, black)` immediately classifies non-Phase-0 starts as `Phase::Ordinary` with `axis = Some(Axis::Rank)` (`30,444` starts), `axis = Some(Axis::File)` (`30,444` starts), or `axis = None` (`82,788` starts). Because subsequent moves in Phase 1 (`B2`–`B4`) and Phase 3 (`FR*`/`FF*`) also transition to `Phase::Ordinary`, any board position that is both a legal root start and reachable on move $t \ge 1$ shares a single `(FEN, Play)` node in `half.rs`, whereas `kqk_half_board.py` keeps the root (`continuation="START"`) distinct from the post-move state (`continuation="FR1"`, `"FF1"`, `"B1"`, or `"B2_AFTER"`).
   - **Concrete FEN example:** `8/8/8/3k4/8/8/8/K1Q5 w - - 0 1` (`Ka1, Qc1, kd5`).
     - At move 1 (as a starting position): `kqk_half_board.py` has `MethodState(continuation='START', direction=None)`, which enters Phase 2 (`S2`) $\to$ Phase 3 (`FF6`: `1. Kb2`). `half.rs` initializes `Play::new` directly to `Play { axis: Some(File), phase: Ordinary }`, which also selects `FF6: 1. Kb2`.
     - If this same board position is reached mid-game when already in file play (`continuation='FF1', direction='file'`), `half.rs` maps it to the same `Play { axis: Some(File), phase: Ordinary }` node, while `kqk_half_board.py` has `continuation='FF1'`. Both select `FF6: Kb2`.

2. **Phase three post-check continuation: `continuation="FR6"` / `"FF6"` vs. `Phase::Ordinary` (`1,016` Rank states + `1,016` File states):**
   - **Difference:** Rules `FR4`/`FR5` (and `FF4`/`FF5`) state: *"Then after any Black move, continue with FR6 [FF6]."* `kqk_half_board.py` sets `next_state.continuation = "FR6"` (or `"FF6"`), which on White's next turn starts rule evaluation directly at `FR6`/`FF6`. In `src/kqk/half.rs`, `play_cage` returns `Phase::Ordinary` with `Some(axis)` for all Phase 3 moves, so on White's next turn `play_cage` starts at `FR1`/`FF1`.
   - **Why behavior is identical on all `2,032` reachable states:** When `FR4` or `FR5` checks Black's king on `r_bk`, the kings stood in opposition (`|r_bk - r_wk| = 2`) with the queen on the rank between them, and the queen moved onto `r_bk`. Because White's king guards the three squares on the queen's old rank and the queen attacks the entire new rank `r_wq' = r_bk`, Black's king is forced to retreat one rank further away (`|r_bk' - r_wq'| = 1` and `|r_bk' - r_wk| = 3`). On White's next turn:
     - `|r_bk' - r_wq'| = 1` $\implies$ neither `FR1` nor `FR2` can tighten the cage;
     - `|r_bk' - r_wk| = 3 \neq 2` $\implies$ the kings are not in opposition, so `FR4` and `FR5` do not apply;
     - `|r_wq' - r_wk| = 2 \neq 1` $\implies$ White's king is two ranks from the queen and thus not on the king approach square, so `FR6` always applies.
   - **Concrete FEN example:** Start from `8/1k6/3Q4/1K6/8/8/8/8 w - - 0 1` (`Kb5, Qd6, kb7`).
     - Move 1: Kings are in rank-play opposition (`b5` and `b7`) with the queen on rank 6 (`d6`). Both select `FR5 Standard check`: `1. Qd7+`.
     - Black's reply: `1... Ka8` (or `1... Kb8`, `1... Kc8`), reaching FEN `k7/3Q4/8/1K6/8/8/8/8 w - - 0 1`.
     - Move 2 state and selection: `kqk_half_board.py` is in `MethodState(continuation='FR6', direction='rank')` and selects `FR6: 2. Kb6`. `src/kqk/half.rs` is in `Play { axis: Some(Rank), phase: Ordinary }`, checks `FR1` (false, depth already 1), `FR2` (false), `FR4` (false), `FR5` (false), and selects `FR6: 2. Kb6`.
   - *(Note on synthetic unreachable states: if one artificially invoked `kqk_half_board.py` with `continuation='FR6'` on a position where `|r_bk - r_wq| >= 2`, `kqk_half_board.py` would start at `FR6` as instructed, whereas `half.rs` has no separate `FR6` phase variant. Such a state can never occur in actual play.)*

3. **Phase one post-move continuations: `continuation="B2_AFTER"` (`3,632` states) and `continuation="B1"` (`1,460` states) vs. `Play { axis: None, phase: Ordinary }`:**
   - **Difference:** After `B2`, `instructions.md` says *"proceed to phase two if there is a cage; otherwise continue with B1."* After `B3` and `B4`, it says *"continue with B1."* `kqk_half_board.py` records `continuation="B2_AFTER"` after `B2` and `continuation="B1"` after `B3`/`B4`. In `src/kqk/half.rs`, `B2`, `B3`, and `B4` all transition to `Play { axis: None, phase: Ordinary }`.
   - **Why behavior is identical:** In `half.rs`, `Play { axis: None, phase: Ordinary }` checks `axes` (whether a rank or file cage exists); if a cage exists it enters `play_cage` (Phase 2 $\to$ Phase 3), and if no cage exists (`axes.is_empty()`) it calls `prepare` (`B1`). Moreover, because `B2`, `B3`, and `B4` all place the queen on a board edge (rank 1, rank 8, a-file, or h-file), the queen's line can never strictly separate the two kings after Black's reply, so no cage ever exists on the next turn and both implementations always evaluate `B1`.
   - **Concrete FEN example:** `8/8/8/8/8/7Q/2k5/K7 w - - 0 1` (`Ka1, Qh3, kc2`, the 47-move start).
     - Move 1: Both select `B3 Go to a corner`: `1. Qh1`.
     - After `1... Kc3` (`8/8/8/8/8/2k5/8/K6Q w - - 0 1`), `kqk_half_board.py` has `continuation='B1'` and `half.rs` has `Play { axis: None, phase: Ordinary }`. Both evaluate `B1` and select `2. Qb1`.

4. **Phase zero `Z5` vs. `Z6` continuation and `blocked_lock_square` memory (`64` states):**
   - **Difference:** In Phase zero, `src/kqk/half.rs` stores `Phase::CompleteCorner { corner, rank: !rank }` after `Z3` (encoding the *other* lock square via the inverted boolean `!rank`) and uses a single variant `Phase::Finish { corner, rank }` for both `Z5` and `Z6` (checking `if king == target` at the start of `finish_corner` to pick `Z6` vs. `Z5`). `kqk_half_board.py` stores `blocked_lock_square` in `Z3`, sets `cage_lock_square` in `Z2`/`Z4`, and transitions `continuation` from `"Z5"` to `"Z6"` when the king move lands on `support_mating_square` (or immediately without a move if `wk == support_mating_square` on entry to `Z5`).
   - **Concrete FEN example:** `k7/2Q1K3/8/8/8/8/8/8 w - - 0 1` (`Ke7, Qc7, ka8`) or `k7/2QK4/8/8/8/8/8/8 w - - 0 1` (`Kd7, Qc7, ka8`).
     - In `k7/2QK4/8/8/8/8/8/8 w - - 0 1` (`Kd7` blocks `d7`), both select `Z3: 1. Qc6+`. After `1... Ka7`, both select `Z4: 2. Qb5` (moving to the other cage lock square `b5`). After `2... Ka8`, both select `Z5: 3. Kc7` (reaching the support mating square `c7`). After `3... Ka7`, `kqk_half_board.py` is in `continuation='Z6'` and `half.rs` is in `Phase::Finish { corner: 56, rank: false }` with `king == target`; both select `Z6: 4. Qb7#`.
