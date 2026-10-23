# KRK quarter-board: King opposition as its own rule

2026-10-15. Daniel's design, following the
[final-cage split](krk-quarter-final-cage-split.md). This is development work
and does not pass the publication gate.

## Change

Phase four's approach rule sometimes moved our king away from the final king
target. Daniel found this backward step awkward and made it an instruction of
its own:

- **FR3/FF3 King opposition.** If the kings share a file (rank play) or a rank
  (file play) with one square between them, move our king onto the rook's file
  or rank, guarding the rook. Then after any Black move, continue with
  FR1/FF1.
- **FR4/FF4 Approach.** The former FR3/FF3, unchanged.

Phase four now reads FR1 Shrink, FR2 Build the final cage, FR3 King opposition
and FR4 Approach. The same holds for FF.

## Why this condition

There are 400 approach moves per axis. Measured on that graph:

- The approach stepped away from the final king target in exactly 40 states,
  20 per axis. In every one, the kings share a line across the edge with one
  square between them. Example: Kc3/Rd2 v Kc1, Kd3. Kb3 is legal there, but it
  would leave the rook unguarded.
- In all 40, exactly one king move reaches the rook's file (rank play) or rank
  (file play) while guarding the rook, and it is the move the approach played.
- In another 40 states the kings share the edge line instead. Example:
  Ka1/Rb2 v Kc1, Ka2. The step there is not backward, and the king lands on
  the rook's rank, not its file. Daniel chose to leave these positions to the
  approach rule. Covering them too would need "onto the rook's rank or file".

Daniel's first wording was "the square at knight distance from the black king,
guarded by our rook". It also picks the same square in all 80 opposition
states. The adopted wording avoids a knight condition. It also uses "guarding
the rook" in the sense the document defines, a square next to our king.

## Result

No move changed. The checker maps "FR3 King opposition" and "FR4 Approach"
back to the former "FR3 Approach". The result equals exactly the quarter-board
graph recorded after the final-cage split, `5e5035c1…918689ea4`. The other
three methods' graphs are byte-identical. The bounds are unchanged:
175,168 of 175,168 starts mate, with a maximum of 36 White moves.

The continuation checker passes for all four methods. No FR3/FF3 or FR4/FF4
move leaves the final cage; all 16 FR2/FF2 moves do. The 67 Rust tests
include the new examples Kc3/Rd2 v Kc1 and Kc3/Rb2 v Kc1 for FR3, and
Ka1/Rb2 v Kc1 for FR4, each at all eight board symmetries. All 60 Python
tests and the document gate pass.

## Reproduction

- Source and checker: commit `168dd78`. Runtime source identity
  `5bf96762309afaca`; it was `f5accd12f6d7093e` before.
- Executed natively on macOS: `krk_daniel` SHA-256 `b703cfa3…8f225227`,
  `kqk_daniel` SHA-256 `69aa9f09…55ec95d5`. The new quarter-board graph
  payload is `226dde75…5be03eb983f`.

```
cargo build --release --bins
python3 tools/checks/krk_quarter_king_opposition_check.py --output decisions/evidence/krk-quarter-king-opposition-results.json
python3 tools/checks/explicit_continuations_check.py --output decisions/evidence/krk-quarter-king-opposition-continuations.json
```

Checker SHA-256 values, UTF-8 with LF line endings:

- `krk_quarter_king_opposition_check.py`: `fff840372f3085636ec29a301834e828efdb711e447647ae739302efd4b391d0`
- `explicit_continuations_check.py`: `8d071f71adea4976cad6bb42f95aad48daffe31437927c8c5b724b2f593c35a4`

The results are in
[the equivalence result](evidence/krk-quarter-king-opposition-results.json)
and [the continuation result](evidence/krk-quarter-king-opposition-continuations.json).
`krk_quarter_final_cage_split_check.py` describes the build at `a98d7c9`. It
reports a failure on later builds, because their labels differ.

## Wording correction: FR1/FF1 do not cross Black's line

Codex's review of `f07f3bf` (finding Q1) showed a gap in FR1/FF1. They said
"move along its rank towards the black king", but the controller also keeps
the rook on its side of Black's file (rank for FF1). Read as a direction, the
text allows Kc3/Rb2 v Kc1, Rd2. That move makes the cage smaller, but it
crosses Black's c-file and switches the target corner from h1 to a1. The
controller plays FR3 Kb3 there. The two readings differ in 12 states per axis,
all now handled by King opposition. The gap predates the split; the new
explanation example made it visible.

The fix is in the text only. FR1 and FF1 now say "without crossing Black's
file" and "without crossing Black's rank", the same phrase phase three's R1
uses. The explanation now states that with the rook on b2 the corner is h1
and Rd2 is not allowed. `tools/checks/krk_quarter_fr1_reading_check.py`
computes FR1/FF1 from the text in both readings, for all 896 phase-four states:

- the non-crossing reading agrees with the controller everywhere;
- the directional reading disagrees in exactly the 24 recorded states, which
  serves as the negative control.

Commit `830e0b5`; runtime source `5bf96762309afaca`, unchanged. Checker
SHA-256 (LF) `e47ba6fc510f03a91d348b84ae2c22bb5a61c7f2b7dbdb6dd95ffac36b7bddbf`.
The result is in [the reading result](evidence/krk-quarter-fr1-reading-results.json).
