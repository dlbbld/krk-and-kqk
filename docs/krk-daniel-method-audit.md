# The half-board method

> **The method changed again on 2026-09-06.**  Daniel's instruction: "make it
> a general rule if there's a mate-in-one, play it" — the same rule the
> quarter-board method already had as rule 1, now added to this method too, as rule
> 44 ("mate in one, ahead of everything"), ahead of everything else in
> `composed()`'s daniel2 branch.  Conversion is unchanged at 175,168/175,168
> and the worst case is unchanged at 33 white moves; the mean improved from
> 16.373 to 16.322, because this rule can now grab a mate several moves
> before this method's other rules would otherwise have reached one — see
> `docs/kqk-cage-knight-method.md`'s sibling KQK work for the position that
> found this (`5k2/8/5K2/8/8/8/8/3R4 w - - 0 1`: 9 white moves before this
> rule, 1 with it). Answering the natural next question directly: without
> rule 44 (`QMATE1H=0`), this method still converts 100.0000% of all
> 175,168 positions on its own, because rule 6 (Check) already delivers mate
> whenever the black king is confined to the edge and the kings stand in
> opposition — unlike the quarter-board method, where `QMATE1=0` converts
> 0.0000% (below): this method's other rules already finish the job, rule 44
> only makes some games shorter.
>
> **The method changed on 2026-08-29.**  Daniel ruled on the open decisions:
> the audit's Manhattan closing key is gone and Daniel's own rules replaced it — our
> king stays next to the rook, our king never steps onto a square of the cage,
> the closing key is Manhattan alone, the confinement widening is out, and the
> global tie-break keeps only the move along the rook's rank.  The half-board
> method lost the corner-transfer rule and its corner-choice key.
>
> **The headline figures below are re-measured on the new build.  The ablation
> and control tables further down were measured against a PREVIOUS method and
> have not been re-run.**  They are left in place rather than silently edited,
> because a number nobody re-derived is exactly what this project does not
> publish.  Each is being re-measured; until a row says otherwise, read it as
> historical.

Daniel's first KRK method: the rook holds a **fence** cutting the black king off
from part of the board, our king marches up behind it, and the fence tightens
until the black king is mated on the edge.  Implemented as `daniel2()` plus the four
composed-layer rules above it in `src/bin/krk_daniel.rs`, selected by
`--daniel`.

This document describes **the method as it stands** and what is proved about it.
The record of how it got here — five holes found in the original dictation,
rules added and then dropped again, and every figure measured along the way — is
in git and in `docs/review1.md`, `docs/review2.md`, `docs/review3.md` and their
responses.  What is kept here from that record is only what constrains future
work: the readings that were tried and **fail**, with their numbers.

The domain, stated once: **legal positions with White to act and a fresh
halfmove clock** — 175,168 of them.  Black-to-act roots are not enumerated, and
a position arriving with clock already spent is outside the fifty-move claim.

    positions   175168
    mated       175168 = 100.0000%
    worst case  33 white moves   (8/8/8/8/8/1k6/8/K1R5 w - - 0 1)
    mean        16.322
    over fifty  0
    failures    none: no undefined move, no stalemate, no rook lost, no loop

    .venv/bin/python tools/krk_validate.py --daniel

replays 400 games in `python-chess` — 400 distinct starts, every move legal,
every game checkmate, every length as audited, worst halfmove clock 65 of 100 —
and, since Codex review 2, refuses to report success unless the exhaustive audit
itself reports 100% and nothing over the fifty-move rule.

## The rules

Normalised to a north cage: the rook holds a horizontal fence, the black king
above it, our king below it.

1. **Evade.**  The black king attacks the rook: the rook goes to the other end
   of the fence.
2. **`q6`.**  The square the rook wants to advance to is attacked: the rook goes
   to the other end of the fence.
3. **Check.**  Kings in opposition: the rook moves up its file onto the black
   king's rank.  On the last rank that is mate.

   *(This is now the true source order — Evade, `q6`, Check.  Two earlier
   drafts got it wrong in different ways: the first printed Check first, and the
   second moved Evade to the front but left Check ahead of `q6`, while still
   calling the list executable order.  The three predicates are measured over
   35,268 loop consultations, and the binary prints the census under `full`:

       fence predicates over 35268 consultations: Evade 7284, q6 4420,
       Check 1344; overlaps Evade&Check 336, Evade&q6 0, q6&Check 0

   In all 336 Evade/Check overlaps the Check is unplayable, so the action map
   does not depend on that pair's order; the other two pairs never co-apply.
   The validator requires the row and rejects it if the disjointness the
   published order relies on ever fails.)*
   **`q6` was not gated on its own premise until 2026-08-24.**  The attacked-square
   test lived inside the opt-in squeeze clause above it, so with squeeze off
   `q6` fired on "the rook is more than one rank behind the black king" alone.
   The shipped priority hid this — tightening reaches those roots first, and all
   4,420 shipped `q6` roots do have an attacked advance square — but under the
   `--no-tighten` control `q6` took 53,424 roots, of which **42,140** had a
   clear, unattacked, safe advance.  That control was therefore measuring a
   broadened rule, not the published one.  `q6` now tests its own premise:
   0 shipped actions change, 40,820 change under `--no-tighten`, and `QQ6GATE=0`
   restores the old behaviour so the historical figures stay reproducible.  The
   binary prints the split under `full`.  (Codex review 10, P1-4.)

4. **March.**  Otherwise the king walks to the **knight square towards the
   centre** — one file to the side of the black king, on the side nearer the
   middle, two ranks behind the black king — by **Manhattan** distance, and may take the
   opposition on the way.
5. **Pass.**  In post — the king standing on the knight square — slide the rook
   along the fence, to the end **furthest from the black king**.  Which end that
   is depends on a test the earlier statement of this rule omitted:

   - if the black king could walk at the rook **without meeting our king** —
     that is, our own king does not stand between the rook and the black king —
     the rook crosses to the far end of the fence, but only if the black king
     cannot attack that square on its very next move;
   - otherwise the rook stays on its own side and steps one square.

   *(The rule also has a second subclause, "or when no king step comes closer",
   which decides **0** of 175,168 positions: a removable clause, like squeeze.
   Daniel's call.)*

Above those, and reached first, four **composed-layer** rules — the four that run
above `daniel2()`.  "Entry" is reserved below for the *before a cage exists*
subset, which is not the same set: **cage-now** and **entry4** are entry in that
sense, **tighten** runs when a cage already exists, and **corner to corner** is a
flight rule rather than a caging one.  Three of the four executable labels still
carry a legacy "entry:" prefix; tighten's was corrected to "composed:" because
there it was actively wrong, and the census row below follows the label:

- **cage-now** — build a cage as soon as one is available: the rook to a square
  from which it **cannot be captured** and which shuts the black king in,
  smallest cage first.  *Not* "a square our king protects", which is what this
  list said until 2026-08-24: of the 82,196 cage-now decisions the destination
  is defended by our king in **9,144** and undefended in **73,052**, and in
  **18,052** an undefended square is taken although a defended one **from the
  same candidate set** was on offer.  That last qualification matters — read as
  "although some defended rook move existed" the figure is 37,300, and an
  earlier draft of this sentence did not pin it down.  The census is now emitted
  by the binary from the candidate set itself (`full` prints the `cage-now:`
  line) rather than reimplemented alongside it.  What the executable enforces is
  non-capturability;
- **corner to corner**, tried **before** cage-now and therefore an exception to
  "build a cage as soon as one is available" — a cage candidate exists in 208 of
  its 220 roots and a king-protected one in 80.  If the rook stands in a corner
  and the black king attacks it while our own king does not defend it, run the
  rook along its own line to another corner, the one furthest from the black king in Manhattan
  distance and, on a tie, the one on the rook's rank.  It decides **220**
  positions and was missing from this list until 2026-08-24;
- **tighten** — if a cage already exists, tighten it to a strictly smaller one,
  ranks before files;
- **entry4** — with no cage and none to build, run the rook along its free line
  to the edge, then the corner, then cut.

Note what corner-to-corner does *not* do.  The predicate has to be named
exactly, because the three available ones disagree: `fence_state` **alone** is
satisfied in some orientation for **220 of 220**; the composed half-board test —
`fence_state` **and our king strictly outside**, which is what this method
actually uses — is satisfied in **0 of 220**; and the quarter-board method's
`cage_size` reports 28 of 220.  The flight-not-cage conclusion stands under the
composed predicate; the earlier sentence named `fence_state` alone and was
wrong.  It is a flight rule, not a
caging rule, and calling it "corner to corner (cage-now)" in the instrument was
wrong.

Constraints on every move: **the rook may never be capturable** (it may stand
where the black king attacks it if our king defends it), and **never
stalemate**.

On a tie, Daniel's tie-break: **furthest from the black king** in Manhattan
distance where the rule is about distance, then **nearest the centre** —
Manhattan distance to the nearest of d4, d5, e4, e5 — then **the move along the
rank** rather than along the file.

Those keys are Daniel's, but **two of the places they are applied are not
settled**: the cage-now and corner-to-corner choices were never put to Daniel.
Who decided to apply Daniel's keys there is *claimed, not established* — the
ledger has not searched those rows, and this audit's own reading is not a
record.  **Measured before rule 44 (mate in one) existed, and not re-run** —
this table's own prose leans on sub-thousandth deltas, so re-stamping it
needs the same full-precision re-measurement as the number it is built on,
not a guess at how rule 44 shifts each row.  Exact costs, from independent
graphs over all 175,168 roots, against the PREVIOUS method:

| control | actions changed | mean | worst |
| --- | ---: | ---: | ---: |
| shipped | — | 16.373926744611 | 33 |
| `QCCTB=0` (the cage-now key) | 4,020 | 16.381439532335 | 33 |
| `QCTCTB=0` (corner to corner) | 180 | 16.374383449032 | 33 |
| `QTIGHTTB=0` (tighten, **Daniel's own key**) | 6,916 | 16.382649799050 | 33 |

All three remain universal.  The corner-to-corner key's cost is small but **not
zero** — three decimals hid it — and the cage-now delta is 0.007512787724, which
rounds to 0.008 and not 0.007.  The tighten row is listed for scale: it is the
largest of the three and it is Daniel's, so it is not part of the audit-owned
count.  See the provenance table.

## The rules, as games you can play

The list above is words, and words with no move behind them are how the
`corner-first` and side-rule confusions happened.  Below, each rule that decides
a position gets one: a FEN where **that rule chooses White's first move**, and
the complete game from it against the longest defence.  Paste any block into
Lichess and the rule is the move you see played first.

Moves appear **only inside the blocks** — naming the move in prose is what the
binding rule forbids, and an earlier version of this section did it under every
heading.

The rule deciding each root is read off the binary's own `qrule` mode, so these
are attributions from the code rather than guesses, and the labels account for
every root — 82,196 + 52,540 + 21,548 + 7,284 + 4,944 + 4,420 + 1,008 + 1,008 + 220 = **175,168**,
one decision per position.

Every game is generated by `tools/krk_pgn.py`, which binds each White move to
the half-board method's own action map; none of it is typed by hand.  The
`Annotator` names the controller's **source** id, which reproduces from this
commit on any machine, alongside the local binary hash, which does not.

### 30 entry: CAGE-NOW - rook to a non-capturable square that cages

Decides **82,196** of 175,168 roots:

```pgn
[Event "KRK method - mate in 10 white moves"]
[Site "krk_daniel, exhaustive audit"]
[Round "12"]
[White "the half-board method"]
[Black "the defence that holds out longest"]
[Result "1-0"]
[Annotator "krk_daniel source:1aebc39c63350df2 (verified) binary-sha256:817f9f70855a14ea (observed, unverified)"]
[Opening "flags: --daniel --depth=7 --cut=7 | control flags: (none) | env: (none)"]
[Variant "From Position"]
[SetUp "1"]
[FEN "8/R7/8/8/8/8/7k/1K6 w - - 0 1"]

1. Rg7 Kh3 2. Kc2 Kh4 3. Kd3 Kh5 4. Ke4 Kh6 5. Rg1 Kh5 6. Kf4 Kh6 7. Kf5 Kh7 8. Kf6 Kh8 9. Kf7 Kh7 10. Rh1# 1-0
```

### 27 composed: TIGHTEN to a strictly smaller cage

Decides **52,540** of 175,168 roots:

```
[Event "KRK method - mate in 10 white moves"]
[Site "krk_daniel, exhaustive audit"]
[Round "2"]
[White "the half-board method"]
[Black "the defence that holds out longest"]
[Result "1-0"]
[Annotator "krk_daniel source:1aebc39c63350df2 (verified) binary-sha256:817f9f70855a14ea (observed, unverified)"]
[Opening "flags: --daniel --depth=7 --cut=7 | control flags: (none) | env: (none)"]
[Variant "From Position"]
[SetUp "1"]
[FEN "8/8/8/7k/8/8/8/1KR5 w - - 0 1"]

1. Rg1 Kh4 2. Kc2 Kh3 3. Kd3 Kh2 4. Rg8 Kh3 5. Ke4 Kh4 6. Kf5 Kh3 7. Kf4 Kh2 8. Kf3 Kh1 9. Kf2 Kh2 10. Rh8# 1-0
```

### 10 march: the king walks to the knight square

Decides **21,548** of 175,168 roots:

```
[Event "KRK method - mate in 10 white moves"]
[Site "krk_daniel, exhaustive audit"]
[Round "3"]
[White "the half-board method"]
[Black "the defence that holds out longest"]
[Result "1-0"]
[Annotator "krk_daniel source:1aebc39c63350df2 (verified) binary-sha256:817f9f70855a14ea (observed, unverified)"]
[Opening "flags: --daniel --depth=7 --cut=7 | control flags: (none) | env: (none)"]
[Variant "From Position"]
[SetUp "1"]
[FEN "8/8/8/7k/8/8/8/K5R1 w - - 0 1"]

1. Kb2 Kh4 2. Kc3 Kh3 3. Kd4 Kh2 4. Rg8 Kh3 5. Ke4 Kh4 6. Kf5 Kh3 7. Kf4 Kh2 8. Kf3 Kh1 9. Kf2 Kh2 10. Rh8# 1-0
```

### 2  evade: the black king attacks the rook -> the other end of the fence

Decides **7,284** of 175,168 roots:

```
[Event "KRK method - mate in 10 white moves"]
[Site "krk_daniel, exhaustive audit"]
[Round "10"]
[White "the half-board method"]
[Black "the defence that holds out longest"]
[Result "1-0"]
[Annotator "krk_daniel source:1aebc39c63350df2 (verified) binary-sha256:817f9f70855a14ea (observed, unverified)"]
[Opening "flags: --daniel --depth=7 --cut=7 | control flags: (none) | env: (none)"]
[Variant "From Position"]
[SetUp "1"]
[FEN "8/8/8/8/8/8/7k/1K4R1 w - - 0 1"]

1. Rg8 Kh3 2. Kc2 Kh4 3. Kd3 Kh5 4. Ke4 Kh6 5. Kf5 Kh7 6. Rg1 Kh6 7. Rg2 Kh7 8. Kf6 Kh8 9. Kf7 Kh7 10. Rh2# 1-0
```

### 32 entry: ENTRY4 - free line, edge, corner, cage

Decides **4,944** of 175,168 roots:

```
[Event "KRK method - mate in 10 white moves"]
[Site "krk_daniel, exhaustive audit"]
[Round "11"]
[White "the half-board method"]
[Black "the defence that holds out longest"]
[Result "1-0"]
[Annotator "krk_daniel source:1aebc39c63350df2 (verified) binary-sha256:817f9f70855a14ea (observed, unverified)"]
[Opening "flags: --daniel --depth=7 --cut=7 | control flags: (none) | env: (none)"]
[Variant "From Position"]
[SetUp "1"]
[FEN "8/8/8/8/8/8/k1KR4/8 w - - 0 1"]

1. Rd8 Ka3 2. Rb8 Ka4 3. Kc3 Ka5 4. Kc4 Ka6 5. Kc5 Ka7 6. Rb1 Ka6 7. Rb2 Ka7 8. Kc6 Ka8 9. Kc7 Ka7 10. Ra2# 1-0
```

### 4  q6: the advance square is attacked -> the other end of the fence

Decides **4,420** of 175,168 roots:

```
[Event "KRK method - mate in 10 white moves"]
[Site "krk_daniel, exhaustive audit"]
[Round "8"]
[White "the half-board method"]
[Black "the defence that holds out longest"]
[Result "1-0"]
[Annotator "krk_daniel source:1aebc39c63350df2 (verified) binary-sha256:817f9f70855a14ea (observed, unverified)"]
[Opening "flags: --daniel --depth=7 --cut=7 | control flags: (none) | env: (none)"]
[Variant "From Position"]
[SetUp "1"]
[FEN "8/8/8/8/8/8/2RK4/k7 w - - 0 1"]

1. Rc8 Kb1 2. Rc7 Ka2 3. Rb7 Ka3 4. Kc3 Ka4 5. Kc4 Ka5 6. Rb1 Ka6 7. Kc5 Ka7 8. Kc6 Ka8 9. Kc7 Ka7 10. Ra1# 1-0
```

### 5  check: the black king stepped onto our file -> the rook checks

Decides **1,008** of 175,168 roots:

```
[Event "KRK method - mate in 10 white moves"]
[Site "krk_daniel, exhaustive audit"]
[Round "5"]
[White "the half-board method"]
[Black "the defence that holds out longest"]
[Result "1-0"]
[Annotator "krk_daniel source:1aebc39c63350df2 (verified) binary-sha256:817f9f70855a14ea (observed, unverified)"]
[Opening "flags: --daniel --depth=7 --cut=7 | control flags: (none) | env: (none)"]
[Variant "From Position"]
[SetUp "1"]
[FEN "8/8/8/8/2R5/8/1k1K4/8 w - - 0 1"]

1. Rb4+ Ka3 2. Rb8 Ka4 3. Kc3 Ka5 4. Kc4 Ka6 5. Kc5 Ka7 6. Rb1 Ka6 7. Rb2 Ka7 8. Kc6 Ka8 9. Kc7 Ka7 10. Ra2# 1-0
```

### 9  in post at the knight square: pass with the rook

Decides **1,008** of 175,168 roots:

```
[Event "KRK method - mate in 10 white moves"]
[Site "krk_daniel, exhaustive audit"]
[Round "4"]
[White "the half-board method"]
[Black "the defence that holds out longest"]
[Result "1-0"]
[Annotator "krk_daniel source:1aebc39c63350df2 (verified) binary-sha256:817f9f70855a14ea (observed, unverified)"]
[Opening "flags: --daniel --depth=7 --cut=7 | control flags: (none) | env: (none)"]
[Variant "From Position"]
[SetUp "1"]
[FEN "8/8/8/8/2R5/3K4/1k6/8 w - - 0 1"]

1. Rc5 Ka3 2. Rb5 Ka4 3. Rb8 Ka5 4. Kc4 Ka6 5. Kc5 Ka7 6. Rb1 Ka6 7. Rb2 Ka7 8. Kc6 Ka8 9. Kc7 Ka7 10. Ra2# 1-0
```

### 29 entry: corner to corner - rook flight, creates no COMPOSED half-board cage

Decides **220** of 175,168 roots:

```
[Event "KRK method - mate in 12 white moves"]
[Site "krk_daniel, exhaustive audit"]
[Round "7"]
[White "the half-board method"]
[Black "the defence that holds out longest"]
[Result "1-0"]
[Annotator "krk_daniel source:1aebc39c63350df2 (verified) binary-sha256:817f9f70855a14ea (observed, unverified)"]
[Opening "flags: --daniel --depth=7 --cut=7 | control flags: (none) | env: (none)"]
[Variant "From Position"]
[SetUp "1"]
[FEN "8/8/8/8/3K4/8/1k6/R7 w - - 0 1"]

1. Rh1 Kb3 2. Rc1 Ka2 3. Rc8 Kb1 4. Kd3 Kb2 5. Rc7 Ka3 6. Rb7 Ka4 7. Kc4 Ka5 8. Rb1 Ka6 9. Kc5 Ka7 10. Kc6 Ka8 11. Kc7 Ka7 12. Ra1# 1-0
```

## Which rule decides, and how often

`--daniel qrule` names the branch that produced the move for any FEN.  Over all
175,168 positions the census sums exactly:

| rule | positions it decides |
| --- | ---: |
| entry: **cage-now** — rook to a non-capturable square that cages | 82,196 |
| composed: **tighten** to a strictly smaller cage | 52,540 |
| the march | 21,548 |
| evade | 7,284 |
| entry: **entry4** — free line, edge, corner, cage | 4,944 |
| `q6` | 4,420 |
| check | 1,008 |
| in post: pass with the rook | 1,008 |
| entry: corner to corner | 220 |

**Half the method never has a cage to work with**: the genuine no-cage entry
decisions are cage-now, entry4 and corner-to-corner, 87,360 of 175,168 =
49.87%.  Tightening's 52,540 are not entry in the before-a-cage sense — a cage
exists and is made
smaller — so the composed layer above `daniel2()` decides 139,900 positions
while the *before-the-cage* phase is half that.

**Squeeze was dropped on 2026-08-17** because it decided zero positions —
tightening reaches them first.  Removing it changed **0 of 175,168 moves**;
`QSQUEEZE=1` restores it.  It was not dead code in the usual sense: the block is
entered, but by then the rook can never both reach the square behind the black
king and be safe there, so `q6` always takes over.

Squeeze and tightening were alternatives, and only one can be dominant:

    tightening on,  squeeze on    100.0000%   mean 16.374
    tightening on,  squeeze off   100.0000%   mean 16.374   (shipped)
    tightening off, squeeze on    100.0000%   mean 19.992   worst 47
    tightening off, squeeze off    16.7679%   mean  8.439

So `tighten` has moved from carrying length to **carrying conversion**: with
squeeze gone there is nothing behind it.

## Every choice is unique

| choice | decisions | tied |
| --- | ---: | ---: |
| the entry rook square | 4,944 | 0 |
| which orientation — the cage to work in | 87,808 | 0 |
| the tightening cut | 52,540 | 0 |
| the rook's end of the fence | 12,712 | 0 |
| the march step | 21,548 | 0 |
| the cage waiting move | 1,008 | 0 |
| **entry: which cage-now square** | 82,196 | 0 |
| **entry: which corner to run to** | 220 | 0 |

The keys are Daniel's; **at two of the eight sites the decision to apply them
is *claimed, not established*** — cage-now and corner to corner, which Daniel
has never ruled on and which the ledger has not searched.  The keys themselves: furthest from the black king in Manhattan distance
where the rule is about distance, then nearest the centre, then the move along
the rank; smallest cage first where it is about cages, ranks before files.  Four
of the eight sites previously broke ties on a board artefact — the orientation
index, move-generation order, or a hard-coded corner list.  `QORIENT=idx` and
`QFENCETB=0` restore two of those and change **0** moves; `QCCTB=0` and
`QCTCTB=0` restore the other two and change 4,020 and 180.

**Four of the eight keys cost something**, not one — the waiting-move key joins
them once it is genuinely deleted (`QWCTRL=raw`: 336 actions and 28 roots that
stop winning).  The exact figures for the other three are in the table above: cage-now **0.008** (0.007512787724 — an earlier version of
this sentence rounded it down and called it the only one), corner-to-corner
0.000457 (small, but not zero, and three decimals hid it), and tighten 0.008723.
Where a tie-break changes no move it is the tie counter, not the move diff, that
shows it working — and where even the tie counter is satisfied, only a
*reversing* control shows whether the key position is load-bearing.  See the
waiting-move key below.


### Two labels corrected, and the clauses that decide nothing

**"Corner cage" was a false label.**  The rule is generic `cage-now`, and the
function's name was doing the describing.  Of the 82,196 decisions it makes, the
rook starts in a corner in **10,332** and lands in one in **0**; in 71,864 it
neither starts nor finishes in a corner.  The label is now `cage-now` in the
census, in `qrule` and in the provenance table.

**Three more clauses decide nothing** in the shipped configuration, which the
earlier claim that "nothing in the shipped configuration is free" did not allow
for:

- the fence fallback after a hanging check — *if the check would hang, the rook
  goes to the other end of the fence* — decides **0** positions;
- the Pass rule's **attack-safety key** — the far end is only taken if the black
  king cannot attack it next move — changes **0** moves: `QPASSTB=0` drops it
  and the method plays identically at 100.0000%, mean 16.374;
- `entry4`'s corner-vacating branch, which moves our own king out of the corner
  the rook wants, decides **0** — measured, not argued: `QVACATE=0` switches it
  off and changes 0 of 175,168 moves at 100.0000%.

All are Daniel's, all are still in the code, and all are candidates for the
same treatment squeeze got.  **The count, stated once and not repeated
elsewhere: four clauses in the shipped method decide nothing** — the Pass
no-closer fallback, the fence fallback after a hanging check, the Pass
attack-safety key, and `entry4`'s corner-vacating branch.  Squeeze was a fifth
and is already removed.

One caveat on the second of those, now **fixed rather than noted**: the prose
used to list Check before Evade while the source tests Evade first.  The rule
list above has been put into the executable order, and the binary now counts the
overlap so the claim is reproducible rather than asserted — `full` prints

    Evade and Check both apply in 336 consultations; a Check-first order would propose an unplayable Check in 336

so the action map is the same either way, and "the hanging-Check fallback
decides zero" now reproduces in the published order as well as the source's.

## What each rule is worth

**Most of these are replacement controls, not deletions — but not all, and the
difference is per row.**  An earlier version of this paragraph said *every* row
substitutes; that blanket claim was itself wrong, and both it and the opposite
blanket claim are withdrawn.  What each row establishes is the **action-map and
outcome change under that named control**, and nothing more:

- `--no-herd` **substitutes**: it does not leave the march unreplaced but
  activates four legacy branches beneath it, which then decide **23,564**
  positions (17,960 + 2,868 + 1,728 + 1,008 — verified by `qrule` census, where
  the baseline's ids 5, 9 and 10 for those same 23,564 roots disappear).  The
  result stays universal at mean 22.574 / worst 43;
- `QAPPROACH=manh` **substitutes**: a different direct-distance controller,
  not the removal of the target-directed march.  5,100 outputs change and
  17,416/175,168 convert;
- `--no-cage-now` **substitutes**: the legacy corner paths still call the same
  selector, so 10,332 of 82,196 cage-now selections survive (`qrule` id 36).
  71,864 outputs change and 169,404/175,168 convert;
- `--no-entry4` is a genuine **deletion**: control reaches the explicit
  no-action return in `src/bin/krk_daniel.rs`, giving **4,944 roots with no move
  at all** plus 4 downstream loops.  It is the one row that does support a
  removal statement;
- setup, shrink and close-in have no off switch at all, so no row prices them.

| control | switch | diff | conversion | mean | worst |
| --- | --- | ---: | ---: | ---: | ---: |
| **none — as shipped** | | 0 | **100.0000%** | **16.374** | **33** |
| `q6` — advance square attacked → the other end | `--no-q6` | 4,300 | 53.9185% | — | — |
| the march goal is the centre-side knight square | `QSIDE=rook` | 1,368 | 12.4931% | — | — |
| the march minimises Manhattan | `QAPPROACH=manh` | 5,100 | 9.9425% | — | — |
| `cage-now` main branch (the legacy corner paths still call the same selector) | `--no-cage-now` | 71,864 | 96.7094% | — | — |
| `entry4` — free line → edge → corner → cage | `--no-entry4` | 4,944 | 97.1753% | — | — |
| `manhattan` — "further" means files plus ranks | `--no-manhattan` | 2,348 | 99.8093% | — | — |
| `herd` — the march itself | `--no-herd` | 6,240 | 100.0000% | 22.574 | 43 |
| `tighten` — a strictly smaller cage, ranks first | `--no-tighten` | 52,540 | **16.7679%** | 8.439 | 14 |
| …the same control before the `q6` gate was fixed | `--no-tighten QQ6GATE=0` | 52,540 | 16.7679% | 8.439 | 14 |
| the ban on the black king's file | `QFILE=ban` | 2,520 | 100.0000% | 18.620 | 40 |
| the side-switch | `QTARGET=hop` | 600 | 100.0000% | 17.994 | 35 |
| the d/e-file post | `QPOST=de` | 5,140 | 100.0000% | 16.519 | 34 |
| the Pass reachability test **inverted** | `--tie-near-rook` | 672 | 100.0000% | **22.402** | **44** |
| the Pass rook never crosses the fence | `--never-cross` | 144 | 100.0000% | 19.803 | 41 |
| `distant-opp` restored | `--distant-opp` | 3,360 | 100.0000% | 16.709 | 33 |
| `corner-first` restored | `--corner-first` | 592 | 100.0000% | 16.388 | 33 |

Read each row as the price of **that control**, not of the rule it is named
after.  Switching `q6`, the centre-side knight square, the Manhattan march,
`cage-now`, the Manhattan reading of "further" or `tighten` for its alternative
costs conversion; deleting `entry4` costs conversion outright, because there is
nothing beneath it.  One control is universal but longer: under `--no-herd` the
method still mates everywhere, at mean 22.574 against 16.374 — which prices
*the march against its four legacy replacements*, not the march against nothing.
**Four** *clauses inside* those rules are free, the same four counted once
above: the Pass no-closer fallback, the fence-after-hanging-check fallback, the
Pass attack-safety key, and `entry4`'s corner-vacating branch.  (An earlier
version of this sentence said three and omitted the attack-safety key.)

Without `entry4` the method has **no move at all in 4,944 positions** and loops
in 4 more, converting 97.1753%.


### What three of these switches actually measure

Two rows above do not isolate the rule they name, and one measures the opposite
of what its name suggests.  Stated here rather than left for a reader to
discover:

- **`--tie-near-rook` inverts the Pass reachability test** rather than forcing
  the near-rook branch.  Of the 1,008 Pass roots, 144 are reachable and 864 are
  not; the 672 changed outputs are all 144 reachable roots switched to the near
  branch plus 528 non-reachable roots switched the other way (and 336 more sent
  through the other branch with the same output).  So mean 22.402 / worst 44
  prices an inversion.  The genuine never-cross control is `--never-cross`: 144
  moves, mean 19.803, worst 41.
- **`--no-cage-now` does not remove cage-now.**  It disables the main branch,
  but the legacy corner paths still call the same selector, so 10,332 of the
  82,196 baseline cage-now selections survive.  Its 96.7094% therefore measures
  a corner-start restriction plus changed control flow.  The interaction is
  non-monotonic and worth knowing: `--no-cage-now` gives 169,404/175,168 while
  `--no-cage-now --no-entry4` gives **174,053/175,168**.
- **Setup, shrink and close-in have no true off switch** in either method.
  `QSETUPCAGE` swaps setup implementations, the shrink controls alter its gate
  or its measure, and `QORD` changes the closing order.  The ablation table is
  therefore "one control at a time", not "one rule at a time", and no
  single-removal or pair-removal claim can be made for those three.

### Pairs, not just singles

**This is a historical result and is scoped as one.**  Fifteen pairs were tested
— the six switches active *then*, in the `QSQUEEZE=1` configuration of the time:
`--no-herd`, `--no-tighten`, `--no-q6`, `--no-cage-now`, `--no-entry4` and
`--no-manhattan`.  In that configuration no pair could be thrown while keeping
both universal conversion and the fifty-move bound.

It is **not** a current result and not a statement about rules.  The current
single-control table has seven conversion-losing controls, so the current pair
set would be 21 pairs, and it has not been run — and it should not be run until
the `q6` gate fix below is accounted for, since `--no-tighten` before that fix
was measuring a broadened `q6`.  Throwing a switch is also not deleting a rule.
One interaction from the historical sweep does not show up in any single
ablation:

    QSQUEEZE=1 --no-herd                 100%   over fifty      0   worst 43
    QSQUEEZE=1 --no-tighten              100%   over fifty      0   worst 47
    QSQUEEZE=1 --no-herd --no-tighten    100%   over fifty 18,336   worst 68

The `QSQUEEZE=1` is not decoration: that sweep was run before squeeze was
dropped, and the bare commands measure a different experiment.  Re-measured on
this build, with `q6` gated on its own published premise: bare `--no-tighten`
converts 16.7679% (mean 8.439, worst 14 among the roots it does mate), and bare
`--no-herd --no-tighten` converts **18.5650%** (mean 11.135, worst 18).  Before
the `q6` gate fix the second of those read 16.7679% / 10.772 / 18, because `q6`
was silently taking the 42,140 roots squeeze would have handled.

**Under the configuration of the time — with squeeze still in — throwing both
the herd and tighten switches together broke the fifty-move budget although
throwing either alone did not.**  Stated as a property of the two switches under
`QSQUEEZE=1`, which is what was measured; it is not a claim that either rule is
individually dispensable, and `--no-herd` in particular substitutes four legacy
branches rather than removing anything.  A one-control-at-a-time sweep cannot
see an interaction like this, which is the argument for testing pairs in both
methods.  In the shipped configuration the pair no longer arises: `tighten`
breaks conversion on its own.

## The Manhattan reading, re-measured

He dictated on 2026-08-16 that "further" means Manhattan — files plus ranks, not
king moves — and confirmed it as a rule on 2026-08-17.  Under the Chebyshev
reading the method now fails in **334 positions: 128 with no move at all and 206
loops**, converting 99.8093%.

*(An earlier figure of 558 no-move positions was measured on an older
configuration and is retracted.)*

## Provenance

The ownership record is archived in [docs/archive/provenance-half-board-audit.md](archive/provenance-half-board-audit.md) and is no longer maintained.  It answered *whose rule is this*, which was
Daniel's way of checking the method was understood; it is now Daniel's
throughout and the question is retired.

## Reproduction

```bash
cargo build --release --bin krk_daniel
./target/release/krk_daniel selftest
./target/release/krk_daniel --daniel full
.venv/bin/python tools/krk_validate.py --daniel
.venv/bin/python tools/krk_fens.py > fens.txt
./target/release/krk_daniel --daniel qrule < fens.txt
```

`full` prints the conversion, the length distribution, the worst case, and the
tie count for every choice point.  Command-line order no longer matters:
`--daniel` and `--repaired` are applied in a first pass, so `--no-manhattan
--daniel` and `--daniel --no-manhattan` now give the same answer (they did not
before 2026-08-17).

## Where the history went

This document used to carry 670 lines of development record above the method —
the five holes found in Daniel's original dictation, the repairs, and the figures of
every intermediate build.  It is gone, on Daniel's call (2026-08-17): git has
it, and two independent reviews had already found stale claims hiding in it.

What survives here is what constrains future work: the readings that were tried
and **fail**, with their numbers.  The adversarial reviews and their
point-by-point dispositions are in `docs/review1.md`, `docs/review2.md`,
`docs/review3.md` and the matching `*-response.md`.
