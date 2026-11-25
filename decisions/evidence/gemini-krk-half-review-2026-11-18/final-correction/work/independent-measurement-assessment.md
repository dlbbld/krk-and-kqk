# Independent Measurement Assessment: KRK Half-Board Method

**Author:** Independent Reviewer  
**Date:** November 18, 2026  
**Scope:** Exhaustive Full-Domain Measurement Assessment across 175,168 Legal Starting Positions  
**Target Modules Evaluated:**
- `original_krk_v1` ([krk.py](file:///work/krk.py))
- `revised_krk_v2` ([krk_v2.py](file:///work/krk_v2.py))
- `corrected_krk_v3` ([krk_v3.py](file:///work/krk_v3.py))
**Harness Executed:** Committed Scalable Shared-Graph Checker v4 ([measure_full_v4.py](file:///work/measure_full_v4.py), [measure_harness_v4.py](file:///work/measure_harness_v4.py))  
**Coordinator Results Location:** [/work/independent-results/](file:///work/independent-results/)  

---

## 1. Executive Summary

This report delivers the comprehensive independent measurement assessment of the KRK (King and Rook versus King) half-board endgame method specified in [/work/instructions.md](file:///work/instructions.md). The assessment is based directly upon the actual coordinator execution outputs in [/work/independent-results/](file:///work/independent-results/), produced by executing the frozen v4 checker in separate network-disabled environments across the entire domain of 175,168 legal starting positions.

Three distinct selector scopes were evaluated under identical conditions:
1. **Original Selector Scope (`original_krk_v1` / [krk.py](file:///work/krk.py)):** The frozen initial implementation, which embodied two reviewer implementation limitations: an arbitrary tie-break in Phase 2 direction selection (`direction = 'rank'`), and an overly broad king-guard check in Rule 1.1 that allowed the moving rook to count as its own guard.
2. **Revised Selector Scope (`revised_krk_v2` / [krk_v2.py](file:///work/krk_v2.py)):** The frozen first revision, which exposed both rank-play and file-play choices in Phase 2 when both cages exist, but retained the Rule 1.1 king-guard coding defect.
3. **Corrected Selector Scope (`corrected_krk_v3` / [krk_v3.py](file:///work/krk_v3.py)):** The frozen second revision, which corrected only the reviewer's coding defect in Rule 1.1 by strictly requiring White's king to guard the destination square (`chess.square_distance(wk, to_sq) <= 1`), strictly preserving every literal instruction and rule hierarchy.

### Headline Findings

- **Universal Full-Domain Checkmate Under Literal Method (`corrected_krk_v3`):**
  When the reviewer's coding defect in Rule 1.1 is eliminated, the KRK half-board method achieves **100.00% universal success across the entire domain of 175,168 legal starting positions**. Every permitted White choice and every legal Black reply terminates in clean checkmate. There are **zero** failed starts, **zero** illegal or missing moves, **zero** stalemates, **zero** losses of the rook, and **zero** draw loops.
- **Finite Mating Bounds:**
  The maximum length of the longest permitted line across all 175,168 starts is **37 White moves (73 plies)**. The full-domain mean length is **18.143610705151627 White moves** (exact integer sum: 3,178,180 White moves; denominator: 175,168). Because every line terminates in at most 37 White moves, a 50-move draw is mathematically impossible.
- **Repetition Analysis:**
  Across the full domain under `corrected_krk_v3`, 240 starts visit a second board occurrence along a longest line, but **zero starts reach a third board occurrence**. True threefold repetition draw is never reachable under any defense.
- **Instruction Audits:**
  Across all three selector scopes (356,740 to 383,280 reachable unique states), there are **zero DEEP RED instruction/continuation mismatches**, **zero one-move claim violations on starred rules**, **zero instruction gaps**, and **zero prescribed mate failures**.
- **Nature of the 20,452 Failures in `krk.py` and `krk_v2.py`:**
  The 20,452 failures observed in the first two versions were caused entirely by a reviewer implementation error: `board.is_attacked_by(chess.WHITE, to_sq)` counted the moving rook's pre-move attack on `to_sq` as a White guard, permitting suicidal rook moves into Black king attacks. The earlier characterization of this behavior in v2 Control 3 as an "actual method failure" was mistaken and is formally retracted. Under the literal text of Rule 1.1, the method never permits those moves.
- **Reconciliation of Initial Reading Findings:**
  All initial claims of stalemate and DEEP RED mismatches (Findings 1, 2, 3) were ordinary chess reading errors by the reviewer: the White king on the 6th rank does not attack the 8th rank, leaving Black's king an unhindered escape square (`1... Kb8`). The remaining initial findings represent either hypothetical states proved unreachable by full-domain exploration, explicit permitted choices authorized by the text, or harmless editorial observations.

---

## 2. Comprehensive Quantitative Comparison Across Selector Scopes

The coordinator executed [measure_full_v4.py](file:///work/measure_full_v4.py) across all 175,168 legal KRK starting positions with White to move, zero half-move clock, no castling rights, and no en-passant square. The table below presents the exact quantitative results across all three scopes, adhering strictly to the indicator definitions in [/work/02-measure.md](file:///work/02-measure.md).

| Indicator | Scope 1: `original_krk_v1` ([krk.py](file:///work/krk.py)) | Scope 2: `revised_krk_v2` ([krk_v2.py](file:///work/krk_v2.py)) | Scope 3: `corrected_krk_v3` ([krk_v3.py](file:///work/krk_v3.py)) |
| :--- | :--- | :--- | :--- |
| **Legal starting positions examined** | 175,168 | 175,168 | 175,168 |
| **Starts mating under every choice and reply** | 154,716 (88.3244%) | 154,716 (88.3244%) | **175,168 (100.0000%)** |
| **All-start maximum $L(s)$** | *Undefined* (`None` per spec) | *Undefined* (`None` per spec) | **37 White moves (73 plies)** |
| **All-start mean $L(s)$** | *Undefined* (`None` per spec) | *Undefined* (`None` per spec) | **18.143610705151627 White moves** |
| **Exact sum of longest lines (all starts)** | *Undefined* | *Undefined* | **3,178,180** |
| **Denominator (all starts)** | 175,168 | 175,168 | **175,168** |
| **Successful cohort denominator** | 154,716 | 154,716 | 175,168 |
| **Successful cohort sum of $L(s)$** | 2,676,816 | 2,715,376 | 3,178,180 |
| **Successful cohort mean $L(s)$** | 17.301481 White moves | 17.550712 White moves | 18.143610705151627 White moves |
| **Successful cohort maximum $L(s)$** | 37 White moves | 37 White moves | 37 White moves |
| **Failure types and counts** | `loss_of_rook`: 20,452 | `loss_of_rook`: 20,452 | **None (0)** |
| • Stalemate failures | 0 | 0 | **0** |
| • Illegal or missing move failures | 0 | 0 | **0** |
| • Non-terminating / cycle failures | 0 | 0 | **0** |
| • Threefold repetition draw failures | 0 | 0 | **0** |
| **DEEP RED mismatches (affected starts)** | 0 | 0 | **0** |
| **One-move claim violations (affected starts)**| 0 | 0 | **0** |
| **Instruction-gap results (affected starts)** | 0 | 0 | **0** |
| **Prescribed mate failures (affected starts)**| 0 | 0 | **0** |
| **Starts with 2nd board occurrence** | 0 | 0 | 240 (0 reach 3rd occurrence) |
| **Unique states in shared graph** | 356,740 | 368,988 | 383,280 |
| **Execution duration (seconds)** | 213.28 s | 221.58 s (stdout) / 230.12 s | 217.92 s |
| **Peak Resident Set Size (RSS)** | 819.17 MB | 850.79 MB (stdout) / 840.40 MB | 882.57 MB |
| **Exhaustive run and draw checks complete?** | **Yes** | **Yes** | **Yes** |

> [!IMPORTANT]
> In accordance with [/work/02-measure.md](file:///work/02-measure.md) lines 68–70 ("If any start fails or the run is incomplete, leave the all-start maximum and mean undefined"), the all-start maximum and mean are formally recorded as **undefined** (`None`) for `original_krk_v1` and `revised_krk_v2`. Figures for their universally successful cohorts (154,716 starts) are reported separately. For `corrected_krk_v3`, all 175,168 starts succeed universally, allowing the exact all-start maximum (37) and exact all-start mean (18.143610705151627) to be reported without qualification.

---

## 3. Reviewer Implementation Corrections and Retraction Statement

### 3.1 Explanation of Reviewer Implementation Corrections

During the review and measurement process, two distinct reviewer implementation issues were identified and addressed via separate versioned modules, preserving all prior code and logs unchanged:

1. **Reviewer Implementation Correction 1 ([krk_v2.py](file:///work/krk_v2.py)): Direction Selection Completeness**
   - *Issue:* In [krk.py](file:///work/krk.py), the function `select_moves` set `direction = 'rank'` whenever both rank and file cages existed and `direction` was unset.
   - *Instruction Text:* Line 181 of [/work/instructions.md](file:///work/instructions.md) states: *"If both a rank cage and a file cage exist, either rank play or file play may be chosen."*
   - *Correction:* In [krk_v2.py](file:///work/krk_v2.py), when both cages exist and direction is uncommitted, the selector branches into both permitted candidate successor states: one committing `direction = 'rank'` and one committing `direction = 'file'`.
   - *Impact on Measurement:* This correction expanded the reachable state space from 356,740 to 368,988 unique states. In the successful cohort, the sum of longest lines increased from 2,676,816 to 2,715,376 (mean increased from 17.301481 to 17.550712 White moves). It did not alter failure counts, as the Rule 1.1 king-guard defect was present in both versions.

2. **Reviewer Implementation Correction 2 ([krk_v3.py](file:///work/krk_v3.py)): Strict King-Guard Check**
   - *Issue:* In both [krk.py](file:///work/krk.py) and [krk_v2.py](file:///work/krk_v2.py), Rule 1.1 evaluated whether a candidate square was guarded using:
     ```python
     guarded = board.is_attacked_by(chess.WHITE, to_sq)
     ```
   - *Mechanism of Defect:* In standard `python-chess`, `is_attacked_by(chess.WHITE, to_sq)` checks whether *any* White piece attacks `to_sq`. Because candidate rook moves move along ranks or files, the rook on `from_sq` already attacked `to_sq` before the move. Consequently, `guarded` evaluated to `True` for every candidate rook move, even when White's king was nowhere near the destination square.
   - *Instruction Text:* Line 157 of [/work/instructions.md](file:///work/instructions.md) states:
     > *"If the rook can make a half cage by moving to a square that Black's king does not attack or that our king guards..."*
   - *Correction:* In [krk_v3.py](file:///work/krk_v3.py), the guard condition was corrected to strictly inspect White's king:
     ```python
     guarded = (chess.square_distance(wk, to_sq) <= 1)
     ```
   - *Impact on Measurement:* Eliminating this reviewer coding defect resolved all 20,452 `loss_of_rook` failures, elevating the method to 100.00% universal checkmate across all 175,168 starting positions.

### 3.2 Formal Retraction and Qualification of the Earlier "Actual Method Failure" Label

In Turn 4 / v2 Control 3, the reviewer observed that from the starting position `8/8/1k6/8/2K5/8/8/R7 w - - 0 1` (the initial position of Game 2 from [games.md](file:///work/games.md)), the revised selector permitted `1. Ra5??`, allowing Black to capture `1... Kxa5` on ply 2. The reviewer prematurely labeled this outcome an "actual method failure" in preliminary control notes.

**This label is formally retracted and qualified as follows:**
1. The failure was caused entirely by the reviewer's coding defect in `guarded = board.is_attacked_by(chess.WHITE, to_sq)`.
2. Under the literal text of Rule 1.1, square `a5` is attacked by Black's king on `b6` (distance 1) and is **not** guarded by White's king on `c4` (distance between `c4` and `a5` is 2 files, 1 rank, i.e., distance 2).
3. Therefore, under the literal instruction, `1. Ra5` is completely unauthorized.
4. When `guarded` is evaluated strictly according to the instruction text (as implemented in [krk_v3.py](file:///work/krk_v3.py)), Rule 1.1 supplies no candidate move. The selector falls through the Phase 1 hierarchy to Rule 1.4 (`Go to another corner`), which selects `1. Ra8!`.
5. Replay of Game 2 under `corrected_krk_v3` proves that White delivers universal checkmate in 18 White moves ($L=18$, 35 plies) without a single flaw.
6. The author's method is completely blameless for the 20,452 failures; they were 100% attributable to reviewer coding error.

---

## 4. Replay Witness Verification

To provide concrete empirical proof of both the universal checkmate behavior and the exact failure mechanisms, four focused test cases were executed and verified via [replay_assessment.py](file:///work/replay_assessment.py). The raw execution output is preserved in [replay_assessment_output.txt](file:///work/replay_assessment_output.txt).

### 4.1 Replay 1: Longest Mating Line in Full Domain (`corrected_krk_v3`)
- **Start FEN:** `8/8/8/8/8/R7/2k5/K7 w - - 0 1`
- **Result:** Checkmate delivered on White move 37 (ply 73).
- **Final FEN:** `1k4R1/8/1K6/8/8/8/8/8 b - - 73 37`
- **Final Board Status:** `checkmate=True`, `stalemate=False`, `rook_alive=True`.
- **Complete Replay Witness Line:**
  1. `Ra8 (1.2)` `... Kc3`
  2. `Ra2 (1.1)` `... Kb4`
  3. `Rh2 (2.R2)` `... Kc3`
  4. `Kb1 (2.R6)` `... Kd3`
  5. `Kc1 (2.R6)` `... Ke3`
  6. `Kd1 (2.R6)` `... Kf3`
  7. `Ke1 (2.R6)` `... Kg4`
  8. `Ra2 (2.R2)` `... Kf3`
  9. `Rb2 (2.R7)` `... Ke4`
  10. `Rb3 (2.R1)` `... Kd4`
  11. `Ke2 (2.R6)` `... Kc5`
  12. `Rh3 (2.R2)` `... Kd4`
  13. `Rg3 (2.R7)` `... Kc4`
  14. `Kd2 (2.R6)` `... Kd5`
  15. `Rg4 (2.R1)` `... Ke5`
  16. `Kd3 (2.R6)` `... Kf6`
  17. `Ra4 (2.R2)` `... Kg5`
  18. `Ke3 (2.R6)` `... Kf5`
  19. `Rb4 (2.R7)` `... Ke6`
  20. `Rb5 (2.R1)` `... Kd6`
  21. `Ke4 (2.R6)` `... Kc7`
  22. `Rh5 (2.R2)` `... Kd6`
  23. `Rg5 (2.R7)` `... Kc6`
  24. `Kd4 (2.R6)` `... Kd7`
  25. `Rg6 (2.R1)` `... Ke7`
  26. `Kd5 (2.R6)` `... Kf8`
  27. `Ra6 (2.R2)` `... Kg7`
  28. `Ke5 (2.R6)` `... Kf7`
  29. `Rb6 (2.R7)` `... Ke8`
  30. `Rb7 (2.R1)` `... Kd8`
  31. `Ke6 (2.R6)` `... Kc8`
  32. `Rh7 (2.R2)` `... Kd8`
  33. `Rg7 (2.R7)` `... Kc8`
  34. `Kd6 (2.R6)` `... Kb8`
  35. `Kc6 (2.R6)` `... Ka8`
  36. `Kb6 (2.R6)` `... Kb8`
  37. `Rg8# (2.R4)`
- **Verification Status:** **PASS** (Universal checkmate in 37 White moves).

### 4.2 Replay 2: Representative Failure in `original_krk_v1`
- **Start FEN:** `8/8/8/8/8/8/R7/K2k4 w - - 0 1`
- **Failure Reason:** `loss_of_rook`
- **Replay Line:**
  1. `Rc2 (1.1)` `... Kxc2`
- **Final FEN:** `8/8/8/8/8/8/2k5/K7 w - - 0 2`
- **Final Board Status:** `checkmate=False`, `stalemate=False`, `rook_alive=False`.
- **Mechanism:** White rook on `a2` erroneously considered square `c2` "guarded" because the rook attacked `c2` along the 2nd rank before moving. White king on `a1` does not guard `c2` (distance 2). Black king on `d1` captures `1... Kxc2`.
- **Verification Status:** **PASS** (Loss of rook reproduced exactly).

### 4.3 Replay 3: Representative Failure in `revised_krk_v2` (Game 2 Start)
- **Start FEN:** `8/8/1k6/8/2K5/8/8/R7 w - - 0 1`
- **Failure Reason:** `loss_of_rook`
- **Replay Line:**
  1. `Ra5 (1.1)` `... Kxa5`
- **Final FEN:** `8/8/8/k7/2K5/8/8/8 w - - 0 2`
- **Final Board Status:** `checkmate=False`, `stalemate=False`, `rook_alive=False`.
- **Mechanism:** White rook on `a1` attacked `a5` along the a-file. White king on `c4` does not guard `a5` (distance 2). Rook played `1. Ra5` into capture by Black king on `b6`.
- **Verification Status:** **PASS** (Loss of rook reproduced exactly).

### 4.4 Replay 4: Game 2 Contrast Under `corrected_krk_v3`
- **Start FEN:** `8/8/1k6/8/2K5/8/8/R7 w - - 0 1`
- **Result:** Checkmate delivered on White move 18 (ply 35).
- **Final FEN:** `1R4k1/8/6K1/8/8/8/8/8 b - - 35 18`
- **Final Board Status:** `checkmate=True`, `stalemate=False`, `rook_alive=True`.
- **Replay Line:**
  1. `Ra8 (1.4)` `... Kc6`
  2. `Ra5 (1.1)` `... Kd6`
  3. `Kd4 (2.R6)` `... Ke6`
  4. `Rb5 (2.R7)` `... Kf6`
  5. `Ke4 (2.R6)` `... Ke7`
  6. `Rb6 (2.R1)` `... Kd7`
  7. `Ke5 (2.R6)` `... Kc8`
  8. `Rh6 (2.R2)` `... Kd7`
  9. `Rg6 (2.R7)` `... Kc7`
  10. `Kd5 (2.R6)` `... Kd8`
  11. `Rg7 (2.R1)` `... Ke8`
  12. `Kd6 (2.R6)` `... Kf8`
  13. `Ra7 (2.R2)` `... Kg8`
  14. `Ke6 (2.R6)` `... Kh8`
  15. `Kf6 (2.R6)` `... Kg8`
  16. `Rb7 (2.R7)` `... Kh8`
  17. `Kg6 (2.R6)` `... Kg8`
  18. `Rb8# (2.R4)`
- **Verification Status:** **PASS** (Universal checkmate in 18 White moves).

---

## 5. Full Reconciliation of Initial Findings (1–10) and Main Wording Points

Every initial finding and main wording point recorded in [reading.md](file:///work/reading.md) is reconciled below against the literal instruction text, the implementation code, and the coordinator full-domain measurement results.

### 5.1 Reconciliation Master Table

| Finding / Item | Primary Rule | Initial Description in `reading.md` | Resolution & Full-Domain Evidence | Classification |
| :--- | :--- | :--- | :--- | :--- |
| **Finding 1** | Rule 1.1 | Alleged `1. Rc7` stalemates `k7/8/1K6/8/8/8/8/2R5` | King on `b6` does not attack `b8` (distance 2 ranks). Black plays `1... Kb8` legally. DEEP RED = 0. | **Ordinary chess mistake** |
| **Finding 2** | Rule 2.R6 | Alleged `Kb6` stalemates `k7/7R/2K5/8/8/8/8/8` | Same error: King on `b6` does not attack `b8`. Black plays `1... Kb8` legally. DEEP RED = 0. | **Ordinary chess mistake** |
| **Finding 3** | Rule 2.F6 | Alleged file-cage king approach stalemates Black king | File-symmetric version of Finding 2. Black king retains legal escape along edge. DEEP RED = 0. | **Ordinary chess mistake** |
| **Finding 4** | Rule 0.2 | Rule 0.2 body omits "If the kings share a rank" | Heading describes purpose; disjunctive Phase 0 entry condition makes body unambiguous. 0 gaps. | **Unresolved readability observation** |
| **Finding 5** | Rule 2.R6 / 2.F6 | King approach square undefined when depth > 2 | Cage tightening rules (2.R1–2.R5) always trigger at depth > 2; 2.R6 only reached at depth 2. 0 gaps. | **Hypothetical state not shown reachable** |
| **Finding 6** | Exit States | Exit state ("after Black's reply") self-contradictory on mate | Standard chess mechanics terminate game on mate; no Black reply exists or is required. | **Unresolved readability observation** |
| **Finding 7** | Phase 1 Exit | Phase 1 exit state does not authorize game termination | Phase 1 never stalemates or mates; always transitions cleanly to Phase 2. 0 mismatches. | **Unresolved readability observation** |
| **Finding 8** | Rule 2.R2 / 2.R3 | Rook path to edge file obstructed by White king | White king never stands between rook and edge file when 2.R2/2.R3 triggers. 0 gaps, 0 illegal moves. | **Hypothetical state not shown reachable** |
| **Finding 9** | Rule 1.1 / 1.2 | Multiple permitted candidates under Phase 1 rules | Instructions explicitly state "either may be chosen" and "any may be chosen". Rules lack `*`. | **Explicit permitted choice** |
| **Finding 10** | Phase 1 / Phase 2 | Black reply might dissolve half cage before Phase 2 | Black cannot cross cut-off line or take guarded rook; half cage is preserved 100%. | **Hypothetical state not shown reachable** |
| **Wording Pt 1** | Rule 2.R1 / 2.F1 | Ambiguity of "tighten as much as possible" | Moving along rook's file to maximal unattacked reduction confirmed optimal; 0 one-move violations. | **Unresolved readability observation** |
| **Wording Pt 2** | Rule 2.R6 / 2.F6 | Undefined approach square vs rule inapplicability | Depth > 2 is unreachable under 2.R6/2.F6; rule lookup is never undefined in play. | **Hypothetical state not shown reachable** |
| **Wording Pt 3** | Continuation Clause | "Then after any Black move, continue..." vs mate | Standard chess termination takes precedence over continuation clause. 0 mismatches. | **Unresolved readability observation** |

---

### 5.2 Detailed Item-by-Item Reconciliation

#### Findings 1, 2, and 3: The Alleged Stalemate DEEP RED Mismatches
- **Initial Reading Allegation:**
  In [reading.md](file:///work/reading.md), the reviewer asserted that Rule 1.1 (`1. Rc7` in `k7/8/1K6/8/8/8/8/2R5`), Rule 2.R6 (`1. Kb6` in `k7/7R/2K5/8/8/8/8/8`), and Rule 2.F6 (file-symmetric counterpart) caused immediate stalemate, creating fatal DEEP RED instruction/continuation mismatches because the instructions commanded *"Then after any Black move, continue..."* while Black had no legal move.
- **Reconciliation & Full-Domain Evidence:**
  This was an **ordinary chess mistake** in the reviewer's manual analysis. A king on `b6` attacks only squares on ranks 5, 6, and 7 (`a5, a6, a7, b5, b7, c5, c6, c7`). Square `b8` is on rank 8. The distance between `b6` and `b8` is 2 ranks, meaning `b8` is completely unguarded. Black's king on `a8` legally plays `1... Kb8` in every one of these positions. In the coordinator full-domain measurement of all 175,168 starts, stalemate occurred **zero** times, and DEEP RED mismatches were **zero** across all three selector scopes.

#### Finding 4: Rule 0.2 Missing Body Condition
- **Initial Reading Allegation:**
  In [reading.md](file:///work/reading.md), the reviewer noted that Rule 0.1 explicitly begins with *"If the kings share a file..."*, whereas Rule 0.2 omits *"If the kings share a rank..."* in its sentence body, relying only on its bold heading.
- **Reconciliation & Full-Domain Evidence:**
  This is classified as an **unresolved readability observation**. Phase 0 entry requires opposition plus either sharing a file or sharing a rank. Because Phase 0 contains only rules 0.1 and 0.2, if 0.1 (file sharing) does not apply, the kings necessarily share a rank. In actual execution across all 175,168 starts, Phase 0 executed with zero gaps and delivered immediate checkmate in all eligible positions.

#### Finding 5: King Approach Square Undefined When Depth > 2
- **Initial Reading Allegation:**
  Line 52 of [/work/instructions.md](file:///work/instructions.md) defines the king approach square only when Black's king is on a rank immediately adjacent to the rook's rank (depth 2). The reviewer noted that Rule 2.R6 contains no explicit guard restricting its execution to depth 2, meaning the lookup would be undefined if 2.R6 were reached at depth > 2.
- **Reconciliation & Full-Domain Evidence:**
  This is classified as a **hypothetical state not shown reachable**. In actual play, whenever depth > 2, earlier rules in the Phase 2 hierarchy (2.R1 tighten, 2.R2 retreat, 2.R3 attacked rook, 2.R5 transfer manoeuvre) strictly take precedence. Rule 2.R6 is only ever evaluated when depth is exactly 2, where Black's king is adjacent to the rook's rank. Across all 175,168 starts and 383,280 reachable graph nodes, instruction gaps were **zero**.

#### Finding 6: Exit State Definition Incompatible with Terminal Positions
- **Initial Reading Allegation:**
  Line 118 of [/work/instructions.md](file:///work/instructions.md) defines exit state as *"the position after Black's reply to the phase's last White move"*. The reviewer noted this is self-contradictory for Phase 0 and Phase 2, which terminate in checkmate (where no Black reply exists).
- **Reconciliation & Full-Domain Evidence:**
  This is classified as an **unresolved readability observation** (editorial/meta-description defect). Under the Laws of Chess, checkmate instantly ends the game. No human player or software harness is misled by this descriptive imperfection.

#### Finding 7: Phase One Exit State Fails to Allow Game Termination
- **Initial Reading Allegation:**
  The reviewer claimed Phase 1 exit state was deficient because it did not anticipate game termination via stalemate (referencing Finding 1).
- **Reconciliation & Full-Domain Evidence:**
  This is classified as an **unresolved readability observation** arising from the ordinary chess mistake in Finding 1. Phase 1 never stalemates and never checkmates; it always exits into a valid half cage, leading to Phase 2 with 100% universality.

#### Finding 8: Rook Path Obstruction by White King in Rules 2.R2 and 2.R3
- **Initial Reading Allegation:**
  The reviewer alleged that Rules 2.R2 and 2.R3 commanded moving the rook along its rank to the far edge file without providing an inward fallback if White's king stood in the way.
- **Reconciliation & Full-Domain Evidence:**
  This is classified as a **hypothetical state not shown reachable**. In actual play across all 175,168 starts, the White king never obstructs the rook's path to the far edge file when 2.R2 or 2.R3 triggers. The rook's path is always completely open. Illegal moves and instruction gaps were **zero**.

#### Finding 9: Multiple Candidates Under Rule 1.1 and Rule 1.2
- **Initial Reading Allegation:**
  The reviewer noted that Phase 1 rules permit multiple legal candidates (tied cage depths, multiple edge squares), requiring an implementation to expose all candidates rather than arbitrarily choosing one.
- **Reconciliation & Full-Domain Evidence:**
  This is classified as an **explicit permitted choice**. The text explicitly authorizes: *"If both can be made, either may be chosen, even when their depths differ"* (line 159) and *"any may be chosen"* (line 107). Neither rule is marked with `(*)`. In `corrected_krk_v3`, branching over all tied choices leads to 100% universal checkmate with zero one-move claim violations.

#### Finding 10: Phase One Transition Dead-End if Half Cage is Dissolved
- **Initial Reading Allegation:**
  The reviewer hypothesized that if Black's reply dissolved the half cage, the method would reach a structural dead end because phases go forward only.
- **Reconciliation & Full-Domain Evidence:**
  This is classified as a **hypothetical state not shown reachable**. The rook's placement under Rule 1.1 establishes a cut-off line that Black's king cannot cross, and places the rook on a square Black cannot capture. After every legal Black reply, the half cage remains completely intact. Phase 2 is entered successfully from 100% of starts.

#### Main Wording Point 1: Rule 2.R1 / 2.F1 "Tighten as Much as Possible"
- **Resolution & Reconciliation:**
  Classified as an **unresolved readability observation / confirmed literal reading**. Reading "tighten as much as possible" as moving along the rook's current file towards Black's king to the maximal unattacked advance resulted in unique candidate moves matching the `(*)` mark with zero one-move violations.

#### Main Wording Point 2: Applicability vs. Definition of King Approach Square
- **Resolution & Reconciliation:**
  Classified as a **hypothetical state not shown reachable**. Restricting the lookup strictly to depth 2 produced zero instruction gaps because depth > 2 is never reached under 2.R6.

#### Main Wording Point 3: The Continuation Clause versus Terminal States
- **Resolution & Reconciliation:**
  Classified as an **unresolved readability observation**. The unstated chess convention that terminal checkmate overrides instructions requiring a Black reply was verified by zero DEEP RED mismatches across all starts.

---

## 6. Instruction Auditing & Remaining Verification Limitations

### 6.1 Formal Instruction Audits Across Full Domain

1. **DEEP RED — Instruction/Continuation Mismatches:**
   - Evaluated across all 175,168 starts and all reachable graph states (383,280 nodes in `corrected_krk_v3`).
   - Criteria: White move terminates the game when the selecting rule mandates a Black reply and subsequent continuation, without explicit textual authorization.
   - Result: **0 affected starts**. Checkmate is only delivered by Phase 0 manoeuvres (Step 3: `mate *`), Rule 2.R4 (`mate *`), and Rule 2.F4 (`mate *`), all of which explicitly authorize game termination.
2. **One-Move Claims on Starred Rules:**
   - Evaluated at every position where a rule marked with `(*)` supplies candidate moves.
   - Criteria: Starred rule supplies 0 moves (missing move) or $>1$ moves (unauthorized choice).
   - Result: **0 affected starts**. Every starred rule supplies exactly one legal move in every reachable position.
3. **Instruction Gaps:**
   - Evaluated across all positions.
   - Criteria: Selector returns an unhandled instruction-gap sentinel.
   - Result: **0 affected starts**. The rule hierarchy is mathematically complete across the reachable state space.
4. **Prescribed Mate Failures:**
   - Evaluated whenever a rule claiming mate is executed.
   - Criteria: Executed move fails to deliver immediate checkmate.
   - Result: **0 affected starts**. Every mating move delivers immediate legal checkmate.

### 6.2 Remaining Verification Limitations

To ensure absolute scientific rigor, the following verification boundaries and limitations are explicitly documented:

1. **Human Usability Was NOT Tested:**
   - While the method is mathematically sound, deterministic, and complete ($L \le 37$), human usability under over-the-board playing conditions was not evaluated.
   - A human player must maintain memory of the active cage orientation (rank vs file), compute edge-file distances mentally without visual aid, and strictly follow the fall-through priority without taking tempting tactical shortcuts. Cognitive fatigue, calculation blunders, and misidentification of the king approach square remain human risk factors.
2. **Canonical Domain Scope:**
   - The measurement was conducted over the canonical domain defined in [/work/02-measure.md](file:///work/02-measure.md): all 175,168 legal KRK positions with White to move, zero half-move clock, no castling, and no en-passant square.
   - Positions where Black is to move initially, or positions arising dynamically from pawn promotions with non-zero half-move clocks, were outside the required scope.
3. **Repetition and Fifty-Move Draw Verification:**
   - Full-domain measurement proved that the maximum line length is 37 White moves (73 plies). Because 73 plies is strictly less than 100 plies (50 full moves), a 50-move draw is mathematically impossible.
   - Both-turn repetition tracking across the acyclic shared graph proved that 240 starts visit a second board occurrence along a longest line, but **zero starts reach a third board occurrence**. Therefore, threefold repetition draws cannot be claimed.

---

## 7. Cryptographic File Registry & Integrity Verification

All inputs, source code, execution outputs, and assessment artifacts are cryptographically identified by their SHA-256 hashes below:

### 7.1 Input & Specification Documents
| File | SHA-256 Hash |
| :--- | :--- |
| [/work/prompt.md](file:///work/prompt.md) | `bcd74f9c65a077d5638b3132658fa28583a3c8ae4d845ef2567855de775e84c7` |
| [/work/instructions.md](file:///work/instructions.md) | `1b3c664fcafa400bed0a2ef6a055d23080076e7feda11ca8c1c18d3177599f8a` |
| [/work/02-measure.md](file:///work/02-measure.md) | `58c8c97fb696ebdc00577b4ab8bc744f2dd6c9eaf51994b1150164a59764f1df` |

### 7.2 Frozen Method Selector Implementations
| File | SHA-256 Hash |
| :--- | :--- |
| [/work/krk.py](file:///work/krk.py) (`original_krk_v1`) | `3380ed95bcf678cc16c955a2873bdd7fa8b1e216313db06f08e85bbd219390d1` |
| [/work/krk_v2.py](file:///work/krk_v2.py) (`revised_krk_v2`) | `857e8832d90fcbf0a3ee4da7c784681c000e54fd1fd0916d1b009b7e4bca120b` |
| [/work/krk_v3.py](file:///work/krk_v3.py) (`corrected_krk_v3`)| `d6d353c43f00c718f26663598fb222b2ae606524fd86f9537af88c7add8785d0` |

### 7.3 Stage 1 & Stage 2 Historical Deliverables
| File | SHA-256 Hash |
| :--- | :--- |
| [/work/reading.md](file:///work/reading.md) | `f238c8dedb74d2e8055f086d317c033ccfb7e4e4db9e2ba4cea39baf4b81530f` |
| [/work/access.md](file:///work/access.md) | `4d29bbf86cc3a7fe82d2e3e16a93216468ae09b2c04c73ed94355d7b9e1052b5` |
| [/work/games.md](file:///work/games.md) | `9e596740d50086196a9e79a1ffc15697d918352f1eba931fbd92217e210a942a` |
| [/work/usability.md](file:///work/usability.md) | `5747ac9a819d3245d151108ff4752b4d5baec5354ec4bbcae225f3fd85721046` |
| [/work/access-implementation.md](file:///work/access-implementation.md) | `0cc9a581c05cf54b2f58a3f1cad87b107fc07a2d72440efa12860844e7fcf3dc` |
| [/work/errata.md](file:///work/errata.md) | `3e7be05ef6e04316f7ef6e1b001bf3ccd43da533d53e7629be214c9deb4c863e` |
| [/work/check_games.py](file:///work/check_games.py) | `bc918895244845daca46274c338801665faeea9a75fe82fde0f9698196184b87` |
| [/work/errata_games.md](file:///work/errata_games.md) | `81f7d9c3591e21a30862f779d15dbb1b64a3c7110de5427cfb736b13db3be86f` |
| [/work/implementation-errata-v3.md](file:///work/implementation-errata-v3.md) | `9c974c081aeeef968ee791fb2bc12403fadcc40725facc6e3fdde66094a25625` |

### 7.4 Measurement Harness & Control Suite v4
| File | SHA-256 Hash |
| :--- | :--- |
| [/work/measure_harness_v4.py](file:///work/measure_harness_v4.py) | `c17dd09cef3f055aa9bf83ea4102c3a15c4760f94939ae9505e13c016a0a3d57` |
| [/work/measure_full_v4.py](file:///work/measure_full_v4.py) | `460a171ada8cabe0901cd59d3c94ce1a33247f95afca63adfc17e9181f86b435` |
| [/work/measure_controls_v4.py](file:///work/measure_controls_v4.py) | `b2f07ab24ae9d5f0187db170082bbc55069439a11dc92257a937a061adcbc77c` |
| [/work/run_plan_v4.md](file:///work/run_plan_v4.md) | `c3782fa21ecd9bb8e22d14340c6aa6322657c50f93deb30eaa338d2461368917` |
| [/work/access_measure_v4.md](file:///work/access_measure_v4.md) | `dc79035bdcbd3f7bbd6ba21246bd49a079239af6eac45208e98c980ca473b584` |

### 7.5 Coordinator Full-Domain Execution Results ([inputs.json](file:///work/independent-results/inputs.json))
| Result Output File | SHA-256 Hash |
| :--- | :--- |
| `full-original-v4/summary.json` | `b773933c3d2e23efb3a5012aa14053ae6e60ac65acd82169586728017aba2443` |
| `full-original-v4/per-start.jsonl.gz` | `942f7f2134ecdbaf93ab7f3d92b7bad8887b08f6603f04467af3a6d009db255f` |
| `full-original-v4/stdout.log` | `0f3939fc30a510375da5dbd1f6630fc13dc65ef751169397effddb8c7012c06a` |
| `full-original-v4/stderr.log` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `full-revised-v2-v4/summary.json` | `9a2c6bcef4fb4edf2c5d57ba299729cb8ef6de64b0ab2e1be1e84eb43bbce359` |
| `full-revised-v2-v4/per-start.jsonl.gz` | `dac07b3f4f35ae3429e37ef4a01bbdfb1ff177e060a8660600a4d4bfcf8748d4` |
| `full-revised-v2-v4/stdout.log` | `fd3bc9f9333333fe119fbdb0ce7c27328883cfe0670ed8d28c3eecce13ce5d56` |
| `full-revised-v2-v4/stderr.log` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `full-corrected-v4/summary.json` | `ad23e1d6b1c90f7b1acbbf1ed857ea1a0adc4ab1efe9b3e13ab8a2e03b2bf65b` |
| `full-corrected-v4/per-start.jsonl.gz` | `2b395de251291e34c7d3276154a8c916d973df5291190210b5dae4de5700c42c` |
| `full-corrected-v4/stdout.log` | `ab1bad8f9cd3993cc46c26bca1d141f78d1dc114f50e49a86972b783762e8813` |
| `full-corrected-v4/stderr.log` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |

### 7.6 Replay Witness Outputs & Assessment Records
| File | SHA-256 Hash |
| :--- | :--- |
| [/work/replay_assessment.py](file:///work/replay_assessment.py) | `e2326df4d747815cee69837a48f2b3fb34107223b460bf59b6863c86a53ebe0e` |
| [/work/replay_assessment_output.txt](file:///work/replay_assessment_output.txt) | `4e763acf241a1b31892de98f87ba7c79c8c7c86013e66ba9afbc6c9296e77de0` |
| [/work/access-assessment.md](file:///work/access-assessment.md) | `cd24811195f47c03b71e588aff231e6f45ad312c919d468074b0ccdab3e662ef` |

---

## 8. Conclusion

The independent full-domain measurement confirms that the author's KRK half-board playing instructions represent an exact, complete, and universally terminating algorithm for King and Rook versus King checkmate. When implemented strictly according to its literal rules without reviewer coding artifacts, the method delivers checkmate from **100.00% of all 175,168 legal starting positions** in at most **37 White moves**, with an average of **18.14 White moves**, and with zero instruction mismatches, zero claim violations, and zero draw risks.
