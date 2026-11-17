# Final Measurement Report: KQK Knight Follow

**Date:** 2026-11-17  
**Engine:** [`measure_v4.py`](file:///work/measure_v4.py) (Git Commit `454af6d891ff50ae1a447800525a5f38febe3117`)  
**Method Selector:** [`kqk_knight_follow.py`](file:///work/kqk_knight_follow.py) (`sha256: 01af2f67f30016589aebe63c5548a739757ff92f7b02ad567e02aca852f791ad`)  
**Output Source:** `/work/independent-results`  

---

## 1. Summary Indicators

| Indicator | Result |
| --- | --- |
| Legal starting positions examined | 144508 |
| Starts that mate under every choice and reply | 144508 |
| Maximum L(s) | 32 |
| Mean L(s), each start weighted once, to nine decimals | 14.725080964 |
| States reached (board together with remembered state) | 270392 |
| Failure types and number of affected starts | 0 |
| Instruction-gap results, rules and affected starts | 0 |
| Rules marked as one-move rules that gave no move or several | 0 |
| Moves that end the game under a rule whose text requires a Black reply and a continuation | 0 |
| Threefold repetition possible? | No |
| Exhaustive run complete? | Yes |

---

## 2. Exact Sum and Derived Metrics

- **Total Legal Starting Positions:** $144,508$
- **Total Starts Succeeded:** $144,508$ ($100.0\%$)
- **Total Starts Failed:** $0$ ($0.0\%$)
- **Exact Sum of Longest Lines $\sum_{s} L(s)$:** $2,127,892$ White moves
- **Exact Mean Fraction:** $\frac{2,127,892}{144,508} = \frac{531,973}{36,127} \approx 14.725080964376\dots$ White moves
- **Mean $L(s)$ to Nine Decimals:** `14.725080964`
- **Minimum $L(s)$:** $1$ White move (e.g., `k7/3Q4/1K6/8/8/8/8/8 w - - 0 1`, playing `d7b7#` under Rule 2.1)
- **Maximum $L(s)$:** $32$ White moves
- **Total Unique Board Configurations Reached (White to move):** $144,508$
- **Total Unique States Reached $(B, S)$:** $270,392$
- **Total `move:rule` Permitted Move Associations Reached:** $462,880$
- **Total Cache Evictions at Completed-Root Boundaries (cap = 20,000):** $15$

---

## 3. Witnesses

Zero non-zero failure, gap, one-move anomaly, or continuation checkmate/stalemate events were recorded during the exhaustive run across all 144,508 legal starting positions.

---

## 4. Longest Mating Line

- **Starting Position (FEN):** `8/8/8/8/8/7Q/2k5/K7 w - - 0 1`
- **Remembered State at Start:** `START`
- **Maximum Length $L(s)$:** $32$ White moves ($63$ plies total)
- **Complete Replayable Line (UCI):**
  ```text
  h3h8 c2d3 h8h2 d3e3 h2g2 e3f4 g2h3 f4e5 h3f3 e5d4 f3e2 d4c3 a1b1 c3d4 e2f3 d4e5 f3g4 e5f6 g4h5 f6e7 h5f5 e7d6 f5e4 d6c5 e4d3 c5b4 d3c2 b4a3 b1c1 a3b4 c2d3 b4c5 d3e4 c5d6 e4f5 d6e7 f5g6 e7d8 g6e6 d8c7 e6d5 c7c8 d5d6 c8b7 d6c5 b7b8 c5c6 b8a7 c6b5 a7a8 c1c2 a8a7 c2c3 a7a8 c3c4 a8a7 c4c5 a7a8 c5c6 a8a7 c6c7 a8a8 b5b7
  ```
- **Move-by-Move Rule and Ply Verification:**
  - Ply 0: White `h3h8` (Rule 1.3, state `START` $\to$ `CONTINUE_1_1`)
  - Ply 1: Black `c2d3` (state `CONTINUE_1_1`)
  - Ply 2: White `h8h2` (Rule 1.1, state `CONTINUE_1_1` $\to$ `PHASE2`)
  - Ply 3: Black `d3e3` (state `PHASE2`)
  - Ply 4: White `h2g2` (Rule 2.1, state `PHASE2` $\to$ `PHASE3`)
  - Ply 5: Black `e3f4` (state `PHASE3`)
  - Ply 6: White `g2h3` (Rule 3.4, state `PHASE3` $\to$ `CONTINUE_3_1`)
  - Ply 7: Black `f4e5` (state `CONTINUE_3_1`)
  - Ply 8: White `h3f3` (Rule 3.4, state `CONTINUE_3_1` $\to$ `CONTINUE_3_1`)
  - Ply 9: Black `e5d4` (state `CONTINUE_3_1`)
  - Ply 10: White `f3e2` (Rule 3.4, state `CONTINUE_3_1` $\to$ `CONTINUE_3_1`)
  - Ply 11: Black `d4c3` (state `CONTINUE_3_1`)
  - Ply 12: White `a1b1` (Rule 3.6, state `CONTINUE_3_1` $\to$ `CONTINUE_3_1`)
  - Ply 13: Black `c3d4` (state `CONTINUE_3_1`)
  - Ply 14: White `e2f3` (Rule 3.4, state `CONTINUE_3_1` $\to$ `CONTINUE_3_1`)
  - Ply 15: Black `d4e5` (state `CONTINUE_3_1`)
  - Ply 16: White `f3g4` (Rule 3.5, state `CONTINUE_3_1` $\to$ `CONTINUE_3_1`)
  - Ply 17: Black `e5f6` (state `CONTINUE_3_1`)
  - Ply 18: White `g4h5` (Rule 3.5, state `CONTINUE_3_1` $\to$ `CONTINUE_3_1`)
  - Ply 19: Black `f6e7` (state `CONTINUE_3_1`)
  - Ply 20: White `h5f5` (Rule 3.4, state `CONTINUE_3_1` $\to$ `CONTINUE_3_1`)
  - Ply 21: Black `e7d6` (state `CONTINUE_3_1`)
  - Ply 22: White `f5e4` (Rule 3.4, state `CONTINUE_3_1` $\to$ `CONTINUE_3_1`)
  - Ply 23: Black `d6c5` (state `CONTINUE_3_1`)
  - Ply 24: White `e4d3` (Rule 3.4, state `CONTINUE_3_1` $\to$ `CONTINUE_3_1`)
  - Ply 25: Black `c5b4` (state `CONTINUE_3_1`)
  - Ply 26: White `d3c2` (Rule 3.4, state `CONTINUE_3_1` $\to$ `CONTINUE_3_1`)
  - Ply 27: Black `b4a3` (state `CONTINUE_3_1`)
  - Ply 28: White `b1c1` (Rule 3.6, state `CONTINUE_3_1` $\to$ `CONTINUE_3_1`)
  - Ply 29: Black `a3b4` (state `CONTINUE_3_1`)
  - Ply 30: White `c2d3` (Rule 3.4, state `CONTINUE_3_1` $\to$ `CONTINUE_3_1`)
  - Ply 31: Black `b4c5` (state `CONTINUE_3_1`)
  - Ply 32: White `d3e4` (Rule 3.4, state `CONTINUE_3_1` $\to$ `CONTINUE_3_1`)
  - Ply 33: Black `c5d6` (state `CONTINUE_3_1`)
  - Ply 34: White `e4f5` (Rule 3.4, state `CONTINUE_3_1` $\to$ `CONTINUE_3_1`)
  - Ply 35: Black `d6e7` (state `CONTINUE_3_1`)
  - Ply 36: White `f5g6` (Rule 3.5, state `CONTINUE_3_1` $\to$ `CONTINUE_3_1`)
  - Ply 37: Black `e7d8` (state `CONTINUE_3_1`)
  - Ply 38: White `g6e6` (Rule 3.4, state `CONTINUE_3_1` $\to$ `CONTINUE_3_1`)
  - Ply 39: Black `d8c7` (state `CONTINUE_3_1`)
  - Ply 40: White `e6d5` (Rule 3.4, state `CONTINUE_3_1` $\to$ `CONTINUE_3_1`)
  - Ply 41: Black `c7c8` (state `CONTINUE_3_1`)
  - Ply 42: White `d5d6` (Rule 3.5, state `CONTINUE_3_1` $\to$ `CONTINUE_3_1`)
  - Ply 43: Black `c8b7` (state `CONTINUE_3_1`)
  - Ply 44: White `d6c5` (Rule 3.4, state `CONTINUE_3_1` $\to$ `CONTINUE_3_1`)
  - Ply 45: Black `b7b8` (state `CONTINUE_3_1`)
  - Ply 46: White `c5c6` (Rule 3.5, state `CONTINUE_3_1` $\to$ `CONTINUE_3_1`)
  - Ply 47: Black `b8a7` (state `CONTINUE_3_1`)
  - Ply 48: White `c6b5` (Rule 3.4, state `CONTINUE_3_1` $\to$ `CONTINUE_4_1` [Target Cage Reached: Corner a8, Queen b5])
  - Ply 49: Black `a7a8` (state `CONTINUE_4_1`)
  - Ply 50: White `c1c2` (Rule 4.1, state `CONTINUE_4_1` $\to$ `CONTINUE_4_1` [Support Square c7])
  - Ply 51: Black `a8a7` (state `CONTINUE_4_1`)
  - Ply 52: White `c2c3` (Rule 4.1, state `CONTINUE_4_1` $\to$ `CONTINUE_4_1`)
  - Ply 53: Black `a7a8` (state `CONTINUE_4_1`)
  - Ply 54: White `c3c4` (Rule 4.1, state `CONTINUE_4_1` $\to$ `CONTINUE_4_1`)
  - Ply 55: Black `a8a7` (state `CONTINUE_4_1`)
  - Ply 56: White `c4c5` (Rule 4.1, state `CONTINUE_4_1` $\to$ `CONTINUE_4_1`)
  - Ply 57: Black `a7a8` (state `CONTINUE_4_1`)
  - Ply 58: White `c5c6` (Rule 4.1, state `CONTINUE_4_1` $\to$ `CONTINUE_4_1`)
  - Ply 59: Black `a8a7` (state `CONTINUE_4_1`)
  - Ply 60: White `c6c7` (Rule 4.1, state `CONTINUE_4_1` $\to$ `CONTINUE_4_1` [Support Square c7 Reached])
  - Ply 61: Black `a7a8` (state `CONTINUE_4_1`)
  - Ply 62: White `b5b7#` (Rule 4.2, Checkmate delivered).
- **Final Position (FEN):** `k7/1QK5/8/8/8/8/8/8 b - - 63 32` (Checkmate).

---

## 5. Reproduction Commands

```bash
# Execute standalone verification controls (100% pass across all 8 suites)
python3 /work/controls_v4.py

# Authoritative full-run measurement command (outputs to /work/output/full-v4)
python3 /work/measure_v4.py --full-run --max-cache-size 20000 --output-dir /work/output/full-v4
```
