# Knight Follow: waiting in the complete game - 2026-11-19

Daniel requested removing all short entry examples from the illustrated
companion and including the essential king waiting move in its main game.
One inversion in that game is sufficient. The annotated source PGNs for the
removed illustrations remain available to the checking tools.

## Accepted phase-two presentation issue

From White Kb6/Qd7 against Ka8, a target cage already exists. As a fresh
start, phase one is skipped, but phase two's entry condition holds. Qb7#
is the smallest safe valid cage with the same corner, and 2.1 explicitly
says to finish if the move mates. The written rule and the implementation
therefore agree. It is an intentional possibility of the existing rule,
although identifying the mate as a cage shrink is awkward for teaching.

Daniel would prefer phase-four framing, but accepts the current instruction
as it stands. No exclusion of a target cage from phase two is adopted, no
general immediate-mate override is added, and no independent review is
restarted for this case. This scoped acceptance does not dismiss future
failures or substantive instruction ambiguities without checking them.

The new main game reaches the same Kb6/Qd7/Ka8 placement through phase four.
Its remembered continuation selects 4.2 and Qb7#. It is not relabelled as a
phase-two move: the method's phase history genuinely differs from a fresh
start. The focused checker verifies both interpretations.

## Replacement game

The [thirteen-move game](../docs/methods/examples/kqk-knight-follow-illustrated-complete.pgn)
starts with White Kc2/Qb2 against Black Ke3:

```text
1. Qa2 Kd4 2. Qa3 Kc4 3. Qb3+ Kd4 4. Kd2 Kc5
5. Qa4 Kb6 6. Qc4 Ka7 7. Qc6 Kb8 8. Qd7 Ka8
9. Kc3 Kb8 10. Kb4 Ka8 11. Kb5 Kb8 12. Kb6 Ka8 13. Qb7#
```

- No initial queen move builds a valid cage. Qa2 reaches the king-free
  a-file; Qa3 builds a 48-square cage and Qb3+ shrinks it to 42 squares.
- Move 4 uses **3.6 King waiting move**. The queen cannot move to knight
  distance while preserving a valid cage with the same corner. Kd2 stays
  outside; Black's reply allows the queen to follow again.
- Moves 5 and 8 follow. Move 6 inverts from the a-file and move 7 restores
  knight distance. Qd7 creates the target cage.
- The king follows d2-c3-b4-b5-b6: two diagonal steps, then two straight
  steps. Move 13 is the prescribed phase-four mate.

The companion now contains the overview, this complete walkthrough, and the
32-move longest-defence PGN. There are no short entry cases or rule maps.
The existing softer red markers remain during the final approach and are
omitted at mate. No playing instruction or production source changed.

## Verification and identity

Game, renderer and focused checker: commit
`a79eb9acefdcc48540c71647daaa0be05a1648e6`.
The PGN pins the unchanged runtime source at
`546742476aa26ed6f280560c90d470bd24c6d8db`, identity `f22ca3c8c77ccf8d`.

The [feature result](evidence/knight-follow-waiting-demonstration-2026-11-19/features.json)
checks the initial construction problem, cage sizes, waiting move, inversion,
restoration, final king route and the phase-two/phase-four distinction.
Every White choice matches the written-rule model and current stateful
controller. The [collection result](evidence/knight-follow-waiting-demonstration-2026-11-19/all-games.json)
passes 57 retained games and 522 White choices, including legal mates,
draw-history checks and rejection of a deliberately wrong rule label.
Controller execution used Ubuntu/WSL. These focused checks are not another
independent review or a new full-domain measurement.

All six companion pages were rendered and inspected. The longest PGN still
round-trips from both the Markdown and PDF copy text. The
[manifest](evidence/knight-follow-waiting-demonstration-2026-11-19/manifest.json)
retains checker identities and result hashes.

## Update, 2026-11-23

Knight Follow's support mating square changed on 2026-11-23; see the
[adoption record](kqk-knight-follow-support-square-2026-11-23.md). The main
game's king now walks d2-c3-c4-c5-c6 and reaches Kc6/Qd7 against Ka8 before
13.Qb7#. The one-move fresh-start case starts from that same placement,
Kc6/Qd7 against Ka8, where 2.1 again plays Qb7#. The text and evidence above
describe the games as they were on the date of this record.

## Update, 2026-11-24

Knight Follow's 3.4 Restore knight distance and 3.5 Follow were merged into
3.4 Follow; see the
[adoption record](kqk-knight-follow-follow-merge-2026-11-24.md). The king
waiting move named above as 3.6 is now 3.5. The moves are unchanged.
