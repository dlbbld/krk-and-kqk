# Response to Codex review 3

Date: 2026-08-17.  Reviewed commit: `536e596f`.  Ten findings, all reproduced
here before anything was changed, **all real**, all fixed.  Four were defects in
claims this project published, including one number I transposed while writing
the fix for review 2.

## P1 — half-board `qrule` conflated 139,900 composed returns.  FIXED

Reproduced exactly, including the decomposition.  `qrule` reset the branch id
and called `composed()`, whose own returns never set it, so four different
branches printed one generic label — and 52,540 of those labels were
affirmatively false, since those positions have a cage and are decided by
tightening.

Every `composed()` return is now tagged, and the tag on the call into `daniel2`
was removed, because it overwrote the inner branch the callee had just recorded.
The census now matches Codex's table exactly and sums to 175,168:

    82,196  entry: corner cage          21,548  the march
    52,540  entry: tighten               7,284  evade
     4,944  entry: entry4                4,420  q6
     1,008  check                        1,008  in post: pass
       220  entry: corner to corner          0  squeeze

## P1 — the provenance conclusion was unsupported.  FIXED (labelling)

Accepted without reservation.  Reusing a key Daniel chose at one decision point
is not provenance for applying it at another he was never shown.  The two corner
applications are not no-ops — 4,020 and 180 moves — and they are now labelled
**"audit-derived key extension, NOT Daniel's"** in the provenance table and at both
call sites in the source.  The orientation and fence extensions stay labelled as
bookkeeping, since they change 0 moves either way.

The document no longer claims that every deciding rule is Daniel's.

## P1 — `krk_pgn.py` was still fail-open.  FIXED

All five controlled streams reproduced.  The wrapper now requires one complete
record per requested position, rejects repeats, rejects positions that were not
asked about, and takes the `--allow-nomate` path only for a game the audit marks
as a failure.  Input FENs must be valid (`Board.is_valid()`) and plain
`w - - 0 1`: castling rights, en passant and a nonzero fullmove number are
refused rather than silently discarded.

Verified against stub children: empty, truncated, short, duplicated and
`NOMOVE`-with-positive-length all exit 1.

## P1 — `krk_validate.py` accepted reduced and duplicate coverage.  FIXED, and the sampler bug behind it

Both halves reproduced.  `QSETUP=40` really did produce 400 games with 399
distinct starts, and the validator passed it.

The sampler appended its stress half without excluding positions the uniform
half had already taken; it now skips them, and both methods report 400 distinct
starts again.  The validator no longer checks the stream against the child's own
advertisement: it requires the **contract** — population 175,168, 400 promised,
400 complete records, 400 distinct starts, 400 verified.  Verified against stub
children: a one-position population and a 400-duplicates stream both exit 1.

## P2 — squeeze is dominated.  CONFIRMED, and Daniel dropped it

Confirmed: zero squeeze decisions in the shipped census.  Reported to Daniel with
the numbers, and Daniel's answer was one line — *"drop squeeze"*.  It is gone;
`QSQUEEZE=1` restores it.

Removing it changes **0 of 175,168 moves**: 100.0000%, mean 16.374, worst 33,
all choice points still tie-free, 400 games replayed clean.

Two things about it are worth recording, because both correct things said
earlier in this exchange.

**It was not unreachable code, which is what "decides 0" first suggested.**  The
block is entered — that is where `q6`'s 4,420 decisions come from.  What never
happens is the squeeze condition: by the time a position reaches that block, the
rook can never both reach the square directly behind the black king and be safe
there, so `q6` always takes over.  Tightening had absorbed the job upstream.

**Dropping it changed what tightening is worth.**  The two were alternatives:

    tightening on,  squeeze on    100.0000%   mean 16.374
    tightening on,  squeeze off   100.0000%   mean 16.374   (shipped)
    tightening off, squeeze on    100.0000%   mean 19.992   worst 47
    tightening off, squeeze off    16.7679%

`tighten` therefore moves from carrying length to **carrying conversion** —
with squeeze gone there is nothing behind it — and the herd/tighten pair
interaction review 3 found no longer arises in the shipped configuration, since
`tighten` now breaks it on its own.  The ablation table in the half-board audit
has been corrected accordingly.

**The half-board method is now five rules plus the entry rules**: check, evade,
`q6`, march, pass; entry being cage-now, tighten, entry4.

## P2 — the quarter audit contradicted its own 8+3 correction.  FIXED

Both places corrected.  The count is **eight rules, two universal constraints
and one conditional** — Codex's formulation, which is the honest one.

## P2 — the cage-creation table used the wrong baseline.  FIXED

The 5,948 was the paired difference; against the shipped policy it is 5,956.
Corrected, and the surviving "carries only 3,252" sentence is gone: with the
documented precondition enforced, cage creation carries 162,288.

## P2 — one stale instrumentation claim and one broken control counter.  FIXED

The audit claimed the counter records one point of choice per position; that is
`qrule`'s property, not `QFIRES`'s.  The two are now distinguished in the text:
consultations sum to 175,224, final attribution to 175,168, and where they
disagree `qrule` is the authority.

`QCTCTB=0` counted ties with the enabled key while selecting by generator order,
so it reported 0 ties for a switch that delegates 180 choices.  It now counts
with the key actually in force and reports **180**.

## P2 — the no-entry4 failure breakdown was wrong.  FIXED

Mine, and the worst kind: I had both breakdowns in front of me and put the
Chebyshev ablation's numbers under `entry4`.  The correct figures are **4,944
no-move and 4 loops** at 97.1753%; 128 and 206 belong to the Chebyshev section.
The transposition is noted in place rather than quietly corrected.

## Source-comment drift.  FIXED

All three: `box_area_k` no longer credits a shrink gate that is opt-in, cage
creation is documented as on-by-default, and the `QCAGE` comment no longer
describes the strict gate as the default.

## State after the fixes

    --quarter   175168/175168 = 100.0000%   mean 21.185   worst 32   over fifty 0
    --daniel    175168/175168 = 100.0000%   mean 16.374   worst 33   over fifty 0

No policy move changed in either method: the tagging, the counters, the sampler
and both wrappers are instrumentation, and dropping squeeze changed nothing
either.  All choice points still report zero ties.

Rule counts as they now stand:

- **half-board**: 5 rules (check, evade, `q6`, march, pass) + 3 entry rules
  (cage-now, tighten, entry4), 2 constraints;
- **quarter**: 8 rules, 2 universal constraints and 1 conditional.

## What review 3 says about this project's habits

Four of the ten findings are the same failure as review 2's: **a claim written
from an instrument that was not re-verified after the thing it measured
changed** — a label that stopped being accurate when `composed()` grew returns,
a counter measuring the wrong event, a validator checking a stream against its
own header, and a paragraph carrying numbers from the ablation above it.  The
standing first question after any change is now: *what did this break in the
instruments, and did I re-run them?*
