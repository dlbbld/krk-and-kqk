# Text gaps

The definitions and the playing instructions were enough to decide every move the program returns. The explanations, the worked examples, and the companion were used as checks after the rules were implemented. They did not settle a choice the instructions had left open. Where a companion comment describes a rule more loosely than the instruction, the program follows the instruction. Those comments are listed in `companion-review.md`.

## 1. Needed help

None. No point in the implementation required the explanations, the examples, or the companion to decide what a rule means or which moves it permits.

The worked examples were replayed after the rules were written. Each permits the move the example names, and that move carries the example's rule: Re2 under 1.4 from Kc1, Re3, Ka2; Rd1 under 1.1 from Ka3, Rd5, Ka1; Rc2 under 2.1 from Ka3, Rb2, Ka1; Rd2 under 2.3 from Kc1, Rd1, Ka2; Kd5 under 3.4 from Ke5, Rd4, Ke3; Ke5 under 3.4 from Kd5, Rd4, Ke3; Kd3 under 4.R3 from Kc3, Rd2, Kc1; Rc2 under 3.1 from Kb1, Ra2, Kd3; Rc2 under 4.R1 from Kb3, Ra2, Kd1; Rc1 under 5.R1 from Kb3, Rc2, Ka1; Ra3 under 5.F1 from Kc2, Rb3, Ka1.

## 2. Contradictions

The playing instructions and the explanations agree on the examples above, and the length notes in the explanations agree with exhaustive play. Ordinary connection takes at most two White moves. One such line is 1.c3a3 under 1.4 and 2.a3a2 under 1.3 from `8/8/8/8/8/2R5/8/K2k4 w - - 0 1`. Rule 1.1 accounts for the longer phase-1 lines: from Kc1, Re3, Ka2 the line 1.e3e1 {1.4} 2.e1e3 {1.1} 3.e3f3 {1.1} 4.f3a3 {1.1} is four phase-1 moves and ends in mate. Phase 2 takes at most four, phase 3 at most 30, phase 4 at most 12, and phase 5 at most two. The longest game is 36 White moves, inside the introduction's bound of 50. Those phase maxima belong to different lines. 2.3 is played at most once. Connected pieces stay connected except during a 1.1 or 2.1 corner mate and on a phase-5 mating move. A 3.1 rook move travels at most two squares. Each starred rule produces exactly one move in every position the tree reaches.

The companion comments quoted in `companion-review.md` explain 4.R4 and 4.F4 differently from the instruction. The instruction's second branch is the only one that requires the king to move outside the valid quarter cage:

> Otherwise, if our king is on the rook's rank, move our king diagonally to the square that guards the rook and is outside the valid quarter cage.

The rank-game comment on 14.Ke3 says:

> Our king approaches the king cage lock square, g3, while staying outside the valid quarter cage and next to the rook.

In that position, `8/8/8/8/8/3K4/4R3/6k1 w - - 0 1`, the king on d3 shares the lock's rank, so the first branch applies: one square along the rank to e3. The same sentence is used for the third branch at 3.Kd2 in `krk-quarter-illustrated-b4.pgn` (Kd1, Rc2, Kb1). The program plays the branch the instruction names. The full list of moves is in the companion review.

## 3. Open gaps

No permitted game produces an instruction-gap, a missing move, a stalemate, a lost rook, a failed mate, an early end, or a cycle. Every legal start mates under every permitted continuation.

Two sentences use a direction or a region that is undefined when the named object is absent. The exhaustive tree never asks them to decide a move.

- 3.2, step 2: "move the rook one square along its file towards Black's king's rank" has no direction when Black's king is already on the rook's rank. The file clause has the same hole. A legal placement where the ranks coincide is Kd4, Ra4, Kf4: the white king stands between the rook and the black king, so Black is not in check. Step 2 is not the rule consulted there by any permitted game.
- 4.R4 and 4.F4, diagonal branch: "outside the valid quarter cage" names a region only when a valid cage exists. Every time that branch is used in the tree, a valid cage is present.

Phase 4's lock squares and phase 5's rank-or-file split are defined for a one-line cage. The control flow reaches those phases when a one-line cage exists, and the tree never finds them without one.

## 4. Undefined or inconsistent terms

The defined terms are used consistently between the definitions and the playing instructions. A quarter cage is unique for a piece placement: the corner is the board corner on Black's side of the rook in both file and rank. "Valid" removes the 2×2 cage. The companion shades that 2×2 in the b1 diagram and calls it invalid, which matches both terms. "Ordinary connection" appears in the explanation, beside the sentence that separates it from rule 1.1, and the measured bound of two White moves matches that reading.

The starred sentence "allows exactly one move when it applies" holds for every starred rule on every reached position. The program still returns every move the wording allows. 3.3 is not starred, and it is the rule that permits two moves. Its maximum in the tree is two.

## Wording proposals

These are separate from the findings. The implementation does not depend on them.

- 3.2 step 2 can say that Black's king is on a different rank from the rook in the file clause, and on a different file in the rank clause.
- The diagonal branch of 4.R4 and 4.F4 can say that it is applied when a valid quarter cage is present.
