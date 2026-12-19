# King-Pursuit: the basic method

**Working draft. Adopted by Daniel on 2026-12-14** as the basic King-Pursuit method. The rules were derived from his [worked lines](../evidence/krk-king-pursuit-study/de-villa-nov30.pgn), which start from the idea in Jesús de la Villa's Ending 6, and from the corrections he made to them. They replace the [prototype's priorities](https://github.com/dlbbld/krk-and-kqk/blob/3d121517/docs/methods/krk-king-pursuit-method.md#how-the-prototype-chooses) as the definition of the method.

The rules are established for one starting position: White Kb4, Rb1; Black Kd5; White to move. Arbitrary starting positions come later.

**Extended on 2026-12-15.** The [King-Pursuit rules for every starting position](krk-king-pursuit-all-starts.md) extend this method and replace it where they differ. This page remains the record of the first step.

## The idea

The rook pushes Black's king from one side, and our king pushes from the other. There are two pushes, mirror images of each other:

- **File push:** our king is below Black, and the rook pushes to the right, file by file.
- **Rank push:** our king is left of Black, and the rook pushes up, rank by rank.

Our king must stand in front of the rook, on the side the rook pushes towards. In a file push that is to the right of the rook's file; in a rank push it is above the rook's rank.

Two king placements are used:

- **Opposition:** the kings face each other in a straight line with exactly one square between them. In a file push our king is on Black's file, two ranks below. In a rank push it is on Black's rank, two files to the left.
- **Knight's distance:** one step short of the opposition. In a file push our king is one file left of Black and two ranks below. In a rank push it is one rank below Black and two files to the left.

## The rules

First connect the rook to our king: **1.Rb3**. Then, on every move, play the first rule that applies. Where a rule allows several moves, choose any of them.

1. **Mate** in one.
2. **Corner.** With Black on h8, play Kg6 in a file push or Kf7 in a rank push.
3. **Opposition.** Take the opposition with our king, on the file or on the rank. The king never moves back, down or to the left. Taking the opposition fixes the push for the rest of the game. If the kings are already in opposition, that fixes the push too, and the rook moves by rule 5 or 6.
4. **Knight's distance.** If the push is not fixed yet and no opposition is there or within reach, move our king to knight's distance, again never back.
5. **Rook next to Black.** In a file push, move the rook along its rank to the file directly left of Black. In a rank push, move it along its file to the rank directly below Black.
6. **Wait.** If the rook is already there, move it one square along that file (file push) or rank (rank push), staying behind our king: below our king's rank in a file push, left of our king's file in a rank push. If the rook is on the edge and has no such square, it steps level with our king.

Until the push is fixed, the king goes only to squares in front of the rook, and the rook must not be further ahead than our king in the other direction. For a file push this means a square right of the rook's file, on or above the rook's rank. For a rank push it means a square above the rook's rank, on or right of the rook's file.

## Example

White Kb4, Rb1; Black Kd5; White to move. This is a rank push: Black is driven up to rank 8 and into the corner.

| Move | White | Black | Rule |
| ---: | --- | --- | --- |
| 1 | Rb3 | Ke5 | connect |
| 2 | Kc5 | Ke4 | opposition on the rank, which fixes the rank push |
| 3 | Ra3 | Ke5 | Black went down; the rook is already on the rank below and waits |
| 4 | Ra4 | | opposition; the rook goes to the rank directly below Black |

## Decisions behind the rules

- The king's opposition comes before any rook move.
- The opposition may be taken in either direction, so 2.Kc5 is played after 1.Rb3 Ke5.
- After 1.Rb3 Kd4 the kings are already in opposition, so the rook waits with **2.Ra3**. This replaces 2.Rc3 in the worked lines, because after 2...Kd5 our king would stand behind the rook's file.
- On the edge the opposition is used as everywhere else. There is no special rule for knight's distance there.

The worked lines remain as the source. Where they differ from the rules above, the rules apply.

## Check

The [checker](../../tools/checks/krk_king_pursuit_basic.py) follows every move the rules permit and every legal Black reply from the starting position. It finds no position without a rule move, no repetition, no lost rook and no stalemate.

| Black's first move | White plays | Mate within |
| --- | --- | ---: |
| 1...Ke6 | 2.Kc5 | 20 more |
| 1...Ke5 | 2.Kc5 | 21 more |
| 1...Ke4 | 2.Kc4 | 22 more |
| 1...Kc6 | 2.Kc4 | 22 more |
| 1...Kd6 | 2.Kb5 or 2.Kc4 | 23 more |
| 1...Kd4 | 2.Ra3 | 25 more |

In all, 1,526 positions with White to move can arise after 1.Rb3, and White mates within **26 moves** from the start. The [saved game](../evidence/krk-king-pursuit-basic/longest.pgn) reaches that maximum.

From the repository root, with Python and `python-chess` installed:

```sh
python tools/checks/krk_king_pursuit_basic.py
```

## Still open

- **Other starting positions.** When Black's king is further away, the rules often have no move.
- **Other push directions.** Pushes to the left or down are mirror images and are not written out here.
