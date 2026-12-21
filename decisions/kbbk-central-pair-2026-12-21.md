# KBBK Central Pair development measurement, 21 December 2026

**Earlier version.** For the current method see the [direct corner finish](kbbk-direct-finish-2026-12-21.md).

Daniel requested a standalone method for a king and two bishops on opposite
colours against a lone king. Central Pair is a first development proposal.
Its [instructions and games](https://github.com/dlbbld/krk-and-kqk/blob/9e3d9f741358e716ecd0681ed8251b469f1b6277/docs/methods/kbbk-central-pair-method.md)
describe the moves. This record concerns the exact executable procedure
below. The three article methods and their verification scope are unchanged.

## Result

The [audit output](evidence/kbbk-central-pair-2026-12-21/audit.tsv) gives
the following results on a labelled board, counting rotations and reflections
separately. Start with White to move, halfmove clock zero and no preceding
occurrences. A move means one White move.

| Quantity | Result |
| --- | ---: |
| Legal White starts | 2,504,128 |
| Drawn starts | 520 |
| Winning starts checked | 2,503,608 |
| Maximum over all permitted lines | 47 |
| Sum of the per-start maxima | 85,351,248 |
| Mean of the per-start maxima | 34.091299 |
| Permitted White edges | 3,813,192 |
| Black reply edges across those White edges | 16,867,104 |
| Additional White states with continuation memory | 2,040 |

The [47-move game](https://github.com/dlbbld/krk-and-kqk/blob/9e3d9f741358e716ecd0681ed8251b469f1b6277/docs/methods/examples/kbbk/longest.pgn) starts from
`8/1B6/8/8/8/8/8/K2kB3 w - - 0 1`. With both sides prolonging the game,
it ends at ply 93. The mean weights each winning starting position once.
The rule counts in the output count move edges at distinct White states,
including every step of a manoeuvre under its parent rule. They give no
probabilities of encountering a rule in a game.

## Starting domain

[The board module](https://github.com/dlbbld/krk-and-kqk/blob/9e3d9f741358e716ecd0681ed8251b469f1b6277/kbbk/src/position.rs) enumerates 64 × 32 × 32 × 64
placements, identifying each bishop by square colour. The four squares
must be distinct. The kings must be separated and Black cannot already be
in check on a White turn. No castling or en passant rights apply.

The [domain regression](https://github.com/dlbbld/krk-and-kqk/blob/9e3d9f741358e716ecd0681ed8251b469f1b6277/kbbk/tests/domain.rs) checks the move generator
against coordinate walks for both sides, including blockers, checks and
captures. It computes unrestricted distances backwards from all checkmates.
A single winning move proves a White position winning. Every legal reply
must be winning to settle a Black position. Captures leave insufficient
mating material. The test checks the resulting distances against the move
recurrences, as well as every classification by the two draw patterns.
The maximum with shortest winning play is 19 White moves. This comparison
uses a separate solver. The controller has no access to those distances.

In each of the 520 draws, every legal White move either permits a bishop
capture or stalemates Black. The [two families](https://github.com/dlbbld/krk-and-kqk/blob/9e3d9f741358e716ecd0681ed8251b469f1b6277/docs/methods/kbbk-central-pair-method.md#drawn-starts)
also explain the extra setup test. There are 48 Black positions that draw
without an immediate capture or stalemate. In one orientation our king is
on c3, one bishop on a1, the other on b3–g8 and Black's king on c1.
After ...Kb1 our king blocks the a1 bishop's diagonal beyond b2. Bb2 would
stalemate, and leaving the bishop on a1 allows its capture.

## What the method check establishes

The [graph traversal](https://github.com/dlbbld/krk-and-kqk/blob/9e3d9f741358e716ecd0681ed8251b469f1b6277/kbbk/src/audit.rs) starts at every winning White
position. It checks each move returned by the [controller](https://github.com/dlbbld/krk-and-kqk/blob/9e3d9f741358e716ecd0681ed8251b469f1b6277/kbbk/src/controller.rs),
all legal Black replies, the absence of captures and stalemates, and mate
at every terminal. A state on the active stack cannot be revisited. Each
state takes one plus the maximum successor distance, with a mating move
costing one. A missing move, cycle or distance over 50 fails the run.

During setup, the same board always gives the same choices. A repeated
board on either turn in that part would yield a cycle. From entry into
phase three, the checker also compares White boards and Black boards
separately with all their descendants, ignoring the remembered picture
and steps for equality. No board recurs within that part. Across the two
parts a board with the same side to move can therefore occur at most twice.
This also covers a potential claim by announcing the next legal Black move.

The check covers the controller's choices. The [example check](https://github.com/dlbbld/krk-and-kqk/blob/9e3d9f741358e716ecd0681ed8251b469f1b6277/tools/checks/kbbk_examples.py)
compares the numbered moves with the draft and replays the scores using
python-chess. A separate derivation of the full choice set from the written
instructions and a formal proof for KBBK are outside this measurement.

## Reproduction

The retained source commit is `9065ab13ed304c809346bcd0e45d2a0cc409c372`.
I rebuilt the crate from a Git archive of that commit and compared its
complete audit with the working build. Both returned the same rows and
runtime identity `5c4cba06f75a6e9e`. The Python calculation independently
returned that identity from the extracted files. The build uses FNV-1a
over the manifest and five Rust sources in [this order](https://github.com/dlbbld/krk-and-kqk/blob/9e3d9f741358e716ecd0681ed8251b469f1b6277/kbbk/src/lib.rs),
normalising CRLF to LF. No position file or downloaded table is an input.

| Artifact | SHA-256 |
| --- | --- |
| Rebuilt Windows release executable | `363c45b07e11b87a8d0c2c037c867382128252a46571cff6a3d77e199b571972` |
| Working Windows release executable | `63cff87eea05ce9eb5100fece4ca39152a8e4568c8fd1d7f9582b436ed10a363` |
| `kbbk/src/audit.rs`, LF | `bcd0e469500317bb483cc91e024e5b26b93a746c50153fcf64f6c06d8c190c3f` |
| `kbbk/tests/domain.rs`, LF | `ef02b0965af2248f90354bd761481c0222fedb6282dcb1141bc9f0877bd3ba04` |
| `tools/kbbk_validate.py`, LF | `3f7aaf024281a68f599c740556d16028fb9803fdc23d1e225c5bf37c149edef1` |

The two executable files differ at byte level. Use the source identity and
the output rows for replication. The run used Rust and Cargo 1.97.1 on
x86_64-pc-windows-msvc, Python 3.12.14 and chess 1.11.2. The extracted
tree passed all 18 Rust tests including the two exhaustive checks. Its
longest line passed the Python replay.

From the repository root, extract into an empty directory and run these
commands in a shell with Git, tar, Cargo, Python and python-chess.

```sh
mkdir -p kbbk/target/reproduce
git archive 9065ab13ed304c809346bcd0e45d2a0cc409c372 kbbk tools/kbbk_validate.py | tar -x -C kbbk/target/reproduce
cd kbbk/target/reproduce
cargo build --locked --release --manifest-path kbbk/Cargo.toml
cargo test --locked --release --manifest-path kbbk/Cargo.toml -- --include-ignored
kbbk/target/release/kbbk_daniel build-id
kbbk/target/release/kbbk_daniel audit
python tools/kbbk_validate.py
```
