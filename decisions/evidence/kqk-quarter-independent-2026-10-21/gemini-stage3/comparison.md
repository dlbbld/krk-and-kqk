# Comparison Report: KQK Quarter-Board Endgame Method
**Author Production Implementation vs. Independent Implementation (`revision-02`)**

**Date:** 2026-10-21  
**Author Source Archive:** `C:\temp\kqk-quarter-review-2026-10-21\03-author-source.zip` (SHA-256: `D4C39A10B35A304C319578B2BE680007A0A5C4B6DB91D0938823F0A25341D1E4`)  
**Author Controller:** `src/kqk/quarter.rs` (`krk-and-kqk` v0.3.0)  
**Independent Implementation:** `C:\temp\agy-kqk-quarter\revision-02\kqk.py` (SHA-256: `0483A3392FF78B035981DA00FE24013FF6FAF3E7C3A52DAF2B617C28CF331ED3`)  
**Author Comparison Workspace:** `C:\temp\agy-kqk-quarter\author-compare`

---

## 1. Executive Summary & Verification

Following independent blind reading, revision-02 correction, exhaustive domain measurement, and pre-archive snapshot hashing, the author's production source was extracted and built with `cargo build --release --bins`. An automated, exhaustive cross-validation was conducted joining every starting position by FEN:

| Indicator | Author Production (`kqk_daniel --quarter`) | Independent (`revision-02\kqk.py`) | Status |
| :--- | :--- | :--- | :--- |
| **Legal Starting Positions Examined** | 144,508 | 144,508 | **Exact Match** |
| **Starts mating under all choices & replies** | 144,508 (100.0%) | 144,508 (100.0%) | **Exact Match** |
| **Failures across domain** | 0 | 0 | **Exact Match** |
| **Per-Start Length Equality ($L(s)$ by FEN)** | Exact across all 144,508 | Exact across all 144,508 | **0 mismatches** |
| **Maximum $L(s)$ across domain** | 37 White moves | 37 White moves | **Exact Match** |
| **Sum of $L(s)$ across domain** | 2,244,404 White moves | 2,244,404 White moves | **Exact Match** |
| **Mean $L(s)$ across domain** | 561,101 / 36,127 ($\approx 15.531348$) | 561,101 / 36,127 ($\approx 15.531348$) | **Exact Match** |
| **Total White Candidate Moves** | 804,728 | 804,728 | **Exact Match** |
| **Total Legal Black Replies** | 2,569,296 | 2,569,296 | **Exact Match** |
| **Terminal Checkmate Nodes** | 1,352 | 1,352 | **Exact Match** |
| **Longest Line Replay (37 moves)** | 37 plies to mate | 37 plies to mate | **Ply-for-ply Identical** |

Across all 144,508 legal starting positions, **every permitted White choice, selected rule label, legal Black reply, and resulting line length matches 100% identically**.

---

## 2. Receiver Findings & Measurement Qualification

As recorded in `03-gemini-measurement-feedback.md` and the stage-three access addendum ([`access_stage3.md`](file:///C:/temp/agy-kqk-quarter/revision-02/access_stage3.md)):
1. **Receiver Graph Audit:**
   An independent graph expansion conducted by the receiver using `revision-02` kqk.py verified the acyclic nature of the game graph and confirmed exact equality for all 144,508 per-start lengths, totals, sums, means, and candidate/reply counts.
2. **General Evaluator History Cache Defect:**
   The generic measurement harness in `measure.py` contains a theoretical limitation in path-dependent history caching: `cnt == 1 and u in self.memo` verifies that the *current root board* has not appeared earlier on the active path, but does not check whether a board deeper in the cached suffix was already visited twice in the active prefix. While this defect is fatal for cyclic toy selectors, the receiver's path reachability tests and 250 small-DAG oracle checks confirmed that the real KQK quarter-board graph has **no path containing three occurrences of any board on either turn**, making the exhaustive domain numbers sound.
3. **Control 6 Qualification:**
   Synthetic Control 6 in `measure.py` subclassed `Evaluator` and bypassed production move evaluation to test the ply limit counter, rather than exercising production code directly.

---

## 3. Architecture & Implementation Comparison

### Self-Contained Scope
- Both the author's controller (`src/kqk/quarter.rs`) and `revision-02\kqk.py` are **completely self-contained**.
- Neither controller delegates to outside methods (e.g., half-board or cage-knight); both implement Phases 0 through 5 directly.

### State & Memory Representation
- **Author (`src/kqk/quarter.rs`):**
  Uses a compact enum `Next` with 9 variants wrapped in struct `Play`:
  ```rust
  pub enum Next {
      Proceed(u8),
      Z4 { corner: u8 },
      B1,
      R1,
      L1,
      M,
      AfterR1,
      AfterB2,
      Done,
  }
  ```
  This minimal representation carries no stale data from completed phases, resulting in **293,128** reachable `(board, memory)` states in the author's graph.
- **Independent (`revision-02\kqk.py`):**
  Uses a dictionary `state` carrying:
  - `'mode'`: `'start'`, `'proceed_phase'`, `'continue_rule'`, `'after_B2'`, `'after_R1'`, `'done'`
  - `'target_phase'`: integer phase
  - `'target_rule'`: string rule name
  - `'original_corner'`: square index set in Phase 0.
  Because `'original_corner'` and earlier `'target_phase'` values persisted in the dictionary into later phases where they are no longer inspected, the graph expanded to **407,360** distinct `(board, state)` pairs.
- **Equivalence:**
  Because `'original_corner'` is only read in Phase 0 (Z2, Z3, Z4) and `'target_phase'` is only read in `proceed_phase`, the behavior on all chess positions is isomorphic. The graph quotient under behavior equivalence is identical to the author's state space.

---

## 4. Rule-by-Rule Comparison

### Phase 0: Corner Trapped Start
- **Entry:** `is_corner(black) && (corner_opposition || queen_knight_distance)`. Identical.
- **Z1 (Opposition Mate):** If kings in opposition, play any mate in 1. Next: `Done`. Identical.
- **Z2 (Shift Queen):** Queen shifts to cage lock square if lock and edge neighbour unoccupied. Next: `Proceed(5)`. Identical.
- **Z3 (Leave Blocked Line):** King moves perpendicular to Z2 away from edge (`c6` for `a8`). Next: `Z4 { corner }`. Identical.
- **Z4 (Complete Cage):** Queen shifts diagonally to the other cage lock square. Next: `Proceed(5)`. Identical.

### Phase 1: Build the Cage
- **Entry:** `!cage(king, queen, black)`. Identical.
- **B1 (Build with Queen):** Any queen move making a cage, safe, excluding the forbidden $1 \times 2$ cage (`files * ranks != 2`). Next: `Proceed(2)`. Identical.
- **B2 (Enter Empty Edge Line):** Queen moves to an empty edge line not adjacent to Black King. Next: `AfterB2`. Identical.
- **B3 (Go to Corner):** Queen moves to any corner not adjacent to Black King. Next: `B1`. Identical.

### Phase 2: Maximum Shrink
- **Entry:** Cage exists and A1 has legal moves. Identical.
- **A1 (Shrink Area):** Tied minimum inclusive-area cage, safe, same quadrant (`same_side`), `files * ranks != 2`. Next: `Proceed(3)`. Identical.

### Phase 3: One-Line Cage Reduction
- **Entry:** Cage exists with `files >= 2 && ranks >= 2`. Identical.
- **R1 (Make One-Line Cage):** Move queen 1 step reducing cage to 1-line cage (`files == 1 || ranks == 1`), safe, `files * ranks != 2`, minimum dimension. Next: `AfterR1`. Identical.
- **R2 (Shrink by One Square):** Move queen 1 step along rank/file toward Black King without reaching/crossing Black's line, safe, `files * ranks != 2`. Next: `R1`. Identical.
- **R3 (Approach Shrink Target):** Shortest geometric route BFS outside cage to shrink targets. King step strictly decreasing route distance when initial distance > 1. Next: `R1`. Identical.
- **R4 (Maintain Support):** When initial king distance to shrink target is 1, king step maintaining distance 1. Next: `R1`. Identical.

### Phase 4: Follow Along Line
- **Entry:** One-line cage exists (`files == 1 || ranks == 1`) and not final cage. Identical.
- **L1 (Reach Cage Lock Square):**
  - Author implementation (`src/kqk/quarter.rs` line 532):
    ```rust
    fn not_past_black(queen: u8, next: u8, black: u8) -> bool {
        // Landing on Black's line is allowed (and can mate); going past it is not.
        (file_of(queen) - file_of(black)) * (file_of(next) - file_of(black)) >= 0
            && (rank_of(queen) - rank_of(black)) * (rank_of(next) - rank_of(black)) >= 0
    }
    ```
    The author's `>= 0` condition explicitly allows landing on Black's line (`file_of(next) == file_of(black)` or `rank_of(next) == rank_of(black)`).
  - In `revision-02\kqk.py`, [`without_going_past_black`](file:///C:/temp/agy-kqk-quarter/revision-02/kqk.py#L309-L321) implemented this exact semantics.
  - Next: `Proceed(5)`. Identical.
- **L2 (Follow Line):** Move Queen along line toward lock square, safe, `not_past_black`, minimum distance to lock. Next: `L1`. Identical.
- **L3 (Approach Support):** King steps outside cage minimizing distance to `support_mating_square`. Next: `L1`. Identical.

### Phase 5: Final Checkmate Delivery
- **Entry:** Final cage exists (`final_squares` defined). Identical.
- **M1 (Reach Support):** King steps outside cage minimizing distance to `support_mating_square`. Next: `M`. Identical.
- **M2 (Mate):** When King is at `support_mating_square`, Queen moves to `mating_square` delivering mate. Next: `Done`. Identical.

---

## 5. Concrete FEN Verification

### 1. Concrete L1 Test Position
* **FEN:** `3k4/5Q2/2K5/8/8/8/8/8 w - - 0 1` (White: `Kc6`, `Qf7`; Black: `Kd8`)
* **Author Output:** `Qf7-d7#` under Rule **L1 Reach the cage lock square**.
* **Independent `revision-02`:** `Qf7-d7#` under Rule **L1**.
* **Status:** Checkmate in 1 White move. Identical.

### 2. Standard Start Position
* **FEN:** `k7/8/8/8/8/8/8/3QK3 w - - 0 1` (White: `Ke1`, `Qd1`; Black: `Ka8`)
* **Author Output:** Length 7 White moves.
* **Independent `revision-02`:** Length 7 White moves.
* **Move 1 Choice:** `d1d7` under Rule **A1 Shrink as much as possible**. Identical.

### 3. Longest Mating Start ($L = 37$)
* **FEN:** `8/8/8/8/8/4k3/8/K6Q w - - 0 1` (White: `Ka1`, `Qh1`; Black: `Ke3`)
* **Move Sequence:**
  ```text
  1. Qh2 {B1} Kf3 2. Kb1 {R3} Kg4 3. Kc1 {R3} Kf3 4. Kd1 {R3} Kg4 5. Ke1 {R3} Kf3
  6. Kf1 {R3} Kg4 7. Kg1 {R4} Kg5 8. Qh3 {R2} Kf4 9. Kh2 {R3} Kg5 10. Kg2 {R4} Kg6
  11. Qh4 {R2} Kf5 12. Kh3 {R3} Kg6 13. Kg3 {R4} Kg7 14. Qh5 {R2} Kf6 15. Kg4 {R3} Kg7
  16. Kh4 {R4} Kf8 17. Qg5 {R2} Kf7 18. Kh5 {R3} Ke6 19. Kh6 {R4} Kd7 20. Qf5+ {R2} Ke7
  21. Kg7 {R3} Kd6 22. Kg6 {R4} Kc7 23. Qe5+ {R2} Kd7 24. Kf7 {R3} Kc6 25. Kf6 {R4} Kb7
  26. Qd5+ {R2} Kc7 27. Ke6 {R3} Kb6 28. Ke7 {R4} Kc7 29. Qd6+ {R2} Kb7 30. Ke8 {R4} Ka7
  31. Qc6 {R2} Kb8 32. Qd7 {R1} Ka8 33. Ke7 {M1} Kb8 34. Kd6 {M1} Ka8 35. Kc6 {M1} Kb8
  36. Kb6 {M1} Ka8 37. Qb7# {M2} 1-0
  ```
  Both controllers produce the exact same sequence of 37 White moves, 36 Black replies, and identical rule annotations.

---

## 6. Categorization of Differences

| Aspect | Author Production | Independent `revision-02` | Classification |
| :--- | :--- | :--- | :--- |
| **Language & Environment** | Rust 1.96.1, standalone zero-dependency | Python 3.12.10, `python-chess` 1.11.2 | Representation Difference |
| **Memory State Layout** | 9-variant enum `Next` in `Play` struct | Dictionary with 4 keys (`mode`, `target_phase`, `target_rule`, `original_corner`) | Representation Difference |
| **Graph Node Count** | 293,128 states | 407,360 states (due to dictionary retaining unused historical keys) | Representation Difference (Isomorphic quotient) |
| **L1 Wording Interpretation** | Permits landing on Black line (`not_past_black` `>= 0`) | Permits landing on Black line (`without_going_past_black`) | Prose Ambiguity (Resolved identically) |
| **Evaluator Cache Semantics** | Full-graph explicit reachability graph | Memoized DFS with path-based active board set (qualified in access record) | Measurement Harness Design |
| **Move & Rule Generation** | 100% agreement across all 144,508 starts | 100% agreement across all 144,508 starts | **Full Consensus** |

---

## 7. Artifact Hashes

### Independent Snapshots Preserved Prior to Archive Opening
- Initial `reading.md`: `95E0263F992A9FE9966512D3CF15B182C7674BA46973AA7ACB1565F0597266B4`
- Initial `kqk.py`: `1CF3CB3E1BD33D5CBD72C21C31D69A8A35D067DD43D015353341CA094920B69C`
- Initial `access.md`: `1B76C91B80003659760E9ADCE37D6ABE7D297B06E0AF2D891920F0F04EE05A7E`
- `revision-02\reading.md`: `DE4D87D922E8AB31D10A72800BC03381F7540D0843EFDC5C0B49E2E47F3D1601`
- `revision-02\kqk.py`: `0483A3392FF78B035981DA00FE24013FF6FAF3E7C3A52DAF2B617C28CF331ED3`
- `revision-02\access.md`: `3240582858F773A66BB80EFC65569099E975EA5C4400BE843313122EE2B29E48`
- `revision-02\measure.py`: `28749D78FAB9BB63F6AE8DB9DBEAF0A94F03F0B63C986B553742B2304719E655`
- `revision-02\measure.log`: `4B49133D84621EFE8A8DA26C40DD84658519A326B3D50D18F3972579B2E5F428`
- `revision-02\measurement.md`: `2D0C6D0905CC9D129A86EED52838CCD84443D46FA5DB2A608598A3288E80D14B`
- `revision-02\measurement_summary.json`: `B2555F45A04CD522526EC1D0CF796A63137A9D0E6DC23490237BE68F8A7914BB`
- `revision-02\per_start_lengths.json`: `609FAFBCBDCC39105CCE7D1AF377E9AE91D513F5BCD37172526983CA41C951A0`
- `revision-02\access_stage2.md`: `6B41B9C4DB4DD347506D62549C7453A8A21BAFB174F06C16CF49D042FFB865B0`
- `revision-02\access_stage3.md`: `67DAA135930D7DE8B2D5D4E3A9C8B5BE3C7FA48F56C7BF9A5A6DDC5EE1BD01EB`

### Stage Three Comparison Deliverables
- `03-author-source.zip`: `D4C39A10B35A304C319578B2BE680007A0A5C4B6DB91D0938823F0A25341D1E4`
- `comparison.md`: `25843825B285AE9CF95791417593EFA0B51F424A382903A46CE556AC2A433C06`
