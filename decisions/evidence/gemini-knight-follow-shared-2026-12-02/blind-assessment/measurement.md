# Stage 2 Assessment of Measured Results: `KQK knight follow`

## Artifact Integrity and Exact SHA-256 Hashes

All Stage 1 files remain frozen and unmodified. Measured SHA-256 digests:

| File | SHA-256 |
| --- | --- |
| `/work/selector.py` (frozen Stage 1 selector) | `dd872831c7227dd0929faccdb8a76fd39a75cc4555705783867a860dc4fdd9db` |
| `/work/reading.md` (frozen Stage 1 reading) | `96151e63f293b92cdd3c26bd41dd6c078542fe24567431d48fecbe7effad9d7f` |
| `/work/instructions.md` (supplied playing instructions) | `3ae6200cd84cb068bdbd4c0638775f43c6193909f6ec18f28a0b2ee4129f12e0` |
| `tools/review_checker.py` (reported in `blind-result/summary.json`) | `f379ab58556ea259924e435280ce9874f08f48a9d75bed2b72c2b7680b7b561c` |

`summary.json` records `"selector_sha256": "dd872831c7227dd0929faccdb8a76fd39a75cc4555705783867a860dc4fdd9db"`, confirming that the coordinator's checker ran on the exact frozen `/work/selector.py`.

---

## Summary Results Table

Measured by the coordinator's checker (`tools/review_checker.py`) on the frozen `/work/selector.py` (copied from `/work/blind-result/summary.json`):

| Indicator | Result |
| --- | --- |
| Legal starting positions examined | `144508` |
| Starts that mate under every choice and reply | `144508` |
| Maximum L(s) across all starts | `31` |
| Mean L(s), weighting each starting position once | `14.381792012` (`sum of longest lines`: `2078284`) |
| Failure types and number of affected starts | None — `0` affected starts across all 12 failure types (`instruction gap`: 0, `no move`: 0, `illegal move`: 0, `stalemate`: 0, `piece lost`: 0, `mate stated but not mate`: 0, `bad selector result`: 0, `cycle of board and memory`: 0, `third occurrence of a board`: 0, `longer than fifty moves`: 0, `exploration stopped at the state limit`: 0, `selector exception`: 0) |
| DEEP RED instruction/continuation mismatches and affected starts | `0` (`game ends where a reply is required`: `0`) |
| One-move claim violations, rules and affected starts | `0` (`one-move rule with several moves`: `0`; `inconsistent one-move declaration`: `0`; `selector note`: `0`) |
| Instruction-gap results, rules and affected starts | `0` (`instruction gap`: `0`) |
| Most occurrences of one board on a line, White to move and Black to move | White to move: `1`; Black to move: `1` |

Additional exploration metrics from `summary.json`:
- **Exploration complete:** `true` (`states not examined at the state limit`: `0`)
- **Total reachable `(board, memory)` states (White to move):** `285496`
- **Distinct White-to-move boards reached:** `144508` (`per-start.tsv` has `144,508` rows; `reached.tsv` has `144,508` rows)
- **Permitted move options returned across reached states, by rule:**
  `0.1`: 192 | `1.1`: 365,752 | `1.2`: 936 | `1.3`: 752 | `1.4`: 48 | `2.1`: 126,776 | `2.2`: 80,512 | `3.1`: 832 | `3.2`: 3,408 | `3.3`: 3,408 | `3.4`: 70,144 | `3.5`: 11,776 | `4.1`: 56 | `4.2`: 744 | `4.3`: 64 | `4.4`: 2,600 (every one of the 16 rules `0.1`–`4.4` was exercised in reachable play, including `1.4`, e.g. `8/8/8/8/8/8/3k4/QK6 w - - 0 1` -> `a1a8:1.4 a1h8:1.4`).

---

## 1. Classification of Failures and Audit Findings

`/work/blind-result/findings.jsonl` is `0` bytes (`"findings recorded in findings.jsonl": 0`, `"witnesses": {}`), and every failure type and audit finding type in `summary.json` affects `0` starts:

1. **Failures (`0` across all 12 categories):** No start encountered an instruction gap, empty move list, illegal move, stalemate, lost queen, false mate claim, bad selector return format, `(board, memory)` cycle, threefold board occurrence, line exceeding 50 White moves, state-limit truncation, or selector exception. No failure witness exists to classify under **Coding mistake**, **Your reading**, or **The text**.
2. **DEEP RED — Instruction/continuation mismatches (`0` affected starts):** `"game ends where a reply is required": 0`. Across all `285,496` reachable `(board, memory)` states, no rule whose continuation specifies `"after any Black move"` / `"after Black's reply"` (`expect == 'reply'`) ever ended the game on White's move (whether by checkmate or stalemate). Conversely, `"mate stated but not mate": 0` confirms that `0.1` and `4.1` (`expect == 'mate'`) always delivered actual checkmate.
3. **One-move (`*`) claims (`0` affected starts) and how `selector.py` handles zero-move `*` cases:**
   - `"one-move rule with several moves": 0` and `"inconsistent one-move declaration": 0` confirm that none of the eight `*`-marked rules (`0.1`, `3.1`, `3.2`, `3.3`, `4.1`, `4.2`, `4.3`, `4.4`) ever permitted two or more moves in any reachable state, even though `selector.py` returned all moves allowed by the literal rule text without truncating to one.
   - **How `selector.py` handles a `*`-marked instruction that supplies zero moves:** As noted in `02-measure.md`, the checker cannot observe a `*`-marked rule whose condition holds with zero moves unless the selector reports it as a `gap` or a `note`. In our frozen `selector.py`:
     - For `0.1` (lines 178–190) and `4.4` (lines 364–384), zero legal moves immediately returns `{"gap": "0.1", ...}` or `{"gap": "4.4", ...}` (counted under `"instruction gap"`).
     - For the six intermediate `*`-marked rules (`3.1`, `3.2`, `3.3`, `4.1`, `4.2`, `4.3`), whenever the rule's explicit `If` condition holds and supplies zero legal moves, `selector.py` appends `"Rule X.Y (*) condition held ... but supplied no legal moves."` to `notes` and either returns `{"options": [...], "notes": notes}` (counted by the checker under `"selector note"`) if a later rule in that phase supplies moves, or returns `{"gap": ...}` (counted under `"instruction gap"`) if no later rule supplies moves.
   - Because **both** `"selector note": 0` and `"instruction gap": 0` in `summary.json`, no `*`-marked rule ever applied with zero moves in any reachable state.
4. **Instruction gaps (`0` affected starts):** `"instruction gap": 0` confirms that none of the unguarded referents documented in `reading.md` Finding 4.2 (`"any other free corner"` in `1.4`, `"the same quarter cage corner"` in `2.1`/`2.2`/`3.4`, `"the valid quarter cage"` in `3.5`, and `"the target cage"` in Phase four) was ever undefined in any reachable state, and every phase pass supplied at least one legal move.

---

## 2. Corrected Selector Assessment

No `selector-corrected.py` was saved. Because `summary.json` reports `0` failures and `0` audit findings across all `144,508` legal starting positions (with `0` DEEP RED mismatches, `0` one-move violations, `0` notes, and `0` gaps), there is neither a coding mistake nor an adverse reading outcome to correct.

---

## 3. Board History and Repetition Analysis

From `summary.json` (`"board history"`):
- **Most occurrences of one board on a single line (White to move):** `1`
- **Most occurrences of one board on a single line (Black to move):** `1`
- **Boards that can recur in the projection without memory:** `0` (`components`: `0`)
- **States from which a board can occur a third time:** `0`

Neither side to move ever repeats a board position even a **second** time along any permitted line (`1 < 2`), so no example with two or more occurrences exists, and threefold repetition (`>= 3`) is impossible under the method. (Even in Phase four while Black's king alternates between two cage squares such as `a8` and `b8`, White's king advances strictly closer to the support mating square on every turn, so the full three-piece board never recurs.)

---

## 4. Longest Line from `summary.json` (Reproduced Locally)

- **Starting FEN (`a longest start`):** `8/8/8/8/8/7Q/2k5/K7 w - - 0 1`
- **Length `L(s)`:** `31` White moves (within the 50-move claim of `instructions.md`).
- **Longest line (`UCI moves, rule in braces`):**
  ```text
  1. h3h8 {1.3} c2d3 2. h8h2 {1.1} d3e3 3. h2g2 {2.1} e3f4 4. g2h3 {3.4} f4e5 5. h3f3 {3.4} e5d4 6. f3e2 {3.4} d4c3 7. a1b1 {3.5} c3d4 8. e2f3 {3.4} d4e5 9. f3g4 {3.4} e5f6 10. g4h5 {3.4} f6e7 11. h5f5 {3.4} e7d6 12. f5e4 {3.4} d6c5 13. e4d3 {3.4} c5b4 14. d3c2 {3.4} b4a3 15. b1c1 {3.5} a3b4 16. c2d3 {3.4} b4c5 17. d3e4 {3.4} c5d6 18. e4f5 {3.4} d6e7 19. f5g6 {3.4} e7d8 20. g6e6 {3.4} d8c7 21. e6d5 {3.4} c7c8 22. d5d6 {3.4} c8b7 23. d6c5 {3.4} b7b8 24. c5c6 {3.4} b8a7 25. c6b5 {3.4} a7a8 26. c1c2 {4.2} a8a7 27. c2c3 {4.2} a7a8 28. c3c4 {4.2} a8a7 29. c4c5 {4.2} a8a7 30. c5c6 {4.2} a8a7 31. b5b7# {4.1}
  ```
- **Local reproduction check:** Replayed step-by-step through `selector.start_memory`, `selector.decide`, and `selector.after_reply` on the frozen `/work/selector.py`; all 31 White moves and rule labels matched `decide(board, memory)` and ended in checkmate at `8/kQ6/2K5/8/8/8/8/8 b - - 61 31` (notably exercising `1.3`, `1.1`, `2.1`, eighteen `3.4` moves, two `3.5` king-adjustment steps when White's king obstructed cage contraction on `a1`/`b1`, five `4.2` steps, and `4.1`).

---

## 5. Limits: What This Result Does Not Show

1. **Competing readings not implemented in `selector.py`:**
   - *Active Exit-state check in `2.2` (`reading.md` Finding 4.1 / Wording Point 1):* Treating Phase two's Exit state (`"In that case, skip phase three and proceed to phase four"`) as an executable check in `after_reply` was not separately implemented (on legal KQK replies it coincides with literal `2.2`, as shown in `reading.md`).
   - *Latched Phase-one cage corner in `memory` (`reading.md` Wording Point 2):* Persisting the initial quarter cage corner in `memory` across `3.2`/`3.3` edge inversions rather than reading the pre-move valid quarter cage corner from the board was rejected in `reading.md` and not run; the `3,408` `3.2` options and `3,408` `3.3` options in `summary.json` show that edge inversions occur frequently in reachable play and rely on adopting the inverted corner.
   - *Immediate `gap` abort on empty `If`-guarded rules (`reading.md` Wording Point 3):* Because `"selector note": 0` and `"instruction gap": 0`, no reachable `If`-guarded rule ever had its condition hold with zero moves, so both readings behave identically on reachable play, while arbitrary unreachable `(board, memory)` pairs were not tested by `summary.json`.
   - *Alternative interpretations of geometric definitions:* Treating `"Square attacked by Black's king"` as legal king-capture availability rather than geometric adjacency (`Definitions`, lines 22–23), or reading `or` exclusively in `1.1`/`2.2`, was not implemented.

2. **Claims in `instructions.md` that neither `selector.py` nor the checker directly tests:**
   - *Explanatory `Note` after `1.4` (lines 142–143):* `"Rules 1.3 and 1.4 are played at most once in total. After either rule, 1.1 builds a valid quarter cage on our next move."` Neither `selector.py` nor `summary.json` directly asserts per-line upper bounds on `1.3` + `1.4` applications or verifies that the rule immediately following `1.3` or `1.4` is always `1.1` (rather than `1.2` or `1.3`/`1.4` again).
   - *Explanatory `Note` in `"How to follow the instructions"` (lines 84–85):* `"Phases go forward only. Once you leave or skip a phase, the instructions never lead you back to it."` This is evident by code inspection of `selector.py`'s transition targets, not by an explicit checker assertion in `summary.json`.
   - *Descriptive `Exit state` predicates at exact phase boundaries (lines 108–111, 128, 149–152, 168) and the second clause of `3.1`'s `Note` (lines 171–172):* Because `selector.py` follows `"It adds no check for the player"`, intermediate Exit-state descriptions (e.g., that leaving Phase three immediately leaves a target cage before Black replies) are only verified indirectly via downstream Phase-four execution not returning a `gap`.
   - *Unreachable mid-game `(board, memory)` states:* `summary.json` covers all states reachable from `start_memory(board) = ('enter_phase', 0)`. Local multiplicity/completeness of rules on unreachable `(board, memory)` pairs (such as `3.1` yielding 0 or 2 moves when injected onto arbitrary boards; see `reading.md` Finding 4.3) lies outside `"Scope of the move guarantees"` (lines 96–101) and is not tested by the checker.
   - *Out-of-scope chess starts:* Positions with Black to move, nonzero initial halfmove clock (e.g., starting at move 40 under the 50-move rule), or additional pieces are outside lines 3–8 of `instructions.md` and are not tested.
   - *Human usability and error resistance:* Complete algorithmic verification of `selector.py` says nothing about whether human players can apply the definitions and rule ordering accurately over the board without stalemating or misjudging cage boundaries.

3. **Items that could not be reproduced locally:**
   - Every concrete datum checked in `blind-result/` (`selector_sha256`, row counts of `per-start.tsv` and `reached.tsv`, empty `findings.jsonl`, sample `1.4` boards, and the 31-move longest witness line) was reproduced locally without discrepancy.
   - The coordinator's external checker script itself (`tools/review_checker.py`, SHA-256 `f379ab58556ea259924e435280ce9874f08f48a9d75bed2b72c2b7680b7b561c`) resides outside `/work` and, per `02-measure.md` (`"you do not write a measuring program now"`), exhaustive enumeration over all `144,508` starts was not re-implemented locally; full state-space coverage numbers therefore rest on the coordinator's checker run.
