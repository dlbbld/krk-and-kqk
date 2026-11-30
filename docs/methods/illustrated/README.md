# Illustrated method books and games

Start with the HTML book to learn a method. Download the file and open it in a browser. The illustrated companions follow individual games, with a diagram and rule label for each White decision.

| Method | Teaching book | Illustrated companion | Printable companion | Longest-defence PGN |
| --- | --- | --- | --- | --- |
| KRK half-board | [HTML book](krk-half-board-method-book.html) | [Annotated games](krk-half-board.md) | [PDF](../../../output/pdf/krk-half-board-illustrated.pdf) | [37 moves](../examples/krk-half-illustrated-longest.pgn) |
| KRK quarter-board | [HTML book](krk-quarter-board-method-book.html) | [Annotated games](krk-quarter-board.md) | [PDF](../../../output/pdf/krk-quarter-board-illustrated.pdf) | [36 moves](../examples/krk-quarter-illustrated-longest.pgn) |
| KQK Knight Follow | [HTML book](kqk-knight-follow-method-book.html) | [Annotated game](kqk-knight-follow.md) | [PDF](../../../output/pdf/kqk-knight-follow-illustrated.pdf) | [31 moves](../examples/kqk-knight-follow-illustrated-longest.pgn) |

The half-board games show the king approach and the check with mate trap in [rank play](../examples/krk-half-method-book-game.pgn) and [file play](../examples/krk-half-method-book-file-game.pgn). The quarter-board games show the guarded rook shrinking the cage, both directly and with help from the king. In the Knight Follow walkthrough, the queen inverts from the first rank on move 5 and returns to knight distance on move 8.

The walkthroughs select Black replies that illustrate the rules. Each longest-defence PGN gives a complete line attaining the maximum over all permitted White choices and legal Black replies. The [playing instructions](../../../README.md) define those choices. The [PGN collection](../examples/) includes additional examples.

## Diagrams and captions

White is at the bottom of each board. In a walkthrough, the orange arrow shows White's move and the thinner blue arrow shows Black's reply. A mating move has no reply arrow. Pale shading marks the cage. A green ring shows the approach or waiting target when the rule uses one. In quarter-board preparation, red rings mark the two cage lock squares. In Knight Follow, they mark the occupied queen cage lock square and the king support mating square. The short entry diagrams show the decision named in each caption.

## Earlier editions and frozen companions

The [half-board book in print](../../../output/pdf/krk-half-board-method-book.pdf) preserves an earlier edition. The table above links the current HTML book. Companions are also available for the [frozen methods](../../../FROZEN.md): [KQK Knight Push](kqk-knight-push.md), [KQK quarter-board](kqk-quarter-board.md) and [KQK half-board](kqk-half-board.md).

## Copy the longest-defence games

Every longest-defence section contains a complete PGN block, including the
`SetUp` and `FEN` headers for its starting position and the final result.
The rule for each White move is a PGN comment, for example `{ 2.R4 }`.
Copy the complete block, including its headers, into a chess program.
The same text is printed in the PDF, and the fully annotated original PGN
remains linked. The export checker parses both the Markdown block and the
PDF's extracted copy text, comparing starting positions, moves and comments.

## Rebuild the reading copies

Use Python 3.11 or later. One tested package combination is:

```text
python -m pip install chess==1.11.2 reportlab==4.4.9 svglib==2.3.2
python tools/build_illustrated_guides.py
```

To rebuild only one companion, add `--method` with its name, for example
`--method krk-half-board` or `--method kqk-quarter-board`.

The builder reads PGNs and the existing instruction titles. It generates the
Markdown companions and vector SVG diagrams here, and the PDF reading copies
under `output/pdf/`. It supplies no moves and changes no playing instruction.
Edit move explanations in the PGN comments, keeping the `[%rule ...]` and
`[%phase ...]` annotations; rebuilding keeps pictures and captions aligned.

## Check the examples against the current methods

The focused checker independently replays chess legality, checks the final
mate and draw history, and sends each move and rule label to the production
controllers with their actual remembered state. It rejects a deliberately
false rule annotation as a negative control. Its scope is the illustrated
games.

On Linux, or in Ubuntu through WSL on Windows:

```text
cargo build --lib --target-dir target/wsl-tests
rustc --edition=2024 tools/checks/illustrated_game_moves.rs --extern krk_and_kqk=target/wsl-tests/debug/libkrk_and_kqk.rlib -L dependency=target/wsl-tests/debug/deps -o target/wsl-tests/illustrated-game-moves
python3 tools/checks/illustrated_guides_check.py --controller target/wsl-tests/illustrated-game-moves
python3 tools/checks/companion_walkthrough_features.py --controller target/wsl-tests/illustrated-game-moves --output target/companion-walkthrough-features.json
python3 tools/checks/half_companion_complete_games.py --controller target/wsl-tests/illustrated-game-moves --output target/half-complete-games.json
python3 tools/checks/quarter_companion_construction.py --controller target/wsl-tests/illustrated-game-moves --output target/quarter-construction.json
python3 tools/checks/knight_follow_complete_game.py --controller target/wsl-tests/illustrated-game-moves --output target/knight-follow-complete.json
python3 tools/checks/longest_pgn_exports.py
python3 tools/doc_gates.py
```

Use `--method krk-half-board` with the illustrated-games checker to replay only the half-board games. The checker verifies the recorded game sources against their pinned commits and writes its result under `target/`.

## Check the method books against the current methods

Three checkers read a book's HTML and compare it with the graph the program
exports. Each compares every board that has White arrows with the complete
set of moves the program permits there, the blue arrows with Black's legal
replies, the game scores move by move, and the graph's counts with the
book's. The Knight Follow checker reads the counts from the book; the two
rook checkers hold the book's counts in their own text. They need
python-chess. A run ends with the number of differences, which is zero for
the current books.

```text
cargo build --release
target/release/krk_daniel --half graph > target/krk-half-graph.tsv
target/release/krk_daniel --quarter graph > target/krk-quarter-graph.tsv
target/release/kqk_daniel --knight-follow graph > target/kqk-knight-follow-graph.tsv
python3 tools/checks/krk_half_method_book_html_check.py docs/methods/illustrated/krk-half-board-method-book.html target/krk-half-graph.tsv
python3 tools/checks/krk_quarter_book_html_check.py docs/methods/illustrated/krk-quarter-board-method-book.html target/krk-quarter-graph.tsv
python3 tools/checks/kqk_knight_follow_book_html_check.py docs/methods/illustrated/kqk-knight-follow-method-book.html target/kqk-knight-follow-graph.tsv
```

The half-board checker takes the earlier method's graph as an optional third
argument and then also checks the book's 47-move comparison; its header says
how to export that graph. `tools/checks/krk_quarter_book_procedure.py` is the
quarter-board method written down from the book alone, before the formal
instructions were opened. The quarter-board checker uses its cage geometry.
These checkers are not part of `tools/live_checks.py`.

`tools/checks/why_the_method_works_counts.py` counts on the Knight Follow
and half-board graphs what the closing chapters “Why the method works” say,
for example that no Follow move raises the cage total. The
[check of 2026-11-28](../../../decisions/island-books-why-the-method-works-check-2026-11-28.md)
gives its results.

## Artwork credits

Boards are generated with [python-chess](https://python-chess.readthedocs.io/en/latest/svg.html).
The chess-piece artwork is by Colin M. L. Burnett. Python-chess documents the
piece images as available under the GFDL, BSD and GPL licences. These credits
apply to the third-party artwork and do not assign a licence to the project's
methods or prose. Preserve the artwork credits in redistributed reading copies.
