# Response to Codex review 9

Date: 2026-08-24.  **Every one of the eighteen findings reproduced**, and every
one is fixed.  Nothing here is claimed without the measurement that backs it,
and where reproducing a finding needed an instrument the binary did not have,
the instrument was added so the number can be checked rather than believed.

Two things this round found that review 9 did not, both by following its
findings out:

- the setup's nearest-the-rook tie-break, published for three reviews as a live
  audit-authored selector worth 880 moves, **decides nothing at all**;
- the quarter method has **five** systematic exceptions to "the rook stays
  beside its own king", not the three the document has led with since it was
  written — 74,816 outputs, not 74,216.

Regression, run after every change (all figures from this build):

    selftest                       SELFTEST PASSED
    cargo test --bin krk_daniel    7 passed  (it ran 0 before this round)
    tests/evidence_harness.py      27/27 cases behaved as required
    --quarter                      175168/175168 = 100.0000%  mean 21.185  worst 32
    --daniel                       175168/175168 = 100.0000%  mean 16.374  worst 33
    krk_validate.py --quarter      exit 0
    krk_validate.py --daniel       exit 0
    krk_validate.py --daniel --no-q6   exit 1
    outputs changed vs HEAD        quarter 0, half-board 0
    qrule census                   175,168 both methods, one decision per position

## P1-1 — the graph could certify stalemate as mate.  FIXED

`tools/krk_graph.py` now separates the two: a White move with no Black reply is
a win only if the rook attacks the black king; otherwise the root is marked
`stalemate` and reported.  A map with a stalemating action injected at a root
the sample never reaches is rejected — committed as a harness case, which
builds the injection from the real map rather than by hand.

## P1-2 — the replay did not prove longest defence or audited lengths.  FIXED

Both are now proved rather than replayed.  Every White ply is bound to the named
method's action map, every Black reply must attain the maximum successor value,
and each game's announced length must equal the value reconstructed from the
graph.  Three committed harness cases cover it: a minimum-defence stream, a
relabelled game, and the genuine control.

## P1-3 — the ranked half could omit every true worst root.  FIXED

The validator now requires the ranked half to contain every root strictly above
the sampler's cut.  Harness case "longest ranked game omitted" deletes the
single longest game from an otherwise genuine stream and is rejected.

## P1-4 — positive PGNs were not bound to either method header.  FIXED

`tools/krk_pgn.py` now loads the named method's action map and checks each ply
against it, and requires Black to play a longest defence.  Your exact attack —
a two-move legal mate at a root whose official record is thirteen White turns —
now fails at ply 0, naming both moves.  Committed as a harness case.

The value-graph and longest-defence checks are scoped to positive claims:
`--allow-nomate` exists to display a failing configuration, whose graph is
partial by construction, so those two checks are skipped there.  Both the
genuine mating PGN and the genuine looping PGN still render.

## P1-5 — the no-action probe was token-injection-open.  FIXED

The probe now parses the complete `qrule` record and requires the **action
field** to equal the no-action marker.  A child that injects the token elsewhere
in the line is rejected; committed as a harness case.

## P1-6 — the review 8 histogram attack still passed.  FIXED

The histogram, mean, worst case, over-fifty count and worst-case FEN are all
reconstructed from the action map and required to match the report.  The
all-in-one-bucket attack now fails with "histogram bucket 0-9 says 175168,
reconstruction says 9152".  Committed.

## P1-7 — the published Rule 6 does not produce the proved controller.  FIXED (documentation) + new switch

Your census reproduces exactly:

    rule-6 attributions   664
      real cage           536
      wall blocked by our own king  120
      our king inside the strip       8

The ablation you describe could not be run from the shipped binary — no value of
`QCONFINE` removed both the branch and the sharpening it replaced — so
**`QCONFINE=off` was added**.  With it:

    QCONFINE=off   92 outputs change   100.0000%   mean 21.195
      of the 120 blocked-wall roots    88
      of the 536 real-cage roots        4
      of the 8 inside-cage roots        0

exactly your figures.  The rule's heading no longer claims the black king is
confined.  It now states the geometric test the code actually applies — the
strip beyond the rook on the black king's side is one line wide — records that
in 128 of the 664 the black king is not confined at all, and says plainly that a
reader applying Daniel's rule as dictated will diverge from the proved
controller in 92 positions.

## P1-8 — provenance contradicted itself and omitted a load-bearing path.  FIXED

All three parts reproduced, and each audit-authored key now has **its own
control**, so ownership is settled by measurement instead of assertion.  Two
switches were added for this (`QLTORD`, `QLLEG`, and `QSETUPNEAR` for the third
part):

    QLTORD=rev     72,076 outputs   100.0000%   mean 21.683
    QLLEG=horiz    47,288 outputs   100.0000%   mean 21.598
    QCONFINE=off       92 outputs   100.0000%   mean 21.195
    QWAITSEL=strict    12 roots left with no move
    QORD=danielonly   324 outputs, conversion collapses to 40.8693%
    QSETUPNEAR=0        0 outputs

Your 72,076 and 47,288 are reproduced to the unit.  The L route itself is
Daniel's; **both orderings are the audit's**, and the table now says so in two
separate rows instead of crediting one to Daniel and the other to the audit.

The Wait fallback is now a provenance row, with your census confirmed
independently: **12** roots, **52** legal king moves, **16** stalemate, **36**
expose the rook, 0 other.

The "three live selectors / four bullets / 76,276 / 43.54%" tangle is gone.
There are **five** live audit-authored entries, each with its control and its
semantics named, and the bound is now the **union of the five controls' changed
outputs: 72,756 of 175,168, 41.53%** — not a sum of consultation counts.

### The finding inside the finding

Chasing part 1 turned up something worse than the contradiction.  The setup's
nearest-the-rook tie-break has been published since review 6 as a live
audit-authored selector "separating 1,760 decisions", with "deciding them by
generator order instead changes 880 moves" as its price.  Measured properly:

    QSETUPNEAR=0                      0 outputs change
    QCENTRE=0                     1,056 outputs change
    QCENTRE=0 QSETUPNEAR=0            0 outputs change  (reproduces the shipped map exactly)

The key is live — under `QCENTRE=0`, where it is the only key, dropping it moves
1,056 outputs — so the zero is a real redundancy, not a dead switch.  The reason
is that Daniel's setup key "nearer the centre" and Daniel's ratified tie-break
"nearest the centre" are **the same key**.  The 880 came from replacing the key
with generator order rather than removing it: the very substitution-versus-
deletion error P1-9 is about.  Retracted in place.

## P1-9 — replacement controls still carried causal claims.  FIXED (both documents)

Every figure you quote reproduces:

    --no-herd        6,240 outputs   100.0000%   mean 22.574   worst 43
                     four legacy branches take over 23,564 roots
                     (17,960 + 1,008 + 1,728 + 2,868; the baseline's ids 5, 9
                     and 10 covering exactly those 23,564 disappear)
    QAPPROACH=manh   5,100 outputs   17,416/175,168 convert
    --no-cage-now   71,864 outputs  169,404/175,168 convert
                     10,332 baseline cage-now selections survive (qrule id 36)
    --no-entry4      4,944 outputs   4,944 roots with NO MOVE + 4 loops

The half-board document's blanket "every row substitutes" is withdrawn — it was
as wrong as the causal reading it replaced, because `--no-entry4` is a genuine
deletion.  Each row now states its own semantics, and the conclusions are cut
back to the measured delta.  "One carries length alone: herd, 6.2 moves" now
reads as what it is: the march priced **against its four legacy replacements**.
The pairs section is restated as a claim about switch pairs, and the
herd/tighten interaction is scoped to the `QSQUEEZE=1` configuration it was
measured under.

The same error in the quarter document is fixed the same way: `QSETUPCAGE=0`
leaves 24 roots unconverted, but it swaps one setup implementation for another,
so the honest statement is "the older setup implementation fails 24 roots the
shipped one converts", not "the smallest-cage choice carries 24 roots".

## P1-10 — the length-only summary was stale.  FIXED

Re-measured from this build.  **Five** controls are universal but slower, from
**0.008 to 0.068**:

    QGATE=size              21.193   +0.008
    QCONFINE=0 QOFFLINE=0   21.195   +0.010
    QCENTRE=0               21.197   +0.012
    QCENTRETB=0 QRANK=0     21.198   +0.013
    QSETUPCAGE=loose        21.253   +0.068

Two more are universal at no cost at all (`QWTIE=box`, `QSAMELINE=0`, both
21.185).  The 1.075 endpoint belonged to `QSETUPCAGE=0`, which leaves 24 roots
unconverted and is not a length-only row; it is out of the range.

Your dependent figures also reproduce: the historical Wait selector
(`QCONFINE=0 QOFFLINE=0 QWAITSEL=all`) gives 99.7991%, **352** loops, mean
21.202; the cage-tie delta is 20; the three setup means are 22.259, 21.253 and
21.197.

**A process note, because it nearly cost this section.**  The first sweep of
these controls reported mean 21.185 for `QCONFINE=0 QOFFLINE=0` — contradicting
the table.  The cause was `for c in "A=0 B=0"; do env $c ...`: zsh does not
word-split an unquoted parameter, so `env` received one variable named
`QCONFINE` with the value `"0 QOFFLINE=0"`.  This is the **third** appearance of
that exact bug in this project, and the first two are named in the review brief
as a warning.  Re-measured with each assignment passed separately; every table
figure then reproduced.

## P2-11 — the half-board provenance conclusion omitted its new audit-owned rule.  FIXED

The conclusion now says **three**, and lists them: the two corner choice points,
the corner-transfer rule itself, and its priority above cage-now.  The
orientation and fence key applications remain excluded and are named as
excluded, since they change no move.

## P2-12 — priority and inactive-clause accounting were inconsistent.  FIXED

- the clause count is now **four** in both places, the Pass attack-safety key
  included;
- **the published rule list is now in the executable order**, Evade before
  Check.  Rather than assert your 336, the binary now counts it, and `full`
  prints: `Evade and Check both apply in 336 consultations; the Check the
  published order would propose is unplayable in 336`.  The validator does not
  merely tolerate that line — it **checks the two counts are equal** and fails
  if they ever diverge, since the published order rests on exactly that;
- the `hrule_name` header no longer claims only shipped-reachable branches are
  named, which the table beneath it contradicted.

## P2-13 — the cage label was ambiguous.  FIXED

Reproduced independently: of the 220 corner-transfer roots, the quarter cage
predicate is true after the move in **28**.  `hrule_name(29)` now reads "creates
no COMPOSED half-board cage" instead of the unqualified "creates no cage".

## P2-14 — invariant and switch contracts were overbroad.  FIXED, and the published count was wrong

The source comment claiming every quarter rule has an off switch is corrected:
it lists the controls, says a control is not always an off switch, and names the
five that are genuine deletions.

On the invariant, independent replay over both full action maps confirms **the
rook is never capturable: 0 of 175,168 outputs violate it in either method**.
The support half is now scoped to the cage and shrink rules in all three places.

Checking that scope produced a correction you did not ask for.  The document has
led since it was written with "three systematic exceptions" to the rook coming
to rest beside our king.  Counted over every output, there are **five**, and
they total **74,816**, not 74,216:

    the L route          72,640 of 72,640
    mate in one           1,512 of 1,512
    close in                480 of 3,744
    the confinement rule    120 of   664
    the waiting move         64 of    76

Close-in and the confinement rule were missed, and 600 outputs with them.  The
opening paragraph now carries the full table.

## P2-15 — the strict raw-state boundary was incomplete.  FIXED

`parse_fen` now rejects consecutive empty-run digits, so the canonical encoding
of an empty rank is the only one accepted.  And there is now **one** strict
reader, `strict_record`, used by both public raw modes: `game` no longer parses
the placement alone.  It refuses Black-to-act, placement-only, nonzero-clock,
castling/en-passant, malformed-fullmove and malformed-placement records with
`BADFEN`, exactly as `qrule` refuses them.  Both are covered by Rust tests.

## P2-16 — the binding-writing finding was omitted, not fixed.  FIXED

All 38 hand-written action tokens are gone from the source comments — the sweep
over every comment line now returns **zero**.  Each site cites the position as a
FEN, with a pointer to `tools/krk_pgn.py` for the line, which is what the
binding rule asks for.  Three FENs had to be written for placements that were
previously prose; all three parse as legal in-scope positions.

The standalone prose in the quarter document is gone the same way, and the raw
UCI quotation in `docs/review8-brief.md` is rephrased.  One move token remains
in the whole documentation set, inside a verbatim quotation of Daniel's own
dictation, with the FEN and a generator pointer beside it.

## P2-17 — the adversarial suite disappeared at session end.  FIXED

Two things were missing, and both are committed:

- **`tests/evidence_harness.py`** — 27 cases, each building a controlled child
  stream from the real current output, mutating exactly one thing, and asserting
  rejection, plus positive controls for both methods.  It strips `Q*` from its
  own environment first, because with a switch set in the shell it would
  otherwise record a modified stream and assert it was the genuine baseline —
  which it did, once, while being written;
- **Rust tests**: `cargo test --bin krk_daniel` ran 0 tests and now runs **7**,
  covering the placement grammar, the strict record contract, branch naming, the
  mode list, the fake-cage predicate and controller legality.  They were checked
  by mutation: breaking the digit rule and the clock rule makes exactly the two
  relevant tests fail.

`MODES` was hoisted to module scope so the guard and the test genuinely read one
list rather than two copies.

## P2-18 — published artifacts had no identity.  FIXED

Both wrappers now record what produced the evidence.  `krk_validate.py` prints
the binary name, a SHA-256 prefix, the method, the flags and any `Q*` overrides
it stripped, before doing the work so it survives a failing run.  PGNs carry the
digest and the configuration in their headers, and a `--keep-env` variant no
longer wears the shipped method's headers — it is labelled
`MODIFIED quarter method (QADVANCE=6) - NOT the shipped method`.

## What to attack next

1. **The 41.53% — checked, and it holds.**  Rather than leave this as a
   question, every decision point in `quarter()` was walked and its sort key
   read against the control list.  Thirteen slots, nine of them live, summing to
   exactly 175,168; the table is in the audit under "Is that union complete?".
   No sixth audit-authored key.  Two keys did turn out to have no control at all
   — cage creation's smallest-cage key and the shrink's size key — and both are
   now switchable (`QCREATETIE=0`: 928 outputs, mean 21.215; `QSHRINKTIE=0`:
   1,000 outputs, mean 21.235).  Both are **Daniel's**, and unlike the audit's
   near key both decide, so the union is unchanged at five entries and 41.53%.

   One caveat recorded for later: the dropped opposition rule carries a
   rank-before-file key that would be audit-authored if Daniel ever restores it
   (`QOPP=1`, 48 moves).  It is excluded because the rule decides nothing today.
2. **`QSETUPNEAR=0` changing 0 outputs** is the kind of surprising result this
   project treats as a bug until proven otherwise.  It is argued here to be a
   real redundancy, on the evidence that the key is live under `QCENTRE=0`.
   Attack that argument.
3. **The five systematic exceptions.**  That count was wrong for as long as the
   document has existed, and it was wrong because it was read off the rule list
   rather than counted over the outputs.  The half-board document was swept for
   the same class of error afterwards.  Three global claims re-counted over both
   full action maps and confirmed: the rook is never capturable (0/175,168 in
   both methods), no output stalemates (0/175,168 in both), and the cage-now
   census 82,196 / 9,144 / 73,052.

   The fourth, 18,052, needed the binary rather than a reimplementation: read as
   "although some defended rook move existed" it is **37,300**, and only against
   cage-now's own candidate set is it 18,052.  The published number was right
   and its sentence was ambiguous.  Both are now fixed — the sentence pins the
   predicate, and `full` emits the census from the candidate set itself, with
   the validator checking that it adds up.

4. **The harness's own coverage.**  It asserts rejection, which is the easy
   half.  Every one of its 27 cases is a mutation I chose; the class of defect it
   cannot see is the one I did not think to mutate.

