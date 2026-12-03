# Editorial requirements for the island books

A chess player should be able to learn the method from the book alone, choose a move in an unfamiliar position and understand how play continues after the opponent replies. The formal instructions determine the moves, their order, and anything the player must remember between turns.

## Opening the book

- Name the goal and the pieces in the opening sentence. State whose turn it is. Use the sentence "This book assumes you know the rules of chess."
- Use “method book” as the name. Explain that the book serves as an illustrative companion to the linked method instructions. State the scope and result of the exhaustive computer check. Open the version note with “This is the first version.” The book may be revised or left as it stands.
- Place a vertical **Table of contents** before **Reading the diagrams**. Link to that section and each chapter, in reading order, using its full heading. Keep those links internal in both HTML and PDF.
- Give the whole plan in ordinary chess language. Open **Reading the diagrams** with the shared notation conventions, board markings and illustrated callout key. Define only the pieces used in the book (K and R for KRK, K and Q for KQK). Under **Additional diagram markings**, explain the other symbols used in that book. Use four overview diagrams to show the idea, the progress and the mate. Say whether the diagrams show separate positions or a continuous line.
- Follow the diagrams with an optional **How it works** box. Give the legal start count, the fifty-move clock assumption, the maximum in White moves and the mean of the longest permitted games. Explain how every allowed White choice and legal Black reply is considered and each start is counted once. Round the mean for the reader and link to the precise measurement in the versioned formal instructions.

## Teaching the procedure

- Teach the starting decisions, ordinary play and exceptional cases before the complete example game. Title the rules section **The playing instructions** and state the legal starting conditions in its opening sentence. The chapter itself gives the complete sequence in everyday chess language, including entry conditions, permitted choices, multi-move continuations and finishes. A reader must be able to play without following a link to a diagram or another chapter. End the instructions with **Tip · If you miss a step** and **How it works · How do we know the method gives mate?**, in that order. Tailor the restart advice to the method.
- Use one name for a procedure in its heading, links and guide. Follow the structure of the particular method. Half-board chooses a cage direction. Quarter-board shrinks one rectangle towards its corner. The final edge determines the orientation of its finish.
- Give rare starts their proper weight and illustrate them. Show the order of checks, what happens after Black replies, and when a second White move is already prescribed.
- Use a light bulb for **How it works**, a bookmark for **To remember** and a compass for **Tip**. Give each icon and its explanation a separate line in the opening key. End the tip entry with “Tip gives practical advice.” Give every **How it works** explanation a pale yellow background, including the diagrams and captions when the explanation spans a whole section. Explanations are optional. Keep required steps and reminders in the main reading order so a reader can skip every optional explanation and still play.
- A **How it works** box may explain a single instruction: why the step is there, or what goes wrong without it. Close each book with a separate optional **Why the method works** chapter. Give a short chess overview for each rook method and the fuller cage-total argument for Knight Follow. End by distinguishing progress towards mate from the exhaustive verification of the fifty-move bound.

## Boards, games and exercises

- Give the book one title, each chapter one heading and the lessons subordinate headings. Give a complete game one chapter heading. Title each stage for what the player is trying to achieve. Put move numbers in the diagrams and score. Internal links should name their destination.
- Begin each caption with the playing idea. Put the notation beneath it in smaller type. Keep a position-specific explanation or variation with its board and caption on a notebook screen and in the print layout.
- Use orange arrows for White and blue for Black. In a teaching game with several permitted White moves, draw the move played in darker orange and the alternatives in lighter orange. When Black’s reply needs a diagram, give it a separate board. Explain shading and markers where the reader first encounters them. Keep colours translucent enough to see the underlying squares and use each marker consistently within the book.
- Use the Lichess drawing colours for Black’s arrows (blue `#003088`, 60% opacity), king target rings (green `#15781b`, 60%) and highlighted squares (translucent amber `#e68f00`, 45%). In quarter-board diagrams, dash the farther shrink target and use solid rings for equally near targets. Use solid muted plum (`#79577e`) for the fixed finishing squares in the quarter-board and Knight Follow island books.
- In check and mate examples, show which squares are closed and which replies remain. Show the resulting mate on the board. In drills, leave the marks off when they would reveal the answer.
- Identify the starting position, follow a clearly marked main line, and distinguish Black’s game move from a variation. Support longest-defence claims with the verified game data. Provide a copyable PGN. Use a reflected example when seeing the other orientation helps the reader.
- Number the practice topics in reading order and restart the exercise count in each topic. For example, the second question in topic 3 is **Q3.2** and its illustrated answer is **A3.2**. Repeat the numbered topic heading with the answers and link each question and answer in both directions. State whose turn it is and any stage or pending move the reader needs to know. Show every permitted move in the notation and on the answer board. Keep explanations with the lessons.
- In the rook books, place **The longest defence** after the exercises and any appendix as the last game, immediately before the optional closing chapter. In Knight Follow, link the annotated 31-move PGN where the maximum is given. Keep the practice positions, answers, diagrams and teaching game usable in the standalone HTML. Check local links, pinned source links, moves, counts, heading order and the layout on a normal notebook screen before sharing a revision.

## Editions and links

Maintain and review the standalone HTML during development. Generate companion PDFs only during release preparation, from the release-candidate HTML. Use the same absolute GitHub URLs for external documents and game files in HTML and PDF. For the 1.0.0 books, put the `1.0.0` tag directly in those URLs. Check the paths and fragments against the candidate and verify the live URLs once the tag exists. Keep chapter and diagram links within the book. Include the scores and answers in print even if the reader left them collapsed on screen.

## The verification box for all three methods

Place **How it works · How do we know the method gives mate?** with the playing instructions. Link to the matching formal instructions. Show one concrete decision the written instructions settle. Explain that the program represents the board and any step still due, and that the exhaustive check covers every allowed White choice and every legal Black reply from every legal White-to-move start with the fifty-move count at zero. Describe checks of agreement with the instructions separately from the mating result. Link to the matching project snapshot. For the 1.0 edition, use the repository’s `1.0.0` tag in both links and verify the destinations.

Suggested text for the Knight Follow island book:

> **How it works · How do we know the method gives mate?** The written instructions tell you when the queen follows and when the king waits. During the following phase, if no queen rule supplies a move, the king makes the prescribed waiting move. [Formal Knight Follow instructions](https://github.com/dlbbld/krk-and-kqk/blob/1.0.0/docs/methods/kqk-knight-follow-method.md#playing-instructions)
>
> A program implements those instructions. From every legal starting position with White to move and the fifty-move count at zero, the computer followed every permitted White move and every legal Black reply. Every continuation ended in checkmate. Separate checks compared the program’s choices with the written procedure. [Explore this version of the project](https://github.com/dlbbld/krk-and-kqk/tree/1.0.0)
