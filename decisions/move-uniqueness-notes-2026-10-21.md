# Uniform move-uniqueness annotations

2026-10-21. Adopted at Daniel's request after the editorial scan of all five
methods. This changes presentation, not the permitted play or controllers.

## Current presentation: shared asterisk markers

Later on 2026-10-21 Daniel adopted the asterisk presentation, explicitly
including instructions whose piece and destination already make the move
obvious. Replace the repeated note paragraphs with one shared explanation
under How to perform the instructions in each method:

> (*) When this instruction applies, it allows exactly one move.

The explanation retains the reached-position scope and says that it adds no
check for the player. Ordinary rules have a plain asterisk after the bold
title, separated by a space. KRK half-board Q1 and Q2 each have an asterisk at
the end of steps one, two and three instead of on the title. KRK quarter-board
R3 has an asterisk on each of its two steps, including the king step, as
Daniel explicitly requested. No tied-choice rule or nonmoving phase/axis
selection gets a marker. All other playing text is unchanged.

The 56 prior rule notes become **61 instruction markers**: 20 in KRK
half-board including optional FR0/FF0, 16 in KRK quarter-board, four in KQK
cage-knight, 14 in KQK half-board and seven in KQK quarter-board. Each document
also has one asterisk explaining the marker.

The current checker validates every marker against the original retained
complete graph counts below, including the exact numbered-step placements.
It checks that the current runtime identity still matches those counts.
Its `--verify-only` mode avoids regenerating unchanged graphs:

```text
python -X utf8 -B tools/checks/move_choice_counts.py --verify-only decisions/evidence/move-choice-counts-2026-10-21.json
```

Daniel's screenshot showed the initial backslash escapes appearing in the
reader's display. The source now uses plain ASCII asterisks, separated by a
space, with no escape characters. The legend uses parentheses to keep its
initial asterisk from becoming a Markdown bullet. Both source text and rendered
text therefore show the intended symbol. This correction changes no marker
placement or playing instruction.

The original counts, checker identity and production source snapshot remain
frozen. The current checker's formatting validation has a new source identity;
do not attribute it to the original hash. The continuation-text reader also
ignores the uniqueness markers, so typography is not interpreted as a playing
continuation. Stripping the markers/shared explanation and the previous
notes restores every previous nonblank playing-instruction line. Current
document continuation tables agree for all five methods; the existing three
continuation-condition and six instruction-litmus checks pass, as do the
document/dependency and whitespace gates. No new graph or mating measurement
is needed or claimed for this presentation-only adaptation.

## Initial presentation (superseded later the same day)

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
