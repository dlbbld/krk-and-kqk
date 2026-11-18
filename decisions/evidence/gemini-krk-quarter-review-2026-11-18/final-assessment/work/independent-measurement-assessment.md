# Independent Measurement Assessment and Reconciliation

> Basis: Coordinator execution of frozen [krk_quarter_board.py](file:///work/krk_quarter_board.py) (`5d295d08...`) and frozen [measure_krk.py](file:///work/measure_krk.py) (`70b166f2...`) at commit `4354d8b4ec63f294ecb69842224e5fcee12ad1d2` ([full-independent](file:///work/independent-results/full-independent/work/measurement-summary.json) and [frozen-controls](file:///work/independent-results/frozen-controls/stdout.log)), plus independent replay of the longest witness ([replay-independent.py](file:///work/replay-independent.py), [replay-independent.json](file:///work/replay-independent.json)). No author code, author results, or prior reviews were consulted. All original files remain unchanged. No human usability is inferred and no wording changes are applied.

---

## 1. Executive Summary of Verified Scope and Numbers

- **Exact scope:** All **`175,168`** legal KRK positions with White to move, halfmove clock `0`, no castling rights, and no en-passant square, exploring every permitted White candidate variant (including tied choices) and every legal Black reply.
- **Chess-outcome success:** **`175,168 / 175,168`** starts reach checkmate under every permitted White choice and every legal Black reply (**`0`** failing starts across all 9 failure categories).
- **Exact per-start `L(s)` statistics (weighted once per start, cross-checked against all `175,168` rows of [per-start-records.jsonl.gz](file:///work/independent-results/full-independent/work/per-start-records.jsonl.gz)):**
  - Exact integer sum: **`4,363,236`**
  - Exact integer denominator: **`175,168`**
  - Minimum `L(s)`: **`1`** (`344` starts)
  - Maximum `L(s)`: **`36`** White moves (`1,096` starts) — strictly within the stated 50-White-move limit (`instructions.md` line 9)
  - Exact reduced rational mean `L(s)`: **`1,090,809 / 43,792`** (decimal **`24.9088646328`**)
- **Instruction-audit compliance (reported separately from chess success):**
  - Starts with all checkmates explicitly authorized by the selecting rule: **`175,168 / 175,168`**
  - DEEP RED instruction/continuation mismatches: **`0`** (`deep_red_continuation_checkmate: 0`, `deep_red_continuation_stalemate: 0`, `deep_red_continuation_no_reply: 0`, `deep_red_mate_claim_failed: 0`, `deep_red_rook_captured: 0`, `exit_state_mismatch: 0`)
  - One-move `(*)` claim violations: **`0`** (`star_violation_zero: 0`, `star_violation_multi: 0`)
  - Labelled instruction gaps: **`0`**
- **Draw-check completeness:** Complete (`exhaustive_domain_complete = true`; stalemate, rook capture, `(board, state)` cycle, claimable threefold board repetition on White's turn, claimable threefold board repetition on Black's turn, twofold-vs-threefold distinction, 50-move limit `hmc >= 100`, all permitted White variants, and all legal Black replies all `true`), with all 11 positive/negative controls passing in the coordinator's isolated rerun (`frozen-controls`, exit code `0`, 0 stderr bytes).
- **Execution hygiene:** `882.87 s`, peak RSS `1,274.61 MiB` (under 6 GiB `RLIMIT_AS`), `288,928` reachable `(board, state)` transitions across `28` distinct canonical method states, `0` transition evictions, `0` memo evictions, `0` stderr bytes, exit code `0`.

---

## 2. Reconciliation of All Six Original Findings (`reading.md`) and Addendum Item 5

Stable identifiers: `R-F1`–`R-F6` refer to the six numbered findings in [reading.md](file:///work/reading.md) Section 5; `RA-F5` refers to item 5 in [reading-addendum.md](file:///work/reading-addendum.md) Section 2 (which changed topic from `R-F5`).

| ID | Original Item (Source) | Exhaustive Measurement Evidence | Final Category |
| --- | --- | --- | --- |
| **`R-F1`** | Potential DEEP RED continuation mismatches (`"after any Black move"` vs. premature checkmate/stalemate/rook capture) and Phase 1–2 exit states `"or checkmate"` (`reading.md` §5.1) | `0` DEEP RED events across all `175,168` starts (`288,928` transitions): `0` unauthorized checkmates, `0` stalemates, `0` rook captures, `0` mate-claim failures, `0` phase exit-state mismatches; `175,168 / 175,168` checkmates occurred strictly at explicitly authorized mating rules (`5.R1`, `5.R2.2`, `5.F1`, `5.F2.2`, `Corner.A/B`). | **Hypothetical / unreachable concern (refuted on full domain)** |
| **`R-F2`** | Rule `2.3` assertion `"Otherwise the rook is on our king's file:"` — potential gap if reached with diagonal connection (`reading.md` §5.2) | `0` `instruction_gap` events across all `175,168` starts, even though `krk_quarter_board.py` explicitly returns `INSTRUCTION_GAP(2.3)` whenever `rank(R) != rank(WK)` and `file(R) != file(WK)`. Every diagonal connection without a valid quarter cage is resolved before `2.3` (via `2.1` or `2.2`). | **Hypothetical / unreachable concern** + **remaining editorial observation** (prose states an invariant assertion rather than an `if` condition; invariant holds exhaustively) |
| **`R-F3`** | Phase 4 `4.R4`/`4.F4` with WK already occupying `king_cage_lock_square` — undefined `"towards"` direction and `4.R1 -> 4.R2` failure (`reading.md` §5.3) | `0` `instruction_gap` events across all `175,168` starts, despite explicit `INSTRUCTION_GAP(4.R4/4.F4)` guards whenever `WK == king_cage_lock_square`. Phase 1 connection, Phase 2 2×2 exclusion, and Phase 4 entry check prevent any reachable state from entering `4.R4`/`4.F4` branch 1 on `king_cage_lock_square`. | **Hypothetical / unreachable concern (refuted on full domain)** |
| **`R-F4`** | Potential `(*)` single-move violation in `3.1` (and `4.R1`/`4.F1`) from symmetric equal-area shrinks (`reading.md` §5.4) | `0` `star_violation_multi` and `0` `star_violation_zero` across all `175,168` starts, with no tie-breaking filter in `krk_quarter_board.py`. Geometrically, WK outside the cage block cannot simultaneously guard shrink squares on both axes. | **Hypothetical / unreachable concern (refuted on full domain)** |
| **`R-F5`** | **Original Finding 5:** Phase 4 header ordering & lock-square recalculation — `"On entering this phase, determine the rook cage lock square..."` (lines 202–204) appears *before* `"Enter if: there is no target cage."` (line 208) (`reading.md` §5.5) | Under the literal reading (check `Enter if: there is no target cage` using the global **Target cage** definition from lines 69–70 first; only upon entering Phase 4 determine and freeze `rook_cage_lock_square`, `king_cage_lock_square`, and R/F branch without recalculating them), all `175,168` starts succeed with `0` gaps, `0` `(*)` violations, and `0` exit mismatches. | **Remaining editorial observation** (prose presentation order; operational meaning is clear from `"On entering this phase"` and the global definition; not a confirmed instruction defect) |
| **`R-F6`** | **Original Finding 6:** Potential edge/legality/uniqueness failures in `3.3`, `3.4`, `4.R3`/`4.F3` (omits `"along its rank [file]"`), `4.R4`/`4.F4` (`"the square"` diagonal), `Corner Task A/B`, and global pass guarantee lines 107–110 (`reading.md` §5.6) | Across all `175,168` starts (`288,928` transitions): `0` `instruction_gap`, `0` `illegal_move`, `0` `star_violation_zero`, `0` `star_violation_multi`, `0` `mate_claim_failed`. Every reached execution of `3.3`, `4.R3`/`4.F3`, `4.R4`/`4.F4`, and `Corner Task A/B` supplied a unique legal move satisfying all stated guarding, outside-cage, and mating clauses. One minor harness-reporting limitation remains for `3.4`'s `"Either move"` cardinality (see §5 below). | **Hypothetical / unreachable concerns largely refuted** (with one harness-logging limitation noted for `3.4` cardinality `== 2`) |
| **`RA-F5`** | **Addendum item 5 (topic changed from `R-F5`):** Tied-choice path sensitivity in `2.3` (`k7/2KR4/8/8/8/8/8/8 w - - 0 1`: `d7d6` → 3 moves vs. `d7d8` → 14 moves) (`reading-addendum.md` §2.5) | Exhaustive exploration of every permitted tied choice across all `175,168` starts (including the 7 tied choices on the `L = 36` longest witness) confirms every branch mates in `<= 36 <= 50` White moves with `0` failures or audit mismatches. | **Valid permitted choice** (explicitly allowed by lines 9–10, 105, and 152–154; not a defect) |

---

## 3. Reconciliation of All Three Main Wording Points (`reading.md` §6)

| ID | Quoted Phrase (`instructions.md`) | Chosen Literal Reading | Outcome Under Full Measurement | Practical Consequence of Alternative Reading |
| --- | --- | --- | --- | --- |
| **`R-W1`** | Rule `2.3`: `"Otherwise the rook is on our king's file: move it one square along its rank, in either direction"` (lines 152–154) | Require `file(R) == file(WK)` as an explicit precondition; emit `INSTRUCTION_GAP(2.3)` if reached diagonally. | **`0` gaps** across all `175,168` starts. Diagonal connections never reach `2.3`. | Treating `"Otherwise"` as an unconditional catch-all is behaviorally **identical** on all reachable states of the method. **Editorial observation only.** |
| **`R-W2`** | Non-mate continuations `"Then after any Black move, proceed/continue ..."` vs. Phase 1–2 exit states `"or checkmate"` (lines 127, 145) | Flag any game-ending White move on a non-mate rule (even checkmate) as a `DEEP_RED` mismatch without assuming a terminal-position exception. | **`0` DEEP RED mismatches** across all `175,168` starts (`175,168 / 175,168` mates authorized). | Assuming an implicit global `"stop on checkmate"` exception is never triggered on any reachable state because no non-mate rule ever delivers checkmate or stalemate. **Hypothetical concern refuted.** |
| **`R-W3`** | Rule `3.1`: `"* ... play the move creating the smallest such valid quarter cage"` (lines 166–168) alongside `"If it supplies several candidates, any may be chosen"` (line 105) | Return every minimum-size candidate and flag `STAR_VIOLATION` if `len != 1`. | **`0` `(*)` violations** across all `175,168` starts (`3.1`, `4.R1`, `4.F1` always returned exactly 1 move when triggered). | Any tie-breaking reading would never be invoked because no tie occurs in `3.1`/`4.R1`/`4.F1`. **Hypothetical concern refuted.** |

---

## 4. Explicit Separation of Categories

1. **Confirmed instruction defects:** **None (`0`)** found under our literal reading on the full `175,168`-start legal KRK domain (halfmove clock 0). Every mathematical guarantee stated in `instructions.md` — mating within 50 White moves (`max L = 36`) under every permitted choice and every Black reply, zero draws/stalemates/cycles/rook losses, every `(*)` one-move claim, every phase exit state, every required continuation, and every authorized checkmate — held without exception.
2. **Hypothetical unreachable concerns (refuted by exhaustive run):** `R-F1` / `R-W2`, `R-F2` / `R-W1` (functional reachability), `R-F3`, `R-F4` / `R-W3`, and the gap/legality/`(*)` concerns in `R-F6`.
3. **Valid permitted choices:** `RA-F5` (path-length sensitivity among permitted ties, e.g., `2.3` `d7d6` vs. `d7d8`, and the 7 permitted tied choices along the `L = 36` longest witness).
4. **Ordinary chess or reviewer coding mistakes (not method defects):**
   - *Stage 1:* Hand-typed illegal test FEN with adjacent kings (`8/8/8/4k3/3K4/8/8/R7 w - - 0 1`) initially produced empty `legal_moves`, resolved by adding ordinary chess input validation (`board.is_valid()` + KRK material check) to `krk_quarter_board.py`.
   - *Stage 2 (pre-freeze harness engineering in `measure_krk.py` and `test_measure_controls.py`):* Bit-unpacking shift `>> 20` → `>> 19`, 512-bit Bloom mixing ignoring high bits → 4096-bit 3-hash avalanche + turn-split piece masks, FIFO → LRU cache eviction, blind witness DFS → `_dfs`-guided witness walk, and an initial Control 9 prefix overlap in `S1`. All fixed before commit `4354d8b4` and verified by the coordinator's `frozen-controls` rerun; the frozen selector `krk_quarter_board.py` was never modified in Stage 2.
5. **Remaining editorial observations (non-functional, not applied):**
   - `R-F5` (Phase 4 `"On entering this phase..."` placed before `"Enter if: there is no target cage."`).
   - `R-F2` / `R-W1` (`2.3` stating `"Otherwise the rook is on our king's file:"` as an assertion rather than an `if`, relying on a non-obvious reachability invariant).
   - Minor wording/term consistency items from `reading.md` §3 (`Opposition` defined but expanded in `4.R3`/`4.F3`; `"one-rank quarter cage or a one-file quarter cage"` expanded in `3.1`/`3.2` instead of `"one-line quarter cage"`; `builds`/`so that there is`/`creates` variations; undefined ordinary chess terms such as `corner`, `adjacent file/rank`, `edge file/rank`, `knight's move`, `diagonally`).

---

## 5. Witness Replay Verification and Harness / Summary Limitations

### Independent Witness Replay ([replay-independent.py](file:///work/replay-independent.py), [replay-independent.json](file:///work/replay-independent.json))
- Replayed all 36 White moves and 35 Black replies of `8/8/8/8/8/4R3/8/1K1k4 w - - 0 1` against frozen [krk_quarter_board.py](file:///work/krk_quarter_board.py) and `python-chess`:
  - `verified_ok = true`, `errors = []`, every FEN, input/active `MethodState`, selecting rule, `(*)` flag, permitted White candidate, continuation text, legal Black reply, and post-Black state matched identically.
  - Final position `7k/5K2/7R/8/8/8/8/8 b - - 71 36` is verified checkmate (`final_is_checkmate = true`, `checkmate_authorized = true`, `final_halfmove_clock = 71`).
  - Zero board repetitions on either turn along the witness (`max_white_turn_board_occurrences = 1`, `max_black_turn_board_occurrences = 1`).
- **Epistemic boundary:** Replaying this witness verifies that this single concrete 36-move line is valid under the frozen selector and ordinary chess (establishing `L(s) >= 36` for that start). Universality over all `175,168` starts, `max L(s) = 36`, exact mean `1,090,809 / 43,792`, and zero global failures/audits rest on the complete measurement run and its per-start records, not on the witness replay alone.

### Limitations the Summary or Harness Cannot Establish
1. **No human usability evidence:** Passing exhaustive computation does **not** test or establish practical human usability, memorability, or human error rates (predictions in [usability.md](file:///work/usability.md) remain untested).
2. **`3.4` `"Either move may be chosen"` exact cardinality (`== 2` vs. `>= 1`):** `krk_quarter_board.py` emits `3.4_NOTE` in `step.diagnostics` if one of the two geometric `3.4` moves is unavailable, and emits `INSTRUCTION_GAP(3.4)` if neither is available. Because `measure_krk.py` did not aggregate `step.diagnostics`, the summary proves `3.4` always supplied `>= 1` legal move (`0` gaps) and the witness replay confirms all five `3.4` moves on the 36-move line had `2` candidates, but the summary alone does **not** prove `3.4` supplied `2` moves on every reached `3.4` state across the full graph.
3. **Rule reachability / firing counts not reported:** The summary proves `288,928` `(board, state)` transitions were evaluated across `28` canonical method states with `0` errors, but does not break down per-rule execution frequencies (e.g., how many times each branch of `3.3`, `4.R4`, or `Corner.A/B` fired).
4. **Harmless twofold repetition counts not reported:** The harness verified `0` claimable *threefold* repetitions on both turns (and distinguished twofold from threefold in Controls 5–6), but did not record how many paths experienced a harmless *twofold* board occurrence.
5. **Non-zero starting halfmove clocks and alternative readings:** Only `start_halfmove_clock = 0` was measured (matching the premise of `instructions.md` lines 7–8). Alternative readings of wording points were not run as separate full sweeps (and as shown in §3, the three main wording alternatives are behaviorally vacuous on the reachable graph).
6. **Dependence on frozen selector, harness, and `python-chess`:** All results are conditional on the faithfulness of [krk_quarter_board.py](file:///work/krk_quarter_board.py) to `instructions.md`, the soundness of [measure_krk.py](file:///work/measure_krk.py) (corroborated by the 11 controls in `frozen-controls`), and `python-chess 1.11.2`. Independent comparison with the author's code and figures has not yet occurred.
