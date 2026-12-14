# KRK King-push

**Development study.** King-push is the working name for a third rook method. The starting point is Jesús de la Villa’s *100 Basic Endgames You Must Know: A Starter’s Guide to Chess Endings* (New In Chess, 2026), chapter 1, Ending 6. The book illustrates how the king and rook work together to take space from the defending king. The rules below describe the experimental program developed from that idea. Credit de la Villa for the source idea in any publication.

**Adopted method.** Daniel adopted the [King-push rules for every starting position](../../decisions/drafts/krk-king-push-all-starts.md) on 2026-12-15. They mate from all 175,168 positions with White to move, within 39 White moves. They extend the [basic method](../../decisions/drafts/krk-king-push-basic-method.md) of 2026-12-14 for the position below. The rest of this page describes the earlier prototype, which those rules replace as the definition of the method.

## Try the position

White has a king on b4 and a rook on b1. Black’s king is on d5. White moves first. Play **1.Rb3**. In this orientation the rook cuts off files from the left and White’s king approaches from below, aiming to push Black towards rank eight. For example, **1...Ke5 2.Rc3 Kd4 3.Kb3** brings the king into play behind the rook’s new fence.

The [working analysis](../../decisions/evidence/krk-king-push-study/de-villa-nov30.pgn) contains branches to explore. The [longest game](../../decisions/evidence/krk-king-push-study/krk-active-king-longest.pgn) starts from the same position and ends with **27.Rf8#**.

## How the prototype chooses

The prototype remembers whether it is opening the study, entering the formation, or already pushing. At every White turn it first takes any mate in one. It excludes moves that stalemate Black or let Black capture the rook immediately.

1. **Open.** Play 1.Rb3 and enter the formation-building phase.
2. **Enter the formation.** First allow any rook move that narrows the north-east rectangle, keeps the rook next to our king, and leaves Black strictly above and to the right of the rook after every reply. Narrow it by moving the rook up or right while keeping Black inside both boundaries. Otherwise approach the target two ranks below Black’s king on its file. Among king steps that keep the rectangle and improve the distance to the target, minimize king distance first and the sum of file and rank distances second. Tied moves are allowed. After a move in entry, remember active play if our king is on the target, right of the rook and on or above its rank. At the beginning of a White turn in entry, also use the active priorities if our king is already on the target and right of the rook. If neither entry move is available, use the active priorities for this turn. The probe tracks the phase through each reply.
3. **Push.** Use the first applicable choice in this order:
   - With Black on h8, move our king to g6 if available.
   - Take the target two ranks below Black if that advances our king in rank, or moves it right on the same rank.
   - With Black on rank eight, allow any rook move after which every Black reply permits immediate mate.
   - Narrow the rectangle by moving the rook right along its rank. Keep Black above and to the right after every reply and choose the furthest qualifying file.
   - Otherwise move the rook one square down its file, or one square up if it is on rank one.

## Run the study

From the repository root, with Python and `python-chess` installed:

```sh
python tools/krk_king_push.py
python tools/krk_king_push.py Rb3 Ke5
python tools/krk_king_push.py --verify
```

The first two commands show the choices at a position reached by the supplied moves. The last command follows all permitted White choices and every legal Black reply from the study start, computes the longest line, and checks that the saved PGN attains it. The [original probe](../../tools/checks/active_krk_probe.py) also checks a second position with Black to move in the active phase.

## Current scope

The [recovered prototype](https://github.com/dlbbld/krk-and-kqk/commit/5305f821c229aef72da5eab9ae6445bb0f73f53d) reaches 2,402 position-and-phase states and mates within 27 White moves from the study start. The second position (White Kd3 and Rc3, Black Kd5 to move) reaches 720 states and mates within 21 further White moves. Both counts cover every choice allowed by the default prototype for the respective starting phase.

The open design questions are how to choose the pushing direction and enter the formation from an arbitrary legal KRK position. A general move bound and a comparison of speed across all starting positions also remain open.

The [direction and formation experiment](../../decisions/drafts/krk-king-push-entry.md) measures proposed preparation rules across the full starting domain.

The [quarter-board preparation trial](../../decisions/drafts/krk-king-push-quarter-preparation.md) tests connecting, shrinking and stepping into the cage with board rules.
