# Code-Aware Stage 3 Comparison Report: `KQK knight follow` (`comparison.md`)

## 1. Executive Verdict and Supporting Counts

**Verdict: Complete Behavioural Equivalence (`complete_equivalence: true`).**

Across all **`144,508`** legal White-to-move KQK starting positions and every reachable paired state in the game graph, our frozen instruction-only selector (**[selector.py](file:///work/selector.py)**, SHA-256 `f185061ea51fb677ab5a44fbc80015cb6b58f41e3222290c89a5f381e2b6118e`) and the author's production Rust implementation (`src/kqk/knight_follow.rs` in **[03-author-source.zip](file:///work/03-author-source.zip)**, runtime identity `c2ae5cb5aed561e8`, graph export **[author-graph.tsv](file:///work/author-graph.tsv)**) are **100% equivalent** in:
1. Legal starting position domain (`144,508` starts);
2. Per-start longest mating line length $L(s)$ for every start (`144,508` roots compared, `0` mismatches, exact sum $\sum_s L(s) = 2,078,428$, maximum $L(s) = 31$);
3. Allowed White candidate move sets at every reachable paired state (`299,216` paired White states compared, `0` mismatches);
4. Selecting rule labels (`0.1` through `4.2`) for every allowed White move (`299,216` paired White states / `685,360` White move choices compared, `0` mismatches);
5. Legal Black reply sets at every resulting Black-to-move position (`685,360` paired Black positions and `2,114,200` Black replies compared, `0` mismatches);
6. Terminal checkmate edges (`256` terminal pairs compared, `0` mismatches); and
7. Successor board positions and paired successor method memories across every legal Black reply (`2,114,200` successor pairs compared, `0` mismatches, covering all `195,172` author graph states and all `299,216` reachable independent `(fen, MethodState)` states).

### Summary Counts Supporting the Verdict (from [comparison-summary.json](file:///work/paired-result/comparison-summary.json) / [/work/comparison-summary.json](file:///work/comparison-summary.json))

| Metric / Key in `comparison-summary.json` | Value |
| --- | --- |
| `runtime` | `c2ae5cb5aed561e8` |
| `author_initial_count` | **144,508** |
| `independent_initial_count` | **144,508** |
| `counts.root_longest_compared` | **144,508** |
| `author_state_count` | **195,172** |
| `author_states_covered` | **195,172** (100.0% of author graph) |
| `independent_states_paired` | **299,216** (100.0% of reachable `(fen, MethodState)` pairs) |
| `counts.white_pairs` | **299,216** |
| `counts.black_pairs` | **685,360** |
| `counts.black_replies_compared` | **2,114,200** |
| `counts.successor_pairs_compared` | **2,114,200** |
| `counts.terminal_pairs` | **256** |
| `mismatches_by_kind` | **`{}` (0 mismatches of any kind)** |
| `queue_exhausted` | **`true`** |
| `complete_equivalence` | **`true`** |
| `stored_every_record` | `false` (`comparison-states.jsonl` records every mismatching state by default; since `0` mismatches occurred, it is 0 bytes, SHA-256 `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`; full trace regenerable with `--every-record`) |

---

## 2. Frozen Artifact & Comparison Input Hashes

All Stage 1 and Stage 2 deliverables remain frozen and unmodified.

| Stage | File | SHA-256 Hash |
| --- | --- | --- |
| Stage 1 (Input) | [instructions.md](file:///work/instructions.md) | `0348b3252e395c003f20e20c2711f47d8d7652415f76bcec24d640c10a79e77b` |
| Stage 1 (Reading) | [reading.md](file:///work/reading.md) | `c402e178e9fea66918143a4ecf31937cc4c01c76596ceba4b613b450ead57778` |
| Stage 1 (Selector) | [selector.py](file:///work/selector.py) | `f185061ea51fb677ab5a44fbc80015cb6b58f41e3222290c89a5f381e2b6118e` |
| Stage 1 (Games) | [games.md](file:///work/games.md) | `9a801c6a052650d56b996af5f140a5b6af870871e09757ebaa97e9eb85556d28` |
| Stage 1 (Usability) | [usability.md](file:///work/usability.md) | `3e62b192f530f3d002a941ea963e2aa42a7b514c9bd79653a1ad73b9cb2d935e` |
| Stage 1 (Access) | [access.md](file:///work/access.md) | `1df8413cb28dc1b7e6da793f66c6e14bbb3ab778197a56b162f0ba77ea4ced12` |
| Stage 2 (Harness) | [measure_harness.py](file:///work/measure_harness.py) | `8e105815b6e572c3b081c0061964e520d8e35cca7cb4a41c234bb727adcdc33a` |
| Stage 2 (Reviewer TSV) | `/work/reviewer-measurement/per-start.tsv` | `27f89e272caeb30dbf181bfc727118167043eb71c6bb5493042f3f303df125e9` |
| Stage 2 (Coordinator TSV) | `/work/measurement-run/per-start.tsv` | `bec3102349d95ef24a9b4463985d027caf3ccdb3ffa71656543e97d2e060aa09` |
| Stage 2 (Report) | [measurement.md](file:///work/measurement.md) | `08c180ea191da36221ed85ad1c6145f7ae4d90ef6e9f76166d6a9eee3c334a7b` |
| Stage 2 (Access) | [access-stage2.md](file:///work/access-stage2.md) | `d45107555591320837c6ac32ca69b5b40771ace163826dd4695e49a9cdf5037d` |
| Stage 3 (Author source archive) | [03-author-source.zip](file:///work/03-author-source.zip) | `547ccc5c737aae72a5aee334c174c596d01f9f73ce78d9a6cb67ce2381bb9d5e` |
| Stage 3 (Author runtime graph) | [author-graph.tsv](file:///work/author-graph.tsv) | `a58110db9ea7e06f35443825628a76ffb13b6eb6b5e2fc090c25da1a4e7ed761` |
| Stage 3 (Paired checker) | [coordinator-paired.py](file:///work/paired-result/coordinator-paired.py) | `eac41adac5c4ae660e8ea95a02b5778757f6a5fd49e5ab9761d7ee76c0389e4d` |
| Stage 3 (Paired summary) | [comparison-summary.json](file:///work/paired-result/comparison-summary.json) | `d24dc36a71d70f910c6878c58f7210c44c91c9314db305e94e8f4d44d4fa837f` |
| Stage 3 (Paired states JSONL) | [comparison-states.jsonl](file:///work/paired-result/comparison-states.jsonl) | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| Stage 3 (First-reading checks) | [coordinator-first-reading-claims.txt](file:///work/paired-result/coordinator-first-reading-claims.txt) | `0d239cc47fe80d2ed95054f93f420b688b2beced83762ba4d7e5a352717145fe` |

---

## 3. Audit of the Paired-State Walker (`coordinator-paired.py`) and State-Count Reconciliation

### 3.1 How `coordinator-paired.py` Pairs States, Moves, Replies, Terminal Edges, and Memories
We inspected [coordinator-paired.py](file:///work/paired-result/coordinator-paired.py) (lines 18–207) and verified each comparison step:
1. **Author graph ingestion (`author_tables`, lines 18–43):**
   - Verifies header lines `source\tc2ae5cb5aed561e8` and `method\tKQK knight follow method`.
   - Reads every `node` row `(index, root, failed, distance, fen, memory)` into `nodes[index] = (fen, memory, distance)` (asserting `failed == "0"`) and records all `144,508` root nodes (`root == "1"`) in `roots[fen] = index`.
   - Reads every `edge` row `(index, number, white, black, target, label)` into `edges[index][white] = (number, rule_code, {black: target})`, where `rule_code = label.split()[0]` (e.g., `"3.4"` from `"3.4 Follow"`).
2. **Root domain and per-start longest-line check (lines 95–103):**
   - Compares `roots.keys()` against `independent.keys()` from our frozen `per-start.tsv` (`roots.keys() ^ independent.keys() == set()`, confirming identical `144,508`-start domains).
   - Pairs each root FEN's author node `index` with our initial `MethodState(mode='phase', target='0', last_rule=None)` (`144,508` root pairs) and verifies `independent[fen] == length` (`counts["root_longest_compared"] = 144,508`, `0` mismatches).
3. **White candidate and rule-label comparison (lines 104–132):**
   - Pops each reachable `(index, memory)` pair from the BFS queue (`counts["white_pairs"] = 299,216`).
   - Calls our frozen `selector.select_moves(chess.Board(fen), memory)`.
   - Checks exact set equality of White candidate UCI strings (`choices.keys() == expected.keys()`) and exact equality of the selecting rule code (`expected[move][1] == choices[move].rule`) for every candidate move (`0` mismatches).
4. **Black replies, terminal checkmates, and successor memory pairing (lines 133–171):**
   - For each shared White move `white` (`counts["black_pairs"] = 685,360`), verifies `picked.move in board.legal_moves`, pushes `picked.move`, and compares `python-chess` legal Black replies `actual.keys()` against the author's `expected_replies = set(replies) - {"-"}` (`0` mismatches).
   - **Terminal edges (`counts["terminal_pairs"] = 256`):** When `actual` is empty, verifies that the author's edge is `{"-": None}`, that `board.is_checkmate()` holds, and that our selector transitioned to `picked.next_state.mode == "terminal"`; and when `actual` is non-empty, verifies `picked.next_state.mode != "terminal"` (`0` mismatches).
   - **Non-terminal successor pairing (`counts["black_replies_compared"] = 2,114,200`, `counts["successor_pairs_compared"] = 2,114,200`):** For each legal Black reply `black`, pushes `actual[black]`, verifies that the resulting board matches the author's successor node `nodes[target][0]`, forms the paired successor `(target, picked.next_state)`, and enqueues it if not previously seen (`0` mismatches).
   - **Reproduction command:**
     ```bash
     python3 /work/paired-result/coordinator-paired.py --graph /work/author-graph.tsv --per-start /work/reviewer-measurement/per-start.tsv --runtime c2ae5cb5aed561e8 --output /tmp/comparison-check
     ```
     *(Adding `--every-record` writes all `299,216` White records and `685,360` Black records to `comparison-states.jsonl`.)*

### 3.2 Reconciliation of Memory Representations and State Counts (`195,172` vs. `288,744` vs. `299,216` vs. `415,180`)

A central structural insight of Stage 3 is how the two implementations represent method memory and why their reachable state counts differ while being 100% behaviourally equivalent:

| Representation / Harness | Reachable State Count | What Defines a State Key | Why the Count Differs |
| --- | --- | --- | --- |
| **Author's Rust graph** ([author-graph.tsv](file:///work/author-graph.tsv), `src/kqk/knight_follow.rs`) | **195,172** White states | `(king, queen, black, Phase)` where `Phase` $\in$ `{CornerMate, BuildCage, EstablishDistance, ContinueDistance, ReachFinalCage, Mate}` | `Play::new` **eagerly resolves** the starting phase on Move 1 (and `BuildCage` re-runs `starting_phase` on subsequent turns, while `A1/F1/F4` set `Phase::Mate` immediately when a target cage is formed). Consequently, a board position reached on Move 2+ in `EstablishDistance`, `ReachFinalCage`, or `Mate` shares the **exact same** state key as that board when started on Move 1. |
| **Reviewer Stage-2 harness** ([measure_harness.py](file:///work/measure_harness.py), [reviewer-measurement/summary.json](file:///work/reviewer-measurement/summary.json)) | **288,744** White states | `NodeKey = (wk_sq, q_sq, bk_sq, state.mode, state.target)` (omitting `state.last_rule`) | All `144,508` root starts begin with the lazy initial state `("phase", "0")`, which has in-degree 0 and never occurs on Move 2+. Post-Move-1 states use rule/phase continuations (`("rule", "1.1")`, `("post_1_2", "1.2")`, `("phase", "2")`, `("post_2_2", "2.2")`, `("rule", "2.1")`, `("phase", "3")`, `("rule", "3.1")`, `("rule", "4.1")`), yielding `144,508` root nodes + `144,236` post-root nodes = `288,744` nodes. |
| **Paired-state walker** ([coordinator-paired.py](file:///work/paired-result/coordinator-paired.py), [comparison-summary.json](file:///work/paired-result/comparison-summary.json)) | **299,216** White states (`independent_states_paired` and `white_pairs`) | `(fen, MethodState(mode, target, last_rule))` (retaining `last_rule`) | Retaining `MethodState.last_rule` (which `selector.py` records for explanation/labelling) distinguishes post-root states that have the same `(fen, mode, target)` but were entered from different predecessor rules (e.g., `continue_with(3.1)` reached from `3.2`, `3.3`, `3.4`, or `3.5`; `continue_with(4.1)` reached from `3.1`, `3.4`, or `4.1`; `proceed_to_phase(2)` reached from `1.1` vs. `1.2`), splitting `144,236` post-root nodes into `154,708` `(fen, MethodState)` pairs (`144,508 + 154,708 = 299,216`). Because each `(fen, MethodState)` maps deterministically to a single author `Phase`, each of the `299,216` independent states pairs with a unique author node (`white_pairs = 299,216`), covering all `195,172` author nodes (`author_states_covered = 195,172`). |
| **Coordinator Stage-2 strict measurement** ([measurement-run/summary.json](file:///work/measurement-run/summary.json)) | **415,180** total states | White-turn states + Black-turn / terminal states (`32` canonical terminal mates) | Counts both White-to-move and Black-to-move / terminal nodes in the bipartite game graph. |

### 3.3 Clarification of `multi_state_white_boards` and `multi_state_black_boards` in Stage 2 JSON
In [reviewer-measurement/summary.json](file:///work/reviewer-measurement/summary.json), the fields `"multi_state_white_boards": 0` and `"multi_state_black_boards": 0` record the number of raw White or Black boards that pass `UniversalSolver`'s **Stage-2 repetition screen** (boards appearing across $\ge 3$ distinct remaining-length values $L(u)$ or $L_{\text{black}}(tr)$, which is a necessary condition for a single acyclic path to visit the same board 3 times). They do **not** count all raw boards represented in multiple state nodes across the global graph. As shown by the coordinator's `acyclic_board_history.py` in [measurement-run/summary.json](file:///work/measurement-run/summary.json), `40,096` raw White boards and `10,288` raw Black boards appear in $\ge 3$ state nodes globally (due to the multiple memory representations such as `("phase", "0")`, `("phase", "3")`, `("rule", "3.1")`), and every single one of those groups has `maximum_chain_within_those_groups: 1` (no single game path ever visits the same White board or Black board even a second time).

---

## 4. Code-by-Code Comparison: Author's Rust Implementation vs. Frozen `selector.py`

We examined [src/kqk/knight_follow.rs](file:///work/author-source/src/kqk/knight_follow.rs), [src/kqk/geometry.rs](file:///work/author-source/src/kqk/geometry.rs), [src/kqk/position.rs](file:///work/author-source/src/kqk/position.rs), and [src/board.rs](file:///work/author-source/src/board.rs) against [instructions.md](file:///work/instructions.md) and [selector.py](file:///work/selector.py):

### 4.1 Phase & Continuation Encoding (`Phase` enum vs. `MethodState`)
| Method Situation in `instructions.md` | Author's `knight_follow::Phase` (`knight_follow.rs`) | Our `selector.MethodState` (`selector.py`) | Why Equivalent |
| --- | --- | --- | --- |
| Initial start (Phase 0 holds) | `Phase::CornerMate` (set in `Play::new`, line 97) | `MethodState("phase", "0")` $\to$ enters Phase 0 (`0.1`) | Both check if Black's king is in a corner, our king is adjacent to the mating square, and the queen can legally move there. |
| Initial start (Phase 0 false) or after `1.2` / `1.3` | `Phase::BuildCage` (re-evaluates `starting_phase(king, queen, black)` at the start of `Play::moves`, line 112) | `MethodState("phase", "0")` (when Phase 0 false), `MethodState("post_1_2", "1.2")`, or `MethodState("rule", "1.1")` | After `1.3`, the queen is in a corner so `cage(...)` is `None` (`starting_phase` stays in `BuildCage` = `continue with 1.1`). After `1.2`, if a valid quarter cage exists after Black's move, `starting_phase` transitions to `EstablishDistance`/`ReachFinalCage`/`Mate` (matching `"if there is a valid quarter cage, proceed to phase two. Otherwise, continue with 1.1"`). |
| After `1.1` (`"proceed to phase two"`) | `Phase::EstablishDistance` (lines 115–123 cascade to `Phase::Mate` if `final_squares` holds, or `Phase::ReachFinalCage` if `knight_distance` holds) | `MethodState("phase", "2")` (cascades via `phase_entry_holds` to Phase 3 or Phase 4 if Phase 2 entry is false) | Exact same cascading check of Phase 2 $\to$ Phase 3 $\to$ Phase 4 entry conditions after Black's reply. |
| After `2.2` (`"if the queen is at knight distance, proceed to phase three. Otherwise, continue with 2.1"`) | `Phase::ContinueDistance` (line 120 transitions to `Phase::ReachFinalCage` if `knight_distance(queen, black)` holds—and then line 126 cascades to `Phase::Mate` if `final_squares` holds!—otherwise stays in `establish_distance` at `2.1`) | `MethodState("post_2_2", "2.2")` (if `is_queen_at_knight_distance`, resolves `MethodState("phase", "3")` which cascades to Phase 4 if a target cage is present; otherwise resolves `("rule", "2.1")`) | **Crucial agreement:** Notice lines 118–128 of `knight_follow.rs`! When `2.2` creates a target cage (as in Finding A1, `2. Qd7`) and Black's forced reply `2... Kb8` puts the queen at knight distance, `Phase::ContinueDistance` with `knight_distance(queen, black)` transitions at line 121 to `Phase::ReachFinalCage`, which immediately enters the `if matches!(phase, Phase::ReachFinalCage | Phase::Mate) && let Some(squares) = final_squares(...)` block at line 126 and executes Phase 4 (`Rule::M1` = `4.1`)! |
| After `2.1` (`"proceed to phase three"`) or during Phase 3 (`3.2, 3.3, 3.4, 3.5` $\to$ `"continue with 3.1"`) | `Phase::ReachFinalCage` (or `Phase::Mate` if `A1/F1/F4` already satisfied `final_squares` after White's move, lines 159–163) | `MethodState("phase", "3")` (after `2.1`), `MethodState("rule", "3.1")`, or `MethodState("rule", "4.1")` | Because a target cage's presence is invariant under Black's legal replies, checking `final_squares` immediately after White's move in `A1/F1/F4` (lines 159–163) and checking it after Black's move at lines 126–127 produce the exact same transitions to `4.1`. |

### 4.2 Geometric Definitions: Valid Quarter Cage, Same-Corner Preservation, and Target Cage
1. **Valid quarter cage (`knight_follow::cage`, lines 335–338, and `geometry::Cage`, lines 15–52):**
   - `Cage::new(queen, black)` returns `None` if `queen` shares a file or rank with `black`; otherwise defines the rectangle from `queen` to the corner of Black's quadrant.
   - `knight_follow::cage` checks `!cage.contains(king) && !matches!(cage.size(), 4 | 6)`. Since width $\ge 2$ and height $\ge 2$, a rectangle size of `4` is $2 \times 2$ (queen diagonally next to the corner) and a rectangle size of `6` is $2 \times 3$ or $3 \times 2$ (queen a knight's move from the corner). This is algebraically identical to `selector.is_valid_quarter_cage`.
2. **Keeping the same quarter cage corner (`same_side`, lines 409–412):**
   - In `2.1`, `2.2`, and `3.4`, `cage_moves(..., allow_crossing: false, ...)` requires `same_side(queen, next_queen, black)`, i.e., that the signs of `(file(Q) - file(K_B))` and `(rank(Q) - rank(K_B))` remain unchanged. Since `cage(...)` also requires both differences to be non-zero, Black's king stays in the same quadrant of the queen, which preserves the exact same quarter cage corner.
3. **Target cage (`knight_follow::final_squares`, lines 373–382, and `geometry::final_squares`, lines 74–125):**
   - **Interesting representation difference (with zero behavioural difference):**
     - `instructions.md` (lines 68–69) and our `selector.is_target_cage` define a target cage by coordinate lookup in the lock-square table (`d7, b5` for `a8`, etc.): *"A valid quarter cage with our queen on a queen cage lock square of its quarter cage corner."*
     - In `geometry.rs` (lines 74–125), `geometry::final_squares(king, queen, black)` instead checks `valid_cage(king, queen, black)` and `corner_pair(king, queen, black)`—dynamically testing whether Black's king is confined to a 2-square prison consisting of a board corner and one orthogonally adjacent edge square (e.g., `{a8, b8}` or `{a8, a7}`) with no queen capture possible—and then returns `corner_finish_squares(corner, rank_of(corner) == rank_of(other))` (whose `cage_lock_square` is at offset `(3, 1)` or `(1, 3)` from the corner), with `knight_follow::final_squares` setting `support_mating_square` to offset `(2, 2)` (`c6, f6, c3, f3`).
     - **Why both definitions are 100% equivalent across all reachable positions and moves:** In a valid quarter cage `[a8, Q]` where White's king lies strictly outside `[a8, Q]`, Black's king is trapped strictly inside `{a8, b8}` (resp. `{a8, a7}`) if and only if the queen stands on `d7` (resp. `b5`), because `d7` is the unique square that simultaneously walls off rank 7 (`a7, b7, c7`) and attacks `c8` along its diagonal/file while keeping `[a8, d7]` a valid quarter cage!

---

## 5. Review and Qualification of First-Reading Claims Against `coordinator-first-reading-claims.txt`

In accordance with the Stage 3 instructions (*"The coordinator's checks of tentative first-reading examples are in `/work/paired-result/coordinator-first-reading-claims.txt`. Review these corrections against your frozen selector before describing the findings... Where a first-reading example or claim needs qualification, record it in the code-aware report and keep the original evidence frozen"*), we verified all three items in [coordinator-first-reading-claims.txt](file:///work/paired-result/coordinator-first-reading-claims.txt) against our frozen `selector.py` and the author's `knight_follow.rs`:

1. **Finding A1 (Direct `2.2` transition through Black's knight-distance reply to Phase 4) — Verified:**
   - *Coordinator check:* `"A1: direct 2.2 transition through Black's knight-distance reply to Phase 4 verified."`
   - *Verification:* From the legal starting position `1k6/8/8/1K6/4Q3/8/8/8 w - - 0 1`, `1. Qe6` (`1.1`) followed by Black's legal reply `1... Ka8` enters Phase 2 at `k7/8/4Q3/1K6/8/8/8/8 w - - 2 2` (where `2.1` has 0 moves because Black's king is in the corner `a8`). Rule `2.2` permits `2. Qd7` (creating target cage `[a8, d7]`), after which Black's forced legal reply `2... Kb8` places Black's king at knight distance from `Qd7`. Both `selector.py` and `knight_follow.rs` (via `Phase::ContinueDistance` $\to$ line 120 `Phase::ReachFinalCage` $\to$ line 126 `Phase::Mate` / `Rule::M1`) skip Phase 3 entirely and select `3. Kc6` (`4.1`).

2. **Finding A3 (Qualification of predecessor FEN for reaching `k7/3Q4/1K6/8/8/8/8/8 w - - 2 2` in Phase 4) — Predecessor Corrected:**
   - *Coordinator check:* `"A3: the draft predecessor is invalid. From Kb6/Qf7/Kb8 the legal 1.Qd7 Ka8 line produces the claimed position, and 4.1 requires Kc6 there."`
   - *Qualification of [reading.md](file:///work/reading.md) line 326:* In Finding A3 of our frozen [reading.md](file:///work/reading.md), we illustrated how the valid position `k7/3Q4/1K6/8/8/8/8/8 w - - 2 2` ($K_B = \text{a8}, Q = \text{d7}, K_W = \text{b6}$, where `Kb6` already guards `b7` so `Qb7#` is a 1-move checkmate, yet Phase 4 Rule `4.1` requires stepping `2. Kb6-c6` first) is reached on Move 2, but parenthetically cited `1k6/8/1K1Q4/8/8/8/8/8 w - - 0 1` ($K_B = \text{b8}, K_W = \text{b6}, Q = \text{d6}$) as the Move-1 predecessor. That parenthetical predecessor FEN is **invalid** (`board.is_valid() == False`) because a queen on `d6` already attacks `b8` along the `d6-c7-b8` diagonal on White's turn.
   - *Verified legal predecessor:* Replacing `Qd6` with `Qf7` gives the valid legal starting position **`1k6/5Q2/1K6/8/8/8/8/8 w - - 0 1`** ($K_B = \text{b8}, K_W = \text{b6}, Q = \text{f7}$, `board.is_valid() == True`). On Move 1, both `selector.py` and `knight_follow.rs` enter Phase 2 and select Rule `2.1` **`1. Qf7-d7`** (`f7d7`, unique candidate), and Black's unique legal reply **`1... Kb8-a8`** (`b8a8`) reaches `k7/3Q4/1K6/8/8/8/8/8 w - - 2 2` in Phase 4, where Rule `4.1` indeed requires **`2. Kb6-c6`** (`b6c6`) before `3. Qd7-b7#` (`4.2`).

3. **Wording Point 3 (Concrete in-domain witness where Rule `2.2` applies with the queen already on an adjacent rank or file) — Concrete Start Identified:**
   - *Coordinator check:* `"Rule 2.2 already on an adjacent line: 7k/8/8/8/8/8/8/K5Q1 w - - 0 1 same-line option(s) Qg5, Qg4, Qg3, Qg2"`
   - *Qualification of [reading.md](file:///work/reading.md) Section 5 (Wording Point 3):* In Wording Point 3 of [reading.md](file:///work/reading.md), we chose the destination-based reading of Rule `2.2` (*"Move the queen to a rank or file next to that of Black's king"* allows moving to any qualifying square on an adjacent rank or file even when the queen already stands on that rank or file) and noted its hypothetical effect if `2.2` were reached from an adjacent line. The legal starting position **`7k/8/8/8/8/8/8/K5Q1 w - - 0 1`** ($K_B = \text{h8}, K_W = \text{a1}, Q = \text{g1}$) provides a direct Move-1 in-domain witness: `[h8, g1]` is already a valid quarter cage with corner `h8`, `Qg1` is already on the `g`-file (adjacent to `Kh8`), and no legal queen move from `g1` can reach knight distance from `h8` while keeping a valid quarter cage (`g6` is a knight's move from the corner `h8`, and `f7` is unreachable from `g1`). Both `selector.py` and `knight_follow.rs` (`establish_distance`, lines 265–274) select Rule **`2.2`** and return the exact same 5 candidates: `['g1a7', 'g1g5', 'g1g4', 'g1g3', 'g1g2']` (four of which—`Qg5, Qg4, Qg3, Qg2`—move the queen along the `g`-file it already occupies).

---

## 6. Separation of Prose Ambiguity, Code Errors, Measurement Errors, and Representation Differences

1. **Prose observations vs. reachable-domain invariants:**
   - The prose instructions in [instructions.md](file:///work/instructions.md) omit `"keeping a valid quarter cage"` in Rule `3.1` (relying on the explanatory **Note** on line 170) and do not specify a tie-breaker between orthogonal rank and file steps in Rule `4.1`'s cage-avoidance fallback. Exhaustive Stage-2 measurement and Stage-3 paired comparison confirm that on the actual reachable domain from all `144,508` legal starts, `3.1` is only reached from squares (`d6`/`c5` for `a8` and their symmetries) where a unique lock square is reachable and automatically preserves the valid quarter cage, and `4.1`'s fallback only triggers from squares (`e8`/`a4` for `a8` and their symmetries) where a unique orthogonal step stays outside the target cage.
2. **Code errors in `selector.py` or `knight_follow.rs`:**
   - **None (`0`).** Neither the frozen independent selector `selector.py` nor the author's production controller `src/kqk/knight_follow.rs` required any repair, and they agree on every move, rule label, reply, and outcome across all `144,508` starts and `299,216` paired states.
3. **Draft prose witness & intermediate harness bugs (recorded and resolved without changing `selector.py`):**
   - In Stage 1 [reading.md](file:///work/reading.md): an early raw-`board.push` test fixture (`1. Qc6 Ka8`, already audited in Section 4.B.1 of `reading.md`) and the parenthetical Move-1 predecessor FEN in Finding A3 (`1k6/8/1K1Q4/8/8/8/8/8 w - - 0 1`, corrected above to `1k6/5Q2/1K6/8/8/8/8/8 w - - 0 1`) had Black's king in check.
   - In Stage 2 [measure_harness.py](file:///work/measure_harness.py): an intermediate unfrozen checkpoint of the measurement harness skipped storing `self.evals[key]` when `w_hist` was non-empty, causing a `KeyError` during sample witness reconstruction; this was repaired in the frozen two-stage `UniversalSolver` (`8e105815b6e572c3b081c0061964e520d8e35cca7cb4a41c234bb727adcdc33a`) prior to the full-domain run.
4. **Representation differences (all behaviourally equivalent):**
   - Eager 6-phase `Play { phase }` state in `knight_follow.rs` (`195,172` states) vs. lazy `(mode, target)` in `measure_harness.py` (`288,744` White states) vs. `(mode, target, last_rule)` in `selector.MethodState` (`299,216` paired states).
   - Rectangle area check `!matches!(cage.size(), 4 | 6)` in `knight_follow.rs` vs. corner offset check `(df, dr) not in {(1,1), (1,2), (2,1)}` in `selector.py`.
   - Quadrant sign-preservation check `same_side(old, new, black)` in `knight_follow.rs` vs. explicit corner-list intersection `any(is_valid_quarter_cage(b2, c) for c in current_corners)` in `selector.py`.
   - Dynamic 2-square confinement check `corner_pair(king, queen, black)` in `geometry::final_squares` vs. explicit lock-square table lookup `q_sq in LOCK_SQUARES[corner]` in `selector.is_target_cage`.
