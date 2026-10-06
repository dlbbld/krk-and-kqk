# For Daniel: the file-then-rank route — one small authorship item, and one real choice

**Status: awaiting your ruling.  Nothing here is changed until you say so.**

**Correction first, because an earlier version of this page was wrong about
you.**  It said the file-then-rank route's two orderings were the audit's inventions and
asked you to ratify them.  They are yours.  Commit `977683cc` encodes the
quarter-board method "from Daniel's dictation, with every move given reproduced" and
names them explicitly: *"the square one step along the king's file toward the
centre; two-move file-then-rank-route, vertically first; side squares as fallback"*.  Commit
`9b6b2734` repeats it as "Daniel's stated order".  Both records predate the page
that reversed them.  Nothing to ratify; the apology is the correction.

The file-then-rank route decides **72,640 of the 175,168 positions — 41% of the quarter
method** — and it is yours: the route, the three target squares, the centre-file
square first with the side squares as fallback, and the vertical leg of the L
before the horizontal.

**One key inside it is claimed, not established** (`ROUTE-SIDE-ORDER` in
the ledger): this project's own `d675fb5` claims it for the audit, and nothing
settles it.  It is small: when the
centre-file target is unavailable and both side squares are, which of the two to
prefer.  Your dictation names them as "the fallback" without ordering them; the
code takes the one nearer the rook.  `QLSIDE=rev` isolates exactly that key:
**980 outputs**, still 100.0000%, mean 21.193 against 21.185.

That is the whole authorship question here. The rest of this page is a different
matter — a real choice about length that is yours to make either way.

## The alternative on the table

Order the intermediate square by **the cage it makes** — take the first leg that
shuts the black king into the smallest box — instead of by your target order.
Over all 175,168 positions that is worth **0.175 moves per game** (mean 21.010
against 21.185), also at 100.0000% and worst case 32.  *(An earlier draft of
this page said 0.236.  That figure belongs to a different, combined controller —
the cage ordering **plus** aiming the L at any square beside our king,
`QLROUTE=via QLTARGETS=all`, mean 20.949.  It cannot price the single change you
are being asked about.)*

**And it does not replace your orderings.**  `QLROUTE=via` puts a cage score in
front of them and keeps both as the final tie-breaks: under it, reversing the
target order still changes 2,212 outputs and taking the horizontal leg first
still changes 1,128, union 2,820.  So it is a rule *in front of* your order, not
instead of it — which also means "one thing to remember" is not accurate: a
player would still need your two orderings for every position where two
candidates make equally small cages.

0.175 moves per game averaged is small.  In individual positions it is not, and
that is the part worth seeing.

## Where it is worst for the shipped order

```
[Event "KRK method - mate in 25 white moves"]
[Site "krk_daniel, exhaustive audit"]
[Round "2"]
[White "the quarter method"]
[Black "the defence that holds out longest"]
[Result "1-0"]
[Annotator "krk_daniel source:26f9c7a9a22c803e (verified) binary-sha256:fd88184605632e22 (observed, unverified)"]
[Opening "flags: --quarter --depth=7 --cut=7 | control flags: (none) | env: (none)"]
[Variant "From Position"]
[SetUp "1"]
[FEN "5K2/7k/3R4/8/8/8/8/8 w - - 0 1"]

1. Rd7+ Kh8 2. Rd8 Kh7 3. Re8 Kg6 4. Re7 Kf6 5. Ke8 Kf5 6. Kf7 Kf4 7. Re6 Kf5 8. Ke7 Kf4 9. Kf6 Kf3 10. Re5 Kf4 11. Ke6 Kf3 12. Kf5 Kf2 13. Re4 Kf3 14. Ke5 Kf2 15. Kf4 Kf1 16. Re3 Kf2 17. Ke4 Kg1 18. Rf3 Kh1 19. Kf4 Kg2 20. Kg4 Kh1 21. Rg3 Kh2 22. Kf3 Kh1 23. Kf2 Kh2 24. Rf3 Kh1 25. Rh3# 1-0
```

Twenty-five moves.  The same position, ordering the intermediate square by the
cage instead:

```
[Event "KRK method - mate in 2 white moves"]
[Site "krk_daniel, exhaustive audit"]
[Round "1"]
[White "MODIFIED quarter method (QLROUTE=via) - NOT the shipped method"]
[Black "the defence that holds out longest"]
[Result "1-0"]
[Annotator "krk_daniel source:26f9c7a9a22c803e (verified) binary-sha256:fd88184605632e22 (observed, unverified)"]
[Opening "flags: --quarter --depth=7 --cut=7 | control flags: (none) | env: QLROUTE=via"]
[Variant "From Position"]
[SetUp "1"]
[FEN "5K2/7k/3R4/8/8/8/8/8 w - - 0 1"]

1. Rf6 Kh8 2. Rh6# 1-0
```

Mate in two.  This is the largest gap in the direction that favours the
alternative, and there are **16** positions with exactly this 25-against-2 gap:
the black king in the corner with our king two files away on the diagonal, and
the rook anywhere on the four squares of the third rank from the black king that
are far enough from the corner — the same picture in each of the four symmetric
frames.  They are:

    8/8/8/8/8/4R3/k7/2K5 w - - 0 1      2K5/k7/4R3/8/8/8/8/8 w - - 0 1
    8/8/8/8/8/5R2/k7/2K5 w - - 0 1      2K5/k7/5R2/8/8/8/8/8 w - - 0 1
    8/8/8/8/8/6R1/k7/2K5 w - - 0 1      2K5/k7/6R1/8/8/8/8/8 w - - 0 1
    8/8/8/8/8/7R/k7/2K5 w - - 0 1       2K5/k7/7R/8/8/8/8/8 w - - 0 1
    8/8/8/8/8/R7/7k/5K2 w - - 0 1       5K2/7k/R7/8/8/8/8/8 w - - 0 1
    8/8/8/8/8/1R6/7k/5K2 w - - 0 1      5K2/7k/1R6/8/8/8/8/8 w - - 0 1
    8/8/8/8/8/2R5/7k/5K2 w - - 0 1      5K2/7k/2R5/8/8/8/8/8 w - - 0 1
    8/8/8/8/8/3R4/7k/5K2 w - - 0 1      5K2/7k/3R4/8/8/8/8/8 w - - 0 1

The pair of complete games above is for the last of them.  For the other seven,
generate both sides rather than take a number on trust:

```bash
printf '<FEN>\n' | .venv/bin/python tools/krk_pgn.py --quarter
printf '<FEN>\n' | QLROUTE=via .venv/bin/python tools/krk_pgn.py --quarter --keep-env
```

## Where it is worst the other way

The trade is not one-sided.  Here the shipped ordering is far better:

```
[Event "KRK method - mate in 14 white moves"]
[Site "krk_daniel, exhaustive audit"]
[Round "9"]
[White "the quarter method"]
[Black "the defence that holds out longest"]
[Result "1-0"]
[Annotator "krk_daniel source:26f9c7a9a22c803e (verified) binary-sha256:fd88184605632e22 (observed, unverified)"]
[Opening "flags: --quarter --depth=7 --cut=7 | control flags: (none) | env: (none)"]
[Variant "From Position"]
[SetUp "1"]
[FEN "8/8/8/8/8/6R1/8/K3k3 w - - 0 1"]

1. Rg2 Kd1 2. Rb2 Kc1 3. Ka2 Kd1 4. Kb3 Kc1 5. Kc3 Kd1 6. Rc2 Ke1 7. Rd2 Kf1 8. Kd3 Ke1 9. Ke3 Kf1 10. Re2 Kg1 11. Rf2 Kh1 12. Kf3 Kg1 13. Kg3 Kh1 14. Rf1# 1-0
```

Fourteen moves.  The cage-ordered alternative, from the same position:

```
[Event "KRK method - mate in 32 white moves"]
[Site "krk_daniel, exhaustive audit"]
[Round "2"]
[White "MODIFIED quarter method (QLROUTE=via) - NOT the shipped method"]
[Black "the defence that holds out longest"]
[Result "1-0"]
[Annotator "krk_daniel source:26f9c7a9a22c803e (verified) binary-sha256:fd88184605632e22 (observed, unverified)"]
[Opening "flags: --quarter --depth=7 --cut=7 | control flags: (none) | env: QLROUTE=via"]
[Variant "From Position"]
[SetUp "1"]
[FEN "8/8/8/8/8/6R1/8/K3k3 w - - 0 1"]

1. Rb3 Kd2 2. Rb1 Kc2 3. Ka2 Kd3 4. Rb2 Kc3 5. Ka3 Kd4 6. Rb3 Kc4 7. Ka4 Kd4 8. Rb5 Kc4 9. Ka5 Kd4 10. Kb4 Kd3 11. Rc5 Kd4 12. Kb5 Ke4 13. Kc4 Ke3 14. Rd5 Ke4 15. Kc5 Kf4 16. Kd4 Kf3 17. Re5 Kf4 18. Kd5 Kf3 19. Re4 Kf2 20. Ke5 Kf3 21. Kf5 Kf2 22. Kf4 Kf1 23. Re3 Kf2 24. Ke4 Kg1 25. Rf3 Kh1 26. Kf4 Kg2 27. Kg4 Kh1 28. Rg3 Kh2 29. Kf3 Kh1 30. Kf2 Kh2 31. Rf3 Kh1 32. Rh3# 1-0
```

Thirty-two moves — the worst case of the whole method, from a position your
order finishes in fourteen.

## What you are actually choosing between

- **your order, as shipped**: two things to remember — the three target squares
  in order, and vertical leg first.  Never asks what the move *does*.
  Mean 21.185.
- **the cage order in front of it**: measure, for each legal first leg, the box
  it leaves the black king, and take the smallest; your two orderings then break
  whatever that leaves equal.  So it is one thing to remember **in addition to**
  what you already have, not instead of it.  Mean 21.010.

The audit's opinion, for what it is worth: **keep your order**.  "Play the first
leg towards the square on our king's file" is something a person executes
without calculating; "measure the box each candidate leaves" is not, and it does
not even replace the rules it sits in front of.  0.175 moves per game is a low
price for keeping a measurement out of 41% of the positions.

Two things to rule on, and they are independent:

1. **The side-to-side ordering** — when the centre-file target is gone and both
   side squares are available, the code prefers the one nearer the rook.  That
   one key is **claimed, not established** (`ROUTE-SIDE-ORDER`); `QLSIDE=rev` prices it at 980 outputs and mean
   21.193.  Ratify it, replace it, or say it does not matter;
2. **The cage ordering** — take it for 0.175 moves per game and the extra
   measurement, or leave it.  This one is a preference, not an authorship
   question.

## Reproduction

```bash
./target/release/krk_daniel --quarter full
QLSIDE=rev  ./target/release/krk_daniel --quarter full   # the one unsettled key here
QLROUTE=via ./target/release/krk_daniel --quarter full   # the cage ordering
QLROUTE=via QLTARGETS=all ./target/release/krk_daniel --quarter full
QLTORD=rev  ./target/release/krk_daniel --quarter full   # reverses YOUR target order
QLLEG=horiz ./target/release/krk_daniel --quarter full   # reverses YOUR leg order
```

Every PGN above was generated by `tools/krk_pgn.py`, which checks each move
against the named method's own action map, requires Black to play a defence that
holds out longest, and refuses to print anything it cannot verify.
