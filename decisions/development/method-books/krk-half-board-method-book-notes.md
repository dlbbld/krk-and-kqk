# The KRK Half-Board Method Book — notes for Claude Code

## Current rank and file teaching games

**Follow each current teaching game from cage construction to mate.** The 19-move rank and file games each have one chapter title. Can the reader follow the game through its four goal-based stage headings, identify the move played among the alternatives and follow the final move to the mated position? Check the diagram-to-caption reading order on a notebook screen. [Rank game](../../../docs/methods/book/krk-half-board-method-book.html#chapter-rank-game) · [File game](../../../docs/methods/book/krk-half-board-method-book.html#chapter-file-game)

The remaining notes describe the earlier review of commit `19ded6263ec066e8e3dadc1ad9a9d4ea89c6e6c6`, including its former 13-move teaching game. [HTML for that review](https://github.com/dlbbld/krk-and-kqk/blob/19ded6263ec066e8e3dadc1ad9a9d4ea89c6e6c6/docs/methods/illustrated/krk-half-board-method-book.html) · [Open the current comparison](../../../docs/methods/book/krk-half-board-method-book.html#why-keep-direction)

## Review the 20-versus-10 comparison

Start from `8/8/8/8/k7/6R1/2K5/8 w - - 0 1`. Does the first board show White to move in the original rank cage, and the second Black to move after the alternative 1.Rb3? Can a reader tell which line the method plays and why it keeps the same direction?

- Replay **1.Rg4+**. Verify the three legal replies. In the rank-play graph the continuations after **…Ka3**, **…Ka5** and **…Kb5** take at most 2, 19 and 18 further White moves respectively. Including the check gives a maximum of **20**.
- Replay **1.Rb3 Ka5**. Verify that Black has only that reply and that the file-play instructions apply to the resulting b-file cage. Its maximum is 9 further White moves. Including the switch gives **10**.
- Check that both captions count White’s first move and use the longest continuation allowed by the stated instructions. The switch is a teaching comparison outside the adopted direction choice. Does the explanation make the practical trade-off clear without suggesting that players must compare directions on every turn?

The graph used for this example carries runtime source identity `f22ca3c8c77ccf8d`. The later historical comparison of the 37- and 47-move maxima asks a different question.

## Review the revised chapters

Read the HTML in a browser as a player familiar with the rules of chess. First follow the main lessons, skipping the light-bulb explanations. Try to choose White’s moves from the playing guide. Then return to the explanations and check these points.

- **Enter play from a new position.** Can the reader identify why Kf4 and Rd5 against Kg6 can go straight to rank play and make a move on the same turn? Compare that with a position in which White builds a cage and chooses the playing direction after Black’s reply. [Starting play](../../../docs/methods/book/krk-half-board-method-book.html#chapter-begin) · [Select rank or file](../../../docs/methods/book/krk-half-board-method-book.html#choose-direction)
- **Distinguish the three replies to the approach.** With Kd4 and Rh5 against Kc6, follow the diagrams for Black stepping in front, back or away. After …Kb6, White follows with Kc4. Black has kept the rank and moved closer to the edge. Check that a reader can also find the new target from the separate example with White’s king on e4. [King approach](../../../docs/methods/book/krk-half-board-method-book.html#approach)
- **Read the mate trap in playing order.** Follow the retreat into the smaller cage first, then the refusal, waiting move and actual mate. Check that the historical comparison explains the shorter chase on the next rank. [Mate-trap lesson](../../../docs/methods/book/krk-half-board-method-book.html#trap) · [Historical comparison](../../../docs/methods/book/krk-half-board-method-book.html#early-check)
- **Check the defence beside move five.** After 5.Kd5, the lines 5…Kd8 6.Rh7 Ke8 and 5…Kd7 6.Rh7+ Ke8 reach the same board with White to move. The third longest defence, 5…Kb7, calls for 6.Kc5. At depth two, check that the reader gets 12.Kg6 Kg8 13.Rb8# directly from the ordinary approach and opposition rules. [Move five](../../../docs/methods/book/krk-half-board-method-book.html#game) · [Corner position](../../../docs/methods/book/krk-half-board-method-book.html#finish)

Finish with a general assessment of whether a reader working alone can play through an unfamiliar defence, including the exercises. For each remaining difficulty, name the section and board, describe the decision the reader faces and suggest the smallest correction. Use the formal instructions to resolve any question about move order. [Playing guide](../../../docs/methods/book/krk-half-board-method-book.html#reference) · [Formal instructions](../../../docs/methods/krk-half-board-method.md)

## Why the book starts with a familiar mate

The first page gives the reader the whole plan. The rook fences the black king in, the white king approaches, a rook check takes another rank, and the same pattern at the edge gives mate. The first two light-bulb lessons slow down over one opposition check. A reader can see which sideways steps the rook takes away, which forward steps the white king covers, and why every legal reply gives up a rank. At the edge, the retreat squares have disappeared. Daniel wants readers to earn confidence by seeing the reason on the page. The prose should work for an adult or a younger player reading on paper, without requiring a board setup.

## What the diagrams are meant to teach

- **Find the target before choosing the step.** In the first four approach diagrams Black is on c6. Across the fifth-rank fence, the knight’s-move L ends on d4. The ring stays on d4 while White’s starting square changes. A reader should be able to explain the step along a rank, along a file or diagonally, and why the rook waits when the white king already occupies d4.
- **Give the check a purpose.** The mate-trap lesson shows the retreat into a smaller cage first. Coming forward allows a forced mate. Follow the refusal all the way through the waiting move to the mating position so that the reader can recognize it in play.
- **Read the coverage at a glance.** After Rh5+ Ka4, White plays Rg5. The rook still covers a5 and b5, the king on c3 still covers b4 and b3, and a3 is Black’s only move. The occupied a4 stays its ordinary board colour. After …Ka3 Ra5#, a3 itself is under attack. It now has the same translucent amber and thin dark gray outline as the five closed escapes. The light and dark board squares should remain distinguishable through the amber.
- **Tell the reader whose choice is shown.** Lead captions with the playing idea, with notation smaller underneath. Orange arrows show White’s permitted choices. An orange cross on the destination marks an unsafe rook move. The approach ring belongs to the white king’s target. When Black’s decision matters, give the reply its own board with blue arrows. Distinguish a selection of instructive replies from a diagram showing every legal escape.

## Why these games and exercises are here

In the rank game both 9…Kf8 and 9…Kh8 leave four White moves. The main line follows 9…Kf8. Two moves later White’s king has arrived on f6, so 11…Kf8 allows immediate mate while 11…Kh8 extends the game by one move. Compare the kings’ squares before judging the defence. Both branches are in the game file. [Annotated rank game](https://github.com/dlbbld/krk-and-kqk/blob/19ded6263ec066e8e3dadc1ad9a9d4ea89c6e6c6/docs/methods/examples/krk-half-method-book-game.pgn)

The construction lessons come before the teaching game. At the start of the game, the reader can see why White can go straight to rank play. From one starting position the reader sees a move to an unattacked edge square followed by a direct build, a route through a corner, and a continuation in which the cage takes four White moves. Their rarity is the reason to give them space. A player who remembers only how to shrink a cage could otherwise be stranded before the familiar procedure begins. The corner-start lessons show why White first prepares the rook waiting move, then waits, and only then gives mate.

The practice diagrams let the reader choose moves from unmarked boards before turning to the worked answers. The file-play appendix is deliberate. Transposing a rank position mentally is hard for some readers. The vertical fence, the instructions in file language and the complete transposed game let those readers practise the same procedure directly. [Annotated file game](https://github.com/dlbbld/krk-and-kqk/blob/19ded6263ec066e8e3dadc1ad9a9d4ea89c6e6c6/docs/methods/examples/krk-half-method-book-file-game.pgn)

## The historical comparison

The diagrams compare continuations from the same position. The two complete historical comparison scores both use rank play. Black on an edge file can retreat to only two files after the trap check. From one file in, three retreat files can be available. Across 175,168 legal White-to-move starts with a zero halfmove clock, the fixed-direction 0.6.0 core had a maximum of 47 White moves. It could tighten the cage directly and used opposition for its checking advance. With the depth-restricted mate-trap check the maximum fell to 37, a saving of ten White moves in the worst case. Daniel wants the paper to explain both this improvement and how the method handles rare starts. The historical question of which earlier authors taught these ideas remains open. [Controlled comparison](../../krk-half-edge-push-2026-11-01.md) · [Adopted-method verification](../../approved-method-refinements-2026-11-16.md)
