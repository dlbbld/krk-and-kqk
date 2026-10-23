# KQK startup phases that finish in mate

Adopted by Daniel on 2026-10-23. This is development work.

## Structure

Both queen half-board and quarter-board now check phase zero A, corner
opposition, before phase zero B, corner finish. Each has mate as its result.
Zero A requires Black in a corner and the kings in opposition. Zero B
requires Black in a corner and the queen at knight distance. Ordinary
phase one follows if neither applies; the startup phases are not rescanned
later. Overlapping entries retain opposition priority.

The shared first-applicable-rule guidance now applies directly to every
startup move. The common opening is "Start with the first phase" in all
five methods. The other three startup methods are unchanged.

Half-board places its existing P1–P4 and M1–M2 inside zero B, removing the
external procedure and its delegating Z2 rule. Preparation still remembers
the original corner, and P4 returns to P3 without repeating P2.

Quarter-board retains its own Z2–Z4 preparation. After Black's reply to Z2
or Z4, continue with local Z5/Z6, which use the same finishing instructions
as ordinary M1/M2. The startup finish does not enter phase five or recheck
its entry. The controller remembers this local continuation and displays
Z5/Z6; ordinary phase five retains M1/M2. It does not adopt half-board's
different king-preparation branch.

This supersedes the presentation in
[the external half-board procedure record](kqk-half-external-corner-finish.md)
and quarter-board's startup result in
[the earlier phase-zero form record](phase-zero-form.md). Those records and
their measurements remain historical evidence for the exact sources they name.

## Verification

Verification results will be recorded after checking the committed source.
The [startup comparison checker](../tools/checks/kqk_startup_phases_check.py)
compares the full quarter-board graph with a retained pre-change snapshot,
normalizing only the explicitly changed finishing labels and continuations.
It also requires unchanged full graph fingerprints for the other five
production variants, including half-board and the rook optional extension.

These checks do not constitute a fresh independent AI review or human
practice. Publication readiness is unchanged.
