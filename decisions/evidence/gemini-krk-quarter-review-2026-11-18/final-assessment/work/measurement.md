# Exhaustive Independent Measurement Results: KRK Quarter-Board

> Scope: Exhaustive evaluation of the unchanged frozen Stage-1 selector [krk_quarter_board.py](file:///work/krk_quarter_board.py) by the unchanged frozen harness [measure_krk.py](file:///work/measure_krk.py), executed by the coordinator under a network-disabled Ubuntu environment with a 6 GiB (`6,442,450,944`-byte) virtual address-space limit. No author source, author results, or prior reviews were consulted.

---

## 1. Provenance, Frozen Hashes, and Execution Metadata

### Frozen Input and Source Identities (SHA-256)

| File | Role | SHA-256 |
| --- | --- | --- |
| [instructions.md](file:///work/instructions.md) | Supplied method instructions | `f7ad8b6a63afa682c2b9ea5a4dd536a881d395e58f4de4cccc4f45de618c95ff` |
| [prompt.md](file:///work/prompt.md) | Stage-1 prompt | `6922b10c40bffc8dcaa8bfdae47ef19c3595f88b384ace4ea13166f19551661e` |
| [02-measure.md](file:///work/02-measure.md) | Stage-2 measurement prompt | `c4fd389bb17b552310e4b011b7a906568bccb49c4fedc9c62394c0fb0e225ba5` |
| [reading.md](file:///work/reading.md) | Frozen Stage-1 literal reading | `3493d07600a346365c81c72d1e109b1789b06c7f20bf2481ff645ce18c0ac075` |
| [reading-addendum.md](file:///work/reading-addendum.md) | Frozen Stage-1 addendum | `bee9155d8863bce60f87b9f3381ad5295efee8377a2d6b6b981b6c3ad48fa840` |
| [krk_quarter_board.py](file:///work/krk_quarter_board.py) | Frozen Stage-1 method selector | `5d295d08b4e3a2120ea5b628781090ef58c31e0dddd8f8433b74f6131864626d` |
| [measure_krk.py](file:///work/measure_krk.py) | Frozen exhaustive measurement harness | `70b166f2f7995c99f3d20ae428b14b12b9dc247ecb4d60cda12300c33185f759` |
| [test_measure_controls.py](file:///work/test_measure_controls.py) | Frozen 11-control verification suite | `fb5caa6bc01ba205be9285ccb64ddf35dbe547eb2c3cd2634cc4d630382d4ec7` |

### Coordinator Execution Summary

- **Source commit / snapshot:** `4354d8b4ec63f294ecb69842224e5fcee12ad1d2` (`measurement-source`, `source_unchanged: true`, `source_reconstructed_verified: true`)
- **Environment:** Ubuntu WSL, network/PID/filesystem isolated (`bwrap`), no credential/profile mounts, `address_space_limit_bytes = 6442450944` (6 GiB)
- **Control rerun (`frozen-controls`):**
  - Command: `python3 -u test_measure_controls.py`
  - Started / Finished (UTC): `2026-11-18T13:28:09.495069+00:00` → `2026-11-18T13:28:12.584603+00:00`
  - Exit code: `0`, stderr: `0` bytes; **all 11 controls passed** ([stdout.log](file:///work/independent-results/frozen-controls/stdout.log), [status.json](file:///work/independent-results/frozen-controls/status.json)).
- **Full-domain measurement (`full-independent`):**
  - Command: `python3 -u measure_krk.py --mode full --summary /work/measurement-summary.json --per-start-jsonl /work/per-start-records.jsonl --log /work/measurement-progress.log --progress-every 2000 --max-trans-cache 400000 --max-memo-cache 900000`
  - Started / Finished (UTC): `2026-11-18T13:28:23.248926+00:00` → `2026-11-18T13:43:06.119647+00:00` (`elapsed_seconds = 882.8706`, container finished `13:43:07.113326Z`)
  - Exit code: `0`, stderr: `0` bytes, peak RSS: `1,274.61 MiB`
  - Preserved original outputs under `/work/independent-results/full-independent/`:
    - [measurement-summary.json](file:///work/independent-results/full-independent/work/measurement-summary.json) (`sha256: 46c69046c78089571a14c752f90574fc60304385482256f831e6a2e5ac071d18`)
    - [per-start-records.jsonl.gz](file:///work/independent-results/full-independent/work/per-start-records.jsonl.gz) (`raw_sha256: 1e06aae5ced869d1364e24c836ee225a8310607bf5177056b98f1f087d00c5bc`, `stored_sha256: 68529e27ae2ab835ebaa41bbd31a41310ff2a802575edc388cddb8f07299ab0d`)
    - [stdout.log](file:///work/independent-results/full-independent/stdout.log) / [measurement-progress.log](file:///work/independent-results/full-independent/work/measurement-progress.log) (`sha256: d933df8f9c2a0564e7a98636aa29139f388b8d555929b8bb7b79c309e8365b7b`)
  - Cache telemetry: `28` distinct canonical method states interned; `288,928` `(board, state)` transitions evaluated; `12,586,074` transition hits; `128,908,836` memo hits; `12,585,623` prefix-overlap exact-DFS fallbacks; `0` 50-move boundary fallbacks; **`0` transition evictions and `0` memo evictions** (the entire reachable graph fit comfortably in memory with peak RSS `1,274.61 MiB`).

---

## 2. Main Measurement Indicators

All summary figures were independently cross-checked against all `175,168` rows of [per-start-records.jsonl.gz](file:///work/independent-results/full-independent/work/per-start-records.jsonl.gz) by [replay-independent.py](file:///work/replay-independent.py) (results in [replay-independent.json](file:///work/replay-independent.json), `matches_measurement_summary = true`).

| Indicator | Result |
| --- | --- |
| Legal starting positions examined | `175,168` (all legal KRK White-to-move positions, halfmove clock 0, no castling, no en-passant; derived independently and verified unique in `per-start-records.jsonl.gz`) |
| Starts that mate under every choice and reply | `175,168` (`100%`; `0` failing starts; `175,168` with every checkmate explicitly authorized by the selecting rule) |
| Maximum `L(s)` across all starts | `36` White moves (`1,096` starts achieve `L(s) = 36`; minimum `L(s) = 1` on `344` starts; strictly below the stated 50-White-move bound) |
| Mean `L(s)`, weighting each starting position once | Exact integer sum `4,363,236` / denominator `175,168` = reduced rational **`1,090,809 / 43,792`** ≈ **`24.9088646328`** White moves |
| Failure types and number of affected starts | `0` total failing starts (`instruction_gap: 0`, `illegal_move: 0`, `stalemate: 0`, `rook_captured: 0`, `fifty_move_draw: 0`, `threefold_repetition_white: 0`, `threefold_repetition_black: 0`, `state_cycle: 0`, `mate_claim_failed: 0`) |
| DEEP RED instruction/continuation mismatches and affected starts | `0` (`deep_red_continuation_checkmate: 0`, `deep_red_continuation_stalemate: 0`, `deep_red_continuation_no_reply: 0`, `deep_red_mate_claim_failed: 0`, `deep_red_rook_captured: 0`, `exit_state_mismatch: 0`) |
| One-move claim violations, rules and affected starts | `0` (`star_violation_zero: 0`, `star_violation_multi: 0`; affected rules: none) |
| Instruction-gap results, rules and affected starts | `0` (affected rules: none) |
| Exhaustive run and draw checks complete? | **Yes** — all 175,168 starts examined; stalemate, rook capture, `(board, state)` cycle, claimable threefold repetition on both White's and Black's turns across distinct method memories (distinguishing twofold from threefold), 50-move limit (`hmc >= 100`), all permitted White candidate variants, and all legal Black replies all checked (`true`). |

### Exact Distribution of `L(s)` Across All `175,168` Starts

From streaming [per-start-records.jsonl.gz](file:///work/independent-results/full-independent/work/per-start-records.jsonl.gz):

| `L(s)` | Starts | `L(s)` | Starts | `L(s)` | Starts | `L(s)` | Starts |
| --- | ---: | --- | ---: | --- | ---: | --- | ---: |
| 1 | 344 | 10 | 1,588 | 19 | 4,864 | 28 | 15,496 |
| 2 | 64 | 11 | 1,860 | 20 | 4,072 | 29 | 7,700 |
| 3 | 264 | 12 | 2,416 | 21 | 8,804 | 30 | 9,948 |
| 4 | 136 | 13 | 2,508 | 22 | 8,384 | 31 | 12,412 |
| 5 | 408 | 14 | 2,328 | 23 | 5,340 | 32 | 6,304 |
| 6 | 532 | 15 | 3,576 | 24 | 10,968 | 33 | 5,864 |
| 7 | 796 | 16 | 2,512 | 25 | 11,552 | 34 | 9,912 |
| 8 | 888 | 17 | 2,828 | 26 | 5,860 | 35 | 4,376 |
| 9 | 1,420 | 18 | 6,284 | 27 | 11,464 | 36 | 1,096 |

Exact check: $\sum_{L=1}^{36} \text{count}(L) = 175,168$ and $\sum_{L=1}^{36} L \cdot \text{count}(L) = 4,363,236$.

---

## 3. Longest-Line Witness (`L = 36`) and Independent Replay

- **Starting FEN:** `8/8/8/8/8/4R3/8/1K1k4 w - - 0 1` (one of `1,096` starts achieving `L(s) = 36`)
- **Final FEN:** `7k/5K2/7R/8/8/8/8/8 b - - 71 36` (authorized checkmate under `5.F2.2`, halfmove clock `71`)
- **PGN with selecting rule for each White move:**

```pgn
[SetUp "1"]
[FEN "8/8/8/8/8/4R3/8/1K1k4 w - - 0 1"]

1. Ra3 {1.4} Kd2 2. Ra1 {1.3} Kc3 3. Ra2 {2.2} Kb3 4. Ka1 {3.3} Kc4 5. Rb2 {3.1} Kd4 6. Kb1 {3.4} Kc3 7. Kc1 {3.3} Kc4 8. Kc2 {3.2.1} Kd5 9. Rb3 {3.2.2} Kc4 10. Kb2 {3.3} Kd5 11. Rc3 {3.1} Ke5 12. Kc2 {3.4} Kd4 13. Kd2 {3.3} Kd5 14. Kd3 {3.2.1} Ke6 15. Rc4 {3.2.2} Kd5 16. Kc3 {3.3} Ke6 17. Rd4 {3.1} Kf6 18. Kd3 {3.4} Ke5 19. Ke3 {3.3} Ke6 20. Ke4 {3.2.1} Kf7 21. Rd5 {3.2.2} Ke6 22. Kd4 {3.3} Kf7 23. Re5 {3.1} Kg7 24. Ke4 {3.4} Kf6 25. Kf4 {3.3} Kf7 26. Kf5 {3.2.1} Kg8 27. Re6 {3.2.2} Kf7 28. Ke5 {3.3} Kg8 29. Rf6 {3.1} Kh8 30. Kf5 {3.4} Kg7 31. Kg5 {3.3} Kh8 32. Rg6 {3.1} Kh7 33. Kf6 {4.F4} Kh8 34. Kf7 {4.F2} Kh7 35. Rf6 {5.F2.1} Kh8 36. Rh6# {5.F2.2}
```

- **Independent replay verification:** Replayed via [replay-independent.py](file:///work/replay-independent.py) (output saved in [replay-independent.json](file:///work/replay-independent.json)) using the frozen [krk_quarter_board.py](file:///work/krk_quarter_board.py) and `python-chess`:
  - `verified_ok = true`, `errors = []`, `replayed_white_moves = 36`, `final_is_checkmate = true`, `checkmate_authorized = true`, `final_halfmove_clock = 71`.
  - Every recorded FEN, input `MethodState`, active `MethodState`, selecting rule, `(*)` claim flag, permitted White choice, continuation string, legal Black reply, and post-Black next state matched exactly across all 36 moves.
  - Permitted tied White choices occurred on 7 moves of this line: move 1 (`1.4`: chose `e3a3` of `['e3c3', 'e3b3', 'e3a3']`), move 2 (`1.3`: chose `a3a1` of `['a3a2', 'a3a1']`), and moves 6, 12, 18, 24, 30 (`3.4`: two approach moves each). Every other White move (`29` of `36`) was unique.
  - No board position repeated on either side's turn (`max_white_turn_board_occurrences = 1`, `max_black_turn_board_occurrences = 1`).
  - **Scope of replay:** Replaying this witness verifies that this specific 36-move line is a legal, rule-compliant, authorized mating line (establishing `L(s) >= 36` for that start). Universality over all `175,168` starts and the exact upper bound `max L(s) = 36` come from the complete exhaustive measurement run and its per-start records, not from the witness replay alone.

---

## 4. Limitations and Untested Claims

1. **Human usability is untested:** Exhaustive AI/code execution confirms mathematical soundness of the literal reading over all `175,168` starts, but provides **zero evidence** about human learnability, recall accuracy, or over-the-board usability.
2. **Non-zero starting halfmove clocks and non-standard KRK setups:** Per [instructions.md](file:///work/instructions.md) (lines 7–8) and [02-measure.md](file:///work/02-measure.md) (line 10), measurement assumes starting `halfmove_clock = 0`, no castling rights, and no en-passant square. Starting with a non-zero halfmove clock (e.g., `hmc >= 29`, where `36` White moves would exceed 50 full moves) is outside the stated premise and was not measured.
3. **What the summary/harness does not record:**
   - The summary confirms zero *claimable threefold* repetitions on either turn, but does **not** count how many paths contained harmless *twofold* board occurrences (only that none reached threefold, and that the longest witness had max occurrence `1`).
   - The summary confirms `0` `instruction_gap` / `DEEP_RED` / `STAR_VIOLATION` events, and records `288,928` evaluated `(board, state)` transitions, but does **not** report per-rule firing frequencies across the full graph (so it does not by itself report how often each individual rule fired or whether some rule branch — such as a diagonal connection in `2.3` or a `3.4` single-move diagnostic — was never reached vs. reached without failing; note `3.4_NOTE` diagnostics in `krk_quarter_board.py` were not aggregated by `measure_krk.py`).
   - Exact agreement rests on the correctness of our frozen literal reading (`krk_quarter_board.py`), the harness (`measure_krk.py`), and `python-chess 1.11.2`; alternative readings of any wording point were not run as separate full sweeps (since no competing reading actually altered any reachable decision in our implementation — see [independent-measurement-assessment.md](file:///work/independent-measurement-assessment.md)).
4. **No author comparison yet:** Author code, author measurements, and prior reviews have not been seen; cross-checking our independent `175,168`, `4,363,236 / 175,168`, and `max L = 36` against the author's work belongs to a later stage after these artifacts are frozen.
