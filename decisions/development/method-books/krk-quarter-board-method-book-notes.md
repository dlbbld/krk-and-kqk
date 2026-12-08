# The KRK Quarter-Board Method Book — notes for Claude Code

Review the standalone HTML at commit `19ded6263ec066e8e3dadc1ad9a9d4ea89c6e6c6` on `codex/post-0.8.0`. Daniel’s question is whether someone who knows the rules of chess can learn this whole method from the book, with only the HTML to hand. [Open the local book](../../../docs/methods/book/krk-quarter-board-method-book.html) · [Exact edition on GitHub](https://github.com/dlbbld/krk-and-kqk/blob/19ded6263ec066e8e3dadc1ad9a9d4ea89c6e6c6/docs/methods/illustrated/krk-quarter-board-method-book.html)

## First reading — use just the book

Open the HTML locally in a browser. Read the main lessons and bookmarks, leaving the optional light-bulb boxes for a second reading. Use a plain chessboard if you wish. Keep the formal instructions, engines, code, earlier reviews and the shared editorial requirements closed. Record your decisions before reading the worked answers or the cross-checks below.

1. **Try the final test.** On each of the eight unmarked boards, write down White’s move, its purpose, any other choice you think is permitted, and what you would do after Black replies. Then answer the three “Do you know why?” positions. Record any answer you could give only after seeing a diagram or caption in the solutions. [Final test](../../../docs/methods/book/krk-quarter-board-method-book.html#test)
2. **Play an unfamiliar start to mate.** White has Kd4 and Rf3 against Ke6. White moves first with a fresh fifty-move count. Choose Black’s replies yourself. Keep the score and write down which job comes next at each transition. Once you reach a position with at least two legal Black replies, go back and choose another. Can you find the continuation in the book and finish that line too? [Playing guide](../../../docs/methods/book/krk-quarter-board-method-book.html#guide)
3. **Try the finish on another edge.** Start with White Kf3 and Rg4 against Kh3, White to move. Identify the two finishing squares, then play both sides to mate. Record where you found the first move and how you decided when the rook could give the final check. Write down your book-only verdict before comparing answers.

## Second reading — look for a player’s first point of uncertainty

| Decision | Question to test at the board |
| --- | --- |
| Starting from loose pieces | Could you distinguish connecting the rook from building a valid cage? Can you tell when the rare corner start mate takes priority, including after Black replies to a preparation move? |
| Shrinking the rectangle | Can you count the walls in its size and find the smallest guarded direct shrink? When the king can step onto a target, can you explain why it may enter the old cage, what rook move is then due and why that move works after each legal reply? |
| When the cage cannot shrink yet | Can you distinguish the king’s wait beside an attacked target from an approach when neither target is reachable? Do the solid and dashed green rings help you see the choices the text permits? |
| Reaching one line | Can you recognize the transition from reduction to preparing the finish? Can you find both plum lock squares and choose which piece to move when a tempting step would leave the rook unguarded? Try this on an edge rank and on an edge file. Both belong to the same method. |
| Giving mate | From a completed target cage, can you tell when the rook mates immediately and when it must first give Black a move? Can you account for Black’s replies all the way to the final board? |

Revisit any decision where you hesitated. Note whether an optional explanation supplied a necessary instruction, and whether a diagram, caption or guide entry would have resolved it sooner. On a notebook screen, check whether you can follow each branch when Black has several replies. [Two-move shrink](../../../docs/methods/book/krk-quarter-board-method-book.html#paired) · [Worked game](../../../docs/methods/book/krk-quarter-board-method-book.html#chapter-game) · [Reflected game](../../../docs/methods/book/krk-quarter-board-method-book.html#chapter-appendix)

## Cross-check and report

Once the first reading and lines are recorded, compare them with the [formal instructions for this edition](https://github.com/dlbbld/krk-and-kqk/blob/384146f1a3c23de0479439bc4805d473042ce240/docs/methods/krk-quarter-board-method.md#playing-instructions). Check that the reader’s choices and remembered steps agree with the method. Verify the distinction between the teaching games and the longest defence, and what the maximum and mean count. The graph used to check this edition has runtime source identity `f22ca3c8c77ccf8d`. [Verification and scope](https://github.com/dlbbld/krk-and-kqk/blob/384146f1a3c23de0479439bc4805d473042ce240/docs/methods/krk-quarter-board-method.md#verification-and-scope)

Give the book commit, your verdict, and the lines you actually played. For each obstacle give the section, position, side to move and any pending step. Say what the wording led you to do, where you found the answer, and the smallest change that would have let you continue unaided. If the book supplied every decision, say so.
