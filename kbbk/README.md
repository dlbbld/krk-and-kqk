# KBBK Central Pair development controller

Read the [playing instructions](../docs/methods/kbbk-central-pair-method.md)
or replay the [eighteen annotated games](../docs/methods/examples/README.md#kbbk-central-pair-development).
This crate has its own manifest, board, controller, executable, verification
and tests. Run the commands below from the repository root. On Windows the
executable ends in `.exe`.

**Open problem.** The [bishop-only check](#check-the-bishop-only-objective)
fails for this draft. The 32-move mating bound includes king moves
before the pair is ready. When White's king starts in a corner, it stays
there until the pair is ready or a bishop gives mate. In all 768 starts
where [rule 1.7a applies](../decisions/kbbk-six-square-entry-2026-12-22.md),
White forms the pair within eight moves and mates within thirty.

## Try a game

Use Rust with edition 2024 support. The Rust program has no third-party dependencies.

```sh
cargo build --release --locked --manifest-path kbbk/Cargo.toml
kbbk/target/release/kbbk_daniel choose "8/8/8/8/4k3/8/8/2B1KB2 w - - 0 1"
kbbk/target/release/kbbk_daniel play "8/8/8/8/4k3/8/8/2B1KB2 w - - 0 1" f1g2 e4e5
kbbk/target/release/kbbk_daniel line "8/8/8/8/4k3/8/8/2B1KB2 w - - 0 1"
```

The first position allows **1.Bb2** and **1.Bg2+**. Jerry plays **1.Bg2+**.
After **1...Ke5**, play **2.Bb2+** to control all four central squares.
Give `play` the original FEN and the moves so far in UCI notation.
This preserves the board picture and unfinished manoeuvres. Using `choose`
on a new starting position begins the procedure again.

| Command | Result |
| --- | --- |
| `choose "FEN"` | Every permitted first move, including ties |
| `play "FEN" [move ...]` | Every next choice for the side to move, or just the header at mate |
| `line "FEN"` | A longest permitted line from that start |
| `longest` | A longest permitted line over all starts |
| `audit` | All-start results, counts by rule and a starting FEN attaining the maximum |
| `build-id` | Runtime source identity of this KBBK build |

Enter a canonical six-field FEN with White to move, opposite-colour White
bishops, no castling or en passant rights and halfmove clock zero.
The program rejects the two families of drawn starts. The move commands
print tab-separated rows with the actual FEN before the move, the actual
move in UCI notation and the number and name of White's rule or step.
A square in a rule name always refers to the current board picture.

## Practise in a chess GUI

Build the separate [training engine](../uci/kbbk/src/main.rs).

```sh
cargo build --locked --release --manifest-path uci/kbbk/Cargo.toml
cargo test --locked --release --manifest-path uci/kbbk/Cargo.toml
```

Install `uci/kbbk/target/release/kbbk_uci` as a UCI engine in your chess
program. Set up one of these positions, play White and give Black to
the engine. Open a linked score to compare your play.

| Exercise | Starting FEN |
| --- | --- |
| [Jerry's corner game](../docs/methods/examples/kbbk/corner.pgn) | `8/8/8/8/4k3/8/8/2B1KB2 w - - 0 1` |
| [Line up the second bishop](../docs/methods/examples/kbbk/diagonals.pgn) | `8/8/8/8/8/4k3/2B4B/K7 w - - 0 1` |
| [Check from the centre](../docs/methods/examples/kbbk/check.pgn) | `1k1K4/8/2B5/8/3B4/8/8/8 w - - 0 1` |
| [Phase zero in five moves](../docs/methods/examples/kbbk/save.pgn) | `8/8/8/8/K3B3/8/kB6/8 w - - 0 1` |
| Phase zero in six moves after [3...Kb1](../docs/methods/examples/kbbk/c2-b1.pgn) or [3...Ka1](../docs/methods/examples/kbbk/c2-a1.pgn) | `8/8/8/8/K7/8/kBB5/8 w - - 0 1` |
| [Take the long diagonals through b7 and f6](../docs/methods/examples/kbbk/ba6.pgn) | `8/8/8/8/8/4k3/4B3/K3B3 w - - 0 1` |
| [Keep our king on a1 with Bc5](../docs/methods/examples/kbbk/bc5.pgn) | `8/8/8/8/4k3/1B6/8/K5B1 w - - 0 1` |
| [Keep our king on h1 with Bd6](../docs/methods/examples/kbbk/bd6.pgn) | `8/8/8/8/4k3/1B6/7B/7K w - - 0 1` |
| [Take the six with Be4 and Be5](../docs/methods/examples/kbbk/six.pgn) | `8/8/8/8/6k1/8/1K5B/1B6 w - - 0 1` |
| [Turn the pair with Bd4](../docs/methods/examples/kbbk/turn.pgn) | `8/5k2/8/4B3/4B3/8/1K6/8 w - - 0 1` |
| [Unresolved setup in a longest defence](../docs/methods/examples/kbbk/longest.pgn) | `8/8/4k3/8/8/8/1K5B/1B6 w - - 0 1` |

In the first exercise the demonstration reaches mate in 24 moves after
15...Kc8. Try 15...Ke8 instead. After 18.Kg6 both [18...Kf8](../docs/methods/examples/kbbk/f8.pgn)
and [18...Kh8](../docs/methods/examples/kbbk/h8.pgn) meet the same three
bishop moves. With **1.Bb2 Kf3 2.Ba6** the game can last 27 moves
from that start.

In the second exercise, try **1.Be5 Kf3 2.Bb3**. After **2...Ke4**,
save the attacked bishop with **3.Bh8**. Whatever Black plays, the
bishop on b3 can now reach d5.

Both phase-zero exercises begin **1.Ba3 Ka1**. With the other bishop on
e4, play **2.Bd5**. With it on c2, play **2.Be4** first to leave b3 free
for the king. After **2...Ka2 3.Bd5+**, try both replies and compare the
order of the last two checks. If [the king defends b2 from c3](../docs/methods/examples/kbbk/defended.pgn),
start in phase one.

The lone king takes an exposed bishop, seeks a draw when possible and
otherwise delays mate. With the bishops the engine chooses a longest
permitted continuation. Its mate score counts remaining attacking moves
under that policy. Either colour can have the bishops. The adapter mirrors
the ranks for a Black attacker.

Use a GUI that sends the initial FEN and the moves played. A new bare FEN
resets the procedure. After a legal move outside the method the engine
starts the procedure again after the defender replies. A bishop capture
ends the exercise. Training scores ignore earlier clock and repetition
history. The 32-move result applies to uninterrupted method play from a
fresh winning start.

## Check the bishop-only objective

Run this check separately from the mating audit. It excludes the 96
phase-zero finishes. Every other winning start must reach the correct
central pair for either six or twelve with White's king fixed. The check
compares the draft with all legal bishop moves against every legal defence.

```sh
cargo build --locked --release --manifest-path kbbk/Cargo.toml
rustc -O --edition 2024 --extern kbbk=kbbk/target/release/libkbbk.rlib tools/checks/kbbk_bishops_only.rs -o kbbk/target/bishops_only
kbbk/target/bishops_only
```

Read the `pair` row first. The `all` column requires every permitted
choice to work. The `some` column lets White choose among ties.
The `unrestricted` column allows any legal bishop move. The second
row of results also counts earlier bishop mates. The checker reports
king moves by rule and gives example positions. **FAIL** with exit
status 1 signals an unresolved objective. Report the failures alongside
the mate bound. In the longest game above, 1.Kc2 under rule 1.2 and
3.Kd2 under rule 1.8 both move the king too soon.
See the [results](../decisions/kbbk-six-square-entry-2026-12-22.md).

## Verify and replay

```sh
cargo fmt --manifest-path kbbk/Cargo.toml -- --check
cargo clippy --manifest-path kbbk/Cargo.toml --all-targets -- -D warnings
cargo test --release --locked --manifest-path kbbk/Cargo.toml -- --include-ignored
kbbk/target/release/kbbk_daniel audit
```

The two exhaustive tests are marked ignored in quick builds. The command
above includes both. The [development record](../decisions/kbbk-six-square-entry-2026-12-22.md)
gives the source snapshot and measured results.

With Python 3.10 or later and python-chess installed, check the longest line,
export a game from a chosen start or compare all eighteen example
scores and rule labels with a fresh replay.

```sh
python tools/kbbk_validate.py
python tools/kbbk_validate.py --fen "8/8/8/8/4k3/8/8/2B1KB2 w - - 0 1" --pgn kbbk/target/example.pgn
python tools/checks/kbbk_examples.py
python tools/checks/kbbk_examples.py --engine uci/kbbk/target/release/kbbk_uci
python -m unittest discover -s tests -p test_kbbk_validate.py
```

After an instruction change, rebuild the release binary and run the tests
and audit. Use `python tools/checks/kbbk_examples.py --write` to regenerate
the eighteen PGNs and the marked score tables. Check the surrounding prose by
hand. The examples cover 36 rules and 48 move labels. The optional engine
check replays each game in both colours for 36 UCI replays. It follows
the six fixed lines (three phase-zero finishes and Jerry's three
demonstrations) and lets the engine choose the longest continuations
in the other twelve games. The checker also flags king
moves in phase one and reports early bishop mates separately.

## Implementation

- [position.rs](src/position.rs) represents the bishops by square colour.
  A Black capture exits the material class and counts as failure.
- [controller.rs](src/controller.rs) returns the full set of choices for a
  White turn. Begin with `State::default()`, call `choices(position, state)`
  and retain the chosen `next` while Black replies to `after`.
- [audit.rs](src/audit.rs) visits the permitted graph, checks repetition
  and extracts a longest line. The controller never calls this module.
- [domain.rs](tests/domain.rs) checks the legal moves and solves unrestricted
  KBBK by working backwards from mates. Its solution is used only in tests.
- [kbbk_validate.py](../tools/kbbk_validate.py) verifies the source identity
  and replays a line with python-chess. The Rust program supplies rule labels.
