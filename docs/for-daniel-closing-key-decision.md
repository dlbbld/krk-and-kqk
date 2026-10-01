# For Daniel: the closing rule needs a second key, and who chose it is unsettled

**Status: awaiting your ruling.  Nothing here is changed until you say so.**

For the king closing in on the black king you said:

> *"same Chebyshev, opposition wins"*

That is a first key — smallest Chebyshev distance — and a partial second one:
among equally-close squares, prefer the opposition. It does not order the rest,
and the rest is most of them. Of **3,800** closing consultations, **2,768** have
no opposition candidate at all, so your second key never applies in them.

The gap is filled with **Manhattan distance** — `MANHATTAN-CLOSING-KEY` in the
ledger, verdict **claimed, not established**: `c794d03d` introduces it with no
author stated, and the records claiming it for the audit are this project's
own `4a034919` and `47e7bb4`.  Among the
Chebyshev-closest squares, take the one with the smallest Manhattan distance to
the black king. That key separates **2,440** of the 3,800.

**Unlike the other open items, this one is not optional.** With your stated
ordering alone — Chebyshev, then opposition, with your ratified tie-break still
in place — the method changes 324 moves and **stops mating from 103,578 of the
175,168 positions**. It does not lose the rook and it is never stuck for a move:
it simply cycles forever. Conversion falls from 100.0000% to **40.8693%**.

## What that looks like

From `6k1/8/8/5R2/4K3/8/8/8 w - - 0 1`, as shipped:

```
[Event "KRK method - mate in 9 white moves"]
[Site "krk_daniel, exhaustive audit"]
[Round "3"]
[White "the quarter method"]
[Black "the defence that holds out longest"]
[Result "1-0"]
[Annotator "krk_daniel source:fcff092b751d212e (verified) binary-sha256:a041103166e0b113 (observed, unverified)"]
[Opening "flags: --quarter --depth=7 --cut=7 | control flags: (none) | env: (none)"]
[Variant "From Position"]
[SetUp "1"]
[FEN "6k1/8/8/5R2/4K3/8/8/8 w - - 0 1"]

1. Kf4 Kg7 2. Kg5 Kh7 3. Rf6 Kg7 4. Kf5 Kh8 5. Rg6 Kh7 6. Kf6 Kh8 7. Kf7 Kh7 8. Rf6 Kh8 9. Rh6# 1-0
```

Nine moves. With your stated ordering alone:

```
[Event "KRK method - mate in 9 white moves"]
[Site "krk_daniel, exhaustive audit"]
[Round "1"]
[White "MODIFIED quarter method (QORD=danielonly) - NOT the shipped method"]
[Black "the defence that holds out longest"]
[Result "1-0"]
[Annotator "krk_daniel source:fcff092b751d212e (verified) binary-sha256:a041103166e0b113 (observed, unverified)"]
[Opening "flags: --quarter --depth=7 --cut=7 | control flags: (none) | env: QORD=danielonly"]
[Variant "From Position"]
[SetUp "1"]
[FEN "6k1/8/8/5R2/4K3/8/8/8 w - - 0 1"]

1. Ke5 Kg7 2. Rf6 Kh7 3. Kf5 Kg7 4. Kg5 Kh8 5. Rg6 Kh7 6. Kf6 Kh8 7. Kf7 Kh7 8. Rf6 Kh8 9. Rh6# 1-0
```

A four-move cycle. The record stops at move 200 because that is the PGN
display cap, not because the audit gives up: the exhaustive graph proves the
cycle to a fixpoint, so the position is never won under this configuration.
There are **172** positions where dropping the Manhattan key both changes the
move and turns a win into a loop; this is the shortest of them.

## Why the key is doing real work here

Compare the first move of the two games above. Both are king moves that satisfy
your rule exactly as stated: the same Chebyshev distance from the black king,
and neither is an opposition square, so your second key is silent in both. Your
ratified tie-break cannot separate them either — both destinations are central
squares, so both score zero on "nearest the centre", and both moves leave the
rank, so both score the same on "the move along the rank". What tells them apart
is only the Manhattan distance, where the shipped move closes the gap by one and
the other does not close it at all.

**So your stated rule does not choose here.** This position is one of the
**112** closing choices it leaves undetermined, and what actually gets played is
whichever candidate the move generator happens to produce first. Verify it:

```bash
QORD=danielonly QTIEDUMP=7 ./target/release/krk_daniel --quarter full
```

prints this FEN among the tied ones. The Manhattan key is what breaks that tie,
and it breaks it toward the square that is genuinely closer counting files plus
ranks. Without it the choice is arbitrary, and here the arbitrary answer cycles.

## What you are choosing between

1. **Ratify Manhattan as your second key** — "of the squares equally close in
   king moves, take the one closest counting files plus ranks" — which is the
   same measure you already dictated for "further" in the half-board method and
   for the march. This costs nothing: it is what is shipped and proved;
2. **Give a different second key.** Anything total will do; it gets measured the
   same way and this document gets rewritten;
3. **Keep only what you stated** and accept 40.8693%. Not a real option, but it
   is the honest third row.

The audit's opinion: **option 1**, and with more confidence than on the other
open items — Manhattan is already your measure elsewhere in the project, so
ratifying it here makes the method more uniform rather than less.

## Reproduction

```bash
./target/release/krk_daniel --quarter full
QORD=danielonly ./target/release/krk_daniel --quarter full
QORD=danielraw  ./target/release/krk_daniel --quarter full
```

`QORD=danielraw` drops your tie-break as well: 16.9534%, with 1,848 closing
choices left undetermined.
