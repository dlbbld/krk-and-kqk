# Manoeuvre step names and the 4.R4/4.F4 wording

Daniel approved these changes on 2026-11-17, after Grok's high-level review
of KRK quarter-board of 2026-11-16, and requested their implementation on
`codex/post-0.7.0`. The review found the 4.R4/4.F4 wording, the label "Quick",
three companion captions, one diagram and two coverage gaps; on all 175,168
legal starts its moves and lengths agreed with the author's graph.

No permitted move changed. The exported graphs of KRK quarter-board and KRK
half-board have the same nodes, moves and replies as before; only labels
differ.

## Adopted scope

**Headings.** In "How to follow the instructions", KRK quarter-board and KRK
half-board now say: "Each rule and each manoeuvre step begins with a bold
heading that describes its purpose. The headings add no instruction." Every
numbered manoeuvre step begins with a bold name. This replaces the rule of
2026-11-16 that only a rule's number and name are bold. KQK Knight Follow has
no manoeuvre and keeps its sentence.

**Step names.**

| Method | Manoeuvre | Step 1 | Step 2 | Step 3 |
| --- | --- | --- | --- | --- |
| KRK quarter-board | Corner mating task A, kings sharing a file | Prepare corner push | Corner push | Rank mate |
| KRK quarter-board | Corner mating task B, kings sharing a rank | Prepare corner push | Corner push | File mate |
| KRK quarter-board | 3.2 | King step | Restore the quarter cage | |
| KRK quarter-board | 5.R2, 5.F2 | Wait | Mate | |
| KRK half-board | 0.1, kings sharing a file | Prepare corner push | Corner push | Rank mate |
| KRK half-board | 0.2, kings sharing a rank | Prepare corner push | Corner push | File mate |
| KRK half-board | 2.R5, 2.F5, after the check | Refusal wait | Refusal mate | |

Daniel named the three steps of the corner manoeuvre. A **rank mate** is the
rook's move onto Black's king's rank, as in rank play (5.R1); a **file mate**
is its move onto Black's king's file. Daniel confirmed this reading on
2026-11-17. Examples:

| Position | Line |
| --- | --- |
| White king a3, rook b2, Black king a1 (kings sharing the a-file) | 1. Rc2 (Prepare corner push) Kb1 2. Rc3 (Corner push) Ka1 3. Rc1# (Rank mate) |
| White king c1, rook h2, Black king a1 (kings sharing rank 1) | 1. Rh3 (Prepare corner push) Ka2 2. Rg3 (Corner push) Ka1 3. Ra3# (File mate) |

The single mating move of the corner mating task carries the name of the
same move, **Rank mate** or **File mate**. "King step", "Wait" and "Mate"
were chosen by Claude Code to complete the list; "Restore the quarter cage",
"Mate" (5.R2(2), 5.F2(2)), "Refusal wait" and "Refusal mate" were already the
program's names of those steps.

**Program labels.** The program prints the step's number and name. In KRK
quarter-board a move of the corner mating task is numbered after the rule
that started the task: `1.1(1) Prepare corner push`, `1.1(2) Corner push`,
`1.1(3) Rank mate` or `1.1(3) File mate`, and the same under 2.1; the single
mating move is `1.1(1) Rank mate` or `1.1(1) File mate`. The label `Quick
mating task` is no longer printed. KRK half-board prints `0.1(1) Prepare
corner push`, `0.1(2) Corner push`, `0.1(3) Rank mate` and the same under 0.2
with `0.2(3) File mate`. The labels of 3.2, 3.2(2), 5.R2, 5.R2(2), 2.R5(1)
and 2.R5(2) are unchanged.

**4.R4 and 4.F4.** Each case names our king, and the two straight steps say
"one square": "move our king one square along that rank towards the king cage
lock square", "move our king diagonally to the square that guards the rook
and is outside the valid quarter cage", "move our king one square along its
file onto the rook's rank". This replaces the omission of "one square"
approved on 2026-11-16.

## Companion

KRK quarter-board: the games carry the new step labels; the captions of game
1, moves 1 and 2, and game 2, move 1, name the other permitted moves; the
diagram of the entry case for 2.1 shades the invalid quarter cage of two
times two squares; added are the corner mating task's single mating move
(White king a3, rook d5, Black king a1) and the longest defence of 36 White
moves (White king b1, rook h8, Black king e3) with the rule of each White
move. KRK half-board: the steps show their names. The games of the three
article methods are pinned to the commit that holds the changed program.

## Comparison program

`tools/high_level_review_compare.py` compared the moves of a board as a list.
Where the author's graph has one move under two labels, it counted the move
twice and reported a difference of moves. It now compares sets; a test covers
the case.

## Checks

Recorded in the commit that adopts these changes: Rust tests, Python tests,
the surface check, the wording check, the illustrated games check, the
document gates and the live checks on the committed state.
