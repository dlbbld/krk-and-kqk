# Method books

Download a method book and open the HTML in a browser. Each book teaches the method with diagrams, a complete illustrated game and exercises with answers. To play through a technical example in a chess program, open an annotated PGN.

| Method | Standalone HTML | A4 print edition | Technical examples |
| --- | --- | --- | --- |
| KRK half-board | [Read the book](krk-half-board-method-book.html) | [Download PDF](krk-half-board-method-book.pdf) | [Instructions and examples](../krk-half-board-method.md#explanations) |
| KRK quarter-board | [Read the book](krk-quarter-board-method-book.html) | [Download PDF](krk-quarter-board-method-book.pdf) | [Instructions and examples](../krk-quarter-board-method.md#explanations) |
| KQK Knight Follow | [Read the book](kqk-knight-follow-method-book.html) | [Download PDF](kqk-knight-follow-method-book.pdf) | [Instructions and examples](../kqk-knight-follow-method.md#explanations) |

The [annotated game index](../examples/README.md) groups further examples by the decision you want to practise. Each HTML file contains its own styles, piece artwork and diagram renderer. The diagrams render offline. The A4 print edition comes from that HTML and sits beside it here.

## Adapting half-board and Knight Follow

Adapt the existing [half-board book](krk-half-board-method-book.html) and [Knight Follow book](kqk-knight-follow-method-book.html) on `codex/post-0.8.0`. Use the [shared requirements for exact alignment](method-book-requirements.md#exact-alignment-with-the-method-instructions). Each book takes its text, numbering and order from its own formal method. The quarter-board book shows how the formal phase leads into the illustrated lessons. [Quarter-board phase 1](krk-quarter-board-method-book.html#connect)

Copy each phase title exactly and head each rule lesson with its number and name. Keep orientation groups and show cases under short headings in formal order. The reading conventions may be paraphrased for players. Give the rule-order sentence in **How this is organized** before the first phase. Practice in both books starts with phase zero. Number its first question **Q0.1** and its answer **A0.1**, and restart the count in each later phase. Use the exact number and name of White’s rule or manoeuvre step in practice answers and PGN comments. Title the half-board book’s final game **A longest defence**. [Shared teaching requirements](method-book-requirements.md#teaching-the-procedure)

- **KRK half-board** has phases 0–2. Preserve both numbered constructions of the king approach square in the definitions and both three-move corner manoeuvres in phase 0. The complete phase 2 block includes **Select rank or file** followed by the seven rank rules and the seven file rules. Link 2.R5 and 2.F5 to their respective two-move trap mates inside the book. Keep **King approach** sixth and **Rook waiting move** seventh in playing order. Preserve the mirrored rank/file lessons and the self-contained appendices. [Half-board source](../krk-half-board-method.md)
- **Knight Follow** has phases 0–4. Reproduce the eight-row finishing-square table as a table. Preserve the phase 2 exit that can send play directly to phase 4, the note between 3.1 and 3.2, the target-cage check immediately after White’s Follow move, and the shared continuation after the phase 4 king moves. Show every permitted Follow choice. [Knight Follow source](../kqk-knight-follow-method.md)

Retain the checked examples, games and exercises where they illustrate the rule in context. Check the phase entry, rule priority, prescribed next move and Black’s replies when placing an example. In a phase diagram, link the number and exact name of White’s rule or manoeuvre step to the quoted instruction in the illustrated lesson where that move is taught. In a complete game, link the same caption to the corresponding rule or step in **The playing instructions**. Use descriptive captions for boards showing Black’s replies or the resulting position. [Caption requirements](method-book-requirements.md#boards-games-and-exercises)

Check the literal phase titles, numbered rule headings, practice labels and PGN annotations against each book’s formal source. Keep the existing checks of source order and placement, games, boards and reflections. Run the matching [book and graph checks](#check-the-method-books-against-the-current-methods), verify internal links, and inspect the standalone HTML at notebook size and in A4 print preview.

## Keep the quarter-board quotations in sync

The KRK quarter-board book takes its opening definitions, all five phases and the rare corner start mate from the [formal instructions](../krk-quarter-board-method.md). Each illustrated phase opens with its complete formal text, including notes. The same source supplies the quotations beside the examples and the collected playing instructions. To refresh the book after a change to the source, run these commands from the repository root.

```text
python tools/sync_quarter_book.py --write
python tools/sync_quarter_book.py --check
```

Edit the explanations and captions directly in the HTML. In all three books, **How this is organized** appears once in the illustrated introduction. The playing reference opens directly with the first formal phase. Place the mate tip beside the opening icon key. End the phase introduction with the tip on a missed step. Place the verification box after the definitions. Put the formal explanation of (*) immediately before the first illustrated phase heading.

## Keep the half-board and Knight Follow quotations in sync

The KRK half-board and KQK Knight Follow books take their definitions, phases and manoeuvres from their own formal instructions, [half-board](../krk-half-board-method.md) and [Knight Follow](../kqk-knight-follow-method.md). The same source supplies each phase opening, the rule beside each lesson, the collected playing instructions and the half-board rank and file appendices. The tool also checks the placement. The definitions follow the illustrated phase introduction and each phase block follows its heading. Every quoted rule is explained before the next, and each trap mate is quoted in the lesson of the rule that calls it. Every quotation link must have exactly one destination. To refresh both books after a change to a source, run these commands from the repository root.

```text
python tools/sync_method_book.py --write
python tools/sync_method_book.py --check
```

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

The half-board and Knight Follow checkers also read every caption heading in
the phase lessons and complete games. A board that shows White's method move
must link the exact graph label of that move, in a lesson to the quoted rule
or step and in a complete game to the playing instructions. Other boards
there need descriptive headings, except the mating board of a manoeuvre.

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
