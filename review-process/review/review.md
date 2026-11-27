# R2-F2 — proposed condition for KRK half-board 2.R2 and 2.F2

Answer by Claude Code, 28 November 2026, to the
[request](krk-half-board-tightening-square.md).

Checked at commit `c35c876ddfa85431fe1dd38ab246a939a902f7e1`, runtime source
identity `c2ae5cb5aed561e8`. The checker beside this file,
[tightening_square_check.py](tightening_square_check.py), was written from
the two sentences, not from the program. It ran on the exported half-board
graph of that identity. This is a development check by an assistant that
knows the code. It is not one of the two independent AI reviews of the
publication gate.

## Verdict

**The two conditions are equivalent, without exception.** The proposed
sentences select exactly the positions the present ones select, on every
board and in the rule order. No playing rule changes.

**The proposed sentences are clear in the rule order and easier to apply.**
One point needs care: the two numbers must not be swapped. See
[Readability](#readability).

## Counts

Board placements, White to move, counted with python-chess as requested.
There are 175,168 legal placements.

| | File cage (2.F2) | Rank cage (2.R2) |
| --- | ---: | ---: |
| Placements with the cage | 50,176 | 50,176 |
| Present condition holds | 3,360 | 3,360 |
| Proposed condition holds | 3,360 | 3,360 |
| Disagreements | 0 | 0 |

These are Codex's numbers. There is no counterexample.

Two further counts on the same placements show that the proposed condition
stands on its own:

| Where the proposed condition holds | File cage | Rank cage |
| --- | ---: | ---: |
| Rule 1 could tighten to a square Black does not attack | 0 | 0 |
| Black's king attacks the rook (rule 3) | 0 | 0 |

Read in the rule order, on the program's graph. A position is counted where
the program chooses one of the rules 1 to 7 of the direction; the two fixed
moves that complete 2.R5 or 2.F5 are not rule choices.

| | Rank play | File play |
| --- | ---: | ---: |
| Positions where a rule is chosen | 83,796 | 83,796 |
| The cage of the playing direction exists | all | all |
| Program plays rule 2 | 6,180 | 6,180 |
| Proposed condition holds | 6,180 | 6,180 |
| Proposed condition holds where the program plays rule 1, 3, 4, 5, 6 or 7 | 0 | 0 |
| Differences | 0 | 0 |

All 6,180 rule-2 moves of rank play go along the rook's rank to the edge
file farthest from Black's king's file, as the unchanged second half of the
sentence says.

## The request's three examples

White Ka1, Rb1, file play, White to move. The graph confirms all three.

| Black king | From the rook | Program plays |
| --- | --- | --- |
| c2 | one file, one rank | 2.F3, Rb8 |
| d2 | two files, one rank | 2.F2, Rb8 |
| c3 | one file, two ranks | 2.F6, Ka2 |

## Readability

1. **One look instead of three steps.** The present sentence asks the player
   to imagine a rook move, to test whether the cage would still exist and to
   test whether Black attacks the square. The proposed sentence asks where
   Black's king stands. 2.R5 already speaks this way: "Black's king is two
   ranks from our king".

2. **The rule no longer leans on its neighbours.** Where the proposed
   condition holds, rule 1 cannot tighten and Black does not attack the
   rook. A reader who tests rule 2 out of order still gets the right answer.
   Gemini's reading, that an attacked destination is enough, cannot arise:
   in each of those positions Black's king is one rank from the rook, not
   two.

3. **The two numbers must not be swapped.** This is the one risk. The same
   knight's move read the other way round is a frequent position, and there
   the rook must not move. In rank play the graph has 7,604 positions with
   Black one rank and two files from the rook, more than the 6,180 of rule
   2. The program plays the king approach in 6,992 of them, 2.R4 in 284,
   2.R7 in 248 and 2.R5 in 80.

   One position shows both readings. White Ka1, Rb2, White to move. Both
   cages exist, so either direction may be chosen.

   | Black king | From the rook | Rank play | File play |
   | --- | --- | --- | --- |
   | c4 | two ranks, one file | 2.R2, Rh2 | 2.F6, Ka2 |
   | d3 | two files, one rank | 2.R6, Kb1 | 2.F2, Rb8 |

   The proposed sentences guard against the swap by their order: the larger
   number belongs to the playing direction, ranks in the rank instructions
   and files in the file instructions. The heading guards too: in the
   swapped position the rook has no tightening square at all.

4. **The heading now carries the reason alone.** "Tightening square
   attacked" stays, but the sentence under it no longer mentions tightening
   or an attack, and "tightening square" is not a defined term. The
   explanation of 2.R2 supplies it: "The rook's one-square advance would
   tighten the rank cage, but Black's king attacks the destination." That
   explanation and its example, Ka1, Rb2 against Kc4, stay true word for
   word. So do the two sentences "2.R1 and 2.R2 cannot apply" after a
   non-mating check: Black is then one rank from the rook.

5. **Wording detail, optional.** The instructions say "two ranks from" in
   2.R5 and "immediately next to" in the king approach definition; "away"
   is new in this sense. A variant in those words, with the same meaning:

   > If Black's king is two ranks from the rook and on a file immediately
   > next to the rook's file, …

   It makes two separate statements, so the numbers cannot be swapped
   unnoticed. It is six words longer. The proposed sentences are clear as
   they stand; I would adopt them as written and keep this variant in
   reserve in case a later reader stumbles over the swap.

## What follows if the wording is adopted

- `docs/methods/krk-half-board-method.md`: the two rule sentences. The
  explanations can stay.
- `paper/generated/instructions-krk-half.tex`: regenerate.
- `tools/checks/skipped_condition_check.py`: its model of rule 2 is written
  from the present sentence and would be rewritten from the new one.
- The half-board method book and companion describe the move in their own
  words, for example "If a one-square tightening would land under attack".
  They stay true. Whether the book also shows where Black's king stands is a
  separate decision.
- The program does not change, so the runtime source identity and the pinned
  example games stay.
- The frozen Gemini and Grok half-board reviews cover the present wording.
  As the request says, the new sentences need a fresh reviewer with the
  revised packet alone.

## Not checked

Gemini's figures in the request, 359,096 candidate variants and 23,056 with
another rule number, are taken as given; the frozen comparison records were
not opened for this answer.
