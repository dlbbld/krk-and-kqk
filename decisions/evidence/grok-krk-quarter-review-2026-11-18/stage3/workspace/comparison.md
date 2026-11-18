# Comparison: independent selector and the author's quarter controller

Date: 2026-11-18.

The two implementations play the same quarter-board method on the whole legal domain. Every legal start was paired, every reachable white state and black state was paired, and every compared candidate set, canonical rule, black-reply set, successor control memory, and per-start length L(s) matched.

`comparison-summary.json` has `"complete_equivalence": true`. The counts below are the ones that support that verdict. `comparison-states.jsonl` is the mismatch file. It is empty (0 bytes) because the run found no mismatching paired state.

## What was compared

Independent side: frozen `krk_quarter.py` (`select_white`, `resolve_memory`, `Memory`), unchanged. SHA-256 `f7fa2a5f53c6cfe8eb11c97b1bb0d6f2eaf1ece29d5461d80adb97ee0d616eac`.

Author side: `author-workspace/src/krk/quarter.rs`, reached through the committed CLI `krk_daniel --quarter graph`. Package `krk-and-kqk` 0.7.0. Author build id `f22ca3c8c77ccf8d`. The graph file is `compare-logs/author-quarter-graph.tsv` (2,788,338 lines). SHA-256 `0f44f67857fd14955a424c9031a88582d46f6ea7f3d3680ea8693b675639d523`.

Harness: `compare_krk.py`. SHA-256 `1e04515b5a40dbd224b8e8575fd424ad2dae6094853821209ab79245e6328f72`, recorded in `compare-logs/harness-compare.sha256` before the run. The same digest is `harness_sha256` in the summary. Command:

```
python3 -u compare_krk.py --author-graph compare-logs/author-quarter-graph.tsv --jsonl comparison-states.jsonl --summary comparison-summary.json --log compare-logs/compare-run.log --harness-sha256 1e04515b5a40dbd224b8e8575fd424ad2dae6094853821209ab79245e6328f72
```

The run started 2026-11-18T02:11:02Z and finished 2026-11-18T02:12:27Z, exit 0. Log: `compare-logs/compare-run.log`.

A paired state is one placement, side to move, independent memory, and author `Play`, reached from a legal start by moves both sides allow. Memories are equivalent when their control class matches. The classes are: a corner-task step (`1.1` or `2.1`, wait or mate), the pending 3.2 rook step, the pending 5.R2/5.F2 mate (the author flag does not store the rank/file axis; the independent manoeuvre does), or phase-driven ordinary play (`start`, `enter`, `resume`, and 2.3's conditional all sit in that class; the author's ordinary `Play` recomputes the phase from the board unless a task flag is set). Candidate UCI sets are sorted. Rule text is compared after the canonical map in `compare_krk.py` (`1.1/A1` and `1.1/B1` both become `1.1/prepare`; `1.1(1) Prepare rook waiting move` becomes the same id; `3.2(2) Shrink with rook` becomes `3.2/2`; and so on).

The full jsonl of 408,308 paired states was not written. A record per state, with both memories and every successor, is a large file, and the instructions allow keeping every mismatch plus a regenerate command when that happens. There were no mismatches, so `comparison-states.jsonl` has no lines. Its SHA-256 is `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`, the empty digest. To write every paired state:

```
python3 -u compare_krk.py --author-graph compare-logs/author-quarter-graph.tsv --jsonl comparison-states.jsonl --summary comparison-summary.json --log compare-logs/compare-run.log --harness-sha256 1e04515b5a40dbd224b8e8575fd424ad2dae6094853821209ab79245e6328f72 --full-jsonl comparison-states-full.jsonl
```

That command repeats this comparison and also writes the full file. It is valid for the harness digest above.

## Counts that support equivalence

| Item | Count | Mismatches |
| --- | ---: | ---: |
| Legal starts | 175,168 | 0 missing on the author side |
| Paired states | 408,308 | 0 mismatched records |
| Paired white states | 293,456 | — |
| Paired black states | 114,852 | — |
| White candidate sets | 293,456 | 0 |
| Canonical rules on shared moves | 677,472 | 0 |
| Black reply sets | 115,412 | 0 |
| Successor memories after a black reply | 587,572 | 0 |
| White continuation classes | 676,912 | 0 |
| Terminal white moves (no black reply) | 560 | 0 reply disagreements |
| Per-start L(s) | 175,168 equal | 0 differ |

Coverage flags in the summary: `author_nodes_not_paired` 0 of 176,672 author nodes; `independent_white_nodes_not_paired` 0 of 293,456 independent white nodes; `missing_author_starts` 0; `author_empty_label_unreported` 0; `unknown_author_labels` empty. Every rule pair in `rule_pair_counts_top` has the same canonical id on both sides, and those pairs sum to 677,472, which is `rules_compared_on_shared_moves`. Nothing was truncated out of that list.

Black reply sets are 114,852 black-to-move states plus 560 terminal white moves whose reply list is empty on both sides. 114,852 + 560 = 115,412.

White continuation classes are the non-terminal shared moves: 677,472 shared moves minus 560 terminals = 676,912.

The 560 terminals are exactly the mating-rule moves in the pair table: 1.1 immediate rank mate 236, 1.1 immediate file mate 236, 1.1 rank mate 12, 1.1 file mate 12, 2.1 rank mate 12, 2.1 file mate 12, 5.R1 12, 5.F1 12, 5.R2/2 8, 5.F2/2 8. Sum 560. Both solvers give every start a finite L(s), so those endings are the mating moves of the method.

L(s) is the longest line in white moves on which every permitted white choice and every legal black reply still mates. It is defined for all 175,168 starts on both sides. Maximum 36. Sum 4,363,236. Mean 4,363,236 / 175,168 = 24.908864632809646. These are per-start equalities. The independent figures are the same as the frozen stage-two measurement (`measure-logs/v2/measurement-summary.json`). This harness recomputed them while comparing. It did not replace that measurement.

Author roots in the graph: 175,168. Author edges: 2,611,664. The author has fewer white states (176,672) than the independent selector (293,456) because one ordinary `Play` covers many independent phase and resume memories. Each of those finer memories was paired with an author node and produced the same moves.

Delegated tasks that occurred, with matching moves and labels: the corner task started by 1.1 (prepare 128, wait 32, later mates 12+12, immediate mates 236+236) and by 2.1 (prepare 64, wait 24, later mates 12+12); the 3.2 rook step (4,832 king moves, 1,392 rook steps); the 5.R2 and 5.F2 waiting mates (16+16 waits, 8+8 mates). No reached state used a 2.1 immediate mate. The author source says a connected rook does not reach that one-move mate, and the independent tree did not produce it either.

Rook-capture replies on paired lines: 0.

## Agreements, with positions

Start `8/8/8/8/8/3R4/8/1K2k3 w - - 0 1` (white king b1, rook d3, black king e1). Both return 1.4, moves `d3a3`, `d3b3`, `d3c3`. This is the start whose independent longest line has L(s) = 36. The author's length for this start is 36 as well, because every start's L(s) matches.

Start `8/8/8/8/8/8/2k5/KR6 w - - 0 1`. Both return 3.3, move `a1a2`. The author label is `3.3 King waiting move`.

Pending 3.2 rook step, `8/8/8/8/8/8/1K2k3/1R6 w - - 0 1`. Author `Play` has `r2_rook_pending`. Independent memory is manoeuvre `3.2` step 2. Both return `b1c1` under 3.2/2. Black replies on both sides: `e2d2`, `e2d3`, `e2e3`, `e2f2`, `e2f3`.

Corner task from 2.1, `8/8/8/8/8/3R4/k7/2K5 w - - 0 1`. Author `quick_task`, remaining 2, started by 2.1. Independent memory is corner step 2, track B, invoker 2.1. Both return `d3e3` under the waiting-move id `2.1/wait` (`2.1/B2` on the independent side, `2.1(2) Rook waiting move` on the author side).

Finish task, `8/8/8/8/8/2R5/2K5/k7 w - - 0 1`. Author `finish_pending`. Independent memory is manoeuvre `5.F2` step 2. Both return `c3a3` under `5.F2/2`. The move is checkmate. The author edge has no black reply.

Phase 4 from a fresh start, `8/8/8/8/8/8/1R6/K1k5 w - - 0 1`. Both return `a1a2` under 4.R4. The independent continuation stores phase 4, track R, rook lock f2, king lock g3. The author `Play` stays ordinary and recomputes the lock squares on the next turn. The moves at the following paired states still matched, including the 552 paired white states in which the independent side is inside phase 4 (`phase4_paired_white_states`).

## Representation

These are layout differences. They did not change a candidate set, a reply, a control class, or an L(s).

The author `Play` stores five flags: whether a corner task is active, how many task steps remain, whether the 3.2 rook step is pending, whether the 5.R2/5.F2 mate is pending, and whether the corner task was started by 2.1. The independent `Memory` also stores mode, phase, resume rule, manoeuvre name and step, track, and, in phase 4, the rook and king lock squares. Ordinary author play does not store a phase number. Phase entry is recomputed from the position in `rule_moves` unless a task flag is set. The independent selector stores `enter` or `resume` and, for phase 4, keeps the lock squares determined on entry. On the 552 phase-4 states, and on the larger set of phase-driven states, the next moves still matched the recomputed author moves.

Author labels are full instruction names (`1.4 Prepare the connection`, `4.R1 Approach or reach the rook cage lock square`). The author's 4.R1 label covers both reaching the rook lock and approaching it (`FR1` and `FR2` in `quarter.rs`). The independent selector has one rule, 4.R1. All 580 shared 4.R1 moves and all 580 shared 4.F1 moves matched under that one id. Corner prepare moves do not carry an A/B letter on the author label; the independent rule does (`1.1/A1`, `1.1/B1`). Both map to `1.1/prepare`, and the move squares matched.

The author graph does not store `Play` after an edge with no target. The 560 mating moves have no successor state, so there is no reached memory to compare after them. The moves, the mating rule ids, and the absence of a black reply were compared.

## Prose that neither program ran

`reading.md` records three wordings for which the independent selector returns an instruction-gap and does not substitute another step: the king step "onto" a line in 3.3, 3.4, and 4.R4/4.F4 when that square is not a legal one-square move; rule 2.3 when the rook shares neither rank nor file; and a reference to the quarter cage's corner when no cage exists. The author's `quarter.rs` likewise returns an empty move list in the corresponding filters (a 3.3 target that is not legal, a 2.3 step that is not on the shared line, a finish or shrink that does not apply) and does not fill the gap from a later rule. `author_empty_label_unreported` is 0 and every paired white state had a non-empty candidate set, so none of those wordings came up on a reached line of either program. The alternate readings (step toward the line anyway; treat 2.3 as inapplicable; treat the missing cage as a false if) were not executed. Agreement of these two programs leaves those readings untested. It does not by itself confirm every reading of the prose.

## What this is not

No behavioral code difference turned up. No measurement correction was required: the independent lengths reproduced the frozen stage-two result, and the author's per-start lengths are the same numbers. The stage-two v1 log remains the incomplete run it was (exit 137). This comparison did not replace it and did not edit `krk_quarter.py`, `measure_krk.py`, `reading.md`, `instructions.md`, `access.md`, or `access-stage2.md`.
