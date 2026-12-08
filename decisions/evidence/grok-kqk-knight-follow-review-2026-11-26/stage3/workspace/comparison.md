# Comparison: KQK knight follow

The frozen independent selector and the author's `knight_follow` controller are behaviorally equivalent on every legal start and every state reached from those starts. Candidate sets, rule ids, legal Black replies, mate and stalemate classification, and successor decision states all match. Per-start longest lines L(s) match for all 144508 starts. Memory layouts are different representations of those same decisions.

Equal aggregates are not the verdict. The verdict is the paired-state counts in `comparison-summary.json`: every mismatch counter is 0, every start has both lengths, and those lengths are equal. `comparison-states.jsonl` contains all 960536 paired records and no unmatched record.

## Counts that support the verdict

| Compared item | Count | Mismatches |
| --- | --- | --- |
| Legal starts | 144508 | |
| White candidate sets | 288656 | 0 |
| White move sets | 288656 | 0 |
| Same moves, different rule | | 0 |
| Black reply sets on reached moves | 671880 | 0 |
| Successor edges | 2086008 | 0 |
| Terminal classification | | 0 |
| Continuation that still requires a reply on a mating move | | 0 |
| Per-start L(s), both defined | 144508 | 0 |
| Unpaired White moves | 0 | |
| Empty candidate sets | 0 | |
| Illegal instructed moves | 0 | |
| Queen-capture replies | 0 | |

Distinct author states in the paired walk: 195172. That equals the author's own reachable graph (`kqk_daniel audit` and `compare_oracle`). Distinct independent states: 285848. That equals the independent all-choice graph. The paired White count is 288656 because a few positions are reached under more than one author phase for the same independent memory. Every such pair still selected the same moves and the same rule.

Black reply generators were also compared on every non-adjacent placement, 223944 positions, including positions the tree does not reach. Mismatches: 0.

## Lengths

L(s) is the all-choice graph length: a position is won only when every permitted White move and every legal Black reply wins, and the length is one plus the longest successor. A cycle stays undefined. This is the author's measurement definition. The independent graph was built from the frozen `select` and the same definition.

| Side | Defined | Sum of L(s) | Maximum |
| --- | --- | --- | --- |
| Independent graph | 144508 | 2078428 | 31 |
| Author graph | 144508 | 2078428 | 31 |
| Equal per start | 144508 | | |

The independent sum and maximum are the same numbers as the frozen stage-two measurement. That run did not keep a per-start table, so these per-start values are a recomputation from the unchanged selector. They do not replace the stage-two result. The stage-two search was path-accurate and reported no repeated position and no fifty-move claim; the matching aggregate is what that search implies for a graph with no repeated position.

Both graph solvers name the same longest start, `8/8/8/8/8/7Q/2k5/K7 w - - 0 1`. `kqk_daniel game` on that FEN prints the same 31 White moves as the stage-two PGN, ending `b5b7`.

`kqk_daniel audit` printed:

```
KQK knight follow method: 144508/144508 legal starting positions mate under every allowed choice and reply
reachable position-and-method states: 195172
mean longest line over mating starts: 14.382788496 White moves
longest line: 31 White moves; failing starts: 0
longest start: 8/8/8/8/8/7Q/2k5/K7 w - - 0 1
```

The mean is the decimal of 2078428/144508. The oracle summary in `comparison-output/author-graph-summary.txt` has the same integers. The audit log is `comparison-output/kqk-daniel-audit.txt`.

## Agreements

From each of the 144508 legal White-to-move starts, both controllers were started in their own initial memory. The independent memory is always `enter phase 0`. The author's `Play::new` chooses one phase. Those initial pairs are exactly the 144508 rows below whose independent memory is `enter phase 0`.

At every reached White state the sorted pairs `(UCI, rule id)` were equal. Rule ids are `0.1` through `4.2`, mapped from the author's `Rule` labels. The same rule supplied the same moves, so the phase priorities agree on the reached graph: the controllers do not merely find the same squares under different instructions.

Each White move's legal Black replies agree, including captures. No reached move allowed a queen capture. A move that ends the game is checkmate for both, and the independent continuation on that move is terminal (`0.1` or `4.2`). The author stores a next phase on that action; the phase is unused because Black has no reply.

After each common quiet reply, both controllers produce a next memory. The next White state was queued and compared. Those later candidate sets match, which is the successor-memory check. The stored names of the memories are listed below and are not the same strings.

There is no separate delegated mating player. `knight_follow` does not call `quarter` or `knight_push`. Rules 4.1 and 4.2 are generated inside `knight_follow` from `geometry::final_squares`, with the support square overwritten to the diagonally inward square. Those rules matched the independent 4.1 and 4.2 moves on every reached state.

## Representation

The author memory is one of six phases: `CornerMate`, `BuildCage`, `EstablishDistance`, `ContinueDistance`, `ReachFinalCage`, `Mate`. Several of those phases recompute the entry condition inside `moves` before a rule is chosen. `BuildCage` calls `starting_phase`. `EstablishDistance` and `ContinueDistance` move to mate or to the final cage when a target cage or knight distance is present. The independent memory is `enter phase N` or `resume at R`, and `select` checks phase entry or walks from the named rule.

The reached pairs, all with matching candidates, are:

| Independent memory | Author phase | States |
| --- | --- | --- |
| enter phase 0 | BuildCage | 74452 |
| enter phase 0 | EstablishDistance | 57640 |
| enter phase 0 | ReachFinalCage | 11352 |
| enter phase 0 | Mate | 872 |
| enter phase 0 | CornerMate | 192 |
| enter phase 2 | EstablishDistance | 69008 |
| enter phase 2 | BuildCage | 256 |
| enter phase 3 | ReachFinalCage | 22816 |
| enter phase 3 | ContinueDistance | 3976 |
| enter phase 3 | Mate | 448 |
| resume at 1.1 | BuildCage | 4868 |
| resume at 2.1 | ContinueDistance | 19360 |
| resume at 3.1 | ReachFinalCage | 22528 |
| resume at 4.1 | Mate | 888 |

`enter phase 0` occurs only on the 144508 starts. Later rows are the same decisions under the two stored forms. For example, `resume at 4.1` and `Mate` both play 4.1 or 4.2, and `resume at 3.1` and `ReachFinalCage` both play the phase-three rules. This is a representation difference. It is not a move difference and not a measurement error.

## Code differences that did not change a reached move

These are differences in how the sources are written. On the reachable graph they produced the same candidate sets, so they are not reported as mismatches.

- Target cage. The independent selector treats a target as a valid quarter cage whose queen stands on a lock square of that corner. The author `final_squares` requires `geometry::valid_cage` and a corner pair: Black has one legal orthogonal step, and that square's only legal step is back. Knight follow then sets the support square two diagonal steps inward from the mating square. The lock, support, and mating coordinates used by both sides are the same squares (`b5`/`d7` and `c6` for a8, and the symmetric squares). No reached state exposed a different 3.x or 4.x move.
- Same-line king step in 4.1. The author rejects any support step that lands inside the cage, including the direct step along a shared rank or file. The independent reading adds the outside-the-cage filter only when the diagonal step would enter the cage. No reached 4.1 candidate set differed.
- Empty results. An author position with no move is an empty `Vec` and carries no rule id. The independent selector returns a labelled `instruction-gap`. No reached state was empty for either side.
- Phase zero. The author checks corner mate in `Play::new` and does not return to it. The independent selector checks phase 0 only from `enter phase 0`, which the search uses at the start. Both played 0.1 on the 192 corner-mate starts and nowhere later.

No code error is assigned. Neither implementation was edited to force these matches. The independent selector hash is still `d03675c4ee7b2a7ed79ab6fa476dc7cdfdc2079ed4d667186ed363b89e29589b`. The author controller hash is still `aef41e386eaab64bc62d15a0a5720ab2634f1bc5b183b4512edf024ca2a58a94`.

## Scope

The comparison covers every legal White-to-move KQ vs K start and every state reached by taking every permitted White candidate and every legal Black reply, with each controller's own memory updated along the way. It does not claim that every unread combination of a position with an unreachable memory would match, and it does not re-litigate the stage-one wording points that were not implemented. Those other readings were not what either of these two programs ran.

The stage-two path search checked threefold repetition and the fifty-move rule. The author graph treats a cycle as an unresolved failure and does not apply a fifty-move clock. No reached line needed either draw: the stage-two search recorded no second occurrence, and both graphs give a finite L(s) for every start.

## How to reproduce

Environment: macOS, rustc 1.97.1 (`8bab26f4f 2026-07-14`), cargo 1.97.1, Python 3.12.8, python-chess 1.11.1. This was not Windows and not WSL. `CARGO_TARGET_DIR` stayed the crate's default `comparison-workspace/target`.

Author archive SHA-256: `547ccc5c737aae72a5aee334c174c596d01f9f73ce78d9a6cb67ce2381bb9d5e`. Package `krk-and-kqk` 0.8.0, edition 2024. The pristine extract is hashed in `comparison-author-identity.sha256`. The comparison binary `compare_oracle.rs` was added after that hash; its SHA-256 is `11eb2700ebf7ebc43791b651b449c6999cb2a927d82fb1e1e6f1ba310e8d2965`. It calls public `Play` methods and does not change `knight_follow.rs`.

Harness `compare_kqk.py` SHA-256, recorded in the summary and unchanged after the run: `10c2b15d70861116d10e30a0e84939379d52b4eadd110a3ed5e8b7a144784ef5`.

```bash
cd comparison-workspace
cargo build --release --bins
./target/release/compare_oracle dump ../comparison-output
./target/release/kqk_daniel audit | tee ../comparison-output/kqk-daniel-audit.txt
cd ..
python3 compare_kqk.py --author-dir comparison-output \
  --summary comparison-summary.json \
  --states comparison-states.jsonl --full-states
```

The summary command field is `compare_kqk.py --author-dir comparison-output --summary comparison-summary.json --states comparison-states.jsonl --full-states`. It started `2026-11-26T14:45:24+01:00` and ended `2026-11-26T14:46:23+01:00`.

Independent stage artifacts were copied to `independent-snapshot/` and checked against `independent-snapshot/SHA256SUMS` before `03-author-source.zip` was extracted. The live selector, reading, measurement, games, and access files were not modified.
