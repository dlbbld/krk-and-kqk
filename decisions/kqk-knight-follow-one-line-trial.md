# Knight Follow experiment: keep the first one-line cage

Daniel asked on 2026-11-22 whether stopping the unrestricted chase at a one-line quarter cage makes the finish easier to explain and shortens play. This is an experiment. The adopted instructions and controller are unchanged.

## What was compared

The reference is commit `9abb940a82886a6fd81568a3a7d391333102a658`, runtime source `f22ca3c8c77ccf8d`. All four trials keep Knight Follow's two-dimensional chase, edge inversions and final king approach. There is no rank/file selection during the chase. Once a one-line cage exists, its geometry determines which wall the queen follows.

- **Along the wall at knight distance.** If the queen can safely establish the target cage on the current line's lock square, play that move. Otherwise move along the same wall to knight distance from Black, preserving a valid cage with the same corner. If no such move exists, allow every legal king step outside the cage. Resume the adopted mating procedure as soon as the target cage exists. This is the reading closest to Daniel's example.
- **Approach the lock along the wall.** Use the existing one-line finishing procedure from KQK quarter-board, also used by Knight Push. It gives the safe direct lock priority, then advances the queen as far as safely possible towards the lock on that wall. When the queen cannot advance, the king takes a closest available outside step to its support mating square or steps away if already there. Only this finishing procedure is borrowed.
- **Timing.** In the immediate trials (`line-*`), an existing one-line cage takes priority on White's turn, including a fresh start or the position after cage construction. In the after-shrink trials (`late-*`), the adopted single maximum shrink keeps its priority. The switch applies on entry to the chase or thereafter. In all trials a target cage in the finishing phase uses Knight Follow's own final king approach and mating move.

## Paired results from all 144,508 legal White-to-move starts

Each entry measures the longest game across every permitted White choice and legal Black reply, with a fresh fifty-move count. The mean weights each start once. All five builds gave mate from every start, with a global maximum of 32 White moves. The retained graph checks also found no possible third occurrence on either side's turn.

| Procedure | Mean White moves | Starts shorter | Equal | Longer | Largest saving | Largest cost |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Adopted Knight Follow | 14.7251 | 0 | 144,508 | 0 | 0 | 0 |
| Immediate, knight distance | 14.5295 | 14,316 | 128,904 | 1,288 | 9 | 8 |
| After shrink, knight distance | 14.5297 | 14,284 | 129,096 | 1,128 | 9 | 8 |
| Immediate, approach lock | 14.4426 | 15,668 | 127,832 | 1,008 | 11 | 7 |
| After shrink, approach lock | 14.4411 | 15,668 | 127,992 | 848 | 11 | 7 |

For the immediate knight-distance trial, White Kb1/Qe5 against Kh4 goes from 20 to 11. White Kd1/Qb1 against Ka3 goes from 4 to 12. In both knight-distance trials, the greatest number of king waits between entering the one-line finish and reaching the lock was one. The approach-lock trials could require two king moves in that interval. The king's later journey to support mate is excluded from these counts.

## Where keeping the line costs eight moves

White Kd1/Qb1 against Ka3, White to move. Black has only the a-file, with the cage pointing towards a8. The queen on b1 also stands on an edge rank at knight distance. The two procedures give different first moves.

- **Adopted, four moves.** 1.Qb5 Ka2 2.Qb4 Ka1 3.Kc2 Ka2 4.Qb2#. Inverting crosses Black's rank and keeps the a-file cage, now pointing towards a1. The queen reaches the lock on b4 on move 2. The king on d1 is one step from c2, its support mating square.
- **Immediate one-line knight-distance finish, twelve moves.** 1.Ke1 Ka4 2.Qb2 Ka5 3.Qb3 Ka6 4.Qb4 Ka7 5.Qb5 Ka8 6.Kd2 Ka7 7.Kc3 Ka8 8.Kc4 Ka7 9.Kc5 Ka8 10.Kc6 Ka7 11.Kc7 Ka8 12.Qb7#. Keeping the a8 corner makes b5 the lock and c7 the support mating square. Reaching the lock takes three more White moves, and the king approach takes five more. With 1.Kc2, 1.Kd2 or 1.Ke2 the line finish takes eleven moves. The permitted waits 1.Kc1 and 1.Ke1 give twelve. Black has only …Ka4 after every wait.

## Why at most one king wait is enough

The [proof for both procedures](kqk-knight-follow-chase-proof.md) explains why the unrestricted chase must reach a lock even if a one-line cage widens again, and why first arrival suffices in the experiment.

By symmetry take the a-file, with the cage pointing towards a8. The queen is on the b-file below Black. On White's turn Black must be at least two ranks above her: if they were one rank apart, Black would already be in check on the queen's diagonal. Use the safe direct lock first whenever it is available. With Black on a7 or a8, b5 is reachable in every unlocked cage of this orientation: the queen is below b5, the path lies on the wall, and our king is outside it. A queen above b5 would either make the invalid b6–a8 rectangle or already check Black from b7.

Otherwise, the unique knight-distance square on this wall with the same corner is two ranks below Black. If the queen is farther back, she can reach that square along the wall. The whole path lies in the current cage, clear of our king, and the destination is outside Black's attack. A king wait is needed only if the queen already occupies the square.

At that spacing the queen's diagonal closes Black's backward step and her file closes the exits onto the b-file. The forward edge square is outside her attack. Our king, outside the cage, cannot cover it either: all its neighbouring board squares are inside the cage. Black must step one rank towards a8. The gap is now three, so the queen has a move: advance one rank to leave a gap of two, or take the lock. Each ordinary advance forces Black forward again. This proves the at-most-one-wait claim for the knight-distance finish, with any permitted waiting square. The subsequent king approach starts after the lock.

## Daniel's position

With White Ka1/Qb2 against Kd1, all four supplied Qc3 variations follow the adopted method and mate on White move 14. With White choosing the fastest permitted continuations and Black the slowest replies, the exact value is 14. The project's all-choice bound is 15. One longest continuation starts 1.Qc3 Ke2 2.Qd4 Kf3 3.Qe5 Kg4 4.Qf6 Kh3. The JSON below includes the rest of the game.

Under either one-line finish, the supplied line beginning 1.Ka2 is permitted. It mates on move 11, also the exact all-choice bound. Black has only …Ke1 after Ka2. White then advances along rank 2 with Qc2, Qd2 and Qe2. The queen stays on e2 while the king comes to g3. [Daniel's complete score and variations](evidence/kqk-knight-follow-one-line-trial/daniel-example.pgn)

## Reproduction

The [result file](evidence/kqk-knight-follow-one-line-trial/results.json) identifies each binary's runtime source, the SHA-256 of its exported graph, the full paired distribution, the sample longest lines and the repetition checks. Its sibling files are four independent patches against the reference commit. Reconstruct each source tree from that commit and apply just the patch whose name matches the trial. Leave the baseline tree unpatched.

In each isolated tree, build `cargo build --offline --release --bin kqk_daniel` with its own target directory. The measurements used Ubuntu through WSL and separate build directories under `target/wsl-tests/one-line-trial`. Export each binary's `--knight-follow graph` output to `<measurement-directory>/<trial>/graph.tsv`, with the unpatched graph under `baseline`. Use a shell that preserves the program's original LF bytes for graph hash comparison.

Run `python tools/checks/knight_follow_one_line_trial.py <measurement-directory>` from the repository with python-chess installed. The [comparison checker](../tools/checks/knight_follow_one_line_trial.py) reconstructs each source identity from the retained base and patch, matches it to the measured graph, checks longest-path values and both turns' board histories, pairs the complete starting sets by FEN, and replays the supplied branches against each graph. These comparisons are between procedures for White. They do not give unrestricted tablebase distances.
