# Explanations review: KQK knight follow

The reading of the playing instructions is the frozen `selector.py` (SHA-256 `be415946e32125a606132b8a464446b0f8509a8a58a3abdd3c6b7d08ddffc8c7`). Stage two did not produce a corrected selector. `reading.md` was not changed.

`method.md` from `04-written-material.zip` contains the definitions, the section "How to follow the instructions", and the playing instructions. Stripped of surrounding whitespace, that block is the same text as frozen `instructions.md`. The plan, the explanations, the examples, and the companion add no rule. Where they differ from the instructions, the instructions stand.

References in the new text to the island book and to removed measurement sections lead nowhere. That is expected and is not an entry below.

Positions cited here were checked with the frozen selector before they were written down. python-chess supplied legality, check, checkmate, and stalemate. It did not choose moves.

## 1. Recorded uncertainties

### Terms

**Guarded square, attacked square, free corner, knight distance, quarter cage, valid quarter cage, queen cage lock square, support mating square, mating square.** The explanations and the companion use these as the definitions and the table do. The corner-mate page starts from Kc6, Qd7, ka8 (`k7/3Q4/2K5/8/8/8/8/8 w - - 0 1`). The queen is on d7, a lock of a8, the support square is c6, and the mating square is b7. Phase zero plays only `d7b7`, rule 0.1, and the move is checkmate. The same board with memory `('rule', '4.1')` plays the same move under 4.1. That is the reading.

**Target cage.** Later captions use the definition: a valid quarter cage whose queen stands on a lock of its corner. Qg5, Qd2, Qb5, and Qd7 are called the target when the queen has just arrived on such a lock, and the selector agrees. The plan and the companion's opening paragraph also gloss the target as confinement to two neighbouring edge squares. That second use is part 4. It does not replace the definition.

**"Our".** "We play White's king and queen." The explanations and the companion say "our king" and "our queen" for White. In the guarded-build position (`2k5/8/2K5/8/8/8/3Q4/8 w - - 0 1`) the caption's "our king c6" is the White king. Same reading.

**Edge.** 1.2 says "off the edge" and "any edge square ... including a corner." 3.2 names ranks 1 and 8. 3.3 names the a-file and the h-file. The companion follows that. The queen on a1 in the 1.4 example is "on the edge and already in a corner," and the selector's moves are the other corners `a1a8` and `a1h1`, rule 1.4. A file next to Black's file, in the 2.2 examples, is the neighbouring file from the rule, which is a different phrase. No new definition of "edge" is offered. Same reading.

**Reachable.** Still undefined. The corner-finish caption uses it as a legal queen move: "From f4 it can reach g4." After 1.Qf4 Kh1 the selector's only move is `f4g4`, rule 3.1. The explanations do not discuss a position with two legal locks. The reading that both legal locks are returned is not contradicted and not given a new test.

**Supplies a candidate.** The companion uses "supplies" for a legal move the rule names. From Ka1, Qd1, kg7 (`8/6k1/8/8/8/8/8/K2Q4 w - - 0 1`), "2.1 supplies no move" and 2.2 is played. The selector's set is exactly Qd6, Qf1, and Qf3, all rule 2.2. The same fall-through is what the 3.5 captions mean by "No queen rule supplies a move," after which the king move is played. That is the chosen reading for an existence-if that matches nothing. A starred rule whose condition holds and whose named square is illegal is not shown. See wording point 2.

**The same quarter cage corner.** The complete game keeps corner a8 on 3.Qf2 and changes it from a8 to a1 on 5.Qe3. The captions say so, and the selector's cage corner does the same. No position with two valid quarter cages is offered. The quadrant sentence in the definition still says there is at most one.

**Exit state.** The companion describes the result of checking the next phase's entry. After Qg5 in the adjacent-line game, "proceeding to phase three leads on to phase four." After Qd7+ Kb8 in the guarded build, "phases two and three are skipped and phase four follows." The selector does that: the token is phase 2 or phase 3, the target is already there, and the next rule is 4.4 or 4.1. The exit paragraph is not turned into a second procedure in the positions the companion shows. The case that would separate the two readings of wording point 3 is not shown.

### Inferences

**A candidate is a legal move.** The examples describe Qg6, and f2 and g3, as stalemate, and the selector does not play them. From Ka1, Qg1, kh8, Qg6 is stalemate and the permitted moves are Qa7, Qg2, Qg3, Qg4, and Qg5. From the corner-finish position after 1.Qf4 Kh1, both `f4f2` and `f4g3` are legal and both are stalemate, and the selector plays `f4g4`, rule 3.1. Same reading. python-chess was used only for legality and the terminal test.

**A king instruction is one step.** Every king move in the 21 companion games is one square. The 4.3 caption says "one square straight off the edge, to e7," and the selector's only move from Ke8, Qd7, ka8 is `e8e7`, rule 4.3. Same reading.

**The safety "or" is the destination test written in the rule.** The guarded-build caption says Black's king attacks d7 and the White king guards it, so 1.1 permits Qd7+. The selector's only move is `d2d7`, rule 1.1. 1.2, 1.3, and 1.4 are not given a guard exception in the new text. Same reading.

**An existence-if that matches nothing does not supply a move; a missing name is a gap.** The companion shows the first half, as under "Supplies a candidate." It does not show a rule that names a cage or a square the position does not have. That gap reading is unchanged. Wording point 2.

**`expect` for 1.2 is either mate or a reply, on the rule's sentence.** The companion shows both outcomes the sentence names. With Kc2, Qd2, ka3, Qa5 is rule 1.2 and checkmate; the White king attacks b2 and b3, and the queen attacks b4. With Kb1, Qd7, kc3, Qh3 is one of eight 1.2 moves. After Kb4 the cage corner is a8 and the memory is `('phase', 2)`. After Kd2 there is no cage and the memory is `('rule', '1.1')`. No 1.2 move in the new text is stalemate. The open question in `reading.md`, whether every 1.2 candidate that can arise is mate or has a reply, is not settled. The instructions already name both outcomes. The examples agree with that sentence and add no survey.

**The halfmove clock and repetition are not consulted.** The companion says its examples use a zero half-move clock. It does not add a clock test. Same reading.

**Play starts at phase zero.** The corner-mate page says phase zero is checked first even though the target cage is already on the board. A fresh Kc3, Qb8, ka1 plays `b8b2`, rule 0.1. Same reading.

**The note under 1.3 and 1.4 is not a use-counter.** The explanations do not install one. They add a length sentence for the whole of phase one, recorded in part 2. No companion game plays 1.3 or 1.4 twice. No position is shown in which a second corner move is refused because it was used before. The absence of a counter stands.

**"Reachable" means a legal queen move to the lock, and both legal locks are returned.** The first half matches the corner-finish caption above. The second half is not exhibited. The two-move position under forced memory `('rule', '3.1')` is not in the new text.

**3.2 and 3.3 move to the other knight-distance square on the same file or rank, and the first supplying rule is the one used.** With Kf1, Qa2, kc3 the explanation says both Qe2 and Qd5 would reach knight distance, and 3.3 plays the inversion Qe2. Both moves are legal, both destinations are a knight leap from c3, and the selector returns only `a2e2`, rule 3.3. The complete game's 5.Qe3 is 3.2 along the file. The edge-file game's 1.Qc4 is 3.3 along the rank. The two rules are shown on separate positions. A queen in a corner has no valid quarter cage, so the companion has no cage in which 3.2 and 3.3 both apply. Same reading of "the other square" and of "the first rule."

**3.4 fixes its continuation when the queen moves.** The explanation says that after 1.Qc4 Ka7, Qb5 builds the target and Qc6 keeps phase three. From both Ka1, Qa4, kb6 and Kd3, Qa4, kb6 the selector plays only `a4c4`, rule 3.3. After Ka7 the memory is `('rule', '3.1')`, and 3.4 offers `c4b5` with token `('rule', '4.1')` and a target on a8, and `c4c6` with token `('rule', '3.1')` and no target. The edge-file game takes Qb5. The edge-file-follow game takes Qc6, and the caption says phase three continues with 3.1. After 2...Kb8 the selector's only move is `c6d7`, rule 3.4, token `('rule', '4.1')`, which is the companion's "play 3.Qd7." Same reading.

**Tied moves are all permitted. UCI order is not a chess choice.** The companion lists tied moves and says any of the permitted ones may be played. It does not mention UCI sorting. The sort remains an implementation detail of the selector. The instructions already say that any of several candidates may be chosen.

**The cage corner is recomputed from the board.** The inversion captions say the corner changes, and the follow captions say 3.4 keeps it. The complete game's 5.Qe3 and 8.Qd2 do that. Memory in the selector is only the resume point. Same reading.

**A mate token does not start phase zero again.** The corner-mate page says that reaching its board in phase four gives Qb7# under 4.1. The other-corner game ends with 5.Qb2#, rule 4.1, with the White king already on the support square c3. The explanations do not discuss calling the selector again after mate. That call stays outside play, as the reading says.

### Findings

**The conditional 3.1 continuation failure is not settled, and it is not retracted.** The explanations and the companion do not mention `8/8/8/8/1Q6/8/8/k1K5 w - - 0 1` (Qb4, Kc1, ka1). With memory `('rule', '3.1')` the selector still returns `b4d2`, rule 3.1, expect reply, token `('rule', '4.1')`, and that move is stalemate. The same board at phase zero still returns `b4b2`, rule 0.1, and that move is checkmate. The corner-finish example is a different position: after 1.Qf4 Kh1 the queen goes to g4 under 3.1, Black has the reply Kh2, and the target is created. The two further forced-memory boards in `reading.md` are also absent from the new text. Re-checked this stage: `8/8/8/8/8/8/8/k1KQ4` under `('rule', '3.1')` returns `d1d2`, stalemate; `8/8/8/8/8/8/8/k1K1Q3` returns both `e1b4` and `e1d2`, so the starred count fails, and `e1d2` is stalemate; `8/8/8/8/8/8/8/k1K2Q2` gaps on 3.5 because no cage is named. Phase zero on those boards does not play 3.1.

**The three readings that were not coded.** Wording points 1 and 3 below. Wording point 2 is only partly touched, and the starred-miss half is not.

**The five recorded games.** The companion adds 21 games. Every one ends in checkmate under the selector, with the printed rule selecting the move. That is further chess success on chosen lines. It does not replace the frozen measurement, and it does not close branches the companion does not play.

**Notes that are not filters.** The 3.1 note, "exactly one of the two queen cage lock squares, and this move creates the target cage," is not restated as a filter. The corner-finish position agrees with the note on that board: one legal lock, and the move creates the target. The forced-memory boards where the note fails are not discussed. The 1.3/1.4 note remains outside the playing instructions. The new length sentences are part 2. They are not move filters in the 21 games.

### Main wording points

**1. What squares 2.2 allows.** Settled the way the instructions were read. The explanation says that with Ka1, Qg1, kh8, rule 2.2 permits Qg2, Qg3, Qg4, and Qg5 on the neighbouring file and Qa7 on the adjacent rank. Qa7 from g1 lands on the rank next to Black by a diagonal. A reading that allows only a rook-like slide along a neighbouring rank or file does not include Qa7. The selector's set is exactly those five moves, all rule 2.2, and Qg5 builds the h8 target. The adjacent-line caption lists Qf3, Qf1, and Qd6. Qf3 from d1 lands on the file next to Black by a diagonal. The selector's set is exactly those three. The instructions already allow a destination on the neighbouring rank or file in any queen direction. The examples agree with that reading. They are not required to make the instruction say it.

**2. What happens when a condition holds and no legal square matches.** Settled in part, the way the instructions were read, for an existence-if that matches nothing. The adjacent-line game continues from an empty 2.1 into 2.2. The complete game, the interior game, and the longest game say that no queen rule supplies a move and then play 3.5. The other reading stops with a gap as soon as the condition holds and the move is illegal, and does not use a later rule. The new text does not take up that case. It does not discuss a starred rule that supplies two moves or none. The boards in the 3.1 finding are not in the explanations or the companion. The instructions stand on the chosen reading. The examples do not close the other one.

**3. Phase two's exit against 2.2's own continuation.** The positions the companion shows follow the chosen reading. The player obeys the rule's own continuation, and a later phase is skipped when its entry fails.

- Adjacent-line, move 2: Black's reply did not leave knight distance, so the caption continues with 2.1. 2.1 supplies nothing and 2.2 is used again. The selector's memory after 1.Qf3 Kh8 is `('rule', '2.1')`, and the moves are Qb7, Qg2, Qg3, and Qg4, all rule 2.2.
- Adjacent-line, move 3: Qg5 is knight distance and a lock. "Proceeding to phase three leads on to phase four." The only reply is Kh8. The next memory is `('phase', 3)` and the next move is Kb2, rule 4.4.
- Along the neighbouring file: Qg5 leaves the target before Black replies. After Kh7 the queen is at knight distance, phase three is skipped, and 2.Kb2 is rule 4.4.
- Guarded build: the target exists after Qd7+ Kb8, and 2.Qb7# is rule 4.1 from memory `('phase', 2)`.
- Longest game, move 3: "Phase two is skipped" because Qg2 is already at knight distance. The memory is still `('phase', 2)`, phase two's entry fails, and the move is Kb1, rule 3.5.

The other reading would go to phase four after a target-creating 2.1 or 2.2 move even when the reply left the queen off knight distance. No companion position shows that split. The lock-landing pattern recorded in `reading.md` did not contain one either. The shown positions agree with the chosen reading. They do not exhibit the other reading, and the instructions already give 2.2 its own continuation. The exit sentence adds no check for the player.

## 2. Added rules

**The plan's stopping condition.** The plan says: "Follow Black's king with queen moves to knight distance until Black is confined to two neighbouring edge squares." Phase three of the playing instructions is "follow at knight distance until the target cage is reached." The target is "a valid quarter cage with our queen on a queen cage lock square of its quarter cage corner."

The plan is labeled an informal overview. It still states a stopping condition the playing instructions do not use. The instructions stand.

Position: Ka1, Qg1, kh8 (`7k/8/8/8/8/8/8/K5Q1 w - - 0 1`), the start of the neighbouring-file example. Black is confined to h7 and h8. There is a valid cage on h8 and no target. The selector plays Qa7, Qg2, Qg3, Qg4, and Qg5, all rule 2.2. It does not mate and it does not pass to phase four.

A second position, during a follow: after 4.Qb4 in the edge-line-cage game, `8/8/k7/8/1Q6/8/8/1K6 b`. Black is confined to a6 and a7, the only reply is Ka7, the cage corner is a8, and there is no target. After Ka7 the memory is `('rule', '3.1')` and the only move is `b4b5`, rule 3.4. The follow has not stopped.

A separate placement check, recorded in part 4, found that every legal target position is confined to two orthogonally adjacent edge squares. The plan's "until" still fires earlier, on confinement that is not a target. The companion's own next paragraph says phase three runs "until the target cage," which is the instruction.

**Phase one "takes at most three White moves."** The playing instructions do not say this. Their note says that 1.3 and 1.4 are played at most once in total and that the next move builds. "At most three" counts a 1.2 in front of that pair and states a bound on the whole phase.

The interior game meets the sentence: 1.Qd8 is 1.2, 2.Qa8 is 1.3, and 3.Qa3 is 1.1. No companion game has a longer phase-one run. No move in these 21 games is refused by the bound. This review did not walk every legal start, so it does not say whether some other start is longer. No position in the companion shows the sentence rejecting a move the instructions permit.

**Phase two "takes at most three White moves, of which at most two use 2.2."** The playing instructions do not say this.

The adjacent-line game meets it: 1.Qf3 and 2.Qg4 are 2.2, and 3.Qg5 is 2.1. No companion game has more than three phase-two moves or more than two uses of 2.2. No move in these games is refused by the bound. Every legal start was not walked again. No position in the companion shows the sentence rejecting a move the instructions permit.

**Why 3.5 is reached.** The explanation says: "When 3.5 is reached, the queen is already at knight distance. Our king either occupies the intended diagonal follow square or would stand elsewhere in the resulting quarter cage, including on a wall." The playing instructions say to move the king outside the current cage when 3.5 is the first rule that supplies a move. They do not give this cause.

The queen-at-knight-distance half is true of every 3.5 position in the 21 games. The either-or is false of the longest game's move 3. See part 3. "On a wall" is part 4.

**"If you spot such a move, you can do both at once."** This permits a 1.1 move that builds the cage and is also at knight distance. Rule 1.1 already permits every safe queen move that builds a valid quarter cage, including one that is at knight distance and including one that is not. The next sentence of the explanation says that 1.1 also permits a build that does not reach knight distance. The guarded-build Qd7+ is a target and is not knight distance from Kb8 (d7 to b8 is not a knight leap). This sentence adds no restriction and no new move.

The companion's disclaimer that the examples add no playing rule does not remove the plan's stopping sentence or the two length sentences.

## 3. Contradictions

**Confinement against the target.** Quotations: the plan's item 2, quoted in part 2; the definition of the target cage, quoted there; and the companion opening, "Following, together with the edge and corner moves, reaches the target cage, where Black is confined to two neighbouring edge squares."

The plan's "until" is a different stopping condition. At `7k/8/8/8/8/8/8/K5Q1 w - - 0 1` the confinement already holds, there is no target, and the selector plays 2.2. At `8/8/k7/8/1Q6/8/8/1K6 b` the confinement holds during the follow, there is no target, and the next White move is Qb5, rule 3.4.

The companion sentence uses "where." A placement check of every legal White-to-move arrangement of the three pieces found 896 target positions, and all 896 confine Black to two orthogonally adjacent edge squares. The "where" clause matches that check. It is not the definition. The neighbouring-file start is confined and is not a target. The instructions' definition stands. Part 4 records the two uses of the term.

**The 3.5 cause against rule 3.4.** The explanation says that when 3.5 is reached the king occupies the intended diagonal follow square or would stand in the resulting quarter cage. Rule 3.4 supplies a move when the queen can move to knight distance while keeping a valid quarter cage with the same corner. If it cannot, 3.5 is the next rule.

Longest game, before move 3: Ka1, Qg2, ke3 (`8/8/8/8/8/4k3/6Q1/K7 w - - 4 3`), memory `('phase', 2)`. The queen is at knight distance. The king on a1 is not a knight leap from e3. The legal knight-distance queen moves include `g2d5` and `g2c2`. `g2d5` leaves a valid cage on h1, with the king outside that block and with no target. `g2c2` leaves a valid cage on h8, with the king outside and with no target. `g2g4` and `g2f1` leave no cage. The selector's only move is Kb1, rule 3.5, because no knight-distance move keeps corner a8. The king does not occupy a follow square, and it would not stand in the cages `g2d5` and `g2c2` produce. The explanation's cause does not hold on this position. The instructions stand: 3.4 asks for the same corner, and 3.5 moves the king outside the current cage.

The companion caption on that move states the same-corner reason and matches the instructions. The method document and the companion explain 3.5 differently. The companion is the one that matches the rule.

The checked geometric claims that agree with the selector are not contradictions. They include the 2×3 example (Kh8, Qc2, ka1 is stalemate; kb1 is check, with replies Ka1 and Kxc2; the queen attacks the same 23 squares in both positions), the 2.2 move lists, the cage sizes named in the captions the replay checked, and the Qa5 mate's coverage of b2, b3, and b4.

## 4. Undefined or inconsistent terms

**Wall.** The 3.5 explanation says "including on a wall." The interior caption says "A wall that keeps our king outside must run along the third rank." The definitions do not contain "wall." In both sentences it is an edge of the rectangle. The interior sentence was not checked by listing every queen destination. The selector finds no 1.1 move from Kd4, Qb6, kc2; the 1.2 moves are Qa5, Qa6, Qa7, Qb8, Qd8, and Qh6.

**Target cage, used in two ways.** The definition is the lock. Captions after Qg5, Qd2, Qb5, Qd7, and Qg4 use it that way, and the selector's target corner agrees. The plan's item 2 and the companion's "where Black is confined to two neighbouring edge squares" use the arrival as confinement. The lock use matches the definition. The confinement sentence does not define the term. Every legal target in the placement check is so confined, and some confined positions are not targets. The check was every legal placement of the White king, the White queen, and the Black king, White to move, with a zero halfmove clock and no castling or en passant: 144508 legal positions, 896 targets, 896 of them confined to two orthogonally adjacent edge squares. It is a check of that sentence. It is not a walk of the method's lines, and the replay program does not repeat it.

**Intended diagonal follow square.** Not defined. In the 3.5 explanation it is a square at knight distance to which the queen would move. On the longest game's move 3 the White king stands on none of those squares.

**Edge, invert, and knight distance.** Used as the definitions and the rule headings use them. An inversion "crosses Black's line and changes the cage corner." A follow under 3.4 "keeps the corner." The complete game's 5.Qe3 and the later follows match that geometry.
