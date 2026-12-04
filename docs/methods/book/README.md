# Method books

Download a method book and open the HTML in a browser. Each book teaches the method with diagrams, a complete illustrated game and exercises with answers. To play through a technical example in a chess program, open an annotated PGN.

| Method | Method book | Technical examples |
| --- | --- | --- |
| KRK half-board | [Read the book](krk-half-board-method-book.html) | [Instructions and examples](../krk-half-board-method.md#explanations) |
| KRK quarter-board | [Read the book](krk-quarter-board-method-book.html) | [Instructions and examples](../krk-quarter-board-method.md#explanations) |
| KQK Knight Follow | [Read the book](kqk-knight-follow-method-book.html) | [Instructions and examples](../kqk-knight-follow-method.md#explanations) |

The [annotated game index](../examples/README.md) groups further examples by the decision you want to practise. To print the current book, open its HTML and choose **Print** or **Save as PDF**. The [half-board print edition](../../../output/pdf/krk-half-board-method-book.pdf) is an earlier edition. The project's print editions are generated from the HTML during release preparation.

## Keep the quarter-board quotations in sync

The KRK quarter-board book takes its opening definitions, all five phases and the rare corner start mate from the [formal instructions](../krk-quarter-board-method.md). Each illustrated phase opens with its complete formal text, including notes. The same source supplies the quotations beside the examples and the collected playing instructions. To refresh the book after a change to the source, run these commands from the repository root.

```text
python tools/sync_quarter_book.py --write
python tools/sync_quarter_book.py --check
```

Edit the explanations and captions directly in the HTML.

## Check the examples against the current methods

The focused checker independently replays chess legality, checks the final
mate and draw history, and sends each move and rule label to the production
controllers with their actual remembered state. It rejects a deliberately
false rule annotation as a negative control.

On Linux, or in Ubuntu through WSL on Windows:

```text
cargo build --lib --target-dir target/wsl-tests
rustc --edition=2024 tools/checks/illustrated_game_moves.rs --extern krk_and_kqk=target/wsl-tests/debug/libkrk_and_kqk.rlib -L dependency=target/wsl-tests/debug/deps -o target/wsl-tests/illustrated-game-moves
python3 tools/checks/illustrated_guides_check.py --controller target/wsl-tests/illustrated-game-moves
python3 tools/checks/companion_walkthrough_features.py --controller target/wsl-tests/illustrated-game-moves --output target/companion-walkthrough-features.json
python3 tools/checks/half_companion_complete_games.py --controller target/wsl-tests/illustrated-game-moves --output target/half-complete-games.json
python3 tools/checks/quarter_companion_construction.py --controller target/wsl-tests/illustrated-game-moves --output target/quarter-construction.json
python3 tools/checks/knight_follow_complete_game.py --controller target/wsl-tests/illustrated-game-moves --output target/knight-follow-complete.json
python3 tools/doc_gates.py
```

Use `--method krk-half-board` with the game checker to replay only the half-board games. The checker verifies the recorded game sources against their pinned commits and writes its result under `target/`.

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
python3 tools/checks/krk_half_method_book_html_check.py docs/methods/book/krk-half-board-method-book.html target/krk-half-graph.tsv
python3 tools/checks/krk_quarter_book_html_check.py docs/methods/book/krk-quarter-board-method-book.html target/krk-quarter-graph.tsv
python3 tools/checks/kqk_knight_follow_book_html_check.py docs/methods/book/kqk-knight-follow-method-book.html target/kqk-knight-follow-graph.tsv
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
[check of 2026-11-28](../../../decisions/method-books-why-the-method-works-check-2026-11-28.md)
gives its results.
