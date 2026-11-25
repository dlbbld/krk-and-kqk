# Measurement Report: KRK Quarter-Board Method (`measurement.md`)

## 1. Indicator Results Table

The exhaustive enumeration of all legal starting positions with White to move was executed using [`verify_krk_v3.py`](file:///work/verify_krk_v3.py) under fixed resource limits in a network-disabled execution namespace. The results from `/work/independent-results/progress.json`, `/work/independent-results/per-start.tsv`, and `/work/independent-results/reached.tsv` are verified below:

| Indicator | Result |
|---|---|
| Legal starting positions examined | **175,168** |
| Starts that mate under every choice and reply | **175,168** |
| Maximum L(s) | **36** |
| Mean L(s), each start weighted once, to nine decimals | **24.908864633** |
| States reached (board together with remembered state) | **176,672** resolved states (289,888 raw states; 175,168 White boards) |
| Failure types and number of affected starts | **None (0 starts)** |
| Instruction-gap results, rules and affected starts | **None (0 starts)** |
| Rules marked as one-move rules that gave no move or several | **None (0 starts)** |
| Moves that end the game under a rule whose text requires a Black reply and a continuation | **None (0 starts)** |
| Threefold repetition possible? | **No** (twofold occurs on both sides to move, but threefold repetition does not occur across any permitted game) |
| Exhaustive run complete? | **Yes** |

---

## 2. Witnesses for Failure, Gap, Violation, and Repetition Categories

As required by `/work/prompt.md`, every non-zero entry must provide a witness containing the FEN, remembered state, rule, quoted instruction, and line:

- **Failures (`missing_move`, `illegal_move`, `stalemate`, `rook_lost`, `non_mating_terminal_move`, `non_terminating_cycle`, `fifty_move_limit`)**: **Zero (0)** affected starts. No failure witness exists.
- **Instruction-gap results (`instruction_gap`)**: **Zero (0)** affected starts. No rule condition or continuation was undetermined.
- **One-move rule violations (`one_move_violations`)**: **Zero (0)** affected starts. Every rule marked with an asterisk (`*`) yielded exactly one move whenever applicable.
- **Continuation violations (`continuation_violations`)**: **Zero (0)** affected starts. No checkmating move occurred under a rule whose text required a Black reply and continuation.
- **Threefold repetition (`threefold_repetition`)**: **Zero (0)** occurrences. While cross-memory twofold board repetition is possible along permitted game paths (recorded as `twofold_possible = True`), no board occurs three times on either White's or Black's turn to move (`threefold_possible = False`).

---

## 3. Longest Mating Lines

The maximum length observed across all starting positions is **$L(s) = 36$ White moves**, occurring in **1,096 distinct starting positions** (0.626% of all legal starts).

### 3.1 Primary Longest Witness Replayed by Independent Selector

- **Starting Position FEN**: `8/8/8/8/8/3R4/8/1K2k3 w - - 0 1`
  - White pieces: King on `b1` (`1`), Rook on `d3` (`19`).
  - Black pieces: King on `e1` (`4`).
  - Half-move clock: 0; Full-move number: 1; White to move.
- **Initial Remembered State**: `MemoryState(kind='PHASE', target='1', rook_lock=None, king_lock=None)` (enters Phase 1 via `resolve_state_for_white`).
- **Complete 36-Move Mating Line**:

| Move | White Move (UCI) | White Move (SAN) | Rule Number | Phase | Black Reply | Position After Black Reply |
|---|---|---|---|---|---|---|
| 1 | `d3a3` | Ra3 | `1.4` | 1 | `e1d2` (Kd2) | `8/8/8/8/8/R7/3k4/1K6 w - - 1 2` |
| 2 | `a3a1` | Ra1 | `1.3` | 1 | `d2c3` (Kc3) | `8/8/8/8/8/2k5/8/RK6 w - - 2 3` |
| 3 | `a1a2` | Ra2 | `2.2` | 2 | `c3b3` (Kb3) | `8/8/8/8/8/1k6/R7/1K6 w - - 3 4` |
| 4 | `b1a1` | Ka1 | `3.3` | 3 | `b3c4` (Kc4) | `8/8/8/8/2k5/8/R7/K7 w - - 4 5` |
| 5 | `a2b2` | Rb2 | `3.1` | 3 | `c4d4` (Kd4) | `8/8/8/8/3k4/8/1R6/K7 w - - 5 6` |
| 6 | `a1b1` | Kb1 | `3.4` | 3 | `d4c3` (Kc3) | `8/8/8/8/8/2k5/1R6/1K6 w - - 6 7` |
| 7 | `b1c1` | Kc1 | `3.3` | 3 | `c3c4` (Kc4) | `8/8/8/8/2k5/8/1R6/2K5 w - - 7 8` |
| 8 | `c1c2` | Kc2 | `3.2` | 3 | `c4d5` (Kd5) | `8/8/8/3k4/8/8/1RK5/8 w - - 8 9` |
| 9 | `b2b3` | Rb3 | `3.2(2)` | 3 | `d5c4` (Kc4) | `8/8/8/8/2k5/1R6/2K5/8 w - - 9 10` |
| 10 | `c2b2` | Kb2 | `3.3` | 3 | `c4d5` (Kd5) | `8/8/8/3k4/8/1R6/1K6/8 w - - 10 11` |
| 11 | `b3c3` | Rc3 | `3.1` | 3 | `d5e5` (Ke5) | `8/8/8/4k3/8/2R5/1K6/8 w - - 11 12` |
| 12 | `b2c2` | Kc2 | `3.4` | 3 | `e5d4` (Kd4) | `8/8/8/8/3k4/2R5/2K5/8 w - - 12 13` |
| 13 | `c2d2` | Kd2 | `3.3` | 3 | `d4d5` (Kd5) | `8/8/8/3k4/8/2R5/3K4/8 w - - 13 14` |
| 14 | `d2d3` | Kd3 | `3.2` | 3 | `d5e6` (Ke6) | `8/8/4k3/8/8/2RK4/8/8 w - - 14 15` |
| 15 | `c3c4` | Rc4 | `3.2(2)` | 3 | `e6d5` (Kd5) | `8/8/8/3k4/2R5/3K4/8/8 w - - 15 16` |
| 16 | `d3c3` | Kc3 | `3.3` | 3 | `d5e6` (Ke6) | `8/8/4k3/8/2R5/2K5/8/8 w - - 16 17` |
| 17 | `c4d4` | Rd4 | `3.1` | 3 | `e6f6` (Kf6) | `8/8/5k2/8/3R4/2K5/8/8 w - - 17 18` |
| 18 | `c3d3` | Kd3 | `3.4` | 3 | `f6e5` (Ke5) | `8/8/8/4k3/3R4/3K4/8/8 w - - 18 19` |
| 19 | `d3e3` | Ke3 | `3.3` | 3 | `e5e6` (Ke6) | `8/8/4k3/8/3R4/4K3/8/8 w - - 19 20` |
| 20 | `e3e4` | Ke4 | `3.2` | 3 | `e6f7` (Kf7) | `8/5k2/8/8/3RK3/8/8/8 w - - 20 21` |
| 21 | `d4d5` | Rd5 | `3.2(2)` | 3 | `f7e6` (Ke6) | `8/8/4k3/3R4/4K3/8/8/8 w - - 21 22` |
| 22 | `e4d4` | Kd4 | `3.3` | 3 | `e6f7` (Kf7) | `8/5k2/8/3R4/3K4/8/8/8 w - - 22 23` |
| 23 | `d5e5` | Re5 | `3.1` | 3 | `f7g7` (Kg7) | `8/6k1/8/4R3/3K4/8/8/8 w - - 23 24` |
| 24 | `d4e4` | Ke4 | `3.4` | 3 | `g7f6` (Kf6) | `8/8/5k2/4R3/4K3/8/8/8 w - - 24 25` |
| 25 | `e4f4` | Kf4 | `3.3` | 3 | `f6f7` (Kf7) | `8/5k2/8/4R3/5K2/8/8/8 w - - 25 26` |
| 26 | `f4f5` | Kf5 | `3.2` | 3 | `f7g8` (Kg8) | `6k1/8/8/4RK2/8/8/8/8 w - - 26 27` |
| 27 | `e5e6` | Re6 | `3.2(2)` | 3 | `g8f7` (Kf7) | `8/5k2/4R3/5K2/8/8/8/8 w - - 27 28` |
| 28 | `f5e5` | Ke5 | `3.3` | 3 | `f7g8` (Kg8) | `6k1/8/4R3/4K3/8/8/8/8 w - - 28 29` |
| 29 | `e6f6` | Rf6 | `3.1` | 3 | `g8h8` (Kh8) | `7k/8/5R2/4K3/8/8/8/8 w - - 29 30` |
| 30 | `e5f5` | Kf5 | `3.4` | 3 | `h8g7` (Kg7) | `8/6k1/5R2/5K2/8/8/8/8 w - - 30 31` |
| 31 | `f5g5` | Kg5 | `3.3` | 3 | `g7h8` (Kh8) | `7k/8/5R2/6K1/8/8/8/8 w - - 31 32` |
| 32 | `f6g6` | Rg6 | `3.1` | 3 | `h8h7` (Kh7) | `8/7k/6R1/6K1/8/8/8/8 w - - 32 33` |
| 33 | `g5f6` | Kf6 | `4.F4` | 4 | `h7h8` (Kh8) | `7k/8/6R1/5K2/8/8/8/8 w - - 33 34` |
| 34 | `f6f7` | Kf7 | `4.F2` | 4 | `h8h7` (Kh7) | `8/5K1k/6R1/8/8/8/8/8 w - - 34 35` |
| 35 | `g6f6` | Rf6 | `5.F2` | 5 | `h7h8` (Kh8) | `7k/5K2/5R2/8/8/8/8/8 w - - 35 36` |
| 36 | `f6h6#` | Rh6# | `5.F2(2)` | 5 | — (Checkmate) | `7k/5K2/7R/8/8/8/8/8 b - - 36 36` |

### 3.2 Companion Longest Game Comparison
The companion game `/work/companion/games/krk-quarter-illustrated-longest.pgn` begins from `7R/8/8/8/8/4k3/8/1K6 w - - 0 1` and also finishes on move 36 with `36. Rf8#`. Both lines achieve the exact same maximum of **36 White moves**.

---

## 4. Result Files Verification

Both output files were generated during the exhaustive run and validated against `/work/prompt.md`:

1. **`per-start.tsv`**:
   - Location: `/work/independent-results/per-start.tsv` (SHA256: `fff85ba7a4d7d96182afb2c7b0a00b83e0092437cbb725e79b72ceb5c19e4949`).
   - Line count: Exactly **175,168 lines**.
   - Format: Three tab-separated fields per line (`FEN<TAB>L<TAB>moves`).
   - Data verification: Every line contains a valid positive integer $L \in [1, 36]$ and a space-separated list of permitted UCI moves. Zero lines contain `-`.
   - Exact sum of $L(s)$: **4,363,236**.
   - Exact mean: $\frac{4,363,236}{175,168} = \mathbf{24.908864633}$ (rounded to nine decimal places with `ROUND_HALF_UP`).

2. **`reached.tsv`**:
   - Location: `/work/independent-results/reached.tsv` (SHA256: `c2cb2ae2e4a9d7b172820dedae30f85304663c6959584b3da61e4cee943389f1`).
   - Line count: Exactly **175,168 lines**.
   - Format: Two tab-separated fields per line (`FEN<TAB>move:rule move:rule ...`).
   - Multi-rule verification: For boards where multiple rules select moves (e.g. `8/8/8/2R5/8/K7/8/k7 w - - 0 1`), all permitted choices and their selecting rule numbers are listed (e.g. `c5c1:1.1 c5c1:2.1`).

---

## 5. Reproduction Commands

To reproduce this exhaustive measurement and generate identical TSV outputs from scratch:

```bash
python3 /work/verify_krk_v3.py --full-run
```

To run the pre-run standalone control suite and companion audit checks:

```bash
python3 /work/test_controls_v3.py
python3 /work/verify_krk_v3.py --check-companion
```
