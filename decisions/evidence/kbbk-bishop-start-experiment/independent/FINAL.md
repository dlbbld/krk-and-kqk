# A bishop-only start for king and two bishops against a lone king (experiment)

We play White's king and two bishops on opposite colours. Black has only the king. White moves
first. **Only the bishops move.** Our king stays where it is for the whole start.

## Aim

The start has succeeded as soon as, with White to move, the two bishops stand on the correct central
pair, or earlier if a bishop move gives checkmate.

The two long diagonals a1-h8 and a8-h1 divide the remaining squares into four triangles.

| Black's triangle lies along | Far pair | Near pair | The six squares |
| --- | --- | --- | --- |
| Rank 8 | d4 and e4 | d5 and e5 | d7, e7, c8-f8 |
| File h | d4 and d5 | e4 and e5 | g4, g5, h3-h6 |
| Rank 1 | d5 and e5 | d4 and e4 | d2, e2, c1-f1 |
| File a | e4 and e5 | d4 and d5 | b4, b5, a3-a6 |

The far pair is correct for every square of Black's triangle. The near pair is correct only when Black
stands on one of the six squares. If Black stands on a long diagonal, no pair is correct.
It does not matter where our king stands.

## Which starts count

Count every legal position with White to move, the bishops on opposite colours. Legal means: four
different squares, the kings not next to each other, Black's king not attacked by a bishop.
Leave out these positions, each of them turned and reflected in all ways:

1. Drawn starts:
   - Black a1, our king c1 or c2, one bishop a2, the other bishop on any legal square.
   - Black b1, our king c3, d1 or d2, one bishop a1, the other on the diagonal b3-g8 (both ends included).
2. A special finish that is treated elsewhere: Black a2, our king a4 or b4, one bishop b2, the other
   on c2, d3, e4, f5, g6 or h7.

A start in which the correct pair already stands counts and has succeeded in 0 moves.

## Words

- **Long diagonal.** The dark-squared bishop's is a1-h8, the light-squared bishop's a8-h1. A bishop that
  does not stand on its own long diagonal is *off* it. Only the square counts, not whether our king
  stands in the way.
- **Far corner.** The end of a bishop's long diagonal that is farther from Black. If both ends are
  equally far, both count: of the squares the bishop can choose from, take the one nearest to either end.
- **Beside it.** The two diagonals of the same colour next to the long diagonal: a3-f8 and c1-h6 beside
  a1-h8, a6-f1 and c8-h3 beside a8-h1. The bishop may also slide along the one it stands on.
- **Next to Black.** One king step from Black, also diagonally, even if our king guards the bishop.
- **Centre.** The four squares d4, e4, d5 and e5.
- **Near and far** are judged by eye, in a straight line from the middle of one square to the middle of
  the other.

## Before every move

- Look where Black stands now. If the bishops stand on the correct pair for that square, the start is
  over.
- Only safe moves count: after a safe move Black can take neither bishop and is not stalemated. A square
  that a bishop can reach only by an unsafe move counts as out of reach.

Then use the first rule that gives a safe move. If it gives several, any of them will do. After Black's
reply begin again.

## The two rules

1. **Go to the far corner.** Take a bishop that is off its long diagonal, or next to Black; if both are,
   either one. Move it as near to its far corner as possible: on its long diagonal if it can get there,
   otherwise on a diagonal beside it, otherwise anywhere.
2. **Occupy the centre.** Move a bishop to a central square: of all the central squares the two bishops
   can get to, the one farthest from Black.

If neither rule gives a move, the start has failed.

## The five rules with our king in mind

This is a second, separate version. The words and the part "Before every move" stay the same, with one
more word:

- **Shut in.** A bishop on its long diagonal is shut in if it cannot get to any central square along that
  diagonal because our king stands in the way or on that square. A bishop in the centre is never shut in.
  Black's king does not matter here.

1. **Free a shut-in bishop.** Move a bishop that is shut in as near to the middle of the board as
   possible.
2. **Long diagonal.** Move a bishop that is off its long diagonal, or next to Black, to its long diagonal,
   but not to a square where it is shut in.
3. **Beside it.** Move such a bishop to a diagonal beside its long diagonal, if our king does not stand on
   that diagonal and the bishop could go on from there to its long diagonal with its next move without
   being shut in there. (The square it would go on to must be empty. It does not matter whether Black
   guards it.)
4. **Anywhere.** Move such a bishop to any square.
5. **Occupy the centre.** As in the two rules.

In rules 2, 3 and 4 the bishop goes as near to its far corner as possible. If a rule fits both bishops,
either may go first.

If no rule gives a move, the start has failed.
