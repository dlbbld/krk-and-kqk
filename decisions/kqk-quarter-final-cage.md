# KQK quarter-board: the new final cage and R4

Development investigation, 2026-10-14. Daniel specified using the cage-knight
method's final cage, target-band king march and mate-in-one finish for the queen
quarter-board proposal. He also proposed omitting R4. The connection experiment
does not settle how reduction reaches that new finish; this record checks two
bounded questions, without implementing a complete method.

## Final-cage geometry

For Black's a8 corner, with our king outside the inclusive cage:

| Queen | Black's two remaining squares |
| --- | --- |
| d7 | a8 and b8 |
| b5 | a8 and a7 |

These are the [cage-knight final cages](../docs/methods/kqk-cage-knight-method.md).
Their rectangular interiors have three squares; the queen's diagonal controls
one, leaving two neighbouring edge squares. Qb6 or Qc7 instead leaves only a8
unattacked. With Black on a8 and Black to move, that is stalemate.

In particular, the rook quarter-board final arrangement Kb6/Qc7 against Ka8
stalemates when Black has the move. "Always stalemate" needs this qualification:
if Black is instead on b8, Qc7 gives check and forces it into a8. Do not treat
every placement of Black within the old rook's two-square strip as stalemate.

## R4 can be omitted in the checked local variants

Inspect every legal White-to-move position with a guarded queen, our king outside
its cage, and both interior dimensions greater than one: **8,320 positions**.
Use full queen movement for R1, retaining the rook instruction's smaller-cage
comparison and prohibition on crossing Black's rank or file.

Under the original R1/R3 priorities, **R4 is never reached**. The result is the
same when stalemate candidates are excluded before those priorities. Removing
R4 preserves their selected local moves.

The reason must include rule priority. Black can guard a nearby shrink target
without attacking the queen: there are 480 such positions before considering
R1. For example, Kd7/Qc6 against Kb8 is legal, but our king cannot step to c7.
R1 already permits Qc7+, so the original rules do not reach R4 there.

As a separate local diagnostic, disallow R1 cages with at most two interior
squares while retaining the stalemate filter. R4's condition then occurs in
eight positions, including that example. In each, its entire permitted move set
is identical to R5's, so omitting R4 still preserves the local choice set.
This does not prove termination of that modified reduction: in particular,
R3's subsequent R2 restoration has not been checked with the size restriction.

## A tested bridge from a sufficiently large one-line cage

The rook's final-building phase has a useful adaptation. For the a8 corner:

- Replace the final queen target c7 by **d7** for a rank strip, and b6 by **b5**
  for a file strip.
- Use **c6**, the square two ranks and two files inward from a8, as the king's
  guide square in either orientation while the queen still needs protection.
- First try the instructed straight queen shrink along the strip, as far as
  possible while remaining guarded and **without passing the new queen target**.
- Otherwise move our king to a legal square that guards the queen and stays
  outside the inclusive cage, minimizing king distance to that guide square.
  This is the original nearest-legal-square choice, not a requirement that
  each move strictly decreases distance.
- As soon as the new final cage has been reached after Black's reply, hand over
  to the cage-knight method's target-band march and mate-in-one phase.

Rotate or reflect the construction for the other corners. Only the first part,
through reaching the final cage, is measured in this one-line experiment.

The experiment includes every legal **guarded** one-line-cage position with at
least three interior squares. It uses **no global stalemate filter**:

| Check | Result |
| --- | ---: |
| Entries already having the new final cage | 80 |
| Other one-line entries | 576 |
| Entries reaching the final cage under every choice and reply | 576 |
| Move gaps, captures, stalemates or nonterminating entries | 0 |
| Maximum White moves to the final cage | 7 |

Every resulting Black reply is checked to preserve the guarded one-line cage
and at least three interior squares. Final cages can arise by a checking queen
move; the success condition is checked after Black replies. Preventing the queen
from passing its new target supplies concrete guidance against overshrinking
here; no generic stalemate test selects or excludes a move in this experiment.

### Example of construction and handover

White Kd6/Qe7 against Ka8, White to move:

**1. Qd7 Kb8 2. Kc6 Ka8 3. Qb7#**

Qd7 stops at the new target and remains guarded by Kd6. Kc6 reaches the target
band a6/b6/c6. Qb7 is mate. Qc7 on move one would instead stalemate, so merely
retaining the old final queen target is insufficient.

## Scope still open

This is a conditional route from a one-line cage of sufficient size. It does
not establish that connection, cage building and reduction always deliver one.
Earlier rules must avoid producing an already too-small cage, or handle it
explicitly. The consequences for R1's minimum choice and the R3--R2 manoeuvre
must be checked before combining phases. Do not simply impose a size floor
and assume that restoration, move availability and termination survive.

The complete method's omission of phase zero remains unverified. The existing
global-filter experiments remain baselines while concrete stalemate guidance
is developed. No existing runtime controller or method instructions changed.

## Reproduction

The exact checker and its inputs were committed before recording the
[raw result](evidence/kqk-quarter-final-cage-results.json):

- Code/checker commit: `e48dde491e0374364a3197b8b090fc9af532d40c`.
- Checker SHA-256, UTF-8 normalized to LF:
  `d80ba956ad1879501f9689985abe2333a8d133c2cb328b81950dedce97624c32`.
- Chess legality and replies: python-chess `1.11.2`.

Run `python tools/checks/kqk_quarter_final_cage_check.py` from the retained
snapshot. The default result goes under ignored `target/`; `--output` selects
another location. It verifies itself, its imported local helper, both source
instruction documents and the original rook controller against the retained
commit, recording their LF hashes. This Python model has no measured Rust binary
or runtime source identity. It reuses the quarter-board experiment's pure chess
and geometry helpers and universal termination solver, not another controller.

Four focused tests check the overshrink counterexample, king repositioning, the
R4-priority distinction and the complete construction/band/mate example. The
full Python suite has 55 passing tests; documentation gates pass. Production
Rust sources are unchanged, so no new Rust build or validation is claimed.
