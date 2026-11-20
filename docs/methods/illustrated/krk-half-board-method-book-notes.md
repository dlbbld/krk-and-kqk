# The KRK Half-Board Method Book — notes for Claude Code

Daniel’s question for this review is whether a player can learn the procedure from the book and still know what to do when the defence takes an unfamiliar turn. Read the PDF first, as a player would. Where a caption leaves a decision unclear, compare it with the corresponding playing instruction. A page, a position and the decision the reader faces will make the feedback actionable. [Book (PDF)](../../../output/pdf/krk-half-board-method-book.pdf) · [Editable HTML](krk-half-board-method-book.html) · [Formal playing instructions](../krk-half-board-method.md)

## Why the book starts with a familiar mate

The first page gives the reader the whole plan. The rook fences the black king in, the white king approaches, a rook check takes another rank, and the same pattern at the edge gives mate. Pages 2–3 slow down over one check. A reader can see which sideways steps the rook takes away, which forward steps the white king covers, and why every legal reply gives up a rank. At the edge, the retreat squares have disappeared. Daniel wants readers to earn confidence by seeing the reason on the page. The prose should work for an adult or a younger player reading on paper, without requiring a board setup.

## What the diagrams are meant to teach

- **Find the target before choosing the step (page 5).** In all four pictures Black is on c6. Across the fifth-rank fence, the knight’s-move L ends on d4. The ring stays on d4 while White’s starting square changes. A reader should be able to explain the step along a rank, along a file or diagonally, and why the rook waits when the white king already occupies d4.
- **Give the check a purpose (pages 7–8).** The question is when a rook check can shrink the cage. With the mate trap, retreat gives White the smaller cage. Coming forward allows a forced mate. Follow the refusal all the way through the waiting move to the mating position so that the reader can recognize it in play.
- **Read the coverage at a glance (page 8).** After Rh5+ Ka4, White plays Rg5. The rook still covers a5 and b5, the king on c3 still covers b4 and b3, and a3 is Black’s only move. The occupied a4 stays its ordinary board colour. After …Ka3 Ra5#, a3 itself is under attack. It now has the same translucent yellow and thin dark gray outline as the five closed escapes. The light and dark board squares should remain distinguishable through the yellow.
- **Tell the reader whose choice is shown.** Lead captions with the playing idea, with notation smaller underneath. The orange arrow shows White’s chosen move. Dashed blue arrows show alternatives for White where a choice is illustrated. When Black’s decision matters, give the reply its own board with blue arrows. Distinguish a selection of instructive replies from a diagram showing every legal escape.

## Why these games and exercises are here

The rank game on pages 9–11 follows the more resistant defence. After 11.Rb7, 11…Kf8 allows 12.Rb8#. The main line goes to the corner with 11…Kh8. The reader sees one more use of the approach square, 12.Kg6, before …Kg8 13.Rb8#. This is the teaching game. Page 20 separately gives a 37-move line attaining the maximum across the method’s full starting domain. [Annotated rank game](../examples/krk-half-method-book-game.pgn)

The teaching game begins with a fence already in place. How does White obtain that first fence? Pages 12–14 take up that question. From one starting position the reader sees a move to a king-free edge file followed by a direct build, a route through a corner, and a continuation in which the cage takes four White moves. Their rarity is the reason to give them space. A player who remembers only how to shrink a cage could otherwise be stranded before the familiar procedure begins. Pages 15–16 show why White first prepares the rook waiting move, then waits, and only then gives mate.

Pages 18–19 let the reader choose moves from unmarked boards before turning to the worked answers. The file-play appendix on pages 21–24 is deliberate. Transposing a rank position mentally is hard for some readers, including Daniel. The vertical fence, the instructions in file language and the complete transposed game let those readers practise the same procedure directly. [Annotated file game](../examples/krk-half-method-book-file-game.pgn)

## A point reserved for the paper

The recorded comparison is between two specific procedures. Across 175,168 legal White-to-move starts with a zero halfmove clock, the fixed-direction 0.6.0 core had a maximum of 47 White moves. It could tighten the cage directly and used opposition for its checking advance. With the depth-restricted mate-trap check the maximum fell to 37, a saving of ten White moves in the worst case. Daniel wants the paper to explain both this improvement and how the method handles rare starts. The historical question of which earlier authors taught these ideas remains open. [Controlled comparison](../../../decisions/krk-half-edge-push-2026-11-01.md) · [Adopted-method verification](../../../decisions/approved-method-refinements-2026-11-16.md)
