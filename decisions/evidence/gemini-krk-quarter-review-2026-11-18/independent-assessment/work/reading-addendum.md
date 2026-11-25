# Reading Addendum (Bounded Implementation Checks)

> This addendum supplements the frozen [reading.md](file:///work/reading.md) without modifying it. It records concrete observations from implementing [krk_quarter_board.py](file:///work/krk_quarter_board.py) and running bounded individual-position probes plus the five complete games in [games.md](file:///work/games.md). **No exhaustive enumeration or full-space search has been performed in this stage; no claim is made about all legal KRK positions.**

---

## 1. Separation of Chess Outcome vs. Instruction Compliance (Bounded Checks Only)

- **Bounded chess outcomes observed:** All five complete games in [games.md](file:///work/games.md) and all valid individual-position playouts tested (15–23 moves in longer central/harassment defences, 1–14 moves in edge/corner starts) reached prescribed checkmate within 23 White moves under the tested deterministic Black policies.
- **Bounded instruction compliance observed:** Zero `INSTRUCTION_GAP`, zero `STAR_VIOLATION`, and zero `DEEP_RED` continuation or exit-state mismatches were triggered in the five sample games or the ~55 hand-picked individual-position probes run in this stage.
- **Status:** **Not yet declared compliant over the method's full domain.** Every theoretical gap and potential DEEP RED check identified in [reading.md](file:///work/reading.md) remains implemented as an explicit labelled failure (`INSTRUCTION_GAP`, `STAR_VIOLATION`, `DEEP_RED`) with no fallback or silent repair, ready to be stress-tested in the measurement stage.

---

## 2. Updates on Findings from `reading.md`

### Finding 1 — Potential DEEP RED Continuation Mismatches (`"after any Black move"` vs. Game Termination)
- **What was probed:** Hand-crafted near-corner stalemate and checkmate attempts targeting `1.2`, `1.3`, `1.4`, `2.2`, `2.3`, `3.1`, `3.2`, `4.R1`/`4.F1`, and `Corner.A`/`Corner.B` (e.g., `k7/8/1K6/8/8/8/8/1R6 w - - 0 1`, `k7/2K5/8/8/8/8/8/7R w - - 0 1`, `k7/8/1K6/8/8/8/7R/8 w - - 0 1`, `k7/2KR4/8/8/8/8/8/8 w - - 0 1`, `8/k1KR4/8/8/8/8/8/8 w - - 0 1`).
- **Observed behavior:** None of the probed positions produced premature checkmate, stalemate, or rook capture on a rule requiring a Black reply. For example:
  - On `k7/8/1K6/8/8/8/8/1R6 w - - 0 1`, `Rb1-b7` (stalemate) is blocked by White's own king on `b6`, leaving only `1.3: b1b5` (non-stalemate).
  - On `k7/2K5/8/8/8/8/8/7R w - - 0 1`, `1.4` permits `h1h7` (rank 7), but `Kc7` blocks `Rh7` from attacking `a7`, so Black still has `a8a7`.
  - On `k7/8/1K6/8/8/8/7R/8 w - - 0 1`, `1.4` permits `h2b2` (b-file), but `Kb6` blocks `Rb2` from attacking `b8`, so Black still has `a8b8`.
- **Implementation policy:** `_check_post_white_continuation` and `advance_after_black_reply` still raise a `DEEP_RED` flag whenever a non-mate rule ends the game (including accidental checkmate) or loses the rook, and whenever a mate rule fails to deliver checkmate.

### Finding 2 — Rule `2.3` Diagonal-Connection Assertion (`"Otherwise the rook is on our king's file"`)
- **What was probed:** Diagonal connections in corners, near edges, with invalid 2×2 cages (`8/8/8/8/8/2K5/1R6/k7 w - - 0 1`), with WK inside the block (`8/8/8/4k3/8/2K5/1R6/8 w - - 0 1`, `7k/8/8/8/8/8/1K6/R7 w - - 0 1`), and after `2.3` stepped off a shared line and returned to `2.1` (`k7/2KR4/8/8/8/8/8/8 w - - 0 1` → `1. Rd8+ Ka7`, where `Rd8` is diagonally connected to `Kc7`).
- **Observed behavior:** In every tested diagonal-connection position without an existing valid quarter cage, Rule `2.2` fired (sliding the rook along its rank or file past our king to a guarded square with our king outside the resulting valid cage, e.g., `Rd8-b8` after `1. Rd8+ Ka7`). None reached `2.3` diagonally.
- **Implementation policy:** `INSTRUCTION_GAP(2.3)` remains enforced if `2.3` is ever reached with `rank(R) != rank(WK)` and `file(R) != file(WK)`.

### Finding 3 — Phase 4 `4.R4` / `4.F4` with WK Already on `king_cage_lock_square`
- **What was probed:** Direct Phase 4 starts with various connected WK placements (`k7/3R4/2K5/8/8/8/8/8`, `k7/3R4/4K3/8/8/8/8/8`, `k7/3RK3/8/8/8/8/8/8`, `k3K3/3R4/8/8/8/8/8/8`, `2k5/3R4/2K5/8/8/8/8/8`, `k7/2R5/2K5/8/8/8/8/8`, `k7/3R4/1K6/8/8/8/8/8`).
- **Observed behavior:** Whenever WK started on `king_cage_lock_square` (`b6`) with corner `a8`:
  - If `R` was on `c7`, the position was already the target cage (skipping Phase 4 directly to Phase 5).
  - If `R` was on `d7` (or farther), `R` and `WK` were not connected, so Phase 1 ran first (`1.2: d7c7` directly created the target cage, again skipping Phase 4).
  - If `R` was on `b7`, the 2×2 block was an *invalid* quarter cage (entering Phase 2).
- **Implementation policy:** Both `4.R4` and `4.F4` still raise `INSTRUCTION_GAP` if WK already occupies `king_cage_lock_square` when their first branch fires.

### Finding 4 — Rule `3.1` `(*)` Single-Move Claim in Symmetric Cages
- **What was probed:** Symmetric 4×4 quarter cages (`a5..d8`, `R d5`, `BK a8`) with WK on `e4`, `d4`, `e5`, `c4`.
- **Observed behavior:** No `(*)` tie occurred. Geometrically, if WK is outside the cage `[0..rf] × [rr..7]` (corner `a8`), any file-shrink square `(rf, r1)` has `r1 >= rr + 1` (requiring `wk_r >= rr` to guard it) and any rank-shrink square `(f1, rr)` has `f1 <= rf - 1` (requiring `wk_f <= rf` to guard it); guarding both simultaneously would require `wk_f <= rf` and `wk_r >= rr`, putting WK *inside* the quarter cage, a contradiction. Along a single axis, distinct rook squares yield strictly distinct cage sizes.
- **Implementation policy:** `3.1`, `4.R1`, and `4.F1` still return *all* minimum-size candidates and flag `STAR_VIOLATION` if `len(candidates) != 1`.

### Finding 5 — Tied-Choice Path Sensitivity (Observed in Game 3)
- **Position:** `k7/2KR4/8/8/8/8/8/8 w - - 0 1` (Phase 2, Rule `2.3`, candidates `['d7d8', 'd7d6']`).
- **Observed behavior:** Under `black_stay_central_or_delay`:
  - Choosing `d7d6` leads to `1. Rd6 Ka7` (`2.3`) → `2. Rb6 Ka8` (`2.2`) → `3. Ra6#` (`5.F1`), **3 White moves** (verified with `python3 /work/krk_quarter_board.py play "k7/2KR4/8/8/8/8/8/8 w - - 0 1" --white first --black central`).
  - Choosing `d7d8` leads to `1. Rd8+ Ka7 2. Rb8 Ka6 ...` through `4.F1`/`4.F4`/`4.F2`/`5.F2`, **14 White moves** (recorded in full as Game 3 in [games.md](file:///work/games.md)).
- **Implication:** Permitted ties can drastically change both path length and the phases/branches visited; exhaustive measurement must explore all tied candidates rather than a single tie-break.

### Implementation Literalness Notes (No Silent Repairs)
- **Rule `4.R3` / `4.F3`:** Implemented literally as `"move our king onto the rook's file [rank], guarding the rook"` (checking all legal king moves landing on rook's file/rank at Chebyshev distance 1 from rook), without adding an unstated `"along its rank [file]"` restriction.
- **Input validation (ordinary chess mechanics):** Added `board.is_valid()` and KRK-material checks in `evaluate_white_turn` after an initially hand-typed illegal test FEN with adjacent kings (`Kd4`/`Ke5`) produced an empty `board.legal_moves` list that would otherwise mimic an instruction gap in `1.4`.
- **Corner Mating Task probes:** Verified 14 rook placements for Branch A (`BK a8, WK a6`), 7 placements for opposite-corner Branch A (`BK h1, WK h3`), and 3 placements for Branch B (`BK a8, WK c8`), including rank-1/rank-8 edge-flip manoeuvres (`Corner.A.2` moving `c1 -> c2` and `f8 -> f7`). All ended in prescribed checkmate with zero gaps or mismatches.
