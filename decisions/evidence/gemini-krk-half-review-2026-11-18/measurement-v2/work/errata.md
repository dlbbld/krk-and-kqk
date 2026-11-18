# Errata to Initial Reading and Allegations

**Document Version:** 1.0 (First-Stage Independent Implementation Checkpoint)  
**Date:** 2026-11-17  
**Status of Prior Documents:** `/work/reading.md` and `/work/access.md` are frozen with cryptographic hashes and preserved without modification. This document records all corrections identified through independent implementation and concrete legal move validation in `python-chess`.

---

## 1. Correction to Finding 1: Alleged Stalemate in Rule 1.1

- **Original Allegation in `reading.md` (Finding 1):**
  It was alleged that in FEN `k7/8/1K6/8/8/8/8/2R5 w - - 0 1`, Rule 1.1 plays `1. Rc7`, and that this move delivers immediate stalemate against Black king on `a8` because `b8` was claimed to be guarded by White king on `b6`. It was concluded that the game ends in a draw and that the continuation clause (*"- Then after any Black move, proceed to phase two"*) suffers a DEEP RED mismatch.
- **Concrete Chess Evidence & Correction:**
  - In FEN `k7/8/1K6/8/8/8/8/2R5 w - - 0 1`, White plays `1. Rc7`.
  - The board position after `1. Rc7` is FEN `k7/2R5/1K6/8/8/8/8/8 b - - 1 1`.
  - Black king stands on `a8`. The squares adjacent to `a8` are `a7`, `b7`, and `b8`.
    - Square `a7` is attacked by the rook on `c7` along rank 7.
    - Square `b7` is attacked by the rook on `c7` and guarded by White's king on `b6`.
    - **Square `b8` is completely unattacked.**
      - White king is on `b6` (file 1, rank 5 in 0-based; file b, rank 6 in algebraic). The distance between `b6` and `b8` is 2 ranks (`|8 - 6| = 2`). A chess king only attacks squares at distance 1. White king does not attack `b8`.
      - White rook is on `c7` (file c, rank 7). It attacks rank 7 and the c-file. It does not attack `b8` (file b, rank 8).
  - Therefore, **Black has the legal move `1... Kb8`**.
  - `python-chess` verification:
    ```python
    board = chess.Board('k7/8/1K6/8/8/8/8/2R5 w - - 0 1')
    board.push_san('Rc7')
    assert not board.is_stalemate()
    assert [m.uci() for m in board.legal_moves] == ['a8b8']
    ```
  - **Verdict:** The initial allegation that `1. Rc7` causes stalemate was an analytical miscalculation of king attack geometry. Black king is NOT stalemated; Black replies `1... Kb8`, after which play proceeds cleanly to Phase 2. There is no stalemate failure at this position.

---

## 2. Correction to Finding 2: Alleged Stalemate in Rule 2.R6

- **Original Allegation in `reading.md` (Finding 2):**
  It was alleged that in FEN `k7/7R/2K5/8/8/8/8/8 w - - 0 1`, Rule 2.R6 plays `1. Kb6`, stalemating Black king on `a8` because `b8` was assumed to be guarded by `Kb6`.
- **Concrete Chess Evidence & Correction:**
  - In FEN `k7/7R/2K5/8/8/8/8/8 w - - 0 1`, White king is on `c6`, rook on `h7`, Black king on `a8`.
  - Rule 2.R6 determines the king approach square for `Ka8` as `b6` and plays `1. Kb6`.
  - The position after `1. Kb6` is FEN `k7/7R/1K6/8/8/8/8/8 b - - 1 1`.
  - Black king stands on `a8`.
    - Square `a7` is attacked by `Rh7`.
    - Square `b7` is attacked by `Rh7` and guarded by `Kb6`.
    - **Square `b8` is unattacked.** As proven above, White king on `b6` cannot attack rank 8.
  - Black is forced to play the unique legal reply **`1... Kb8`**.
  - `python-chess` verification:
    ```python
    board = chess.Board('k7/7R/2K5/8/8/8/8/8 w - - 0 1')
    board.push_san('Kb6')
    assert not board.is_stalemate()
    assert [m.uci() for m in board.legal_moves] == ['a8b8']
    ```
  - **Subsequent Play:** Following Black's forced reply `1... Kb8`, the kings stand in opposition (`b6` vs `b8`, sharing file b with square `b7` between them). On the next turn, Rule 2.R4 (`Check in king opposition`) triggers and commands:
    > *"move the rook along its file onto Black's king's rank to check. A check on rank 1 or rank 8 is mate."*
    White plays `2. Rh8#`, delivering immediate checkmate.
  - **Verdict:** Rule 2.R6 does NOT stalemate Black. Instead, `1. Kb6` forces Black king into opposition on `b8`, leading to checkmate on move 2. The initial allegation of a stalemate defect in Rule 2.R6 was incorrect.

---

## 3. Correction to Finding 3: Alleged Symmetric Stalemate in Rule 2.F6

- **Original Allegation in `reading.md` (Finding 3):**
  Alleged a symmetric file-play stalemate in Rule 2.F6 when White approaches the corner file.
- **Concrete Chess Evidence & Correction:**
  - By rank/file symmetry, when White king moves to the approach square on rank 7 (e.g. `f7` or `c7`), Black king on the edge file (e.g. `h8` or `a8`) retains a legal step along the edge line (e.g. `Kh7` or `Ka7`).
  - White king on rank 7 cannot attack rank 7 of the h-file from distance 2.
  - Black king steps into file opposition, allowing `2.F4` to deliver checkmate on the next turn.
  - **Verdict:** No stalemate occurs in file play under Rule 2.F6.

---

## 4. Retained Instruction Gaps and Non-Terminal Findings

While the alleged stalemate traps in Rules 1.1, 2.R6, and 2.F6 are refuted by chess legality, the textual and structural findings from `reading.md` remain genuine observations regarding the instruction text:

1. **Rule 0.2 Missing Body Condition (Finding 4):**
   The sentence body of Rule 0.2 literally reads: *"Perform this three-move manoeuvre:"* with no condition stated. Because the text explicitly specifies that headings add no instruction (lines 83–84), a literal code interpreter requires an inference to bind 0.2 to rank opposition.
2. **King Approach Square Undefinedness at Depth > 2 (Finding 5):**
   The definition of the king approach square explicitly restricts its validity: *"For rank play, this square is defined only when Black's king is on a rank immediately next to the rook's rank."* Rule 2.R6 contains no guard checking rank adjacency. In the implementation, if 2.R6 is ever evaluated when depth > 2, the square cannot be retrieved from the definition.
3. **Exit State Definitional Contradiction (Finding 6):**
   The definition of exit state as *"the position after Black's reply to the phase's last White move"* is logically contradictory for checkmating moves, where no Black reply exists.
4. **Multiple Tied Candidates in Phase 1 (Finding 9):**
   Confirmed by code: Rule 1.1 and Rule 1.2 regularly supply multiple tied choices, all of which are preserved and returned by the implementation.
