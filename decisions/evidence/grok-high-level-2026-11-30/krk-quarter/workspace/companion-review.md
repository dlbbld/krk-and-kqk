# Companion review

The illustrated games, their rule labels, and the 48 diagrams agree with the method. The one misleading family is a repeated phase-4 caption that gives the second branch of 4.R4 and 4.F4 as the reason for moves selected by another branch. Cage sizes, lock squares, shrink targets, only-move claims, and the stated result of every game agree with the implementation.

## Correctness

Every game in `companion/games/` was replayed with the implementation, including variations. At each White move the printed rule is the rule that selects the move, the move is one of the moves that rule permits in the remembered state reached so far, and the Black reply is legal. Every game ends in checkmate, as the `1-0` result states. The two-reply game ends both of its lines in checkmate: the main line by the corner mate under 2.1, and the variation by 5.R2 after 12.Rc7 has left the target cage.

The position claims in `companion/companion.md` and in the move comments were checked against the same rules.

- Game 1 starts with Kd5, Rf6, Ke3. The pieces are unconnected and there is no quarter cage. 1.3 permits exactly Rd6, Rc6, and Re6. After 1.Rd6 Kd3 there is still no cage. 2.3 then permits Rc6 and Re6. 3.Rc4 is guarded by the king on d5 and leaves a valid h1 cage of 6 files by 4 ranks, 24 squares. The shrink targets on the next turn are c3 and d4. The king on d5 is one step from d4 and two steps from c3, and the black king attacks both, so 3.2 supplies no move. 6.Kd5 and 6... the alternative Kc4 are the two 3.3 moves. The later one-rank cage has lock squares f2 and g3. 17.Rf3 leaves only Kh1. 18.Rf1 is mate; the king on g3 attacks f2, g2, and h2, and the rook attacks g1.
- Game 2 is the file mirror: Rf4, Rf3, and Rf5 under 1.3; Rd3 builds the 24-square a8 cage; locks b6 and c7; 17.Rc6 leaves only Ka8; 18.Ra6 is mate.
- The 3.2 rook step in each complete game restores a 15-square cage. The 20-square cage named in that caption is the cage standing before the king steps onto the wall (d5e4 in the rank game, e4d5 in the file game). Immediately before the rook step the cage is gone, which is what the king-step caption says.
- Direct shrinks that say "from 24 to 20" or "from 20 to 15" match the cage before and after that rook move. The 35-square h1 cage with the rook on b5, the white king on a3, and the black king on c2 is a 7-by-5 valid cage. From there 1.2 permits exactly Rb4 and Rb3.
- The longest-defence start, Kb1, Rh8, Ke3, permits exactly Ra8, Rb8, Rc8, Rh1, and Rh2, all under 1.4. Its 36-move game is a permitted line and L(s) for that start is 36, which is the maximum over all starts.
- With Ka3, Rc5, Kb1, 1.4 permits exactly Ra5, Rb5, Rc4, and Rc3. No rook move from c5 reaches a square next to the king on a3.
- With Kc1, Re2, Ka1, the method plays 2.Re3 under 1.1. Rb2 is stalemate.
- With Kb1, Ra2, Kd3, both b2 and c2 are guarded. b2 leaves a 49-square cage and c2 a 42-square cage, so 3.1 plays Rc2. With Kb3, Ra2, Kd1, the cage is already one rank; b2 leaves 14 squares and c2 leaves 12, so 4.R1 plays Rc2.
- With Kc2, Re3, Ka1, 1.Rb3 under 1.2 builds the target cage. After 1...Ka2 the remembered state is phase 5 at 5.F1, and 5.F2 plays Rc3. With Ka1, Rc2, Kd1, 1.Rb2 under 1.2 is the only permitted move.
- The corner diagrams match their lines. Rh3 is the rank-1 waiting-file step of 1.1, and Black has one reply. Rd1 is immediate mate under 1.1. Rc2 is the file-a step of 2.1 from the invalid 2×2 cage. Rc1 and Ra3 are the one-move mates 5.R1 and 5.F1 from the target cage.
- Comments that say Black has only one reply, must return to the corner, or must move away were checked on all 157 commented moves. Each of those positions has exactly one legal Black reply.
- 12.Rc7 in the two-reply variation completes the target cage. The next White move is 5.R2. Phase 4 contributes no move, because its entry condition fails once the target cage exists.

### Misleading captions

These comments describe a legal move, and the destination really is outside the current cage and next to the rook. They give that as the reason. Under 4.R4 and 4.F4 the requirement "outside the valid quarter cage" belongs to one branch: the king is on the rook's rank (4.R4) or the rook's file (4.F4), and steps diagonally to the guarded square outside the cage. The moves below are selected by a different branch.

The shared quotation, with the lock square's name changed to match the game, is: "Our king approaches the king cage lock square, g3, while staying outside the valid quarter cage and next to the rook."

| Game | Move | Branch that selects it | Correction |
| --- | --- | --- | --- |
| `krk-quarter-illustrated-rank.pgn` | 14.Ke3 | 4.R4, first branch | The king on d3 already shares rank 3 with the lock g3. The move is one square along that rank, d3e3. Position: `8/8/8/8/8/3K4/4R3/6k1 w - - 0 1`. |
| same | 15.Kf3 | 4.R4, first branch | The king on e3 steps along rank 3 toward g3. |
| `krk-quarter-illustrated-file.pgn` | 12.Kc5 | 4.F4, first branch | The king already shares the c-file with the lock c7 and steps one square toward it. |
| same | 13.Kc6 | 4.F4, first branch | Same branch, from c5 to c6. |
| `krk-quarter-illustrated-b3.pgn` | 5.Kc3, 6.Kc4, 9.Kc5, 10.Kc6 | 4.F4, first branch | Each step is one square along the c-file toward c7. |
| `krk-quarter-illustrated-b4.pgn` | 3.Kd2 | 4.R4, third branch | The king on d1 is neither on the lock's rank nor on the rook's rank. The move is one square along the d-file onto the rook's rank. Position before the move: Kd1, Rc2, Kb1, `8/8/8/8/8/8/2R5/1k1K4 w - - 0 1`. |

4.Kc3 in `b4.pgn` and 33.Kf6 in the longest defence are the diagonal branch, so "outside the quarter cage" is the condition that selects them. The longest-defence comment says so: the king is on the rook's rank and steps diagonally to f6. In `b4.pgn` the diagonal move 4.Kc3 carries the same sentence as 3.Kd2, so the two branches are not distinguished. Game 1's prose in `companion.md` states the first branch directly: "Our king on d3 already shares the rank of the lock square g3. Step along that rank to e3."

### What was checked

Checked completely:

- All 14 annotated games and every variation, for permitted moves, rule labels, legal Black replies, and checkmate.
- All 157 move comments, for the claims listed above.
- All 48 SVG diagrams, from their markup. Piece coordinates match the diagram's own ASCII board and the PGN position. Walkthrough diagrams show the position before White's move. The orange arrow tip is the White move. The blue arrow's `data-uci` is Black's reply. Diagram 18 of each complete game is the position after the mating move and has no reply arrow. Pale squares are exactly the current quarter cage, including the invalid 2×2 cage in the b1 diagram (files a–b, ranks 1–2). Red rings, wherever they appear, are the two lock squares of the current one-line cage. Green rings are shrink targets. The light-orange square is the black king's square. The three overview boards are Kd5, Rd6, Kd3 with no cage; Kd5, Rc4, Kd3 with the 24-square h1 cage; and Kc5, Rd4, Ke2 with the 20-square h1 cage.
- The method notes that the companion repeats: once the pieces are connected they stay connected except during the corner mate and on the mating move of phase 5; ordinary connection takes at most two White moves; 2.3 is played at most once; a corner-manoeuvre step leaves exactly one legal Black reply. Each of these holds on every permitted game. See the explanation section for the measured lengths.

Checked in part:

- Green rings were compared with the legend. On 3.2 diagrams the ring is the shrink target the king moves to. On the two 3.4 diagrams (complete-rank-04 and complete-file-04) the ring is d4. Both shrink targets are attacked in those positions; d4 is the one within a king step, and c3 is two steps away. The legend's singular "attacked target that explains why 3.2 was skipped" fits d4.
- Purpose clauses such as "allow further shrinking" were checked where the comment also says the reply is forced. Those positions have one legal reply.

Could not be checked:

- The SVGs were read as coordinates and markup. They were not drawn to pixels.
- `companion.md` mentions a printable PDF. No PDF is in the folder.
- The companion names two source identities for the diagrams and the PGN check. Those identities were left unopened, as the review requested. The games were checked with this implementation instead.

## Coverage

The companion shows the whole method in outline, and it shows every numbered rule at least once.

Phases and rules shown: 1.1 (three-move rank manoeuvre, and immediate file mate), 1.2, 1.3, 1.4, 2.1, 2.2, 2.3, 3.1, 3.2 with its rook step, 3.3, 3.4, 4.R1–4.R4, 4.F1–4.F4, 5.R1, 5.R2 with its mating step, 5.F1, 5.F2 with its mating step.

Remembered facts shown: phase 4 keeps the two lock squares fixed, and the captions name them (f2/g3, b6/c7, c2/b3). The 3.2 comment says that across Black's reply White remembers only that the rook step is still to be played, and that the direction is read from the position after the reply. The 2.3 game shows both replies: Ka1 leads back to 2.1, and Kb3 leaves a valid cage, after which 3.1 shrinks it.

Special situations shown: the invalid 2×2 cage; the stalemate Rb2 after 1.Re2+ Ka1; connection straight into the target cage, with phases 3 and 4 contributing no moves; a shrink that finishes on the target cage and likewise passes phase 4; both mating manoeuvres and both immediate target-cage mates; the longest defence of 36 White moves, with a Black reply chosen to keep that length.

Ties the companion already shows at their full size: 1.3 has three moves in game 1, and three is the maximum. 2.3 has two directions in `b3.pgn`, and two is the maximum. 3.3 names both king moves in game 1, and two is the maximum. 1.4 is shown with four moves (the rank entry) and with five (the longest defence). 1.2 is shown with two moves.

The main gaps, in order:

1. The largest tied sets are missing. 1.4 has six permitted moves in some positions, 2.2 has four, and 1.2 has three. A reader of the longest defence, where five moves are listed and the list is complete for that position, can take five as the maximum for 1.4. (This sentence about a reader is a prediction.)

   Six 1.4 moves, from Kb2, Rd4, Kf1, `8/8/8/8/3R4/8/1K6/5k2 w - - 0 1`, remembered state phase 1 at 1.1. The permitted moves are d4a4, d4b4, d4c4, d4d1, d4d2, and d4d3, all under 1.4. One permitted continuation, with Black's king named by the square it moves to:

   1. d4d1 {1.4} e2 2. d1c1 {1.2} d2 3. b2b1 {3.4} d3 4. c1c2 {3.1} d4 5. b1c1 {3.3} d3 6. c1d1 {3.4} d4 7. d1d2 {3.2} d5 8. c2c3 {3.2} d4 9. d2c2 {3.4} d5 10. c2d3 {3.2} d6 11. c3c4 {3.2} d5 12. d3c3 {3.4} d6 13. c3d4 {3.2} d7 14. c4c5 {3.2} d6 15. d4c4 {3.4} d7 16. c4d5 {3.2} d8 17. c5c6 {3.2} d7 18. d5c5 {3.4} d8 19. c5d6 {3.2} e8 20. c6c7 {3.2} d8 21. d6c6 {4.R3} e8 22. c7d7 {4.R1} f8 23. c6d6 {4.R4} e8 24. d6e6 {4.R4} f8 25. d7e7 {4.R1} g8 26. e7f7 {4.R1} h8 27. e6f6 {4.R4} g8 28. f6g6 {4.R2} h8 29. f7f8 {5.R1}.

   Four 2.2 moves, from Kc3, Rb2, Ka1, `8/8/8/8/8/2K5/1R6/k7 w - - 0 1`, phase 2 at 2.1. The cage is the invalid 2×2, so phase 2 applies, and the kings are not in opposition, so 2.1 does not. The permitted moves are b2b3, b2b4, b2c2, and b2d2. One continuation: 1. b2c2 {2.2} b1 2. c3b3 {4.R2} a1 3. c2c1 {5.R1}. Phase 3 contributes no move because the rook step already leaves a one-line cage.

   Three 1.2 moves, from Kb1, Rd2, Ke3, `8/8/8/8/8/4k3/3R4/1K6 w - - 0 1`, phase 1 at 1.1. The permitted moves are d2a2, d2b2, and d2c2. One continuation: 1. d2a2 {1.2} d3 2. a2c2 {3.1} d4 3. b1c1 {3.3} d3 4. c1d1 {3.4} d4 5. d1d2 {3.2} d5 6. c2c3 {3.2} d4 7. d2c2 {3.4} d5 8. c2d3 {3.2} d6 9. c3c4 {3.2} d5 10. d3c3 {3.4} d6 11. c3d4 {3.2} d7 12. c4c5 {3.2} d6 13. d4c4 {3.4} d7 14. c4d5 {3.2} d8 15. c5c6 {3.2} d7 16. d5c5 {3.4} d8 17. c5d6 {3.2} e8 18. c6c7 {3.2} d8 19. d6c6 {4.R3} e8 20. c7d7 {4.R1} f8 21. c6d6 {4.R4} e8 22. d6e6 {4.R4} f8 23. d7e7 {4.R1} g8 24. e7f7 {4.R1} h8 25. e6f6 {4.R4} g8 26. f6g6 {4.R2} h8 27. f7f8 {5.R1}.

2. Immediate mate when the kings share a rank, and the rook is not on that rank or the adjacent one, is missing. The file-opposition immediate mate is shown (Rd1), and both three-move manoeuvres are shown. From Kc1, Re4, Ka1, `8/8/8/8/4R3/8/8/k1K5 w - - 0 1`, rule 1.1 plays 1. e4a4, which is mate.

3. The three branches of 4.R4 and 4.F4 are all played, and the captions listed above describe most of them with one sentence. Game 1's prose and the longest defence's diagonal comment are the places that name the selecting condition. A short note on 3.Kd2 in `b4.pgn`, identifying the third branch, would separate it from 4.Kc3.

4. Phase length. The longest defence spends 29 White moves in phase 3 (moves 4–32) and two in phase 4 (moves 33–34). The measured maxima are 30 White moves in phase 3 and 12 in phase 4. Both maxima occur on permitted lines from Ka1, Rb1, Kc2, `8/8/8/8/8/8/2k5/KR6 w - - 0 1`. The phase-2 maximum of four is the corner line the two-reply game already plays. The phase-1 maximum of four is the prepared corner mate already written out under "Corner opposition after preparation" (1.Re2+ is 1.4, then three moves of 1.1). Ordinary connection, which is phase 1 without 1.1, takes at most two White moves, and the longest defence shows that case: Ra8 under 1.4, then Ra1 under 1.3.

The stalemate trap, both answers to 2.3, the edge mates on a1, h1, a8, and h8, and the change from each phase to the next are already shown.

## Explanation

The boilerplate quoted above would lead a reader to treat "stay outside the valid quarter cage and next to the rook" as the condition for every king approach in phase 4. The playing instructions use that condition for the diagonal branch. The first branch steps along the lock's rank or file, and the third branch steps onto the rook's line. Prediction: a player who has only the `rank.pgn`, `file.pgn`, `b3.pgn`, or `b4.pgn` comment would reject a legal first-branch or third-branch move that somehow failed the outside test, or would search for an outside square when the instruction has already named the destination. In the positions that actually arise, those moves do land outside the cage, so the games themselves still follow the instruction.

Suggested replacement for 14.Ke3 in `rank.pgn`, and the same shape for the other first-branch comments: "Our king on d3 already shares the rank of the lock square g3. Step one square along that rank to e3." Game 1 already uses that wording. For 3.Kd2 in `b4.pgn`: "Our king on d1 is not on the rank of b3 and not on the rook's rank. Step one square along the d-file to d2, onto the rook's rank."

A milder over-read, also a prediction: game 1 and game 2 say "Black attacks d4, so 3.2 supplies no move." In both positions d4 is the only shrink target within a king step, and it is attacked; c3 is a shrink target two steps away, so the king cannot move there either. The sentences are true for these positions. Read as a general rule, "an attack on one shrink target skips 3.2" would skip 3.2 in a position where the other target is a legal king move. The instruction skips 3.2 when the king has no legal move to either target.

Elsewhere the companion and the method document explain the same mechanism in the same way. Both say the pieces stay connected except during the corner mate and on the phase-5 mating move. That holds for every permitted game. The corner exception includes non-mating moves: the b1 line starts connected (Ka3, Rb2) and 1.Rc2 under 2.1 leaves the rook unguarded. Thirty-two non-mating 2.1 moves in the tree leave a previously connected rook unguarded. No connected position becomes disconnected under any other rule, except the mating move of phase 5. Both documents describe the 2×2 cage as invalid and as stalemate when it is Black's turn. Both give Rb2 after Re2+ Ka1 as stalemate, and the method then plays Re3 under 1.1. Both describe 3.2 as the cage disappearing until the rook step restores a smaller one. The companion's 36-move maximum matches the measurement. The method's length notes also match the tree and are not stated as simultaneous: ordinary connection at most two, phase 2 at most four, phase 3 at most 30, phase 4 at most 12, and mate within 50 (the longest game is 36). 2.3 occurs at most once, and after every such reply either a valid cage exists or 2.1 or 2.2 supplies the move. When 3.1 applies, the rook moves at most two squares. Phase-4 locks remembered at entry stay equal to the current one-line cage's locks for the whole phase.

The companion's statement that these examples explain the instructions and add no playing rule matches the way the games behave: every White move in them is a move the instructions already permit.
