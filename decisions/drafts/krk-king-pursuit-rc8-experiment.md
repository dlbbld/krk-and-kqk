# King-Pursuit with 4.Rc8

**Adopted on 2026-12-25** as phase four of [King-Pursuit with rook
cuts](../krk-king-pursuit-rook-cuts-2026-12-25.md). This test adds one way to
play from opposition with the rook still in front to the
[instructions of 15 December](https://github.com/dlbbld/krk-and-kqk/blob/7925983f260cb198996e0d5a4248144e971393a1/docs/methods/krk-king-pursuit-method.md).
It uses no opening table.

## Daniel's position

White Ka1 and Rd1 against Black Kc2. After **1.Rf1 Kb3 2.Kb1 Kc3 3.Rf8
Kb3**, rule 1.3c allows both Ra8 and Rc8. **4.Rc8** keeps Black on the a-
and b-files. The king can pursue while the rook is still on the eighth rank.

After **4...Kb4 5.Kb2 Kb5 6.Kb3 Kb6 7.Kb4 Kb7**, the rook on c8 is under
attack. **8.Rc1** keeps the c-file closed. After **8...Kb8 9.Kb5**, the
king continues towards Black. This is also the move rule 1.4 gives from
that position. White can now answer **9...Kb7** with **10.Rc2** and
**9...Ka7** with **10.Ka5**. After **9...Ka8** Daniel plays **10.Ka6 Kb8
11.Rc2 Ka8 12.Rc8#**. The alternative **10.Kb6** also works.

The timing of Rc1 depends on Black. After **4...Ka3 5.Ka1 Kb3**, moving
back towards the b-file would give up the direction of the pursuit. Play
**6.Rc1** already. If **6...Ka4 7.Ka2 Kb4 8.Rc2 Ka5**, Daniel's **9.Rb2**
confines Black to the a-file.

## Exact scope tested

Use rotations and reflections of the following picture. Apply the ordinary
legality, rook safety and stalemate conditions throughout. Mate takes priority.

1. **Cut.** Before rule 1.2, if the kings stand in opposition on the b-file,
   White below Black, move the rook to the c-file at least three ranks
   above Black's king if possible. The rook must change files. If this
   move is unavailable, use the adopted set-up as usual. After the cut,
   keep the direction towards a8 for the rest of the game.
2. **Pursue.** While the rook is in front, move our king into opposition
   two ranks below Black, without moving back. Our king may move up,
   diagonally up or left. If this move is unavailable, play Rc1. Continue
   with step 3 after Black's reply.
3. **Continue.** If Black's king is at least four ranks above ours, march
   our king one square straight up. Otherwise use the adopted file push
   towards a8, with the two choices below. Repeat step 3 until mate.
   - When rule 2.2 gives Kb6, also allow Ka6 if it takes opposition
     without moving back and is permitted.
   - When rule 2.3 gives a king move and both kings are on the a-file,
     also allow a permitted rook move from the c-file to the b-file on
     the same rank.

The three-rank clearance comes from 1.3c. Giving this cut priority and
keeping its orientation are experimental choices. White remains free to
choose among all other moves the rules allow, including the first move.

## Reproduce

From the repository root, with Python and `python-chess`, run the
[isolated checker](../../tools/checks/krk_king_pursuit_rc8_experiment.py)
and the [example tests](../../tests/test_krk_king_pursuit_rc8_experiment.py).

```sh
python tools/checks/krk_king_pursuit_rc8_experiment.py --pgn rc8-games.pgn
python -m unittest discover -s tests -p test_krk_king_pursuit_rc8_experiment.py
```

The first PGN game maximizes length from the start. The other three fix
Daniel's moves through 4.Rc8 and one Black reply, then maximize length
over every permitted White choice and legal Black reply. The set-up count
excludes the move that cuts, starts the ordinary push or mates.
