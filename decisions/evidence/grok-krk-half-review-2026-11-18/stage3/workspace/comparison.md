# Comparison: independent KRK half-board selector and `krk_daniel --half`

The two implementations play the same moves. On every legal White-to-move king-rook-king start, every reachable paired state has the same White candidate moves, the same rule numbers, and the same legal Black replies, and the paired successor state was compared. Per-start longest mating length `L(s)` is equal for all 175168 starts. Maximum `L(s)` is 37 and the sum is 3178180 on both sides, which is the stage-two independent result.

That verdict is play equivalence of the written half-board method (`Play::new`, `Play::moves`, `Play::advance` under `krk_daniel --half`). Memory strings differ. The verdict treats those as the same state when the moves that follow them match. Equal aggregates are not the evidence. The evidence is `comparison-summary.json` together with `comparison-states.jsonl` (384168 records, one per paired state, zero records with a mismatch).

## Counts that support the verdict

From `comparison-summary.json`, produced by the command and harness hash recorded there:

| Count | Value | Role |
| --- | ---: | --- |
| `starts` | 175168 | Every legal White-to-move KRK start (clock 0, no castling, no en passant). `complete_domain` is true. |
| `white_candidate_sets_compared` | 313336 | Unique White paired states. `white_states_matched` is 313336. |
| `black_reply_sets_compared` | 70832 | Unique Black paired states reached after a compared White move. `black_states_matched` is 70832. |
| `successor_memories_compared` | 642936 | Successor memory pairs written on those unique records. |
| `paired_continuation_edges` | 1401040 | Times a shared Black reply was followed into the next White state, including memoized revisits. |
| `mismatch_kinds` | empty | No move-set, rule, reply, gap, empty-selector, or illegal-move mismatches. |
| `starts_with_any_mismatch` | 0 | No start's tree contained a mismatched state. |
| `L_compared_starts` | 175168 | Both sides defined a length. |
| `L_mismatches` | 0 | The lengths are equal start by start, not only in sum. |
| `sum_L_independent` / `sum_L_author` | 3178180 / 3178180 | Mean 3178180/175168 = 794545/43792 = 18.143610705151627. |
| `max_L_independent` / `max_L_author` | 37 / 37 | |
| `independent_L_matches_stage2` | true | The independent lengths reproduce `measurement_summary.json`. |

`comparison-states.jsonl` has 384168 lines: 313336 White and 70832 Black. A full scan found zero records with a non-empty `mismatches` list and zero records missing the candidate, reply, or successor fields. SHA-256 `701e9c4981a85b3a9da9bd5e975bef20fc7fc5655ffb5a9a151749b19fcb06c6`. The summary file's SHA-256 is `7cb692c7f5738855e28726dd9ae7fd6d70ce094134e862daa36ba28ce06ef501`.

Rule ids were compared after one declared normalization, and the author's raw label is stored on each record as `author_label`. The map takes the first token and rewrites `0.1(1)` to `0.1 step 1` and `2.R5(2)` to `2.R5 step 2`. Under that map every rule number matched. The raw labels add the instruction title (`0.1(1) Prepare rook waiting move`, `2.F4 Check in king opposition`). That is label formatting. The rule numbers and the moves are the same.

The author enum names are not the written rule numbers (`FR5` is labeled `2.R6`, `PushR` is labeled `2.R5`). Comparison used `Rule::label`, which is what `krk_daniel --half moves` prints.

## Agreements, with positions

Phase zero, kings on the same file. `k7/1R6/K7/8/8/8/8/8 w - - 0 1` (white king a6, rook b7, black king a8). Both sides play `b7c7` as `0.1 step 1`. The author label is `0.1(1) Prepare rook waiting move`. The same position printed by `krk_daniel --half moves` is `b7c7 | 0.1(1) Prepare rook waiting move`. The independent selector's rule 0.1 is the file-sharing manoeuvre.

Phase one tie, the stage-two longest start. `8/8/8/8/8/R7/2k5/K7 w - - 0 1`. Both sides play `a3a8` and `a3h3`, both as rule `1.2`. The CLI prints the same two moves with label `1.2 Reach a king-free edge line`.

Both cages at the start. `8/8/8/8/8/2k5/1R6/K7 w - - 0 1`. Both sides offer `b2b8` as `2.F3` and `b2h2` as `2.R3`. Each direction is kept: file play continues as independent `mode=from:2.F1, phase=2, direction=file` paired with author `phase=Reduce, axis=file`, and rank play as `mode=from:2.R1, phase=2, direction=rank` paired with `phase=Reduce, axis=rank`.

Mate-trap finish. `8/6R1/8/8/8/4K3/8/4k3 w - - 0 1` with independent memory `mode=man:2.F5:2, phase=2, direction=file` and author memory `phase=PushFinish, axis=file`. Both play `g7g1` as `2.F5 step 2`. The author label is `2.F5(2) Rank mate`.

Edge opposition mate. `6R1/8/8/8/8/8/5K1k/8 w - - 0 1` in file reduction. Both play `g8h8` as `2.F4`. After that move the Black position `7R/8/8/8/8/8/5K1k/8 b - - 0 1` has an empty reply list on both sides.

Every written rule that the independent selector can emit occurred at least once and matched, including both axes: `0.1` and `0.2` steps 1–3, `1.1` through `1.4`, `2.R1`–`2.R7`, `2.F1`–`2.F7`, and `2.R5` / `2.F5` steps 1 and 2. Counts of White records that contain each independent rule id are in the scan of the jsonl (for example `1.1` on 125112 records, `2.R1` and `2.F1` on 52232 each, `2.R5` and `2.F5` on 640 each, `0.1 step 1` and `0.2 step 1` on 28 each). `2.R0` and `2.F0` do not appear. Those switches belong to `--half-optimized` and to the experimental switch policy, which this comparison did not run.

Black replies were taken from the independent generator (the same one measured against python-chess in stage two) and from the author's `core::black_moves`. On every reached Black state the two lists were identical, including empty lists at checkmate.

There is no separate mating solver on the author path. Refusal continues through `PushReply` and `PushFinish`, which paired with independent `cond:2.R5` / `cond:2.F5` and `man:2.R5:2` / `man:2.F5:2`. Those states' moves matched.

## Representation: memory layout

The instructions say to compare equivalent states, not identical memory layouts. The strings differ on every record. Seventeen layout pairs occurred, and each pair produced matching moves wherever it was used:

| Independent memory | Author memory | White records |
| --- | --- | ---: |
| `mode=start` | `phase=Build, axis=none` | 87312 |
| `mode=enter:2, phase=1` | `phase=Reduce, axis=none` | 52112 |
| `mode=start` | `phase=Reduce, axis=file` | 37628 |
| `mode=start` | `phase=Reduce, axis=rank` | 37628 |
| `mode=from:2.F1, phase=2, direction=file` | `phase=Reduce, axis=file` | 33268 |
| `mode=from:2.R1, phase=2, direction=rank` | `phase=Reduce, axis=rank` | 33268 |
| `mode=resume:1.1, phase=1` | `phase=Build, axis=none` | 18416 |
| `mode=start` | `phase=Reduce, axis=none` | 12544 |
| `mode=cond:2.F5, phase=2, direction=file` | `phase=PushReply, axis=file` | 460 |
| `mode=cond:2.R5, phase=2, direction=rank` | `phase=PushReply, axis=rank` | 460 |
| `mode=start` | `phase=Trap, axis=none` | 56 |
| `mode=man:2.F5:2, phase=2, direction=file` | `phase=PushFinish, axis=file` | 40 |
| `mode=man:2.R5:2, phase=2, direction=rank` | `phase=PushFinish, axis=rank` | 40 |
| `mode=p0:0.2:2, phase=0` | `phase=TrapWait, axis=none` | 28 |
| `mode=p0:0.1:2, phase=0` | `phase=TrapWait, axis=none` | 28 |
| `mode=p0:0.2:3, phase=0` | `phase=TrapMate, axis=none` | 24 |
| `mode=p0:0.1:3, phase=0` | `phase=TrapMate, axis=none` | 24 |

Category: representation. Example of the handoff after rule 1.1: from `8/8/8/8/8/8/R7/K1k5 w - - 0 1` both play `a2b2`. The independent successor memory is `mode=enter:2, phase=1`. The author successor memory is `phase=Reduce, axis=none`. The next White states under that pair are among the 52112 records above, and their candidate sets matched.

Category: representation, after mate. The mating move stores `mode=claimed-end:2.F4, phase=2, direction=file` on the independent side and `phase=Reduce, axis=file` on the author side. The Black state that carries those memories has no legal reply, so neither side is asked for another White move. No White record in the file uses a `claimed-end` memory. The same pattern holds for `2.R5 step 2`, `2.F5 step 2`, and phase-zero step 3.

FEN clocks in the jsonl are normalized to halfmove 0 and fullmove 1. The method does not read the clock. Piece placement and side to move identify the position. Stage two applied threefold repetition and the fifty-move rule and still obtained sum 3178180 and max 37. This comparison's independent lengths match that result on every start, and the author move tree is the same tree, so those draw rules do not split the two `L(s)` values.

## Author comment that disagrees with the labels

Category: prose in the author source, not a difference in the moves or labels that were compared.

`author-workspace/src/krk/half.rs` says, in the phase-zero comment, that kings sharing a rank are rule 0.1 and kings sharing a file are rule 0.2, and that the king shares the corner's file in case 0.2 and the corner's rank in case 0.1. The executable labels do the opposite, and they agree with the independent selector and with `instructions.md`: sharing a file is 0.1 and sharing a rank is 0.2. The code selects `TrapStepF`, whose label is `0.1(1)`, when the king shares the corner's file, and `TrapStep`, whose label is `0.2(1)`, when the king shares the corner's rank. The same-file position in the agreements section is the concrete case. Nothing in `mismatch_kinds` is a 0.1/0.2 swap.

## Categories with no instances

No code disagreement showed up in candidate moves, rule numbers, Black replies, phase continuations, or mate-trap continuations. No measurement disagreement showed up: the independent `L(s)` values match stage two. No instruction-gap, optional-gap, empty-selector, or illegal-move record was written. The walker recorded no re-entry of a paired state (`walk_loop` is absent).

The independent selector file was not modified. Its SHA-256 remains `72fd5b6adf9cb41338223d5da71b90c89b47d40d3bcaad80e281684d15c450d4`. The author sources were not modified. `--half-optimized` was not compared.

## How to regenerate

```text
PYTHONPATH=/Users/reviewer/gate-2026-11-18/grok/krk-half python3 -u /Users/reviewer/gate-2026-11-18/grok/krk-half/compare_krk.py full
```

Harness SHA-256 `408b86faa669784ebd944794f8af56bc466505abc9083ccd1ddd831817ffc0be`. Query binary `compare-harness/target/release/krk-half-compare` SHA-256 `07ea33212a54a956dfaf5b78b6b317a1f17304a59c828f787a9462336781004a`. The run started `2026-11-18T21:26:17.684340+00:00`, ended `2026-11-18T21:27:20.720000+00:00`, and took 63.035 seconds. The log is `comparison_run.log`.
