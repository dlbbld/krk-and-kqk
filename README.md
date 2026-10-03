# krk-and-kqk

Human-executable mating methods for **king and one piece against a lone king**,
with exhaustive audits. The repository contains two KRK
methods and one physically independent KQK method.

## The result

| method and audited population | converts | average | longest |
| --- | ---: | ---: | ---: |
| quarter-board KRK, adopted C+B Q1 check, prior measurement of 175,168 starts | 100.0000% | 23.828 moves | 33 |
| half-board KRK, 190,512 reachable position-plus-axis states | 100.0000% | 21.818 moves | 47 |
| KQK, 144,508 starting positions | 100.0000% | 11.810 moves | 30 |

Where a method deliberately leaves a choice free, every allowed choice is
included. "Converts" means against optimal defence, by backward induction to a
fixpoint over every legal Black reply — not a sample, not a trace. The
half-board population is larger because the held rank/file axis is remembered;
its Quick positions are reported separately in the method document.

Quarter-board Quick is now split into Q1, Q2 and Q3 without changing the
startup shapes. C and B check Q1 first. The earlier authorised measurement
of this same combination mated from all 175,168 starts, keeping every allowed
White choice and Black reply and counting each start's longest line.
**The latest implementation has been reviewed by inspection only; no fresh
harnesses, tests or measurements have run.** See
[the alignment review](review/quarter-q123-alignment.md) and
[the earlier measurement record](review/quarter-corner-check-results.json).

## Start here

**[docs/krk-half-board-method.md](docs/krk-half-board-method.md)** — the
half-board method written out as instructions, with the figures every rule
carries.  **[docs/krk-quarter-board-method.md](docs/krk-quarter-board-method.md)**
— the complete quarter-board instructions. **[docs/kqk-cage-knight-method.md](docs/kqk-cage-knight-method.md)**
— the king-and-queen instructions.

## Reproducing it

Nothing is downloaded and no tablebase is needed: the exact table is computed
from scratch.  The only dependency is `python-chess`.

```bash
cargo build --release --bins
./target/release/krk_daniel selftest
./target/release/krk_multi quarter-free
./target/release/krk_daniel --daniel  full
./target/release/kqk_daniel selftest
```

An independent replay, in a separate chess library, of games the audit claims:

```bash
.venv/bin/python tools/krk_validate.py --quarter
.venv/bin/python tools/krk_validate.py --daniel
.venv/bin/python tools/kqk_validate.py --n 400
```

A complete game from any position, every move checked for legality and the mate
confirmed:

```bash
printf '8/8/8/8/2k5/8/3K4/R7 w - - 0 1\n' | .venv/bin/python tools/krk_pgn.py --quarter
```

## What is in here

    src/board.rs            material-neutral three-piece board operations
    src/core.rs             KRK-only legality, move generation and exact table
    src/half.rs             half-board method only
    src/quarter.rs          quarter-board method only
    src/quarter/instructions.rs   current quarter-board allowed moves
    src/bin/krk_daniel.rs   KRK driver and report modes
    src/kqk.rs             KQK method only
    src/kqk/position.rs     KQK legality, move generation and FEN conversion
    src/kqk/instrumentation.rs   KQK diagnostic counters and controls
    src/bin/kqk_daniel.rs   KQK executable entry point
    src/bin/kqk_daniel/     command dispatch, measurements and diagnostic variants
    tools/krk_graph.py      roots, action maps, backward induction
    tools/krk_validate.py   the independent replay validator
    tools/krk_pgn.py        the PGN generator
    tools/regen_published_games.py   every example game, regenerated and checked
    tests/evidence_harness.py        105 results that test the checkers
    docs/                   the methods and their current audits

## Why there is an evidence harness

The audit checks the method.  The harness checks the checkers: it breaks things
on purpose and confirms the guards catch them, and catch them for the right
reason.

It exists because early on the validator reported *"400/400 verified"* for a
configuration with 3,252 known failures.  A checker that passes everything looks
exactly like one that works, until you feed it something it must reject.

```bash
.venv/bin/python tests/evidence_harness.py
```

## Where the rules came from

The methods are Daniel's.  The two that decided the quarter-board method were found at
the board rather than in a measurement: *our king never leaves the rook*, and
*our king never steps onto a square of the cage the rook builds* — including the
case where our own king stands on a wall and so opens it.

The documents state the final method.  How each rule was arrived at is in the
commit history and the review record, not in front of the reader.
