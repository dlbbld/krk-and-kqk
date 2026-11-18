# Half-board phase-zero presentation - 2026-11-18

Daniel requested replacing the compressed short-entry presentation with a
dedicated Phase zero examples section, before the ordinary complete games.
Rule 0.1 comes first, with the kings sharing a file; 0.2 follows with the
exact transposed position and moves. Each example has three diagrams and
plain step headings, ending with the mating position. The move notation is
shown once beneath its step title, without repeated parenthesized rule codes.

The first example remains White Ka3/Rb6 against Ka1:
`1.Rc6 Kb1 2.Rc7 Ka1 3.Rc1#`.
The [transposed example](../docs/methods/examples/krk-half-illustrated-phase-zero-file.pgn)
is White Kc1/Rf2 against Ka1:
`1.Rf3 Ka2 2.Rg3 Ka1 3.Ra3#`.
The previous, different 0.2 PGN remains in the checked example collection.

## The corner example and its final mate

Daniel questioned whether the rule-1.4 example was necessary and whether its
last move matched the method. It is removed from the companion and retained
as a [checked PGN](../docs/methods/examples/krk-half-illustrated-corner.pgn).
The game originated in commit `973f60e8`, before the independent Gemini
high-level review. That review suggested additional coverage but did not
require retaining this illustration. Its GHL-1 finding clarified the selection
of file play in this game; removing the illustration adds no method change.

The final mate is valid. After `5.Kc2 Ka2`, the position is White Kc2/Rb8
against Black Ka2. The kings share rank 2 with b2 between them: opposition.
The cage has depth two in **files**, and **2.F4 Check in king opposition**
plays `6.Ra8#`. The mate-trap rule 2.F5 is not used. The PGN's final caption
now states these squares explicitly. No position in the final mating move
has Black's king on c1.

## Verification

The new PGN pins committed production source
`1bd24358624c68cd686433806d74b91cf8b492ba`, runtime identity
`f22ca3c8c77ccf8d`. The controller and playing instructions are unchanged.
An exact board-by-board diagonal transposition check passes for the two
phase-zero examples, including the final mate. The existing illustrated-game
checker replays all 56 retained main lines (507 White choices and rule labels)
through the current stateful controllers under Ubuntu/WSL and independently
checks chess legality, checkmate, repetition and the fifty-move rule. Its
false-label negative control passes. The check includes the retained corner
game and its 2.F4 mate. The [result](evidence/half-companion-phase-zero-2026-11-18/all-games.json)
is retained; the checker is unchanged from commit
`1bd24358624c68cd686433806d74b91cf8b492ba`.

The rebuilt companion has twelve pages. The two phase-zero pages were rendered
and visually checked, including their readable headings and final mates. The
existing game pages keep their diagrams and captions; their page numbers shift
after the new section. The document dependency gate and whitespace checks pass.
