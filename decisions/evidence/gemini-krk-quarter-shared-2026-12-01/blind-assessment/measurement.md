# Stage Two Measurement Assessment (`measurement.md`)

## 1. Frozen Artifact & Input SHA-256 Hashes

- **`selector.py` (frozen Stage One selector):** `b2f75381ee483cb3241e68fe947cd89f230d2136c3e579a0c76f695e1d4f84ad` (matches `summary.json` `"selector_sha256"`)
- **`reading.md` (frozen Stage One reading):** `e8b967a0b7aa0472c5e8cf8ff40332f27f0ade34a32020389c5bfdc995c4808c`
- **`instructions.md` (supplied method text):** `55b00c597dcf2bd807a68f2779e827535ce62a57a45ea95de8cd220f55789c9d`
- **Coordinator checker (`tools/review_checker.py`, from `summary.json`):** `f379ab58556ea259924e435280ce9874f08f48a9d75bed2b72c2b7680b7b561c`
- **Supplied `blind-result/` outputs:**
  - `blind-result/summary.json`: `ae350fc0f6179257a6a44f48f4fbbb2bb1f00302d348afad98dcfcc8f3311dea`
  - `blind-result/findings.jsonl`: `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` (0 bytes)
  - `blind-result/per-start.tsv`: `fff85ba7a4d7d96182afb2c7b0a00b83e0092437cbb725e79b72ceb5c19e4949`
  - `blind-result/reached.tsv`: `2b3d2e1d9e31b26649c05481066ace89e4969205d3f41b85ccfdbaa2e7317dbe`

---

## 2. Measured Summary Table

*Measured by the coordinator's checker (`tools/review_checker.py`) on frozen `selector.py`, copied from `blind-result/summary.json` (`exploration complete: true`, `288,928` White-to-move `(board, memory)` states examined, `0` states unexamined):*

| Indicator | Result |
| --- | --- |
| Legal starting positions examined | `175,168` |
| Starts that mate under every choice and reply | `175,168` (`100%`) |
| Maximum L(s) across all starts | `36` |
| Mean L(s), weighting each starting position once | `24.908864633` (`4,363,236 / 175,168`) |
| Failure types and number of affected starts | `0` across all 12 types (`instruction gap: 0`, `no move: 0`, `illegal move: 0`, `stalemate: 0`, `piece lost: 0`, `mate stated but not mate: 0`, `bad selector result: 0`, `cycle of board and memory: 0`, `third occurrence of a board: 0`, `longer than fifty moves: 0`, `exploration stopped at the state limit: 0`, `selector exception: 0`) |
| DEEP RED instruction/continuation mismatches and affected starts | `0` (`game ends where a reply is required: 0`) |
| One-move claim violations, rules and affected starts | `0` (`one-move rule with several moves: 0`; `inconsistent one-move declaration: 0`; `selector note: 0`) |
| Instruction-gap results, rules and affected starts | `0` (`instruction gap: 0`) |
| Most occurrences of one board on a line, White to move and Black to move | White to move: `2` (`8/8/8/8/8/2R5/k7/2K5 w - - 0 1`); Black to move: `2` (`8/8/8/8/8/2R5/k1K5/8 b - - 0 1`); third occurrences: `0` |

### Options Selected by Rule Across All `288,928` Reached `(board, memory)` States (`summary.json`)
`1.1`: 656 | `1.2`: 185,768 | `1.3`: 67,176 | `1.4`: 357,600 | `2.1`: 112 | `2.2`: 16,984 | `2.3`: 4,784 | `3.1`: 18,888 | `3.2`: 5,440 | `3.3`: 9,600 | `3.4`: 1,592 | `4.F1`: 580 | `4.F2`: 32 | `4.F3`: 60 | `4.F4`: 876 | `4.R1`: 580 | `4.R2`: 32 | `4.R3`: 60 | `4.R4`: 876 | `5.F1`: 12 | `5.F2`: 20 | `5.R1`: 12 | `5.R2`: 20. (Note the exact rank/file symmetry between every `4.R*`/`4.F*` and `5.R*`/`5.F*` count.)

---

## 3. Classification of Failure and Audit Findings

- **Reported failures and audit findings (`summary.json` and `findings.jsonl`):** **None (`0` findings of any kind; `witnesses` is `{}` and `findings.jsonl` is empty).**
  - Consequently, there are no failure or audit witnesses to classify under *Coding mistake*, *Your reading*, or *The text*, and **no `selector-corrected.py` is warranted or saved**.
- **DEEP RED instruction/continuation mismatches:** `0` starts affected (`game ends where a reply is required: 0`, `mate stated but not mate: 0`). Every terminal move occurred under an instruction explicitly stating mate (`1.1`, `2.1`, `5.R1`, `5.R2` step 2, `5.F1`, `5.F2` step 2), and every `'reply'` move left Black with at least one legal reply.
- **How `selector.py` handles `(*)` instructions that supply zero moves (One-move claims):**
  - For unconditional `*` rules/steps (`1.1`/`2.1` steps 1–3 and `Otherwise`, `3.2` step 2, `3.4`, `4.R4`, `4.F4`, `5.R2` steps 1–2, `5.F2` steps 1–2) and for conditional `*` rules whose `"If ..."` condition is a board predicate distinct from move existence (`4.R3`, `4.F3`, `5.R1`, `5.F1`), if the rule/step applies and zero legal moves match its action, `selector.py` records an explicit entry in `notes` (`{'options': ..., 'notes': [...]}`) — which the checker counts under `"selector note"` (and `"no move"` if `options` is empty). Both counts were `0`.
  - If any `"towards"` or `"farther from"` step or required quarter-cage lookup has undefined direction/target (`3.2` step 2, `4.R4`/`4.F4` bullet 1, `1.1`/`2.1` step 2, Phase 3/4/5 cage lookups), `selector.py` returns `{'gap': rule, 'reason': ...}` (`"instruction gap"`, measured at `0`).
  - For conditional `*` rules whose `"If ..."` clause directly tests whether a qualifying move exists (`3.1`: *"If the rook can move..."*, `3.2` step 1: *"If our king can move to a king shrink target"*, `4.R1`/`4.F1`: *"If the rook is not on the rook cage lock square and can move..."*, `4.R2`/`4.F2`: *"If the rook is on the rook cage lock square and our king can move onto the king cage lock square"*), having zero qualifying moves makes the `"If ..."` condition false, so the rule is inapplicable and `selector.py` advances to the next rule without emitting a note (per *"An instruction marked (*) allows exactly one move when it applies"*).
- **Selector exceptions:** `0` (`selector exception: 0`).

---

## 4. Board History and Reproduced Recurrence Witnesses

From `summary.json`:
- **Boards that can recur in the projection without memory:** `304` (across `56` components).
- **States from which a board can occur a third time:** `0` (`third occurrence of a board: 0`, `cycle of board and memory: 0`).
- **Most occurrences of one board on a single line (White to move):** **`2`**
  - **Board:** `8/8/8/8/8/2R5/k7/2K5 w - - 0 1` (`WK=c1, WR=c3, BK=a2`, White to move)
  - **Line to first occurrence:** `8/8/8/8/8/2R5/k7/2K5 w - - 0 1` (the starting position itself, with memory `('phase', 1)`).
  - **Memories at the two occurrences:** `('phase', 1)` and `('manoeuvre', '2.1', 'B', 2)`.
  - **Reproduced witness line via `selector.py`:**
    1. Start at `8/8/8/8/8/2R5/k7/2K5 w - - 0 1` with memory `('phase', 1)` (**1st occurrence**): `1.3` plays `1. c3c2` (`Rc2+`, connecting rook to `c1`; `a1..c2` contains `c1` so no quarter cage exists), and Black replies `1... a2a1` (`Ka1`).
    2. At `8/8/8/8/8/8/2R5/k1K5 w - - 2 2` with memory `('phase', 2)`: `2.1` (*Rare corner start mate*, branch B, kings in opposition on rank 1 with rook on adjacent rank 2) plays step 1 `2. c2c3` (`Rc3`, moving rook to rank 3), and Black's only legal reply is `2... a1a2` (`Ka2`).
    3. This returns to `8/8/8/8/8/2R5/k7/2K5` with White to move (**2nd occurrence**), now with manoeuvre memory `('manoeuvre', '2.1', 'B', 2)`, from which `3. c3d3` (`2.1` step 2) `a2a1` `4. d3a3#` (`2.1` step 3) mates immediately.
- **Most occurrences of one board on a single line (Black to move):** **`2`**
  - **Board:** `8/8/8/8/8/2R5/k1K5/8 b - - 0 1` (`WK=c2, WR=c3, BK=a2`, Black to move)
  - **Line to first occurrence:** `8/8/8/8/2R5/8/k1K5/8 w - - 0 1` (`WK=c2, WR=c4, BK=a2`).
  - **Memories of the White node before each occurrence:** `('phase', 1)` and `('phase', 3)`.
  - **Reproduced witness line via `selector.py`:**
    1. Start at `8/8/8/8/2R5/8/k1K5/8 w - - 0 1` with memory `('phase', 1)`: `1.3` plays `1. c4c3` (`Rc3`), reaching `8/8/8/8/8/2R5/k1K5/8` with Black to move (**1st occurrence**).
    2. Black replies `1... a2a1` (`Ka1`). At `8/8/8/8/8/2R5/8/k1K5` with memory `('phase', 2)`, `2.2` plays `2. c3b3` (`Rb3`), forming the one-file target cage `a1..b3` (`rook_lock=b3, king_lock=c2`) and setting memory after reply to `('phase', 3)`.
    3. Black's forced reply is `2... a1a2` (`Ka2`). From `8/8/8/8/8/1R6/k1K5/8` with memory `('phase', 3)`, Phase 3 and Phase 4 entry checks both pass through (since the target cage already holds) into Phase 5, where `5.F2` step 1 plays the rook waiting move `3. b3c3` (`Rc3`), reaching `8/8/8/8/8/2R5/k1K5/8` with Black to move (**2nd occurrence**), followed by forced `3... a2a1` and `4. c3a3#` (`5.F2` step 2).

---

## 5. Longest Line from `summary.json` (Reproduced)

- **Starting FEN (`L(s) = 36` White moves):** `8/8/8/8/8/3R4/8/1K2k3 w - - 0 1`
- **Line (UCI moves with selecting rule in braces, reproduced step-by-step against `selector.py`):**
  > `1. d3a3 {1.4} e1d2 2. a3a1 {1.3} d2c3 3. a1a2 {2.2} c3b3 4. b1a1 {3.4} b3c4 5. a2b2 {3.1} c4d4 6. a1a2 {3.3} d4c3 7. a2a3 {3.4} c3d3 8. a3b3 {3.2(1)} d3e4 9. b2c2 {3.2(2)} e4d3 10. b3b2 {3.4} d3e4 11. c2c3 {3.1} e4e5 12. b2b3 {3.3} e5d4 13. b3b4 {3.4} d4e4 14. b4c4 {3.2(1)} e4f5 15. c3d3 {3.2(2)} f5e4 16. c4c3 {3.4} e4f5 17. d3d4 {3.1} f5f6 18. c3c4 {3.3} f6e5 19. c4c5 {3.4} e5f5 20. c5d5 {3.2(1)} f5g6 21. d4e4 {3.2(2)} g6f5 22. d5d4 {3.4} f5g6 23. e4e5 {3.1} g6g7 24. d4d5 {3.3} g7f6 25. d5d6 {3.4} f6g6 26. d6e6 {3.2(1)} g6h7 27. e5f5 {3.2(2)} h7g6 28. e6e5 {3.4} g6h7 29. f5f6 {3.1} h7h8 30. e5e6 {3.3} h8g7 31. e6e7 {3.4} g7h8 32. f6f7 {3.1} h8g8 33. e7f6 {4.R4} g8h8 34. f6g6 {4.R2} h8g8 35. f7f6 {5.R2(1)} g8h8 36. f6f8# {5.R2(2)}`

---

## 6. Limits: What This Result Does Not Show

1. **Alternative readings noted in Stage One but not run as separate selectors:**
   - *`step = None` vs. `step = 1` on `1.1`'s single-move `Otherwise:` branch* (`reading.md` Finding 3): `selector.py` returns `step = 1`. Using `step = None` was not separately measured, though it alters only the `step` metadata field on terminal `1.1` immediate mates and cannot affect move sets, game trees, or mating lengths.
   - *Adding `"and keeps the rook guarded"` to `3.4`'s `Otherwise` clause* (`reading.md` Finding 1): `selector.py` implemented the literal unqualified wording (`"Otherwise, move our king into opposition"`). That all `1,592` `3.4` options produced `0` `one-move rule with several moves` findings and `0` `piece lost` failures confirms empirically that the two readings coincide on every state reachable from `start_memory(board)`. However, the checker does not test arbitrary unreachable `(board, ('rule', '3.1'))` memory pairs where king and rook start disconnected.
   - *Dead `Otherwise:` sub-branch under `2.1`*: Because `2.1` requires connected king and rook, `2.1` always enters the 3-move branch of *Rare corner start mate* and never exercises `Otherwise:` under `2.1`.
2. **Author correspondence and explanatory `Note:` statements not directly tested:**
   - **Agreement with the author's reference selector:** No author code or reference numbers were available, so this run verifies our reading against the text and checker rules, not identity with the author's implementation.
   - **Auxiliary `Note:` assertions in `instructions.md`:** Explanatory notes outside the playing instructions — such as *"Phases go forward only"*, *"2.3 is played at most once"*, *"When 3.1 applies, the rook moves at most two squares"*, *"They [lock squares] do not change while the one-line quarter cage keeps its corner"*, and *"Black has exactly one legal reply after the first move and exactly one after the second"* in the 3-move corner mate — were not instrumented as separate assertions by `selector.py` or `summary.json`.
   - **Move-existence conditional rules (`3.1`, `3.2` step 1, `4.R1`, `4.R2`, `4.F1`, `4.F2`):** Because their `"If ..."` conditions explicitly test whether a qualifying move exists, `0` moves means the rule's condition is false rather than a failed guarantee.
   - **Non-zero initial halfmove clocks & human over-the-board reliability:** `instructions.md` assumes halfmove clock `0` at start (a 36-move line spans 71 plies, which would exceed 50 moves if started with a sufficiently high prior halfmove clock), and exact mechanical verification does not establish human playability (`usability.md`).
3. **Irreproducible items:**
   - None. `findings.jsonl` was empty, and the 36-move longest line plus both 2-occurrence board-history witnesses in `summary.json` were reproduced directly with frozen `selector.py`. (Per `02-measure.md`, the full `175,168`-start enumeration itself was not re-run locally.)
