# Exhaustive Measurement Report: Frozen Independent KQK Knight Follow Implementation

## 1. Execution Provenance, Commands, and Preserved Artifacts

The coordinator reconstructed and executed the exact committed measurement harness and unchanged frozen selector from Git snapshot `measurement-source` (commit `c2e6f0aa76197d9b554bf9e1c599fe0842702373`, `source_reconstructed_verified: true`, `source_unchanged: true`) inside a network-disabled `bwrap` sandbox (Ubuntu WSL, PID/filesystem isolated, 6 GiB / `6,442,450,944`-byte address-space limit). Original outputs and logs are preserved verbatim under `/work/independent-results/`.

| Run | Command (inside sandbox) | Started (UTC) | Finished (UTC) | Exit Code | Stderr Bytes | Preserved Log & Outputs |
| --- | --- | --- | --- | --- | --- | --- |
| **Frozen controls rerun** | `python3 -u test_measurement_controls.py` | `2026-11-18T17:17:16.513669+00:00` | `2026-11-18T17:17:17.252403+00:00` | `0` | `0` | `/work/independent-results/frozen-controls/stdout.log` (10/10 controls passed), `status.json`, `manifest.json` |
| **Full-domain measurement** | `python3 -u measurement.py --full --progress-every 10000 --output-json /work/measurement-summary.json --per-start-csv /work/measurement-per-start.csv --output-md /work/measurement.md` | `2026-11-18T17:17:39.607799+00:00` | `2026-11-18T17:23:49.586985+00:00` | `0` | `0` | `/work/independent-results/full-independent/stdout.log`, `work/measurement-summary.json`, `work/measurement-per-start.csv.gz`, `work/measurement.md`, `status.json`, `manifest.json` |
| **Independent witness replay** | `python3 /work/replay-independent.py` | `2026-11-18T17:26:38Z` | `2026-11-18T17:26:40Z` | `0` | `0` | `/work/replay-independent.py`, `/work/replay-independent.json` |

---

## 2. SHA-256 Identities (Frozen Inputs, Harness, and Preserved Outputs)

| File | SHA-256 |
| --- | --- |
| `/work/instructions.md` | `2ea62c89c2d09ba20f6d9a97261889f044f5a9f5a0dd2e3fe361b2f9a6e978d9` |
| `/work/reading.md` | `f9300a1d60868250daa4e6deaf44da0ea92d4d517b113f62c03141ac497f9009` |
| `/work/knight_follow.py` (frozen selector, unchanged) | `eb56339d54f60cba8792f724d44cbbdf5fb64ec864bf34b31ea7a4660897c483` |
| `/work/measurement.py` (measurement harness) | `dda73b1d7ea5176948275e50218c036ba990e7ca4a77755428f2bb2b1ed1e0f1` |
| `/work/test_measurement_controls.py` | `bab18a6e2afb15329c044619e5f900684861041051c4a6e740d54150f0262722` |
| `/work/independent-results/full-independent/stdout.log` | `3b5880acd81679557c8318c358d5ec64d15c01485bedd979c5904c69a4a2579c` |
| `/work/independent-results/full-independent/work/measurement-summary.json` | `b148045f8eb19759a9f5f7f656ec1c63a4963e69e4272dde6f2506b4dde7b9de` |
| `/work/independent-results/full-independent/work/measurement-per-start.csv.gz` (stored gz / raw CSV) | `f4bc1840e26a6950512be3dda9254987a43de81a53401e3047a522043c995cf9` / `ce152dcd4547e7f52c20dfb01f7006bebdfddbbac194ff6fdff663ad7c671bd9` |
| `/work/independent-results/frozen-controls/stdout.log` | `a19630a3434fa6bb38c4c0daef95a691c186403f35a3f1f3b04a9a218eab2d65` |
| `/work/replay-independent.py` | `d5fb3c2a3f4a0eae8e08474a3c72da29c2fd14ad2e23da3efc6e0f9472bb9ae2` |
| `/work/replay-independent.json` | `cc1e47ed1dd7b05052e6c3315a3eb53ab5fba8ff20bbcef601978d55df292e14` |

All 11 file hashes in `/work/independent-results/input-hashes.json` and the uncompressed SHA-256 of `measurement-per-start.csv.gz` in `manifest.json` were independently re-verified and matched exactly.

---

## 3. Independent Derivation of Legal Starting Positions

Domain: all legal positions with exactly White king (`WK`), White queen (`WQ`), Black king (`BK`), White to move, halfmove clock `0`, no castling rights, and no en-passant square.

- Ordered triples of distinct squares `(WK, WQ, BK)`: `64 × 63 × 62 = 249,984`
- Adjacent `(WK, BK)` pairs: `4×3 + 24×5 + 36×8 = 420` → excluded triples: `420 × 62 = 26,040`
- Non-adjacent `(WK, BK)` pairs: `64 × 63 − 420 = 3,612`
- Excluded `(WK, WQ, BK)` triples where `WQ` checks `BK` (accounting for `WK` blocking rays): `79,436`
- **Exact legal KQK White-to-move starts:** `249,984 − 26,040 − 79,436 = 144,508`

Independent aggregation of `/work/independent-results/full-independent/work/measurement-per-start.csv.gz` confirmed `144,508` rows (`144,508` unique FENs), `144,508` succeeding starts, `0` failed starts, `0` audited starts, exact integer sum `2,127,892`, minimum `L(s) = 1` (`136` starts), maximum `L(s) = 32` (`64` starts), and maximum non-terminal halfmove clock `62`.

---

## 4. Exhaustive Measurement Results

| Indicator | Result |
| --- | --- |
| Legal starting positions examined | `144,508` |
| Starts that mate under every choice and reply | `144,508` (`100%`) |
| Maximum L(s) across all starts | `32` White moves (attained by `64` starts; max non-terminal halfmove clock `62 < 100`) |
| Mean L(s), weighting each starting position once | `14.725080964375675` (exact integer sum/denominator: `2,127,892 / 144,508`; reduced rational: `40,921 / 2,779`) |
| Failure types and number of affected starts | None (`0` across all 8 failure types: `instruction_gap`: 0, `stalemate`: 0, `queen_loss`: 0, `non_mate_on_4_2`: 0, `error_terminal_other`: 0, `cycle_non_terminating`: 0, `threefold_repetition`: 0, `fifty_move_draw`: 0) |
| DEEP RED instruction/continuation mismatches and affected starts | None (`0` positions, `0` starts across `deep_red_terminal_mismatch`, `deep_red_non_mate_on_4_2`, `deep_red_exit_state_mismatch`) |
| One-move claim violations, rules and affected starts | None (`0` positions, `0` starts across all `(*)` rules `3.1`, `3.2`, `3.3`, `3.5`, `4.1`, `4.2`) |
| Instruction-gap results, rules and affected starts | None (`0` positions, `0` starts across all rules) |
| Exhaustive run and draw checks complete? | **Yes.** Exhaustive over all `144,508` legal KQK White-to-move starts; complete bipartite `(board, memory)` graph (`V = 375,060`, `E = 957,656`), exact Tarjan SCC cycle check (`0` cycles), exact acyclic threefold board-history repetition check on both turns across distinct method memories (`0` triggers), and exact both-ply 50-move accounting from halfmove clock `0` (`max_nonterminal_halfmove = 62 < 100`). |

### Graph and Verification Statistics
- **Total graph nodes (`V`):** `375,060` (`270,392` White-to-move `(board, memory)` nodes; `104,668` Black-to-move `(board, post_white_memory)` nodes)
- **Total directed transitions (`E`):** `957,656`
- **Graph construction wall time:** `358.79s` (full run `~6m 10s`)
- **Tarjan SCCs:** `375,060` (`0` directly cyclic nodes, `0` nodes reaching any cycle — the entire reachable state graph is a finite DAG)
- **Acyclic threefold check:** `39,728` same-`(board, turn)` groups in `G_dag` had `≥ 3` distinct memories, `0` satisfied the exact depth-chain necessary condition `depth[v_i] >= depth[v_j] + 2 >= depth[v_l] + 4`, yielding `0` acyclic threefold repetitions on either turn.
- **Other audit categories:** `note_claim_violation`: `0`; `invariant_anomaly`: `0`.

---

## 5. Longest Mating Line Witness (Independently Replayed)

- **Start FEN:** `8/8/8/8/8/7Q/2k5/K7 w - - 0 1` (initial memory: `proceed to phase 1`)
- **End FEN:** `k7/1QK5/8/8/8/8/8/8 b - - 63 32` (checkmate on White's 32nd move, 63 plies, halfmove clock `63`)
- **L(s):** `32` White moves
- **Rule-labelled PGN:**
  ```text
  1. Qh1 {1.3} Kd3 2. Qg2 {1.1} Ke3 3. Kb1 {3.6} Kf4 4. Qh3 {3.5} Ke5 5. Qf3 {3.4} Kd4
  6. Qe2 {3.5} Kc3 7. Ka1 {3.6} Kd4 8. Qf3 {3.5} Ke5 9. Qg4 {3.5} Kf6 10. Qh5 {3.5} Ke7
  11. Qf5 {3.4} Kd6 12. Qe4 {3.5} Kc5 13. Qd3 {3.5} Kb4 14. Qc2 {3.5} Ka3 15. Kb1 {3.6} Kb4
  16. Qd3 {3.5} Kc5 17. Qe4 {3.5} Kd6 18. Qf5 {3.5} Ke7 19. Qg6 {3.5} Kd8 20. Qe6 {3.4} Kc7
  21. Qd5 {3.5} Kb6 22. Qc4 {3.5} Ka5 23. Qb3 {3.5} Ka6 24. Qb4 {3.4} Ka7 25. Qb5 {3.4} Ka8
  26. Kc2 {4.1} Ka7 27. Kc3 {4.1} Ka8 28. Kc4 {4.1} Ka7 29. Kc5 {4.1} Ka8 30. Kc6 {4.1} Ka7
  31. Kc7 {4.1} Ka8 32. Qb7# {4.2}
  ```
- **Independent replay verification (`/work/replay-independent.py` → `/work/replay-independent.json`):**
  - Every one of the `63` plies (`32` White moves, `31` Black replies) replayed cleanly against frozen `/work/knight_follow.py` and `python-chess 1.11.2`.
  - All `32` White choices were confirmed permitted by `select_moves` (`status="ok"`, `0` issues; `6` plies had tied choices: moves 1 `[1.3]`, 2 `[1.1]`, 5 `[3.4]`, 7 `[3.6]`, 11 `[3.4]`, 20 `[3.4]`; `26` plies were unique), all `31` Black replies were legal with no queen loss, all intermediate method memories matched verbatim, final state was checkmate with memory `finished (mate)`, and `max_board_occurrences_on_line = 1` (no board position repeated even twice along this witness).
  - *Scope boundary:* The witness replay independently confirms this specific 32-White-move line; universal success over all `144,508` starts rests on the complete graph measurement in `/work/independent-results/full-independent/`.

---

## 6. Untested Claims, Interpretations Required, and Harness Limitations

1. **Ordinary chess / literal interpretations baked into frozen `knight_follow.py`:**
   - Undefined terms resolved via ordinary chess geometry: `edge rank` (`1`/`8`), `edge file` (`a`/`h`), `board corner` (`a1, a8, h1, h8`), `attacked by Black's king` (Chebyshev distance 1), `a knight's move from`, `towards` in Rule `4.1`, and implicit chess move legality (`reading.md` Inferences `I1`–`I3`).
   - Post-move quarter cage predicates evaluated immediately after White's move (`I4`), and Rule `1.1` "can build" implemented as "after White's move a valid quarter cage exists" (`I8`).
   - Non-instructional **Note** text excluded per `instructions.md` lines 12–13 (`I13`).
   - Zero-candidate condition-holding rules treated as `INSTRUCTION_GAP` (`I9`) and missing mate/stalemate clauses treated strictly as `DEEP_RED` without terminal-position exceptions (`I10`) — notably, because `0` gaps and `0` DEEP RED mismatches occurred over the entire `144,508`-start reachable graph, neither alternative reading of `I9`/`I10` would have fired on any reachable position!
2. **What the measurement harness and summary do NOT establish:**
   - **No independent second implementation:** Universality relies on the correctness of `/work/knight_follow.py` and `/work/measurement.py` (mitigated by 10/10 passing controls on the exact committed harness, independent CSV aggregation, and independent witness replay, but not yet compared against any external/author implementation).
   - **No full-graph serialization:** The full `375,060`-node / `957,656`-edge transition graph was not saved to disk (only per-start outcomes in `measurement-per-start.csv.gz` and the JSON summary were saved), so post-hoc queries about rule-usage frequencies across all `270,392` White nodes or whether *twofold* repetitions occur on some non-longest branch cannot be answered from the saved summary alone without re-running.
   - **No testing of unreachable arbitrary positions under arbitrary memories:** The exhaustive run tests every legal KQK start from `initial_memory() = proceed to phase 1`. Unreachable `(board, memory)` pairs (such as `k7/8/8/5Q2/8/8/8/7K w - - 0 1` forced directly into `rule:3.1`) were only tested in bounded checks/controls, not as starting states, because `instructions.md` line 104 specifies "Start with the first phase."
   - **No non-zero starting halfmove clock:** Per `instructions.md` lines 7–8 ("We assume that the halfmove clock is zero in the starting position"), all `144,508` starts used `halfmove_clock = 0`.
   - **No human usability evidence:** Exhaustive algorithmic verification does **not** test or establish human usability.
