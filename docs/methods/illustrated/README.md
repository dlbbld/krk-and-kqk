# Illustrated companions

For KRK half-board, start with **The KRK Half-Board Method Book**, the
player-facing development draft. The opening pictures show the whole plan.
The HTML master opens with the rook fence, explains the king approach and mate
trap, and follows a complete game from the first check to mate. The construction
lessons cover the uncommon starts. The file-play appendix has its own boards,
instructions and copyable game. The historical comparison gives the 37- and
47-move games from the same start, both in rank play.

[Open the current HTML book](krk-half-board-method-book.html),
[read the frozen print edition (PDF)](../../../output/pdf/krk-half-board-method-book.pdf)
or replay the [rank game](../examples/krk-half-method-book-game.pgn) or
[file game](../examples/krk-half-method-book-file-game.pgn) as annotated PGN.

The [editorial notes for Claude Code](krk-half-board-method-book-notes.md)
explain Daniel's teaching choices and identify positions to examine during review.

For KRK quarter-board, **The KRK Quarter-Board Method Book** teaches how to
keep the rook guarded and shrink a rectangle towards its corner.
The standalone HTML includes a playing guide, a complete teaching game and
its diagonal reflection, worked exercises and a 36-move longest defence.
[Open the quarter-board book](krk-quarter-board-method-book.html) or read the
[book-only review notes for Claude Code](krk-quarter-board-method-book-notes.md).

For KQK Knight Follow, **The KQK Knight Follow Method Book** shows how the
queen follows the lone king to a two-square cage and how the white king
then supports mate. The standalone HTML includes the playing guide, a
15-move teaching game, worked exercises and the 31-move longest defence.
[Open the Knight Follow book](kqk-knight-follow-method-book.html) or read the
[book-only review notes for Claude Code](kqk-knight-follow-method-book-notes.md).

The [island-book editorial requirements](island-book-requirements.md) describe
the shared approach to teaching, diagrams, checks and editions.

Start with the overview pictures, then follow a complete game. Each White
decision names its phase and rule and explains that particular move. The
exact playing instructions remain authoritative; the companions add no rule.

| Method | Repository guide | Printable PDF |
| --- | --- | --- |
| KRK half-board | [Illustrated guide](krk-half-board.md) | [PDF](../../../output/pdf/krk-half-board-illustrated.pdf) |
| KRK quarter-board | [Illustrated guide](krk-quarter-board.md) | [PDF](../../../output/pdf/krk-quarter-board-illustrated.pdf) |
| KQK Knight Push | [Illustrated guide](kqk-knight-push.md) | [PDF](../../../output/pdf/kqk-knight-push-illustrated.pdf) |
| KQK Knight Follow | [Illustrated guide](kqk-knight-follow.md) | [PDF](../../../output/pdf/kqk-knight-follow-illustrated.pdf) |
| KQK quarter-board | [Illustrated guide](kqk-quarter-board.md) | [PDF](../../../output/pdf/kqk-quarter-board-illustrated.pdf) |
| KQK half-board | [Illustrated guide](kqk-half-board.md) | [PDF](../../../output/pdf/kqk-half-board-illustrated.pdf) |

These development companions illustrate the playing instructions through
annotated games and diagrams. Readers are welcome to try the methods and
share feedback for future versions.

In the walkthroughs and short entry cases, Black's replies are selected to
illustrate rules, not to claim longest defence or optimal play. The three
article methods also have separately labelled longest-defence sections.
These show a longest permitted line across all allowed White choices and
legal Black replies, not optimal White play. Every example has a complete
annotated PGN in [the examples folder](../examples/). The main walkthroughs
and supplementary diagrams illustrate the selected methods. Rule coverage is
checked across the retained PGNs; it is not a requirement to illustrate every
rule in the reader's companion.

All six methods have a companion since 2026-11-15. KQK Knight Push, KQK
quarter-board and KQK half-board are [frozen methods](../../../FROZEN.md):
their companions complete the record and are not maintained further. No
experimental Knight Push variation is used.

All current rule references use [phase-based numbers](../../rule-numbering.md).
PGN source headers identify the original committed game source; the numbering
check permits only the declared display-label/help substitutions before current
controller replay. Historical evidence and filenames keep their original labels.

## Diagrams and captions

The three overview pictures are checkpoints after Black's reply, or at mate.
Each walkthrough diagram is before White's move. The orange arrow shows White's
move; a smaller, thinner blue arrow shows the selected Black reply that follows
it. The arrows represent successive moves, not simultaneous choices. The mating
diagram shows the result after White's move and has no reply arrow. Pale shading shows
the current cage. A green ring marks the current approach or waiting target
only when the selected rule uses that target. In KRK quarter-board one-line
cage preparation, soft red rings mark both fixed cage lock squares. Retain
them before the rook waiting move, showing both pieces on their lock squares;
omit them in mating diagrams. All boards keep White at the
bottom. In Knight Follow, the same soft red rings mark the occupied queen cage lock
square and the king support mating square; the diagram of a mating move omits
both rings, whether it shows the position before or after the move.
The captions always state Black's reply and distinguish a mating task
from the ordinary phase rules.

The full game title appears only on the game's first page. Continuation pages
keep the small game-number/move-range header for orientation.

The half-board guide has two complete main games: rank play and its rank/file
transpose. Each starts without a cage: the rook goes to a king-free edge line,
then a corner, then builds a depth-five cage on move 3. Each shows all
seven rules of the chosen direction. The mate-trap check comes early, on move 5.
The refusal variation is illustrated first and mates on move 7; retreat leaves
a depth-four cage and the main line continues to opposition mate on move 15.
The first non-mating opposition check is on move 7, after the trap. The first
two king approach moves are diagonal, then
straight. Before these games, a dedicated **Phase zero examples** section shows
0.1 (kings sharing a file) and then its exact transpose, 0.2 (sharing a rank).
Each has three diagrams, including the final mate, with plain step headings:
Prepare rook waiting move, Rook waiting move, and Rank mate or File mate.
The earlier 0.2 example starting with a file cage and the 1.4 corner example
remain in the checked PGN collection, but are not illustrated in the companion.
A longest-defence section
then shows a 37-move game as one opening diagram and a copyable PGN with its
starting position and the rule of each White move in curly-brace comments.
Its [annotated PGN](../examples/krk-half-illustrated-longest.pgn)
reuses the retained [37-move witness](../../../decisions/evidence/krk-half-mate-trap-integration-2026-11-01/longest-1.pgn),
with current rule headings and source identity checked by controller replay.
The [completed high-level review](../../../decisions/gemini-high-level-krk-half-2026-11-16.md)
independently confirms the 37-move maximum.
The quarter-board guide has two 18-move main games, with the file game an exact
transpose of the rank game. They start unconnected and without a quarter cage.
Move 1 connects; move 2 steps the rook off the shared line; move 3 builds a
24-square cage. After Black moves away, move 5 shrinks directly with the rook
while the king stays put. Later moves show the two-move shrinking manoeuvre and
the other reduction and preparation rules. Seven entry diagrams cover 1.1
with its three-move manoeuvre and with its single mating move, 2.1, alternative
connection rules 1.4 and 1.2, and the one-move mates 5.R1 and 5.F1.
It ends with the longest defence of 36 White
moves, shown as one diagram and the complete line with the rule of each move. Knight Push has four main games,
two showing a one-line cage followed by phase four, and one entry case for
4.4. Knight Follow has one complete fifteen-move main game: no one-move cage
construction is available, so the queen first reaches the king-free a-file.
It builds on move 2 and moves to knight distance on move 3. Move 4 is the
essential king waiting move: no queen rule supplies a move. The queen then
follows, inverts from the a-file on move 7, returns to knight distance on
move 8 and follows to the target cage on move 9. The king's final route
e1-d2-c3-c4-c5-c6 has two diagonal steps followed by three straight steps to
the fixed support mating square. Seven short entry examples show the corner
mate of phase zero, a building move next to both kings, both outcomes of a
1.2 move, rule 2.2, the corner finish that avoids stalemate, and a following
move that enlarges the cage; the other PGNs remain in the checked
collection. It ends with the longest defence of 31 White moves,
shown like the quarter-board one. The KQK quarter-board guide has two main games and
three entry cases: 1.4, the edge-opposition case of 3.5, and 4.4. The KQK
half-board guide has one rank-play and one file-play game and five entry
cases: 1.4, 2.R2, both diagonal checks 2.R3 and 2.F3, and the check push
2.F5. Each short entry diagram shows the decision described in its caption.
The caption gives the complete line and links to the
full PGN. This distinguishes an illustrated occurrence from a whole-game
walkthrough. Parenthesized numbers identify steps within a manoeuvre, for
example KRK quarter-board 3.2(2), 5.R2(2) and 5.F2(2). The three current
companions omit the rule map: coverage remains a verification concern,
checked by the tools rather than presented as a player-facing table. The
frozen companions retain their existing presentation.

Knight Push also begins with an interior-queen problem: our king blocks one
construction route and Black attacks another. Its first three decisions show
the edge-to-corner-to-cage sequence, followed by a diagram of the resulting
cage; the accompanying PGN continues through mate. The rook games likewise
explain why their first direct construction or connection is unavailable.
Knight Follow's complete game starts from the same kind of problem: an unsafe
square and our own king prevent the first construction. It shows the edge-file
preparation without needing a corner move. The earlier three walkthroughs,
including the edge-and-corner route, remain as checked PGNs in the collection.

Example selection should expose the problem each preparatory or exceptional
rule solves, as well as covering its label. Distinguish blocked routes, unsafe
destinations and geometry that is not yet the defined cage. A route required
after a particular reply is not necessarily unavoidable under every choice
from the original starting position.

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

To check only the KRK half-board games, add `--method krk-half-board`
to the checker command. Either way the checker verifies each game's recorded
source identity against its pinned commit, requires the pinned sources to
equal the current ones, and checks the moves and labels against the current
library. Since 2026-11-17 the games of the three article methods are pinned
to the commit that names the manoeuvre steps, whose sources equal the current
ones. The games of the frozen methods keep their earlier pin; the checker
accepts the exact approved changes since then. The checker's local result
goes under ignored `target/`.

The walkthrough-feature checker verifies the specific king routes and checking
techniques in the two new first games. It also replays both complete branches
of the half-board game's PGN, including the retreat variation, against the
current stateful controller. The two construction checkers additionally verify
the current complete KRK games, their exact rank/file transposition, preparatory
routes and requested shrinking features. The general checker covers PGN main lines.

## Artwork credits

Boards are generated with [python-chess](https://python-chess.readthedocs.io/en/latest/svg.html).
The chess-piece artwork is by Colin M. L. Burnett. Python-chess documents the
piece images as available under the GFDL, BSD and GPL licences. These credits
apply to the third-party artwork and do not assign a licence to the project's
methods or prose. Preserve the artwork credits in redistributed reading copies.
