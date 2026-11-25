# Execution Plan and Standalone Controls: KQK Knight Follow

## 1. Source Code Architecture and Files
The review and measurement suite consists of three modular, self-contained Python files in `/work`:

1. [`kqk_knight_follow.py`](file:///work/kqk_knight_follow.py)
   - Independent implementation of all method definitions and playing instructions from `/work/method.md`.
   - Uses `python-chess` 1.11.2 solely for move generation, piece placement, and checkmate/stalemate detection (no engine, no endgame tablebases).
   - Generates all permitted White moves for each active turn and remembered state, retaining ties, respecting one-move rules (*), and maintaining exact state transitions.
   - Returns labelled instruction-gap results (`GAP_...`) if any position leaves play undetermined.

2. [`verify_controls.py`](file:///work/verify_controls.py)
   - Standalone verification program containing positive and negative test controls.
   - Validates generic mechanisms: threefold repetition detection on both White and Black turns across remembered states, zero-clock fifty-move limit enforcement, failed choices propagation, cache-order invariance, cached vs. uncached agreement, boundary cases (cage wall exclusions, target cage priority), and replay of all 10 companion PGN games.

3. [`measure.py`](file:///work/measure.py)
   - Exhaustive measurement program designed to enumerate all 144,508 legal starting positions, explore all permitted White moves and legal Black replies, enforce actual-history draw constraints, and export `per-start.tsv`, `reached.tsv`, and `measurement.md`.
   - Supports bounded smoke checks (`--smoke N`) and full execution mode.

---

## 2. Standalone Verification Controls

To execute the verification controls independently, run:
```bash
python3 /work/verify_controls.py
```

### Summary of Controls Implemented and Verified:
- **Control 1: Companion Games Replay**
  Replays all 10 annotated PGN games from `companion/games/`. Verifies 100% agreement on every White move, rule label, legal Black reply, and checkmate conclusion.
- **Control 2: Threefold Repetition on White's Turn**
  - *Negative control:* Synthetic cyclic history with 3 occurrences of a board on White's turn triggers `THREEFOLD_REPETITION_WHITE` failure and generates an exact witness prefix.
  - *Positive control:* Game history with 2 occurrences of a board succeeds and mates cleanly without false positive draw triggering.
- **Control 3: Fifty-Move Limit (Zero-Clock Exceeded)**
  - *Negative control:* White move 51 on zero-clock triggers `FIFTY_MOVE_LIMIT_EXCEEDED` failure and witness.
  - *Positive control:* Lines mating at or before move 50 succeed.
- **Control 4: Threefold Repetition on Black's Turn**
  - *Negative control:* Black board occurring 3 times across different White moves triggers `THREEFOLD_REPETITION_BLACK`.
- **Control 5: Boundary Cases and Priority Rules**
  - Verifies Phase 2 shrink priority over target cage when mate is available (`k7/3Q4/1K6/8/8/8/8/8` plays `2.1 Qb7#`).
  - Verifies Rule 3.6 wall exclusion (`8/8/8/4k3/6Q1/2K5/8/8` excludes `Kb4` and `Kc4` on 4th-rank wall while permitting `Kb2`, `Kb3`, `Kc2`, `Kd2`, `Kd3`).
- **Control 6: Cache-Order Invariance and Agreement**
  - Verifies exact agreement between cached and uncached traversals for path length $L(s)$ and reached boards.
- **Control 7: Full State Graph Verification on All Companion Starts**
  - Verifies that all companion starting positions succeed under every permitted choice and legal reply, with `Longest Defence` yielding exactly $L = 32$.

---

## 3. Resource and Performance Estimate

- **Total Legal Starting Positions:** Exactly **144,508** positions.
- **State Space Complexity:** The state graph of KQK has fewer than 150,000 legal board positions, each visited under a small set of forward remembered states.
- **Throughput:** In smoke benchmarks, the search engine processes ~180–300 starting positions per second on a single core.
- **Estimated Runtime:** ~8 to 15 minutes for complete exhaustive measurement across all 144,508 starting positions.
- **Memory Footprint:** Peak memory usage is estimated at 250 MB to 450 MB RAM for the memoized DAG state cache and global reached board dictionary.

---

## 4. Bounded Full-Run Command

Following coordinator Git freeze, the exhaustive measurement run is executed via:
```bash
python3 /work/measure.py
```
*(Bounded smoke check for testing pipeline before full run: `python3 /work/measure.py --smoke 100`)*.

---

## 5. Operational Checkpoint Status

- [x] `access.md` saved (environment, model, provider, files read, zero-memory confirmation).
- [x] `reading.md` saved (detailed independent reading and mathematical specification).
- [x] `kqk_knight_follow.py` implemented.
- [x] `verify_controls.py` implemented and verified (all controls passing).
- [x] `text-gaps.md` saved (Task 4 findings).
- [x] `companion-review.md` saved (Task 3 findings).
- [x] `run-plan.md` saved (source inventory, controls, resource estimates, run command).
- [x] **STOPPED BEFORE EXHAUSTIVE ENUMERATION:** Exhaustive run is paused at this checkpoint so coordinator can freeze exact source code in Git. Full measurement and result tables will follow in this session after Git freeze.
