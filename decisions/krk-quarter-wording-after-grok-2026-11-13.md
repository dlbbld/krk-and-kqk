# KRK quarter-board: wording changes after Grok's review — 2026-11-13

Daniel decided these points on 2026-11-13, in reply to the wording points of
Grok's independent review of 2026-11-12 (candidate `bed7fb2`, review recorded
in commit `c3b99d5`). No move of any method changes. The controller's moves
are untouched; its labels for 5.R2/5.F2 follow the last decision below. Each
fact was checked on the controller's complete KRK quarter-board graph
(`krk_daniel --quarter graph`, runtime source identity `f6a62cf03f7761a9`),
in which every legal position is a start. The graph after the label change
(identity `acfe184fda388108`) is the same graph apart from 16 edge labels.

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
that separate them are the mating moves of phase five (8 in rank play, 8 in
file play) and the first move of 2.1's mating task (32). Every move of 2.2–2.4, of phases three and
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
say that the rook stays with our king, instead of "away from the edge". The
move wording stands; the continuation "play 5.R1" / "play 5.F1" shown here
was replaced the same day by the two-move manoeuvre in the last section.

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
Black Ka1). That is why the graph had eight 5.R1 moves for four mate
positions, and likewise for 5.F1. Since the last section the four mates after
the wait are labelled 5.R2(2) and 5.F2(2).

## The plan of play is informal (all six methods)

Daniel asked for one easy sentence at the start of every Plan of play, so
that a reader does not take the plan, or the note in it, for a playing
instruction:

> This plan is an informal overview; the playing instructions follow under
> How to play.

## Finishing squares from the quarter cage's corner; 5.R2/5.F2 in two moves

Finding (Grok's point 7): "These stay fixed while building the target cage"
could be read as phase four only, yet 5.R1/5.F1 named the target corner
after the wait, where no quarter cage exists. Daniel's analysis went further:

- The opening paragraph of Finishing squares ("Once king and rook are
  connected …, determine …") was an instruction among the definitions.
- A target fixed once is a remembered value, not the defined word; a
  definition must be read in the position where it is used.
- "Target corner" duplicated the quarter cage's corner, which the quarter
  cage definition already provides. "The confined rank or file" was not
  defined.
- "Our rook and king are on their final targets" used an undefined plural.

New wording, also in the shared glossary:

> **Final rook target.** For a one-line quarter cage, the square of the
> quarter cage a knight's move from the quarter cage's corner.
>
> **Final king target.** For a one-line quarter cage, the square outside the
> quarter cage a knight's move from the quarter cage's corner.
>
> **Target cage.** A one-line quarter cage with our rook on the final rook
> target and our king on the final king target.
>
> Note: In the target cage, only two squares of the quarter cage are not on
> the rook's rank or file: the quarter cage's corner and one square next to
> it. Black's king is confined to these two squares.

> **5.R1 Mate.** * If the black king is in the quarter cage's corner, move
> the rook along its file onto the black king's edge rank. That is mate.
>
> **5.R2 Wait and mate.** Perform this two-move manoeuvre:
>
> 1. Move the rook one square along its file to the square guarded by our
>    king. *
> 2. After Black's reply, move the rook along its file onto the black king's
>    edge rank. That is mate. *

5.F1 and 5.F2 are the same with rank and file exchanged. The word Target
corner is removed. Nothing is fixed or remembered: every rule reads the
definitions in the current position, and the second move of 5.R2/5.F2 names
no corner and no cage. Daniel rejected a note saying that the targets stay
the same during phase four: a note is not an instruction, so a player
relying on it would not be following the method.

Considered and not adopted: a fixing step before phase four's entry
condition (no phase has a step before its entry condition, and it keeps a
remembered value beside the definition); "in a corner" for 5.R1/5.F1 with
the old continuation; "king and rook connected" as a condition of the
definitions (not needed: the definitions are well-formed for every one-line
quarter cage).

Checked on the complete graph:

| Fact | Result |
| --- | --- |
| Quarter cages in one position | never two: none in 88,856 positions, one in 87,816 |
| Knight-move squares from the corner inside a one-rank quarter cage | exactly one, on the rook's rank, in 5,588 positions |
| The same for a one-file quarter cage | exactly one, on the rook's file, in 5,588 positions |
| The same for a larger valid quarter cage | two, in 76,400 positions |
| Phase four: a one-line quarter cage exists | all 896 positions |
| Entry of phase five: a one-line quarter cage exists | all 16 positions |
| Phase four's entry checked after 3.1 or 3.2: a one-line quarter cage exists | all 808 continuations |
| The target cage under the new definition | the same 16 positions as before |
| Targets from one turn to the next in phases four and five | the same squares in all 1,264 continuations |
| 5.R1/5.F1 direct: Black is in the quarter cage's corner | all 8 positions |
| After the wait: Black's replies | exactly one, into the corner, in all 8 positions |
| Second move of 5.R2/5.F2 | one move, mate, in all 8 positions |

At the start of the method, phase four's entry is checked only after phase
three was skipped, so a one-line quarter cage exists by the text itself.

| Position (White to move) | Rule | Move |
| --- | --- | --- |
| Rank play: White Kb3, Rc2 v Black Ka1 | 5.R1 | Rc1 mate |
| Rank play: White Kb3, Rc2 v Black Kb1 | 5.R2, step 1 | Rc3, only reply Ka1 |
| Rank play: White Kb3, Rc3 v Black Ka1 | 5.R2, step 2 | Rc1 mate |
| File play: White Kc2, Rb3 v Black Ka1 | 5.F1 | Ra3 mate |
| File play: White Kc2, Rb3 v Black Ka2 | 5.F2, step 1 | Rc3, only reply Ka1 |
| File play: White Kc2, Rc3 v Black Ka1 | 5.F2, step 2 | Ra3 mate |

Controller: no move changes. It already remembered the pending move after the
wait. That move is now labelled `5.R2(2) Mate` / `5.F2(2) Mate` instead of
`5.R1 Mate` / `5.F1 Mate`, and 5.R2/5.F2 are titled `Wait and mate`. The
document model in `tools/checks/krk_quarter_instruction_model.py` was
rewritten for phases four and five from the new text: it reads the final
targets and the target cage from the current position and remembers only the
second step of 5.R2/5.F2. It pairs with the controller in all 176,672 states
with no discrepancy and no gap. The three example games that end with the
wait carry the new step tag.

## Not changed

Grok's remaining points (3.4 "orthogonally", 4.R2/4.F2 "towards the black
king", 1.2 with a cage already present) are undecided. (3.4 was settled on
2026-11-14; see the last section.) Daniel set aside for
later: "Always determine them from the current position" at the end of the
King shrink targets definition (and of the queen shrink targets in the KQK
quarter-board) is an instruction inside a definition. For the KRK
quarter-board this was settled on 2026-11-14 (last section); the KQK
quarter-board sentence stands. The method's
Explanations still say "Remember both final targets". The paper's generated
appendices are not regenerated.

## Illustrated companion rebuilt — 2026-11-14

Daniel asked for the KRK quarter-board illustrated companion to be rebuilt.
No move of the six existing games changes. Their captions follow the new
wording: 3.3 moves "to a square that guards the rook", the final king target
is no longer "fixed", and 5.R2/5.F2 are captioned as the two moves of one
manoeuvre, with no "target corner". The rule titles and the rule map come from
the current instructions ("Wait and mate", 5.R2(2), 5.F2(2)).

Since the mate after the wait is 5.R2(2)/5.F2(2), neither main game shows
5.R1 or 5.F1. Two one-move entry cases show them with a diagram each:

| Start (White to move) | Rule | Move |
| --- | --- | --- |
| White Kb3, Rc2 v Black Ka1 | 5.R1 | Rc1 mate |
| White Kc2, Rb3 v Black Ka1 | 5.F1 | Ra3 mate |

The companion now has two main games and six entry cases, 42 illustrated
decisions on 14 PDF pages, and its rule map lists all 29 rules and steps.
All eight games are pinned to commit `338dfa1` (runtime source identity
`acfe184fda388108`). Run on these eight games alone, the illustrated-guide
check passes: 55 White choices and their rule labels match the controller, the
29 rules and steps are covered, and a false rule label is rejected. The whole
check does not pass yet: the KRK half-board and Knight Push games are still
pinned to commit `e06a5f0`, whose sources differ from the current ones.

## When to determine the targets — 2026-11-14

Daniel's wording, agreed on 2026-11-14. No move changes; the controller and
the document model are untouched.

| Place | Before | Now |
| --- | --- | --- |
| King shrink targets definition | ends "Always determine them from the current position." | sentence removed |
| Phase three, before 3.1 | - | "Note: The king shrink targets change with every rook move and stay the same otherwise if defined." |
| 3.2 | "If our king can move to a king shrink target, perform this two-move manoeuvre:" | "Determine the king shrink targets from the rook's current square. If our king can move to one of them, perform this two-move manoeuvre:" |
| Phase four, before "Enter if" | - | "Determine the final rook target and the final king target; together they define the target cage. Use them wherever this phase names them." and "Note: They do not change while the one-line quarter cage keeps its corner." |

The instruction stands in a rule or a phase opening; a note states a fact
only. The 3.2 sentence follows the KRK half-board's 2.R6, but names the rook:
the king shrink targets are defined from the rook and the cage's corner, not
from Black's king. Phase three cannot use an opening instruction, because the
targets change during the phase and "continue with 3.1" does not re-read an
opening.

Both notes were checked on the controller graph of runtime source identity
`acfe184fda388108` (176,672 states), with the definitions computed from the
position alone:

| Moves | Count | Result |
| --- | --- | --- |
| 3.1 rook moves | 32,080 | same corner, different king shrink targets |
| 3.3 and 3.4 king moves, with every Black reply | 18,240 | same king shrink targets |
| 3.2 king step | 5,280 | no quarter cage until the rook step, so no targets exist in between |
| 3.2(2) rook step | 6,632 | a valid quarter cage and new targets |
| Phase-four moves, with every Black reply | 1,264 | same corner, same rank or file cage, same final targets |

"If defined" (Daniel, same day) covers the moment between the two moves of
3.2, when there is no quarter cage and so no king shrink targets.

The 3.2 sentence is an approved preparatory step before the "If";
`tools/checks/rule_form_check.py` lists it with the half-board's.

Not changed: "Remember both final targets" in the Explanations, and the same
sentence in the KQK quarter-board's queen shrink targets definition.

## Mating task opening — 2026-11-14

Daniel: "Keep our king where it is." is removed from the mating task. Every
step of A and B moves the rook, so the sentence states a fact and gives no
instruction; no note replaces it. No move changes.

## 1.1 and 2.1 without "one square between the kings" — 2026-11-14

Daniel: 1.1 and 2.1 now read "If Black's king is in a corner and our king is
in opposition along either bordering edge, perform the mating task." The
removed words repeated the method's Opposition definition ("The kings share a
rank or file with one square between them"). No move changes.

## 3.4 without "orthogonally" — 2026-11-14

Daniel: 3.4 now reads "Move our king to another square that guards the rook".
Whenever 3.4 moves, our king stands diagonally next to the rook, so the only
king moves that guard the rook are the two orthogonal steps. Checked on the
controller graph of runtime source identity `acfe184fda388108`: in all 1,600
states where 3.4 moves, the king is diagonal to the rook and the legal king
moves to a square guarding the rook are exactly the controller's two moves.
The document model reads 3.4 without a direction and still pairs with the
controller. No move changes.

## Mating task in manoeuvre form — 2026-11-14

Daniel's changes to the mating task, all wording only:

- Step 1 of A and B says "two files away from the kings' edge file" and "two
  ranks away from the kings' edge rank". "Inward" is no longer used by the
  instructions; its definition is removed, and three Explanations sentences
  are reworded so that they do not use the word.
- "Complete the task instead of resuming another rule or phase." is removed.
  On the controller graph (runtime source identity `acfe184fda388108`) all
  432 mating tasks end in mate inside the task: 336 with one move and 96 with
  three (64 from 1.1, 32 from 2.1). Each step offers one White move, Black has
  one reply after each of the first two moves, and no task state leads to
  another rule.
- "The rook may be anywhere." is removed; it states a fact.
- A and B are written as three-move manoeuvres, with "After Black's reply" in
  steps 2 and 3, in the form of 3.2 and 5.R2/5.F2. The sentence "Wait for
  Black's reply after each of the first two moves" is gone, and the note says
  "three-move manoeuvre".
- Each of the task's eight numbered steps ends with the (*) mark: every step
  allows exactly one move (432 tasks checked above).

Also on 2026-11-14: "Remember both final targets." is removed from the
Explanations; the phase-four opening now carries that instruction.

## KQK quarter-board: queen shrink targets — 2026-11-14

Daniel: treat them like the king shrink targets. The definition drops "Always
determine them from the current position". 3.3 opens with "Determine the
queen shrink targets from the queen's current square." Phase three opens with
"Note: The queen shrink targets change with every queen move and stay the same
otherwise if defined."

Checked on the KQK quarter-board controller graph (runtime source identity
`acfe184fda388108`), targets computed from the position alone:

| Moves, with every Black reply | Count | Result |
| --- | --- | --- |
| 3.1 and 3.2 queen moves | 74,896 | different targets |
| 3.4 and 3.5 king moves | 127,688 | same targets |
| 3.3 king step | 3,200 | no quarter cage until the queen step, so no targets |
| 3.3(2) queen step | 1,472 | a valid quarter cage and new targets |

There are always two targets in phase three. No move changes.

## Second move of 3.2 worded from the board — 2026-11-14

Daniel: step 2 of 3.2 now reads "After Black's reply, if our king is on the
rook's rank, move the rook one square along its file towards Black's king's
rank. Otherwise move the rook one square along its rank towards Black's
king's file." It replaces "identify the corner on Black's side of both the
rook's rank and file. Move the rook to a square guarded by our king that
restores the valid quarter cage at that corner" (approved 2026-10-26).

After the king step our king stands on a king shrink target, next to the rook
on its rank or its file. On the controller graph (runtime source identity
`acfe184fda388108`) the step is played in 1,392 states: 696 with the king on
the rook's rank and 696 on its file. In all of them the new wording names the
controller's move, the step is one square, and it gives no check. The
destination is next to our king, so "guarded" need not be said. The document
model reads the new sentence and the continuation check requires it. No move
changes.

## 1.2 "so that there is a valid quarter cage" — 2026-11-14

Grok read 1.2's "building a valid quarter cage" as "a valid quarter cage
exists after the move". That is the reading the method plays: on the
controller graph, a valid quarter cage already exists before the move in
40,208 of the 60,456 states where 1.2 moves (the pieces are not yet
connected), and 1.3 moves only when no guarded rook move leaves a valid
quarter cage (21,408 states). Daniel: 1.2 now reads "If the rook can move to
a square guarded by our king so that there is a valid quarter cage, do so".
No move changes.

## Phase four: one shrink rule — 2026-11-14

Grok's point on 4.R2/4.F2 ("towards the black king" repeats "before the final
rook target") was checked on the controller graph: in the 784 states where
4.R2/4.F2 was read, either phrase alone gives the same move, while dropping
both changes it in 176 states (the rook can then move away from its target and
shuttle).

Daniel then replaced both rook rules by one, worded like 3.1:

> **4.R1 Reach the final rook target.** * If the rook is not on the **final
> rook target** and can move to a square guarded by our king which creates a
> smaller valid quarter cage with the same corner, play the move creating the
> smallest such valid quarter cage - Then after any Black move, continue with
> 4.R1.

4.F1 is the same sentence continuing with 4.F1. The king rules move up: Build
the target cage is 4.R2/4.F2, the temporary backward step 4.R3/4.F3 and
Approach 4.R4/4.F4.

Checked in all 848 phase-four states: where the former 4.R1/4.F1 moved (48)
and where 4.R2/4.F2 moved (272) the new rule names the same single move; in
the other 528 it offers none. With the rook on its target (64 states) no
smaller valid quarter cage exists, so the opening condition is not needed for
the move; Daniel keeps it. The controller keeps its variants FR1 and FR2 and
labels both 4.R1 (likewise FF1, FF2); the document model reads the new
sentence. No move changes.
