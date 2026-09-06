# Response to Codex review 6

Date: 2026-08-24.  Reviewed commit: `060a3306` (code `4a034919`).  Twenty
findings — eleven P1, nine P2.  All reproduced here before anything was
changed; **all real**.  Both policies still convert everything:

    --quarter   175168/175168 = 100.0000%   mean 21.185   worst 32   over fifty 0
    --daniel    175168/175168 = 100.0000%   mean 16.374   worst 33   over fifty 0

One policy change: the quarter waiting selector now executes the rule the
document states, which moves **8** of 175,168 moves and costs nothing.
Everything else is documentation, instrumentation or verification.

## P1-1 — the waiting branch did not execute its own rule.  FIXED

Reproduced: the gate asked whether *some* safe rook move forces mate next, then
the selector ranked *all* safe rook moves.  20 of the 76 waiting decisions did
not satisfy the stated rule.

The selector now prefers the qualifying moves: **8 moves change**, conversion,
mean and worst case unchanged.  That leaves **12** violations, and they are not
a selector defect but a second, undocumented entry path: with `QWAITSEL=strict`
— qualifying candidates only — those exact 12 positions have **no move at all**.
The waiting rule is reached both when a mate-in-two exists *and* when the king
has no move; the rule list now says so.

## P1-2, P1-3 — two undocumented selectors in the quarter setup.  DOCUMENTED

Both reproduce.  The direct setup has a third key — distance to the rook's
current square — that separates **1,760** of 81,384 decisions; without it the
documented keys leave all 1,760 tied.  The L fallback is ordered by a target
ordinal the prose never gave: of 72,640 decisions, 72,328 have several valid
first legs, the ordinal decides **72,076**, and vertical-before-horizontal
decides 47,288 — in a branch that is 41.47% of the method.

Both are now in the rule list, both labelled as the audit's rather than
Daniel's.  This is the finding I take most seriously: a zero tie count proved
only that *something* totalised the choice, not that the written rule did.

## P1-4 — the half-board list omitted corner-to-corner.  FIXED

220 decisions by a rule that was not in the method.  Now stated — and stated
correctly: applying the cage definition after those 220 moves gives a cage in
**0** of them, so it is a flight rule, not a caging rule, and the instrument
label "corner to corner (cage-now)" was false.

## P1-5 — the Manhattan diagnostic changed meaning under its own controls.  FIXED

Correct on all three counts.  The counter now reports only under the baseline
key, since `QORD=danielonly`/`danielraw` turn field 1 into the opposition
boolean.  The **112** unresolved ties belong to `danielonly`, not `danielraw`
(which has 1,848) — corrected where it was printed backwards.  And the 2,768
no-opposition count is a broader population, including 1,240 consultations
where Manhattan separates nothing; the audit says so now.

## P1-6, P1-7, P1-8 — three controls that do not isolate what they name.  DOCUMENTED

- `--tie-near-rook` **inverts** the reachability test rather than forcing the
  near branch: of 1,008 Pass roots, 144 reachable switch one way and 528
  non-reachable switch the other.  Mean 22.402 / worst 44 prices an inversion.
  The genuine control is `--never-cross`: 144 moves, 19.803, worst 41.
- `--no-cage-now` leaves the legacy corner paths calling the same selector, so
  10,332 of 82,196 cage-now selections survive; and the interaction is
  non-monotonic — 169,404 alone against **174,053** with `--no-entry4`.
- setup, shrink and close-in have **no true off switch** in either method.  The
  ablation table is now labelled "one control at a time", and no
  single-removal or pair-removal claim is made for those three.

## P1-9 — the solver did not check its own controller's output.  FIXED

`full_solve()` took `composed()`'s result on trust.  It now verifies membership
in `white_moves()` for every root before using it, and `full` prints the count:
**illegal = 0** for both methods over all 175,168 roots.  A verifier must not
trust the thing it verifies.

## P1-10, P1-11 — both wrappers still fail-open.  FIXED

All five validator mutations and all three PGN cases now reject.

`krk_validate.py`: `only()` matches **whole lines** instead of substrings; the
audit's stdout is checked against a grammar of known line shapes; the printed
percentage must agree with the counts beside it; the validate header is parsed
in full, including the 200+200 composition and the advertised failure count;
and the `GAME`/`M` discriminators are exact, so a longer token sharing a prefix
no longer counts.

`krk_pgn.py`: `NOMOVE` must fall on a White-to-act boundary, nothing may follow
it, and a line captioned as repeating must **end** in a repeated state rather
than merely contain one.

## P2-12, P2-13 — two more statements that were not true of the code.  FIXED

Close-in does not "approach": of 3,744 decisions the Chebyshev distance rises
in **8** and the Manhattan distance in **152** — exactly your counts.  And the
Pass attack-safety key is a **fourth** clause that decides nothing: `QPASSTB=0`
changes 0 moves.  The claim of exactly three free clauses was short by one.

## P2-14, P2-15 — evidence not bound to a configuration or a domain.  FIXED

Both wrappers now strip the `Q*` experiment variables before running the child
and say when they do, so a documented variant can no longer pass as clean
evidence for a named method; `krk_pgn.py` refuses outright unless `--keep-env`
is given deliberately.  `qrule` now rejects out-of-domain input — Black to act,
a non-zero clock, or an illegal placement — instead of answering it.

One consequence worth stating: the old sanity check `QCREATE=0 krk_validate.py`
now passes, because the variable is stripped by design.  The fail-closed check
is a CLI flag instead: `krk_validate.py --daniel --no-q6` exits 1 with 250
problems.

## P2-16, P2-17 — two claims that needed their boundary stated.  FIXED

Both audits now state the domain once, at the top: legal positions with **White
to act and a fresh halfmove clock**; Black-to-act roots are not enumerated and a
position arriving with clock spent is outside the fifty-move claim.  And the
quarter headline no longer says the rook "stays protected" — it is kept beside
our king wherever it comes to rest, with the L route the systematic exception
where only non-capturability holds.

## P2-18, P2-19 — the previous round's cleanup was incomplete.  FIXED

The source had **9** remaining ambiguous tokens (your count of 31 includes forms
I do not match; I removed every such token), `HNAMES` still said "entry: which
corner cage", and several repairs in the quarter document were internally
stale.  All corrected.

## P2-20 — the regression suite was not executable.  FIXED

`selftest()` printed values beside references and asserted nothing.  It now
asserts: 175,168 roots, zero unsolved, optimal worst 31 plies, and for **both
shipped methods** universal conversion with the exact mean and worst case —
then prints `SELFTEST PASSED` or exits 1.  Verified in both directions:
`QCREATE=0 selftest` now exits **1** with the two figures that moved.

## What is still open

Unchanged from review 5, plus one: the Manhattan closing key, the four clauses
that decide nothing, and now the two undocumented setup selectors — all are
Daniel's to rule on.  Every one is measured and labelled in the audits.

## The pattern

Review 5's twelve claims of "fixed" contained several that were fixed only in
the document.  The lesson this round is narrower and sharper than "re-run the
instrument": **a zero tie count is not evidence that the written rule is
complete** — it only shows that something, possibly unstated, made the choice
total.  Every choice point now has to name what totalises it.
