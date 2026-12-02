# Explanations review

The frozen `selector.py` is the reading of the playing instructions. Stage two did not produce `selector-corrected.py`. The explanations, the examples, and the companion add no playing rule. Where they and the instructions differ, the instructions stand.

`method.md` repeats Definitions, How to follow the instructions, and Playing instructions. The new prose is the informal plan and the Explanations section, including its examples. The companion is reviewed move by move in `companion-review.md`. Positions below were run through `selector.py` on 2026-12-02.

## 1. Recorded uncertainties

### Terms

**Edge, off the edge, and corner.** The explanations and the companion use these as the reading does: the a-file, the h-file, rank 1, and rank 8, with corners a1, a8, h1, and h8. They do not add a definition. The reading stands.

**Neighbouring file and neighbouring rank.** Neither text redefines them. The companion's phase-zero games use the same neighbours as the manoeuvre: file a goes to file c, and rank 1 goes to rank 3.

**Knight's move.** The explanation says: "In 2.R2 the knight's-move shape has one intervening **rank**. In 2.F2 it has one intervening **file**." That is the reading: two by one, with the two along the cage axis. The 2.R2 example is White king a1, rook b2, Black king c4, FEN `8/8/8/8/2k5/8/1R6/K7 w - - 0 1`, memory rank play. The selector's only move is `b2h2`, rule 2.R2. One rank lies between b2 and c4, and the king step is two by one. This agrees with the reading. The instructions already say "a knight's move" and "one rank between them", so the explanation is not required for that reading.

**Make a half cage.** See wording point 1. The explanation does not define "make" beyond "built", and it does not discuss a move that stays on the rook's current line.

**Farther, when the distances are equal.** See wording point 3. The companion shows the other sentence, the off-board flip, and does not discuss equal distances.

**One square inward.** The 2.R7 example "already on the farthest square" is White king d1, rook a2, Black king e3, FEN `8/8/8/8/8/4k3/R7/3K4 w - - 0 1`, memory rank play. The only move is `a2b2`, one square along the rank. Game 1 move 14 is the same shape, `a7b7`. This is the orthogonal step the reading uses. The definition says inward is away from the named edge toward the interior and does not say orthogonal or diagonal. The example agrees with the reading. The instruction's own sentence still has to fix the step; the example is not part of the instructions.

**Playing direction for the rest of the game.** The explanation says the direction "is chosen on White's turn, after Black's reply if 1.1 built the half cage" and "stays fixed for the rest of the game." That is the reading. The trap paragraph also says the king "stays on c3 even though the rank cage has temporarily disappeared," and then gives the trap mate. That disappearance is the case the 2.R5 sentence already decides: if the rank cage is gone, play the trap. It does not say what to do when a cage disappears under some other rule. The reading still keeps the stored direction there. The explanations do not settle that wider case.

**Halfmove clock.** The opening assumption is already in the instruction text. The explanations do not turn it into a selection test.

**Defined terms.** Opposition, guarded, attacked, rank cage, file cage, half cage, depth, tightening, king approach square, and moving toward a square are used as defined. The depth sentence, "The rook's own line counts towards the depth. For example, a rook on rank 7 confining Black to rank 8 gives a rank cage of depth two," matches "including both." Game 1 after `h6h7` is that shape, and the caption's depth two matches the selector's depth. "Opposite sides" stays strict in the examples: a king on the rook's line is not counted as a cage.

### Inferences

1. **Making a cage by changing the coordinate.** Settled in the same direction as the reading, for the choice between the two kinds. Quote: "Rule 1.1 compares rank cages with other rank cages and file cages with other file cages. If both can be built, the player may choose either, even when their depths differ." The shared example FEN `8/8/k7/8/2K5/8/8/3R4 w - - 0 1` (Kc4, Rd1, Ka6) permits exactly `d1b1` and `d1d5` under rule 1.1. After `d1b1` the file cage has depth 2. After `d1d5` the rank cage has depth 4. The explanation does not mention a shuffle that preserves a cage. This position has no cage before the move, so it does not display that case. The instructions still have to decide "make" without this paragraph.

2. **A true condition with no legal move does not fall through.** Not settled. The explanations never discuss an empty candidate list or the sentence "use the first one that supplies a candidate."

3. **Equal waiting distance returns both squares.** Not settled. See wording point 3.

4. **The king approach square is absent when the first step would leave the board, so 2.R6 or 2.F6 does not apply.** Not settled. No example puts Black beside the rook with that step off the board.

5. **A legal 2.R4 or 2.F4 move that does not check is returned, and the next decision gaps.** Not settled. No example is of that shape.

6. **A legal 2.R5 or 2.F5 move that does not check still uses the cage-or-trap continuation.** Not settled. Every shown trap check does check.

7. **Inward is orthogonal.** Settled as in the term above, by example, and the instructions still have to stand without the example.

8. **Check, checkmate, and stalemate come from the chess library and do not choose a different move.** Not discussed.

9. **A stated mate that is not mate, and a reply-rule that ends the game, are still returned.** Not settled. Findings A and B are not mentioned.

10. **A starred rule with several moves returns all of them, and a starred rule with none returns an empty list.** Not settled. Finding C is not mentioned.

11. **Both phase-two directions are separate results.** The explanation says that when both cages exist either direction may be chosen. It does not discuss a gap beside a move list. The both-cages position below returns two moves and no gap.

12. **Start memory is empty and the phase is recomputed.** The examples in "Phases zero and one" match `start_memory`. The rank and file examples say "Following rank instructions" or "Following file instructions," which is stored direction, not a fresh start.

13. **The halfmove clock, the fifty-move claim, and castling rights do not add or remove moves.** Not discussed in the explanations. The opening assumption was already in the instruction text.

14. **Wrong material, the wrong side to move, and unrecognized memory are gaps.** Not discussed.

15. **The far edge has no tie.** Not discussed. The examples that name a far edge have one.

16. **UCI order is presentation.** Not discussed.

### Findings

**A1, 1.1 stalemate.** Not settled. FEN `8/8/8/8/8/8/2R5/k1K5 w - - 0 1`, memory `('p1', '1.1')`, still returns `c2b2`, and that move is stalemate. The companion's "stalemate prevention" game is a different position: phase zero moves the rook up instead of along rank 2. See `companion-review.md`.

**A2, 1.2 checkmate, and the 1.2 stalemate on the neighbouring FEN.** Not settled. Neither text discusses a phase-one move that ends the game.

**A3, 2.R3 and 2.F3 stalemate under a stored direction.** Not settled. The 2.R3 example is a different square: FEN `8/8/8/8/8/2k5/1R6/K7 w - - 0 1`. Under rank play the only move is `b2h2`, and it is not stalemate. The White king on a1 is adjacent to the rook on b2, and Black's king on c3 attacks the rook, so the heading "evade even when our king guards the rook" fits this position.

**B1 and B2, an edge check that is not mate.** Not settled. The explanation's own edge examples are mates: `3k4/R7/3K4/8/8/8/8/8 w - - 0 1` plays `a7a8`, and `8/8/8/8/5K1k/8/8/6R1 w - - 0 1` plays `g1h1`. The companion repeats the general claim that an edge opposition check is mate. B1 is still `b4b1` from `8/8/8/8/1R6/8/8/k1K5 w - - 0 1` under rank play, with `expect` mate, and Black has a legal move. The texts agree with the instruction sentence. They do not restrict it to positions that still have the cage.

**C1, two squares at 0.1 step 2.** Not settled. FEN `8/8/8/8/2RK1k2/8/8/8 w - - 0 1`, memory `('man', '0.1', 2)`, still returns `c4c5` and `c4c3`, both marked as exactly one move. A check of the phase-zero entry positions is in the companion review: none of those lines reaches a step with two squares.

**C2, 2.R4 applies and has no move.** Not settled. FEN `8/8/8/8/8/8/8/k1KR4 w - - 0 1` under rank play still returns no move.

**C3, 2.R7 applies and the inward square is occupied.** Not settled. FEN `8/8/8/8/8/8/8/k5KR w - - 0 1` under rank play still returns no move.

**D1, phase two with neither cage.** Not settled. FEN `8/8/8/8/3R4/4k3/8/4K3 w - - 0 1`, memory `('p2',)`, is still the gap `Select rank or file`. The explanation's direction paragraph assumes a rank cage, a file cage, or both.

**D2, 2.R4's move does not check.** Not settled. FEN `R7/8/8/8/2K1k3/8/8/8 w - - 0 1` under rank play still returns `a8a4` with the unspecified continuation.

**E, competing readings not implemented.** The explanations agree with returning both cage kinds when the depths differ, which is the reading that was implemented. They do not take up fall-through on an empty legal set, a preserving shuffle, an equal-distance gap, or a gap when the approach square's first step leaves the board.

### Main wording points

**1. What it is to make a half cage.** The explanation settles the comparison the way the reading did: within each kind, and either kind even when the depths differ. The position is the FEN in inference 1, with both moves permitted. It does not settle whether a move that keeps the rook's coordinate also "makes" a cage. The word "built" leans toward a cage that the move creates. The instructions have to stand on "make" without that paragraph.

**2. A condition that holds, and a move that is not legal.** Not settled. No explanation discusses an empty move from a rule whose condition holds.

**3. "Farther", when the distances are equal.** Not settled. The companion does show the off-board sentence. With Ka3, Rb8, Ka1, FEN `1R6/8/8/8/8/K7/8/k7 w - - 0 1`, the selector plays `b8c8` (0.1 step 1). After `Kb1` the only step-2 move is `c8c7`. That is "if that would leave the board, move it one square the other way," and the distances there are not equal. The equal-distance position in finding C1 is untouched.

## 2. Added rules

One sentence states a continuation the playing instructions do not give for every move of the line it has just named.

Explanation: "With our king on c4 and rook on c5 against Black's king on b2, our king blocks Rc3. One permitted preparation is **1.Rc8 Kc1 2.Rh8 Kd2 3.Rh3**. After each preparation, play resumes at 1.1."

Instructions, rule 1.2 and rule 1.3: "Then after any Black move, continue with 1.1." Rule 1.1: "Then after any Black move, proceed to phase two."

Position: FEN `8/8/8/2R5/2K5/8/1k6/8 w - - 0 1` (Kc4, Rc5, Kb2).

- `c5c8` is rule 1.2. The full set is `c5a5`, `c5c8`, and `c5h5`. After `Kc1` the memory resumes at 1.1.
- `c8h8` is rule 1.3. `c8a8` is also permitted. After `Kd2` the memory resumes at 1.1.
- `h8h3` is the only rule 1.1 move. The selector then proceeds to phase two. It does not resume at 1.1.

Read as applying to each of the three White moves, the last sentence differs from rule 1.1 on the position before `Rh3`. Read as applying only to the edge and corner moves, it matches rules 1.2 and 1.3, and the third move is the 1.1 move itself. The paragraph calls the whole line "one permitted preparation" and then says "after each preparation."

The other new sentences that were checked against a position restate a definition or a playing rule. No position was found where they permit or forbid a move the instructions do not. That includes phase zero taking priority while a cage exists, the within-type comparison at 1.1, the guard exception, the fixed direction, the knight's-move shape at 2.R2 and 2.F2, and the trap branch after 2.R5. The informal plan is marked as an overview and does not name a move. It is taken up in part 4.

## 3. Contradictions

**The preparation line and rule 1.1.** Quotations and position in part 2. The companion's annotated game of this same start, `krk-half-illustrated-rank.pgn`, labels 3.Rh3 as 1.1 and says that after Black's reply White chooses rank play. That game matches the selector. The method explanation is the text that can be read the other way.

**Two headings for one 1.1 position.** Both "choose the smallest rank cage" and "choose the smallest file cage" use FEN `8/8/k7/8/2K5/8/8/3R4 w - - 0 1` and both say White may play Rb1 or Rd5. The selector's set is exactly those two moves, both under 1.1. The bodies match the instructions. The headings name one cage each for a position whose permitted set contains both. The companion later assigns them: "Rb1 or Rd5, the smallest file and rank cages respectively." Those depths are 2 and 4.

No other example move-set differs from the selector under the memory the example states. Each "Phases zero and one" example matches `start_memory`, and each rank or file example matches that stored direction. The 2.R3 and 2.F3 examples are the same FEN, `8/8/8/8/8/2k5/1R6/K7 w - - 0 1`. Under rank play the only move is `b2h2`. Under file play the only move is `b2b8`. A fresh start permits both, because both cages exist. The examples say which instructions to follow, so each listed set is the full set for that memory.

## 4. Undefined or inconsistent terms

**Preparation.** The explanations use this word for the line Rc8, Rh8, Rh3. It is not in the definitions. The line mixes rule 1.2, rule 1.3, and rule 1.1. That mix is what makes "after each preparation" hard to apply. See part 2.

**Plan of play.** This section is not in the frozen instruction text. It says: "This plan is an informal overview; the playing instructions follow under Playing instructions. 1. Build a half cage. 2. Shrink it until mate." Phase zero is absent from those two steps. At FEN `8/8/8/8/8/8/1R6/k1K5 w - - 0 1` a file cage already exists, and the selector's move is `b2b3`, rule 0.2 step 1. The overview does not mention that move. The paragraph says the playing instructions follow, so it does not replace them.

**Fence.** The companion defines it: "A rook fence (the rook's rank or file, which bounds the half cage)." That is the rook's line in the cage definition. Later captions use "fence" for that line. They do not give it a second meaning.

**Far side and our king's side.** The short trap games use these without a definition. In each of those four games the checked replies match the words: a reply on the far side leaves a smaller cage, and a reply on White's king's side leaves no cage of that kind. They are not a second definition of a half cage.

**Smallest rank cage and smallest file cage.** Used in the duplicated headings of part 3 for one position. The move lists are the same. The companion's "respectively" matches the depths.

No explanation or companion passage was found that uses opposition, depth, guarded, attacked, tightening, or the king approach square differently from the definitions. The approach examples that name a square, including the diagonal, file, and rank steps in the 2.R6 and 2.F6 examples, match the two-step definition under the stated direction.

## Wording proposals

These are separate from the findings.

- In the preparation paragraph, end the line at Rh3 and say that Rc8 and Rh8 resume at 1.1, and that Rh3 is the 1.1 move and proceeds to phase two.
- Give the two 1.1 headings one shared heading, and say which move builds which cage.
- Add phase zero to the informal plan as the case that is checked before building or shrinking.
