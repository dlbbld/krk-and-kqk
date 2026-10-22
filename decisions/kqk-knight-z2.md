# Knight approach: guarded startup corner mate

Adopted by Daniel on 2026-10-23. Exact production source:
`a35ab95a320f93c4379bcf66fd21a1687e5ef012`, runtime identity
`b0fa722997975e2f`. The later terminal-checker commit
`c7810ddf798938f0c892797896cb78b7f84de746` has the same production source.

## Adopted instruction

After Z1, check Z2 only at startup. If Black is in a corner, our queen is
at knight distance from Black and our king guards the square one step
diagonally inward from that corner, move the queen to that square. This
is mate. If neither startup rule applies, proceed to phase one.

Only six-square cages are now forbidden, using exactly the quarter-board
definition. Four-square cages are allowed. C1 keeps its existing continuation
after Black's reply: Z2 handles the additional mates before C1 is reached.
This does not introduce a later mating shortcut or a general terminal override.
Z2 receives the common uniqueness marker because it always supplies one move.

With Black on a8, Z2 selects Qb7# in these four remaining pictures:

| Queen | Our king |
| --- | --- |
| c7 | b6 |
| c7 | c6 |
| b6 | c6 |
| b6 | c7 |

Reflection gives 16 positions over all four corners. Another 16 legal
placements satisfy Z2's geometry but already satisfy Z1, which keeps priority.

## Complete comparison

The [comparison checker](../tools/checks/kqk_knight_z2_check.py), committed
before measurement in `a35ab95`, derives the pictures independently with
python-chess 1.11.2 and verifies that each prescribed move is legal and mates.
It compares the complete old and new graphs using position and method memory,
not their node numbering. The baseline is pinned to
`6219c9fd8f8fa62a4c43354794a1ece93eca425b`, runtime `320ea51b7eb3f581`.
The baseline executable's reported identity is checked against that exact
retained Git tree, and both executable hashes are recorded.

Exactly 16 root states change from cage building to the Z2 startup phase.
The old 16 states have no incoming edges, so these are exclusively first-turn
pictures, never C1 after C2/C3. The other 193,756 semantic states preserve
their root flags, outgoing White choices, Black replies, successor memories
and longest-line values exactly. Incoming-edge counts may decrease because
the former startup choices are replaced by immediate mate.

| Indicator | Adopted version |
| --- | --- |
| Legal starts | 144,508 |
| Starts mating under every choice and reply | 144,508 |
| Reached position-and-method states | 193,772 |
| Maximum White moves | 33 |
| Sum of per-start longest lengths | 2,242,268 |
| Mean per-start longest length | 80,081 / 5,161 = 15.516566557 |

The old sum was 2,242,308. Only the 16 new one-move starts improve. Every
other permitted line is retained from the baseline; the only new lines are
immediate mates. Thus this adoption introduces no new repetition history or
fifty-move exposure. This comparison is not a fresh independent draw-checker
run or blinded review; earlier baseline draw evidence remains separately
identified in the [early-mate assessment](kqk-early-mate-assessment.md).

## Explicit endings and marker checks

The [terminal-choice auditor](../tools/checks/kqk_terminal_choices_check.py)
at `c7810dd` independently replays every checking White choice and every
reported terminal choice, comparing the complete legal Black reply sets.
Knight approach has 784 Z1, 16 Z2 and 16 M2 mating choices, and no preparatory
mate. Its graph contains 520,752 White choices. Quarter-board retains its
784 Z1, 200 A1 and 56 M2 mating choices. The auditor now checks these against
each method's explicitly authorized written endings: quarter-board A1's
mate-or-continue sentence is no longer reported as an unexpected mate.

The [cardinality checker](../tools/checks/move_choice_counts.py) scanned all
six current controller graphs and verified every uniqueness marker in all
five documents. Knight approach now has five markers, including Z2; there
are 62 in total. Native Windows validation passed all 100 Rust tests, all
59 Python tests, formatting, documentation gates and the five methods'
continuation-text checks. A fresh review-packet builder smoke check passed;
no independent AI review was performed by that preparation.

## Retained evidence and reproduction

All checkers named here and their dependencies are present in the exact
measurement commits above. Checker hashes normalize CRLF to LF; receipt
hashes below are of the exact stored bytes. Local Git attributes preserve
those bytes.

| Receipt | Line endings | Raw SHA-256 |
| --- | --- | --- |
| [Comparison](evidence/kqk-knight-z2/comparison.json) | LF | `d1dc00e9ba21411fbba2c3049c1a140ff9bad4d3e52286b3e39de8d8da8ea7c2` |
| [Terminal choices](evidence/kqk-knight-z2/terminal-choices.json) | LF | `5e7acd5833acc8aced3e66049e45e9faf1da10d9d7d3a5b790a99bb01bbf7966` |
| [Move counts](evidence/kqk-knight-z2/move-counts.json) | CRLF | `74bae2755c147a6299ff4a2979be6c6c4d3a69309033b78ddc7bd6c1e0ff97ef` |

LF-normalized checker SHA-256 values:

- Comparison: `f8af322e56e351ebba618e538783d9af862c0fb2b1585c9e60b8a861f3b50de8`.
- Terminal choices: `319644d50dda667f0ed2fce79e8a0476dc6fbfb896015bba9ff0f71d98e91fdd`.
- Move counts: `eb814938516119fc79491fcccfa4b89c68cfea35ce490c974c64f31b3d703fcf`.

Build the baseline in a separate checkout of its pinned commit and retain its
`kqk_daniel` executable. Build the adopted source with `cargo build --release
--bins`, then run the comparison checker with `--before-binary` pointing to
the baseline executable and `--output` naming a new receipt. The terminal
auditor and cardinality checker take `--output` paths as well. The comparison's
full intermediate graphs live under ignored `target/kqk-knight-z2`; its receipts
retain their hashes, and the exact committed sources regenerate them.

The shared phase-scan clarification is present in all five documents and
quarter-board A1's explicit ending is adopted. At this measurement, the
shorter final-cage definition and corresponding noncircular cage-lock/table
wording remained a separate discussion item. Daniel subsequently adopted
those definitions; see the [table-definition verification](kqk-final-cage-table.md).
The development publication gate and the need for a fresh independent review
round remain unchanged.
