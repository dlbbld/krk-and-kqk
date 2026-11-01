# Implementation Revision Report: Rule 1.1 King-Guard Diagnosis and Fix

**Review Profile:** Isolated Gemini 3.8 Flash HIGH Review  
**Date:** 2026-11-01  
**Status:** Implementation Revision Complete; Preparation Only; Full Run Not Started  

---

## 1. Executive Summary

An audit of the coordinator-executed measurement run (`/work/original-measurement/`) revealed that `harness_v4.py` evaluating the original frozen `selector.py` encountered **56 labelled `INSTRUCTION_GAP` failures** across the first 696 evaluated positions (640 successes, 56 failures). All 56 failures exhibited identical behavior: White played an unguarded rook move under Rule 1.1, Black immediately captured the White rook, and on the next turn `selector.py` raised `InstructionGapError("Phase 2 Entry", "White rook is missing from board")`.

Investigation confirms that this failure is an **ordinary implementation code error** in `selector.py`, directly contradicting both the literal text of `instructions.md` and our frozen `reading.md`. Specifically, line 356 of `selector.py` called `board.is_attacked_by(chess.WHITE, dest)` instead of verifying that the destination was guarded by the **White king**. In standard `python-chess`, the moving White rook attacks its own destination square along its rank/file before moving, causing `is_attacked_by(chess.WHITE, dest)` to evaluate to `True` for every legal rook move, entirely bypassing the king-guard filter.

`selector.py` remains frozen and read-only. A separately labelled revision, [`selector_revised.py`](file:///work/selector_revised.py), has been implemented, fixing this single line. With this fix:
- The concrete failure start (`8/8/8/8/8/8/R7/K2k4 w - - 0 1`) selects `a2b2` instead of `a2c2`, succeeds, and achieves checkmate in 45 White moves (89 plies).
- All 56 original failures are confirmed to stem from this exact physical condition (`ROOK_LOST` and `INSUFFICIENT_MATERIAL`).
- Generic harness and control updates in [`harness_revised.py`](file:///work/harness_revised.py) and [`controls_revised.py`](file:///work/controls_revised.py) classify these overlapping physical conditions without erasing the original selector labels.

---

## 2. Concrete First Failure Diagnosis

### 2.1 The Concrete Position
- **Start FEN:** `8/8/8/8/8/8/R7/K2k4 w - - 0 1`
- **Board Placement:** White King on `a1`, White Rook on `a2`, Black King on `d1`. White to move.
- **Clock:** Halfmove clock 0, fullmove 1.
- **Method State:** Phase 1 (Cage), direction `None`, next_rule `None`, proceed_to_phase `None`.

### 2.2 Selecting Rule & Exact Instruction Quotation
The active rule for this position was **Rule 1.1** ("Half cage now").

The exact literal quotation from [`instructions.md`](file:///work/instructions.md#L45-L53) is:
> *"1.1 Half cage now. If the rook can make a half cage by moving to a square that the black king does not attack or that our king guards, consider these moves: ..."*

Furthermore, our initial frozen reading in [`reading.md`](file:///work/reading.md#L94-L100) recorded:
> *"Safe square definition: 'moving to a square that the black king does not attack or that our king guards'. That is, the destination square either is not attacked by the black king, or is guarded by the white king."*

### 2.3 Why `selector.py` Chose `a2c2`
In `selector.py` (lines 351–362 of original frozen source):
```python
        dest = mv.to_square
        # Safe square: black king does not attack or white king guards
        is_attacked_by_black = board.is_attacked_by(chess.BLACK, dest)
        is_guarded_by_white = board.is_attacked_by(chess.WHITE, dest)
        if is_attacked_by_black and not is_guarded_by_white:
            continue
```

In python-chess (version 1.11.2):
1. `board.is_attacked_by(chess.WHITE, dest)` queries whether *any* White piece currently attacks square `dest`.
2. When the White rook is at `a2`, it has open line-of-sight along rank 2 to squares `b2`, `c2`, `d2`, `e2`, `f2`, `g2`, `h2`.
3. Therefore, for the candidate move `a2c2`, `board.is_attacked_by(chess.WHITE, chess.C2)` returned `True` because the **rook itself on `a2` attacked `c2`** prior to making the move!
4. The guard filter `if is_attacked_by_black and not is_guarded_by_white: continue` evaluated to:
   - `is_attacked_by_black = True` (Black king on `d1` attacks `c2`).
   - `is_guarded_by_white = True` (due to the rook on `a2` attacking `c2`).
   - `if True and not True:` -> `False`, so the loop did **not** skip the move.
5. Consequently, `a2c2` was retained as an apparently "guarded" half cage move on rank 2.
6. Under Rule 1.1 priority ordering:
   - Rank cages take precedence over file cages:
     > *"If moves exist for both cages, prioritize the rank cage if the rook started on the black king's file or on the edge of the board; prioritize the file cage if the rook started on the black king's rank; otherwise prioritize the cage along the dimension (rank vs file) where the distance between the black king and that cage's boundary is smaller..."*
   - Because the rook started on `a2` (the edge of the board, a-file), rank cage took precedence.
   - Thus `a2c2` was selected over `a2b2`.

### 2.4 The Consequence on Ply 2
1. White played `a2c2`.
2. Black king on `d1` played `d1c2`, legally capturing the unprotected White rook.
3. On ply 3 (White turn 2), the board was `8/8/8/8/8/8/2k5/K7 w - - 0 2`.
4. `selector.py` entered `select_candidates()`:
   ```python
   wr = board.pieces(chess.ROOK, chess.WHITE)
   if not wr:
       raise InstructionGapError("Phase 2 Entry", "White rook is missing from board")
   ```
5. `selector.py` raised `InstructionGapError`, which `harness_v4.py` caught and recorded as an `INSTRUCTION_GAP` failure.

### 2.5 Defect Classification
This issue is an **unambiguous code error in the implementation**, not a prose gap or specification ambiguity:
- The specification explicitly states: *"or that our king guards"*.
- The frozen reading correctly interpreted: *"guarded by the white king"*.
- The code incorrectly called `board.is_attacked_by(chess.WHITE, dest)`, conflating "attacked by any White piece" (including the moving piece itself) with "guarded by our king".
- All other rules in `selector.py` (Rules 1.2, 1.3, 1.4, 2.R1, 2.F1) check `not board.is_attacked_by(chess.BLACK, dest)` without any king-guard provision, so this defect was strictly isolated to Rule 1.1.

---

## 3. Analysis of All 56 Original Failures

All 56 failures recorded in `/work/original-measurement/measurement_progress.jsonl` were replayed against python-chess mechanics:
- **Total Failures:** 56 / 696 evaluated starts (8.05%).
- **Rule Involved:** In 100% of cases (56/56), the failure occurred under **Rule 1.1**.
- **Failure Mechanism:** In 100% of cases (56/56), White played an unguarded rook move to a square attacked by Black's king and not guarded by White's king, because the rook itself attacked the destination along its rank or file.
- **Black Response:** Black replied by capturing the rook on the very next ply (e.g., `a2c2 -> d1c2`, `e2c2 -> d1c2`, `f2c2 -> d1c2`, `h1e1 -> f2e1`, etc.).
- **Material State:** In 100% of cases (56/56), White possessed zero rooks after Black's reply (`board.pieces(chess.ROOK, chess.WHITE) == set()`), resulting in immediate insufficient material (`board.is_insufficient_material() == True`).

There were no other failure modes in the original run.

---

## 4. Physical Failure Condition Derivation

Under standard chess mechanics:
1. When White's only rook is captured in a KRK endgame, the game reaches King vs King.
2. In chess rules (FIDE / python-chess), King vs King is an immediate draw due to insufficient material (`board.is_insufficient_material()`).
3. In `selector.py`, because White had no rook, the method could not construct a cage or enter Phase 2, resulting in an `InstructionGapError`.

In `harness_revised.py`, we derive the physical chess condition separately while preserving the original instruction gap label:
- Failure reasons set: `{"INSTRUCTION_GAP", "ROOK_LOST", "INSUFFICIENT_MATERIAL"}`.
- Selected failure reason: `"ROOK_LOST"`.
- This ensures that:
  - The physical loss of the piece is explicitly identified and verified.
  - The method's internal instruction gap label is retained without erasure or reinterpretation.
  - Verification controls confirm both the physical state and the method exception.

---

## 5. Implementation of `selector_revised.py`

### 5.1 Source Code Diff
The following is the complete, minimal diff between [`selector.py`](file:///work/selector.py) and [`selector_revised.py`](file:///work/selector_revised.py):

```diff
--- /work/selector.py
+++ /work/selector_revised.py
@@ -1,5 +1,7 @@
-"""Independent literal implementation of KRK Half-Board candidate move selector.
+"""Independent literal implementation of KRK Half-Board candidate move selector (Revised).
 
+Separately labelled implementation revision addressing the rule 1.1 safe-square
+guard evaluation defect in selector.py.
 Based strictly on instructions.md and the frozen reading.md.
 Uses standard python-chess solely for legal chess mechanics and terminal detection.
 Does not invent fallbacks, filters, defaults, or engine solutions.
@@ -351,10 +353,11 @@
         if mv.from_square != r_sq:
             continue
         dest = mv.to_square
-        # Safe square: black king does not attack or white king guards
+        # Safe square per instructions 1.1: "that the black king does not attack or that our king guards"
+        wk = board.king(chess.WHITE)
         is_attacked_by_black = board.is_attacked_by(chess.BLACK, dest)
-        is_guarded_by_white = board.is_attacked_by(chess.WHITE, dest)
-        if is_attacked_by_black and not is_guarded_by_white:
+        is_guarded_by_white_king = (wk is not None and dest in board.attacks(wk))
+        if is_attacked_by_black and not is_guarded_by_white_king:
             continue
 
         board.push(mv)
```

### 5.2 Verification of the Fix
With `dest in board.attacks(wk)`:
1. On start FEN `8/8/8/8/8/8/R7/K2k4 w - - 0 1`:
   - `wk` is `a1`.
   - `board.attacks(wk)` includes: `a2`, `b1`, `b2`.
   - For `a2c2`: `c2` is attacked by Black (`d1`), but `c2 not in board.attacks(wk)`. The move is skipped!
   - For `a2b2`: `b2` is not attacked by Black (`d1`), and `b2 in board.attacks(wk)`. The move is valid!
2. Rule 1.1 selects `a2b2` (establishing a file cage on the b-file).
3. The measurement engine evaluates the revised start:
   - **Outcome:** `SUCCESS`
   - **Longest Line:** 45 White moves (89 plies)
   - **Witness Line:** `['a2b2', 'd1c1', 'b2b8', 'c1c2', 'a1a2', ...]`
   - **Terminal Position:** Legal checkmate delivered.
   - **Verification:** Replay confirms zero illegal moves, halfmove clock never exceeds 100, and mate is valid.

---

## 6. Summary of Deliverables

| File | Status | Description |
|---|---|---|
| [`selector.py`](file:///work/selector.py) | **Frozen & Read-Only** | Original independent implementation (SHA-256: `88e995a6...`) |
| [`selector_revised.py`](file:///work/selector_revised.py) | **Created** | Revised implementation with Rule 1.1 king-guard fix (SHA-256: `a97e9bee...`) |
| [`harness_revised.py`](file:///work/harness_revised.py) | **Created** | Harness importing `selector_revised` with physical failure classification |
| [`controls_revised.py`](file:///work/controls_revised.py) | **Created** | Suite of 24 unit controls verifying harness and physical failure classification |
| [`implementation-revision.md`](file:///work/implementation-revision.md) | **Created** | Full diagnosis and diff report (this document) |
| [`revised-plan.md`](file:///work/revised-plan.md) | **Created** | Updated independent measurement plan |
| [`revised-access.md`](file:///work/revised-access.md) | **Created** | Execution, environment, and cryptographic access record |
| [`revised-ready.json`](file:///work/revised-ready.json) | **Created** | Machine-readable handoff state with `full_run_started: false` |
