# Review 04 — instruction

Review commit **abe36ee** on branch `kqk-method` (15 commits on top of `main`).

## Scope

The **quarter-board method**: the split of the two methods apart, the rules as
written out, the multi-valued audit, and Daniel's ruling of 2026-09-30 that
dropped eight keys.  The half-board method and KQK are out of scope except where
the split touched them.

## What to build and run

```bash
cargo build --release --bin krk_daniel --bin krk_multi
./target/release/krk_daniel selftest
./target/release/krk_multi quarter-free          # the method as ruled
QRULED=0 ./target/release/krk_multi quarter-free # the tight reading
QFREEALL=1 ./target/release/krk_multi quarter-free   # the control: must read 0
./target/release/krk_multi quarter-pure
./target/release/krk_multi audit-stateful
./target/release/krk_multi prose-cmp
.venv/bin/python tools/krk_validate.py --quarter
.venv/bin/python tests/evidence_harness.py
```

Start from a shell with no `Q*`, `AXIS`, `SWITCH`, `KING`, `ENTRY`, `PROSE`,
`STALE` or `CAGE` variable set: every one of them changes the policy being
measured.

## Figures to reproduce

| | |
| --- | ---: |
| the method as ruled, `quarter-free` | 100.0000% of 175,168, mean 21.687, worst 32 |
| free choices in it | 12,992, widest set 12 |
| the tight reading, `QRULED=0` | 100.0000%, mean 21.006, worst 32, 0 free |
| the control, `QFREEALL=1` | 0 of 175,168 |
| `quarter-pure` | 175,168 compared, 0 disagreements |
| shipped binary, `--quarter` | 100.0000%, mean 21.006, worst 32 |
| action-map digest | `70654a8291e5e656`, unchanged by all six code moves |
| harness | 97/98, the one red pre-existing |

## What I most want challenged

1. **The allowed set.**  `quarter_free_acts` in `src/bin/krk_multi.rs` takes every
   candidate tying on the deciding rule's own keys, read out of `qbest` through a
   thread-local.  Is that the set the rules allow, or does it miss a rule that
   returns without consulting `qbest`?  The same-line rule is the only one I
   found; the code checks the played move is in its own set rather than assuming
   it.
2. **The fixpoint.**  `solve_acts_worst` requires EVERY allowed move to win.
   Confirm it, and confirm `QFREEALL=1` failing is a real discrimination and not
   an artefact of illegal moves being admitted.
3. **The eighth key.**  `QLSIDE=free` gives the L route's two side squares one
   ordinal.  Is that the whole of `L-ROUTE-SIDE-ORDER`, or does the order still
   act somewhere else — the one-move branch keys by distance from the rook, which
   is the same quantity under another name.
4. **Whether the modules really share nothing.**  `src/half.rs` and
   `src/quarter.rs` should name none of each other's items; `act()` in
   `src/bin/krk_daniel.rs` should be the only function that knows both methods
   exist.
5. **The source digest.**  It now covers five files in a fixed order
   (`krk_and_kqk::SOURCE_FILES`), recomputed independently in three places
   outside the binary.  Do all four agree, and is any file that produces a
   published game missing from the list?

## Known and not defects

- **97/98, one red**: 197 loose moves in `docs/krk-half-board-method.md`, from two
  hand-written blocks with only a `[FEN]` header.  Pre-existing, half-board scope,
  and Daniel's call whether those blocks become published games.
- **Two ledger keys not dropped**, neither by choice: the confinement widening
  changes a rule's reach rather than a choice inside it, and Wait's unrestricted
  selector is a second way into a rule — deleting it leaves 12 roots with no move.
- **The four `docs/for-daniel-*-decision.md` packets** carry prose from before
  2026-08-29.  Their games regenerate correctly; the figures around them do not.
- **`src/bin/kqk_daniel.rs`** is not covered by the forbidden-possessive gate and
  carries 18 hits.  King-and-queen debt, recorded rather than fixed here.
- **`review/` is not language-checked.**  Only `docs/`, `src/`, `tools/*.py` and
  `tests/*.py` are, so this file is not gated.  Worth closing.

## Retractions in this branch, which a reviewer should check are complete

Three published figures were retracted after re-measurement, and one label of
mine was wrong:

- the closing key's **40.8693%** — every ordering converts 100.0000%;
- the confinement widening's **fifteen moves** at `8/8/8/k7/8/8/1K6/1R6 w - - 0 1`
  — both readings play the same 12-move game from that root;
- the quarter method's **21.185** as a current mean, in four documents;
- and "the six keys recorded as claimed but not established" named a set
  containing only three ledger items.

**The retractions are NOT applied everywhere, and the counts matter.**  I
corrected only the two documents the branch rewrites, and a grep will show the
rest still standing:

| | `21.185` | `40.8693` |
| --- | ---: | ---: |
| `docs/for-daniel-open-decisions.md` — corrected | 0 | 2, both naming it as retracted |
| `docs/krk-quarter-board-method.md` — corrected | 0 | 1, naming it as retracted |
| `docs/krk-quarter-method-audit.md` | **13** | 0 |
| `docs/for-daniel-closing-key-decision.md` | 0 | **2, asserted as current** |
| `docs/for-daniel-confinement-decision.md` | **2** | 0 |
| `docs/for-daniel-l-route-decision.md` | **3** | 0 |

The audit document is labelled as measured before 2026-08-29, so its 13 are
disclosed.  The three decision packets are **not** labelled, and
`for-daniel-closing-key-decision.md` still tells Daniel the closing key is
load-bearing.  Re-pairing those packets changes which control each is about, so it
was left as Daniel's call rather than rewritten — but a reviewer should decide
whether leaving a contradicted claim in a decision packet is acceptable, because I
may have got that balance wrong.

Grep for `12,512`, `21.678` and `0.672`: those are the previous run's figures for
the ruled method, superseded by the eighth key, and they should have **0**
occurrences anywhere.
