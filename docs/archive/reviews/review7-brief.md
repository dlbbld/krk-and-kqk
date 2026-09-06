# Response to Codex review 7

Date: 2026-08-24.  Reviewed commit: `67b834db`.  Fifteen findings — eight P1,
seven P2.  All reproduced here before anything was changed; **all real**.  No
policy move changed in either method this round:

    --quarter   175168/175168 = 100.0000%   mean 21.185   worst 32   over fifty 0
    --daniel    175168/175168 = 100.0000%   mean 16.374   worst 33   over fifty 0

The finding that matters most is P1-4, because it is mine and it is structural:
**my own Review 6 repair invalidated a dependent ablation, and I published the
old number beside the new policy.**

## P1-4 — the Wait repair silently reversed the confinement result.  FIXED

Reproduced exactly:

    QCONFINE=0 QOFFLINE=0, shipped Wait selector   175168/175168 = 100.0000%  mean 21.195  diff 92
    QCONFINE=0 QOFFLINE=0, historical selector     174816/175168 =  99.7991%  352 loops

The confinement rule is therefore **length-only** now — 0.010 moves per game —
not the conversion-carrying rule the audit still described.  The 352 loops it
used to rescue are rescued by the repaired Wait selector instead.  Both the
ablation table and the provenance paragraph are corrected, with the retraction
stated in place.  `QWTIE=box` is likewise **20** moves now, not 28.

## P1-1 — half-board `cage-now` does not require king protection.  FIXED (documentation)

Census reproduces to the digit: of 82,196 decisions the destination is protected
in **9,144** and unprotected in **73,052**.  The written rule said "a square our
king protects"; what the executable requires is **non-capturability**.  The rule
list now says that, and records that in 18,052 decisions an unprotected square
is taken although a protected one existed.

## P1-2 — the corner transfer preempts cage-now.  FIXED (documentation)

Also reproduced: a cage candidate exists in 208 of the 220 corner-transfer
roots, protected in 80, and the transfer creates a cage in none.  The rule list
now states corner-to-corner as an explicit **higher-priority exception** to
"build a cage as soon as one is available", rather than listing cage-now first
and leaving the order to the source.

## P1-3 — "confined to one line" does not test confinement.  FIXED (documentation)

Of the 664 decisions: **536** start with a real cage, **120** have the wall
blocked by our own king — with 280 legal replies off the supposedly confined
line — and **8** have our king inside the would-be cage.  In all 120 blocked
roots the king move unblocks the wall and *creates* a cage.  That
cage-creation-by-king branch is now described where the rule is stated.

## P1-5 — the removal contract was still claimed.  FIXED

Both tables now read **"one control at a time, not one rule at a time"**, and
each says which rules have no true off switch (setup, shrink, close-in) and that
`--no-cage-now` leaves the legacy corner paths calling the same selector.  No
single- or pair-removal claim is made for those.

## P1-6 — the validator recognised shapes without checking claims.  FIXED

All six mutations now reject: nine illegal outputs, a deleted legality row, a
failure breakdown contradicting the summary, a worst case of 99 with a broken
budget beside zero over-fifty, an impossible histogram, and a fatal diagnostic
hidden behind the `quarter rule` prefix.  The wrapper now requires exactly one
legality row reading zero, reconciles the breakdown and the histogram with the
summary, cross-checks the worst-case and budget fields, and matches diagnostic
rows against a **fixed list of rule labels** instead of a wildcard.

## P1-7 — the sample composition was trusted, not proved.  FIXED

The validator now reconstructs the legal-root set itself (mirroring
`legal_wtm`), recomputes the uniform stride, and requires every advertised
uniform root to be present.  Your substitute stream — the first 400 legal roots
under the genuine header — now fails with "199 of the 200 advertised
uniform-stride roots are absent".

## P1-8 — a false `NOMOVE` claim rendered as verified.  FIXED

Marker placement was bound; marker **truth** was not.  The wrapper now asks the
same binary, in the same configuration, whether the method really is undefined
at that exact state, and refuses when it answers with a move.  Verified against
a stub that asserts `NOMOVE` at a root the method mates from.

## P2-9 — "no king action" was wrong.  FIXED

Those 12 Wait roots have **52** legal king moves; 16 stalemate, 36 expose the
rook, none survives the constraints.  The rule now says "no **admissible** king
move".

## P2-10 — the raw-FEN domain repair was lossy.  FIXED

`parse_fen()` now requires eight ranks of eight files and exactly one white
king, one white rook and one black king — duplicate kings, an extra rook and a
malformed rank are rejected rather than answered.  `qrule` additionally requires
a complete six-field record with no castling or en-passant rights.  All six of
your probe classes are refused.

## P2-11 — the regression suite.  PARTLY FIXED

Done: `selftest` now runs at **7/7**, the configuration the wrappers force;
`allmoves` carries the same legality check as `full_solve`; and incompatible
modes are rejected (`selftest full` and `validate qrule` both exit 2).

Not done: there are still no `cargo test` cases and the adversarial parser
harnesses are not committed — they live in the session's scratch. That is the
right next piece of work and I am not claiming it as fixed.

## P2-12 — evidence identity.  PARTLY FIXED

Sanitation was already in place; artifact identity is not.  PGN headers still do
not name the method, and neither wrapper emits a binary digest or an
effective-configuration manifest.  Recorded as open rather than repaired.

## P2-13, P2-14, P2-15 — stale provenance, labels and cleanup.  FIXED

The provenance section now names **three** audit-authored selectors — the
Manhattan closing key (2,440 of 3,800 consultations), the setup's
nearest-the-rook tie-break (1,760 of 81,384) and the L route's target ordinal
(72,076 of 72,640) — and the blanket "every rule is Daniel's" is withdrawn.
`hrule_name` no longer calls the corner transfer a cage-now branch; the
"unverified" metadata no longer claims those branches are unreachable, and names
the controls that reach them.  The inactive-clause count is stated once and
consistently: **four** in the shipped method, squeeze a removed fifth.  The
0/220 cage figure now names the half-board predicate and records that the
quarter predicate gives 28/220.  The choice-point count is corrected (thirteen
slots, nine printed).  `tools/krk_fens.py` is committed, so `fens.txt` — cited
by both documents for the census — can actually be produced.  And the 21
ambiguous pronoun forms in source are gone; the case-insensitive count is now
**0** in the source and both method documents.

## What this round teaches

Review 6's lesson was "re-run the instrument".  This one is narrower and I had
just demonstrated it myself: **a policy change invalidates every measurement
taken before it.** Eight actions moved in the Wait selector, and that quietly
turned a conversion-carrying rule into a length-only one while the document went
on quoting 352 loops.  Any future policy change has to be followed by a full
re-run of the ablation set before anything is written down.
