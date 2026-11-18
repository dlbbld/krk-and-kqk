# Comparison: KQK knight follow

The frozen Python selector and the author controller `src/kqk/knight_follow.rs` are behaviorally equivalent on this domain. Every legal start was expanded through every reachable paired state. White candidate sets, Black replies, and successor behavior match. Per-start longest mating lengths `L(s)` match. Memory is not stored in the same shape. That is a representation difference, and it does not change a move.

This does not repair either program, and it does not confirm the written instructions in full. The stage-one findings stay findings: rule 3.2 can be asked for a move it does not have, and the one-line lock-square wording disagrees with itself on a 2×2 cage. Neither case changes a candidate in this tree. No author measurement report was used as a result. The author's `audit` and `graph` commands were not run.

## Identity

Independent artifacts were copied to `independent-snapshot/` and hashed before `03-author-source.zip` was opened. The manifest is `independent-snapshot/SHA256SUMS`. The selector hash is `0e41d7f99bab494e730ed56d7da27310821cca589006e1a26ef5d6c1551efcc0`. The reading hash is `54c24078e7b6f056863c9d4275c05117aedcfd8d7ef27747e6f34ca38de65567`. The measurement harness hash is `e472019de3021a495f672488b356a65c6e5dc6bb94673c3d46bb79a859cacd12`.

Author zip SHA-256: `1721bb31a5d4194dffafd37888c960cce8ef6740d0e1b99cd17e8b3d38b16ca8`. Author `build_id`: `f22ca3c8c77ccf8d`. Controller SHA-256: `d2b29e0d1e16d3524b92d5343411702d68a26b9e4e3bfc939e9a8891a92ddeae` (`author-workspace/src/kqk/knight_follow.rs`).

Comparison harness, recorded before the official run and checked at startup:

- `compare_kqk.py` `83a61a4043e9286679809d8e6056780af2a944712cd084f824cacfc90168faa8`
- `comparison-harness/src/main.rs` `64e2ec46bdfdaa2e0e7575434c5f989eb18c8d955bcec0f136df0e3ea745ae0c`
- policy dump `comparison-harness/author-policy.txt` `b626ba0990a52155acb24e3444298c0380db649c41b5ee5f343d4deb74febc34`

Command that produced the result:

```
cd /Users/reviewer/gate-2026-11-18/grok/kqk-knight-follow
cargo build --release --bins
# in author-workspace; binary author-workspace/target/release/kqk_daniel
cargo run --release -- author-policy.txt
# in comparison-harness; calls Play::moves and Play::advance
PYTHONPATH=. python3 comparison-harness/compare_kqk.py full
```

Started `2026-11-18T12:53:36Z`, finished `2026-11-18T12:56:14Z`, exit 0. Log: `comparison-full.log`. Machine summary: `comparison-summary.json`. Full paired-state file: `comparison-states.jsonl` (300,847,328 bytes). An earlier walk was aborted because its queue stored duplicate states; that partial log is `comparison-aborted-queue.log` and is not a result. A two-start check of the corrected harness is `comparison-dev-2.json` and is not a complete-equivalence result.

The CLI was built with rustc 1.97.1 on macOS. `kqk_daniel --knight-follow build-id` prints `f22ca3c8c77ccf8d`. On `8/8/8/8/8/7Q/2k5/K7 w - - 0 1` the CLI lists `h3h1` and `h3h8`, both rule 1.3.

## What was compared

A paired state is a piece placement, a side to move, the Python continuation pointer, and the author `Phase`. Pairing starts from every legal White-to-move king, queen, and black king placement (half-move clock 0, no castling, no en passant). Python memory begins at `enter_phase(1)`. Author memory begins at `Play::new`, which stores the scanned phase. From each state the walk takes every Python candidate and every author candidate, then every legal Black reply. One-sided moves would have been followed with the other side marked absent. There were none.

Rule numbers are the author's own labels (`1.1` through `4.2`), not a private renumbering. `C1` is 1.1, `C2` is 1.2, `C3` is 1.3, `A1` is 2.1, `F1`–`F6` are 3.1–3.6, and `M1`/`M2` are 4.1/4.2. A candidate set matches when the sorted pairs of rule number and move match. Successor behavior matches when the state after the reply has matching candidate sets. `L(s)` is the longest line, in White moves including mate, on which every own candidate and every own Black reply mates. It is computed separately on each side's own edges.

The Python length sum was checked against the frozen measurement: maximum 32 and sum 2,127,892. It matches, so this harness did not replace that result.

## Counts that support the verdict

These are the fields in `comparison-summary.json`.

| Item | Count |
| --- | --- |
| Legal starts | 144508 |
| Paired White states / candidate sets compared | 270736 |
| Paired Black states / reply sets compared | 104668 |
| Successor links compared | 1922968 |
| White candidate-set mismatches | 0 |
| Of which rule-only / move-set | 0 / 0 |
| Black reply mismatches | 0 |
| Author moves python-chess rejects | 0 |
| One-sided states | 0 |
| Successor links whose child candidates differ | 0 |
| Starts with both `L(s)` defined | 144508 |
| Starts with equal `L(s)` | 144508 |
| Starts with unequal or one-sided `L(s)` | 0 |

Author `legal_wtm` also counts 144508, the same as the independent geometry count. Maximum `L(s)` is 32 on both sides. The sum of `L(s)` is 2,127,892 on both sides. The mean, weighting each start once, is 2127892/144508 = 40921/2779 (14.725081).

`complete_equivalence` is true because the run covers every legal start, every compared candidate set matches, every compared reply set matches, no successor link leads to a candidate mismatch, and every `L(s)` is defined and equal.

One shared maximum line, the same UCI sequence from both replays, starts at `8/8/8/8/8/7Q/2k5/K7 w - - 0 1` and ends `b5b7`. The full sequence is `longest_example` in `comparison-summary.json`. The frozen measurement witnesses a different 32-move line from that same start, beginning `Qh8` rather than `Qh1`. Both moves are the rule 1.3 candidates the CLI lists. The lengths agree. The witness tie-break is not part of either method.

## Agreements

On every paired White state the two controllers select the same rule number and the same set of moves, including ties. Priorities therefore agree in effect: the first supplying rule is the same rule. Phase continuations agree in effect: after each shared move and each Black reply, the next candidate set matches, for all 1,922,968 such links.

Black reply generation agrees on every paired Black state. python-chess and `position::black_moves` return the same destination squares and the same capture marks.

The mating rules are inside `knight_follow`, not a call to another method's player. The author asks `geometry::final_squares` for the lock, support, and mating squares, then plays 4.1 or 4.2. The Python selector asks its target-cage table and plays 4.1 or 4.2. A separate pass over all 144508 legal starts, using `kqk_daniel --knight-follow finish-squares` against `target_cages`, found the same presence and the same three squares on every start: 896 positions have them, and 143612 have neither. That pass is not part of the hashed harness. It is why the mating phase did not need a second interpretation inside the tree.

No reached state was one in which both sides supplied no move.

## Representation, not a move difference

The author stores one phase: `BuildCage`, `ShrinkCage`, `ReachFinalCage`, or `Mate`. `Play::new` writes the scanned phase immediately. The Python selector stores a continuation pointer and starts every game at `enter_phase(1)`, scanning inside `select`. After a move it stores `enter_phase`, `at_rule`, `after_1_2`, or the 4.2 unspecified pointer.

A coarse bucket of those stored tokens differs on 69,984 paired White states whose candidate sets still match. The bucket is not the equivalence test. It only shows that the stored names are not the same object.

Example, a legal start, record in `comparison-states.jsonl`:

- FEN `8/8/8/8/8/8/3k4/KQ6 w - - 0 1`
- Python memory `enter_phase:1`
- Author memory `ReachFinalCage`
- Both candidates: rule 3.2, `b1b3`, then Python `at_rule:3.1` and author `ReachFinalCage`

The next Black replies are `d2c1`, `d2e1`, and `d2e2` for both. Later candidate sets on those branches match, which is why the stored-token gap is not a behavior gap. The same pattern appears wherever Python still says `enter_phase:1` or `at_rule:3.1` while the author says `ReachFinalCage`: the pointer names differ, and the rule that actually fires is the same.

`after_1_2` versus staying in `BuildCage` is the same kind of difference. `BuildCage` rescans on the next call. `after_1_2` enters phase 2 when a valid cage exists and otherwise resumes at 1.1. On the reached positions those procedures select the same next rule and the same moves.

## What this does not reclassify

There is no selector bug and no measurement bug in the compared outputs. The independent length sum is unchanged. The author source was not edited. Empty action lists versus a labelled instruction-gap were not observed on any reached state (`both_supply_no_move` is 0), so that off-tree difference in failure reporting was not exercised.

The 2×2 lock-square wording still disagrees with itself. A 2×2 cage is illegal with White to move, and it is not a reached state. The rule 3.2 position `Q7/8/1k6/8/K7/8/8/8 w - - 0 1` is still a direct-call gap for the Python rule, and no paired continuation in this tree resumes there with no move.
