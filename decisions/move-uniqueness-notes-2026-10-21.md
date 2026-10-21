# Uniform notes about rules with one move

2026-10-21. Adopted at Daniel's request after the editorial scan of all five
methods. This changes presentation, not the permitted play or controllers.

## Presentation

Use the following separate paragraph under each move-producing rule that
always supplies one move when reached in the method:

> **Note:** This rule allows exactly one move per White turn.

The same sentence covers the successive steps of KRK half-board Q1/Q2 and
KRK quarter-board R3. R3's second step now says to move the rook to a guarded
square that re-establishes the cage; its uniqueness is stated in the note.
The compulsory second step, timing and continuation remain unchanged.

Each document states that these notes concern positions reached by following
the method, when the named rule is used, and add no check for the player.
They do not assert uniqueness in arbitrary injected method states. Earlier
rule failures and the committed rank/file play remain part of the scope.
No note is added for a phase/axis choice that makes no move, a delegated
mating task with multiple choices, or a rule that sometimes has tied moves.
Existing explanatory geometry and operational uses of "only" remain.

Daniel separately instructed removing KRK half-board FF2's parenthetical
about never increasing distance to mate. It is removed without asserting
that unverified statement elsewhere. Historical evidence and frozen review
packets retain their original wording.

## Complete graph count

Measured runtime and checker snapshot: Git commit `832fa3b`.
Runtime source identity: `cb118d80c3a47924`.
The native Windows release binaries were rebuilt from this checkout and
executed successfully, with Windows security settings unchanged.

The [checker](../tools/checks/move_choice_counts.py) streams every complete
production graph. At each position-and-method state, it groups distinct
physical White moves by selecting rule, deduplicating Black replies. At
uncommitted half-board axis choices, rank and file rules are counted separately.
It records the distribution of candidate counts and a concrete example for
each count. It then requires exactly one standardized note under every eligible
written rule and none under other rules. R3 and its compulsory R3.2 action
share one written note, after checking both actions separately.

| Method | Legal starts | Reachable states | Notes |
| --- | ---: | ---: | ---: |
| KRK half-board | 175,168 | 241,840 | 14 |
| KRK half-board with optional switches | 175,168 | 241,040 | 2 additional |
| KRK quarter-board | 175,168 | 180,048 | 15 |
| KQK cage-knight | 144,508 | 193,772 | 4 |
| KQK half-board | 144,508 | 202,836 | 14 |
| KQK quarter-board | 144,508 | 293,128 | 7 |

There are **56 notes** across the five documents, including the two optional
KRK half-board switch rules. All notes match the complete graph counts.

Eligible written rules:

- KRK half-board: Q1, Q2, FR1–FR6, FF1–FF6, optional FR0 and FF0.
- KRK quarter-board: R1, R3, R4, FR1–FR4, FF1–FF4, MR1, MR2, MF1, MF2.
- KQK cage-knight: K3, F1, F2, M2.
- KQK half-board: Z2, Z3, Z4, Z6, FR2, FR4–FR7, FF2, FF4–FF7.
- KQK quarter-board: Z2, Z3, Z4, R1, L1, L2, M2.

The [retained counts](evidence/move-choice-counts-2026-10-21.json) contain
binary hashes, all rule-count distributions, example positions/memory/moves,
and the checker SHA-256 after CRLF-to-LF normalization:
`bbb3f2e7225775647e3339216b85768309247ac38b1a3d62ed1aae71f432ad69`.
The checker was committed before this run. Its retained committed bytes and
the runtime sources were checked against those identities at recording time.

Reproduce after building native release binaries with `cargo build --release --bins`:

```text
python -X utf8 -B tools/checks/move_choice_counts.py --output target/move-choice-counts.json
python -X utf8 -B tools/doc_gates.py
```

This is a complete cardinality check of the existing production controllers,
not a new independent derivation from prose, human practice assessment or
publication-readiness certification. No fresh mating-length or repetition
measurement is claimed. Production source identity is unchanged.
