# Measurement: KQK knight approach (frozen first-stage implementation)

**Status: complete for both interpretations.** Every legal start, every
permitted White candidate, every legal Black reply and every reached method
memory were explored. The draw, continuation, exit-state, (*) one-move and
instruction-gap checks all completed with zero harness errors.
**Chess success** and **instruction compliance** are reported separately
below. The two runs are the exact commands from `measurement-ready.json`,
executed once each and not repeated.

## 1. Identity

| Item | Value |
| --- | --- |
| Preparation commit (harness frozen) | `1d1a954787afd028986ed485c73fa60a252f4945` (coordinator-retained before execution; coordinator commit `31315d4a273f7191c6cda2ab699e305a1db1ab21`) |
| First-stage commit (selector frozen) | `dc10c35fa0ef916db85f326b8aa26e5b073fd8de`; all 16 files unchanged |
| Pre-run verification | HEAD = `1d1a954…`; all 143 `freeze_files` and 13 `source_sha256_raw` hashes matched `measurement-ready.json` (SHA-256 `559f8fc9…4db1`) |
| Harness | v4, `stage2/harness_v4/`: `engine.py` `e05968ff…6101`, `kqk_adapter.py` `152486c6…d6a5`, `run_measurement.py` `8fa4e6e6…426f`, `count_starts.py` `52af1259…31f6` (full hashes in each run's `identity.json`, written before the run) |
| Frozen inputs (SHA-256) | `instructions.md` `be1d2187…2977`, `prompt.md` `fe569cb5…ee1`, `reading.md` `d07dccfa…bb68`, `src/kqk_method.py` `84d44c48…c42e`, `src/kqk_mechanics.py` `228f0e75…69ac`, `src/play.py` `243d6ea8…0ca69` |
| Interpreter | Python 3.13.17, standard library only; Linux x86_64 |

| Run | Exact command (from the repository root) | Start (UTC) | End (UTC) | Exit |
| --- | --- | --- | --- | --- |
| default | `mkdir -p stage2/results/harness_v4 && python3 stage2/harness_v4/run_measurement.py --interpretation default --out stage2/results/harness_v4/default > stage2/results/harness_v4/default.stdout 2>&1` | 2026-10-26T11:56:37Z | 11:57:28Z | 0 |
| strict-star | `mkdir -p stage2/results/harness_v4 && python3 stage2/harness_v4/run_measurement.py --interpretation strict-star --out stage2/results/harness_v4/strict-star > stage2/results/harness_v4/strict-star.stdout 2>&1` | 2026-10-26T11:57:48Z | 11:58:41Z | 0 |

- **Logs, original and unedited:**
  - `stage2/results/harness_v4/<interp>.stdout` (stdout and stderr merged by `2>&1`; no separate stderr exists);
  - `<interp>/run.log` (identical content);
  - `<interp>/identity.json`, `<interp>/status.json`;
  - `wrapper_times.txt` (the invoking shell's own timestamps).
- **Machine-readable summary:** `<interp>/summary.json`.

## 2. Indicators

The two interpretations gave identical results. Every number below holds for
**default** and for **strict-star** separately; `per_start.csv` and the
findings file are byte-identical between the runs.

| Indicator | Result (default) | Result (strict-star) |
| --- | --- | --- |
| Legal starting positions examined | 144,508 | 144,508 |
| Starts that mate under every choice and reply | 144,508 (all) | 144,508 (all) |
| Maximum L(s) across all starts | 33 | 33 |
| Mean L(s), weighting each starting position once | 15.5166 (= 2,242,268 / 144,508 = 80,081/5,161) | same |
| Failure types and number of affected starts | none: gap 0, stalemate 0, queen lost 0, memory cycle 0, claimable threefold 0, fifty-move 0, harness error 0 | same |
| DEEP RED instruction/continuation mismatches and affected starts | 0 positions, 0 starts | 0, 0 |
| One-move claim violations, rules and affected starts | 0 positions, 0 starts | 0, 0 |
| Instruction-gap results, rules and affected starts | 0 positions, 0 starts | 0, 0 |
| Exhaustive run and draw checks complete? | **Yes**. Repetition was checked on the actual board (pieces + side to move) on both turns across all memories. The board graph has no cycle, so no board can occur twice on any line. Fifty-move: longest line 33 ≤ 50. 0 harness errors | Yes, same |

- **How the start count was derived.** Three independent derivations agree:
  64·63·62 = 249,984 placements, minus 26,040 with adjacent kings, minus
  79,436 with Black in check, gives 144,508 (`count_starts.py`, controls).
- **Mean.** The mean is over per-start longest lines, each start weighted once.
- **Other audits.**
  - Exit states not met: 0.
  - Stated mates not achieved: 0.
  - Second board occurrences: 0.
- **Graph size.** 405,036 full states, 1,067,144 edges, 22 distinct method
  memories, 223,840 distinct boards.

**L(s) distribution** (number of starts per longest line, in White moves):

| L | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 | 16 | 17 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| starts | 408 | 192 | 792 | 1436 | 2840 | 4048 | 7288 | 8356 | 8836 | 8996 | 7508 | 8228 | 7268 | 7104 | 6176 | 5832 | 4972 |

| L | 18 | 19 | 20 | 21 | 22 | 23 | 24 | 25 | 26 | 27 | 28 | 29 | 30 | 31 | 32 | 33 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| starts | 5160 | 6412 | 5912 | 5148 | 5632 | 3360 | 3024 | 3908 | 3120 | 2088 | 2336 | 3480 | 1176 | 1008 | 2400 | 64 |

## 3. A longest line (L = 33)

There are 64 starts with L = 33. One of them, with the selecting rule on each
White move (`stage2/results/harness_v4/default/longest_line.pgn`; the
strict-star file is identical apart from its Event tag):

```
[Event "Longest mating line (default, successful cohort)"]
[SetUp "1"]
[FEN "8/8/8/8/8/7Q/2k5/K7 w - - 0 1"]
[Result "1-0"]

1. Qh1 {C3} Kd3 2. Qg2 {C1} Ke3 3. Kb1 {F4} Kf4 4. Qh3 {F3} Ke5 5. Qf3 {F3} Kd4 6. Qe2 {F3} Kc3
7. Ka1 {F4} Kd4 8. Qf3 {F3} Ke5 9. Qg4 {F3} Kf6 10. Qh5 {F3} Ke7 11. Qf5 {F3} Kd6 12. Qe4 {F3} Kc5
13. Qd3 {F3} Kb4 14. Qc2 {F3} Ka3 15. Kb1 {F4} Kb4 16. Qd3 {F3} Kc5 17. Qe4 {F3} Kd6 18. Qf5 {F3} Ke7
19. Qg6 {F3} Kd8 20. Qe6 {F3} Kc7 21. Qd5 {F3} Kb6 22. Qc4 {F3} Ka5 23. Qb3 {F3} Ka6 24. Qb4 {F3} Ka7
25. Qb5 {F3} Ka8 26. Ka2 {M1} Ka7 27. Ka3 {M1} Ka8 28. Ka4 {M1} Ka7 29. Kb4 {M1} Ka8 30. Kc5 {M1} Ka7
31. Kc6 {M1} Ka8 32. Kc7 {M1} Ka7 33. Qb7# {M2} 1-0
```

This line combines tied choices that delay progress:
- F4 king moves away from the action (moves 3, 7, 15);
- F3 hops that let Black's king run the length of the board.

All 64 L = 33 lines were replayed move by move with one persistent frozen
`Method` object, as `src/play.py` does, and each mates on White's 33rd move
(post-run reanalysis, §5).

## 4. Chess success vs instruction compliance

- **Chess success.** Under both interpretations, every one of the 144,508
  starts mates on every permitted line, within at most 33 White moves.
- **Instruction compliance in reached play** (both interpretations):
  - **DEEP RED:** no rule with a "Then after … Black move …" continuation ever
    ended the game. Game-ending White moves were made only by ZA1 (784 moves,
    from 376 positions), ZB1 (16) and M2 (72): the three rules whose stated
    result is mate. Every one was mate.
  - **(*) one-move claims:** every reached application of a (*) rule supplied
    exactly one move. The two readings differ only where a (*) rule applies
    with zero moves, which never happens in reached play, so the strict-star
    run equals the default run.

    | Rule | Reached applications | Moves supplied | Starts reaching an application |
    | --- | --- | --- | --- |
    | ZB1 | 16 | 1 every time | 16 |
    | K3 | 4,312 | 1 every time | 22,512 |
    | F1 | 832 | 1 every time | 118,040 |
    | F2 | 6,688 | 1 every time | 54,684 |
    | M2 | 72 | 1 every time | 144,116 |

  - **Instruction gaps:** none. In every reached position one pass through the
    entered or continued phase supplied a move, as the instructions' Note
    claims.
  - **Exit states:** every phase was left in its stated exit state.
  - **The Note's "mate within 50 White moves, whichever permitted candidates
    and Black replies are chosen"** holds for the frozen implementation
    (maximum 33). No draw by repetition or the fifty-move rule is possible on
    any line.
- **Every rule is used in reached play.** Reached White positions per
  selecting rule (starts reaching it in brackets):

  | Rule | Positions (starts) |
  | --- | --- |
  | ZA1 | 376 (376) |
  | ZB1 | 16 (16) |
  | C1 | 78,456 (74,172) |
  | C2 | 168 (168) |
  | C3 | 392 (376) |
  | K1 | 113,928 (129,444) |
  | K2 | 19,200 (46,656) |
  | K3 | 4,312 (22,512) |
  | F1 | 832 (118,040) |
  | F2 | 6,688 (54,684) |
  | F3 | 57,440 (133,384) |
  | F4 | 2,960 (66,560) |
  | M1 | 4,032 (143,332) |
  | M2 | 72 (144,116) |

- **A reached wording dependency (informational, not a failure).** At 3,528
  reached White positions, from 37,520 starts, K2's "continue with K1" arrives
  after Black's reply has already put the queen at knight distance (reading.md
  R-13 and wording point 1).
  - Under the frozen literal reading, K1 then supplies **exactly one** other
    knight-distance move in every one of these positions. That is why no gap
    occurs.
  - The competing reading ("K1's goal is already met; proceed to phase three")
    would play differently at these positions. It was **not** implemented or
    measured.
  - Example (shortest discovered): start `8/8/8/8/6k1/8/8/KQ6 w - - 0 1`,
    1.Qd3 (K2) Kf4. The position is then `8/8/8/8/5k2/3Q4/8/K7 w`, memory
    "phase two, continue with K1", and K1 gives only Qe2.
  - All positions are in `findings/K1_with_queen_already_at_knight_distance.jsonl`,
    with FEN, memory, move and witness line.

**Conclusion.** For the frozen implementation, under both recorded
interpretations, the measured claims hold on the whole domain:
- chess success;
- continuations consistent with play;
- (*) uniqueness;
- no gaps;
- exit states met;
- mate within 50 White moves.

This does **not** confirm the instructions under every reading. R-13's
competing reading and the alternative readings in reading.md §3 and §5 were
not measured, and the first-reading text findings below remain open.

## 5. Post-run reanalysis (separate identity: `stage2/postrun_v1/`)

`postrun.py` (SHA-256 `ae7c553f…872e`, recorded before it ran in
`postrun.py.sha256-before-run`) uses harness v4 unchanged. It ran after both
measurement runs, at 11:59–12:03 UTC, with output in
`stage2/postrun_v1/output/<interp>/`:
- It rebuilt each interpretation's graph and **reproduced the original run
  exactly**: node and edge counts, and every start's FEN and L in
  `per_start.csv`.
- It computed the rule census, the (*) application counts and the
  game-ending-move counts quoted in §4. These were recomputed from the frozen
  `Method.choose` trace at every reached White position.
- It replayed all 64 L = 33 lines: all mate in 33.
- **Naive-oracle sample.** 150 starts (seed 20261026) were checked with the
  independent line-by-line oracle. 120 agree on success and L, 0 disagree,
  and 30 were skipped after exceeding the 400,000-call budget. This sample
  supplements, and does not replace, the exhaustive result.

## 6. First-reading findings: reached or constructed?

All first-stage findings F-01 to F-10 (reading.md §4) came from **manually
constructed method memories**. The exhaustive measurement shows that **none of
them is reached** from any legal start under either interpretation. Every
reached flag category except the informational one is empty.

| First-reading finding | Reached in measurement? |
| --- | --- |
| F-01 DEEP RED: C1 can mate (P9) | No (0 DEEP RED positions) |
| F-02 K3 hangs the queen (P13) | No (0 queen-lost positions) |
| F-03, F-07 K3/F1 move without final cage → M1 gap | No (0 gaps; exit states all met) |
| F-04 K1–K3 gap when Black completes K1's goal | No gap. The situation itself is reached at 3,528 positions, always with exactly one K1 move (§4) |
| F-05, F-06 F1 two moves / no move | No (F1 always exactly one move in 832 applications) |
| F-08, F-09 F2 two moves / no move | No (F2 always exactly one move in 6,688 applications) |
| F-10 undefined cage lookups | No (0 gaps) |
| P3 hand-set memory: F4 king-march cycle (seen in the stage-two controls) | No (0 memory cycles) |
| F-11 termination/length claim | Holds in measurement: every line mates within 33 White moves |

The text findings themselves (terms, inferences, wording points, and the fact
that the wording *permits* these situations in constructed memories) are
unchanged and still stand.

## 7. Untested claims, interpretations and limits

- **Not measured:**
  - the competing reading of R-13 (K1 "already reached");
  - "same corner" treated as "no candidate" rather than a gap (F-10);
  - any other alternative reading in reading.md;
  - human usability;
  - any comparison with the author's implementation (not yet seen).
- **Hand-set memories** (positions.md P1–P13) are outside the measured domain,
  which uses the method's start memory at every legal start.
- **Repetition** is defined on placement + side to move. Castling and en
  passant cannot occur in KQK. Threefold and fifty-move draws were treated as
  claimable; neither can arise here.
- **Witness lines** are the first lines discovered by breadth-first search from
  some start. The listing caps of harness v4 (2,000 per category for cycles
  and repetitions) were not triggered, because those categories are empty.
- **Earlier limitation, unchanged:** the deleted first v2 smoke output is not
  recreated (see `stage2/HARNESS_VERSIONS.md`).
- **No harness correction** was needed during or after the runs. The runs and
  the selector were not modified or repeated.

## 8. Result files (SHA-256)

| File | SHA-256 |
| --- | --- |
| results/harness_v4/default/summary.json | `28ed49e169be47858bf740225163c05829a77ac2c734e3845c9dbf5fccf1576f` |
| results/harness_v4/default/per_start.csv | `b8de3c03c9463ce2921a594748945b655defc811d6702e1f26dde0f21303d250` |
| results/harness_v4/default/run.log (= default.stdout) | `24f255b4b8e6ee1c273ed08e816479012c1d7da5dece43b64f75bae6dcae5665` |
| results/harness_v4/default/identity.json | `3df6b9e378e35f9af5014d624a2aa3106bc72253bae1f4fb739755a1d32d97e0` |
| results/harness_v4/default/status.json | `0586ce007b0aae33f8b34745306778b7d199774f783074455dd246175be97226` |
| results/harness_v4/default/findings/K1_…jsonl | `66503781e475b26981c87588b78cac410c1fa5a97a78c38b1bf7b7c156c1c329` |
| results/harness_v4/default/longest_line.pgn | `5d565e33e143b1275e7049ecb4b4fe0b8adebbc66998fe4f0ea038584cc4bf79` |
| results/harness_v4/default/witnesses.md | `42d4e5bbb4adcfae4ca3e7556230b9c8e423082d1eec1c1ae3becc1f4ff5ea9b` |
| results/harness_v4/strict-star/summary.json | `a92bb42037f311d936a77105342038516d4111a6b930654cc95c1bf1a3f91625` |
| results/harness_v4/strict-star/per_start.csv | `b8de3c03c9463ce2921a594748945b655defc811d6702e1f26dde0f21303d250` |
| results/harness_v4/strict-star/run.log (= strict-star.stdout) | `c13abe6df7c8781d2847e766ffb24456ec1f9b583184607561a74c30a3546569` |
| results/harness_v4/strict-star/identity.json | `502b24911b5babee0df9dabfc1726c730f608f24afae0967db6c1fc9003c0327` |
| results/harness_v4/strict-star/status.json | `b81beda3f43d81f2d681ec782bed01c363dcb6890b24ff691f02d6bfa29af5b5` |
| results/harness_v4/strict-star/findings/K1_…jsonl | `66503781e475b26981c87588b78cac410c1fa5a97a78c38b1bf7b7c156c1c329` |
| results/harness_v4/strict-star/longest_line.pgn | `08757aabca3e05b9c93730c1687a92947c86d6e14d6ae8f2c612770736015596` |
| results/harness_v4/strict-star/witnesses.md | `8c4695b54f37be963c0099dd9548cbd6f3f43b976f10fa70f964ab26715ea4a9` |
| results/harness_v4/wrapper_times.txt | `e2efbe0360be57c186d468741ba54eef243f5bbc601b1b07b428de5e99856cfe` |
| postrun_v1/output/default/postrun.json | `59f2b425ab1aea078a8846e94306376d4630979690ac6cce421e14365dd88a13` |
| postrun_v1/output/strict-star/postrun.json | `18d6d3084b04c663cc5480908ee0df6156d5f584fb80f4c19dc724abc4b4fc7b` |

Paths are under `stage2/`. All files are committed in the measurement commit
and included in the raw-results archive.
