# Independent Measurement Assessment and Reconciliation

> **Scope & independence notice:** This assessment evaluates **only** the independent frozen implementation (`/work/knight_follow.py`, SHA-256 `eb56339d...c483`), the committed harness (`/work/measurement.py`, SHA-256 `dda73b1d...0f1`), the coordinator-executed results under `/work/independent-results/`, and the independent witness replay (`/work/replay-independent.py` → `/work/replay-independent.json`). No author code, author results, author graphs, or other reviews were consulted. All original files remain preserved unchanged; no wording proposals from `usability.md` were applied, and no practical human usability is inferred.

---

## 1. Exact Scope and Headline Quantitative Findings

- **Enumerated domain:** All `144,508` legal KQK positions with White to move, halfmove clock `0`, no castling rights, and no en-passant square (`64×63×62 − 420×62 − 79,436 = 144,508`).
- **Execution provenance:** Reconstructed from Git commit `c2e6f0aa76197d9b554bf9e1c599fe0842702373` (`source_reconstructed_verified: true`, `source_unchanged: true`) in a network-disabled sandbox with a 6 GiB address-space limit. Both the 10-control rerun (`exit_code = 0`, `stderr = 0 B`) and the full-domain run (`exit_code = 0`, `stderr = 0 B`, `358.79s` graph build, `~6m 10s` total) completed cleanly.
- **Chess-outcome results:**
  - Universally succeeding starts (mate under every permitted White choice and every legal Black reply): **`144,508 / 144,508`** (`100%`).
  - Chess failures across all 8 tracked categories (`instruction_gap`, `stalemate`, `queen_loss`, `non_mate_on_4_2`, `error_terminal_other`, `cycle_non_terminating`, `threefold_repetition`, `fifty_move_draw`): **`0`**.
  - Exact integer sum of per-start longest mating lines `∑ L(s)`: **`2,127,892`** (denominator: **`144,508`**).
  - Exact rational mean `L(s)`: **`2,127,892 / 144,508` = `40,921 / 2,779`** (`≈ 14.725080964375675` White moves).
  - Maximum `L(s)`: **`32`** White moves (attained by `64` starts; minimum `L(s) = 1`, attained by `136` starts; maximum non-terminal halfmove clock `62 < 100`).
- **Instruction-compliance audit results (tracked separately from chess success):**
  - **DEEP RED instruction/continuation mismatches:** **`0`** positions, **`0`** starts (`deep_red_terminal_mismatch = 0`, `deep_red_non_mate_on_4_2 = 0`, `deep_red_exit_state_mismatch = 0`).
  - **One-move `(*)` claim violations:** **`0`** positions, **`0`** starts across all six starred rules (`3.1`, `3.2`, `3.3`, `3.5`, `4.1`, `4.2`).
  - **Instruction gaps:** **`0`** positions, **`0`** starts.
  - **Note-claim violations & invariant anomalies:** **`0`** positions, **`0`** starts.
- **Draw-check completeness:** Complete over the full reachable bipartite `(board, memory)` graph (`V = 375,060` = `270,392` White + `104,668` Black; `E = 957,656`):
  - Exact Tarjan SCC check found `375,060` singleton SCCs (`0` cycles anywhere in `G`).
  - Exact acyclic threefold check examined all `39,728` same-`(board, turn)` groups with `≥ 3` distinct memories in `G_dag`; `0` satisfied the exact depth-chain necessary condition `depth[v_i] >= depth[v_j] + 2 >= depth[v_l] + 4` (mathematically explained because on any fixed board, the 6 method memories collapse into at most 2 behavioral equivalence classes—e.g. Phase-2 vs. Phase-3—leaving at most 2 distinct `max_plies_to_end` values per board, making a 3-visit acyclic chain impossible).
  - Exact both-ply 50-move check found `max_nonterminal_halfmove = 62 < 100` (well inside the 50-White-move bound `98 < 100`).
- **Independent witness replay (`/work/replay-independent.py` → `/work/replay-independent.json`):** Independently replayed all `63` plies (`32` White moves, `31` Black replies) of `8/8/8/8/8/7Q/2k5/K7 w - - 0 1` against frozen `knight_follow.py` and `python-chess`, verifying every White move was permitted (`6` tied White plies, `26` unique), every Black reply was legal, every method memory transition matched verbatim, final state was checkmate (`k7/1QK5/8/8/8/8/8/8 b - - 63 32`, memory `finished (mate)`), and `max_board_occurrences_on_line = 1` (no position repeated even twice).

---

## 2. Classification Summary of All Prior Findings, Inferences, Errata, and Wording Points

| Category | Count | Stable Identifiers |
| --- | --- | --- |
| **Confirmed instruction defects (on reachable legal starts)** | **0** | None (`0` chess failures, `0` DEEP RED mismatches, `0` `(*)` violations, `0` instruction gaps across all `144,508` starts). |
| **Hypothetical unreachable concerns (discharged on reachable domain from `phase:1`)** | **13 findings / 4 inferences / 3 wording points** | `F1`, `F2`, `F4`, `F5`, `F6`, `F7`, `F8`, `F9`, `F10`, `F13`, `F14`, `F15`; `I9`, `I10`, `I11`, `I12`; `WP1`/`U-WP1`, `WP2`/`U-WP2`, `WP3`/`U-WP3`. |
| **Valid permitted choices / intended literal method behavior** | **3 findings / 3 inferences** | `F11`, `F12`, `F16`; `I4`, `I8`, `I13`. |
| **Ordinary chess mechanics & unstated geometric consequences** | **1 finding / 7 inferences** | `F3`; `I1`, `I2`, `I3`, `I5`, `I6`, `I7`, `I14`. |
| **Reviewer chess/prose/test mistakes** | **2 erratum items + 1 pre-freeze control bug** | `E1` (`reading.md` F5 illegal `d5`/`c6`), `E2` (`reading.md` F16 phase context of `BK=b7, Q=d4, WK=h1`), plus `control_06` pre-freeze memory guard fix. |
| **Remaining editorial observations (non-defects; proposals NOT applied)** | **Section 2 terms + 5 proposals** | `reading.md` §2A–§2C terms (`edge rank`, `edge file`, `attacked by Black's king`, `a knight's move from`, `towards`, `1.2`/`1.3` "guarded" omission, `one-line` mediation, `2.1` redundant line clause); `usability.md` §5 proposals `U-P1`–`U-P5`. |

---

## 3. Item-by-Item Reconciliation

### A. Findings in `reading.md` (`F1`–`F16`)

| ID | Original concern in `reading.md` | Classification | Full-measurement evidence & disposition |
| --- | --- | --- | --- |
| **F1** | Undefined failure semantics if a condition-holding rule or phase pass yields 0 legal moves | **Hypothetical unreachable concern** | `instruction_gap = 0` across all `270,392` reachable White nodes (`144,508` starts). The instructions' guarantee (lines 121–124) held everywhere reachable from `phase:1`. |
| **F2** | Potential DEEP RED mismatches: missing mate/stalemate clauses on `1.2`, `1.3`, `3.1`–`3.6`, `4.1` and missing stalemate clauses on `1.1`, `2.1` | **Hypothetical unreachable concern** (plus **remaining editorial observation** on Phase 1 Exit state vs. `1.2`/`1.3`) | `deep_red_terminal_mismatch = 0`, `stalemate = 0` across all `957,656` transitions. No literal move in `1.2`, `1.3`, `3.1`–`3.6`, or `4.1` ever delivered checkmate or stalemate, and no literal move in `1.1` or `2.1` ever delivered stalemate. |
| **F3** | Unstated uniqueness behind definite articles ("the valid quarter cage", etc.) | **Geometric consequence / editorial observation** | `invariant_anomaly = 0` (asserted `len(quarter_cages) <= 1` at every evaluated position and reply). Uniqueness follows mathematically from `fb != fq` and `rb != rq`. |
| **F4** | 2×2 valid quarter cage ambiguity on "queen cage lock square of a one-line quarter cage" & implicit bridge from target cage | **Hypothetical unreachable concern** + **editorial observation** | `lookup_finishing_squares` succeeded with `0` gaps across all reachable Phase 4 positions (a 2×2 cage cannot legally exist with White to move and is not a target cage). |
| **F5** | Rule `3.1 (*)` uniqueness claim & reliance on non-instructional Note (`creates the target cage`) | **Hypothetical unreachable concern** (on reachable positions; also contained reviewer error `E1`) | `uniqueness_claim_violation = 0`, `note_claim_violation = 0`, `instruction_gap = 0` for `3.1` across all `144,508` starts. Direct synthetic entry at `rule:3.1` (`Q=f5`/`d3`/`h4`) *does* violate `(*)`, confirming why line 127 scopes `(*)` to "positions reached by following the method". |
| **F6** | Bypass of Phase 4 entry by `3.1`/`3.4`/`3.5` and target-cage persistence after Black's reply | **Hypothetical unreachable concern** | `deep_red_exit_state_mismatch = 0` and `instruction_gap` at `4.1 = 0`. Every reachable transition into `4.1` preserved a valid target cage after every legal Black reply. |
| **F7** | Rules `3.2`/`3.3 (*)` undefined terms, missing cage/target-cage checks, corner overlap, WK blocking | **Hypothetical unreachable concern** + **ordinary chess mechanics** (`edge rank`/`edge file`) | `0` gaps, `0` `(*)` violations, `0` exit mismatches on `3.2` and `3.3` across all `144,508` starts. |
| **F8** | Rule `4.1 (*)` literal tie-breaker ambiguity on straight-step fallback and missing legality fallback | **Hypothetical unreachable concern** | `uniqueness_claim_violation = 0`, `instruction_gap = 0` for `4.1` across all reachable target cages (confirming the geometric lemma proved in `reading.md`). |
| **F9** | Rules `1.2`/`1.3` omit "guarded by our king" and assume reachable unattacked targets / king-free edge lines exist | **Hypothetical unreachable concern** + **editorial observation** | `instruction_gap = 0` for `1.2` and `1.3` across all `144,508` starts. Keeping the literal exclusion of "guarded by our king" caused zero missing-move failures. |
| **F10** | Rule `1.3` bypasses Phase 1 entry (`continue with 1.1`) without post-reply valid-cage check | **Hypothetical unreachable concern** | `invariant_anomaly = 0` at `1.1` across all `144,508` starts (confirming no quarter cage exists with Q in a corner). |
| **F11** | Phase priority when starting in a target cage that can still shrink in Phase 2 (`k7/3Q4/1K6/8/8/8/8/8`) | **Valid permitted choice / literal method behavior** | Confirmed valid literal behavior: `2.1` plays `Qb7#` (`L = 1`, `0` issues). |
| **F12** | Rule `2.1` "smallest" vs. Phase 2 entry "smaller", redundant line phrase, one-shot shrink, ties | **Valid permitted choice** + **editorial observation** | `0` `2.1` size-assertion gaps; all tied minimum-area choices succeed (`L <= 32`). |
| **F13** | Implicit precondition of an existing valid quarter cage in `3.4`, `3.5`, `3.6` | **Hypothetical unreachable concern** | `instruction_gap = 0` for `3.4`, `3.5`, `3.6`; a valid quarter cage existed at every reachable entry to those rules. |
| **F14** | Rule `4.2 (*)` asserts "This is mate." without checking legality or actual checkmate | **Hypothetical unreachable concern** | `deep_red_non_mate_on_4_2 = 0`, `uniqueness_claim_violation = 0`, `instruction_gap = 0` for `4.2`. Every reachable `4.2` move was legal, unique, and checkmate. |
| **F15** | Universal 50-move & repetition-free claim across arbitrary permitted tied choices | **Hypothetical unreachable concern** (empirically discharged) | Confirmed across all `144,508` starts under **all** permitted choices and legal Black replies: `0` cycles, `0` acyclic threefold repetitions, `max L(s) = 32 <= 50`, `max_nonterminal_halfmove = 62 < 100`. |
| **F16** | Prompt checklist audit (arrival, already occupying, ties, goal reached by Black's reply) | **Valid permitted choices** (with reviewer context error `E2`) | All four checklist scenarios operated cleanly across the full domain; tied choices occurred on 6 plies of the 32-move longest witness (`1.3`, `1.1`, `3.4`, `3.6`). |

### B. Inferences (`I1`–`I14`) and Terms (§2A–§2C) in `reading.md`

| ID | Description | Classification | Disposition |
| --- | --- | --- | --- |
| **I1, I2, I3, I14** & **§2A** | Implicit chess move legality; undefined standard terms (`edge rank`, `edge file`, `board corner`, `attacked by Black's king`, `a knight's move from`, `next to`, `towards`, `halfmove clock`, `rank/file/diagonal`) | **Ordinary chess mechanics** + **remaining editorial observations** | Required for any executable implementation; unambiguous under standard chess rules. Not method defects; definitions could optionally be added editorially (not applied here). |
| **I5, I6, I7** & **§2B–§2C** | Quarter-cage uniqueness, target-cage-is-one-line, `min_size < current_size` on `2.1` | **Geometric consequences** + **editorial observations** | Verified dynamically with `0` assertion failures across all `375,060` nodes. |
| **I4, I8, I13** | Post-move evaluation immediately after White's move; `1.1` "can build" as post-move valid cage; literal exclusion of **Note** text on `3.1` | **Valid literal readings / method choices** | Implemented literally in frozen `knight_follow.py`; yielded `100%` success and `0` anomalies across all `144,508` starts. |
| **I9, I10, I11, I12** | Handling of 0-move condition-holding rules, unhandled terminal moves on continuation rules, `(*)` ties, missing cage on `3.6`/`4.1` | **Hypothetical unreachable concerns** | Strictly enforced as labelled `INSTRUCTION_GAP` / `DEEP_RED_*` / `UNIQUENESS_CLAIM_VIOLATION` in `knight_follow.py`; **none** was ever triggered on any reachable state from `phase:1`. |

### C. Wording Points (`reading.md` §5 `WP1`–`WP3` & `usability.md` §6 `U-WP1`–`U-WP3`) and Editorial Proposals (`usability.md` §5 `U-P1`–`U-P5`)

| ID | Wording point / proposal | Classification | Reconciliation |
| --- | --- | --- | --- |
| **WP1 / U-WP1** | Zero-candidate condition-holding rule: fall through vs. guarantee failure (lines 115–124) | **Hypothetical unreachable concern** (empirically moot on reachable domain) | Implemented strictly as `INSTRUCTION_GAP`; `0` occurrences across all `270,392` reachable White nodes, so both readings produce identical behavior on the entire legal KQK starting domain. |
| **WP2 / U-WP2** | Missing mate/stalemate clauses on `1.2`, `1.3`, `3.1`–`3.6`, `4.1` and Phase 1 Exit state asymmetry (lines 130–133, 141, 146–213) | **Hypothetical unreachable concern** + **remaining editorial observation** | Implemented strictly with no terminal-position exception; `0` DEEP RED terminal mismatches and `0` stalemates occurred across all `957,656` transitions, so no terminal-position exception was ever needed on the reachable domain. |
| **WP3 / U-WP3** | Rule `3.1` literal wording vs. its non-instructional **Note** (lines 12–13, 173–176) | **Valid literal reading** / **hypothetical unreachable concern** | Implemented strictly without Note filters; `0` uniqueness violations and `0` Note-claim violations occurred on the entire reachable domain from `phase:1`. |
| **U-P1 – U-P5** | Simpler geometric finishing-square wording, explicit `edge rank`/`edge file`/`attacked by Black's king` definitions, `1.2`/`1.3` "guarded" note, termination clarification, Phase 2 visual area Note (`usability.md` §5) | **Remaining editorial observations** (proposals **NOT applied**) | None of these proposals addresses a confirmed defect in the frozen instructions, and **none was applied** to `instructions.md` or `knight_follow.py`. All human-usability statements in `usability.md` remain **untested predictions**; exhaustive machine verification does not establish practical human usability. |

### D. Erratum Reconciliation (`erratum.md` `E1`–`E2` and Control Fix)

| ID | Item | Classification | Disposition |
| --- | --- | --- | --- |
| **E1** | `reading.md` F5 listed `d5` and `c6` as squares reaching both `d7` and `b5` with `BK=a8` | **Reviewer chess mistake** | Both `d5` and `c6` diagonally check `a8` (illegal with White to move). Legal examples `f5`, `d3` (2 moves) and `h4`, `e3`, `c3` (0 moves) violate `3.1 (*)` only under synthetic direct entry (`rule:3.1`), never when reached from `phase:1`. |
| **E2** | `reading.md` F16 cited `BK=b7, Q=d4, WK=h1` as a `3.4` tie without specifying Phase 3 memory | **Reviewer prose/context mistake** | Enters Phase 2 (`2.1`) from `phase:1`, and enters `3.4` under `rule:3.1` / `phase:3`. |
| **C-fix** | Pre-freeze bug in `test_measurement_controls.py` `control_06` (`p2` lacked `wq == chess.C4` guard) | **Reviewer coding mistake (fixed pre-freeze)** | Caught immediately by legality assertion before Git freeze; all 10 committed controls passed in both pre-freeze and coordinator reruns. |

---

## 4. Limitations of the Measurement Harness, Summary, and Witness Replay

1. **Witness replay vs. universality:** `/work/replay-independent.py` and `/work/replay-independent.json` prove only that the single concrete 32-White-move line from `8/8/8/8/8/7Q/2k5/K7 w - - 0 1` is legal, permitted by frozen `knight_follow.py`, repetition-free (`max_occ = 1`), and checkmate on move 32. Universal mating (`144,508/144,508`), zero failures, zero DEEP RED mismatches, `max L(s) = 32`, and `sum L(s) = 2,127,892` rest on the complete graph verification in `/work/measurement.py` (backed by 10/10 controls and independent per-start CSV aggregation).
2. **Single independent implementation (no cross-check yet):** Both `/work/knight_follow.py` and `/work/measurement.py` were authored within this independent review. While `measurement.py` was tested by 10 adversarial controls and `measurement-per-start.csv.gz` was independently re-aggregated, no comparison against the author's code, graph, or figures has yet occurred.
3. **Unserialized transition graph:** The `375,060`-node, `957,656`-edge transition graph was not saved to disk; only `measurement-summary.json`, `measurement-per-start.csv.gz`, and `stdout.log` were saved. Consequently, secondary statistics not computed during the run (such as exact per-rule invocation counts across all `270,392` White nodes, shortest-line distributions, or whether harmless *twofold* board repeats occur on some non-longest branches) cannot be read from the saved outputs without a separate run.
4. **Domain boundaries:** Only legal KQK White-to-move starts with `halfmove_clock = 0`, no castling, no en-passant, starting from `proceed to phase 1` were measured. Non-zero starting halfmove clocks and unreachable `(board, memory)` pairs are outside the method's stated starting domain (`instructions.md` lines 3–8, 104).
5. **No human usability evidence:** Algorithmic verification of all `144,508` starts establishes mathematical correctness of the frozen literal interpretation; it provides **zero** empirical evidence about human usability, error rates, or learnability.
