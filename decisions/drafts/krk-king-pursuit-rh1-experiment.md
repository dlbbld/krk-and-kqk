# King-Pursuit with 1.Rh1

**Adopted on 2026-12-25** in a general form, as part of [King-Pursuit with
rook cuts](../krk-king-pursuit-rook-cuts-2026-12-25.md). This opening applies
at the original start. The [4.Rc8 trial](krk-king-pursuit-rc8-experiment.md)
applies at a different position, White Kb1 and Rf8 against Black Kb3. The new
trial keeps that choice there.

## Daniel's example

White Ka1 and Rd1 against Black Kc2. Play **1.Rh1 Kc3 2.Rh4**. The rook
has closed the fourth rank. White can wait to see which way Black runs
before deciding which side the king should take.

After **2...Kb3 3.Kb1 Kc3 4.Kc1**, the kings face each other across c2.
Black has just two moves.

- **4...Kd3 5.Kb2.** White takes the left side and drives Black right.
  After **5...Kd2 6.Rh3 Ke2 7.Kc1 Ke1 8.Rh2**, the rook has confined
  Black to the first rank. **8...Kf1 9.Kd1 Kg1 10.Ra2** moves the rook
  to the other end of its cut without giving up the rank.
- **4...Kb3 5.Kd2.** White takes the right side and drives Black left.
  After **5...Kb2 6.Rh3**, the rook is already on the right side for
  this direction.

From b2 or d2 the king covers all three ranks on the adjacent file.
For example, on b2 it controls c1, c2 and c3. The rook controls c4.
Black cannot pass through that file.

## What the experiment adds

Rotate or reflect the board to the picture above. Check for mate first.
The following choices take priority over the ordinary set-up.

1. With our king on a1 and Black's king on c2, play Rh1 if permitted.
   The starting rook may be anywhere from which that move is possible.
2. With our king on a1 and rook on h1, cut next to Black on the side
   away from his nearer edge. The exact cases tested are below. For
   c3, equally near the a-file and rank one, choose Rh4.

   | Black's king | White | Continuation |
   | --- | --- | --- |
   | b3 | Rc1 | Edge play towards a8 |
   | c2 or d2 | Rh3 | Edge play towards h1 |
   | c3 or d3 | Rh4 | Keep the fourth rank closed and use step 3 |

3. If Black comes to rank two, play Rh3 and enter edge play towards
   his side. While Black stays on rank three, step onto rank two, as
   close to his file as possible while keeping at least two files
   between the kings' file numbers. If the only such step goes to the
   a-file, move along rank one onto Black's file instead and repeat
   this step. Once on rank two, enter edge play towards h1 if Black
   is to the right, a1 if he is to the left. Fix the direction before
   Black replies.
4. **Early cut approved by Daniel on 2026-12-19.** Edge play uses phase E of the
   [daniel experiment](krk-king-pursuit-edge-plan-experiment.md#daniel)
   in the chosen direction. One extra case changes E.6. When E.6 would
   move our king, Black is on rank one, our king on rank two and the
   rook on rank three, cut on rank two instead if the rook lands at
   least two files beyond Black in the chosen direction and the move
   is permitted. Apply the same rule with files and ranks interchanged.
   Otherwise keep the original E.6 move.

For example, after **5.Kb2 Kd2 6.Rh3 Kd1**, White plays **7.Rh2**
immediately. Our king on b2 closes c2, and the rook closes d2 to g2.
After **7...Ke1 8.Kc1** our king is on the first rank. This is a
different branch from Daniel's **6...Ke2 7.Kc1**.

Outside these entries the [Rc8 experiment](krk-king-pursuit-rc8-experiment.md)
continues unchanged. In particular, the new trial does not grant a general
exception to the rook-behind condition for starting the ordinary push.

## Reproduce

Run the [checker](../../tools/checks/krk_king_pursuit_rh1_experiment.py)
and the [example tests](../../tests/test_krk_king_pursuit_rh1_experiment.py)
from the repository root with Python and python-chess.

```sh
python tools/checks/krk_king_pursuit_rh1_experiment.py --all --pgn rh1-games.pgn
python -m unittest discover -s tests -p test_krk_king_pursuit_rh1_experiment.py
```

Omit `--all` to check only the original position. Each PGN line fixes one
Black reply to 1.Rh1 and maximizes the remaining length over both sides'
choices. The full run adds a longest game over all starts.
