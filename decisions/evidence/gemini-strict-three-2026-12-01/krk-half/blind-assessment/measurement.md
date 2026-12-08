# Independent Measurement Assessment: KRK Half-Board (`measurement.md`)

## 1. Summary Table

| Indicator | Result |
| --- | --- |
| Legal starting positions examined | `175,168` |
| Starts that mate under every choice and reply | `175,168` (`100%`; exact ratio `175168 / 175168`) |
| Maximum L(s) across all starts | `37` White moves (`73` plies; attained on `60` starting positions) |
| Mean L(s), weighting each starting position once | `18.143610705151627` (`3,178,180 / 175,168` = `794,545 / 43,792`) |
| Failure types and number of affected starts | None — `0` affected starts in every category (union failed starts: `0`) |
| DEEP RED instruction/continuation mismatches and affected starts | `0` offending transitions; `0` affected starts |
| One-move claim violations, rules and affected starts | `0` offending states (neither `0` moves nor `>1` moves on any `*` rule); `0` affected starts |
| Instruction-gap results, rules and affected starts | `0` offending states; `0` affected starts |
| Exhaustive run and draw checks complete? | Yes — all `175,168` legal starts independently enumerated; `(turn, board, MethodMemory)` cycles, actual 2nd/3rd board occurrences across distinct memories on both turns, stalemate, rook loss, and the 50-move limit (`halfmove_clock < 100` / `L(s) <= 50`) all checked exhaustively |

---

## 2. Provenance: Coordinator Offline Execution vs. Reviewer Assessment

### 2.1 Coordinator Offline Execution (`/work/measurement-receipt/`)
- **Git freeze commit:** `85a0a5017abaeebf43d9b61e87cfb61dae87ef50` ([receipt.json](file:///work/measurement-receipt/receipt.json))
- **Execution environment:** Offline WSL, private PID and network namespace, temporary home without reviewer profile.
- **Exact command executed:**
  ```text
  runuser -u kqkreview -- /var/tmp/gemini-three-3323d740/offline review /usr/bin/bash /work/run-measure.sh
  ```
  which invoked:
  ```text
  /usr/bin/python3 /work/measure_harness.py --all-starts --resume --checkpoint-every 50000 --out-dir /work/blind-results --report-md /work/measurement.md
  ```
- **Start / End timestamps (UTC):** `2026-12-01T08:56:48.700470+00:00` to `2026-12-01T08:57:38.547521+00:00` (`49.85` seconds wall time).
- **Exit code & peak memory:** `exit_code = 0`, peak RSS `515.33 MiB`.
- **Original log SHA-256 (`measurement-receipt/run.log` and `blind-results/run.log`):**
  `e068cfe41060f4b5a881484f47b0401d776328b0d3af71a4f5024f7d5e934ef2`

### 2.2 Frozen Input, Selector, and Harness SHA-256 Hashes
Verified identical in [receipt.json](file:///work/measurement-receipt/receipt.json), [frozen-hashes.sha256](file:///work/blind-results/frozen-hashes.sha256), and [measurement-summary.json](file:///work/blind-results/measurement-summary.json):
- [instructions.md](file:///work/instructions.md): `2be3ea6db90f9e6a342ea10007eccb246f9ee9f3f362136bdb9950e810dc2e8c`
- [prompt.md](file:///work/prompt.md): `bcd74f9c65a077d5638b3132658fa28583a3c8ae4d845ef2567855de775e84c7`
- [02-measure.md](file:///work/02-measure.md): `58c8c97fb696ebdc00577b4ab8bc744f2dd6c9eaf51994b1150164a59764f1df`
- [reading.md](file:///work/reading.md): `815b4092ce727dd7c3262b104bae4115c13e8d323d3c4d56dc004070611e7f01`
- [selector.py](file:///work/selector.py) (frozen method source): `a3dfb5cda226470862b0e341d2347bf7439a08eed56f55bb9171ac89ee3f0f9c`
- [measure_harness.py](file:///work/measure_harness.py) (frozen harness source): `5206401bce79f0e7e79933e1f8f4f16b6f764b48f7c86236111de7ca6422a651`
- [test_controls.py](file:///work/test_controls.py): `5be74c8a82a3739c6aef5f3d72861535929f00ab64c7386d125185a1021d51ba`
- [run-controls.sh](file:///work/run-controls.sh): `81347301b6c59e3ced329ccbef386c23cebd4d699ee42666465d552356409c48`
- [run-measure.sh](file:///work/run-measure.sh): `a7d2556434e50dadf06886cdf81babff3eb8d450162e7d909b9bee230af87a5a`

### 2.3 Independent Reviewer Assessment Checks (Post-Run)
Separately from the coordinator's offline execution, in this assessment step I:
1. Verified the `run.log` SHA-256 digest and confirmed none of the frozen Stage-1 or Stage-2 source files changed.
2. Independently cross-checked the legal start denominator `175,168` by direct geometric ray-obstruction counting without `python-chess`:
   - Ordered distinct-square triples `(WK, WR, BK)`: $64 \times 63 \times 62 = 249,984$.
   - Subtract adjacent-king triples ($420$ adjacent king pairs $\times 62$ rook squares $= 26,040$): $223,944$.
   - Subtract non-adjacent-king triples where `WR` attacks `BK` along a rank or file without `WK` strictly between them ($48,776$): **$175,168$**.
3. Parsed [per-start.tsv](file:///work/blind-results/per-start.tsv) directly and confirmed `175,168` rows, `175,168` universal successes, exact integer sum $\sum_{s} L(s) = 3,178,180$, min $L(s) = 1$, max $L(s) = 37$ (`60` starts), and `0` rows with any failure, `DEEP RED`, `(*)`, or `InstructionGap` flag.
4. Replayed all `73` plies (`37` White moves) of the longest mating witness from [witnesses.json](file:///work/blind-results/witnesses.json) step-by-step against `python-chess` legality and frozen [selector.py](file:///work/selector.py).

---

## 3. Exact Counts, Graph Structure, Distributions, and Audits

### 3.1 Reachable State-Memory Graph Totals
- **Reachable `(turn, board, MethodMemory)` nodes:** `384,936` (exported in [graph-nodes.tsv.gz](file:///work/blind-results/graph-nodes.tsv.gz))
- **Reachable directed move edges:** `643,944` (exported in [graph-edges.tsv.gz](file:///work/blind-results/graph-edges.tsv.gz))
- **Distinct `MethodMemory` states reached:** `16` (exported in [graph-memories.tsv](file:///work/blind-results/graph-memories.tsv))
- **Non-trivial SCC / cycle seed nodes:** `0`

### 3.2 Failure Categories and Draw / Repetition Audits
Failure categories (which may overlap in general; none occurred here):
- `instruction_gap_missing_move`: `0 / 175,168`
- `illegal_instructed_move`: `0 / 175,168`
- `stalemate_or_insufficient_material`: `0 / 175,168`
- `loss_of_rook`: `0 / 175,168`
- `state_memory_cycle_non_terminating`: `0 / 175,168`
- `claimable_threefold_repetition`: `0 / 175,168` (`0` cycle nodes, `0` White-turn 3rd-occurrence seeds in `G_DAG`, `0` Black-turn 3rd-occurrence seeds in `G_DAG`)
- `fifty_move_limit_reached` (`halfmove_clock >= 100` / $L(s) > 50$): `0 / 175,168` (maximum non-capture plies reached on any branch from any start is $2 \times 37 - 1 = 73 < 100$)

**Second vs. Third Board Occurrence Audit Across Distinct Memories:**
- `8,673` multi-memory candidate target nodes in `G_DAG` were audited via exact bitset reachability.
- Exactly **`240`** starting positions (e.g., `8/8/8/8/8/2R5/k7/2K5 w - - 0 1`, `8/8/8/8/8/3R4/k7/2K5 w - - 0 1`) have a permitted branch that visits the **same White-to-move board twice** across distinct `MethodMemory` states (`pointer=INITIAL` at move 1 vs. `pointer=RULE_1_1` during Phase-one edge/corner manoeuvring), `0` reach a 2nd Black-to-move board occurrence, and **`0`** reach a **3rd** occurrence on either turn (`dag_rep3_seed_nodes_white = 0`, `dag_rep3_seed_nodes_black = 0`). Because a second occurrence is not a claimable draw in chess, all `240` starts succeed cleanly.

### 3.3 Exact Distribution of Per-Start Longest Mating Line $L(s)$
Across all `175,168` starts ($\sum_{k=1}^{37} n_k = 175,168$, $\sum_{k=1}^{37} k \cdot n_k = 3,178,180$):

| $L(s)$ | Starts $n_k$ | $L(s)$ | Starts $n_k$ | $L(s)$ | Starts $n_k$ | $L(s)$ | Starts $n_k$ |
| :---: | ---: | :---: | ---: | :---: | ---: | :---: | ---: |
| 1 | 168 | 11 | 10,532 | 21 | 9,336 | 31 | 2,528 |
| 2 | 456 | 12 | 7,712 | 22 | 4,092 | 32 | 1,672 |
| 3 | 480 | 13 | 7,796 | 23 | 5,612 | 33 | 1,928 |
| 4 | 1,388 | 14 | 8,280 | 24 | 7,332 | 34 | 1,928 |
| 5 | 864 | 15 | 9,116 | 25 | 6,552 | 35 | 1,352 |
| 6 | 2,220 | 16 | 10,716 | 26 | 4,344 | 36 | 568 |
| 7 | 2,096 | 17 | 9,872 | 27 | 3,144 | 37 | 60 |
| 8 | 4,364 | 18 | 5,844 | 28 | 4,204 | — | — |
| 9 | 6,592 | 19 | 8,444 | 29 | 4,460 | **Total** | **175,168** |
| 10 | 7,144 | 20 | 8,520 | 30 | 3,452 | **$\sum L(s)$** | **3,178,180** |

### 3.4 Reachable Rule-Edge Usage Counts (Exact Rank/File Symmetry Check)
Every rule and manoeuvre step in `instructions.md` was exercised on the reachable graph, with exact 1-to-1 transpose symmetry between rank and file rules:
- **Phase zero:** `0.1.1`: `28` | `0.1.2`: `28` | `0.1.3`: `24` || `0.2.1`: `28` | `0.2.2`: `28` | `0.2.3`: `24`
- **Phase one:** `1.1`: `125,656` | `1.2`: `7,984` | `1.3`: `5,488` | `1.4`: `656`
- **Phase two (`rank` vs. `file`):**
  - `2.R1`: `52,232` vs. `2.F1`: `52,232`
  - `2.R2`: `8,016` vs. `2.F2`: `8,016`
  - `2.R3`: `11,528` vs. `2.F3`: `11,528`
  - `2.R4`: `1,384` vs. `2.F4`: `1,384`
  - `2.R5`: `640` vs. `2.F5`: `640`
  - `2.R5.1`: `120` vs. `2.F5.1`: `120`
  - `2.R5.2`: `40` vs. `2.F5.2`: `40`
  - `2.R6`: `34,848` vs. `2.F6`: `34,848`
  - `2.R7`: `1,188` vs. `2.F7`: `1,188`

---

## 4. Longest Permitted Mating Line Witness ($L(s) = 37$ White Moves)

Also saved as standalone files at [longest-game.pgn](file:///work/longest-game.pgn) and [longest-game.md](file:///work/longest-game.md) (and raw JSON in [witnesses.json](file:///work/blind-results/witnesses.json)).

- **Starting FEN:** `8/8/8/8/8/1k6/8/K1R5 w - - 0 1` (`Ka1, Rc1, kb3`, no initial half cage)
- **Final FEN:** `7R/8/8/8/8/8/5K1k/8 b - - 73 37`
- **Length:** `37` White moves (`73` plies; exercises Phase one `1.3` -> `1.1` into Phase two `file` play `2.F2`, `2.F6`, `2.F7`, `2.F1`, `2.F4`)
- **Reproducible single-line verification command:**
  ```bash
  /work/run_selector.sh --fen "8/8/8/8/8/1k6/8/K1R5 w - - 0 1" --moves \
    c1h1 b3c3 h1b1 c3d2 b1b8 d2c3 a1a2 c3c4 a2a3 c4c5 a3a4 c5c6 a4a5 c6d7 \
    b8b1 d7c6 b1b2 c6c7 a5a6 c7d6 b2c2 d6d5 a6b5 d5d4 c2c8 d4d3 b5b4 d3e4 \
    c8d8 e4e5 b4c4 e5e6 c4c5 e6f7 d8d1 f7e6 d1d2 e6e7 c5c6 e7f6 d2e2 f6f5 \
    c6d5 f5f4 e2e8 f4f3 d5d4 f3g4 e8f8 g4g5 d4e4 g5g6 e4e5 g6h7 f8f1 h7g6 \
    f1f2 g6g7 e5e6 g7h6 f2g2 h6h5 e6f5 h5h4 g2g8 h4h3 f5f4 h3h2 f4f3 h2h1 \
    f3f2 h1h2 g8h8
  ```

```pgn
[Event "KRK Half-Board Longest Permitted Mating Line Witness"]
[Site "/work"]
[Date "2026.12.01"]
[White "KRK Half-Board Frozen Selector"]
[Black "Longest-Line Adversary"]
[Result "1-0"]
[SetUp "1"]
[FEN "8/8/8/8/8/1k6/8/K1R5 w - - 0 1"]

1. Rh1 {1.3} Kc3 2. Rb1 {1.1} Kd2 3. Rb8 {2.F2} Kc3 4. Ka2 {2.F6} Kc4
5. Ka3 {2.F6} Kc5 6. Ka4 {2.F6} Kc6 7. Ka5 {2.F6} Kd7 8. Rb1 {2.F2} Kc6
9. Rb2 {2.F7} Kc7 10. Ka6 {2.F6} Kd6 11. Rc2 {2.F1} Kd5 12. Kb5 {2.F6} Kd4
13. Rc8 {2.F7} Kd3 14. Kb4 {2.F6} Ke4 15. Rd8 {2.F1} Ke5 16. Kc4 {2.F6} Ke6
17. Kc5 {2.F6} Kf7 18. Rd1 {2.F2} Ke6 19. Rd2 {2.F7} Ke7 20. Kc6 {2.F6} Kf6
21. Re2 {2.F1} Kf5 22. Kd5 {2.F6} Kf4 23. Re8 {2.F7} Kf3 24. Kd4 {2.F6} Kg4
25. Rf8 {2.F1} Kg5 26. Ke4 {2.F6} Kg6 27. Ke5 {2.F6} Kh7 28. Rf1 {2.F2} Kg6
29. Rf2 {2.F7} Kg7 30. Ke6 {2.F6} Kh6 31. Rg2 {2.F1} Kh5 32. Kf5 {2.F6} Kh4
33. Rg8 {2.F7} Kh3 34. Kf4 {2.F6} Kh2 35. Kf3 {2.F6} Kh1 36. Kf2 {2.F6} Kh2
37. Rh8# {2.F4} 1-0
```

---

## 5. Unresolved Issues, Inherited Interpretations, and Incomplete / Out-of-Scope Audits

Under the frozen Stage-1 implementation ([selector.py](file:///work/selector.py)), all `175,168` legal KRK starting positions checkmate under every permitted White move and every legal Black reply within `37 <= 50` White moves, with `0` `DEEP RED` continuation mismatches, `0` `(*)` one-move violations, and `0` `InstructionGap` failures. However, per [prompt.md](file:///work/prompt.md#L58-L60) and [02-measure.md](file:///work/02-measure.md#L77), the following interpretive dependencies and scope boundaries remain and prevent claiming interpretation-free confirmation:

1. **Dependence on Stage-1 reading choices ([reading.md](file:///work/reading.md) Sections 2–5):**
   - **Rule `1.1` scope of `"such a move"`:** `selector.py` minimizes half-cage depth among *safe* rook moves (not attacked by Black's king or guarded by White's king). An alternative reading that only tests whether the *globally* closest geometric half-cage square is safe was **not** separately measured.
   - **Undefined chess-geometry terms:** Terms not defined in `instructions.md` (`opposite sides`, `corner`, `edge square`, `off the edge`, `neighbouring`, `a knight's move from`, `farther/farthest`, and the edge antecedent of `inward` in `2.R7`/`2.F7`/trap mates) rely on standard chess-geometry definitions encoded in `selector.py`.
   - **Conditional partial definitions (invariant-dependent):** `King approach square` (`2.R6`/`2.F6`) is explicitly undefined when `|r_BK - r_R| != 1` (or `|f_BK - f_R| != 1`), Phase two `Select rank or file` has no `"neither half cage exists"` branch, and `: mate.` steps specify no continuation if checkmate did not occur. While the exhaustive run proves these out-of-domain states are **never reached** from `INITIAL` memory (`0 / 384,936` reachable nodes), the text remains partial if entered with arbitrary corrupted memory.
2. **Single-reviewer implementation identity (prior to author comparison):**
   - Both `selector.py` and `measure_harness.py` were authored in the same isolated review context without consulting author code or reference data; comparison against an independent reference implementation belongs to a later stage.
3. **Threefold repetition claim model on White's turn:**
   - Repetition was audited exhaustively on actual `(turn, wk, wr, bk)` board history across all permitted White candidates and all legal Black replies. Because every legal Black move is included in the graph, Black's FIDE threefold-claim rights (both upon a 3rd Black-turn occurrence and by intending a legal move to a 3rd White-turn occurrence) are exhaustively checked. Uninstructed White deviations outside `selector.py` solely for White to claim a draw against itself were not explored.
4. **Starting half-move clock assumption and human usability:**
   - `instructions.md` assumes `halfmove_clock == 0` in the starting position (since $\max_s L(s) = 37$ White moves = $73$ plies, starting clocks `0..26` also avoid `halfmove_clock == 100`, while starting clocks $\ge 27$ are outside `instructions.md`'s stated domain).
   - Human usability and error rates ([usability.md](file:///work/usability.md)) are **not** tested by algorithmic enumeration.
