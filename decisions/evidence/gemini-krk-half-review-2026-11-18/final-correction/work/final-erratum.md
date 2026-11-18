# Final Erratum and Addendum: KRK Half-Board Method Review

**Candidate Commit:** `8cd7d8c8a512ec7efbe200151825634d2599ccd5`  
**Runtime Source Identity:** `f22ca3c8c77ccf8d`  
**Date:** 2026-11-18  
**Context:** Coordinator-Requested Erratum and Factual Correction (Stage Three Code-Aware Review)  

This document serves as an explicit erratum superseding specific incorrect passages, definitions, and examples in [/work/comparison.md](file:///work/comparison.md) and [/work/final-review.md](file:///work/final-review.md). All earlier reports, independent selectors ([krk.py](file:///work/krk.py), [krk_v2.py](file:///work/krk_v2.py), [krk_v3.py](file:///work/krk_v3.py)), and measurement artifacts remain frozen and preserved.

---

## 1. Retraction of False FEN Example and Replacement with Verified Mismatch

### 1.1 Retraction
Section 4.3 of [/work/comparison.md](file:///work/comparison.md) and Section 4.3 of [/work/final-review.md](file:///work/final-review.md) cited Move 3w of the longest game (`8/8/8/8/1k6/8/R7/K7 w - - 4 3`, White Ka1, Ra2; Black Kb4) as an example of a Rule 2.R2 versus Rule 2.R3 selecting discrepancy.

**That example is FALSE:**
- With White's rook on a2 and Black's king on b4, the rank separation between the pieces is two (`4 - 2 = 2`). Black's king does not attack the rook on a2.
- Moving the rook from a2 to a3 places it on rank 3, which is strictly between the rook's rank (2) and Black's king's rank (4). That move genuinely tightens the rank cage.
- Consequently, `advance_tightens` evaluates to true in the author's code, and both the author's reference implementation and the independent selector select **Rule 2.R2** (*"Tightening square attacked"*) to play `3. Rh2`. There is no selecting-rule discrepancy at Move 3w of the longest game.

### 1.2 Replacement with Actual Recorded Mismatch (Author Node 0)
The actual selecting-rule discrepancy is demonstrated by the recorded root mismatch at Node 0 from [/work/comparison-results/work/comparison-states.jsonl.gz](file:///work/comparison-results/work/comparison-states.jsonl.gz):
- **FEN:** `8/8/8/8/8/8/2k5/KR6 w - - 0 1`
- **Configuration:** White King on a1, White Rook on b1; Black King on c2.
- **Board Geometry:**
  - White's rook is on file b (file 1); Black's king is on file c (file 2).
  - Black's king on c2 directly attacks square c1, and also directly attacks White's rook on b1.
  - Moving the rook one square along its rank towards Black's king would be `b1-c1`.
  - However, square c1 lies on the c-file—the Black king's own file. Placing the rook on the c-file does not establish or tighten a file cage; the kings are not on opposite sides of the rook's file.
- **Author Implementation ([half.rs](file:///work/author-comparison/source/src/krk/half.rs)):**
  - Evaluates `advance_tightens`: because `file_of(rook) + 1 == file_of(black)`, advancing onto Black's file does not tighten a file cage.
  - `advance_tightens` is false $\rightarrow$ falls through Rule 2.F2 to **Rule 2.F3** (*"Evade rook"*).
  - Commands moving the rook along its file to the edge rank farthest from Black's king: plays `b1b8`, setting successor continuation `2.F1`.
- **Independent Selector ([krk_v3.py](file:///work/krk_v3.py)):**
  - Tested whether square c1 was attacked by Black (`board.is_attacked_by(chess.BLACK, tighten_sq)` was true), but omitted verifying whether moving to c1 would actually tighten a file cage.
  - Selected **Rule 2.F2** (*"Tightening square attacked"*), playing `b1b8` and setting successor continuation `2.F1`.
- **Outcome:** Both implementations select the identical move `b1b8`, face the identical 5 Black replies (`c2c1`, `c2c3`, `c2d1`, `c2d2`, `c2d3`), and reach identical successor memories (`phase: Reduce, axis: File, continuation: 2.F1`). The divergence is strictly in rule attribution (**2.F2 vs 2.F3**). Across the universal domain, there are exactly **23,056** such selecting differences (11,528 on rank cages, 11,528 on file cages) across 21,292 state records.

---

## 2. Correction of Cage Depth vs. Coordinate Separation

In [instructions.md](file:///work/instructions.md) (lines 26–40), cage geometry is defined as follows:
- **Rank Cage:** The ranks on Black's king's side of the rook's rank, *including the rook's rank*.
- **File Cage:** The files on Black's king's side of the rook's file, *including the rook's file*.
- **Depth:** The number of ranks in a rank cage or files in a file cage (extending from the rook line to the board edge behind Black's king).
- **Tightening:** Reducing the depth of a half cage.

Earlier report passages incorrectly equated cage depth with the coordinate distance between the rook and Black's king (`abs(bk_coord - wr_coord)`), and erroneously discussed "cage depth one" or "depth <= 2".
- The distance between the rook line and Black's king is a coordinate separation, not the cage depth. (For example, with White Rook on rank 2 and Black King on rank 7, the cage depth is 7 ranks, while the coordinate distance to Black's king is 5 ranks).
- When the coordinate separation between the rook and Black's king is one step, moving the rook one square towards Black places it on Black's actual rank/file. This does not tighten the half cage; it dissolves the cage because the kings no longer stand on opposite sides of the rook's line.
- The erroneous recommendation in Section 6.1 of [final-review.md](file:///work/final-review.md) proposing a "cage depth is at least two" rewrite is **retracted**. The necessary check is a simple coordinate check: the advance square must lie strictly between the rook's line and the Black king's line (e.g. `rank_of(rook) + 1 < rank_of(black)` in the author's orientation frame).

---

## 3. Retraction of "Unwritten/Implicit" Gap Claims and Verdict Qualification

Section 4.1, 4.2, and 6.1 of [final-review.md](file:///work/final-review.md) characterized the cage-tightening feasibility condition as "unwritten" and "implicit", treating it as an instruction defect in [instructions.md](file:///work/instructions.md).

**This characterization is RETRACTED:**
- The text of Rule 2.R2 and 2.F2 in [instructions.md](file:///work/instructions.md) explicitly states:
  > *"If moving the rook one square along its file towards Black's king **would tighten the rank cage**, but Black's king attacks that square..."*
- Because moving onto Black's rank/file does not tighten the cage, the condition is already explicitly stated in the plain English text.
- The failure of [krk_v3.py](file:///work/krk_v3.py) to check whether moving towards Black's king actually tightened the cage was a **reviewer implementation omission**, not an absent or flawed playing instruction.
- Likewise:
  - *"or that our king guards"* (Rule 1.1) was already explicit in the text. The earlier failure of `krk.py` and `krk_v2.py` was caused by a reviewer coding defect (`is_attacked_by(chess.WHITE, to_sq)` counted the rook's self-attack).
  - *"choose either direction"* when both half cages exist (Phase 2 entry) was already explicit in the text. The arbitrary tie-break in `krk.py` was a reviewer implementation limitation.
- **Readability Verdict Qualification:** The readability verdict in [final-review.md](file:///work/final-review.md) is qualified accordingly. The instructions for Rule 2.R2, Rule 1.1, and Phase 2 entry are complete and explicit as written. Editorial suggestions provided in Section 6 of [final-review.md](file:///work/final-review.md) are strictly optional clarity enhancements, not required repairs.
- Genuinely unresolved observations—specifically the unstated convention that terminal checkmate immediately ends the game and overrides subsequent continuation clauses—remain valid and are preserved separately from reviewer implementation defects.

---

## 4. Correction of Internally Contradictory Phase Claims

Section 7 and Table 3 (Finding 10) of [final-review.md](file:///work/final-review.md) contained conflicting statements asserting both that "Phase 2 is reached from 100% of starts" and that "starts beginning in Phase 0 can transition into Phase 1".

**The correct phase flow is:**
1. **Phase 0 Starts:** Positions beginning in edge opposition (Rules 0.1 and 0.2) execute a self-contained mating manoeuvre (Step 1 waiting move / cutoff, Step 2 king approach, Step 3 `mate *` checkmate). Phase-0 starts terminate directly in checkmate within their manoeuvre; they **never** enter Phase 1 or Phase 2.
2. **Phase 1 Starts:** Positions where no half cage initially exists enter Phase 1. Rule 1.1 establishes a half cage, and its continuation clause transitions the game into Phase 2 after Black's reply.
3. **Phase 2 Starts:** Positions that begin with a half cage already established enter Phase 2 directly.

It is incorrect to generalize that all starts enter Phase 1 or Phase 2. The accurate statement is that **successful Phase-1 continuations preserve the half cage into Phase 2, while Phase-0 starts mate directly within their manoeuvre**.

---

## 5. Replacement of Speculative PGN Annotations (PGN v2)

In [check_longest_pgn.py](file:///work/check_longest_pgn.py), per-move notes speculated about author R3/F3 discrepancies using coordinate distance `<= 2`. That speculative logic has been removed.

A revised generator [/work/check_longest_pgn_v2.py](file:///work/check_longest_pgn_v2.py) has emitted [/work/longest-game-corrected.pgn](file:///work/longest-game-corrected.pgn):
- **Move Sequence Unchanged:** The physical moves are completely identical: 37 White moves, 73 plies, ending in `37. Rg8#`.
- **Original Selector Labels Preserved:** Retains the frozen independent selector's rule labels (`krk_v3`), without speculative per-move author discrepancy notes.
- **Game-Level Comment:** Includes a clear game-level comment stating that annotations represent independent `krk_v3` selections, and noting that rule attribution differs across 23,056 transitions across the full domain where moving onto Black's coordinate line does not tighten the half cage.
- **Header Correction:** Black header is set to `[Black "Longest permitted line defender"]` (replacing `"Optimal"`).
- **Legality & Checkmate Replay:** Executed by [check_longest_pgn_v2.py](file:///work/check_longest_pgn_v2.py); verified 100% legal, matching start FEN, exactly 73 plies, and terminating in checkmate. Note that move legality and checkmate verification confirm game mechanics, not prose annotation accuracy.

---

## 6. Reaffirmation of Verified Quantitative Results

All core numerical results remain verified, robust, and unchanged:
- **Universally Mating Starts:** `175,168` / `175,168` (100.0% success rate).
- **Sum of Worst-Case Line Lengths:** `3,178,180` White moves across `175,168` starts.
- **Mean Worst-Case Line Length:** `18.143611` White moves (worst-case permitted length, not average game length).
- **Maximum Permitted Line Length:** `37` White moves (73 plies).
- **Shared Graph Coverage:** `313,336` paired states expanded, visiting `242,840` / `242,840` author nodes (100.0% complete coverage).
- **Behavioral Agreement:** `1,401,040` Black replies and successor memories matched with **zero** behavioral discrepancies; `584` checkmates matched with zero stalemates.
- **Selecting-Rule Discrepancies:** Exactly `23,056` normalized rule-attribution differences (11,528 rank cage, 11,528 file cage) across 21,292 mismatching records.
- **Practical Human Usability:** Remains untested; no human experiments have been performed, and no publication readiness is certified.

---

## 7. Artifacts and Cryptographic Manifest

| File | Description | SHA-256 Hash |
| :--- | :--- | :--- |
| [/work/final-erratum.md](file:///work/final-erratum.md) | This formal erratum and addendum | *Current file* |
| [/work/longest-game-corrected.pgn](file:///work/longest-game-corrected.pgn) | Clean, corrected universal longest game PGN | `9dc194827dcaab73ad486bb396ab48b6dd7e45752f46894fb1f5649835f480dd` |
| [/work/check_longest_pgn_v2.py](file:///work/check_longest_pgn_v2.py) | PGN v2 generation and legal replay verification script | `aa038fb4db8fdcf1892af287ef2b9b3440f9ae31f8d5d833689eec59ddf32364` |

This erratum formally completes the review deliverables for candidate commit `8cd7d8c8a512ec7efbe200151825634d2599ccd5` and runtime `f22ca3c8c77ccf8d`.
