# Queen corner finish: one king target and one mating square

2026-10-15. Daniel's refinement of the proposed KQK half-board corner finish.
This is bounded finishing research, not adoption of a complete changed method.

## Concrete target

With **White Ka1/Qd7 against Ka8**, keep the queen on d7 and take our king to
**b6**, the inward knight-distance square not on the queen's rank. Then
**Qb7#** mates whether Black stands on a8 or b8.

An example is:

```
1. Kb2 Kb8 2. Kb3 Ka8 3. Kb4 Kb8 4. Kb5 Ka8 5. Kb6 Kb8 6. Qb7#
```

Five king moves are necessary and sufficient in that position; every tied
choice in the checked rule gives the same six-White-move bound including mate.
For the corresponding file finish **Qb5 against Ka8/Ka7**, the king target is
**c7** and the mating move is again **Qb7#**. Rotate/reflect these squares at
the other corners.

## Precise approach tested

The king's target is the inward knight-distance square on neither the queen's
rank nor its file. The mating square is one file and one rank inward from the
corner. Keep the queen fixed until mate.

- If our king is already on its target, play the queen to the mating square.
- If our king can step onto its target, do so; after Black replies, play the
  queen to the mating square.
- Otherwise, among legal king moves ending outside the queen's rectangle,
  choose any destination with the smallest king distance to the target.
  After Black replies, repeat the approach instructions.

Outside excludes the queen's bordering rank and file within the rectangle.
For ordinary valid final cages this keeps the final cage intact. It can also
serve as an explicit first-step destination restriction when our king initially
stands on a wall; it does not assume such an entry already meets the usual
valid-cage definition.

These are candidate finishing instructions with their own explicit repetition
and exit, not an added general check after every rule of the half-board method.
The actual playing document and production controller remain unchanged.

## Exhaustive bounded result

For all four corners, both queen orientations and both Black squares, the
checker covers **896 ordinary final-cage states**, retaining every tied
minimum-distance king choice. Every continuation mates. The maximum is
**eight White moves from the established final cage**, including the queen
mate. The fixed mating square always gives mate when the king reaches its post.

It also checks **16 wall-entry states**, one king-wall square per orientation
and Black square. All choices ending outside the rectangle finish, maximum
**six White moves** from that entry. This supplies a concrete possible approach
for the eight wall entries found after the previous proposal's queen shift.
It does not repair a queen shift that was itself illegal or stalemating.

These bounds exclude the initial queen shift. Including it can add one White
move, giving up to nine for this fixed-target refinement where that shift is
valid. This is not a bound for an adopted whole half-board method. The
earlier startup investigation (removed on 2026-11-30, kept in release 0.8.0) still has occupied
destinations and stalemating shifts, and the need for a local entry during
ordinary play.

## Minimum king distance versus the shortest legal route

The checked approach terminates under every permitted choice, but minimizing
ordinary king distance at each step is not always a shortest legal route around
the queen and rectangle. The checker compares it with an actual breadth-first
shortest-route calculation under the same legal-move and rectangle constraints.

In **144 of the 896 ordinary states**, a permitted tied choice can add a king
move. The maximum excess is **one**. Example: **Kh8/Qd7 v Ka8**:

- One allowed route is Kg8, Kf8, Ke8, Ke7, Kd6, Kc6, Kb6, then Qb7#.
- A shorter route is Kg7, Kf6, Ke6, Kd6, Kc6, Kb6, then Qb7#.

Black alternates a8/b8 along both routes. Both always choose an available
minimum-distance step. At e8 the queen and its rectangle block all reducing
steps, so Ke7 keeps the king distance to b6 at three before progress resumes.
Do not describe this free-tie minimum-distance rule as always taking the
shortest available route. A rule using true route distance or an additional
tie preference would be a different proposal requiring its own check.

## Why the rectangle condition matters

Without that condition, a move onto the queen's line can block its attacks and
let Black escape. The following legal line chooses an available minimum king
distance at every White king move:

```
White Kd6/Qd7, Black Ka8; White to move.
1. Kc7 Ka7 2. Kc6+ Ka6 3. Kc5 Ka5 4. Kc6 Ka6
```

After Black's second and fourth moves the same pieces and side to move recur.
The king cannot step onto b6 while Black controls it. Choosing the nearest
available king step alone therefore does not prevent indefinite repetition.
The outside-rectangle restriction excludes the initial Kc7.

## Reproduction

Exact checker and unchanged runtime context commit:
**8bae36c98e663dcd46606a0f992cf89bcce8b83f**.
Context runtime identity: **97db85163ea3b397**.

Run `python tools/checks/kqk_corner_single_target_check.py`. This is a pure
Python/python-chess model of the finishing proposal, with no production
controller calls, engine choices or general stalemate filter. It checks legal
moves, complete Black replies, the fixed queen mate, universal termination and
shortest-route comparisons. The context identity pins the unchanged project
sources; it is not the identity of a newly compiled production implementation.

Normalized-LF checker SHA-256:
`c29eebf7b8bfb0355b8275bb0bc193ec8e4cc8c37d533eedef14255285ee3aa5`.
[Raw results](evidence/kqk-corner-single-target-results.json) retain the exact
commit, dependency hashes, counts and counterexamples. The checker was
committed before that measurement. No Rust build or test-suite rerun was
needed for this research-only addition. This is not the isolated instruction
review required by the publication gate.
