# Knight Follow: restore the fixed finish

On 2026-11-11 Daniel requested restoring the two-square final cage and fixed
queen and king destinations. He prefers the same target-position pattern as
KRK quarter-board. No human memorability or usability result is claimed.

The improved shortest king walk remains adopted. The four-square edge finish
is retained as a historical experimental variation, with its implementation at
`e65c06fce9208932695c661b89a26dacdf9ff59c` and its
[measurement record](kqk-knight-follow-four-edge-2026-11-05.md).

Restore the Knight Follow controller, instructions, instruction tests, relevant
document models and continuation controls to their exact contents at `feeb621`.
That snapshot includes the improved king walk. In particular, restore the
negative-control counts changed by `1b09c58` for the four-square finish.
Keep the unrelated KRK research added through `0498b2a`.

The retained [king-walk verification](kqk-knight-follow-king-walk-2026-11-05.md)
covers all 144,508 legal starts, maximum 32 White moves and mean of each start's
longest game 14.725080964. These are reused measurements of the restored method,
not a new measurement of the current whole repository. Their original commit
and runtime identity remain authoritative. Final-candidate review is still
pending under the publication policy.

## Restoration checks

The restored controller, instruction document, Rust instruction tests and four
affected checker files have no Git diff against `feeb621`. All 34 Knight Follow
instruction tests passed in Ubuntu through WSL using `target/wsl-tests`.
The three continuation-condition and three skipped-condition Python tests
passed. Documentation link/dependency gates and whitespace checks passed.
No fresh exhaustive measurement or independent AI review was run.
