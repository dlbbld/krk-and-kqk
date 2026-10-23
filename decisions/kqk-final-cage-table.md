# KQK final cage defined by its table square

Adopted by Daniel on 2026-10-23. Exact instruction/checker commit:
`efdd3718251df197c4adfe7c22720d04f6a7da5d`. Production source remains
`a35ab95a320f93c4379bcf66fd21a1687e5ef012`, runtime `b0fa722997975e2f`;
this adoption changes no Rust source, permitted move or continuation.

## Approved wording

Both KQK quarter-board and knight approach now say:

> **Final cage.** A one-line cage with our queen on its cage lock square.

> **Cage lock square.** The square specified in the table for the cage's corner
> and rank or file orientation.

The one-line-cage definition and the two four-row rank/file finishing tables
are identical in both methods. Knight approach adopts quarter-board's table
layout so that the new definition identifies a row independently of whether
the final cage is already present. All eight lock, support and mating squares
retain their previous coordinates. The existing geometric cage definition
already requires our king outside the whole block.

The instruction to keep the queen fixed while approaching is no longer
embedded in the cage-lock definition. The existing M1 king-only action and
the explanations continue to provide that play. No new safety condition,
phase entry, continuation or mating shortcut is adopted.

## Exhaustive check and its scope

The committed [table checker](../tools/checks/kqk_final_cage_table_check.py)
reads the eight rows from each document, verifies the approved definition
sentences and derives the cage's corner and orientation geometrically.
The tables agree exactly. On every one of the 144,508 legal White-to-move
positions, its final-cage predicate and all three finishing squares match
the shared production detector. Exactly 896 positions are final cages;
there are zero predicate or coordinate differences.

This covers every legal start and every position after Black's reply in
both methods. Knight approach's written K2/F3 final-cage tests instead take
place immediately after White's move. The checker separately scans the
complete reached graph: all 33,200 K2 and 36,888 F3 White choices give the
same final-cage result under the new table definition and old detector.
No controller change is necessary.

The scope is the method's actual recognition points, not arbitrary
checked-Black positions between turns. The new definition is geometric;
it does not ask the player to count legal Black replies or squares attacked
by our king. This is a wording-equivalence check in the stated scope, not
a fresh blinded review, human-usability assessment or new mating census.

All five continuation-text checks, documentation gates and all uniqueness
markers pass. The current source identity permits verification against the
retained complete marker counts. Smoke preparation of fresh instruction-only
packets succeeds for both methods; no independent review was run here.
The earlier 100 native Rust and 59 Python tests apply to the unchanged code;
they were not repeated for this wording-only adoption.

## Exact retained evidence

The [receipt](evidence/kqk-final-cage-table/geometry.json) was generated only
after the instructions, checker and dependencies were committed at `efdd371`.
It records the exact input/document/checker hashes and runtime/binary identity.
The raw UTF-8 LF receipt SHA-256 is
`722316a9b826443fa09008e701e1548150c2756e4378cc40c7ea5ab69149441f`.
The checker's LF-normalized SHA-256 is
`2d56a1a1508d016b7ad803716946a8f5c276a501f9620fb744230a3992a893aa`.
Local Git attributes retain LF receipt bytes.

To reproduce, check out `efdd371`, build the release binaries and run:

```text
python -X utf8 -B tools/checks/kqk_final_cage_table_check.py --output target/new-final-cage-table.json
```

The proposed common phase-zero presentation remains a separate, unadopted
item in [TASKS.md](../TASKS.md). The existing phase-entry instructions and
publication gate are unchanged.
