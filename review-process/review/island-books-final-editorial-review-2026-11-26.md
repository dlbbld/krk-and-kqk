# Editorial review of the three island books, 2026-11-26

Reviewed HTML commit `fe3e240dd5ad5ba97a339faab4d0fdf01d90ad90` on `codex/post-0.8.0`.
Runtime source identity `c2ae5cb5aed561e8` for all three current graphs.
The historical half-board comparison uses commit `e17384b026dc40841afead8103995a4635c69dd0` and runtime identity `584796f78a4b951f`.

## Editorial decision

Daniel can use these HTML editions for the next book review. The three editions teach the opening decisions, the procedure and the exceptional cases before the complete teaching game. Each has four introductory diagrams with a reading key, a playing guide, exercises with separate answers, and **The longest defence** as its last chapter. Each now ends with a copyable score attaining the current method's maximum. The rook books also have a reflected teaching game. The half-board book has a separate practice chapter and an earlier-method comparison. The Knight Follow teaching game uses selected Black replies to show the wait and inversion.

| Book | Legal starts | Maximum in White moves | Mean of the longest lines | Diagrams | Complete scores |
| --- | ---: | ---: | ---: | ---: | ---: |
| [KRK half-board](../../docs/methods/illustrated/krk-half-board-method-book.html) | 175,168 | 37 | 18.14 | 120 | 4 |
| [KRK quarter-board](../../docs/methods/illustrated/krk-quarter-board-method-book.html) | 175,168 | 36 | 24.91 | 117 | 3 |
| [KQK Knight Follow](../../docs/methods/illustrated/kqk-knight-follow-method-book.html) | 144,508 | 31 | 14.38 | 66 | 2 |

Each opening explains that every legal White-to-move starting position contributes once. The value entered for a start is the longest game over all permitted White moves and legal Black replies. All three state the fresh fifty-move count assumption. The rook books also state the absence of castling rights.

## Recovery after a missed step

Half-board already mentioned recovery in its guide. All three guides now explain that after Black replies, if play continues and the mating piece survives, the player may treat the board as a fresh starting position. The unchanged formal procedures already cover each such board. Half-board illustrates why starting at the top can be quick. If the rare opening is absent and only a rank cage exists, the guide leads straight to rank play.

Finding a way back into an interrupted phase is outside the books' scope. A restart preserves both the game's fifty-move count and the positions already reached for repetition. The method-specific maximum gives a sufficient remaining allowance for the fifty-move count alone. A shorter allowance can suffice from a particular board. The verification averages do not measure the frequency or cost of a player's mistakes, so they cannot support a claim about how often one or two slips leave enough time.

## Corrections and checks

- In half-board the 47-move historical comparison and its diagram now precede the current 37-move score. The opening explains the bookmark used in the lessons.
- The quarter-board guide now says explicitly that a direct rook shrink must produce a smaller valid cage with the same corner. The main lesson already required this. Both rook books link to the formal source in the development-branch base commit with the explicit castling assumption.
- The Knight Follow opening now explains the notation used on the boards and links the final chapter from its contents.
- The half-board HTML checker compared the current and historical scores and diagrams with their respective graphs. The quarter-board checker compared the three scores, arrows, finishing squares and counts with its graph. Both reported zero differences.
- The earlier Knight Follow HTML checker reported six differences. Three compare diagrams in the deliberately disabled-inversion example with adopted play. The other three assume a superseded maximum, mean or opening rule. Checking the reviewed edition directly confirmed its 66 positions, the legal moves shown, the prescribed White arrows outside the counterexample, the four-move return to the same board in that example, and the 15- and 31-move scores. The 31-move line retains the longest continuation after each pair of moves. The current graph gives 144,508 starts, maximum 31 and mean 14.3828. The old checker's discrepancy count is not a result for the adopted method.
- All 303 diagrams rendered with the answers and scores expanded at widths of 390 and 1280 pixels. The pages had no horizontal overflow or script errors. Checked the internal links, the existing local destinations and the tracked files and anchors at the pinned Git commits. The document dependency gate passed.

This was an editorial review with access to the project and earlier findings. The independent high-level reviews have their own frozen inputs and evidence.
