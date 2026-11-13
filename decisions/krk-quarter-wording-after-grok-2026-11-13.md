# KRK quarter-board: wording changes after Grok's review — 2026-11-13

Daniel decided these points on 2026-11-13, in reply to the wording points of
Grok's independent review of 2026-11-12 (candidate `bed7fb2`, review recorded
in commit `c3b99d5`). No move of any method changes; the controller
is untouched. Each fact below was checked on the controller's complete
KRK quarter-board graph (`krk_daniel --quarter graph`, runtime source
identity `f6a62cf03f7761a9`), in which every legal position is a start.

## 2.4 by rank and file

Finding: "one square perpendicular to the rank or file it shares with our
king" allows two rook moves without saying so, and "perpendicular" is not a
defined word. New wording:

> **2.4 Step the rook off the shared line.** If the rook is on our king's
> rank, move it one square along its file, in either direction. Otherwise the
> rook is on our king's file: move it one square along its rank, in either
> direction - Then after Black's move, if there is a valid quarter cage,
> proceed to phase three. Otherwise, continue with 2.1.

Checked: 2.4 is played in 592 positions. In all of them the rook is next to
our king on the king's rank (296) or on the king's file (296), never
diagonally. Two moves exist in 360 positions and one, with the rook on a
board edge, in 232. The controller selects exactly these moves.

| Position (White to move) | Rook stands | 2.4 moves |
| --- | --- | --- |
| White Kb2, Ra2 v Black Kd2 | on our king's rank | Ra1 or Ra3 |
| White Kb2, Rb1 v Black Kb4 | on our king's file | Ra1 or Rc1 |
| White Ka2, Ra1 v Black Ka4 | on our king's file, on the edge | Rb1 |

2.4 is the last rule of phase two and now starts with "If". Daniel allowed
this as an exception to the rule-form template: the template is there to
avoid an unnecessary "If", and this one is necessary. The exception is
recorded in [instruction-structure.md](../instruction-structure.md) and in
`tools/checks/rule_form_check.py`.

## Target cage: the pieces only

Finding: the definition could be read with or without "Black's king is
confined to two neighbouring edge squares" as part of the test for phase
five. New wording, also in the shared glossary:

> **Target cage.** Our rook and king are on their final targets.
>
> Note: In the target cage, Black's king is on the target corner or on the
> square next to it on the confined rank or file, and can move only between
> these two squares.

Checked: rook and king are on their final targets in 16 positions. In all of
them Black's king is on one of the two squares and the rule played is from
phase five; no phase-four position has both pieces on their targets. The
fact is kept as a note because it is what makes 5.R1/5.F1 and 5.R2/5.F2
cover every case.

## A rule whose condition holds has a move (all six methods)

Finding, raised by more than one independent review: what does the player do
when a rule's condition holds and its move cannot be played? The Note in
"How to play" now starts:

> **Note:** The instructions are designed so that a rule whose condition holds
> always has a move to play, …

Knight Push's shorter Note has it as a sentence of its own. Checked by the
skipped-condition live check on each method's complete graph: no rule's
written condition holds while a later rule is played.

| Method | White decisions examined | Conditions passed over |
| --- | --- | --- |
| KRK half-board | 254,024 | 0 |
| KRK quarter-board | 175,152 | 0 |
| KQK half-board | 219,068 | 0 |
| KQK quarter-board | 159,760 | 0 |
| KQK Knight Follow | 175,412 | 0 |
| KQK Knight Push | 297,176 | 0 |

## Plan of play and 3.3

Finding: 3.3's "keeping the rook guarded" could mean guarded before and
after the king's step, or after it only. Daniel's second look: the phrase
mixes an instruction with a fact, 3.4 does not use it, and the fact behind
it belongs in the plan. The plan of play gains its first step and a note:

> 1. Connect our king and rook.
> 2. Build a valid quarter cage.
> 3. Shrink it to one line.
> 4. Build the target cage and mate.
>
> Note: Once our king and rook are connected, they stay connected, except
> during the mating task and on the mating move.

3.3 now uses the words of 3.4:

> **3.3 Move aside.** * If our king is at king distance one from a king
> shrink target but cannot step onto it because Black attacks it, move our
> king one step to a square that guards the rook, staying at king distance
> one from that same king shrink target - Then after any Black move,
> continue with 3.1.

Checked: from a position with king and rook connected, the only White moves
that separate them are the mating moves 5.R1 and 5.F1 (8 each) and the first
move of 2.1's mating task (32). Every move of 2.2–2.4, of phases three and
four, and the 5.R2/5.F2 wait leaves them connected. In all 480 positions
where 3.3 applies the rook is guarded before the move, so the two readings
never differed.

| What separates a connected king and rook | Example (White to move) | Move |
| --- | --- | --- |
| 5.R1 mate, rank play | White Kb3, Rc2 v Black Ka1 | Rc1 mate |
| 5.F1 mate, file play | White Kc2, Rb3 v Black Ka1 | Ra3 mate |
| 2.1 mating task, first move | White Kc1, Rd1 v Black Ka1 | Rd3 |

## 5.R2 and 5.F2 keep the rook with our king

Daniel's proposal, following from the plan's note: the waiting move should
say that the rook stays with our king, instead of "away from the edge".

> **5.R2 Wait for the corner.** * Move the rook one square along its file
> to the square guarded by our king - Then after any Black move, play 5.R1.
>
> **5.F2 Wait for the corner.** * Move the rook one square along its rank
> to the square guarded by our king - Then after any Black move, play 5.F1.

Checked in all eight wait positions (four in rank play, four in file play):
one step along the line gives the rook two squares, exactly one of them is
guarded by our king, and it is the square played before. Rank play, corner
a1: White Kb3, Rc2 v Black Kb1; the squares are c1 and c3, our king guards
c3, the move is Rc3. "One square" is needed: c4 is guarded as well.

Each mate position of phase five is reached by two moves, directly and after
the wait (rank play, corner a1: Rc2-c1 and Rc3-c1, both with White Kb3 v
Black Ka1). That is why the graph has eight 5.R1 moves for four mate
positions, and likewise for 5.F1.

## The plan of play is informal (all six methods)

Daniel asked for one easy sentence at the start of every Plan of play, so
that a reader does not take the plan, or the note in it, for a playing
instruction:

> This plan is an informal overview; the playing instructions follow under
> How to play.

## Not changed

Grok's remaining points (3.4 "orthogonally", 4.R2/4.F2 "towards the black
king", the finishing targets in phase five, 1.2 with a cage already present)
are undecided. The illustrated companion and its annotated games still
paraphrase 3.3 with "keeping the rook guarded", and the paper's generated
appendices are not regenerated.
