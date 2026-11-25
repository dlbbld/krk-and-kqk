# Implementation Errata (Version 3): King-Guard Condition in Rule 1.1

**Document Version:** 3.0  
**Date:** 2026-11-18  
**Scope:** Reviewer implementation defect in `krk.py` and `krk_v2.py`; retraction and qualification of prior control wording; verification of sample games; definition of `krk_v3.py`.

---

## 1. Description of Coding Defect vs. Literal Instruction Text

### Literal Instruction Text
In [/work/instructions.md](file:///work/instructions.md) lines 156–160:
> *"1.1 Half cage now. If the rook can make a half cage by moving to a square that Black's king does not attack or that our king guards, make the smallest rank cage or the smallest file cage such a move can make. If both can be made, either may be chosen, even when their depths differ - Then after any Black move, proceed to phase two."*

The rule literally conditions candidate generation on moving the rook:
> *"to a square that Black's king does not attack or that our king guards"*

### Coding Defect in `krk.py` and `krk_v2.py`
In [/work/krk.py](file:///work/krk.py) line 343 and [/work/krk_v2.py](file:///work/krk_v2.py) line 294, the guard condition was implemented as:
```python
not_attacked = not board.is_attacked_by(chess.BLACK, to_sq)
guarded = board.is_attacked_by(chess.WHITE, to_sq)
if not_attacked or guarded:
```

In `python-chess`, `board.is_attacked_by(chess.WHITE, to_sq)` checks whether **any** White piece attacks `to_sq`. On White's turn in a KRK position, the White pieces are the White King and the White Rook. For any legal move of the White Rook from `from_sq` to `to_sq`, the rook on `from_sq` necessarily attacks `to_sq`.

Consequently:
- `guarded` evaluated to `True` for **every** candidate rook move on the board, regardless of whether White's king was near `to_sq` or not.
- The disjunction `not_attacked or guarded` collapsed to `True`, completely disabling the safety restriction mandated by the instructions.
- The selector permitted the rook to move into the attack of Black's king on unguarded squares.

---

## 2. Classification: Reviewer Coding Error vs. Instruction Finding

This issue is strictly a **reviewer coding error**, not an instruction ambiguity, gap, or method defect:
1. **Instruction Clarity:** The text is unambiguous: *"that our king guards"*. It specifically identifies the king as the guarding piece.
2. **Mechanics Error:** The implementation mistakenly queried all White pieces instead of checking king proximity (`chess.square_distance(wk, to_sq) <= 1`).
3. **No Method Repair:** Correcting this line to check `chess.square_distance(wk, to_sq) <= 1` is an exact literal implementation of the supplied text, not an invented safeguard or method change.

---

## 3. Retraction and Qualification of Prior Control Wording

In version 2 of the measurement controls ([/work/measure_controls_v2.py](file:///work/measure_controls_v2.py), Control 3), starting position `8/8/1k6/8/2K5/8/8/R7 w - - 0 1` (Game 2) was labeled:
> *"Actual Method Failure - Loss of Rook (Game 2)"*

**Formal Retraction:**
That label is hereby retracted and qualified. The position `8/8/1k6/8/2K5/8/8/R7 w - - 0 1` does **not** fail under the KRK instructions. 
- In that position, White's king is on `c4` and Black's king is on `b6`.
- Moving the rook from `a1` to `a5` places it on a square attacked by Black's king (`b6`) and at distance 2 from White's king (`c4`), meaning White's king does **not** guard `a5`.
- Under the literal instructions, `1. Ra5` is forbidden by Rule 1.1.
- The generation of `1. Ra5` and subsequent capture `1... Kxa5` occurred solely because of the reviewer's coding defect in `krk.py` and `krk_v2.py`.
- Under the corrected implementation ([/work/krk_v3.py](file:///work/krk_v3.py)), Rule 1.1 produces 0 candidates, and Phase 1 Rule 1.4 correctly supplies `1. Ra8` and `1. Rh1`. The position universally succeeds with $L(s) = 18$ without any loss of rook.

---

## 4. Documented Source Diff: `krk_v2.py` vs. `krk_v3.py`

The new module [/work/krk_v3.py](file:///work/krk_v3.py) was created by copying `krk_v2.py` and modifying only the `guarded` check in Rule 1.1:

```diff
--- /work/krk_v2.py
+++ /work/krk_v3.py
@@ -291,7 +291,9 @@
                 if mv.from_square == wr:
                     to_sq = mv.to_square
                     not_attacked = not board.is_attacked_by(chess.BLACK, to_sq)
-                    guarded = board.is_attacked_by(chess.WHITE, to_sq)
+                    # Implementation correction: literal instruction requires that "our king guards" to_sq.
+                    # Do not check all White pieces (which would count the moving rook attacking its own destination).
+                    guarded = (chess.square_distance(wk, to_sq) <= 1)
                     if not_attacked or guarded:
                         b_after = board.copy(stack=False)
                         b_after.push(mv)
```

No other lines were modified.

---

## 5. Focused King-Guard Controls

Two focused controls verify the corrected king-guard implementation:

### Negative Control: Attacked and Unguarded
- **FEN:** `8/8/1k6/8/2K5/8/8/R7 w - - 0 1` (White Kc4, Ra1; Black Kb6)
- **Destination:** `a5` (makes rank cage of depth 4).
- **Condition:** Black king on `b6` attacks `a5` (`dist = 1`). White king on `c4` does **not** guard `a5` (`dist = 2`).
- **Result:** `Ra5` is **rejected** by Rule 1.1 in `krk_v3.py`. Candidates for 1.1 = `[]`. Rule 1.4 supplies `Ra8` and `Rh1`.

### Positive Control: Attacked but King-Guarded
- **FEN:** `8/8/1k6/8/1K6/8/8/R7 w - - 0 1` (White Kb4, Ra1; Black Kb6)
- **Destination:** `a5` (makes rank cage of depth 4).
- **Condition:** Black king on `b6` attacks `a5` (`dist = 1`). White king on `b4` **guards** `a5` (`dist = 1`).
- **Result:** `Ra5` is **permitted** by Rule 1.1 in `krk_v3.py`. Candidates for 1.1 = `[Ra5]`.

---

## 6. Sample Games Verification

All sample games in [/work/games.md](file:///work/games.md) were re-verified against `krk_v3.py`:

1. **Game 1 (`k7/1R6/K7/8/8/8/8/8 w - - 0 1`):**
   - Phase 0 corner manoeuvre.
   - 100% verified: `1. Rc7 Kb8 2. Rc6 Ka8 3. Rc8#`. Exact match.
2. **Game 2 (`8/8/1k6/8/2K5/8/8/R7 w - - 0 1`):**
   - In `games.md` Move 1, the prose stated: `Candidates Allowed: [Ra5] (unattacked by Black king on b6)`.
   - As established above, `a5` is attacked by `Kb6`. Under `krk_v3.py`, `Ra5` is not generated.
   - Instead, Rule 1.4 generates `1. Ra8` or `1. Rh1`. Play continues cleanly to checkmate in 18 moves.
   - The historical artifact `games.md` remains frozen, with this erratum noting the prose error.
3. **Game 3 (`8/8/8/3k4/8/8/8/R3K3 w - - 0 1`):**
   - Open board rank progression.
   - 100% verified: `1. Ra4` is played to `a4` where Black king on `d5` does not attack `a4`. Checkmate in 15 White moves ($L=24$ across all branches).
4. **Game 4 (`8/8/8/8/1k6/8/4K3/3R4 w - - 0 1`):**
   - Dedicated file play.
   - 100% verified: `1. Rc1` creates file cage. Checkmate in 13 White moves. Exact match.
