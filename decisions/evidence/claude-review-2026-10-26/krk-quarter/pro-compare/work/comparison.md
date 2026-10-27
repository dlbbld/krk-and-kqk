# Stage-three code-aware comparison: KRK quarter-board (2026-10-26)

This compares my frozen independent selector (`src/krk_method.py`, SHA-256 `d7757f94…530d`)
with the author's committed controller (`/author/src/krk/quarter.rs`, `270a4366…e2a2c0`;
build-id `e4e7d81c5b593e36`). It is a code-aware comparison. It is not another blind
reading, and it is not evidence about human learners. Every stage-one and stage-two file
is unchanged; the hashes were checked before and after author access (§9). Nothing in
either selector was repaired. The comparison code is separate and lives in `stage3/`.

## 1. Verdict

**Complete equivalence on the reachable domain.** I compared every paired state reachable
from every one of the 175,168 legal starts. At each one, the two implementations give:

- the same White candidate set;
- the same selecting rule, after label mapping;
- the same Black replies;
- an equivalent successor memory for every candidate and every reply.

At every phase-four/five turn, my remembered finishing squares equal the squares the
author's code derives from the position. Per-start longest lines L(s) agree at all
175,168 starts.

Supporting counts, all from `comparison-summary.json`:

| Item | Count | Mismatches |
|---|---|---|
| Starts (`starts`) | 175,168 on both sides; start sets identical | `start_set_mismatches` 0 |
| Paired states (`paired_states`) | 461,412 (297,960 White to move; 163,452 Black to move) | `mismatch_records_total` 0 |
| White candidate sets (`compared.white_candidate_sets`) | 297,960 sets; 705,416 candidates on each side | `mismatches.white_candidates` 0 |
| Selecting rule labels (`compared.white_rule_labels`) | 297,960 | `mismatches.white_rule` 0 |
| Memory pairs at White nodes (`compared.white_memory_pairs`) | 297,960 | `mismatches.memory_class_white` 0 |
| Target memory (`compared.target_memory_pairs`) | 3,616 (every FR/FF/MR/MF turn) | `mismatches.target_memory` 0 |
| Black reply sets (`compared.black_reply_sets`) | 163,452 sets; 802,824 replies on each side | `mismatches.black_replies` 0 |
| Successor memories (`compared.successor_memories_*`) | 705,416 White→Black and 802,824 Black→White (1,508,240 in total) | `successor_memory_black_node` 0, `successor_memory_white_node` 0 |
| Gaps / no move | — | `mine_gap_or_error` 0, `author_empty` 0 |
| Rook capturable | — | `rook_capture_reachable` 0 |
| Terminal Black nodes | 496 mate, 0 stalemate | — |
| Per-start L(s) (`per_start.*`) | 175,168 compared | 0 (mine vs author), 0 (paired vs author), 0 (paired vs mine) |

`comparison-states.jsonl` is the **full** file, not a mismatch extract:

- 461,412 records, 489,872,193 bytes, SHA-256 `0f0a14ee…7527`;
- it is a hard link of `stage3/runs/full-v1/comparison-states.jsonl`;
- the file regenerates with the command in §3.

A separate verifier (`stage3/harness/verify_states_v2.py`) reads only that file. It
re-derives every comparison from the recorded fields and checks that every referenced
successor is itself a record (graph closure). Result: `all_checks_pass: true`, 0
re-derived mismatches, 0 missing successors
(`stage3/runs/verify-states-v2-full-v1.json`). Its v1 was wrong: it compared Black
successor lists by order instead of as sets, giving 130,382 false flags, all same-set.
That output is kept unchanged (`stage3/runs/verify-states-full-v1.json`).

**What the verdict does not say.**

- **The code is not identical, and neither are the memory layouts.** §4 lists the
  differences. They never change behaviour on reachable states.
- **The verdict does not extend to constructed states.** §5 shows 20 constructed boards
  where the outputs differ (my stage-one finding F3). No legal start reaches any of them.
- **It does not establish instruction compliance.** Two implementations agreeing does not
  resolve my wording findings, and several of them were resolved the same way in both
  (§6). Both reached those readings, but mine was reached blind, so the agreement shows
  the shared reading is natural, not that the text states it.
- Aggregate equality was never used as evidence. Equal counts, maxima or means alone
  prove nothing (03-compare.md). Here they are consequences of the state-by-state result.

## 2. Aggregates (for orientation only)

The author's own audit (`stage3/logs/author-audit.stdout.log`): "175168/175168 legal
starting positions mate under every allowed choice and reply; reachable
position-and-method states: 180056; mean longest line … 24.956932773; longest line: 36".
That matches my frozen `measurement.md` (175,168; max 36; mean 24.956932773109244). It
also matches the paired graph (`per_start_L.paired`: sum 4,371,656, max 36).

The longest start the author's audit reports is `8/8/8/8/8/3R4/8/1K2k3 w`. My
measurement's witness is `8/8/8/8/8/4R3/8/1K1k4 w`. Both have L = 36; 1,096 starts do.
The two tools pick different representatives of the same set.

## 3. How the comparison was made

**Author side.** I built with `cargo build --release --bins --manifest-path
/author/Cargo.toml` (WSL2 Linux, rustc/cargo 1.96.0, `CARGO_TARGET_DIR=/work/author-build`;
exit 0, about 10 s). The binary reports build-id `e4e7d81c5b593e36`, which equals the
packet manifest's `runtime_source_identity`. All 21 source files match the manifest's
SHA-256 values.

The comparison oracle (`stage3/oracle/`, a separate crate) links the author's library
read-only by path. It uses only public API:

- `quarter::Play::new`;
- `Play::rule_moves`, called on a copy, exactly as `src/bin/support/measurement.rs`
  lines 155-165 do;
- `core::black_moves` and `core::legal_wtm`.

`Play`'s fields are private, so each `Play` value is interned and passed to Python as an
id together with its `Debug` text. Seven distinct values occurred
(`author_play_values_seen`).

**My side.** The frozen selector is loaded read-only by path, as in stage two, with no
hook.

**Paired exploration** (`stage3/harness/compare_paired.py`). It is a global
breadth-first search from all starts with global deduplication:

- A White node is (board, my `State`, author `Play`).
- A Black node is (board, my candidate memory `(state, cont, rule)`, author `Play` after
  `rule_moves`).
- At every White node it compares the sorted candidate sets, the rule label and the
  memory class, plus the target memory when the author's rule is F*/M* or my memory holds
  finishing squares.
- At every Black node it compares python-chess legal replies with the author's
  `black_moves`, including capture flags.
- Only moves supplied by both sides are expanded. None were one-sided.

The command, run once, exit 0, 296 s, 0.5 GB peak RSS:

```sh
cd /work/stage3 && PYTHONDONTWRITEBYTECODE=1 python3 harness/compare_paired.py \
  --oracle /work/stage3/oracle-target/release/quarter-oracle \
  --out /work/stage3/runs/full-v1 --states-mode full
```

Hashes were recorded before execution (`stage3/hashes/harness-v1-sha256-before-full.txt`):

- `compare_paired.py`: `cc409c40…3694`;
- oracle `main.rs`: `4123fd9c…5d09d5f`;
- oracle binary: `9a9387b0…45bd`.

The oracle build command was `cd /work/stage3/oracle &&
CARGO_TARGET_DIR=/work/stage3/oracle-target cargo build --release`. Raw logs are
`stage3/logs/full-v1.{start,end,exit,stdout.log,stderr.log}`.

**Memory equivalence** compares equivalent states, not identical layouts:

| Class | Mine | Author |
|---|---|---|
| QUICK n | `next=('task',n)`. At the start, `('enter',0)` counts as QUICK 3 when the phase-zero entry holds | `quick_task` with `quick_remaining = n` |
| R2PENDING | `next=('r2step2',)` (plus the remembered corner) | `r2_rook_pending` |
| FINISH | `next=('only','MR1'/'MF1')` | `finish_pending` |
| ORD | every other pointer (`enter k`, `rule X`, `b4cond`, `end`), with or without `fin` | no flag |

Rule labels map as follows: mine `Z1`/`mating task` ↔ author `None` ("Quick mating
task"), mine `R2 step 2` ↔ author `R2Rook` ("R2.2"). All other labels are identical.
Target memory compares my `fin` (family, target corner, final rook target, final king
target, other square) with:

- for F rules, the squares `push_moves` derives from the position (quarter.rs 461-474);
- for M rules, the corner-frame picture of `finish_moves` (quarter.rs 617-645).

The harness reimplements those two formulas in Python and cites the lines.

**Harness controls** (`stage3/controls/`, log `stage3/logs/controls.stdout.log`). These
are mutated **copies** of my selector; the frozen file was never edited. Each copy must
produce its mismatch kind:

| Copy | Detected |
|---|---|
| m0 identity | 0 mismatches on 40 starts and on 5 other starts |
| m1, checking C4 moves dropped | `white_candidates` 5. On the first 40 starts it was inconclusive (no checking C4 move reached), so it was rerun on 5 starts found by `find_c4_check_starts.py` |
| m2, R2 step 2 relabelled | `white_rule` 319 |
| m3, MR2 continuation changed to "continue with" | successor-memory mismatches 5 + 5, `memory_class_white` 3 |
| m4, finishing targets swapped | `target_memory` 228 |
| m5, R4 raises a gap | `mine_gap_or_error` 202 |

These controls test the harness, not either method.

**Per-start L(s)** (`stage3/harness/compare_L.py`). It compares three sources, keyed by
FEN:

- the author's own graph (`krk_daniel --quarter graph`, root nodes and value column;
  raw output `stage3/logs/author-graph.tsv.gz`, 2,827,242 lines);
- my frozen `full-v1/per_start.jsonl`;
- the paired graph.

All agree at all 175,168 starts (`stage3/runs/L-author-mine-paired.json`).

## 4. Code differences that never change reachable behaviour

**Representation differences** (no behavioural content):

1. **Phase memory.**
   - The author keeps no phase pointer. Each ordinary turn is dispatched from the
     position (quarter.rs 191-225): not connected → C rules; target-cage picture → M
     rules; no cage → B rules; cage not one-line → R rules; otherwise F rules.
   - Mine keeps the literal "proceed to"/"continue with" pointer and checks entries.
   - "Phases go forward only" is therefore implicit in the author's geometry and explicit
     in mine. That is why there are 297,960 paired White states against the author's
     180,056 graph nodes: my memory distinguishes more states that behave identically.
2. **Finishing squares.** Mine fixes them on entering phase four or five. The author
   recomputes them every turn from Black's side of the rook (quarter.rs 461-474) or from
   the corner frame (617-645). They were equal at all 3,616 F/M turns.
3. **R2 corner.** Mine remembers the corner across R2 step 1. The author keeps only
   `r2_rook_pending` (see C1 below for the behavioural side).
4. **Failure signalling.** Mine raises a labelled `InstructionGap`. The author returns
   an empty move set, possibly labelled with a rule (B4, R3, FR5), and the author's
   measurement counts that as a failed node. Neither happened.
5. **Move and label encoding.** The author encodes a move as (new king square, new rook
   square); mine uses UCI. "R2.2 Restore the rook quarter cage" corresponds to my
   `R2 step 2`; `None` corresponds to `Z1`/`mating task`.

**Places where the author's code departs from the wording or from my reading.** These
never manifest from any legal start: the paired counts are all 0. Constructed evidence
is in §5.

- **C1 — R2 step 2 omits "with the same corner".**
  - Text: "move the rook to a square guarded by our king that re-establishes the rook
    quarter cage with the same corner."
  - Author (quarter.rs 158-169): the filter is
    `next_king == king && adjacent(king, next_rook) && cage_size(...).is_some()`. Any
    cage is accepted. Mine (krk_method.py 480-491) also requires
    `ncg.corner == corner`.
  - Effect: none observed. There are 1,392 reachable R2 step-2 White states, all with
    identical single-move sets (`rule_label_pairs`: "R2 step 2 | R2Rook" 1392). The
    constructed S2 scan (§5) also found 0 differences at 5,280 step-2 positions.
  - Classification: the code differs from explicit wording; behaviourally inert where
    tested.
- **C2 — R3 does not fall through to R4 when it supplies nothing.**
  - Author (quarter.rs 436-444): returns R3 as soon as a blocked shrink target exists,
    even with an empty move set. The text says "use the first one that supplies a
    candidate". Mine (krk_method.py 492-502, 598-608) moves on to R4.
  - Effect: none on any legal board under ordinary dispatch (S1: no R3/R4 difference at
    any of the 175,168 boards). It matches my stage-two finding that the R3 no-move path
    never fired.
  - Classification: the code differs from the dispatch wording; inert.
- **C3 — FR5/FF5 return nothing when our king already stands on the final king target.**
  - Author (quarter.rs 583-586) carries the comment "Quick owns this one-square
    confinement; ordinary play cannot create it". Mine computes the nearest squares
    anyway.
  - Effect: none (S1, and the paired run). This is the situation of my stage-one F7.
  - Classification: the author's added assumption; inert.
- **C4 — A cage that is both one-rank and one-file is played as one-rank.**
  - Author: `width > 1 && height > 1` → R rules, else `push_moves(…, height == 1, …)`
    (quarter.rs 217, 224). The rank family wins silently.
  - Mine raises the F3 instruction gap (krk_method.py 196-201).
  - Effect: unreachable from legal starts. It is the only difference S1 found (§5).
  - Classification: **prose ambiguity**. The text gives no tie rule between "For a
    one-rank cage, follow FR1–FR5" and "For a one-file cage, follow FF1–FF5". It is not
    a code error in either implementation: mine reports the gap as instructed, and the
    author chose a convention without recording it as a choice.
- **C5 — Exhausted mating task, and B4 with no shared line.** The author returns an
  empty set (quarter.rs 153-156, 288-299); mine raises a gap. This is the same literal
  reading signalled differently, and neither case was reached.

**No code error was found in either implementation on the reachable domain.**

**Measurement difference.** The author's measurement (`measurement.rs`) does not:

- check repetition, beyond treating cycles as failures;
- audit continuations (DEEP RED), starred-rule claims or exit states.

My stage two did check all of these. The candidate sets and continuation classes agree
at every paired state, so my stage-two audit results describe the author's move choices
on the reachable domain as well:

- 0 DEEP RED;
- 0 one-move violations;
- 0 gaps;
- twofold repetition reachable, no claimable threefold.

I did not rerun those audits on the author's code. This is a transfer argument, not a
separate audit.

## 5. Concrete differences on constructed states (latent scan; not part of the verdict)

`stage3/harness/latent_scan.py` (`e41ff9a1…d70ad`; output `stage3/runs/latent-scan-v1.json`):

- **S1** compares, on every legal board, my selector with memory `next=('enter', 1)`
  (phase-entry dispatch from phase one) against the author's ordinary `Play`. **20 of
  175,168 boards differ.** All 20 are C4/F3: my code raises
  `INSTRUCTION GAP [phase 4 entry] … is both a one-rank and a one-file cage`, and the
  author plays an FR move. Examples (Black king in the corner, rook diagonally next to it):

  | FEN (constructed memory: ordinary / `enter 1`) | Author | Mine |
  |---|---|---|
  | `8/8/8/8/8/2K5/1R6/k7 w - - 0 1` (the FEN of my reading.md F3) | FR1 Rb2–c2 | gap |
  | `8/8/8/8/8/1K6/1R6/k7 w - - 0 1` | FR1 Rb2–c2 | gap |
  | `8/8/8/8/8/K7/1R6/k7 w - - 0 1` | FR4 Ka3–b3 | gap |
  | `8/8/8/8/8/8/1R6/k1K5 w - - 0 1` | FR5 Kc1–c2 | gap |
  | `8/8/8/8/8/8/1RK5/k7 w - - 0 1` | FR5 Kc2–b3 | gap |

  The rest are the symmetric copies: 8 FR1, 4 FR4 and 8 FR5 in all. As starting
  positions, several of these are phase-zero pictures that both implementations send to
  the mating task. No paired state from a legal start reached the double-family cage:
  `mine_gap_or_error` is 0, and no FR/FF label pair differs.
- **S2** takes every board where the author selects R2 step 1 (1,440 boards), each
  step-1 move and each Black reply. It compares my R2 step 2 (corner remembered) with the
  author's `R2Rook`. **0 differences at 5,280 positions**, so C1 is inert even beyond
  the reachable set.

## 6. Stage-one readings and findings against the author's code

### Main wording points (reading.md §5): uncertainties actually encountered

| # | My stage-one status | My reading | Author's code | Effect |
|---|---|---|---|---|
| 1 | *Uncertainty I actually had to resolve*: the mating task | Every move keeping a forced mate within the remaining budget (3→2→1) | Same: `quick_mate_moves_within` ("Every first move of a forced mate within the task's remaining White moves"); `quick_remaining` decremented each turn (quarter.rs 153-156, 178-180, 712-737) | Identical candidates at all 1,824 Z1, 200 C1, 32 B1 and 3,620 later task turns |
| 2 | *Real uncertainty, unresolved*: B4 "the rank or file it shares with our king" | Literal; no shared line → gap | Literal too: B4 only for a shared rank/file, otherwise an empty set (quarter.rs 288-299) | Same reading; undefined case unreached in both (1,176 B4 turns, all matched) |
| 3 | *Resolved, moderate confidence*: R2 step 2 committed after step 1, corner remembered | Committed; "same corner" required | Committed (`r2_rook_pending` checked before phase selection, quarter.rs 147, 158-170); "same corner" **not** checked (C1) | Inert (1,392 reachable; S2 5,280 constructed) |

**Alternatives listed only for completeness:**

- "shortest mate only" / "one specific line" for point 1;
- "the line through king and rook" / "either line" for point 2;
- "restart at R1 after Black's reply" for point 3.

The author's code adopts none of these. **Clear points** I did not count as
uncertainties:

- "first phase" = phase zero. The author agrees: `Play::new` starts the quick task only
  for a phase-zero picture at the start (quarter.rs 121-128, 672-702).
- "(*)" and "Exit state" add no check. The author adds none.
- "continue with" vs "proceed to". The author has no pointer, but is equivalent on the
  reachable domain (§4.1).

### Findings F1–F13 and inferences I1–I13

| Item | Author's code | Difference? |
|---|---|---|
| F1 / I-B4 | Literal B4; empty set without a shared line | Representation only (C5) |
| F2 mating task (a) every move, (b) no mate → nothing, (c) rook ignored at entry, (d) stalemate excluded | (a) same; (b) empty set; (c) same, `quick_rule` ignores the rook; (d) same (`move_forces_mate`: no replies → mate only if `rook_hits`) | None reachable |
| F3 double-family cage | Played as one-rank (C4) | **Yes, on 20 constructed boards**; unreachable |
| F4 R2 step 2 impossible | Empty `R2Rook` set | Unreached in both |
| F5 C2/B2/B3 stalemate | No stalemate filter in the author's code either | Unreached (0 stalemate terminals) |
| F6, F9 (*) claims | No (*) check | Same candidate sets; my stage-two audit transfers (§4) |
| F7 king already on final king target | FR5 empty (C3); finish picture checked first every turn | Unreached |
| F8 goal reached by Black's reply | Position dispatch | Same moves at all states |
| F10, F11, F13 | Same behaviour; `empty_edge_line` exists in `board.rs` but is not used by `quarter.rs` | — |
| F12, I13 missing phase preconditions | Position dispatch cannot hit them | Unreached in mine |
| I1, I3, I6, I7, I9–I12 | Same readings: cage exists after the move; confinement = standing on the two squares; "play MR1" = MR1 only (`finish_pending`); FR4 falls through to FR5; pooled R3; FR2 direction by line coordinate | None |
| I2 legal moves | `core::white_moves` / `black_moves` | 802,824 replies identical |
| I4 unique cage | `cage_size` picks Black's side | — |
| I5 R2 corner | Not remembered (representation), not checked (C1) | Inert |
| I8 finishing squares fixed | Recomputed each turn | Equal at all 3,616 F/M turns |

Separate classification:

- **Prose ambiguity:** C4/F3. Also the shared, unresolved B4 and mating-task wording,
  where both chose the same reading.
- **Code departing from explicit wording, inert:** C1 (author), C2 (author), C3 (author
  assumption).
- **Code errors** that change any reachable move: **none**.
- **Measurement error:** none found. Per-start L(s) agrees three ways, and the start
  counts agree. My stage-two verifier error (v1) was a harness fault and is retained.
- **Representation:** §4.1–5.

## 7. Reconciling the coordinator-provenance missing-evidence claims

My frozen `measurement.md` §1/§11 and `access-stage2-2026-10-26.md` are unchanged. This
section adds evidence only; the frozen assessment itself does not change.

| Frozen claim | Reconciliation (stage three) |
|---|---|
| "No `measurement-plan.md` or `measurement-ready.json` exists" | **Confirmed.** The launcher prompt (`measurement-access.json`) required them. The trace has Write calls for 5 harness/control files only. The session ended with a session-limit result (trace line 648; exit code 1 at 06:37:28Z). |
| Earlier smoke-run versions of `krk_exhaust.py` / `run_controls.py` "retained only as hashes" | **Supplemented.** Replaying the trace's Write payloads and Python-heredoc edits (lines 388, 395, 492, 519, 563, 637, 644) reproduces `a7f4ca03…c548` and `f5d80991…0b79` byte-exactly, as well as the committed `b7aa…`/`b9f5…`. All seven versions are now retained in `stage3/runs/reconstructed-smoke-versions-v2/snapshots/` (script `reconstruct_smoke_versions_v2.py`, log `stage3/logs/reconstruct_smoke_versions_v2.log`). The files were indeed absent from the workspace; they are recoverable from the retained trace. |
| Original `controls_result.json` "produced by an earlier, uncommitted `run_controls.py`" | **Identified.** Rerunning the reconstructed smoke version `f5d80991…` with the smoke-time harness set (hashes equal to `smoke_harness_sha256.txt`) in a scratch tree reproduces `controls_result.json` **byte-identically** (`859109f2…1733`; "ALL CONTROLS PASS"). Log: `stage3/logs/rerun-smoke-controls.stdout.log`. |
| Committed `run_controls.py` (`b9f5…`) "never executed" before the completion session | **Confirmed.** No tool call follows its creating edit (trace line 644) before the session-limit result. |
| Graphs not retained | **Still true** for stage two (coordinator manifest: "analyses each chunk then discards"). The stage-three paired graph is a different object; its states are retained in full. |
| No trace for session (C) | **Still true.** No trace is available for this stage-three session either. |
| Coordinator ran unchanged code, network-isolated, 4 workers, exit 0 | Consistent with `coordinator-measure-access.json` (hashes, commands, exit codes 0/0, 980.4 s) and the logs. Nothing new contradicts it. |

## 8. Limits

- The equivalence is behavioural on the reachable paired domain under my
  memory-class mapping (§3). The mapping is stated, and controls m3/m5 show it can fail.
- The target-memory comparison relies on a Python transcription of two author formulas
  (cited lines). Candidate-set agreement at the same 3,616 states does not depend on that
  transcription.
- Constructed-state results (§5) cover two families of constructed memory only (S1:
  ordinary/`enter 1`; S2: R2 pending). Other constructed pointers, such as `continue with
  C1` on a connected board, were not scanned.
- The author's repetition handling and the DEEP RED, starred and exit-state audits were
  not re-run on the author's code (§4).
- No author explanation, documentation or test was available or used. Only source code,
  its build and its CLI output were.

## 9. Files and hashes

- Frozen-artifact snapshot before author access: `stage3/hashes/work-sha256-before-author-access.txt`
  (12:14:17Z, 76 files). It is consistent with `stage2/stage1-hashes-before-stage2.txt`
  (12/12) and with the `(final)` lines of `stage2/reanalysis/completion_sha256.txt`.
  The re-check after this stage is in `stage3/hashes/frozen-recheck-after-stage3.txt`.
- Author source: `stage3/hashes/author-source-sha256.txt` (12:14:45Z, read before any
  author file was opened); binaries in `stage3/hashes/author-binaries-sha256.txt`.
- Every stage-three script was hashed before it ran (`stage3/hashes/*-before-*.txt`).
  Final hashes of every stage-three file are in `stage3/hashes/stage3-final-sha256.txt`.
- Access addendum: `access-stage3-2026-10-26.md`.
