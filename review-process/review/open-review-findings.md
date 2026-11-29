# Open findings from the independent reviews

Working document, started 2026-11-29. It lists the weighty findings of the last instruction-first and high-level reviews that are not settled, with Daniel's remarks. It is not a decision record and nothing in it is adopted. Daniel discusses the points with Codex. Remove an entry when it is settled.

"Measured" means a one-off calculation on the program's exported graph, runtime source identity `188249e2f85ea5e6`. These figures are not recorded as evidence.

## KRK half-board

Reviews: [Grok](../../decisions/grok-krk-half-review-2026-11-18.md) · [Gemini](../../decisions/gemini-krk-half-review-2026-11-18.md) · [instructions](../../docs/methods/krk-half-board-method.md)

### Finding the smallest half cage (1.1)

- **Finding.** Gemini rated the search “Moderate to High”: up to 14 rook squares, each checked for attack or guard and for the depth it leaves. Grok called the depth comparison “a real calculation”.
- **Daniel, 2026-11-29.** A human finds the smallest cage easily by looking at the board.
- **Fact.** At most one rook move makes the smallest rank cage and at most one makes the smallest file cage. The instructions say so only in the explanations.
- **Open.** Whether the rule or a note should help the player find the move.

## KRK quarter-board

Reviews: [Grok](../../decisions/grok-krk-quarter-review-2026-11-18.md) · [Gemini](../../decisions/gemini-krk-quarter-review-2026-11-18.md) · [instructions](../../docs/methods/krk-quarter-board-method.md)

### Free choices in 1.4 and 2.3

- **Finding.** Gemini, RA-F5: permitted moves lead to different game lengths. Its example: Kc7, Rd7 against Ka8, where 1.Rd6 mates by move 3 and 1.Rd8+ can take 14 moves.
- **Daniel, 2026-11-29.** A free choice is good for the player.
- **Measured.** “Difference” is the longest game after the worst permitted move minus the longest game after the best one.

  | | 1.4 Prepare the connection | 2.3 Step the rook off the shared line |
  | --- | ---: | ---: |
  | Positions where the rule is played | 73,248 | 1,312 |
  | Moves permitted | 2 to 6 in all but 8 positions | 1 or 2 |
  | Mean difference | 6.5 moves | 5.9 moves |
  | Largest difference | 26 moves | 15 moves |

  Largest difference in 1.4: Kc2, Re4 against Ka3, where Rc4 mates within 5 moves and Re1 can take 31. In 2.3: Kb2, Rb1 against Ka4, where Rc1 mates within 17 moves and Ra1+ can take 32.
- **Measured hints, 2026-11-30.** “Loss” is the longest game after the worst move the hint still permits, minus the longest game after the best permitted move, averaged over all states where the rule is played. “Right” and “wrong” count the states where the choice matters: the hint keeps only best moves, or only worst ones.

  | Rule and hint | Mean loss | Largest loss | Right | Wrong |
  | --- | ---: | ---: | ---: | ---: |
  | 2.3, no hint | 5.93 | 15 | | |
  | 2.3, the square nearer the middle of the board | 0.01 | 1 | 1,072 of 1,080 | 8 |
  | 2.3, the square that gives no check | 3.54 | 15 | 352 | 368 |
  | 1.4, no hint | 6.46 | 26 | | |
  | 1.4, the smallest block between the rook's new square and Black's corner | 1.16 | 19 | 44,356 of 64,588 | 4,856 |
  | 1.4, the same block by files plus ranks | 1.42 | 21 | 41,972 | 4,368 |
  | 1.4, the rook nearest to Black's king, not on its rank or file | 3.16 | 23 | 21,756 | 2,900 |
  | 1.4, the shortest rook move | 3.85 | 23 | 16,380 | 14,560 |

  In 2.3 the two squares lie on either side of the line our king and rook share. “Nearer the middle” compares them along the direction of the step: with Kb2 and Rb1 the squares are a1 and c1, and c1 is nearer the middle. The eight exceptions cost one move each, for example Kd3, Rd4 against Kc1: Rc4+ mates within 10, Re4 within 11. An earlier note here said “towards the centre” decides only 456 positions; that measured the distance to the centre in both directions at once and is superseded.

  In 1.4 a square on Black's king's rank or file counts as the largest block. The block ignores where our king stands. No tested hint is right throughout: with Kc1 and Ra3 against Ke1 the smallest block is Rd3, which can take 29 moves, while Ra2 mates within 10.
- **Recorded.** The [potential improvements record](../../decisions/experiments-not-adopted-2026-11-23-to-25.md) holds the measured tie-breaks. For 1.4, preferring the smallest rectangle brings the mean from 24.91 to 22.69.
- **Claude's view, 2026-11-30.** For 2.3 there is a general rule: the square nearer the middle of the board. For 1.4 there is none; the smallest block is the best simple hint and still fails in about one state in thirteen.

### Smallest valid quarter cage in 3.1

- **Finding.** Grok called phase three the heaviest calculation, including “the size of the cage for each guarded rook move”. Gemini read 3.1 as picking the smallest area among the guarded rook moves.
- **Daniel, 2026-11-29.** “The smallest such valid quarter cage” puts quite a burden on the player. But the shrink always takes one or two files, or one or two ranks. Can that be worked into the rule?
- **Measured.** Daniel's statement holds. 3.1 is played at 6,720 positions. It always permits exactly one move. The rook moves one square in 4,320 positions and two squares in 2,400, always to a square our king guards.
- **In the explanations now.** A shrink that keeps the same corner is possible along one line only; move as far as possible along it; a guarded square may be one or two squares away.

## KQK Knight Follow

Reviews: [Grok](../../decisions/grok-kqk-knight-follow-review-2026-11-26.md) · [Gemini](../../decisions/gemini-kqk-knight-follow-strict-2026-11-26.md) · [instructions](../../docs/methods/kqk-knight-follow-method.md)

### Remembering where to resume

- **Finding.** Grok: the only fact to remember between moves is one pointer, enter a phase or resume at a rule. A player who forgets it and starts again at phase zero will sometimes play another rule. Gemini: “continue with” resumes at a rule, “proceed to” checks a phase's entry condition.
- **Daniel, 2026-11-29.** The instructions say often enough that phases go forward only. What does a player lose who starts again at an earlier phase? Measure it.
- **Measured, isolated experiment.** On the program as it is, which still follows the phase-one and phase-four rules from before 2026-11-28. Play reaches 195,172 combinations of position and remembered place. In 144,508 of them a fresh reading from phase zero gives the same place. The other 50,664:

  | A fresh reading from phase zero | States | |
  | --- | ---: | --- |
  | permits the same moves | 50,120 | in 14,504 of them under another rule name, 2.1 where the method says 3.4 Follow |
  | permits other moves, same longest game | 8 | |
  | is one move longer | 408 | Black's king has stepped into a corner in phase three: the method plays 3.1 Corner finish, the fresh reading plays 2.2 |
  | is shorter, by up to 4 moves | 128 | the fresh reading finds the 0.1 corner mate |
  | loses the mate | 0 | |

  Example of the one move: Ka1, Qe3 against Kh1. The method plays Qe2 under 3.1 and mates within 7 moves. A fresh reading permits Qd2, Qe2 or Qg5 under 2.2 and can take 8.
- **Measured, whole games.** The longest game stays 31 in every case below, and no start loses the mate.

  | Player | Longest | Mean | Starts longer | Starts shorter |
  | --- | ---: | ---: | ---: | ---: |
  | follows the method | 31 | 14.382788496 | | |
  | starts again once, at any moment, from phase zero, one, two or three | 31 | | | |
  | reads from phase zero on every move | 31 | 14.370277078 | 0 | 1,280 |
  | follows or reads from phase zero, the worse of the two on every move | 31 | 14.382788496 | 0 | 0 |

## Starting again at an earlier phase, all three methods

Daniel asked on 2026-11-29 what a player loses who forgets the place and reads the instructions again from the top. Measured as an isolated experiment on the programs as they are, runtime source identity `188249e2f85ea5e6`. “State” is a position together with the place the player remembers. Every figure counts the worst permitted move and the worst reply.

| | KQK Knight Follow | KRK half-board | KRK quarter-board |
| --- | ---: | ---: | ---: |
| States reached in play | 195,172 | 242,840 | 176,672 |
| A fresh reading gives another place | 50,664 | 67,672 | 1,504 |
| … and permits the same moves | 50,120 | 52,792 | 1,440 |
| … other moves, same longest game | 8 | 7,120 | 0 |
| … a longer game | 408, by 1 move | 7,760, by up to 32 | 64, by up to 22 |
| … a shorter game | 128, by up to 4 | 0 | 0 |
| … loses the mate | 0 | 0 | 0 |
| Longest game, following the method | 31 | 37 | 36 |
| Longest game with one restart at the worst moment | 31 | 42 | 38 |
| Restarts at the worst moments that still stay within 50 moves | any number | 3 (48 moves) | 7 (50 moves) |
| Reading from the top on every move | mates, longest 31 | can repeat a position | can repeat a position |
| Reading from the top at any moment and any number of times, but never inside a manoeuvre | mates, longest 31 | mates, longest 40 | mates, longest 36 |
| Going back to any earlier phase at any moment and any number of times, never inside a manoeuvre, half-board direction kept in mind | mates, longest 31 | mates, longest 37, same moves | mates, longest 36, same moves |

**KRK half-board, where a restart costs moves.**

| What was forgotten | States | Longer by up to | Example |
| --- | ---: | ---: | --- |
| The playing direction, when both half cages exist | 7,336 | 23 | Kg8, Rb7 against Ka5: 10 moves in the remembered direction, 33 if the other is chosen |
| The running mate-trap manoeuvre of 2.R5 or 2.F5 | 320 | 32 | Kc8, Rd6 against Ka7: 2 moves, 34 after a fresh reading |
| Step 2 or 3 of phase zero | 104 | 32 | Kf8, Re6 against Kh7: 2 moves, 34 after a fresh reading |

In the 320 mate-trap states the half cage is gone, so the rules of phase two alone supply no move: a player who forgets the manoeuvre has to read from the top. A player who keeps every manoeuvre in mind and only chooses the direction anew on every move still mates from every start, in at most 40 moves, mean 18.4312.

Each further restart can cost three moves: 42, 45, 48, then 51 with four restarts, in 52 starts. Example of the repetition when the place is lost on every move, rank play: Kf5, Rb8 against Kg7. **1.Rb6** (1.1) **Kh7 2.Rb7+** (2.R5 Check with mate trap) **Kh6**, and a fresh reading finds no half cage and permits **3.Rb8** (1.2 Reach the edge) **Kg7**, the starting position. The method plays the rook waiting move of the manoeuvre at move 3.

**KRK quarter-board, where a restart costs moves.** The program keeps no phase in mind at all; it reads the phase from the position on every move. It remembers only the step of a running manoeuvre.

| What was forgotten | States | Result |
| --- | ---: | --- |
| The rook step of 3.2 | 1,392 | same move |
| The rare corner start mate, same move | 48 | same move |
| The rare corner start mate, other move | 56 | longer by up to 22: Kf8, Rd6 against Kh7, 2 moves, 24 after a fresh reading |
| The mating move of 5.R2 or 5.F2 | 8 | longer by 2 |

Each restart can cost two moves: 38, 40, 42, up to 50 with seven restarts and 52 with eight. Example of the repetition: Kf8, Rb8 against Kh8. **1.Rb6** (rare corner start mate, step 1) **Kh7**, and a fresh reading permits **2.Rb8** (1.4 Prepare the connection) **Kh8**, the starting position.

**In the books since 2026-11-29.** Each island book closes with “If you lose your place”: go back to any earlier part of the playing guide or read it from the top, but never in the middle of a manoeuvre, and in the half-board method keep the cage direction. The quarter-board instructions and book now say “rare corner start mate” where they said “corner mating task” and “rare corner start”, and rules 1.1 and 2.1 are named “Rare corner start”; in the half-board instructions phase zero is “rare corner start” and rules 0.1 and 0.2 are “Kings sharing a file” and “Kings sharing a rank”. The program, the paper, the proof notes, the companions, the example games and the checkers that read these names still use the earlier ones. The figures in those tips are the ones above. They are not recorded as evidence, and the Knight Follow figures come from the program with the earlier phase-one rules, while its book already describes the new ones.

## Not yet discussed with Daniel

From Claude's reading of the reviews at commit `cb89e6af`. Not rechecked against later changes to the instructions.

- **KRK quarter-board.** The explanations say twice that Black “guards” a king shrink target, where the instructions otherwise say that Black's king attacks a square.
- **KQK Knight Follow.** The search that precedes rule 1.2. “Build” is not defined. The exit state of phase two has a second “in which”.
- **KQK Knight Follow, two measurements by Claude.** Both are isolated experiments, not adopted and not recorded.

  | Experiment | Longest | Mean | Starts that get shorter |
  | --- | ---: | ---: | ---: |
  | Program as it is | 31 | 14.382788496 | |
  | 1.1 prefers a candidate at knight distance (Gemini's preference) | 31 | 12.890054530 | 34,816, by up to 17 moves |
  | Corner mate checked on every turn | 31 | 14.370277078 | 1,280, by up to 2 moves |

  No start gets longer in either experiment.
