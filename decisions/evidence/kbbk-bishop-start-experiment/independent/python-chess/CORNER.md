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

- **Long diagonal.** The dark-squared bishop's is a1-h8. The light-squared bishop's is a8-h1. A bishop
  that does not stand on its own long diagonal is *off* it.
- **Beside it.** The two diagonals of the same colour nearest to the long diagonal: a3-f8 and c1-h6
  beside a1-h8, a6-f1 and c8-h3 beside a8-h1.
- **Far corner.** Of the two ends of a bishop's long diagonal, the one farther from Black. If both are
  equally far from Black, the one the bishop can get nearer to with this move.
- **Next to** means one king step away, also diagonally.
- **Centre.** The four squares d4, e4, d5, e5.
- Near and far are judged by eye, in a straight line from the middle of one square to the middle of the
  other.

## Before every move

- If the correct pair stands, stop. The start has succeeded.
- Leave out every bishop move after which Black could take either bishop, and every bishop move that
  stalemates Black.

Of the bishop moves that remain, use the first rule that gives one. If a rule gives several moves, any
of them may be played. After Black's reply begin again.

## List C: the two rules

1. **Go to the far corner.** If a bishop is off its long diagonal, or next to Black, move it to its long
   diagonal. If it cannot get there with this move, move it to a diagonal beside its long diagonal. If it
   cannot get there either, move it anywhere. In each case go as near to its far corner as possible. If
   both bishops are off their long diagonals or next to Black, either may go first.
2. **Occupy the centre.** Move a bishop to a central square. Of all the central squares the bishops can
   go to, take the one farthest from Black.

If no rule gives a move, the start has failed.

## List O: the same with an order for the bishops

As list C, but if in rule 1 both bishops are off their long diagonals or next to Black, a bishop that can
get to its long diagonal goes first. If neither can, a bishop that can get to a diagonal beside its long
diagonal goes first. If the two are still equal, either may go first.

## List K: the same with our king taken into account

A bishop is *in place* when it stands on a central square, or when it stands on its long diagonal and,
looking along that diagonal, sees at least one central square that our king does not stand on and does
not hide. Black's king is ignored here.

As list O, with these three changes in rule 1:

- "Off its long diagonal" now means "not in place", and "to its long diagonal" means "to a square where
  it is in place".
- A diagonal beside the long diagonal counts only if our king does not stand on it.
- It also counts only if the bishop could go on from its new square to its long diagonal: the square of
  the long diagonal that it then aims at is empty, and the bishop would be in place there.

A move to a square that does not count belongs to "anywhere".
