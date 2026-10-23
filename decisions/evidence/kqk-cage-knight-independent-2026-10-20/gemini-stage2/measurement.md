# Exhaustive Measurement of Frozen Implementation: KQK cage-knight

## 1. Frozen Stage-1 Artifacts and SHA-256 Identities

Before running any measurement, the Stage-1 inputs and artifacts in `C:\temp\agy-kqk-cage-knight` were verified and kept completely unchanged:

| File | Role | SHA-256 |
| --- | --- | --- |
| [`instructions.md`](file:///C:/temp/agy-kqk-cage-knight/instructions.md) | Supplied method instructions | `82B8EA6D6DF616AB83E97EEDF3A1F8A810569885E44A53A9B7E52CB788D934BB` |
| [`prompt.md`](file:///C:/temp/agy-kqk-cage-knight/prompt.md) | Stage-1 prompt | `B48A2B9A9FBE33417E109FDEA2C7A152AA708412E842FBA28F0EB2987C19669A` |
| [`reading.md`](file:///C:/temp/agy-kqk-cage-knight/reading.md) | Frozen Stage-1 reading | `E2041B6E8ED89E7AC55511D10426A24A6D6E07885ABBD4004ADD3BF0C5BCAB0F` |
| [`kqk_cage_knight.py`](file:///C:/temp/agy-kqk-cage-knight/kqk_cage_knight.py) | Frozen Stage-1 method implementation | `E53E96AA0B32BAB63F642703ED0E8C91B435434EBEF00577A1C0EC9EAFF7F97A` |
| [`access.md`](file:///C:/temp/agy-kqk-cage-knight/access.md) | Frozen Stage-1 access record | `CCC05263F5660942B216C71100A22558FC488937B6936D442A8BFBDA73102FBC` |

### Measurement Harness Versions and Run Provenance

Every version of the measurement harness was hashed before execution, and all prior versions and their stdout logs are preserved:

| Harness Version | File | Pre-Run SHA-256 | Log File | Start / End Timestamp | Exit Code | Notes |
| --- | --- | --- | --- | --- | --- | --- |
| **v1** | [`measure_kqk_v1.py`](file:///C:/temp/agy-kqk-cage-knight/measure_kqk_v1.py) | `F2FA95AF517EA380097334DD6B4B15800D55312E5D9686D1F470CF665B46E3E8` | [`measurement_run_v1.log`](file:///C:/temp/agy-kqk-cage-knight/measurement_run_v1.log) | `2026-10-20T19:38:41.649595+02:00` | `1` | Stopped at Control 1 (`d6d8` in synthetic control FEN `k1K5/8/3Q4/8/8/8/8/8 w - - 0 1` was blocked from giving check to `a8` by `WK` on `c8`, causing stalemate instead of mate in 1). |
| **v2** | [`measure_kqk_v2.py`](file:///C:/temp/agy-kqk-cage-knight/measure_kqk_v2.py) | `B4216DC013ADAAFAF62C6E6C903F93FFA65020DCBCE0949B58E46AFC4A160503` | [`measurement_run_v2.log`](file:///C:/temp/agy-kqk-cage-knight/measurement_run_v2.log) | `2026-10-20T19:39:56.735349+02:00` | `1` | Stopped at Control 1 (`d6b7` from `d6` in synthetic control was a knight jump rather than a legal queen move). |
| **v3 (Final)** | [`measure_kqk.py`](file:///C:/temp/agy-kqk-cage-knight/measure_kqk.py) | `A066916F600B1E01A4C84DF1017DB078485643AD30589D51CFE0CB5844CDD191` | [`measurement_run.log`](file:///C:/temp/agy-kqk-cage-knight/measurement_run.log) | `2026-10-20T19:41:28.061628+02:00` to `2026-10-20T19:42:31.458701+02:00` | `0` | All 9 synthetic controls and full-domain measurement completed (`measurement_summary.json`). |

- **Command used to produce the full result:**
  ```powershell
  python C:\temp\agy-kqk-cage-knight\measure_kqk.py | Tee-Object -FilePath C:\temp\agy-kqk-cage-knight\measurement_run.log; exit $LASTEXITCODE
  ```
- **Machine-readable output:** [`measurement_summary.json`](file:///C:/temp/agy-kqk-cage-knight/measurement_summary.json)

---

## 2. Independent Derivation of Legal Starting Positions

We enumerate all ordered triples of distinct squares $(\text{WK}, \text{WQ}, \text{BK})$ on the 64-square board with White to move, half-move clock `0`, no castling rights (`-`), and no en-passant square (`-`):

1. **Ordered triples of distinct squares:**
   $$64 \times 63 \times 62 = 249,984$$
2. **Exclude adjacent kings ($\text{king\_distance}(\text{WK}, \text{BK}) = 1$):**
   - $\text{WK}$ on 4 corners (3 adjacent squares each): $4 \times 3 = 12$ pairs
   - $\text{WK}$ on 24 non-corner edge squares (5 adjacent squares each): $24 \times 5 = 120$ pairs
   - $\text{WK}$ on 36 interior squares (8 adjacent squares each): $36 \times 8 = 288$ pairs
   - Total adjacent king pairs: $12 + 120 + 288 = 420$ pairs ($\times 62$ queen squares $= 26,040$ triples)
   - Remaining triples with non-adjacent kings:
     $$(64 \times 63 - 420) \times 62 = 3,612 \times 62 = 223,944$$
3. **Exclude positions where Black's king is already in check on White's turn:**
   - Removing the $79,436$ triples in which White's queen attacks Black's king along a rank, file, or diagonal without White's king interposed leaves:
     $$223,944 - 79,436 = \mathbf{144,508} \text{ legal White-to-move KQK starting positions.}$$

---

## 3. Synthetic Harness Controls

Before evaluating the domain, [`run_harness_controls`](file:///C:/temp/agy-kqk-cage-knight/measure_kqk.py#L210-L412) tested [`evaluate_start_with_history`](file:///C:/temp/agy-kqk-cage-knight/measure_kqk.py#L86-L207) on 9 synthetic controls (using test positions `k1K5/2Q5/8/8/8/8/8/8 w - - 0 1`, `k7/3Q4/1K6/8/8/8/8/8 w - - 0 1`, and `k7/5Q2/1K6/8/8/8/8/8 w - - 0 1`):

| Control | Scenario Tested | Expected | Observed Result |
| --- | --- | --- | --- |
| `1_success_tied_mates` | Two tied White moves (`Qc7-b7#`, `Qc7-b8#`) that both checkmate | `success=True, L=1` | `success=True, L=1, failures=[]` |
| `2_failing_tied_branch_not_hidden` | Tied choice where `Qc7-b7#` mates but `Qc7-b6` stalemates | `success=False, stalemate` | `success=False, L=None, failures=['stalemate']` |
| `3_missing_move` | Selector returns empty candidate list `[]` | `success=False, no_or_illegal_move` | `success=False, L=None, failures=['no_or_illegal_move']` |
| `4_queen_loss_branch` | Tied choice where `Qc7-b7#` mates but `Qc7-a7+` loses queen to `...Kxa7` | `success=False, queen_captured` | `success=False, L=None, failures=['queen_captured']` |
| `5_state_cycle` | Loop repeating `(board, SAME_MODE)` (`Qd7-e7 Kb8 Qe7-d7 Ka8`) | `success=False, state_cycle` | `success=False, L=None, failures=['state_cycle']` |
| `6a_white_2nd_occurrence_distinct_state_succeeds` | White board recurs a **2nd time** across distinct states (`STATE_1 -> STATE_2 -> STATE_3`), then mates (`Qb7#`) | `success=True, L=3, 2nd_occ_W=True, 3fold_W=False` | `success=True, L=3, 2nd_occ_W=True, 3fold_W=False, failures=[]` |
| `6b_white_3rd_occurrence_distinct_state_fails` | White board recurs a **3rd time** (claimable threefold repetition) across 5 distinct states (`STATE_1..STATE_5`) without repeating any `(board, state)` pair | `success=False, 3fold_W=True, threefold_repetition` | `success=False, L=None, 2nd_occ_W=True, 3fold_W=True, failures=['threefold_repetition']` |
| `7a_black_2nd_occurrence_distinct_state_succeeds` | Black-to-move board recurs a **2nd time** across distinct states (`B_1 != B_3`), then White mates (`Qb7#`) | `success=True, L=4, 2nd_occ_B=True, 3fold_B=False` | `success=True, L=4, 2nd_occ_B=True, 3fold_B=False, failures=[]` |
| `7b_black_3rd_occurrence_distinct_state_fails` | Black-to-move board recurs a **3rd time** (claimable threefold repetition) across distinct states (`B_1, B_3, B_5`) without repeating any `(board, state)` pair | `success=False, 3fold_B=True, threefold_repetition` | `success=False, L=None, 2nd_occ_B=True, 3fold_B=True, failures=['threefold_repetition']` |

---

## 4. Full-Domain Measurement Results (`measure_kqk.py` v3)

The frozen Stage-1 implementation ([`kqk_cage_knight.py`](file:///C:/temp/agy-kqk-cage-knight/kqk_cage_knight.py)) was evaluated exhaustively across all **144,508** legal starting positions, expanding every permitted White candidate move (including all tied choices) and every legal Black reply while preserving the full `MethodState` (`START`, `PROCEED_P2`, `AFTER_C2`, `CONT_C1`, `PROCEED_P3`, `CONT_K1`, `PROCEED_P4`, `CONT_F1`, `CONT_M1`).

| Indicator | Result |
| --- | --- |
| Legal starting positions examined | `144,508` |
| Starts that mate under every choice and reply | `144,508` (100.0%) |
| Maximum $L(s)$ across all starts | `33` White moves |
| Mean $L(s)$, weighting each starting position once | `15.516843` (`2,242,308 / 144,508` = `560,577 / 36,127` White moves) |
| Failure types and number of affected starts | `0` across all categories (`no_or_illegal_move`: 0, `stalemate`: 0, `queen_captured`: 0, `state_cycle`: 0, `threefold_repetition`: 0, `fifty_move_limit`: 0) |
| Exhaustive run and draw checks complete? | **Yes** — 100% of starts, branches, fifty-move limit checks ($\max L(s) = 33 \le 50$), state-cycle checks, and actual board-history repetition checks on both White and Black turns across all method states completed. |

### Graph and Board-History Repetition Findings
- **Reachable state space:** `288,792` White `(wk, wq, bk, mode)` state nodes and `111,372` Black `(wk, wq, bk, mode)` state nodes.
- **State cycles:** `0`. The reachable state transition graph is a strict Directed Acyclic Graph (DAG).
- **Board-history repetitions across distinct method states (on both turns):**
  - Second occurrences of the same White-to-move board `(wk, wq, bk, WHITE)` along any game trajectory: **`0`**
  - Second occurrences of the same Black-to-move board `(wk, wq, bk, BLACK)` along any game trajectory: **`0`**
  - Claimable threefold repetitions (3rd occurrences) on either turn: **`0`**
  - Every permitted game trajectory is strictly board-acyclic on both White's turn and Black's turn: no board position ever occurs even a second time within a game.

---

## 5. Distributions

### Initial Selecting Rule Across the 144,508 Legal Starts

| Phase | Rule | Number of Starts | Percentage |
| --- | --- | ---: | ---: |
| Phase 0 | `Z1` (Corner opposition) | 376 | 0.26% |
| Phase 1 | `C1` (Build a valid cage) | 73,692 | 51.00% |
| Phase 1 | `C2` (Reach an empty edge line) | 168 | 0.12% |
| Phase 1 | `C3` (Reach a corner) | 328 | 0.23% |
| Phase 2 | `K1` (Bring the queen to knight distance) | 47,048 | 32.56% |
| Phase 2 | `K2` (Move a wall next to Black) | 9,056 | 6.27% |
| Phase 2 | `K3` (Create the final cage) | 1,600 | 1.11% |
| Phase 3 | `F1` (Corner finish) | 0 | 0.00% |
| Phase 3 | `F2` (Invert) | 2,304 | 1.59% |
| Phase 3 | `F3` (Follow) | 8,128 | 5.62% |
| Phase 3 | `F4` (King march) | 920 | 0.64% |
| Phase 4 | `M1` (Reach the support mating square) | 872 | 0.60% |
| Phase 4 | `M2` (Mate) | 16 | 0.01% |
| **Total** | | **144,508** | **100.00%** |

*(Note: `F1` is never selected on move 1 because when Black's king starts in a corner, the two squares at knight distance from the corner form $2\times 3$ or $3\times 2$ cages of size $6$, which are not valid cages of size $>6$; `F1` is instead used inside Phase 3 after Black steps into a corner.)*

### Distribution of Longest Mating Line $L(s)$ Across All 144,508 Starts

| $L(s)$ (White moves) | Starts | $L(s)$ (White moves) | Starts | $L(s)$ (White moves) | Starts |
| ---: | ---: | ---: | ---: | ---: | ---: |
| **1** | 392 | **12** | 8,228 | **23** | 3,360 |
| **2** | 192 | **13** | 7,268 | **24** | 3,024 |
| **3** | 800 | **14** | 7,104 | **25** | 3,908 |
| **4** | 1,444 | **15** | 6,176 | **26** | 3,120 |
| **5** | 2,840 | **16** | 5,832 | **27** | 2,088 |
| **6** | 4,048 | **17** | 4,972 | **28** | 2,336 |
| **7** | 7,288 | **18** | 5,160 | **29** | 3,480 |
| **8** | 8,356 | **19** | 6,412 | **30** | 1,176 |
| **9** | 8,836 | **20** | 5,912 | **31** | 1,008 |
| **10** | 8,996 | **21** | 5,148 | **32** | 2,400 |
| **11** | 7,508 | **22** | 5,632 | **33** | 64 |

---

## 6. Longest-Line Example ($L(s) = 33$ White Moves)

- **Starting FEN:** `8/8/8/8/8/7Q/2k5/K7 w - - 0 1` (White: `Ka1`, `Qh3`; Black: `Kc2`)
- **Why this start reaches 33 moves:**
  1. On move 1, `Ka1` and `Kc2` block `Qh3` from forming any valid cage (`C1` fails) and `Qh3` is already on the empty `h`-file (`C2` skipped), so `C3` moves the queen to a corner (`1. Qh8 Kd3`).
  2. `2. Qh2 Ke3` (`C1`) builds a cage, and `3. Qg2 Kf4` (`K1`) establishes knight distance.
  3. In Phase 3 (`F3` and two `F4` waiting/triangulation moves `7. Kb1` and `15. Kc1`), Black forces the cage to be tightened step by step all the way across the board into the `a8` corner (`25. Qb5 Ka8`, creating the final cage `(a8, b5)` with block `a5..b8` and support mating square `c7`).
  4. On move 26 (`M1`), White's king starts at `c1`. Among the tied Chebyshev-distance-minimizing moves toward `c7`, choosing `26. Kc2`, `27. Kb3`, `28. Ka4` walks the king up to `a4` (distance 3 from `c7`), where `a5` and `b5` are inside the cage block `a5..b8`, forcing the king to sidestep `29. Kb4` before marching `30. Kc5`, `31. Kd6`, `32. Kc7` and mating with `33. Qb7#` (`M2`).

### Complete Annotated PGN

```pgn
[Event "KQK cage-knight Longest Permitted Line (L=33)"]
[Site "Exhaustive Measurement"]
[Date "2026.10.20"]
[Round "-"]
[White "KQK cage-knight Method"]
[Black "Worst-Case Legal Reply"]
[Result "1-0"]
[SetUp "1"]
[FEN "8/8/8/8/8/7Q/2k5/K7 w - - 0 1"]

1. Qh8 { [C3] candidates: Qh8, Qh1 } 1... Kd3
2. Qh2 { [C1] candidates: Qc8, Qb8, Qh2, Qb2 } 2... Ke3
3. Qg2 { [K1] candidates: Qg2 } 3... Kf4
4. Qh3 { [F3] candidates: Qh3 } 4... Ke5
5. Qf3 { [F3] candidates: Qg4, Qf3 } 5... Kd4
6. Qe2 { [F3] candidates: Qe2 } 6... Kc3
7. Kb1 { [F4] candidates: Kb1 } 7... Kd4
8. Qf3 { [F3] candidates: Qf3 } 8... Ke5
9. Qg4 { [F3] candidates: Qg4 } 9... Kf6
10. Qh5 { [F3] candidates: Qh5 } 10... Ke7
11. Qf5 { [F3] candidates: Qg6, Qf5 } 11... Kd6
12. Qe4 { [F3] candidates: Qe4 } 12... Kc5
13. Qd3 { [F3] candidates: Qd3 } 13... Kb4
14. Qc2 { [F3] candidates: Qc2 } 14... Ka3
15. Kc1 { [F4] candidates: Kc1, Ka1 } 15... Kb4
16. Qd3 { [F3] candidates: Qd3 } 16... Kc5
17. Qe4 { [F3] candidates: Qe4 } 17... Kd6
18. Qf5 { [F3] candidates: Qf5 } 18... Ke7
19. Qg6 { [F3] candidates: Qg6 } 19... Kd8
20. Qe6 { [F3] candidates: Qf7, Qe6 } 20... Kc7
21. Qd5 { [F3] candidates: Qd5 } 21... Kc8
22. Qd6 { [F3] candidates: Qd6 } 22... Kb7
23. Qc5 { [F3] candidates: Qc5 } 23... Kb8
24. Qc6 { [F3] candidates: Qc6 } 24... Ka7
25. Qb5 { [F3] candidates: Qb5 } 25... Ka8
26. Kc2 { [M1] candidates: Kd2, Kc2, Kb2 } 26... Ka7
27. Kb3 { [M1] candidates: Kd3, Kc3, Kb3 } 27... Ka8
28. Ka4 { [M1] candidates: Kc4, Kb4, Ka4 } 28... Ka7
29. Kb4 { [M1] candidates: Kb4 } 29... Ka8
30. Kc5 { [M1] candidates: Kc5 } 30... Ka7
31. Kd6 { [M1] candidates: Kd6, Kc6 } 31... Ka8
32. Kc7 { [M1] candidates: Kc7 } 32... Ka7
33. Qb7# { [M2] candidates: Qb7# } 1-0
```

---

## 7. Note on Alternative Readings Listed in `reading.md`

In [`reading.md`](file:///C:/temp/agy-kqk-cage-knight/reading.md), only one interpretive choice required resolution during implementation: whether [`has_final_cage`](file:///C:/temp/agy-kqk-cage-knight/kqk_cage_knight.py#L116-L127) requires Black's king to occupy one of the two confined squares (`bk_sq in confined_squares`, as implemented in the frozen code) vs. checking only whether `(corner, wq_sq)` appears in the 8-row table without checking `bk_sq`. Under that alternative table-only reading, 40 starting positions where Black's king starts on the third square of a cage-lock strip (e.g. `BK=c1, WQ=d2` for corner `a1`) would be misclassified as already in Phase 4 on move 1 (causing unguarded queens on `d2` to be captured by `...Kxd2` when `M1` moves the White king). The frozen implementation (`bk_sq in confined_squares`) has zero failures across all 144,508 legal starting positions.
