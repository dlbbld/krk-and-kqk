# Follow-up on the three article methods

Reviewed commit `fc92f1b876eaf6916cc39ae3ebd47af092ed2c3e`.
Runtime source identity `ec2f249b4d53e004`, confirmed by a fresh WSL build.

Q1, Q2, N1, H1, H2 and C1 are resolved in the instructions, explanations
or companion examples, as applicable. The earlier companion findings
IC-1 through IC-4 are also addressed. The new Knight Follow one-move
entry case has the appropriate diagram-legend exception.

## Q3 · KRK quarter-board 1.2 explanation still describes cage creation

The phase-one explanation says 1.2 “creates a valid quarter cage” and
that the companion's `2.Rb4` “builds a valid quarter cage.” After
`1.Rb5+ Kc2`, a valid quarter cage already exists from b5 to h1, with
35 squares and our king on a3 outside it. `2.Rb4` connects the pieces
and leaves a valid 28-square cage from b4 to h1. The revised rule and
companion caption already describe the required result. Bring the
[phase-one explanation](../../docs/methods/krk-quarter-board-method.md#phase-one-connect-king-and-rook-1)
into line with them by saying the move connects the pieces and
leaves a valid quarter cage.

The companion checker passed in WSL for 29 games and 199 White choices,
including the false-label control. The document gates passed. The reply
does not change the Rust sources or the playing rules. This follow-up
concerns explanatory wording.
