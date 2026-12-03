# How many games reach each method’s maximum?

Each of the three methods has several complete games attaining its maximum, even from the same starting position and after identifying rotations and reflections. Describe any one such example as **a longest defense**.

| Method | Maximum in White moves | Starting positions attaining it | Distinct starts up to symmetry | Complete games attaining it | Distinct games up to symmetry |
| --- | ---: | ---: | ---: | ---: | ---: |
| KRK half-board, fixed direction | 37 | 60 | 8 | 78,408,192 | 9,801,024 |
| KRK quarter-board | 36 | 1,096 | 137 | 28,042,562,880 | 3,505,320,360 |
| KQK Knight Follow | 31 | 56 | 7 | 1,400 | 175 |

The lengths include the mating move. Each starting position has White to move, a fresh fifty-move count and no castling rights. A game is its starting position together with the moves of both sides through checkmate. To compare two games by symmetry, rotate or reflect the starting board and the *entire* move sequence together. The same transformation applies throughout, and the colours and piece identities stay fixed.

## Two continuations from one start

| Method | Position (White king, White rook or queen, Black king) | Complete games reaching the maximum from this exact start | Where two examples first differ |
| --- | --- | ---: | --- |
| KRK half-board | Ka1, Rc1, Kb3 | 347,712 | After 1.Rh1, both 1…Kc2 and 1…Kc3 allow 37 moves. |
| KRK quarter-board | Kb1, Rh8, Ke3 | 25,586,280 | After 1.Ra8 Kd2 2.Ra1 Kc3 3.Ra2 Kb3 4.Ka1, both 4…Kb4 and 4…Kc4 allow 36 moves. |
| KQK Knight Follow | Ka1, Qh3, Kc2 | 25 | Both 1.Qh1 and 1.Qh8 allow 31 moves. |

These are the starts of the three annotated maximum-length PGNs at [the example snapshot](https://github.com/dlbbld/krk-and-kqk/tree/e54744832962f9fae8e297b599a1bd1a591e4b58/docs/methods/examples). Only the identity transformation returns all three pieces to their original squares at these starts. The two examples in each row are therefore distinct even up to board symmetry. The [results](evidence/longest-games-up-to-symmetry-2026-12-03/counts.json) include their six complete scores, the count from each representative start, and the SHA-256 of each input graph. In each representative’s `squares` field the order is White king, White rook or queen, Black king.

## How the games were counted

The [checker](../tools/checks/longest_game_symmetries.py) independently placed the three pieces on the board and compared all legal starting positions with the graph roots, one for one. This covered 175,168 starts for each rook method and 144,508 for Knight Follow. It checked the length recorded at every board-and-method state against every outgoing edge. A mating move has length one. Otherwise the longest length is one White move plus the greatest length of a successor.

At a 37-move start, for instance, only moves and replies which leave a 36-move continuation can begin a longest defense. The checker repeats that calculation down to mate. If two internal choices produce the same White move and Black reply, the player has seen a single pair of moves. The checker keeps *all* method states that could follow that pair and counts a later difference only when one of the played moves differs. This also handles a choice of cage direction that has yet to distinguish two games on the board.

The checker then brings all rotated and reflected copies of a maximum start into one orientation. It checks that every copy permits exactly the same move histories after transformation. For a start with no symmetry of its own, that gives the final count for its group. The half-board position Ka1, Rd4, Kc3 has only four distinct orientations. Reflection in the a1–h8 diagonal fixes the three pieces. Each complete game from that board pairs with a different reflected game, so its 2,318,080 games give 1,159,040 distinct games up to symmetry. All other maximum starts occur in groups of eight.

As a separate check on the counting procedure, an explicit enumeration constructed all 1,400 Knight Follow histories and transformed every square in each complete sequence using the `python-chess` bitboard reflections. It found the same 175 distinct games. A small branching control gave two method states the same initial move pair and two continuations each, with one continuation shared. The counter returned three distinct move histories.

## Reproduce the measurement

Use checker commit [`c7d956c5`](https://github.com/dlbbld/krk-and-kqk/commit/c7d956c53ea85a3e5654accb2c9668a398b8923f). The SHA-256 of the checker at that commit is `f429bfff83591c5e148f68d2da0bf4dccb17d3e66147cb55c66f09b081640450` with LF line endings. The measured production source is present at that same commit and at [`970a2904`](https://github.com/dlbbld/krk-and-kqk/commit/970a2904ed1a5c958729d3f1aa303e47f374c2d4). All three graphs reported runtime source identity `443117dacc17f82e`. The measurement used the Linux binaries under WSL and `python-chess` module version 1.11.2. Fresh exports reproduced the two reused graph inputs byte for byte.

To reproduce the measurement, run these commands from the checker commit with Python 3.11 or later and the `chess` module installed.

```sh
CARGO_TARGET_DIR=target/wsl-tests cargo build --release --bin krk_daniel --bin kqk_daniel
target/wsl-tests/release/krk_daniel --half graph > target/longest-symmetry-half.tsv
target/wsl-tests/release/krk_daniel --quarter graph > target/longest-symmetry-quarter.tsv
target/wsl-tests/release/kqk_daniel graph > target/longest-symmetry-queen.tsv
python3 tools/checks/longest_game_symmetries.py target/longest-symmetry-half.tsv target/longest-symmetry-quarter.tsv target/longest-symmetry-queen.tsv > target/longest-symmetry-counts.json
```

With LF line endings the result JSON has SHA-256 `fcbaab243079690f60e3545d1ae9e93f0b4be9dae303089b2bd84b0aefefebf9`.
