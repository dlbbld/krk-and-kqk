# Response to Codex review 5

Date: 2026-08-22.  Reviewed commit: `007a28bc` (code `09b983aa`).  Nine
findings, all reproduced here before anything was changed, **all real**, all
fixed.  Neither executable policy moved:

    --quarter   175168/175168 = 100.0000%   mean 21.185   worst 32   over fifty 0
    --daniel    175168/175168 = 100.0000%   mean 16.374   worst 33   over fifty 0

Four of the nine are the same defect in different clothes: **a claim about
authorship or about a tool, made without the measurement that would have
falsified it.**  Two of those claims were mine in the very document that
announced the previous round's fixes.

## P1 — the Manhattan closing key is the audit's, not Daniel's.  FIXED

Reproduced, and it is worse than the finding states.  Daniel said *"same
Chebyshev, opposition wins"* — a first key and a tie-break.  The audit filled
everything that leaves open with Manhattan distance and the document then
claimed the second key merely delivered the first.  Measured at the decision
site:

    close-in consultations                                 3,800
    Manhattan separates the Chebyshev-tied candidates in   2,440
    no opposition candidate exists at all in               2,768

(Your 2,400 of 3,744 and 1,528 are the same phenomenon counted at the decision
rather than the consultation; both counts are in the audit now, with the
definition stated.)

And it is load-bearing rather than decorative: `QORD=danielonly` — his ordering,
with the audit's tie-break still in place — changes 324 moves and converts
**40.8693%**; `QORD=danielraw`, without the tie-break either, converts 16.9534%
and leaves **112** choices undetermined, which matches your count exactly.

The provenance table now splits the rule in two: Chebyshev-and-opposition his,
the Manhattan ordering the audit's and unruled.

## P1 — the half-board Pass rule omitted its live selector.  FIXED

Reproduced to the digit: `--tie-near-rook` changes **672** of the Pass outputs,
stays complete, and costs mean **16.374 → 22.402**, worst **33 → 44**.  The
written rule said "slide the rook along the fence" and nothing else, so it could
not reproduce the proved controller.  It now states the test the code applies
first: whether the black king can walk at the rook **without meeting our own
king**, and whether the far end is safe from attack on the next move.

## P1 — `--allow-nomate` could publish false negative evidence.  FIXED

All three forms reproduced.  The terminal state now decides what a record may
claim, checked in order:

- `NOMOVE` requires `--allow-nomate`, a negative audit result, **and** a line
  that does not mate;
- a negative result requires the line to **actually repeat a position** —
  a failing line with no moves, or one non-repeating move, is now a failure and
  not a game captioned "the line repeats";
- a positive result requires mate, the audited length, and a clock under 100.

Your fourth case — `NOMOVE` on a line that mates — now fails with exactly that
message.  Verified against five stub children; all exit 1.

## P1 — both parsers were fail-open.  FIXED

Reproduced, all four harnesses.  Unknown or unframed lines are now rejected in
both wrappers rather than skipped.  `krk_validate.py` requires **exactly one**
audit summary and **exactly one** validate header — two contradictory summaries
or headers is a failure, not a first-match — and treats any stderr from `full`
as failure.  All four harnesses now exit 1.

## P2 — the dropped-rule account conflated configurations.  FIXED

Correct on every point.  The claim that all nine rules changed 0 moves at
removal was false: the strict guard changed **600** and was dropped because it
*cost* 0.014 moves per game.  And six of the nine restore flags are nonzero
today — `QOPP=1` 48, `QBOX=1` 720, `QSETUPCAGE=0` 46,716, `QNEARER=1` 8,
`QCORNER=1` 44, `QGUARD=strict` 600 — with only `QCHECKRULE=1`, `QWTIE=check`
and `QCAGE=strict` still free.  `QSETUPCAGE=0` is now described as what it is:
it disables the shipped setup *and* enables the historical branch.

## P2 — two more clauses decide nothing.  FIXED, and one is now measurable

Both confirmed.  The fence fallback after a hanging check decides **0**; so does
`entry4`'s corner-vacating branch, which now has a switch of its own —
`QVACATE=0` changes **0 of 175,168 moves** at 100.0000%, so the claim is
measured rather than argued.  With squeeze, that is three clauses in the
half-board method that never fire, and the sentence "nothing in the shipped
configuration is free" is corrected: the *rules* are all load-bearing, three
*clauses inside them* are not.

## P2 — "corner cage" was a false label.  FIXED

Your counts reproduce exactly: 82,196 decisions, rook starting in a corner in
**10,332**, landing in one in **0**, neither in 71,864.  The function's name was
doing the describing.  It is `cage-now` now — in `qrule`, in the census and in
both documents.

## P2 — stale quarter reproduction.  FIXED

The `qrule` command now names `--quarter` (without it the binary runs the
quarter method's attribution over a half-board question and prints one generic
label, exactly as you found).  `QADVANCE=6` is re-measured at **66.7565%** with
**58,232** loops, and k=5 and k=3 with it.

## P2 — the binding writing rules.  FIXED

The worst item on the list, because it was mine and because CLAUDE.md calls
these the project's highest-priority rules.  **"never stalemate Daniel"** was
the product of a blanket `him → Daniel` substitution — the naming rule exists to
stop exactly that kind of wrong resolution, and my repair committed the error it
was repairing.  Fixed, along with the three remaining ambiguous forms in the
quarter document and the 85 occurrences in source comments.  Both documents and
the source now contain none.

## What is still open, and it is Daniel's

Two of the fixes above hand him a decision rather than settling it:

- the **Manhattan closing key** is the audit's and decides 2,440 of 3,800
  consultations;
- **three clauses that never fire** — the Pass fallback, the fence-after-hanging
  -check fallback, `entry4`'s corner-vacating branch — are candidates for the
  treatment squeeze got.

## The pattern, again

Of the nine, four were claims that no measurement backed: an authorship
attribution, a rule statement that omitted its own selector, and two tools
described as fail-closed that were not. The fix each time was to run the thing
rather than describe it. The standing question after any change — *what did this
break in the instruments, and did I re-run them?* — should be joined by a second
one: *does the written rule reproduce the controller, or only summarise it?*
