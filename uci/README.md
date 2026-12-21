# Play against the three methods

These UCI engines train the published KRK half-board, KRK quarter-board and KQK Knight Follow methods. Build them with the commands below.

For two bishops, see the separate [KBBK Central Pair development engine](../kbbk/README.md#practise-in-a-chess-gui).

1. In your chess GUI, add the matching executable as a UCI engine.
2. Open the exercise PGN, choose a game and start playing from its displayed position. You can also paste any position from the [FEN list](training/training-positions.txt) into the GUI.
3. Play White and assign the engine to Black.

| Method | UCI executable on Windows | Exercise PGN |
| --- | --- | --- |
| KRK half-board | `krk_half_uci.exe` | [Six positions](training/krk-half-board.pgn) |
| KRK quarter-board | `krk_quarter_uci.exe` | [Four positions](training/krk-quarter-board.pgn) |
| KQK Knight Follow | `kqk_knight_follow_uci.exe` | [Three positions](training/kqk-knight-follow.pgn) |

With the rook or queen, the engine chooses the **slowest move permitted by the method**. With the lone king, it chooses the **best defence** against that policy. It takes an exposed piece for a draw whenever possible. Otherwise it chooses the legal move that delays mate the longest. The engine recalculates after each move you actually play. It uses the reference implementation and needs no tablebases.

The engines accept any legal position with their respective material, with either colour owning the piece and either side to move. When Black owns the piece, the engine reflects the ranks and applies the same method to Black. KRK setups can retain castling rights. The method uses its ordinary moves in those positions. If a player castles legally, the engine continues from the new position. In the paper's starting domain the longest games under this scoring take 37, 36 and 31 White moves respectively.

## Choosing a direction

**KRK half-board.** Exercises 1–4 each take 37 moves. Every longest line in exercise 1 uses rank play and ends on rank one. Its diagonal reflection is exercise 2, which ends on the a-file. Exercises 3 and 4 cover rank eight and the h-file. In exercises 5 and 6 the direction is forced even if the player chooses a faster permitted move against longest defence. The longest line from each takes 36 moves.

**KRK quarter-board.** The first three starts take 36 moves. The engine line for exercise 1 ends on rank one and its mirror for exercise 2 ends on the a-file. Other permitted choices can change the finishing edge. In exercise 4 every permitted White continuation mates on rank one against longest defence.

**KQK Knight Follow.** The three exercises are geometrically distinct. The first two take 31 White moves. The third, with the king and queen adjacent, takes 24.

## Building and using the engines

From the repository root, run

```sh
cargo build --manifest-path uci/Cargo.toml --release --locked --bins
```

Cargo writes the engines to `uci/target/release/`. Use the starting FEN and its move history when resuming a game so the controller can remember earlier instructions. A standalone FEN starts the method on the attacking side's next turn. After a legal off-method move the defender evaluates replies assuming the attacker resumes the instructions. The exercises begin with a zero half-move clock. Distances count attacking moves to mate. The GUI handles draw claims and clocks.

## Checking the trainers

From the repository root, run the exhaustive position test for the three engines:

```sh
cargo test --manifest-path uci/Cargo.toml --locked --release --bins -- --ignored all_endgame_positions
```

To replay the exercises against the reference move graph, install Python and
`python-chess`. For example, these commands check the half-board exercises
and write their complete continuations to a PGN:

```sh
cargo run --release --bin krk_daniel -- --half graph > half.tsv
python3 uci/checks/uci_training.py half half.tsv uci/target/release/krk_half_uci uci/training/krk-half-board.pgn --solutions half-solutions.pgn
```

For quarter-board, export with `krk_daniel --quarter graph` and select
`quarter` in the checker. For Knight Follow, use `kqk_daniel --knight-follow graph`
and select `queen`. Use the matching executable and exercise PGN from the table.
