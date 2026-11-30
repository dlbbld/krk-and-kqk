# Where the instructions were not enough

## 1. Needed help

The definitions and the playing instructions were enough for every move the program had to choose. The worked examples, the explanations and the companion were used to check that reading. They were not required to decide a rule, and they did not have to be followed against the instructions.

In particular, these points are settled by the instructions together with ordinary rook and king geometry:

- Phase 0's "move the rook to file c" or "to rank 3" is the one square the rook can reach on that line from the neighbouring file or rank.
- "Farther from Black's king's rank", with the off-board fallback, is one square in the positions the manoeuvre reaches. Black is in a corner and the kings are in opposition, so a shared rank or file during the waiting step lies on the edge, and one direction leaves the board.
- 1.1's "either may be chosen, even when their depths differ" is the instruction's own sentence. Every rook move that produces the minimum rank-cage depth, and every rook move that produces the minimum file-cage depth, is a candidate, because a cage is a set of ranks or files and a rule with several candidates allows any of them.
- 1.2 asks for an unattacked edge square. It does not add the guarded-square permission that 1.1 states.
- The far edge is unique: from files a–d the farther edge file is h, and from e–h it is a. The same holds for ranks. There is no tie.
- The king approach square, when Black is next to the rook's line, lands on the board. From a file a–d the step toward h stays on the board, and from e–h the step toward a stays on the board. The file-play rule is the same with ranks.
- "If our king is elsewhere" means 2.R6 and 2.F6 do not apply when the king is already on the approach square. The next rule is then the one that supplies a move.
- A corner is on the edge. 1.2 applies when the rook is off the edge. 1.4 applies when the rook is already in a corner.

## 2. Contradictions

No contradiction was found between a playing instruction and a worked example. Each example move in `method.md` is permitted under the rule the example names, including the preparation 1.Rc8 Kc1 2.Rh8 Kd2 3.Rh3 from Kc4, Rc5, Kb2 (`8/8/8/2R5/2K5/8/1k6/8 w - - 0 1`), with rules 1.2, 1.3 and 1.1. The two 1.1 examples that share one FEN both list Rb1 and Rd5, which is what the instruction says.

The companion's move annotations match the instructions, as replayed in `companion-review.md`. One companion sentence disagrees with the companion's own diagrams, and it is not a playing rule:

- Quotation, introduction: "Black’s king is highlighted in orange."
- In every SVG the black king is drawn in black. Orange `#bc6525` is the White move arrow, and several diagrams have no orange mark. Position: Game 1 move 1, `companion/images/krk-half-illustrated-complete-rank-01.svg`, white king c3, rook c2, black king c5.

The method's opening claim that mate arrives within 50 White moves agrees with the measurement (maximum L(s) is 37). The companion's 37 agrees with that maximum.

## 3. Open gaps

Two wordings leave a case unstated. Neither case occurred in the exhaustive play: instruction-gap results were 0, and no starred rule gave zero moves or several.

- Phase 2's direction. Quotation: "If only a rank cage exists, the playing direction is rank play. Otherwise, if only a file cage exists, it is file play. Otherwise, both half cages exist: choose either direction." The third sentence covers "otherwise" by saying that both cages exist. It does not say what to do when neither cage exists. No reached state asked for a direction with neither cage. After 1.1 the rook stands on a line with the kings on opposite sides, the line is clear of the white king, and Black cannot cross it or take a rook that is unattacked or guarded, so the cage is still there on White's next turn.

- A starred rule whose described move cannot be played. Quotation: "An instruction marked (*) allows exactly one move when it applies." And: "use the first one that supplies a candidate." If the condition of 2.R3 holds and the far-edge square is blocked, the first sentence has described one move and that move is illegal, while the second sentence points at the next rule. The program treats that as the starred rule giving no move, and as a failure, and does not play a later rule. No reached position had that shape. The same unread pair of sentences would cover a phase-0 waiting step if both directions stayed on the board; that shape did not occur either.

## 4. Undefined or inconsistent terms

No term in the definitions is used in two incompatible ways in the playing instructions. "Edge", "inward", "neighbouring file", "neighbouring rank", "depth" and "king approach square" are fixed by the definitions or by the sentence that uses them. The companion's word "safe" is the instruction's "Black's king does not attack", with the guarded exception only where 1.1 states it.

## Wording proposals

These are proposals only. They are not what the program played.

- Under "Select rank or file", add: "When this selection is made, at least one half cage exists. If neither exists, the direction is not determined by these rules."
- Under the note on rules marked (*), add: "If the move described by a starred rule cannot be played, that rule gives no move. Do not continue with a later rule."
