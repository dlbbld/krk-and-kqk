# Open findings from the independent reviews

Working document, started 2026-11-29. It lists the weighty findings of the last instruction-first and high-level reviews that are not settled, with Daniel's remarks. It is not a decision record and nothing in it is adopted. Daniel discusses the points with Codex. Remove an entry when it is settled.

"Measured" means a one-off calculation on the program's exported graph, runtime source identity `188249e2f85ea5e6`. These figures are not recorded as evidence.

## KRK half-board

Reviews: [Grok](../../decisions/grok-krk-half-review-2026-11-18.md) · [Gemini](../../decisions/gemini-krk-half-review-2026-11-18.md) · [instructions](../../docs/methods/krk-half-board-method.md)

### King approach square (2.R6 and 2.F6)

- **Finding.** Both reviewers found the king approach square hard to construct. It is built in two steps and determined anew on every turn.
- **Daniel, 2026-11-29.** He agrees that it is difficult to play. From far the exact square may not matter yet. His idea: from far, move our king towards Black's king's file, and step diagonally only when it enters the rank next to the rook's rank. That would be two rules in place of one. The king approach is a core element of the method, and the method book should give it much more weight; that task is in the task list.
- **Example (rank play).** From `8/5k2/R7/8/8/8/8/1K6 w - - 0 1` the method plays the line below. The program plays the same moves.

  | White | Black | King approach square after Black's move |
  | --- | --- | --- |
  | Start: Kb1, Ra6 against Kf7 | | e5 |
  | 1.Kc2 | Ke7 | d5 |
  | 2.Kd3 | Kd7 | e5 |
  | 3.Ke4 | Kc7 | d5 |
  | 4.Kd5 | | reached |

  The square changes sides each time Black's king crosses between files d and e. In this game the zigzag costs no move: Kc2, Kd3, Kd4, Kd5 also takes four.
- **Not measured.** Daniel's idea.

### Check with mate trap (2.R5 and 2.F5)

- **Finding.** Gemini counted four conditions to check at once, with fixed file letters. Both reviewers predicted mistakes around the check and its second move.
- **Daniel, 2026-11-29.** The rule stays. The wording is complicated, but the rule is easier to play than it reads.
- **Recorded figures.** Without the rule the longest game is 47 White moves in place of 37, and the mean is 21.98 in place of 18.14.
- **Open.** Whether the wording can be made simpler.

### Finding the smallest half cage (1.1)

- **Finding.** Gemini rated the search “Moderate to High”: up to 14 rook squares, each checked for attack or guard and for the depth it leaves. Grok called the depth comparison “a real calculation”.
- **Daniel, 2026-11-29.** A human finds the smallest cage easily by looking at the board.
- **Fact.** At most one rook move makes the smallest rank cage and at most one makes the smallest file cage. The instructions say so only in the explanations.
- **Open.** Whether the rule or a note should help the player find the move.

### Load of phase two

- **Finding.** Gemini rated the load of phase two “Very High to Overwhelming”, Grok “High”.
- **Daniel, 2026-11-29.** He agrees. Can phase two be divided into two phases? He does not know yet.
- **Done.** The sentence about an average club player is removed from the introductions of all three article methods.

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
- **Measured hints for 2.3.** “The square that gives no check” picks the worse move in 368 positions and the better one in 352. “Towards the centre” decides 456 of the 1,080 two-move positions and is right in 448 of them.
- **Recorded.** The [potential improvements record](../../decisions/experiments-not-adopted-2026-11-23-to-25.md) holds the measured tie-breaks. For 1.4, preferring the smallest rectangle brings the mean from 24.91 to 22.69.
- **Claude's view.** 2.3 should stay free. In 1.4 the rule should stay free too; the question is whether a non-binding note tells the player which square is usually better.

### Smallest valid quarter cage in 3.1

- **Finding.** Grok called phase three the heaviest calculation, including “the size of the cage for each guarded rook move”. Gemini read 3.1 as picking the smallest area among the guarded rook moves.
- **Daniel, 2026-11-29.** “The smallest such valid quarter cage” puts quite a burden on the player. But the shrink always takes one or two files, or one or two ranks. Can that be worked into the rule?
- **Measured.** Daniel's statement holds. 3.1 is played at 6,720 positions. It always permits exactly one move. The rook moves one square in 4,320 positions and two squares in 2,400, always to a square our king guards.
- **In the explanations now.** A shrink that keeps the same corner is possible along one line only; move as far as possible along it; a guarded square may be one or two squares away.

### The four cases of 3.3 King waiting move

- **Finding.** Grok called the four cases of 3.3 the hardest text of the method.
- **Daniel, 2026-11-29.** He agrees. The rule is the core of how our king gets onto a king shrink target. Two ideas. First, exchange 3.3 and 3.4, so that the approach comes first with its own condition: our king is diagonally next to the rook. Second, divide the four cases into four rules: king waiting move to Black's king's file, away from Black's king's file, to Black's king's rank, away from Black's king's rank. He asks whether that is better or worse.
- **Measured.** Seen from the rook, with the quarter cage's corner ahead:

  | Rule | Positions | Our king | Black's king |
  | --- | ---: | --- | --- |
  | 3.2 | 1,440 | next to one king shrink target | does not attack that target |
  | 3.3 | 480 | next to one king shrink target | diagonally next to the rook, attacking both targets |
  | 3.4 | 1,600 | diagonally next to the rook, on the side away from the cage; next to neither target | |

  So 3.4 is played exactly when our king is next to neither king shrink target, and the two rules can be exchanged without changing a move.
- **Measured, 3.3.** The four cases are one movement. Our king stands on one of the two squares outside the cage that are next to both the rook and the target, and steps to the other one. The sentence “move our king one square along its rank or file, so that it is again next to the rook and next to that king shrink target” names exactly one square at all 480 positions, and it is the move the program plays.
- **Example.** Kb1, Ra2 against Kb3. The king shrink targets are b2 and a3. Our king is next to b2, which Black's king attacks. The present rule: the kings share a file, so our king moves along its rank onto the rook's file, **Ka1**. The one-sentence reading: a1 is the other square next to both the rook on a2 and the target b2. From Ka1, Ra2 against Kb3 both readings give **Kb1**.
- **Daniel's second idea, 2026-11-29.** Describe the play by the opposition, in two parts. If the kings are in opposition, move our king out of opposition to the square guarded by the rook outside the cage. Otherwise, move our king into opposition.
- **Measured for it.** “Opposition” is already a defined word of the quarter-board instructions.

  | At the 480 positions of 3.3 | Positions | Reading | Result |
  | --- | ---: | --- | --- |
  | Kings not in opposition | 240 | move our king into opposition | exactly one legal move, the program's move |
  | Kings in opposition | 240 | move our king to a square next to the rook | exactly one legal move, the program's move |
  | Kings in opposition | 240 | move our king onto the rook's file or rank (“guarded by the rook”) | two legal moves in 192 positions |

  So the second part needs “next to the rook”. Example: Kc2, Rb3 against Kc4, kings in opposition on the c-file. Kb2 and Kb1 both stand on the rook's file; only Kb2 is next to the rook, and the program plays **Kb2**. From Kb2, Rb3 against Kc4 the kings are not in opposition, and **Kc2** is the only move into opposition.
- **Claude's view.** The exchange of 3.3 and 3.4 is sound. Four rules would bring phase three from four rules to seven, each with the same entry condition, and the names need working out. Daniel's opposition reading is the best of the three wordings: two short parts, a word the instructions already define, and a pattern a chess player sees at once. The one sentence above also works, but it describes squares where the opposition reading describes the idea.

## Not yet discussed with Daniel

From Claude's reading of the reviews at commit `cb89e6af`. Not rechecked against later changes to the instructions.

- **KRK quarter-board.** The counting in step 1 of the corner mating task. “Attacked by Black's king” is not defined, while the explanations also say that Black guards a square.
- **KQK Knight Follow.** The search that precedes rule 1.2. The remembered point at which play resumes. “Build” is not defined. The exit state of phase two has a second “in which”.
- **KQK Knight Follow, two measurements by Claude.** Both are isolated experiments, not adopted and not recorded.

  | Experiment | Longest | Mean | Starts that get shorter |
  | --- | ---: | ---: | ---: |
  | Program as it is | 31 | 14.382788496 | |
  | 1.1 prefers a candidate at knight distance (Gemini's preference) | 31 | 12.890054530 | 34,816, by up to 17 moves |
  | Corner mate checked on every turn | 31 | 14.370277078 | 1,280, by up to 2 moves |

  No start gets longer in either experiment.
