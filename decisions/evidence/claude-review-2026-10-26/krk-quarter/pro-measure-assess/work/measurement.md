# Stage-two measurement: KRK quarter-board (frozen first reading)

**Who did what.** The **coordinator executed the original full run** (`full-v1/`). I
did not run it.

- **My first stage-two session** wrote the harness, the controls and two smoke runs.
  It was interrupted by an account/session limit before writing `measurement-plan.md`
  or `measurement-ready.json`. Neither file exists.
- **The coordinator** committed that workspace unchanged (git commit `5d7d846`). They
  ran the start count and the full run in a network-isolated namespace with 4 workers.
  Their record says no selector or harness changes were made.
- **This completion session** assessed the retained outputs against my stage-one
  reading, code and controls and against `02-measure.md`. It added separate,
  separately hashed reanalysis scripts with retained logs (§9). It changed no original
  file and replaced no result.

**What this measures.** It measures only my frozen stage-one implementation
(`src/krk_method.py`) under the readings recorded in `reading.md`. **I make no claim of
equivalence with the author's implementation**, which I have not seen.

The four kinds of result are kept separate:

- chess outcomes (§4);
- instruction/continuation mismatches (§5);
- starred-rule claims (§6);
- instruction gaps (§7).

---

## 1. Frozen identities (SHA-256)

### Stage-one inputs and source

These were hashed before stage two in `stage2/stage1-hashes-before-stage2.txt`, and all
were re-verified unchanged in this session.

| File | SHA-256 |
|---|---|
| `instructions.md` (instruction input) | `a890c1312ce75c5477506a2085ba3e2cad3f50f1a9e9d0f52b7939e54669e467` |
| `reading.md` | `c085e9b049284a268cd269049cd5b2b59e3d29ea61b0408b3c15b8d3489f88b3` |
| `src/krk_method.py` (method selector) | `d7757f946f819727a65a389e522f0d7a562bdde3156c847f104a2728ff89530d` |
| `prompt.md` | `6922b10c40bffc8dcaa8bfdae47ef19c3595f88b384ace4ea13166f19551661e` |
| `02-measure.md` | `c4fd389bb17b552310e4b011b7a906568bccb49c4fedc9c62394c0fb0e225ba5` |
| `access.md`, `games.md`, `usability.md`, `src/krk_play.py`, `krk_probe.py`, `make_games.py`, `README.md` | as listed in `stage2/stage1-hashes-before-stage2.txt` |

### Measurement harness used by the coordinator's full run (commit `5d7d846`)

| File | SHA-256 |
|---|---|
| `stage2/harness/exhaust_core.py` (generic AND-OR graph harness) | `597abd9d0e0464ee90d0a46e3403ad7fcf18122146d4cd216e3c92d37baae586` |
| `stage2/harness/krk_adapter.py` (adapter + audits; loads the selector read-only) | `61469594d53d57e6f0b8fa424fe89c1c084710e90bd22041216a96bb9d8fdafd` |
| `stage2/harness/krk_exhaust.py` (driver) | `b7aacbccbadff1f022e851e4e7a11e032713067bb4a62a21c0076652fb389b13` |
| `stage2/harness/count_starts.py` (independent start count) | `9cd0008028fdd6fcd6792d426dd1d05f74578a925ada6e11af5c24747d92782d` |
| `stage2/controls/run_controls.py` (committed controls) | `b9f54e59d3cc7b119a0c7bbc77c8fa94109827a74092e4f16af5b5796737dacf` |
| `stage2/controls/brute.py` | `f8668c2f3b34f95c42f3dea6d8602bc8ee3b0161e564cc3baf05245dcedf17a1` |
| `stage2/controls/controls_result.json` (original control output) | `859109f29adefa31972d80c3cb18bc8632f7bcf5cb3ff1957f58f0fea6b91733` |

The coordinator recorded these same hashes before execution, in
`coordinator-provenance/coordinator-measure-access.json`.

### Version history I found (not hidden, not repaired)

`stage2/smoke/smoke_harness_sha256.txt` shows the smoke runs used two earlier versions:

- `krk_exhaust.py` `a7f4ca03…48c8`;
- `run_controls.py` `f5d80991…4c8a`.

After the smoke runs, my first session edited both files. The trace shows the edits:

- **`krk_exhaust.py`:** the repetition-witness branch was unified into `_rep_witness`.
  Only the choice of the witness path printed for repetition flags changed. Flags, L(s)
  and success are computed in the unchanged `exhaust_core.py`/`krk_adapter.py`, whose
  hashes match the smoke versions.
- **`run_controls.py`:** controls now exercise the driver's `_rep_witness`, and there
  are per-side witness keys.

The earlier file versions themselves are not retained, only their hashes and the edit
commands in the trace. The **original `controls_result.json` was produced by an earlier,
uncommitted `run_controls.py`** (its witness keys have the old `witness_2fold` format).
The committed `run_controls.py` (`b9f5…`) had **never been executed** before this
session. I ran it in reanalysis R2 (§9) without overwriting the original result.

### Python and library

Python 3.14.4 and python-chess 1.11.2, as recorded in the coordinator's log header. No
engine or tablebase was used.

---

## 2. Commands, dates, exit status (coordinator execution)

Both commands ran inside `bwrap --unshare-user --unshare-pid --unshare-net …` with
`PYTHONPATH=/mechanics`, `PYTHONDONTWRITEBYTECODE=1` and `--chdir /work`. The full
`bwrap` argument lists are in `coordinator-provenance/coordinator-measure-access.json`.

```sh
/usr/bin/python3 stage2/harness/count_starts.py
/usr/bin/python3 -u stage2/harness/krk_exhaust.py --out /work/full-v1 --workers 4 --chunk bkwk
```

- **Started:** 2026-10-26T06:49:06.87Z. **Finished:** 07:05:27.23Z (980.4 s). The
  full-run log header says 06:49:07, and its last line says `end` at 07:05:27.
- **Exit codes:** count 0, full 0. Both stderr logs are empty.
- **Retained original logs, unchanged:**
  - `coordinator-provenance/coordinator-measure-count-stdout.log`;
  - `coordinator-provenance/coordinator-measure-full-stdout.log` (per-chunk progress
    and the final summary).
- **Retained original outputs:** `full-v1/summary.json` (machine-readable summary),
  `full-v1/per_start.jsonl` (one record per start), `full-v1/witnesses.json`,
  `full-v1/chunks.jsonl`.
- **Derived:** `full-v1/longest.pgn` was extracted by the coordinator from
  `witnesses.json`.
- **Integrity:** all hashes match `coordinator-provenance/manifest.json` (R1).
- **Graphs not saved.** The harness analyses each chunk's graph in memory and discards
  it. That is stated in the manifest. It is reproducible with the command above.

---

## 3. Domain, state and checks

- **Starts.** Every position with White K+R and Black K, White to move, half-move clock
  0, no castling, no en passant.
  - **Harness:** python-chess validity gives **175,168**.
  - **Derived independently:** `count_starts.py` uses no python-chess. It counts 3,612
    non-adjacent king placements, then rook squares not giving check, with the White
    king as the only possible blocker. The coordinator's count log says **175,168**.
    Reanalysis R3 enumerates its own set and finds it identical, position by position,
    to the 175,168 FENs in `per_start.jsonl`.
- **Exploration.** Every candidate the frozen selector returns at a White node,
  including all tied choices. Every legal Black reply. No White move was chosen by the
  harness.
- **Node identity.** Board plus the full frozen `State`:
  - `next`, the pending instruction;
  - `corner`, the R2 corner;
  - `fin`, the fixed finishing squares;
  - `phase`, a label.

  A Black-to-move node also carries the candidate's state, continuation and rule. So
  method memory is retained, not just piece squares.
- **Repetition** was checked on actual board positions (board plus side to move), on
  both turns, across nodes with different method memories. A **second occurrence** is
  reported separately from a **claimable threefold repetition**. The start position
  counts as an occurrence.
- **Fifty-move rule.** The clock starts at 0. In KRK nothing resets it, since a capture
  ends the domain. A claim needs 50 moves by each side without capture. That is
  impossible if every line ends by White's 50th move. Checked as
  `L(s) ≤ 50` for the longest line, and as no infinite line (no cycle).
- **Cycles.** Strongly connected components in the method graph.

---

## 4. Result table (full-v1, produced by the coordinator's run of harness `b7aa…`/`597a…`/`6146…`)

| Indicator | Result |
|---|---|
| Legal starting positions examined | **175,168 of 175,168** (complete; derived independently, §3) |
| Starts that mate under every choice and reply | **175,168** (all) |
| Maximum L(s) across all starts | **36** White moves (reached by 1,096 starts) |
| Mean L(s), weighting each starting position once | **24.956932773109244** (exactly 4,371,656 / 175,168 = 23,759 / 952) |
| Failure types and number of affected starts | **None.** 0 starts each for: missing move (instruction gap), selector error, empty candidate set, illegal candidate, stalemate, rook lost, cycle, claimable threefold repetition, fifty-move limit |
| DEEP RED instruction/continuation mismatches and affected starts | **0 found, 0 affected starts**, within the audit scope stated in §5 |
| One-move claim violations, rules and affected starts | **0 found, 0 affected starts**, within the audit scope stated in §6 |
| Instruction-gap results, rules and affected starts | **0** (no `InstructionGap` raised at any reachable node, for any rule) |
| Exhaustive run and draw checks complete? | **Yes, for this implementation.** All starts, all permitted White candidates, all Black replies. Repetition checked on both turns across method memories. Fifty-move limit checked. No cycles. Not established for other readings (§8) |

**Distribution of L(s)** (starts per value):

| L | starts |
|---|---|
| 2 | 8 |
| 3 | 1,832 |
| 4 | 88 |
| 5 | 328 |
| 6 | 444 |
| 7 | 804 |
| 8 | 896 |
| 9 | 1,436 |
| 10 | 1,596 |
| 11 | 1,852 |
| 12 | 2,328 |
| 13 | 2,572 |
| 14 | 2,328 |
| 15 | 3,504 |
| 16 | 2,648 |
| 17 | 2,920 |
| 18 | 5,820 |
| 19 | 4,492 |
| 20 | 5,144 |
| 21 | 7,740 |
| 22 | 5,816 |
| 23 | 8,204 |
| 24 | 9,800 |
| 25 | 7,008 |
| 26 | 11,020 |
| 27 | 10,432 |
| 28 | 9,236 |
| 29 | 14,872 |
| 30 | 9,332 |
| 31 | 7,684 |
| 32 | 11,632 |
| 33 | 5,648 |
| 34 | 7,256 |
| 35 | 7,352 |
| 36 | 1,096 |

No start has L = 1.

Because every start succeeded and the run is complete, the all-start maximum and mean
are defined. The universally successful cohort is the whole domain (denominator
175,168).

### 4.1 Chess outcomes

Every permitted line from every start ends in checkmate:

- no stalemate;
- no rook loss;
- no missing or illegal move;
- no non-terminating play;
- no claimable draw.

The instructions' note "Following the rules leads to mate within 50 White moves" holds
for this implementation: the maximum is 36.

### 4.2 Repetition (not a failure; reported as required)

- **A second occurrence is reachable.** Some position occurs twice on some permitted
  line in 166,632 starts:
  - twofold on White's turn: 166,632 starts;
  - twofold on Black's turn: 166,248 starts;
  - no twofold at all: 8,536 starts.
- **Claimable threefold: 0 starts.** No position occurs three times on any line.
- **Witness** for both turns (start index 9, `8/8/8/8/8/3R4/8/K1k5 w - - 0 1`), replayed
  in R4:

  ```
  1. Rb3 {C4} Kd2 2. Rb1 {C2} Ke2 3. Kb2 {R2} Kf3 4. Rc1 {R2 step 2} Kg4 5. Rc3 {R1} Kh5
  6. Kb3 {R4} Kh4 7. Kc4 {R2} Kh5 8. Rd3 {R2 step 2} Kg6 9. Rd5 {R1} Kf7 10. Kd4 {R4} Ke8
  11. Ke5 {R2} Kf8 12. Rd6 {R2 step 2} Kg8 13. Rf6 {R1} Kh8 14. Ke6 {R4} Kh7
  15. Kf7 {R2} Kh8 16. Rg6 {R2 step 2} Kh7 17. Rf6 {MF2} Kh8 18. Rh6# {MF1}
  ```

  Each repeated position carries a different method memory at each occurrence:

  | Position | First occurrence | Second occurrence |
  |---|---|---|
  | `8/5K1k/5R2/8/8/8/8/8 b` (Black to move) | after 15.Kf7 {R2}, memory: R2 step 2 pending, corner h8 | after 17.Rf6 {MF2}, memory: `only MF1`, finishing squares (file; corner h8; rook g6; king f7) |
  | `7k/5K2/5R2/8/8/8/8/8 w` (White to move) | after 15…Kh8, memory `next=('r2step2',), R2corner=h8` | after 17…Kh8, memory `next=('only','MF1'), fin=(file; h8; g6; f7)` |

  The rook goes f6–g6–f6. R2 step 2 builds the target cage directly. Phase four is
  then skipped because its entry fails, and MF2 steps the rook back.

  This is a second occurrence only. It is neither a claimable draw nor a cycle. The
  harness witness stops at the repeat. Move 18 (`Rh6#`, MF1, the only candidate) was
  confirmed with the frozen selector in R4b (`stage2/reanalysis/witness_completion.py`,
  `.log`).

---

## 5. DEEP RED: instruction/continuation mismatches (separate from chess outcomes)

**Result: no mismatch was found at any reachable node of any start. Affected starts: 0.**

**What was audited on every permitted branch:**

1. **A game-ending White move whose rule requires a Black reply and a continuation.** A
   mate or stalemate by any candidate whose continuation is not:
   - the mating task ("play it through to checkmate"; Z1/C1/B1 and its continuation);
   - or MR1/MF1 ("That is mate").

   Harness flag `DEEP_RED`: 0. R3 re-check: 0.

   Under this implementation, no "Then after any Black move …" rule ever ended the game.
2. **A stated terminal claim not fulfilled.** That is an MR1/MF1 move or the last
   mating-task move that is not mate. Harness `TERM_CLAIM`: 0. R3: 0.
3. **Stated phase exit states.** Checked when the selecting rule's phase changes, after
   Black's reply, and at mate:

   | Phase | Stated exit state |
   |---|---|
   | 0 | mate |
   | 1 | connected or checkmate |
   | 2 | a cage or checkmate |
   | 3 | a one-line cage |
   | 4 | the target cage |
   | 5 | checkmate |

   Harness `EXIT_MISMATCH`: 0.
4. **Continuations that cannot be carried out.** Such a case raises a labelled gap in
   the frozen code:
   - "play MR1/MF1" with nothing to play;
   - "continue with R1" without a cage;
   - R2 step 2 impossible;
   - B4's lookup with no shared line;
   - finishing squares requested without a one-line cage.

   0 at every node (§7).
5. **The mating-task limit** "at most three White moves … The limit applies to the whole
   task". Harness `TASK_LIMIT`: 0.

**Scope limits of this audit (unresolved, not cleared):**

- The audit checks the frozen implementation's continuations. Where my reading made a
  choice the text does not state (reading.md I3, I5, I6, I7, I8, I9, I10, I13), a
  mismatch under another reading is not excluded. For example, with "play MR1" read as
  "continue at MR1" instead of "only MR1", or with "confined to" read as mobility
  (I6). For I6 this was measured (R3): at all 35,352 reachable White-to-move
  target-cage nodes, and at every node where FR3/FF3 built the target cage, Black's
  king could reach no square outside the two target-cage squares. So the two readings
  of I6 coincide on every reachable position.
- Phase-zero's stated exit state "mate" depends on the mating-task search succeeding. It
  did at every reachable node (no gap), but the instructions do not teach that search
  (reading.md F2).

---

## 6. One-move ("*") claims (separate)

**Result: no violation found at any reachable node. Affected starts: 0.**

- **Several moves.** Every starred rule supplied exactly one move wherever it supplied
  a move. The rules are R1, R2 step 1 (label `R2`), R2 step 2, R3, FR1–FR5, FF1–FF5,
  MR1, MR2, MF1 and MF2. Harness `ONE_MULTI`: 0. R3 independent re-check: the maximum
  candidate count for every starred rule is 1 (table below).
- **No move where the rule applies.** Two forms are counted:
  - a starred rule that was required and raised a labelled gap (R2 step 2, "play
    MR1/MF1");
  - a starred rule that was consulted, gave nothing although its move-independent
    condition held, and then let the selector move on. This covers R3, FR4/FF4,
    FR5/FF5, MR1/MF1 and MR2/MF2.

  Harness `ONE_NONE`: 0. R3 independent re-derivation from the dispatch order, without
  the observation hook: 0.
- **Interpretation used, and its limit.** Rules whose condition is "If … can move …"
  (R1, R2, FR1–FR3, FF1–FF3) are treated as not applying when no such move exists. So
  they cannot "apply and supply no move". Under a reading where, for example, FR1
  "applies" whenever the rook is not on the final rook target, other positions would be
  counted. That reading was not measured.
- **Audit-code controls.** The toy controls test the several-moves flag but not the
  no-move path. Reanalysis R5/R5b (§9) put constructed, mostly unreachable memories
  through both audit implementations. The gap form fired, for "play MR1/MF1" and for
  FR5/FF5/MR1/MR2 with no move. The hook form fired, for FR4/FF4 where the selector
  moved on. The several-moves flag fired, for FR5/FF5 on constructed memories. The two
  implementations agreed on every node. The R3 no-move path never fired, even on
  constructed memories (all 87,808 cage boards with `continue with R3`), so that path
  is untested by any control.

Largest candidate set per rule, over all reachable nodes (R3):

| Group | Rule: largest candidate set |
|---|---|
| Starred | R1 1, R2 1, R2 step 2 1, R3 1, FR1–FR5 1, FF1–FF5 1, MR1 1, MR2 1, MF1 1, MF2 1 |
| Unstarred, phases zero to two | Z1 18 (mating task, first move), C1 14, B1 11, C2 3, C3 3, C4 6, B2 2, B3 2, B4 2 |
| Unstarred, later | R4 2, mating task (later moves) 12 |

---

## 7. Instruction gaps (separate)

**Result: 0 labelled instruction-gap results at any reachable node, for any rule.
Affected starts: 0.** No `InstructionGap` was raised by the selector or by
`after_black` (harness `FAIL_GAP`: 0; R3: 0).

None of the gap-risk situations named in stage one was reached:

- F1, B4's lookup;
- F2(b), no mate in three;
- F3, a cage both one-rank and one-file;
- F4, R2 step 2 impossible;
- F12, a phase-three or phase-four precondition missing.

Reachability details for those situations are in §9 (R6). These remain **wording
findings** in `reading.md`. They are unreached by this implementation, not resolved by
the text.

---

## 8. Longest line (one witness of L = 36)

Start index 2903, `8/8/8/8/8/4R3/8/1K1k4 w - - 0 1`. Black's replies are those of the
longest permitted line. Selecting rule in braces. Replayed against the frozen selector
in R4: every move was a candidate of the recorded rule.

```
[FEN "8/8/8/8/8/4R3/8/1K1k4 w - - 0 1"]
1. Ra3 {C4} Kd2 2. Ra1 {C3} Kc3 3. Ra2 {B2} Kb3 4. Ka1 {R3} Kc4 5. Rb2 {R1} Kd4
6. Ka2 {R4} Kc3 7. Ka3 {R3} Kd3 8. Kb3 {R2} Ke4 9. Rc2 {R2 step 2} Kd3 10. Kb2 {R3} Ke4
11. Rc3 {R1} Ke5 12. Kb3 {R4} Kd4 13. Kb4 {R3} Ke4 14. Kc4 {R2} Kf5 15. Rd3 {R2 step 2} Ke4
16. Kc3 {R3} Kf5 17. Rd4 {R1} Kf6 18. Kc4 {R4} Ke5 19. Kc5 {R3} Kf5 20. Kd5 {R2} Kg6
21. Re4 {R2 step 2} Kf5 22. Kd4 {R3} Kg6 23. Re5 {R1} Kg7 24. Kd5 {R4} Kf6 25. Kd6 {R3} Kg6
26. Ke6 {R2} Kh7 27. Rf5 {R2 step 2} Kg6 28. Ke5 {R3} Kh7 29. Rf6 {R1} Kh8 30. Ke6 {R4} Kg7
31. Ke7 {R3} Kh8 32. Rf7 {R1} Kg8 33. Kf6 {FR5} Kh8 34. Kg6 {FR3} Kg8 35. Rf6 {MR2} Kh8
36. Rf8# {MR1}
```

Memory along the line, from R4's replay:

- moves 1–2: `enter 0`, then `continue with C1` after C4;
- move 3: `enter 2` after C3;
- move 4: `enter 3` after B2;
- moves 5–32: `continue with R1`, with `R2 step 2 pending, corner h8` before moves 9,
  15, 21 and 27;
- from move 33: finishing squares (rank; corner h8; rook f7; king g6);
- move 35: `continue with MR1`;
- move 36: `only MR1`.

Final position `5R1k/8/6K1/8/8/8/8/8 b`, checkmate. Only the C4 move (3 candidates), the
C3 move (2) and the R4 moves (2) had ties on this line.

---

## 9. Independent assessment in this session (separate identities; no original changed)

All scripts are in `stage2/reanalysis/`, and each log is retained beside its script.
`stage2/reanalysis/reanalysis_sha256_before_full.txt` records the script hashes:

- **R3 (`independent_check.py`) and R6:** recorded *before* their full runs.
- **R1, R2, R4, R5 and R5b:** recorded immediately *after* their (short) runs. None of
  those files was edited after running.

`stage2/reanalysis/completion_sha256.txt` lists the final hashes of every file this
session created, including this report and the access addendum. The report's own hash
there is from before this paragraph was added. These are **reanalyses**: they check the original result and do not
replace it.

| Id | Script (log) | What it does | Outcome |
|---|---|---|---|
| R1 | `verify_outputs.py` (`verify_outputs.log`) | Hashes against the manifest. Recomputes the summary from `per_start.jsonl`. | All hashes match. 175,168 unique, contiguous records. Summary reproduced exactly. 0 node findings in all 3,612 chunks |
| R2 | `run_controls_committed.py` (`run_controls_committed.log`, `controls_committed_result.json`) | Runs the **committed** `run_controls.py` (`b9f5…`) for the first time, writing to a separate file. | All 14 controls and 6 hook-identity checks pass (cases listed below). Original `controls_result.json` unchanged (hash re-checked) |
| R3 | `independent_check.py` (`independent-v1.stdout.log`, `independent-v1/`; trial `independent-trial20*`) | Independent full-domain re-exploration. Own traversal code. Frozen selector loaded without the hook. Own start enumeration. Repetition by a different algorithm: per-path maximum occurrence counts by dynamic programming, not pairwise reachability. Own continuation, starred-rule and gap audits. I6 sensitivity. | **0 mismatches against full-v1 on all 175,168 starts** in L(s), success, twofold on each turn and threefold. Same max 36, mean 24.956932773109244 and distribution. No findings of any kind. 8 workers, 1,081 s, exit 0 |
| R4, R4b | `replay_witnesses.py` (`replay_witnesses.log`), `witness_completion.py` (`witness_completion.log`) | Replays the longest line and both repetition witnesses move by move with the frozen selector, without the harness. | All moves are candidates of the recorded rule. Repeated positions carry distinct memories (§4.2) |
| R5 | `audit_controls.py` (`audit_controls.log`) | Audit controls on constructed memories (`continue with R1`, FR1/FF1, `only MR1/MF1`). Compares the harness adapter's audit with R3's. | The gap form of the no-move audit fires. 0 disagreements. The hook form did not fire, so R5b was added |
| R5b | `audit_controls_hook.py` (`audit_controls_hook.log`) | Enters R3, FR4/FF4, FR5/FF5, MR1/MF1 and MR2/MF2 directly with constructed memories. | The hook form fires (FR4/FF4 → FR5/FF5). The several-moves flag fires (FR5/FF5). 0 disagreements. The R3 no-move form never fired |
| R6 | `scan_stage1_findings.py` (`scan_stage1_findings.log`, `.json`) | Reachability of the stage-one finding situations over all reachable nodes. | See §9.1 |

The R2 controls cover:

- success;
- a failing tied choice (one mate, one stalemate);
- a constant-memory cycle;
- twofold and threefold on White's and on Black's turn, across distinct memories;
- a gap on one branch;
- 50 against 51 White moves;
- DEEP RED;
- a false terminal claim;
- a starred rule with several moves;
- an illegal move;
- material loss.

Each control is cross-checked by brute-force path enumeration with the full move
history. **These controls test the harness, not the method.**

How to reproduce, with python-chess 1.11.2 importable:

```sh
python3 -I /work/stage2/reanalysis/verify_outputs.py
python3 /work/stage2/reanalysis/run_controls_committed.py
python3 -u /work/stage2/reanalysis/independent_check.py --out <new dir> --workers 8
python3 /work/stage2/reanalysis/replay_witnesses.py
python3 /work/stage2/reanalysis/audit_controls.py
python3 /work/stage2/reanalysis/audit_controls_hook.py
python3 -u /work/stage2/reanalysis/scan_stage1_findings.py --workers 10
```

The `R3` heading "independent" means independent code written by me. It is not an
independent reviewer, and it shares my reading and my selector.

### 9.1 Stage-one findings: reachability under the frozen implementation (R6)

Counts are of starts that can reach the situation, and of distinct (board, memory) nodes.

| Stage-one finding | Situation | Reached? |
|---|---|---|
| F1, B4 lookup undefined after its own move | B4 played | 48,888 starts, 1,176 nodes |
| | Then no cage after Black's reply → "continue with B1" | 48,888 starts |
| | B2 then supplied the move | 47,664 starts |
| | B1's mating task then supplied the move | e.g. 1,312 starts |
| | **A second B4 in a row** (the undefined case) | **never** |
| F3, cage both one-rank and one-file at phase-four entry | | **never** |
| F4, R2 step 2 impossible | R2 step 2 played | 166,328 starts, 1,392 nodes; always exactly one move, never impossible |
| F5, C2/B2/B3 candidate that stalemates (or mates) | | **never** |
| F6, FR4/FF4 condition true without a move | | **never** (§6) |
| F7, king already on the final king target with the rook not on the final rook target | | **never**, so FR4/FF4 never moved the king off it |
| F7, the converse: rook on the final rook target, king not yet on the final king target | handled by FR3/FR5 | 173,328 starts |
| F8, goal reached by Black's reply | B4's conditional → cage after Black's reply → phase three | 13,744 starts |
| | "Proceed to phase three" with phase three skipped because a one-line cage already exists | 45,180 starts |
| | Phase five entered via its entry check because the target cage was present on arrival (e.g. R2 step 2 built it, as in the §4.2 witness) | 166,248 starts |
| | Phase five reached by FR3/FF3 "continue with MR1/MF1" | 165,944 starts |
| F2, mating task | Z1 entered | 1,824 reachable nodes |
| | First-move tie sizes: Z1 | 1–18 |
| | First-move tie sizes: C1 | 8–14 |
| | First-move tie sizes: B1 | 6–11 |
| | No mate in three (F2(b)) | **never** |
| F12, missing preconditions in phase three/four | | **never** |

These situations are **unreached** under my implementation. The wording findings
themselves stay open (§11).

---

## 10. Untested claims and interpretations still needed

These measured results hold only under these readings (details in `reading.md` §3). No
alternative reading was implemented or measured as a separate result.

- **I10 / F2, the mating task.** Every move keeping a forced mate within the remaining
  budget is a candidate. Not measured: "only a shortest mate", or "one specific line".
  The candidate sets at Z1/C1/B1 would shrink (up to 18 first moves now), and L(s) for
  phase-zero starts could fall.
- **I6, "confined to two neighbouring edge squares".** Measured as equivalent on
  reachable nodes (§5).
- **I7, "play MR1".** Only MR1 is consulted. The "continue at MR1" reading is unmeasured.
  It would only matter if MR1 supplied nothing, which never happened.
- **I1, "first phase" = phase zero.** Not measured otherwise. Starting at phase one
  would remove all Z1 play (1,824 starts enter phase zero).
- **I3, "building/creates/re-establishes".** Read as "a cage exists after the move".
  I5, R2 step 2 is committed with a remembered corner. I8, when the finishing squares
  are fixed. I9, a condition-true rule with no legal move "supplies no candidate".
  I11/I12, the R3 and FR2 details. I13, a phase-three entry without a cage. All of
  these are untested alternatives.
- **The starred-rule audit interpretation** in §6 ("If … can move" rules cannot apply
  without a move).
- **Usability claims** in `usability.md` are predictions and are not measured here.

## 11. Unresolved questions and incompleteness

- **Wording findings remain.** The text-level findings in `reading.md` (F1–F13 and the
  three main wording points) are not resolved by a clean measurement. **The
  instructions are not declared fully confirmed.** No measured red, starred or gap
  finding remains for this implementation. But that is conditional on the readings in
  §10, and on my implementation being a faithful reading. Code equivalence with the
  author is not claimed and was not tested.
- **Process gaps.**
  - No `measurement-plan.md` or `measurement-ready.json` exists, because the first
    session was interrupted. The pre-execution freeze relied on the coordinator's commit
    and hash record instead of my ready file.
  - The committed controls were first executed after the full run (R2). The original
    control result came from an earlier, uncommitted controls version.
  - The earlier smoke-run harness versions are retained only as hashes.
- **Graphs not retained** (by design). Witnesses are limited to those in
  `witnesses.json`, plus my replays.
- **The R3 no-move audit path** was never exercised by any control (§6).
- **My first session's trace ended at its last tool call.** Nothing after the
  interruption exists from that session.
