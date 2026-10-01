# Review 04 — instruction

Review the head of branch `kqk-method`.

**Updated 2026-09-30** for work done after the first draft: the king-and-queen
separation and gating, and the implementation of the two specifications below.
The figures in this document are the current ones; where an earlier figure was
superseded it is named as superseded rather than deleted.

## Scope

Four things, in the order they were done:

1. **The split of the three methods apart** — `core` / `half` / `quarter` in a
   library, the queen method standalone, and the boundary enforced by a gate
   rather than assumed.
2. **The quarter-board method**: its rules written out for the first time, the
   multi-valued audit it had never had, and Daniel's ruling of 2026-09-30 that
   dropped eight keys.
3. **King and queen**: brought inside every gate it had been outside of, which
   found a stale published game and a source identity that did not exist.
4. **The half-board Q1 extension**, implemented to
   `review/half-board-q1-extension-spec.md`.

**NOT implemented, and the reason matters**: the quarter-board Quick
specification (`review/quarter-board-quick-spec.md`).  Its Q1 half reuses the
half-board geometry that is now in place, but Q2 and the startup modelling its
requirement 5 asks for are not written.  Do not read this document as covering
it.

## What to build and run

```bash
cargo build --release
./target/release/krk_multi corner-series    # Q1: 56 roots, 56 mating in three
./target/release/krk_multi q1-entry         # can play reach one?  0
./target/release/krk_multi q1-lines         # every Q1 sequence, for the checker
.venv/bin/python review/q1_extension_check.py
.venv/bin/python review/quarter_quick_probe.py
./target/release/kqk_daniel selftest
./target/release/kqk_daniel allmoves | head -3   # the allowed-SET map
.venv/bin/python tools/doc_gates.py         # the document gates, 154s
```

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
| **half-board** `audit-stateful` | 100.0000% of **190,512** states, mean **21.818**, worst 47 |
| `prose-cmp` | **275,456** states, 0 differences |
| `corner-series` (Q1) | **56** roots, 56 mating in exactly three, Black forced throughout |
| `q1-entry` | 56 Q1 roots, **0** reached by ordinary play |
| `q1-lines` against `review/q1_extension_check.py` | 56 roots, every move identical, both intermediate turns included |
| KQK source id | `529186983875b783`, agreeing with an independent recomputation |
| published games | **57**, 0 stale |
| free choices in it | 12,992, widest set 12 |
| the tight reading, `QRULED=0` | 100.0000%, mean 21.006, worst 32, 0 free |
| the control, `QFREEALL=1` | 0 of 175,168 |
| `quarter-pure` | 175,168 compared, 0 disagreements |
| shipped binary, `--quarter` | 100.0000%, mean 21.006, worst 32 |
| action-map digest | `70654a8291e5e656`, unchanged by all six code moves |
| harness | 97/98, the one red pre-existing |

## The two specifications, and what was done about each

### `half-board-q1-extension-spec.md` — IMPLEMENTED

Entry shape 48 → 56 roots (`corner_shape`, the bar `fy(r) >= 2` became `>= 1`),
and the three-move sequence replaced for **all 56**, not only the eight new ones.
The far-edge exception in step two is explicit, as requirement 2 demands — it is
not a safe-move search or a tie-break.

Against the acceptance requirements:

- **4, compare against the independent checker**: `krk_multi q1-lines` emits every
  root and the whole production sequence; compared against
  `review/q1_extension_check.py`'s own routes the root sets are identical and
  **every move of every sequence matches, including both intermediate White
  turns** — 0 differences over 56 roots.
- **5, recheck no-entry for the ENLARGED shape**: this needed a new check.
  `stale-entry`'s entry set is the states whose words allow a STALEMATING move —
  48 of them — which coincided with the old shape and does not contain the eight
  new roots, so it could not answer the question.  `krk_multi q1-entry` sweeps
  every allowed move from every state and every legal reply over all 56 and finds
  **0**.  Q1 stays start-only for the half-board.
- **6, recompute rather than guess**: `audit-stateful` 190,520 → **190,512**
  states, mean 21.817 → **21.818**, worst 47 unchanged; `prose-cmp` 275,472 →
  **275,456**, still 0 differences; `audit` 175,120 → **175,112**, mean
  **21.410**; `AXIS=narrow` 189,960 at 19.250; `AXIS=fast` 188,768 at 16.648.
  All measured, and the stateful total does drop by exactly eight — but it was
  read off the audit, not derived.
- **7, root partition**: 56 Quick + **175,112** ordinary = 175,168.
- **8, document**: Q1's entry now reads "any line except the black king's own",
  the sequence is rewritten for both cases with the edge exception, and both
  worked examples were WRONG after the change and are corrected from
  `q1-lines` output rather than retyped from the rule.

**Q1's roots and the stalemate-hazard shape are no longer the same set** — 56 and
48 — and they were identical before.  Every place that quoted one for the other
was corrected, and `docs/krk-half-board-prose-vs-program.md`'s findings were left
historical with a dated banner rather than rewritten.

### `quarter-board-quick-spec.md` — NOT IMPLEMENTED

Its claims were independently reproduced on this checkout before any work started
(`review/quarter_quick_probe.py`): Q1 56 roots, Q2 12 roots with every sequence
verified, the `QSTALE=0` census 24 / 24 / 8 = 56 exactly as its table says, Q2
unreachable from ordinary play, and Q1 reachable — 192 incoming transitions into
32 distinct setups, which is the asymmetry with the half-board.  The counterexample
`8/8/8/8/8/1RK5/8/k7 w - - 0 1` reproduces.

One adaptation was needed and it was a real defect: the probe scrapes control
variable names from `src/bin/krk_daniel.rs` to strip them from the child
environment, and after the split that file defines **zero** of them — so the probe
would have stripped nothing and any `Q*` in the shell would have changed the policy
it measured, silently.  It now scans all five source files and asserts it found
more than fifty.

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
3. **The eighth key.**  `QLSIDE=free` gives the file-then-rank route's two side squares one
   ordinal.  Is that the whole of `ROUTE-SIDE-ORDER`, or does the order still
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
6. **The material separation gate.**  `MATERIALS` and
   `MATERIAL_CROSSINGS_ALLOWED` in `tests/evidence_harness.py` declare which files
   belong to each method and how many cross-references each may contain.  Are the
   eight declared crossings really all comments, and is the prefix pattern
   (`krk[_a-z0-9-]*`, crate name stripped) tight enough?  It caught one of my own
   edits, which is the only evidence I have that it works.
7. **Q1's stateless recognition.**  `corner_mate_inner` tells its three sequence
   states apart by the rook's line and the black king's square.  With the entry
   shape enlarged, is any intermediate state now also an entry match — which
   would restart Q1 mid-sequence and is what requirement 3 forbids?
8. **KQK provenance.**  `tools/kqk_pgn.py` recomputes the digest and refuses to
   publish if the binary disagrees.  Is the queen method's whole source really one
   file, and does `regen_published_games.py` pick the producer correctly from the
   `Site` header for every case rather than for the one game that exists?

## Known and not defects

- **97/98, one red**: 197 loose moves in `docs/krk-half-board-method.md`, from two
  hand-written blocks with only a `[FEN]` header.  Pre-existing, half-board scope,
  and Daniel's call whether those blocks become published games.
- **Two ledger keys not dropped**, neither by choice: the confinement widening
  changes a rule's reach rather than a choice inside it, and Wait's unrestricted
  selector is a second way into a rule — deleting it leaves 12 roots with no move.
- **The four `docs/for-daniel-*-decision.md` packets** carry prose from before
  2026-08-29.  Their games regenerate correctly; the figures around them do not.
- **KQK has no validator and no census.**  `tools/krk_validate.py` has no
  counterpart, so the queen method's headline — 100.0000% of 144,508, mean 11.810,
  worst 30 — rests on the binary's own report, with no independent 400-game replay
  and no pinned constants.  An `allmoves` mode was added to `kqk_daniel` (the
  allowed-SET map, since that method is multi-valued) as the first half of closing
  this; `tools/kqk_validate.py` does not exist yet.  This is the largest remaining
  asymmetry between the three methods.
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
