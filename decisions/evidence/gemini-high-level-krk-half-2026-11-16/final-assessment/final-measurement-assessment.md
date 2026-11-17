# Final Measurement Assessment and High-Level Review Verdict (`final-measurement-assessment.md`)

## 1. Executive Summary & Final Verdicts on the Four Tasks of `prompt.md`

Using our frozen independent implementation ([krk_method.py](file:///work/krk_method.py)) and audited verification engine ([run_enumeration_v2.py](file:///work/run_enumeration_v2.py)), executed unchanged by the coordinator in an isolated network-disabled workspace with outputs supplied in `/work/independent-results/`, we reach the following final verdicts on the four tasks defined in [prompt.md](file:///work/prompt.md):

1. **Task 1 (Implement the method):** **Complete and verified.**
   - [krk_method.py](file:///work/krk_method.py) implements the authoritative "Definitions", "How to follow the instructions", and "Playing instructions" of [method.md](file:///work/method.md) directly from the text, using `/work/chess` (`python-chess 1.11.2`) solely for legal move generation and checkmate/stalemate detection, with no engine, tablebase, or silent gap repair.
   - It reproduces 34/34 worked examples and 8/8 inline prose examples in [method.md](file:///work/method.md) and 9/9 annotated PGN games in `/work/companion/games/`.
2. **Task 2 (Measure every game the method permits):** **Complete; 100% of legal starting positions succeed.**
   - Across all **175,168** legal KRK starting positions with White to move and half-move clock zero, **all 175,168 starts (100%)** end in checkmate within at most **37 White moves** (well within the 50-move / 100-halfmove-clock bound) under every permitted White choice and every legal Black reply.
   - There are **0 failures** of any kind (`0` stalemates, `0` rook losses, `0` illegal or missing moves, `0` instruction gaps, `0` one-move `(*)` rule violations, `0` continuation-rule premature endings, `0` cycles, and `0` threefold repetitions).
3. **Task 3 (Check the companion):** **Complete; all moves, rules, phases, and SVG diagrams are accurate, with minor caption and coverage findings.**
   - All 9 PGN games (39 White moves, 30 Black replies) and all 42 SVG diagrams in `/work/companion/` are 100% consistent with the method and board geometry.
   - Three minor misleading caption statements and six coverage gaps (with concrete witness games, including the independently measured 37-move longest defence) are documented in [final-companion-review.md](file:///work/final-companion-review.md).
4. **Task 4 (Report where the instructions were not enough):** **Complete; the definitions and playing instructions are self-sufficient, unambiguous, and free of contradictions or open gaps.**
   - Our initial pre-enumeration manual observation that two Phase 1 positions (`Kg6, Rh2, kh8` under `1.1` and `Kg6, Rg1, kh8` under `1.3`) delivered checkmate on move 1 is **explicitly retracted**—both positions allow the legal Black escape `1... Kg8`, and exhaustive enumeration confirms **0** Phase 1 checkmates or stalemates across the entire state space.
   - Only optional wording and terminology-harmonization suggestions remain, documented in [final-text-gaps.md](file:///work/final-text-gaps.md).

---

## 2. Exhaustive Measurement Results (`/work/independent-results/measurement.md`)

| Indicator | Verified Result |
| --- | --- |
| **Legal starting positions examined** | `175,168` |
| **Starts that mate under every choice and reply** | `175,168` (`100.0%`) |
| **Maximum $L(s)$** | `37` White moves |
| **Mean $L(s)$, each start weighted once, to nine decimals** | `18.143610705` (`3,178,180 / 175,168 = 18.143610705151627`) |
| **States reached (board together with remembered state)** | `313,336` White-to-move states (`383,952` total states including `70,616` Black-to-move states; `175,168` distinct White boards) |
| **Failure types and number of affected starts** | `None (0 affected starts)` |
| **Instruction-gap results, rules and affected starts** | `None (0 instruction-gap results, 0 affected starts)` |
| **Rules marked as one-move rules that gave no move or several** | `None (0 rules marked with (*) gave 0 or >1 moves)` |
| **Moves that end the game under a rule whose text requires a Black reply and a continuation** | `None (0 checkmates, 0 stalemates)` |
| **Threefold repetition possible?** | `No (0 starts with threefold repetition; 240 start(s) with twofold repetition)` |
| **Exhaustive run complete?** | `Yes` |

### Cohort Breakdown (Chess Mating Success vs. Strict Continuation-Text Compliance)
Because `0` moves end the game under a rule whose text requires a Black reply and a continuation, and `0` starts fail for any reason, all three cohorts are identical:
- **All-starts cohort (`n = 175,168`):** `175,168` starts succeed, `max L(s) = 37`, `mean L(s) = 18.143610705`.
- **Successful-mating cohort (`n = 175,168`):** `max L(s) = 37`, `mean L(s) = 18.143610705`.
- **Strict continuation-text compliance cohort (`n = 175,168`):** `max L(s) = 37`, `mean L(s) = 18.143610705`.

### Dynamic Derivation of Starting Position Count
Counted directly during the $64 \times 64 \times 64$ enumeration loop in [`enumerate_legal_starts_with_stats`](file:///work/run_enumeration_v2.py#L254-L321):
- Total ordered triples of distinct squares `(wk, wr, bk)` on a 64-square board: `64 * 63 * 62 = 249,984`.
- Subtract positions with adjacent kings (`chebyshev_distance(wk, bk) == 1`):
  - `4` corner squares for `bk` yield `12` adjacent `(bk, wk)` pairs.
  - `24` non-corner edge squares for `bk` yield `120` adjacent `(bk, wk)` pairs.
  - `36` interior squares for `bk` yield `288` adjacent `(bk, wk)` pairs.
  - Total adjacent king pairs = `12 + 120 + 288 = 420` (with `62` rook squares each), removing `26,040` triples and leaving `223,944` non-adjacent triples.
- Subtract non-adjacent triples where Black's king is already in check from White's rook: `48,776` triples.
- **Total legal KRK starting positions with White to move and half-move clock zero:** `223,944 - 48,776 = 175,168`.

---

## 3. Verification of TSV Outputs and Witness Lines

### 3.1 Verification of `/work/independent-results/per-start.tsv`
- **Line count and format:** Exactly `175,168` lines; every line has 3 tab-separated fields (`FEN<TAB>L<TAB>moves`), sorted lexicographically by `FEN` with `175,168` unique legal FENs (`... w - - 0 1`).
- **Values:** Zero `-` (failed) entries and zero empty move lists.
  - Minimum $L(s) = 1$ (`168` starting positions mate on move 1 via `2.R4` or `2.F4`).
  - Maximum $L(s) = 37$ (`60` starting positions have $L(s) = 37$).
  - Sum of $L(s)$ across all `175,168` starts = `3,178,180`, giving $\text{Mean } L(s) = 3,178,180 / 175,168 = 18.143610705151627$ (`18.143610705` to 9 decimal places).

### 3.2 Verification of `/work/independent-results/reached.tsv`
- **Line count and format:** Exactly `175,168` lines; every line has 2 tab-separated fields (`FEN<TAB>move:rule ...`), matching the exact sorted FEN list of `per-start.tsv` with zero empty move sets.
- **Rule selection counts across all `175,168` boards (`211,768` total `move:rule` entries):**
  - **Phase 0:** `0.1`: `80`, `0.2`: `80` (`160` entries across `160` distinct boards; at move 1, Phase 0 applies to `56` starting positions—`28` for `0.1` and `28` for `0.2`—matching the statement in [method.md](file:///work/method.md#L296) that Phase 0 *"applies to 56 of the legal starting positions"*).
  - **Phase 1:** `1.1`: `103,664`, `1.2`: `8,224`, `1.3`: `3,344`, `1.4`: `400`.
  - **Phase 2 (exact rank/file diagonal symmetry):**
    - `2.R1`: `28,000` | `2.F1`: `28,000`
    - `2.R2`: `3,360` | `2.F2`: `3,360`
    - `2.R3`: `4,700` | `2.F3`: `4,700`
    - `2.R4`: `504` | `2.F4`: `504`
    - `2.R5`: `380` | `2.F5`: `380`
    - `2.R6`: `12,984` | `2.F6`: `12,984`
    - `2.R7`: `404` | `2.F7`: `404`
- **Boards where multiple rules select the same move under different remembered states:**
  - Exactly `224` boards in `reached.tsv` have the same UCI move selected by two different rules depending on the remembered state with which the board is reached.
  - For example, on `1k6/8/K1R5/8/8/8/8/8 w - - 0 1` (`Ka6, Rc6, kb8`), `reached.tsv` records `c6c1:1.2 c6c1:2.F5 c6c5:0.1 c6h6:1.2`: `c6c1` (`Rc1`) is selected by `1.2` when starting at `pointer=START`, and by `2.F5` (step 1 of the refusal manoeuvre) when reached at `pointer=2.F5_POST_CHECK, direction=file` after `2k5/8/KR6/8/8/8/8/8 w - - 0 1` (`1. b6c6+:2.F5 c8b8`).

### 3.3 Step-by-Step Verification of the Report's Witness Lines

1. **Twofold Repetition Witness (`240` affected starting positions, `0` threefold repetitions):**
   - **Starting FEN (move 1, `pointer=START`):** `1R6/8/8/8/8/3K4/8/2k5 w - - 0 1` (`Kd3, Rb8, kc1`).
   - **Verified replay:**
     - Move 1 (`pointer=START`): `1. b8h8:1.3` (`Rh8`, rule `1.3 Go to a corner`, since `b2` is attacked by `kc1` and unguarded by `Kd3`, and `Rb8` is already on the king-free 8th rank). Black replies `1... c1b2` (`Kb2`).
     - Move 2 (`pointer=1.1`): `2. h8c8:1.1` (`Rc8`, rule `1.1 Half cage now`, forming a depth-3 file cage on files `a–c`). Black replies `2... b2b1` (`Kb1`).
     - Move 3 (`pointer=PHASE_2_ENTER` $\rightarrow$ selects `direction=file`): `3. c8b8:2.F5` (`Rb8+`, rule `2.F5 Check with mate trap`, since depth is $3 > 2$, `Kd3` on rank 3 and `Kb1` on rank 1 are 2 files apart with `Rc8` between them). Black replies `3... b1c1` (`Kc1`, stepping out of the file cage onto `c1`).
     - **Second occurrence of starting board (move 4, `pointer=2.F5_POST_CHECK, direction=file`):** After `3... b1c1`, the board is again `1R6/8/8/8/8/3K4/8/2k5` (`Kd3, Rb8, kc1`). Because the remembered state is now `pointer=2.F5_POST_CHECK, direction=file` with no file cage remaining, White executes the 2-move refusal finish: `4. b8b7:2.F5 c1d1 5. b7b1:2.F5` (`Rb1#` checkmate on move 5). Thus the board repeats a second time, and can never repeat a third time.

2. **Longest Permitted Mating Line Witness ($L(s) = 37$ White moves):**
   - **Starting FEN (move 1, `pointer=START`):** `2R5/8/8/8/8/1k6/8/K7 w - - 0 1` (`Ka1, Rc8, kb3`).
   - **Verified replay:** Replaying all 37 White moves and 36 Black replies in `/work/independent-results/measurement.md` (line 59) from `1. c8a8:1.3 b3b4 2. a8a2:1.1 b4b3 ...` through `36. c6b6:2.R6 a8b8 37. g7g8:2.R4` confirms that every White move and rule label matches [`get_permitted_moves`](file:///work/krk_method.py#L648-L699), every Black move is legal, and `37. g7g8:2.R4` (`Rg8#`) delivers checkmate on move 37 (`1k4R1/8/1K6/8/8/8/8/8 b - - 73 37`, `halfmove_clock = 73 < 100`).

---

## 4. Retraction of Pre-Enumeration Phase-1 Checkmate Observation

In our initial pre-checkpoint reading ([reading.md](file:///work/reading.md) Section 4.3 and [text-gaps.md](file:///work/text-gaps.md) Section 2.2), we manually proposed two starting positions where we believed Phase 1 rules delivered immediate checkmate on move 1:
1. `7k/8/6K1/8/8/8/7R/8 w - - 0 1` (`Kg6, Rh2, kh8` $\rightarrow$ `1. Rh7+` under `1.1`), and
2. `7k/8/6K1/8/8/8/8/6R1 w - - 0 1` (`Kg6, Rg1, kh8` $\rightarrow$ `1. Rh1+` under `1.3`).

**Explicit Retraction:** Both initial manual witnesses are **retracted**. As caught by our bounded Control 2B-1 in [test_verification_controls.py](file:///work/test_verification_controls.py#L197-L206) and confirmed by the full exhaustive run in `/work/independent-results/measurement.md`, neither move is checkmate because Black's king on `h8` has the legal escape move `1... Kg8` (`g8` is 2 squares away from `Kg6` on `g6` and is not attacked by `Rh7` or `Rh1`). Across all `175,168` legal starts and `313,336` reachable White states, **zero** moves end the game under any rule whose text requires a Black reply and a continuation (`0` checkmates, `0` stalemates). Phase 1's stated exit state (`a half cage`) is 100% accurate.

---

## 5. Actual Execution Timing, Resource Notes, and Remaining Limitations

### 5.1 Actual Timing vs. Pre-Run Estimates
- **Correction of smoke-check figures in `verification-followup.md`:** In [verification-followup.md](file:///work/verification-followup.md#L103-L106), an earlier draft estimate (`3,120` White states / `4,361` Black states in `0.55s`) was cited for the 50-start smoke test, whereas the actual command output of `python3 /work/run_enumeration_v2.py --smoke-limit 50` explored `6,573` White states and `3,270` Black states in `3.14s`.
- **Actual full-run timing (`/work/independent-results/execution.log` and `execution-summary.json`):**
  - Started UTC: `2026-11-17T00:12:27.475273+00:00`
  - Ended UTC: `2026-11-17T00:13:23.948708+00:00`
  - **Total wall-clock time:** **`56.47 seconds`** (`44.29s` to explore all `313,336` White states and `70,616` Black states, `4.25s` for topological evaluation, `~1.0s` for the full both-turn repetition audit, and `~6.0s` to write and `fsync` `per-start.tsv`, `reached.tsv`, and `measurement.md`).
- **Memory usage note:** As recorded in `/work/independent-results/execution-summary.json`, the outer launcher's resource counter did not capture the nested worker process's peak RSS; a single point-in-time process observation during output writing recorded `630,288 KiB` (`~615.5 MiB`) RSS, which is a point observation rather than a measured peak.

### 5.2 Remaining Limitations of This Review
1. **No human usability testing:** All findings regarding how a human player might interpret captions or follow rules over the board are untried predictions, not empirical human-subject findings.
2. **Board-identity vs. move-history scope in `reached.tsv`:** As defined by [prompt.md](file:///work/prompt.md#L104-L117), `reached.tsv` aggregates all permitted `move:rule` pairs per White-to-move board across all remembered states with which that board is reached (`175,168` boards), whereas the full stateful game graph has `313,336` White `(board, MethodState)` nodes.
3. **Unchecked external reference:** Line 5 of [companion.md](file:///work/companion/companion.md#L5) mentions `Printable PDF` as plain text without a hyperlink or PDF file in `/work/companion/`.
