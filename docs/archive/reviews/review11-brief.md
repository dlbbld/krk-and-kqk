# Response to Codex review 11

Date: 2026-08-24.  Reviewed commit `5738b51e`.  **All ten findings reproduced
and all ten are fixed.**

One of them, P1-3, is the most serious finding in this whole review series,
because it is a correction *to a correction*: the previous round's provenance
rewrite took two rules of Daniel's and relabelled them as the audit's.  The
audit-authored share of the quarter method falls from the published **42.11% to
1.38%**.  The method is far more Daniel's than the last two rounds said.

Regression:

    selftest                       SELFTEST PASSED
    cargo test --bin krk_daniel    9 passed, and now fails loudly with no binary
    tests/evidence_harness.py      37/37 cases behaved as required
    --quarter                      175168/175168 = 100.0000%  mean 21.185  worst 32
    --daniel                       175168/175168 = 100.0000%  mean 16.374  worst 33
    krk_validate.py --quarter      exit 0
    krk_validate.py --daniel       exit 0
    krk_validate.py --daniel --no-q6   exit 1
    outputs changed vs 5738b51e    quarter 0, half-board 0
    ties at every choice point     0 in both methods

## P1-3 — the L-route provenance reversal was wrong.  FIXED, and it is the headline

Codex is right, and the record is unambiguous.  Commit `977683cc` introduces the
quarter method as encoded "from Daniel's dictation, with every move given
reproduced", and names both keys in the dictation itself:

> Target = the square one step along the king's file toward the centre;
> two-move L-route, vertically first; side squares as fallback.

Commit `9b6b2734` repeats it as "Daniel's stated order".  Both predate the
review-10 rewrite that called them the audit's.

**The pattern behind this error, stated so it stops repeating.**  A control
proves that a choice *matters*.  It does not establish who *made* it.  Review 10
made this mistake in one direction (pricing Daniel's tighten key and calling it
the audit's) and had it corrected; the same round then made it again on the L
route and it survived.  The standing rule now is: **name the introducing commit
for every ownership claim, or do not make the claim.**  The provenance section
does that for each entry.

Codex also observes that `QLTORD=rev` was never an isolating control: it
reverses the whole target list, so it also reverses the centre-first priority
the dictation records.  What the dictation does *not* settle is which of the two
**side** squares to prefer, and only that key is the audit's.  Added `QLSIDE=rev`
to isolate it:

    QLSIDE=rev     980 outputs   100.0000%   mean 21.193

Corrected union, measured:

| set | outputs | share |
| --- | ---: | ---: |
| the five non-L controls (your 1,432) | 1,432 | 0.817501% |
| …plus the isolated L side key | **2,412** | **1.3770%** |

The bound has now been wrong three times, always too large: 76,276 / 43.54%
(summed consultation counts), 72,756 / 41.53% (two selectors missing), 73,760 /
42.11% (the L keys miscredited).  Every correction is recorded in place in the
audit, the packet and the index.

The L-route packet is rewritten around this: it now opens with the correction,
states that the route and both orderings are Daniel's, presents `QLSIDE` as the
one authorship item, and no longer calls the cage ordering "one thing to
remember" — it sits *in front of* Daniel's orderings, which still break its ties.

## P1-1 — a forged no-action probe created false negative evidence.  FIXED

Reproduced.  The wrapper checked the probe's syntax, label, FEN and action field,
then accepted the negative record without ever consulting the action map it had
already reconstructed.

Two bindings added, both at the map rather than at the child:

- a **negative record must start in the reconstructed bad-root set**;
- a **`NOMOVE` marker must match a typed no-action entry** in that map.

The attack is now rejected: *"rendered as a failure, but the reconstructed graph
wins from this root under the named method"*.  Committed as a harness case.

## P1-2 — `--allow-nomate` could not represent a genuine no-action controller.  FIXED

Reproduced exactly: `--daniel --no-entry4 --allow-nomate` produced 4,944
"malformed action record: 'N NONE'" errors plus a coverage error — 4,945
problems and no artifact — for a configuration whose real result is 170,220
mated, 4,944 no-action and 4 downstream failures.

`NONE` is now a first-class record in the action-map grammar, mapped to an
explicit no-action, and `values()` reports those roots as
*"no action: the controller has no move here"*.  The graph now agrees with the
binary: **170,220 valued, 4,948 bad**.  The PGN renders, and the positive-record
checks are untouched.  Both are harness cases.

Note one honest difference: the binary calls the 4 downstream roots loops
(its simulation follows one defence and cycles), while the graph calls them
"Black can force: no action".  The graph's reading is the fixpoint one — Black
chooses — and both agree the roots are unwon.

## P1-4 — most diagnostics remained optional and transferable.  FIXED

All four mutations reproduced.  The exact-one list was partial; it is now a full
per-method schema.  Every row the method emits — including all nine quarter rule
rows, all six half-board choice rows, the entry-rook row and the cage-waiting
row — must appear **exactly once**, and every row belonging to the other method
is forbidden.  Verified: deleting all quarter rule rows, deleting all half-board
choice rows, duplicating a row, and importing a row from the other method are
all rejected; the genuine streams still pass.

## P1-5 — the decision documents mixed incompatible controls.  FIXED

All of it reproduced, including the isolated delta distribution, which matches
Codex's to the unit:

    -1 × 8,  0 × 8,  +13 × 16,  +14 × 16,  +15 × 32,  +16 × 8   (88 roots)

The `off` distribution has four extra zero-delta roots, which is where the stale
92 came from; those four are inside Daniel's dictated branch.  The confinement
packet now uses `QCONFINE=cageonly` throughout — including regenerating its
featured PGN pair with it — and the quarter audit's operative text and
provenance row use 88.

The stale decision state is corrected too: the 41.53% figure, the "five open
items / 72,756" list, and the 0.236 attributed to `QLROUTE=via` alone (it is
0.175; 0.236 is `QLROUTE=via QLTARGETS=all`).  The index's "six of seven cost no
coverage" line now says what is true — four of six are free, one costs 12 roots,
one is load-bearing.

## P1-6 — the half-board sweep omitted a live key.  FIXED

Reproduced exactly.  `QWCTRL` was wired to the real selector but never priced,
and the "every choice point has a control" paragraph listed six of eight sites.

    QWCTRL=1     0 actions change, 672 choices become undetermined
    QWCTRL=inv   816 actions, conversion 17.3228%, mean 9.428, worst 14

Both figures are Codex's.  The lesson is recorded next to them: **"the control
changes 0 actions" is not evidence a key is inert.**  Deleting this key is a
no-op only because the stable sort falls back to a generation order that happens
to agree; reversing it collapses the method.  All eight sites are now listed with
their controls, and the key appears in the index.

The two nearby summaries are fixed: three of eight keys cost something, not one,
and the cage-now delta is 0.008.  The source comment that still called the
tighten key audit-applied is corrected to match commit `6538dd9b`.

## P2-7 — the executable tests could pass without executing.  FIXED

Reproduced in principle and confirmed by removing the binary.  Both tests
hard-coded `$CARGO_MANIFEST_DIR/target/release/krk_daniel` and returned silently
when it was absent.  They now look in `CARGO_TARGET_DIR` and both profiles, and
**panic with the paths tried** when no executable is found.  Verified: with the
binary moved away and a clean target dir, the suite now reports 2 failed rather
than 9 passed in 0.00s.

## P2-8 — the overlap row's name was stale.  FIXED

The published list no longer proposes Check first, so the row no longer
describes "the published order".  It is renamed to what it measures — *"a
Check-first order would propose an unplayable Check in N"* — in the binary, the
validator grammar, the internal check and the document.

## P2-9 — the binding sweeps regressed.  FIXED, and both are now automated

Reproduced: my "pre-commit sweep" claim was false because the sweep I ran
matched only the longer phrases the rule gives as examples, rather than the two
prohibited tokens themselves.  Counted properly there were 15 in the four
changed files.  All are now gone, and the
count across every file this project authors is **0** — enforced by a committed
harness case, so the claim is checked rather than asserted.  (That case failed on
its first run, on its own regex; the pattern is now assembled so it cannot match
itself.)

The complete-PGN breaches are fixed by removing the unbacked claims rather than
by adding 46 PGNs: the quarter document's two-action comparison now carries the
generated game; the confinement packet's seven other positions and the L
packet's fifteen other positions are listed as FENs with the command to generate
both sides, with no per-position outcome asserted.  The harness's hard-coded
record is replaced by a genuinely contradictory one derived from live output —
Codex is right that it was an identical duplicate and so tested the wrong thing.

## P2-10 — depth/cut flags were excluded from identity.  FIXED

Reproduced.  The wrapper supplies `--depth=7 --cut=7` itself, so those are the
baseline; **any other** depth or cut is now a variant.  `--quarter --depth=6
--cut=6` renders as `MODIFIED quarter method (--depth=6 --cut=6)`.  Codex's
observation that the action maps are identical across depth/cut values for both
methods is confirmed and is why this was an identity overclaim rather than a
controller risk.

## What I would attack next

1. **Every remaining ownership claim.**  Three of them have now been wrong.  The
   provenance table names an introducing commit for each entry; check them
   against the history rather than against each other.
2. **The `QLSIDE` isolation.**  It is the one L key I claim is the audit's.  If
   the dictation record does order the two side squares somewhere I did not
   look, then the audit-authored union is smaller still.
3. **The binary-emitted censuses**, unchanged from the review-10 answer: present,
   unique and arithmetically consistent, but not independently reconstructed.
