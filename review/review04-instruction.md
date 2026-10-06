# Review 04 — instruction

Review the head of branch `kqk-method`.

**Updated 2026-10-01** for the physically separated board/KRK layers, the full
quarter-board Quick implementation, and the independent KQK validator and rule
census. The figures in this document are the current ones.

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
4. **Quick for both rook methods** — half-board Q1 has 56 roots; quarter-board
   Quick has those 56 Q1 roots plus 12 Q2 roots and is modelled as a startup
   override without changing the ordinary position-only action graph.

## What to build and run

```bash
cargo build --release
./target/release/krk_multi corner-series    # Q1: 56 roots, 56 mating in three
./target/release/krk_multi q1-entry         # can play reach one?  0
./target/release/krk_multi q1-lines         # every Q1 sequence, for the checker
./target/release/krk_multi q2-series        # Q2: 12 forced mating sequences
./target/release/krk_multi q2-entry         # quarter ordinary play reaches 0
.venv/bin/python review/q1_extension_check.py
.venv/bin/python review/quarter_quick_probe.py
./target/release/kqk_daniel selftest
./target/release/kqk_daniel allmoves | head -3   # the allowed-SET map
.venv/bin/python tools/kqk_validate.py --n 400
.venv/bin/python tests/test_kqk_validate.py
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
| the method as ruled, `quarter-free`, including Quick at startup | 100.0000% of 175,168, mean 21.683, worst 32 |
| **half-board** `audit-stateful` | 100.0000% of **190,512** states, mean **21.818**, worst 47 |
| `prose-cmp` | **275,456** states, 0 differences |
| `corner-series` (Q1) | **56** roots, 56 mating in exactly three, Black forced throughout |
| `q1-entry` | 56 Q1 roots, **0** reached by ordinary play |
| `q1-lines` against `review/q1_extension_check.py` | 56 roots, every move identical, both intermediate turns included |
| KRK source id | `26f9c7a9a22c803e`, agreeing with independent recomputations |
| KQK source id | `c82e56b75f4b7f9d`, agreeing with an independent recomputation |
| published games | **57**, 0 stale |
| free choices in it | 12,972, widest set 6 |
| the tight reading, `QRULED=0`, including Quick | 100.0000%, mean 21.001, worst 32, 0 free |
| the control, `QFREEALL=1` | ordinary graph 0 of 175,168; combined startup model 68 of 175,168 |
| `quarter-pure` | 175,168 compared, 0 disagreements |
| shipped binary, `--quarter` | 100.0000%, mean 21.006, worst 32 |
| action-map digest | `70654a8291e5e656`, unchanged by Quick's startup layer |
| KQK ruled method | 144,508/144,508, mean 11.810, worst 30; 8 named rules sum to the population |
| harness | 105/105 |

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

### Quarter-board Quick — IMPLEMENTED

Q1 has 56 roots and Q2 has 12. `q2-series` verifies all twelve Q2 sequences:
eight mate in two White moves, four in three, with every Black reply forced.
`q2-entry` traverses the **quarter-board multi-valued action map** and finds zero
incoming Q2 transitions. Q1 differs: ordinary quarter play has 192 incoming
transitions into 32 distinct Q1 roots, so Quick is checked once at startup and
ordinary rules handle the same board if it occurs later.

`quarter-free` keeps that ordinary graph intact for internal positions and
overrides only the 68 starting roots when reporting the complete method. This is
why the complete mean is 21.683 rather than the ordinary graph's 21.687, and why
the `QFREEALL=1` control still has 68 Quick wins while its ordinary graph has none.

One probe adaptation was needed and it was a real defect: the probe scrapes control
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
5. **The source digests.** KRK covers six files in a fixed order
   (`src/lib.rs`, `src/board.rs`, KRK core, both KRK methods and the driver).
   KQK separately covers only `src/board.rs` and its own driver. Both are
   recomputed outside the binaries. Do the implementations agree, and is any
   file that produces a published game missing from either list?
6. **The material separation gate.** `METHOD_COMPONENTS` and
   `method_boundary_faults` in `tests/evidence_harness.py` declare each method
   file's only permitted shared dependency, reject crate-root aliases and grouped
   imports, and require the four library layers. Its injected-crossing fixtures
   should still fail for each forbidden dependency direction.
7. **Q1's stateless recognition.**  `corner_mate_inner` tells its three sequence
   states apart by the rook's line and the black king's square.  With the entry
   shape enlarged, is any intermediate state now also an entry match — which
   would restart Q1 mid-sequence and is what requirement 3 forbids?
8. **KQK provenance.**  `tools/kqk_pgn.py` recomputes the digest and refuses to
   publish if the binary disagrees.  Is the queen method's whole source really one
   file, and does `regen_published_games.py` pick the producer correctly from the
   `Site` header for every case rather than for the one game that exists?

## Known and not defects

- **The PGN rule is chat-facing, not a documentation rule.** The obsolete
  loose-move gate was removed; published games remain fully regenerated and
  provenance-checked.
- **Two ledger keys not dropped**, neither by choice: the confinement widening
  changes a rule's reach rather than a choice inside it, and Wait's unrestricted
  selector is a second way into a rule — deleting it leaves 12 roots with no move.
- **The four `docs/for-daniel-*-decision.md` packets** carry prose from before
  2026-08-29.  Their games regenerate correctly; the figures around them do not.
- **KQK now has an independent validator and a pinned census.** Its allowed-set
  digest, population, values, summary, sample replays and eight named-rule counts
  are checked independently; the adversarial suite binds eight rejection paths.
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
