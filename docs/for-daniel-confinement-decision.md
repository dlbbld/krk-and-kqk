# For Daniel: the confinement rule fires where the black king is not confined

**Status: awaiting your ruling.  Nothing here is changed until you say so.**

On 2026-08-17 you dictated the rule this way:

> *"if the opponent king is confined to a rank or to a file, now our king must
> come basically orthogonal to this rank or file … opponent on the first rank,
> our rook on the second, our king must go to the third rank … then it's a new
> situation"*

The code does not test whether the black king is confined.  It tests something
purely geometric: **the strip beyond the rook, on the black king's side, is one
line wide** — true whenever the rook stands one line in from an edge with the
black king beyond it, whether or not that wall actually holds.

Of the **664** positions the rule decides:

| | |
| --- | ---: |
| a real cage — the rule applies as you stated it | 536 |
| the wall has a hole: **our own king** stands on the rook's line between the rook and the black king | 120 |
| our own king is **inside** the strip | 8 |

So in **128** of the 664 the black king is not confined at all.  That extension
is **claimed, not established** in the ledger (`CONFINEMENT-ENTRY-WIDENING`), and you have never been shown it.

## What the extension is worth

There are two different controls here and only one of them answers the question
you are being asked.

`QCONFINE=off` removes the **whole branch**, including the 536 roots where the
rule applies exactly as you dictated it: 92 outputs change, 88 of the 120
blocked-wall roots and 4 of the 536 real-cage roots.  That is not the price of
the extension — it is the price of the extension *plus four of your own moves*.

`QCONFINE=cageonly` is the control that isolates it: keep your rule wherever
there is a real cage, delete the branch only where the wall has a hole or our
king is inside the strip.  That changes **88 outputs**, all of them in the
128 roots outside your precondition.

Either way the method stays at **100.0000%** and the mean goes from 21.185 to
21.195 — a delta of **0.0099**, about one hundredth of a move per game, not the
tenth an earlier draft of this page claimed.

## The clearest case, and it is one of the 120

`2k5/6KR/8/8/8/8/8/8 w - - 0 1`.  The rook holds the seventh rank and the black
king is on the eighth, so the strip is one rank wide and the rule fires.  But
our own king stands on the seventh rank between the rook and the black king's
file, so **the wall has a hole in it**: this is not a cage, and the black king
is not confined.  `qrule` confirms the confinement rule is what decides here.

With the extension, as shipped:

```
[Event "KRK method - mate in 11 white moves"]
[Site "krk_daniel, exhaustive audit"]
[Round "1"]
[White "the quarter method"]
[Black "the defence that holds out longest"]
[Result "1-0"]
[Annotator "krk_daniel source:d70b3b0bc34fe5e2 (verified) binary-sha256:f9f46670fd1d85d5 (observed, unverified)"]
[Opening "flags: --quarter --depth=7 --cut=7 | control flags: (none) | env: (none)"]
[Variant "From Position"]
[SetUp "1"]
[FEN "2k5/6KR/8/8/8/8/8/8 w - - 0 1"]

1. Kg6 Kb8 2. Rf7 Ka8 3. Kf6 Kb8 4. Re7 Ka8 5. Ke6 Kb8 6. Rd7 Ka8 7. Kd6 Kb8 8. Rc7 Ka8 9. Kc6 Kb8 10. Kb6 Ka8 11. Rc8# 1-0
```

Nine moves.  Without the extension — your rule applied only where it says it
applies:

```
[Event "KRK method - mate in 11 white moves"]
[Site "krk_daniel, exhaustive audit"]
[Round "1"]
[White "MODIFIED quarter method (QCONFINE=cageonly) - NOT the shipped method"]
[Black "the defence that holds out longest"]
[Result "1-0"]
[Annotator "krk_daniel source:d70b3b0bc34fe5e2 (verified) binary-sha256:f9f46670fd1d85d5 (observed, unverified)"]
[Opening "flags: --quarter --depth=7 --cut=7 | control flags: (none) | env: QCONFINE=cageonly"]
[Variant "From Position"]
[SetUp "1"]
[FEN "2k5/6KR/8/8/8/8/8/8 w - - 0 1"]

1. Kg6 Kb8 2. Rf7 Ka8 3. Kf6 Kb8 4. Re7 Ka8 5. Ke6 Kb8 6. Rd7 Ka8 7. Kd6 Kb8 8. Rc7 Ka8 9. Kc6 Kb8 10. Kb6 Ka8 11. Rc8# 1-0
```

Twenty-five.  Sixteen moves for a case your rule does not describe.  **Eight**
positions share this exact 9-against-25 gap, two in each symmetric frame:

    8/8/k7/8/8/8/1K6/1R6 w - - 0 1      8/8/8/8/8/8/RK6/5k2 w - - 0 1
    8/8/7k/8/8/8/6K1/6R1 w - - 0 1      8/8/8/8/8/8/6KR/2k5 w - - 0 1
    5k2/RK6/8/8/8/8/8/8 w - - 0 1      1R6/1K6/8/8/8/k7/8/8 w - - 0 1
    2k5/6KR/8/8/8/8/8/8 w - - 0 1      6R1/6K1/8/8/8/7k/8/8 w - - 0 1

Across all **88** outputs the isolating control changes, the extension is ahead
almost everywhere:

| how much shorter the extension is | positions |
| ---: | ---: |
| 16 moves | 8 |
| 15 moves | 32 |
| 14 moves | 16 |
| 13 moves | 16 |
| no change in length | 8 |
| **1 move longer** | **8** |

*(An earlier version of this table used `QCONFINE=off` and so had 92 rows with
12 unchanged.  The four extra are inside your own real-cage rule and are not the
extension's doing.)*

## Where the extension costs

It is not free everywhere.  In **eight** positions it is one move worse.  Here
is one of them in full, both sides.  As shipped:

```
[Event "KRK method - mate in 5 white moves"]
[Site "krk_daniel, exhaustive audit"]
[Round "14"]
[White "the quarter method"]
[Black "the defence that holds out longest"]
[Result "1-0"]
[Annotator "krk_daniel source:d70b3b0bc34fe5e2 (verified) binary-sha256:f9f46670fd1d85d5 (observed, unverified)"]
[Opening "flags: --quarter --depth=7 --cut=7 | control flags: (none) | env: (none)"]
[Variant "From Position"]
[SetUp "1"]
[FEN "8/8/8/8/8/8/3KR3/k7 w - - 0 1"]

1. Kd3 Kb1 2. Rc2 Ka1 3. Kc3 Kb1 4. Kb3 Ka1 5. Rc1# 1-0
```

And with the extension removed, your rule alone (`QCONFINE=cageonly`):

```
[Event "KRK method - mate in 5 white moves"]
[Site "krk_daniel, exhaustive audit"]
[Round "2"]
[White "MODIFIED quarter method (QCONFINE=cageonly) - NOT the shipped method"]
[Black "the defence that holds out longest"]
[Result "1-0"]
[Annotator "krk_daniel source:d70b3b0bc34fe5e2 (verified) binary-sha256:f9f46670fd1d85d5 (observed, unverified)"]
[Opening "flags: --quarter --depth=7 --cut=7 | control flags: (none) | env: QCONFINE=cageonly"]
[Variant "From Position"]
[SetUp "1"]
[FEN "8/8/8/8/8/8/3KR3/k7 w - - 0 1"]

1. Kd3 Kb1 2. Rc2 Ka1 3. Kc3 Kb1 4. Kb3 Ka1 5. Rc1# 1-0
```

Five moves against four.  The other seven are one in each remaining frame; the
same pair of complete games can be generated for any of them, and the numbers
are not restated here because a claim about a game belongs in the game:

```bash
printf '<FEN>\n' | .venv/bin/python tools/krk_pgn.py --quarter
printf '<FEN>\n' | QCONFINE=cageonly .venv/bin/python tools/krk_pgn.py --quarter --keep-env
```


    8/8/8/8/8/8/3KR3/k7 w - - 0 1      8/8/8/8/8/8/3RK3/7k w - - 0 1
    8/8/8/1R6/1K6/8/8/k7 w - - 0 1      8/8/8/6R1/6K1/8/8/7k w - - 0 1
    k7/8/8/1K6/1R6/8/8/8 w - - 0 1      7k/8/8/6K1/6R1/8/8/8 w - - 0 1
    k7/3KR3/8/8/8/8/8/8 w - - 0 1      7k/3RK3/8/8/8/8/8/8 w - - 0 1

## What you are choosing between

*(An earlier version of this page priced the decision at 92 outputs using
`QCONFINE=off`.  That control also deletes four moves inside your own rule, so
it never isolated what you are being asked to rule on.  The isolating control
was added on 2026-08-24 and the figure is 88.)*

1. **Ratify the geometric test as the rule** — "when the rook stands one line in
   from an edge and the black king is beyond it, bring our king one line further
   out, opposite the black king".  This is what the shipped method does, it is
   arguably *easier* to apply at the board than judging whether a wall really
   holds, and it costs nothing in coverage;
2. **Keep your rule as dictated** and accept `QCONFINE=cageonly`: 88 different moves,
   still 100.0000%, mean 21.195 instead of 21.185.  The 88 blocked-wall
   positions are then played by whatever rule comes next;
3. **Split them**: apply the rule only where there is a real cage, and dictate
   something separate for the case where our own king stands in the wall — a
   genuine position type the method meets 120 times and has no rule of its own
   for.

The audit's opinion: **option 1**.  The test the code applies is simpler to
execute than the one you dictated, and the 128 positions where they differ are
positions where the geometric rule happens to play well.  But it is your rule
and your call, and the documentation now states plainly that a reader applying
your version will diverge from the proved controller in 88 positions.

## Reproduction

```bash
./target/release/krk_daniel --quarter full
QCONFINE=cageonly ./target/release/krk_daniel --quarter full
QCONFINE=off      ./target/release/krk_daniel --quarter full
printf '2k5/6KR/8/8/8/8/8/8 w - - 0 1\n' | ./target/release/krk_daniel --quarter qrule
```
