# KRK half-board wording changes — 2026-11-14

Daniel's changes of 2026-11-14. No move changes; the controller's move
selection is untouched, only its rule labels follow the new numbering.

## Phase zero as two manoeuvres

Before, one rule 0.1 said "Keep our king where it is. Perform the three steps
of the case that holds on entering this phase", with a rank case and a file
case inside it. Now:

> - **0.1 Stalemate trap - sharing a rank.** If the kings share a rank, perform
>   this three-move manoeuvre:
>
>   1. Move the rook along its file one square further from the kings' rank. *
>   2. After Black's reply, move the rook along its rank to any square where
>      Black's king does not attack it.
>   3. After Black's reply, move the rook along its rank onto Black's file:
>      mate. *
> - **0.2 Stalemate trap - sharing a file.** Perform this three-move manoeuvre:
>   (the same with rank and file exchanged)

Reasons: "Keep our king where it is" is not an instruction, since every step
moves the rook; the case no longer has to be remembered from the entry, since
the rule number carries it; and the phase now uses the two ordinary rule
forms, a condition with "If" and a final rule without one. 0.2 needs no
condition: the entry condition requires one of the two cases, and kings in
opposition cannot share both a rank and a file.

The moves are labelled 0.1(1)-0.1(3) and 0.2(1)-0.2(3). Claude's choice, not
dictated by Daniel: the steps take the manoeuvre form ("After Black's reply,
..." with the (*) at the end), as in the quarter-board manoeuvres and in
Daniel's wording for 2.R5/2.F5 below.

## 2.R5/2.F5: check, then a two-move manoeuvre

Before, the rule said "perform these steps" with three numbered steps. Now the
check is the rule's own move and only the refusal finish is numbered:

> - **2.R5 Check with mate trap.** * If (conditions unchanged), move the rook
>   along its file onto Black's rank to check - Then after Black's reply, if
>   Black is on the opposite side of the rook's rank from our king, continue
>   with 2.R1 in the same direction. Otherwise continue with this two-move
>   manoeuvre:
>
>   1. Move the rook along its rank to the edge file farthest from Black's
>      file. If it is already on that file, move it one square inward instead. *
>   2. After Black's reply, move the rook along its rank onto Black's file:
>      mate. *

Labels: 2.R5 for the check, 2.R5(1) and 2.R5(2) for the manoeuvre (formerly
2.R5(1)-2.R5(3)). "Keep our king fixed" was removed from the former step 2.

## Opposition

"In rank play the kings share a file; in file play they share a rank" is
removed from the words, here and in the KQK half-board. On the controller
graph, whenever 2.R4 is read in rank play the kings are in opposition only on
a shared file (1,004 states) and not at all when a later rule moves (26,400);
file play mirrors it. The KQK half-board shows the same (984 states with
opposition, all on a shared file).

## Rules in detail

The section gains subsections for 2.R5 and 2.F5 with one generated example
each, and names 0.1 and 0.2 separately. Its examples are generated from the
current program and compared with the document by a test, so the note "pending
a refresh" is removed.
