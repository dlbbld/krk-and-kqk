# KRK quarter-board: explicit corner-mating task

Adopted by Daniel on 2026-10-30. Development work; renewed instruction-first
review and the publication gate remain outstanding. Practical usability has
not been tested.

## Decision

Keep the existing five phases and the corner-opposition checks in rules 1.1
and 2.1. Replace their delegated mate-within-three task with the explicit
rook instructions in the [method document](../docs/methods/krk-quarter-board-method.md#mating-task).
There is no phase zero, additional startup check or return to an earlier phase.
The mating task is a routine that ends the game.

Keep our king fixed. For kings sharing a file, a rook on that file or its
adjacent file first moves two files inward, then makes the prescribed
one-square waiting move (reversing direction at the opposite board edge),
then mates along Black's rank. From another file it mates immediately.
For kings sharing a rank, transpose ranks and files. The controller supplies
only these moves; it no longer searches among all forced mates in three.

The earlier [draft](krk-quarter-explicit-corner-mate-draft-2026-10-30.md)
checked this local recipe. Its proposed placement in phase zero was not
adopted. This decision supersedes that placement, not the recipe. Ordinary
phase rules, priorities, cage definitions and finishing continuations stay
unchanged.

## Exact measured source and results

Production source and the updated development model/checker were committed
before recording measurements:

- Git commit: `9f4d4c328a6c6543cd7a125ad4b97d730c55d15b`.
- Runtime source identity: `1fbd77979f2eff35`.
- Linux release executable SHA-256:
  `29a8d7f32e19ecbe014c4250967d46190d9e85a4c7c52fb3c0c2be76708302f4`.
- Full graph payload SHA-256, excluding its two identity header lines:
  `574fb0a55bd204cc0c68a8a1459c864cf93cb4a41cd5ac36d46494b81697c624`.

The [pairing receipt](evidence/krk-quarter-explicit-corner-mate-2026-10-30/pairing.json)
records LF-normalized dependency hashes and the committed source identity.
The [additional verification receipt](evidence/krk-quarter-explicit-corner-mate-2026-10-30/verification.json)
records graph replay, phase exits, example replay and their identities.
The exact instruction excerpt SHA-256 is
`2a5c824dab3f9199b2a7de221bb4ffd99642c2176f160bc29ef13165acb84902`;
the later presentation update fixes punctuation and links without changing
the measured Rust source or model.

Results for KRK quarter-board only:

| Check | Result |
| --- | --- |
| Legal White-to-move starts | 175,168, all mating |
| Controller states | 176,672 |
| Paired controller/model states | 288,540 |
| Paired transition checks | 3,399,680; zero discrepancies |
| Maximum permitted length | 36 White moves |
| Sum of per-start maximum lengths | 4,385,816 |
| Mean of per-start maximum lengths | 25.04 White moves, rounded |
| Independent python-chess graph replay | All starts mate; maximum 36 |
| Third occurrence on any permitted history | None, either side to move |
| Phase exits | All stated exits hold; zero task breaks or mixed phases |
| Local corner routine | All 432 legal entries; 336 mate in one, 96 in three |
| Intermediate replies in the local routine | All 192 forced; our king never moves |
| Focused Rust tests | 19 instruction tests and 2 explicit-task tests pass |
| Illustrated examples | All 13 games / 114 White choices match current controllers |

The independent graph replay checks every permitted White move, every legal
Black reply, successor boards and terminal mates, then independently recomputes
the all-successor maximum. The pairing checks the complete candidate sets,
labels and remembered continuations against the separately expressed model.
That retained model was edited for this adoption: this is development
verification, not a new blinded independent AI review.

## Reproduction

Use the source commit above, preserving its reachability. In Ubuntu/WSL:

```sh
cargo build --release --bins --lib --target-dir target/wsl-tests
cargo test --target-dir target/wsl-tests --test quarter_quick --test quarter_instructions
python3 tools/checks/krk_quarter_explicit_corner_mate_check.py
python3 tools/checks/krk_quarter_continuation_check.py \
  --producer target/wsl-tests/release/krk_daniel --output target/fresh-pairing.json
target/wsl-tests/release/krk_daniel --quarter graph > target/quarter.graph
python3 -c 'import sys; sys.path.insert(0,"tools"); from method_graph import verify; print(verify(open("target/quarter.graph"), "quarter"))'
python3 tools/checks/exit_state_check.py krk-quarter target/quarter.graph \
  --json target/fresh-exits.json
```

The pairing checker refuses to overwrite a receipt and requires its source
dependencies to match HEAD. Use a fresh output path. The graph can be
regenerated; its payload digest above identifies what was checked.
Validation used Linux/WSL, Python 3.14.4 and chess 1.11.2. It does not establish
native Windows executable validation; Windows security settings were preserved.

The two exceptional illustrated PGNs now show the file recipe with our king
on a3 and the rank recipe with our king on c1, including the opposite-edge
waiting move. All thirteen companion games were replayed against this source;
their provenance headers and the three companion PDFs were refreshed. No
playing change was made to KRK half-board or KQK Knight Push. The manuscript
source and generated appendix were updated and compiled successfully; its
existing PDF reading copy is explicitly labelled as predating this change.
