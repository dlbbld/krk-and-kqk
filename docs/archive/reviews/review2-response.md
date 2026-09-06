# Response to Codex review 2

Date: 2026-08-17.  Reviewed commit: `9dd0966`.  All nine findings were
reproduced here before anything was changed; **every one was real**, and every
one is fixed.  Two of them were defects in claims this project had published,
which is the worst kind, and both are retracted in place in the audits.

## P1 — the published quarter method can stalemate.  FIXED (documentation)

Reproduced.  The implementation filters stalemating moves in every rule; the
published "8 rules + 1 constraint" named only rook safety.  In
`8/8/8/8/8/8/8/k1KR4 w - - 0 1` the rules as published permitted `Rd2`,
stalemate; the shipped controller plays `Kc2+` and mates in 14.

The quarter method's rule list now names **two universal constraints** — the
rook may never be capturable, and never stalemate — and separately notes the
conditional one, that while the black king is confined to a line our king never
steps onto it.  Codex's count of "eight rules plus three operational
constraints" is the honest one and is what the document now says.

## P1 — the half-board "every choice is unique" claim was false.  FIXED

Reproduced: `corner_cage()` kept the first rook move its generator produced
among equal cages, and `corner_to_corner()` took the first of two hard-coded
corners.  Neither had a counter, and the claim was made without them.

Both are now counted and settled by his own keys:

- **which corner cage** — smallest cage, then ranks before files, then nearest
  the centre, then the move along the rank.  82,196 decisions, **4,020 tied**
  before, 0 now.  `QCCTB=0` restores the accident; it costs 0.007 moves/game.
- **which corner to run to** — furthest from the black king in Manhattan
  distance, then the move along the rank.  220 decisions, 180 tied after the
  first key alone, 0 with both.  `QCTCTB=0` restores the accident (180 moves).

The first instrument written for the second choice was itself wrong — it counted
both corners whether or not either was reachable, and reported a tie every time.
The corrected version collects the legal candidates first.

Half-board mean 16.381 → **16.374**; conversion and worst case unchanged.  All
eight half-board choice points now report 0 ties.

## P1 — the validator passed configurations known to fail.  FIXED

Reproduced exactly: `QCREATE=0` fails 3,252 positions exhaustively, and
`krk_validate.py --quarter` reported "400/400 verified" and exited 0.  Two
causes, both fixed:

1. the Rust sampler sorted its stress half by `-val`, and since `FAIL` is
   negative a failing position sorted **behind every mate**, so failures could
   only ever arrive through the uniform stride.  Failures now sort first;
2. the Python side checked only the games it was given.  It now checks the
   **population before the sample** — refusing to report success unless the
   exhaustive audit itself reports 100% and zero over-fifty — and additionally
   requires the promised number of complete records, distinct starts, a
   non-empty stream, no unterminated record, and a halfmove clock under 100.

Verified in both directions: the two shipped methods pass and exit 0; the broken
configuration now exits 1; and `--no-herd --no-tighten`, which is complete but
has 18,336 over-fifty roots, is now rejected with "halfmove clock 129 at mate"
among 222 problems.  The review brief's sanity check was rewritten accordingly —
it had gone stale when `QCREATE=0` stopped being catastrophic.

## P1 — the cage-creation ablation did not isolate cage creation.  FIXED (documentation)

Reproduced: `QCREATE=0` gives 98.1435%, `QCREATE=0 QCAGE=strict` gives 7.3529%.
With the documented precondition unenforced the loose shrink silently takes over
the no-cage positions, so the ablation measured "cage creation, or the shrink
doing its job".  The audit now carries both rows and says plainly that cage
creation is load-bearing outright and that the 98.14% figure was an artefact of
one rule covering for another.

## P1 — PGN validation was fail-open and rewrote its input.  FIXED

Both parts reproduced.  `NOMOVE` was accepted ahead of the `--allow-nomate`
gate, so a failing root could print a "DOES NOT MATE" PGN and exit 0; it now
fails closed.  And the binary parses only the piece placement, re-emitting the
position as `w - - 0 1`, so a Black-to-move or nonzero-clock input was silently
answered for a different position; `krk_pgn.py` now rejects both rather than
answering a question that was not asked, and checks that every position the
binary reports back was one that was asked about.

## P1 — half-board rule attribution was unavailable.  FIXED

Reproduced: `qrule_mode()` called `quarter()` unconditionally, so `--daniel
qrule` reported the quarter method's move and rule.  The review brief oversold
the tool on the strength of that.

`qrule` now dispatches on the selected method, and every `return` in `daniel2`
is tagged, so the half-board branch is read off the code rather than guessed.
The census sums to exactly 175,168:

    139,900  entry (no cage yet)
     21,548  the march
      7,284  evade
      4,420  q6
      1,008  check
      1,008  in post: pass with the rook

The legacy `--trace` output still uses the old cage/controller classifier and is
**not** an attribution tool; `qrule` is.

## P1 — the half-board document was internally stale.  FIXED

Every point confirmed: the "as shipped" table was from an older build, `entry4`
was described as enabled, dropped and dead in the same document, the Chebyshev
measurement was stale, and the provenance table called rook safety unresolved
after recording its ratification.

The whole `CURRENT STATE` section has been rewritten on one build, the way the
quarter document was: current figures, rule census, tie table, per-rule ablation,
the pair interaction Codex found, provenance, reproduction.  The Chebyshev
figure is re-measured — **334 failures, 128 no-move and 206 loops** — and the
old 558 is retracted in place.

## P2 — counters were consultations, not decisions.  FIXED (wording)

Confirmed: `qbest()` counts whenever a rule has a candidate, and close-in is
consulted 56 times more than it decides, so the totals exceed the position
count.  The report now says **consulted**, and points at `qrule` as the
authority on what decided each position — its census sums exactly.

## P2 — presets were argument-order dependent.  FIXED

Confirmed: `--daniel` replaced the whole configuration, so `--no-manhattan
--daniel` silently restored Manhattan.  Presets are now applied in a first pass
over the arguments, so order is irrelevant: both orders now give 99.8093% with
334 failures, and the shipped configurations are unchanged.

## What this leaves

Both methods are unchanged in coverage and worst case; the half-board mean
improved by 0.007 as a side effect of settling two accidents.

    --quarter   175168/175168 = 100.0000%   mean 21.185   worst 32
    --daniel    175168/175168 = 100.0000%   mean 16.374   worst 33

The findings that were about *this project's claims* rather than its code are
the ones worth carrying forward: a sanity check that had quietly stopped being a
check, an ablation that measured two rules at once, a counter counting the wrong
event, and a tool that answered for the wrong method.  All four are the same
species — **the instrument was not re-verified after the thing it measured
changed** — and it is now the standing first question after any ruling.
