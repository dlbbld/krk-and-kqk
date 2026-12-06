# The KQK Knight Follow Method Book — review notes for Claude Code

Review the standalone HTML at commit `19ded6263ec066e8e3dadc1ad9a9d4ea89c6e6c6` on `codex/post-0.8.0`. Daniel’s question is whether a player who knows the rules of chess could learn from this book to give mate from an unfamiliar position. [Book at the review commit](https://github.com/dlbbld/krk-and-kqk/blob/19ded6263ec066e8e3dadc1ad9a9d4ea89c6e6c6/docs/methods/illustrated/kqk-knight-follow-method-book.html) · [Open the local HTML](../../../docs/methods/book/kqk-knight-follow-method-book.html)

Use the book alone to decide when to check for the opening corner mate and when to start following. Try both ways of reaching knight distance. For each, record what you would do after Black steps away and which instruction led you there. [Knight-distance lesson](../../../docs/methods/book/kqk-knight-follow-method-book.html#approach) · [Playing guide](../../../docs/methods/book/kqk-knight-follow-method-book.html#guide)

## First reading — play from the book alone

Open the HTML locally in a browser. Use the main lessons and bookmarks first, leaving the light-bulb explanations and worked answers for later. Keep the formal instructions, code, engine and prior reviews closed during this pass. Write down the decision order you learned, what you need to remember after a Black reply, and any point where you had to guess. Keep that account before reading the cross-checks below.

1. **Try the friendly test.** Choose a move for each unmarked board and answer both “Do you know why?” questions before opening the answers. When several moves seem possible, record which ones you believe the book allows and where you learned to choose between them. [Friendly test](../../../docs/methods/book/kqk-knight-follow-method-book.html#test)
2. **Play an unfamiliar start all the way to mate.** Try White Kc7 and Qb7 against Black Ke6, with White to move and a fresh fifty-move count. Choose Black’s replies yourself. Record the line and the passages that let you continue. At one decision, try a different legal Black reply and play on. Can you recover using the playing guide alone? [Playing guide](../../../docs/methods/book/kqk-knight-follow-method-book.html#guide)
3. **Try the finish in a different orientation.** White has Ke1 and Qd2 against Ka1, with White to move during the final king approach. Identify the queen’s lock, the king’s support square and the mating square. Choose the first king step, explain it from the diagram or table, and play to mate. [Finishing squares](../../../docs/methods/book/kqk-knight-follow-method-book.html#locks)

## Second reading — check the decisions a reader must make

| Part of the game | What to look for |
| --- | --- |
| Building the cage | Can the reader identify which rectangle belongs to Black, include the queen’s walls in it, and rule out the six-square stalemate shape and the two-by-two mating square? Can they distinguish a direct build, a move to the edge and a corner preparation? Try a Black reply that itself completes the cage. |
| Corner mate and knight distance | Can the reader tell when to look for the corner mate, and that the look is made once, before the first move? Can they find a queen move to knight distance that keeps the cage, and choose a rank or file next to the black king’s when there is none? Do they see when that step is repeated and when the chase begins? |
| Following | Can the reader distinguish knight distance to the black king from knight distance to the cage corner? Check the priority when Black enters a corner, the change of corner from either kind of edge, restoring distance after a reply, following when already at knight distance, and the king wait. Can the player tell when a larger cage is allowed and what to reconsider after waiting? |
| Finishing | Can the reader recognize a lock reached during ordinary following, use the correct row of the table on either edge, walk around the queen, and give the guarded mate against either remaining black square? |

Return to the light-bulb boxes. Record any indispensable instruction you found only there. On a notebook screen, check whether you can identify whose turn it is, distinguish the selected move from other choices and follow each caption beside its board. Check that the reader can tell which game teaches the decisions and which one attains the 31-move maximum. [Teaching game](../../../docs/methods/book/kqk-knight-follow-method-book.html#game) · [Longest defence](../../../docs/methods/book/kqk-knight-follow-method-book.html#longest)

## Cross-check and report

Once the book-only account is recorded, compare it with the [formal instructions used by this edition](https://github.com/dlbbld/krk-and-kqk/blob/6a5c90eebcee880b77aa6dcae0b5469557f689d5/docs/methods/kqk-knight-follow-method.md#playing-instructions). Check the scope of the mating figures, including how each starting position contributes to the mean. Replay the 15-move teaching game from Kf1/Qg1 against Kd2. Check which piece waits on move 4, which move inverts from the a-file and how White reaches Qb7#. The adoption record identifies the measured controller as `c2ae5cb5aed561e8`. [Annotated teaching game](../../../docs/methods/examples/kqk-knight-follow-illustrated-complete.pgn) · [Adoption record](../../kqk-knight-follow-establish-knight-distance-2026-11-25.md)

Open the review with the book commit and your verdict on whether a reader could learn the whole method from this edition. Include the line you played. For each difficulty, name the section and board, give the position and stage, say what a reader could reasonably do there, and suggest the smallest change that would help. Identify any answer you could obtain only by consulting another source.
