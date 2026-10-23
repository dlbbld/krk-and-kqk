# KQK half-board: can phase zero be omitted?

Development investigation, 2026-10-14. No complete queen method is adopted here.

## Result and its scope

**The rook's corner startup task is unnecessary for the corresponding queen
positions.** Without phase zero, every permitted continuation mates from all
**48** legal queen positions matching the rook's Q1/Q2 shapes, and from the
broader set of **376** legal corner-opposition positions. The longest allowed
line from either cohort is **nine White moves**.

This supports drafting the queen method without that separate startup phase.
It does **not** establish a working queen method from every position. A literal
adaptation of the ordinary rook rules still allows stalemate in tightening
and king approach. Those failures occur outside the corner-opposition cohort;
retaining the rook's startup task would not address them.

The [first-move investigation](kqk-half-startup.md) verified that every one of
the 376 corner-opposition starts has a queen mate in one. A startup mate check
could therefore save moves, but the present result shows it is not needed for
eventual mate from that cohort. This is a correctness statement about that
cohort, not an adoption of an optional optimization or evidence of human usability.

## Exact draft checked

- Use the verified [B1--B3 cage-building procedure](kqk-half-build.md), excluding
  stalemate and queen capture **before** selecting B1's smallest depth on each
  axis. Already-caged starts skip phase one.
- S1--S3 freely select from the rank and file cages that exist on White's turn.
  Hold the selected axis thereafter. No optional switching rules are included.
- Follow the core rook FR1--FR6/FF1--FF6 order with queen legality. Tightening
  permits any queen move meeting the smaller-depth and unattacked-destination
  conditions; diagonal tightening is included. Evasion, checking and waiting
  retain their stated straight-line movements. King approach retains the stated
  shared-line or diagonal step towards its target.
- Do not add a phase-zero check, an early-mate override, a stalemate filter
  outside B1 or a replacement move when a rule fails.

These choices make the experimental reading explicit. In particular, Daniel
had specified the new stalemate exclusion for **phase-one B1**, not yet for
ordinary tightening or king approach.

## Exhaustive graph

The Python model enumerates all **144,508** legal White-to-move KQK positions
and their permitted initial axes, producing **153,804** position-and-axis
states. Uncaged states carry no axis. Each edge retains a permitted White move
and a legal Black reply; S3 branches into both available axes after preparation.
Checkmate is terminal success. Queen capture, stalemate, a lost held cage or a
move gap is failure. The universal solver assigns a mating bound only when
every successor has one; an available mating alternative cannot hide a bad
choice or a cycle.

| Starting cohort | Starts | All permitted lines mate | Failed or unresolved | Maximum among successful starts |
| --- | ---: | ---: | ---: | ---: |
| Original rook Q1/Q2 shapes, with queen material | 48 | 48 | 0 | 9 |
| Black in a corner, kings in opposition along an edge | 376 | 376 | 0 | 9 |
| All legal starts | 144,508 | 81,744 | 62,764 | 36 |

The last row's 36 is a bound only for the successful subset of this unfinished
draft. It is **not** a complete-method bound. The first two rows overlap.

Direct failing edges in the literal ordinary rules:

| Rule | Stalemate edges |
| --- | ---: |
| FR1 | 960 |
| FF1 | 960 |
| FR5 | 184 |
| FF5 | 184 |

There are no direct queen-capture, lost-cage or move-gap edges in this graph.
The failed-or-unresolved category remains the solver's exact classification;
this record does not silently classify every unresolved state as a stalemate.

## Examples and rule priority

**White Ka3/Qc2, Black Ka1** already has a rank cage. FR1--FR3 have no move.
The kings are in opposition, so **FR4 plays Qc1 mate**. FR5 is not consulted.
An early conversational suggestion that Kb3 would be selected was incorrect:
although Kb3 is legal and stalemates, it is excluded by the actual rule order.
The checker has an explicit rank/file symmetry control for this priority.

An actual ordinary-rule failure is **White Ka1/Qc5, Black Ka8**. There is a rank
cage, and FR1 permits **Qc7 stalemate** as a deepest unattacked tightening.
The problem remains even if tightening were restricted to the queen's file,
because Qc7 is a straight move. This failure is outside the startup cohort.

King approach also needs attention in already-caged starts. With **White
Ka1/Qc7, Black Ka8**, FR1--FR4 supply no move and FR5 plays **Kb2 stalemate**.
The source position is legal with White to move: the fact that Black would
have no move if it were Black's turn does not itself end a White-to-move game.
The definition and handling of such existing cages need an explicit method
decision; the checker must not repair them silently.

One longest permitted startup continuation, **White Kc1/Qg2, Black Ka1**:

1. Qb7 Ka2
2. Kc2 Ka3
3. Kc3 Ka4
4. Kc4 Ka5
5. Qb1 Ka6
6. Kc5 Ka7
7. Kc6 Ka8
8. Kc7 Ka7
9. Qa1 mate

B1 builds a one-file cage. FF5 approaches, FF6 waits, and FF4 mates in
opposition. No phase-zero instruction is used. The retained JSON supplies
FENs and rule labels for this line and the other examples.

## Reproduction and validation

Checker, imported helpers and runtime source are retained at commit
`5b0f461b9224d84696e750a5037cff027a4f476b`.
The contextual runtime source identity remains `4034ef255d2957b4`.
This investigation uses an independent Python model; it changes no Rust method
and executes no Rust build.

Run `python tools/checks/kqk_half_no_quick_check.py` with python-chess `1.11.2`.
The checker verifies itself, all imported local helpers and the runtime source
files against the retained Git snapshot before recording results. Its default
output is ignored `target/kqk-half-no-quick.json`. The retained output is
[kqk-half-no-quick-results.json](evidence/kqk-half-no-quick-results.json).

Checker SHA-256 with UTF-8 bytes and LF line endings:
`fb538c1422fb024924ccd43e6eb4e1e51fdf96a12526a18d147fa1dce773794d`.
The JSON also records the LF hashes of its three imported local helpers.
These file-content hashes, the Git commit and the runtime source identity are
different identifiers.

All five controls in `tests/test_kqk_half_no_quick.py` pass: frame round trips,
opposition-check priority in both axes, the literal tightening stalemate,
free initial axis selection and universal-solver rejection of a bad choice or
reply despite a mating alternative. All seven retained example lines were also
replayed with python-chess: moves are legal, selected rule labels agree and
the final positions have the stated checkmate or stalemate result.
