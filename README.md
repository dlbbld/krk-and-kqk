# krk-and-kqk

Human-executable mating methods for **king and one piece against a lone king**,
proved complete against every legal position.

Two methods for **king and rook** are finished.  **King and queen** is next: the
same 175,168 positions, the same machinery, a different piece.

## The result

| method | converts | average | longest |
| --- | ---: | ---: | ---: |
| quarter | 100.0000% of 175,168 | 21.006 moves | 32 |
| half-board | 100.0000% of 175,168 | 16.322 moves | 33 |

Neither leaves a single choice undetermined: wherever two moves would otherwise
be equal, a stated rule decides between them.  "Converts" means against optimal
defence, by backward induction to a fixpoint over every legal Black reply — not
a sample, not a trace.

## Start here

**[docs/krk-half-board-method.md](docs/krk-half-board-method.md)** — the
half-board method written out as instructions, with the figures every rule
carries.  **[docs/krk-quarter-board-method.md](docs/krk-quarter-board-method.md)**
— the quarter-board method's cage definition; its rules are not written out
yet.

## Reproducing it

Nothing is downloaded and no tablebase is needed: the exact table is computed
from scratch.  The only dependency is `python-chess`.

```bash
cargo build --release --bin krk_daniel
./target/release/krk_daniel selftest
./target/release/krk_daniel --quarter full
./target/release/krk_daniel --daniel  full
```

An independent replay, in a separate chess library, of games the audit claims:

```bash
.venv/bin/python tools/krk_validate.py --quarter
.venv/bin/python tools/krk_validate.py --daniel
```

A complete game from any position, every move checked for legality and the mate
confirmed:

```bash
printf '8/8/8/8/2k5/8/3K4/R7 w - - 0 1\n' | .venv/bin/python tools/krk_pgn.py --quarter
```

## What is in here

    src/bin/krk_daniel.rs   both methods, the exhaustive audit, the exact table
    tools/krk_graph.py      roots, action maps, backward induction
    tools/krk_validate.py   the independent replay validator
    tools/krk_pgn.py        the PGN generator
    tools/regen_published_games.py   every example game, regenerated and checked
    tests/evidence_harness.py        97 cases that test the checkers
    docs/                   the audits, the decision packets, the review record
    docs/archive/           the ownership record, no longer maintained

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

`docs/archive/` holds the record of how each rule was settled.  It answered
*whose rule is this*, which was a way of checking the method was understood
rather than merely measured.  That check is finished and the record is kept
unmaintained.
