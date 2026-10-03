# The quarter-board method

> **Historical audit.** The rules, measurements and control switches below
> describe earlier implementations. The current
> [playing instructions](krk-quarter-board-method.md) split Quick into Q1/Q2/Q3
> and check Q1 first in C and B. The prior exhaustive measurement of this same
> combination found all 175,168 starts mating, maximum 33 White moves.
> The latest edited source has only a
> [static review](../review/quarter-q123-alignment.md); no fresh harnesses have run.
> The historical games below have not been regenerated as current evidence.

> **The method changed on 2026-08-29.**  Daniel ruled on the open decisions:
> the audit's Manhattan closing key is gone and Daniel's own rules replaced it — our
> king stays next to the rook, our king never steps onto a square of the cage,
> the closing key is Manhattan alone, the confinement widening is out, and the
> global tie-break keeps only the move along the rook's rank.  The half-board
> method lost the corner-transfer rule and its corner-choice key.
>
> **The headline figures below are re-measured on the new build.  The ablation
> and control tables further down were measured against the PREVIOUS method and
> have not been re-run.**  They are left in place rather than silently edited,
> because a number nobody re-derived is exactly what this project does not
> publish.  Each is being re-measured; until a row says otherwise, read it as
> historical.

Daniel's second KRK method: the rook is **kept beside its own king** wherever it
comes to rest, and a **cage** — the rectangle the rook shuts the black king
into — is created and then shrunk until the black king is mated on the edge.
**Five** systematic exceptions, counted over every one of the 175,168 outputs
rather than read off the rule list — in **74,816** of them the rook does not
come to rest beside our king:

| rule | decides | rook not beside our king |
| --- | ---: | ---: |
| the file-then-rank route, whose first leg deliberately leaves the rook unprotected | 72,640 | 72,640 |
| the check, rule 1 | 1,512 | 1,512 |
| close in | 3,744 | 480 |
| the confinement rule | 664 | 120 |
| the waiting move | 76 | 64 |

Earlier drafts named the first, second and last of those and called it three;
close-in and the confinement rule were missed, and 600 outputs with them.  In
all 74,816 the invariant is the weaker one the method actually needs — **the
rook is never capturable**, which independent replay confirms holds in
175,168/175,168 outputs of both methods.  Implemented as `quarter()` in
`src/bin/krk_daniel.rs`, selected by `--quarter`.

This document describes **the method as it stands** and what is proved about it.
The record of how it got here — a first version that was deleted, thirteen rules
that became eight, and every figure measured along the way — is in git and in
`docs/review1.md`, `docs/review2.md`, `docs/review3.md` and their responses.
What is kept here from that record is only what constrains future work: the
things that were tried and **fail**, with their numbers, so that nobody runs
them again.

The domain, stated once: **legal positions with White to act and a fresh
halfmove clock** — 175,168 of them.  Black-to-act roots are not enumerated, and
a position arriving with clock already spent is outside the fifty-move claim.

    positions   175168
    mated       175168 = 100.0000%
    worst case  32 white moves   (8/8/8/8/8/2R5/8/K2k4 w - - 0 1)
    mean        21.006
    over fifty  0
    failures    none: no undefined move, no stalemate, no rook lost, no loop

Every legal Black reply expanded, by backward induction to a fixpoint — not a
sample, not a trace.  Replayed independently in `python-chess`: 400 games, 400
distinct starts, every move legal, every game checkmate, every length equal to
the audit's claim, longest 32, worst halfmove clock at mate **63 of 100**.

    .venv/bin/python tools/krk_validate.py --quarter

That tool fails closed: run against a deliberately broken configuration
(`QCREATE=0 QCHECK=0`) it reports the broken games rather than printing them, so
a clean run is evidence rather than decoration.

The worst case, whole:

    [Event "KRK method - mate in 32 white moves"]
    [Site "krk_daniel, exhaustive audit"]
    [Round "8"]
    [White "the quarter method"]
    [Black "the defence that holds out longest"]
    [Result "1-0"]
    [Annotator "krk_daniel source:26f9c7a9a22c803e (verified) binary-sha256:fd88184605632e22 (observed, unverified)"]
    [Opening "flags: --quarter --depth=7 --cut=7 | control flags: (none) | env: (none)"]
    [Variant "From Position"]
    [SetUp "1"]
    [FEN "8/8/8/8/8/2R5/8/K2k4 w - - 0 1"]

    1. Ra3 Kc2 2. Ra2+ Kb3 3. Kb1 Kc3 4. Rb2 Kd3 5. Rc2 Ke3 6. Kc1 Kd3 7. Kd1 Kd4 8. Re2 Kd3 9. Ke1 Kc3 10. Rd2 Kb3 11. Kd1 Kc3 12. Kc1 Kc4 13. Kc2 Kb4 14. Rd3 Kc4 15. Kd2 Kb4 16. Rc3 Ka4 17. Kc2 Kb4 18. Kb2 Kb5 19. Kb3 Ka5 20. Rc4 Kb5 21. Kc3 Kb6 22. Kb4 Ka6 23. Rc5 Kb6 24. Kc4 Kb7 25. Kb5 Ka7 26. Rc6 Kb7 27. Kc5 Ka8 28. Rb6 Ka7 29. Kc6 Ka8 30. Kc7 Ka7 31. Rc6 Ka8 32. Ra6# 1-0

## The rules as they now stand

Apply the first that fits.

1. **Mate in one** — play it, ahead of everything.
2. **Setup** — if the rook is not beside our own king, move it to a square our
   king protects, taking the one that makes the **smallest cage**; if no
   protected square makes a cage, the one **nearer the centre**, and on a
   further tie the one **nearest the rook's current square**.  That last key is
   attributed to the audit rather than Daniel — though `e52bb840` shows it is
   the *superseded* primary key, replaced by Daniel's nearer-the-centre rule
   and still present at lower priority — and it needs **two** measurements because one of
   them alone has been misread twice.  It **separates 1,760** of the 81,384
   direct-setup decisions — the binary counts both and `full` prints the
   `setup:` line — and dropping it (`QSETUPNEAR=0`) changes **0 baseline
   actions**, because Daniel's ratified tie-break selects the same square in
   all 1,760.  It does *not* follow that the key decides nothing: it
   participates in 1,760 decisions and is redundant with another live key.
   The key is live — under `QCENTRE=0`, dropping it moves 1,056 outputs — so the
   zero is a real redundancy and not a dead switch.  (`QCENTRE=0` does not make
   it "the only key", which an earlier clause here claimed and the paragraph
   below already retracts: the global tie-break stays live in every one of these
   configurations.)

   The **redundancy is real; the earlier explanation of it was not**, and is
   withdrawn.  That draft said `QCENTRE=0` makes the near-rook key "the only
   key" and that `QCENTRE=0 QSETUPNEAR=0` "strips both centre keys".  Neither is
   true: the global tie-break `qtb` is still appended to the setup key in both
   configurations, so a centre selector is always present.  The exact matrix is

   | configuration | outputs changed |
   | --- | ---: |
   | `QSETUPNEAR=0` | 0 |
   | `QCENTRE=0` | 1,056 |
   | `QCENTRE=0 QSETUPNEAR=0` | 0 |
   | `QCENTRE=0 QCENTRETB=0` | 1,124 |
   | `QCENTRE=0 QCENTRETB=0 QSETUPNEAR=0` | 1,124 |

   The last two maps are identical, which is the honest statement of the
   result: **with both centre selectors genuinely removed, the near-rook key
   changes nothing.**  The 1,056 under `QCENTRE=0` alone happens because the
   near-rook key temporarily outranks the still-live tie-break; switching it off
   lets that tie-break recreate the baseline.  An even earlier draft priced the
   key at 880 moves, which came from replacing it with generator order rather
   than removing it; that too is withdrawn.

   If no protected square can be reached in one move, play the first leg of an
   L towards one.  **Which L**, in order: the target list is the square on our
   king's file towards the centre, then the two squares beside our king ordered
   by distance from the rook's current square; and for a given target, the
   vertical leg before the horizontal one.

   **The route and both orderings are Daniel's.**  Commit `977683cc` encodes the
   method "from Daniel's dictation, with every move given reproduced" and names
   them: *"the square one step along the king's file toward the centre;
   two-move file-then-rank-route, vertically first; side squares as fallback"*.  Commit
   `9b6b2734` repeats it as "Daniel's stated order".

   **One key inside the route is claimed, not established** (`ROUTE-SIDE-ORDER` in the ledger): which of the two *side* squares
   to prefer when the centre-file target is unavailable and both are reachable.
   The dictation names them as the fallback without ordering them; the code
   takes the one nearer the rook.  `QLSIDE=rev` isolates that key and changes
   **980** outputs, still 100.0000%, mean 21.193.

   Reversing Daniel's own keys is measurable but is *not* an audit-authorship
   control: `QLTORD=rev` changes 72,076 outputs and `QLLEG=horiz` 47,288, both
   still at 100.0000% (mean 21.683 and 21.598).  `QLTORD=rev` in particular
   reverses the whole target list, so it also reverses the centre-first priority
   the dictation records.  Of the 72,640 L decisions, 72,328 have more than one
   valid first leg; this branch alone is 41.47% of the method.

   *(An earlier version of this passage called both orderings the audit's.  That
   was wrong — see the provenance section — and it is the error that produced a
   42.11% audit-authorship figure.)*
3. **Same line** — if the rook and both kings stand on one rank (or one file),
   that is not a cage and cannot be shrunk: the rook steps one square off the
   shared line, away from the edge the black king is nearer to.
4. **Make a cage** — with no cage, move the rook to a square our king protects
   that creates one, taking the smallest cage on offer.
5. **Shrink** — with a cage, move the rook, still protected, to make the cage
   strictly smaller.
6. **The rook stands one line from an edge, with the black king beyond it** — a
   new situation with a rule of its own: our king comes **orthogonal** to that
   line.  With the black king on the first rank and our rook on the second, our
   king goes to the third — to the square directly opposite the black king, one
   line beyond the rook — walking there by Manhattan distance.

   The heading used to read "the black king is confined to one line", which is
   what Daniel dictated and **not** what fires.  The test in the code is purely
   geometric: the strip beyond the rook, on the black king's side, is one line
   wide.  It does not ask whether that wall actually holds.  Of the 664 roots
   the rule decides, **536** have a real cage, **120** have our own king
   standing on the rook's line between the rook and the black king — a hole in
   the wall — and in **8** our king is inside the strip itself.  So in 128 of
   the 664 the black king is not confined at all, and the rule fires anyway.

   That extension is **claimed, not established** (`CONFINEMENT-ENTRY-WIDENING`) — the rule itself is Daniel's — and it is load-bearing.  The
   control that **isolates** it is `QCONFINE=cageonly`, which keeps Daniel's
   rule wherever there is a real cage and deletes the branch only outside the
   precondition: **88 outputs**, all of them among the 120 blocked-wall roots,
   still 100.0000% at mean 21.195.  (`QCONFINE=off` deletes the whole branch
   including Daniel's own case, and changes 92 — the extra four are inside the
   dictated rule and are not the extension's price.  Earlier drafts used 92
   throughout.)  So what the extension buys is length, not coverage, and a
   reader applying the rule as Daniel stated it diverges from the proved
   controller in **88** positions.
7. **Close in** — our king moves to the square with the smallest Chebyshev
   distance to the black king, then the smallest Manhattan.  That is not the
   same as "approaches", and the difference is measured: of 3,744 closing
   decisions the Chebyshev distance falls in 2,840, is equal in 896 and **rises
   in 8**; the Manhattan distance falls in 3,592 and **rises in 152**.  The
   filter that would forbid retreating is the retired `QNEARER=1`, and restoring
   it costs 72 positions.
8. **Wait** — pass with the rook.  Two ways in, and the second was missing from
   this list until 2026-08-24:

   - when no king move comes closer **and** a rook move exists after which every
     black reply allows mate next move, play **such a move** — the mate in two
     Daniel described;
   - when the king has **no admissible move** — those 12 roots do have legal
     king moves, 52 in total, but each either stalemates (16) or exposes the
     rook (36), so none survives the method's own constraints.

   Among those, take the square that leaves the black king fewest squares, on a
   tie the smaller cage — that tie-break is **claimed, not established** (`WAITING-BOX-CAGE-TIEBREAK`); see the
   provenance table.  Here alone the rook need only be **safe**, not guarded,
   which is what lets the quiet rook move in Daniel's own line from
   `8/8/8/8/K7/8/3R4/k7 w - - 0 1` be played; `tools/krk_pgn.py` generates it.

   The selector used to rank *every* safe rook move once the gate had fired, so
   20 of the 76 waiting decisions did not satisfy the rule as written.
   Restricting it to the qualifying moves changes 8 moves and costs nothing:
   100.0000%, mean 21.185, worst 32.  `QWAITSEL=all` restores the old selector;
   `QWAITSEL=strict` shows why the second path is needed — dropping the
   non-qualifying candidates outright leaves **12 positions with no move at
   all**.

Two constraints on every move:

1. **the rook may never be capturable** — it may stand where the black king
   attacks it, provided our own king defends it.  That is Daniel's ratified reading
   of rook safety;
2. **never stalemate the black king.**

Neither is cosmetic.  `QSTALE=0` removes the stalemate filters: the method then
converts **6,780 of 175,168 (3.8706%)** with 56 immediate stalemates and 168,332
loops.  *(An earlier draft said 120 stalemates and 6,740; both were measured on
an older build, and until 2026-08-24 there was no switch with which to
re-measure them.)*

The two sides of that, in full, from `8/8/8/8/8/8/8/k1KR4 w - - 0 1`:

```
[Event "KRK method - mate in 14 white moves"]
[Site "krk_daniel, exhaustive audit"]
[Round "16"]
[White "the quarter method"]
[Black "the defence that holds out longest"]
[Result "1-0"]
[Annotator "krk_daniel source:26f9c7a9a22c803e (verified) binary-sha256:fd88184605632e22 (observed, unverified)"]
[Opening "flags: --quarter --depth=7 --cut=7 | control flags: (none) | env: (none)"]
[Variant "From Position"]
[SetUp "1"]
[FEN "8/8/8/8/8/8/8/k1KR4 w - - 0 1"]

1. Kc2+ Ka2 2. Rb1 Ka3 3. Rb2 Ka4 4. Rb3 Ka5 5. Kc3 Ka4 6. Kc4 Ka5 7. Rb4 Ka6 8. Rb5 Ka7 9. Kc5 Ka6 10. Kc6 Ka7 11. Rb6 Ka8 12. Kc7 Ka7 13. Rc6 Ka8 14. Ra6# 1-0
```

```
[Event "KRK method - DOES NOT MATE"]
[Site "krk_daniel, exhaustive audit"]
[Round "1"]
[White "MODIFIED quarter method (QSTALE=0) - NOT the shipped method"]
[Black "the defence that holds out longest"]
[Result "*"]
[Annotator "krk_daniel source:26f9c7a9a22c803e (verified) binary-sha256:fd88184605632e22 (observed, unverified)"]
[Opening "flags: --quarter --depth=7 --cut=7 | control flags: (none) | env: QSTALE=0"]
[Variant "From Position"]
[SetUp "1"]
[FEN "8/8/8/8/8/8/8/k1KR4 w - - 0 1"]

1. Rd2 { the audit calls this a failure in this configuration: the line stalemates } *
```

A third is conditional rather than universal and belongs with the rules that
use it: while the strip beyond the rook is one line wide, our king never steps
onto that line.  Neutralising it alone changes 56 moves.

On a tie anywhere in the list, **Daniel's tie-break**, ratified for this method on
2026-08-17: the square nearest the centre — Manhattan distance to the nearest of
d4, d5, e4, e5 — and on a further tie the move along the rank rather than along
the file.

**That is eight rules, two universal constraints and one conditional one.**

Checked by an independent reimplementation over all 175,168 decisions the method
makes: rook capturable after White's move **0**; king stepping onto the line the
black king is confined to **0**; cage creation with a cage already there, or
without one after, **0** and **0**; and the shrink acting without a real cage
before or after, or not strictly smaller, **0**, **0** and **0** — those last
three matter because the gate that enforced them is opt-in since 2026-08-17
(`QCAGE=strict`), and the rules behave without it.

One postcondition holds only for the **direct** setup branch: of the 154,024
setup decisions, the 81,384 one-move ones leave the rook beside our own king
every time, while all **72,640 file-then-rank-route decisions end with the rook not yet
protected** — which is the rule, since that move is only the first leg of an L
towards a protected square.  What is checked for those is the weaker
postcondition the method actually needs, and it holds in every one of them: the
intermediate square is never capturable.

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
every root — 81,384 + 72,640 + 8,712 + 5,964 + 3,744 + 1,512 + 664 + 472 + 76 = **175,168**,
one decision per position.  (`close in` *decides* 3,744; the 3,800 quoted elsewhere is its *consultation* count, a different quantity.)

Every game is generated by `tools/krk_pgn.py`, which binds each White move to
the quarter-board method's own action map; none of it is typed by hand.  The
`Annotator` names the controller's **source** id, which reproduces from this
commit on any machine, alongside the local binary hash, which does not.

### 2  setup: the protected square

Decides **81,384** of 175,168 roots:

```
[Event "KRK method - mate in 10 white moves"]
[Site "krk_daniel, exhaustive audit"]
[Round "17"]
[White "the quarter method"]
[Black "the defence that holds out longest"]
[Result "1-0"]
[Annotator "krk_daniel source:26f9c7a9a22c803e (verified) binary-sha256:fd88184605632e22 (observed, unverified)"]
[Opening "flags: --quarter --depth=7 --cut=7 | control flags: (none) | env: (none)"]
[Variant "From Position"]
[SetUp "1"]
[FEN "8/8/8/8/8/8/R7/2K1k3 w - - 0 1"]

1. Rd2 Kf1 2. Kc2 Ke1 3. Kd3 Kf1 4. Re2 Kg1 5. Ke3 Kf1 6. Kf3 Kg1 7. Rf2 Kh1 8. Kg3 Kg1 9. Rf3 Kh1 10. Rf1# 1-0
```

### 2f setup fallback: the file-then-rank route

Decides **72,640** of 175,168 roots:

```
[Event "KRK method - mate in 10 white moves"]
[Site "krk_daniel, exhaustive audit"]
[Round "18"]
[White "the quarter method"]
[Black "the defence that holds out longest"]
[Result "1-0"]
[Annotator "krk_daniel source:26f9c7a9a22c803e (verified) binary-sha256:fd88184605632e22 (observed, unverified)"]
[Opening "flags: --quarter --depth=7 --cut=7 | control flags: (none) | env: (none)"]
[Variant "From Position"]
[SetUp "1"]
[FEN "8/8/8/8/8/R7/8/2K1k3 w - - 0 1"]

1. Ra2 Kf1 2. Rd2 Ke1 3. Kc2 Kf1 4. Kd3 Ke1 5. Ke3 Kf1 6. Re2 Kg1 7. Rf2 Kh1 8. Kf3 Kg1 9. Kg3 Kh1 10. Rf1# 1-0
```

### 4  shrink

Decides **8,712** of 175,168 roots:

```
[Event "KRK method - mate in 10 white moves"]
[Site "krk_daniel, exhaustive audit"]
[Round "13"]
[White "the quarter method"]
[Black "the defence that holds out longest"]
[Result "1-0"]
[Annotator "krk_daniel source:26f9c7a9a22c803e (verified) binary-sha256:fd88184605632e22 (observed, unverified)"]
[Opening "flags: --quarter --depth=7 --cut=7 | control flags: (none) | env: (none)"]
[Variant "From Position"]
[SetUp "1"]
[FEN "8/8/8/8/8/8/2R5/2K1k3 w - - 0 1"]

1. Rd2 Kf1 2. Kc2 Ke1 3. Kd3 Kf1 4. Re2 Kg1 5. Ke3 Kf1 6. Kf3 Kg1 7. Rf2 Kh1 8. Kg3 Kg1 9. Rf3 Kh1 10. Rf1# 1-0
```

### 3  cage creation

Decides **5,964** of 175,168 roots:

```
[Event "KRK method - mate in 10 white moves"]
[Site "krk_daniel, exhaustive audit"]
[Round "10"]
[White "the quarter method"]
[Black "the defence that holds out longest"]
[Result "1-0"]
[Annotator "krk_daniel source:26f9c7a9a22c803e (verified) binary-sha256:fd88184605632e22 (observed, unverified)"]
[Opening "flags: --quarter --depth=7 --cut=7 | control flags: (none) | env: (none)"]
[Variant "From Position"]
[SetUp "1"]
[FEN "8/8/8/8/8/8/1R6/2K1k3 w - - 0 1"]

1. Rd2 Kf1 2. Kc2 Ke1 3. Kd3 Kf1 4. Re2 Kg1 5. Ke3 Kf1 6. Kf3 Kg1 7. Rf2 Kh1 8. Kg3 Kg1 9. Rf3 Kh1 10. Rf1# 1-0
```

### 7  close in

Decides **3,744** of 175,168 roots:

```
[Event "KRK method - mate in 10 white moves"]
[Site "krk_daniel, exhaustive audit"]
[Round "19"]
[White "the quarter method"]
[Black "the defence that holds out longest"]
[Result "1-0"]
[Annotator "krk_daniel source:26f9c7a9a22c803e (verified) binary-sha256:fd88184605632e22 (observed, unverified)"]
[Opening "flags: --quarter --depth=7 --cut=7 | control flags: (none) | env: (none)"]
[Variant "From Position"]
[SetUp "1"]
[FEN "8/8/8/8/8/k7/2RK4/8 w - - 0 1"]

1. Kc3 Ka4 2. Rb2 Ka5 3. Rb4 Ka6 4. Kc4 Ka5 5. Kc5 Ka6 6. Rb5 Ka7 7. Rb6 Ka8 8. Kc6 Ka7 9. Kc7 Ka8 10. Ra6# 1-0
```

### 1  check: the rook mates on the black king's edge line

Decides **1,512** of 175,168 roots:

```
[Event "KRK method - mate in 1 white moves"]
[Site "krk_daniel, exhaustive audit"]
[Round "7"]
[White "the quarter method"]
[Black "the defence that holds out longest"]
[Result "1-0"]
[Annotator "krk_daniel source:26f9c7a9a22c803e (verified) binary-sha256:fd88184605632e22 (observed, unverified)"]
[Opening "flags: --quarter --depth=7 --cut=7 | control flags: (none) | env: (none)"]
[Variant "From Position"]
[SetUp "1"]
[FEN "8/8/8/8/8/1R6/8/k1K5 w - - 0 1"]

1. Ra3# 1-0
```

### 6  rook one line from an edge, black king beyond it: come orthogonal

Decides **664** of 175,168 roots:

```
[Event "KRK method - mate in 10 white moves"]
[Site "krk_daniel, exhaustive audit"]
[Round "12"]
[White "the quarter method"]
[Black "the defence that holds out longest"]
[Result "1-0"]
[Annotator "krk_daniel source:26f9c7a9a22c803e (verified) binary-sha256:fd88184605632e22 (observed, unverified)"]
[Opening "flags: --quarter --depth=7 --cut=7 | control flags: (none) | env: (none)"]
[Variant "From Position"]
[SetUp "1"]
[FEN "8/8/8/8/8/8/2R5/1K2k3 w - - 0 1"]

1. Kb2 Kd1 2. Kc3 Ke1 3. Rd2 Kf1 4. Kd3 Ke1 5. Ke3 Kf1 6. Re2 Kg1 7. Rf2 Kh1 8. Kf3 Kg1 9. Kg3 Kh1 10. Rf1# 1-0
```

### 2s same line: rook steps off it

Decides **472** of 175,168 roots:

```
[Event "KRK method - mate in 10 white moves"]
[Site "krk_daniel, exhaustive audit"]
[Round "15"]
[White "the quarter method"]
[Black "the defence that holds out longest"]
[Result "1-0"]
[Annotator "krk_daniel source:26f9c7a9a22c803e (verified) binary-sha256:fd88184605632e22 (observed, unverified)"]
[Opening "flags: --quarter --depth=7 --cut=7 | control flags: (none) | env: (none)"]
[Variant "From Position"]
[SetUp "1"]
[FEN "8/8/8/8/8/8/8/1RK1k3 w - - 0 1"]

1. Rb2 Kf1 2. Rd2 Ke1 3. Kc2 Kf1 4. Kd3 Ke1 5. Ke3 Kf1 6. Re2 Kg1 7. Rf2 Kh1 8. Kf3 Kg1 9. Kg3 Kh1 10. Rf1# 1-0
```

### 9  waiting move

Decides **76** of 175,168 roots:

```
[Event "KRK method - mate in 14 white moves"]
[Site "krk_daniel, exhaustive audit"]
[Round "11"]
[White "the quarter method"]
[Black "the defence that holds out longest"]
[Result "1-0"]
[Annotator "krk_daniel source:26f9c7a9a22c803e (verified) binary-sha256:fd88184605632e22 (observed, unverified)"]
[Opening "flags: --quarter --depth=7 --cut=7 | control flags: (none) | env: (none)"]
[Variant "From Position"]
[SetUp "1"]
[FEN "8/8/8/8/8/8/1R6/k1K5 w - - 0 1"]

1. Rb3 Ka2 2. Rb1 Ka3 3. Rb2 Ka4 4. Kc2 Ka3 5. Kc3 Ka4 6. Rb3 Ka5 7. Rb4 Ka6 8. Kc4 Ka5 9. Kc5 Ka6 10. Rb5 Ka7 11. Rb6 Ka8 12. Kc6 Ka7 13. Kc7 Ka8 14. Ra6# 1-0
```

## Which rule decides, and how often

This is the **final attribution**, from `qrule`: which rule actually produced
the move.  It sums to exactly 175,168 — one decision per position, none left
over, none counted twice.

The `full` report counts something different and says so: how often each rule
was **consulted**, which is larger, because a rule can be consulted and then
fall through.  Close-in is consulted 3,800 times and decides 3,744; the
consultation rows sum to 175,224.  Where the two disagree, `qrule` is the
authority.

| rule | positions it decides |
| --- | ---: |
| setup: the protected square | 81,384 |
| setup fallback: the file-then-rank route | 72,640 |
| shrink | 8,712 |
| cage creation | 5,964 |
| close in | 3,744 |
| the check, rule 1 | 1,512 |
| the rook one line from an edge, the black king beyond it | 664 |
| same line | 472 |
| waiting move | 76 |

**The setup is 88% of the method**: in 154,024 of 175,168 positions White's move
is the rook walking home, and in 72,640 of those it cannot even get there in one
move.

    .venv/bin/python tools/krk_fens.py > fens.txt
    ./target/release/krk_daniel --quarter qrule < fens.txt

names the deciding rule for any position, one FEN per line.

## What each rule is worth

**One control at a time, not one rule at a time.**  Setup, shrink and close-in
have no true off switch — `QSETUPCAGE` swaps setup implementations, the shrink
controls alter its gate or its measure, and `QORD` changes the closing order —
so no single-removal or pair-removal claim can be made for those three.  `diff`
counts how many of the 175,168 moves change against the shipped configuration.

| control | switch | diff | conversion | mean | worst |
| --- | --- | ---: | ---: | ---: | ---: |
| **none — as shipped** | | 0 | **100.0000%** | **21.185** | **32** |
| the check, rule 1 | `QCHECK=0` | 1,512 | **0.0000%** | — | — |
| the waiting move | `QWAIT=0` | 76 | 3.8180% | — | — |
| rook safety → "never attacked at all" | `QSAFE=untouched` | 12,032 | 1.1372% | — | — |
| cage creation | `QCREATE=0` | 376 | 98.1435% | 21.256 | 32 |
| cage creation, with the documented shrink precondition enforced | `QCREATE=0 QCAGE=strict` | 5,956 | **7.3529%** | — | — |
| the confinement rule | `QCONFINE=0 QOFFLINE=0` | 92 | 100.0000% | 21.195 | 32 |
| setup: nearest square, not smallest cage | `QSETUPCAGE=0` | 46,716 | 99.9863% | 22.259 | 32 |
| setup measured by the loose box | `QSETUPCAGE=loose` | 4,024 | 100.0000% | 21.253 | 32 |
| Daniel's waiting gate, a size threshold instead | `QGATE=size` | 48 | 100.0000% | 21.193 | 32 |
| the tie-break | `QCENTRETB=0 QRANK=0` | 160 | 100.0000% | 21.198 | 32 |
| setup: nearer the rook, not the centre | `QCENTRE=0` | 1,056 | 100.0000% | 21.197 | 32 |
| the waiting move's cage tie-break | `QWTIE=box` | 20 | 100.0000% | 21.185 | 32 |
| the same-line rule | `QSAMELINE=0` | **0** | 100.0000% | 21.185 | 32 |

**The cage-creation row understates it, and the row beneath says by how much.**
The shrink's "with a cage" precondition is not enforced by default, so turning
cage creation off lets the loose shrink take the no-cage positions over: the
ablation then measures "cage creation, or the shrink doing its job".  Enforce
the precondition while ablating and it is **7.3529%**.  Cage creation is
load-bearing outright; 98.14% is one rule silently covering for another.

**Three controls cost conversion outright** — `QCHECK=0`, `QWAIT=0` and
`QSAFE=untouched`.  These three are genuine deletions of a rule with nothing
beneath it, so here the causal reading is fair: without the check the method
mates from **no position at all**, because every game ends by delivering it and
nothing else in the list will.

**Rule 1 was a mate-in-one search until 2026-09-28**, when Daniel ruled that the
method must not depend on one: it plays only the two mates its own geometry gives,
the kings in opposition or the black king cornered with our king a knight's move
away.  Stated as a rule it plays the **same move in all 175,168 positions**, so
every figure in this document that does not name the rule is unaffected.
`QMATE1=1` restores the old search, which is what the figures dated before that
day were measured on.

**Two more leave a residue.**  `QCREATE=0` fails 3,252, an understatement for
the reason given above: with the documented shrink precondition enforced,
`QCREATE=0 QCAGE=strict` carries 162,288.  `QSETUPCAGE=0` leaves 24 roots
unconverted — but it is a **substitution**, swapping Daniel's smallest-cage
setup for the older nearest-square one, so the honest statement is *"the older
setup implementation fails 24 roots the shipped one converts"*, not *"the
smallest-cage choice carries 24 roots"*.  An earlier draft made the second
claim; it is withdrawn.

**Seven controls are universal but slower**, by 0.008 to 0.068 moves per game:
`QGATE=size` (+0.008), `QCONFINE=0 QOFFLINE=0` (+0.010), `QCENTRE=0` (+0.012),
the tie-break `QCENTRETB=0 QRANK=0` (+0.013), `QCREATETIE=0` (+0.030),
`QSHRINKTIE=0` (+0.050) and `QSETUPCAGE=loose` (+0.068).
Two more are universal and cost nothing at all: `QWTIE=box` and `QSAMELINE=0`,
both at 21.185.  *(An earlier draft said "four, between 0.008 and 1.075".  The
count was wrong and the 1.075 endpoint belonged to `QSETUPCAGE=0`, which leaves
24 roots unconverted and so is not a length-only row at all.)*

**And one changes nothing but still cannot go** — see the next section.

## The same-line rule now carries a meaning, not a move

`QSAMELINE=0` changes 0 of 175,168 moves, which by the standing instruction
would mean dropping it.  It must not be dropped — the one place where "changes
no moves" and "has no effect" come apart.

With the rule off, its 472 positions are decided by **the shrink** instead — the
same move, from a different rule.  And in every one of those 472 there is **no
cage before the move and none after**:

    with Daniel's same-line rule    shrink fires 8712, without a cage:   0
    without it                 shrink fires 9184, without a cage: 472

That is exactly what Daniel rejected — *"we don't have a cage, so we cannot shrink
the cage ... and it doesn't establish a cage as we define the cage"* — in the
position Daniel rejected it in, `8/8/8/8/8/8/8/RK1k4 w - - 0 1`.  Since the shrink's cage
gate was dropped, the same-line rule is the only thing keeping the shrink
honest.

There is an alternative, if Daniel prefers the shorter list: restore the gate and
drop the same-line rule.  That is also complete and also honest —
`QCAGE=strict QSAMELINE=0`, 100.0000%, shrink never without a cage — but it
costs 0.047 moves per game (21.232) and it puts back a condition Daniel has just
removed.  Not adopted; Daniel's call.

## Every choice is unique

A rule whose stated keys leave two moves equal is not a rule a person can
execute: the answer would come from the order the program happens to generate
moves in.  Every choice point is instrumented and the ties counted.  Three rules
tie without Daniel's tie-break:

    cage creation      5,964 choices, 220 of them tied
    close in           3,800 choices, 320 of them tied
    waiting move          76 choices,   4 of them tied

Daniel ratified the tie-break for this method on 2026-08-17 — *"for the tiebreak, I
agree to play as such"*: nearest the centre, then the move along the rank.

| tie-break | choices left tied | mean |
| --- | ---: | ---: |
| none — iteration order decides | 544 | 21.198 |
| the move along the rank only (`QCENTRETB=0`) | 0 | 21.199 |
| nearest the centre only (`QRANK=0`) | 408 | 21.185 |
| **nearest the centre, then along the rank** | **0** | **21.185** |

The centre key earns the moves; the rank key makes the choice total and costs
nothing.  The pattern is the one the half-board audit found — every surviving
tie is one square along the rook's rank against one along its file, mirror
images across the diagonal, so only a rule distinguishing rank from file can
break them.

## The two rules whose wording is Daniel's verbatim

Both replaced audit-written rules, and both are stated in Daniel's words rather than
paraphrased, because the paraphrases were wrong twice.

**The confined position** — *"if the opponent king is confined to a rank or to a
file, now our king must come basically orthogonal to this rank or file ... if
the opponent king is on the first rank, our rook on the second rank, our king
must go to the third rank ... then it's a new situation."*

**Re-measured 2026-08-24; the earlier figure is retracted.**  This paragraph
said the rule carries 352 positions and that without it the method converts
99.7991%.  That held until the waiting selector was repaired on the same day —
the repair rescues all 352, so removing the confinement rule now leaves
**100.0000%, mean 21.195**, and the rule is worth **length only**, 0.010 moves
per game.  Restoring the historical selector (`QWAITSEL=all`) reproduces the old
99.7991% exactly.  A policy change invalidates every ablation measured before
it, and these were not rerun until Codex review 7 insisted.

What the rule keys off is also not what its name says.  It reads the rectangle
the rook's lines cut out, not an effective wall, so of its 664 decisions
**536** start with a real cage, **120** have that wall blocked by our own king —
the black king has a legal reply off the "confined" line in every one of those,
280 replies in total — and **8** have our king inside the would-be cage.  In all
120 blocked roots the king move it plays unblocks the wall and *creates* a cage:
a cage-creation-by-king branch that the rule list did not describe.

**The waiting move** — *"this is a simple mate in two, waiting move with the
rook.  We say, as less squares as possible, so one move back, and then next move
is mate."*  The gate is that question and not a size threshold: is there a safe
rook move after which every black reply allows mate next move?  A threshold
instead costs 0.008 moves per game (`QGATE=size`).

## Rules dropped, and what restores them

Nine rules are gone, but **not all for the same reason, and the earlier claim
that all nine changed 0 moves was wrong.**  Seven changed nothing at removal;
the strict guard changed **600** moves and went because it *cost* 0.014 moves
per game, and the corner finish changed 0 at the time but is incompatible with
the relaxed guard that followed it.

**A restore flag does not stay free either.**  Measured today, six of the nine
change moves: `QOPP=1` 48, `QBOX=1` 720, `QSETUPCAGE=0` 46,716, `QNEARER=1` 8
(and it fails 72 positions), `QCORNER=1` 44 (and it breaks the method, 4.5237%),
`QGUARD=strict` 600.  Only `QCHECKRULE=1`, `QWTIE=check` and `QCAGE=strict`
still change nothing.  `QSETUPCAGE=0` is not an isolated restoration: it
disables the shipped setup *and* enables the historical one-move branch.  The
flags are listed so the measurement can be repeated, not as a claim that the
rule behind each is free.

| dropped | whose | why it was free | restore |
| --- | --- | --- | --- |
| the opposition rule | Daniel's | decided 0 positions | `QOPP=1` |
| "a check is not a shrink" | Daniel's | a check puts the black king on the rook's line, where no cage exists, so the cage gate rejects it anyway | `QCHECKRULE=1` |
| "the quiet move over the check" | Daniel's | 0 moves | `QWTIE=check` |
| the box discounting a blocked cut | Daniel's | the cage definition carries its own blocking check | `QBOX=1` |
| the setup's one-move branch | Daniel's | fires 0 times; Daniel's smallest-cage setup subsumes it | `QSETUPCAGE=0` |
| "never increase the distance" | audit's | implied by "closest first" | `QNEARER=1` |
| the corner finish | Daniel's | Daniel's confinement rule plays the identical move in all 184 positions | `QCORNER=1` |
| "a king move never leaves the rook unguarded" | Daniel's | stopped carrying anything, started costing 0.014 moves per game | `QGUARD=strict` |
| the shrink's cage gate | Daniel's | 0 moves; cage creation and the same-line rule reach those positions first | `QCAGE=strict` |

**Three of those restore flags are no longer free.**  `QOPP=1`, `QBOX=1` and
`QNEARER=1` changed nothing when the rules went; today they change 48, 720 and 8
moves, and `QNEARER=1` fails 72 positions.  A rule dropped as free does not stay
free, and no drop was re-checked against the final configuration — pairs were
never tested here, only singles.

**`QCORNER=1` no longer restores a working method**: it breaks it, to 4.5237%.
The corner finish and the relaxed guard are incompatible — with the king free to
leave the rook, it chases the corner square and abandons it.  The flag is kept
to reproduce the measurement, not to play.

## What relaxing the escort costs

Two readings of "the rook is escorted", both measured over all 175,168
positions.

**Our king leaving the rook** is free, and is why the guard was dropped:

| | conversion | mean |
| --- | ---: | ---: |
| the king never leaves it (`QGUARD=strict`) | 100.0000% | 21.199 |
| **the rook may simply never be taken (shipped)** | **100.0000%** | **21.185** |
| the same by distance, k=3 … k=6 (`QESCORT=k`) | 100.0000% | 21.185 … 21.196 |

**The rook advancing beyond its king's support** is not free and never becomes
free:

| `QADVANCE=k` | conversion | loops |
| ---: | ---: | ---: |
| never (shipped) | **100.0000%** | 0 |
| 6 | 66.7565% | 58,232 |
| 5 | 37.4361% | 109,592 |
| 3 | 7.7229% | 161,640 |

The mechanism, from `qrule` on the two positions of the cycle: the shrink pushes
the rook forward off the king's side, and the setup rule, seeing an unprotected
rook, hauls it straight back — the line is below.  Relaxing both together, so it
is not hauled back while it holds a cage, is worse again: 63.89% at best, loops
throughout.

So the invariant is not "the escort" but: **the rook may never be capturable.**
That is the part that holds over all 175,168 outputs.  The second half of the
older formulation — "and may not advance beyond its own king's support" — is
*not* a global postcondition: 74,816 outputs leave the rook away from our king.
It is the **cage-and-shrink advance predicate** specifically, and it should be
read as scoped to those rules.  Where our king stands is otherwise a matter of
moves, not soundness.

## The setup tax is refundable — an open question for Daniel

`QSETUP=n` skips the setup when the unprotected rook already holds the black
king in a cage of n squares or fewer and is safe there:

| QSETUP | conversion | mean | worst |
| ---: | ---: | ---: | ---: |
| 0 (shipped) | 100.0000% | 21.185 | **32** |
| 8 | 100.0000% | 20.926 | 32 |
| 16 | 100.0000% | 20.302 | 32 |
| 32 | 100.0000% | 19.680 | 32 |
| **40** | **100.0000%** | **19.634** | **32** |
| 48 | 100.0000% | 19.633 | 34 |
| 64 (any cage at all) | 100.0000% | 19.636 | 37 |

**1.55 moves per game, at 100% and the same worst case.**  The human statement
is Daniel's own objection from 2026-08-15 turned into a rule: *if the rook already
holds the black king in a cage and is safe there, do not retreat it — bring the king
instead.*  Taking any cage at all costs five moves of worst case (37); capping
the cage at forty squares keeps the worst case at 32.  400 games replayed clean
at `QSETUP=40`.

It is Daniel's setup rule that this changes, so it is not adopted.  On the position
this document has cited since 2026-08-15 as the worst instance of the tax, it is
the difference between 23 moves and 14:

    [Event "KRK method - mate in 23 white moves"]
    [Site "krk_daniel, exhaustive audit"]
    [Round "21"]
    [White "the quarter method"]
    [Black "the defence that holds out longest"]
    [Result "1-0"]
    [Annotator "krk_daniel source:26f9c7a9a22c803e (verified) binary-sha256:fd88184605632e22 (observed, unverified)"]
    [Opening "flags: --quarter --depth=7 --cut=7 | control flags: (none) | env: (none)"]
    [Variant "From Position"]
    [SetUp "1"]
    [FEN "8/8/8/8/K7/8/3R4/k7 w - - 0 1"]

    1. Rd5 Kb2 2. Rb5+ Kc3 3. Rb4 Kd3 4. Kb3 Kd2 5. Rc4 Kd3 6. Kb4 Ke3 7. Kc3 Ke2 8. Rd4 Ke3 9. Kc4 Kf3 10. Kd3 Kf2 11. Re4 Kf3 12. Kd4 Kg3 13. Ke3 Kg2 14. Rf4 Kg3 15. Ke4 Kg2 16. Rf3 Kg1 17. Kf4 Kg2 18. Kg4 Kh1 19. Rg3 Kh2 20. Kf3 Kh1 21. Kf2 Kh2 22. Rf3 Kh1 23. Rh3# 1-0

    [Event "KRK method - mate in 24 white moves"]
    [Site "krk_daniel, exhaustive audit"]
    [Round "1"]
    [White "MODIFIED quarter method (QSETUP=40) - NOT the shipped method"]
    [Black "the defence that holds out longest"]
    [Result "1-0"]
    [Annotator "krk_daniel source:26f9c7a9a22c803e (verified) binary-sha256:fd88184605632e22 (observed, unverified)"]
    [Opening "flags: --quarter --depth=7 --cut=7 | control flags: (none) | env: QSETUP=40"]
    [Variant "From Position"]
    [SetUp "1"]
    [FEN "8/8/8/8/K7/8/3R4/k7 w - - 0 1"]

    1. Rc2 Kb1 2. Rc5 Kb2 3. Rb5+ Kc3 4. Rb4 Kd3 5. Kb3 Kd2 6. Rc4 Kd3 7. Kb4 Ke3 8. Kc3 Ke2 9. Rd4 Ke3 10. Kc4 Kf3 11. Kd3 Kf2 12. Re4 Kf3 13. Kd4 Kg3 14. Ke3 Kg2 15. Rf4 Kg3 16. Ke4 Kg2 17. Rf3 Kg1 18. Kf4 Kg2 19. Kg4 Kh1 20. Rg3 Kh2 21. Kf3 Kh1 22. Kf2 Kh2 23. Rf3 Kh1 24. Rh3# 1-0

The rook on d2 already shuts the black king on the first rank.  The shipped method hauls it
home first; keeping the cage, the king walks to the rook instead and the mate
comes nine moves sooner.

## What the rook still may not do — the line that shows it

The `QADVANCE` table above is a set of numbers; this is what they look like.
With the rook allowed to advance beyond its king's support, the shrink pushes it
forward and the setup rule hauls it straight back, for ever:

    [Event "KRK method - DOES NOT MATE"]
    [Site "krk_daniel, exhaustive audit"]
    [Round "1"]
    [White "MODIFIED quarter method (QADVANCE=6) - NOT the shipped method"]
    [Black "the defence that holds out longest"]
    [Result "*"]
    [Annotator "krk_daniel source:26f9c7a9a22c803e (verified) binary-sha256:fd88184605632e22 (observed, unverified)"]
    [Opening "flags: --quarter --depth=7 --cut=7 | control flags: (none) | env: QADVANCE=6"]
    [Variant "From Position"]
    [SetUp "1"]
    [FEN "8/8/8/8/8/8/7k/KR6 w - - 0 1"]

    1. Rb3 Kg2 2. Rb1 Kh2 3. Rb3 Kg2 4. Rb1 Kh2 5. Rb3 Kg2 6. Rb1 Kh2 7. Rb3 Kg2 8. Rb1 Kh2 9. Rb3 Kg2 10. Rb1 Kh2 11. Rb3 Kg2 12. Rb1 Kh2 13. Rb3 Kg2 14. Rb1 Kh2 15. Rb3 Kg2 16. Rb1 Kh2 17. Rb3 Kg2 18. Rb1 Kh2 19. Rb3 Kg2 20. Rb1 Kh2 21. Rb3 Kg2 22. Rb1 Kh2 23. Rb3 Kg2 24. Rb1 Kh2 25. Rb3 Kg2 26. Rb1 Kh2 27. Rb3 Kg2 28. Rb1 Kh2 29. Rb3 Kg2 30. Rb1 Kh2 31. Rb3 Kg2 32. Rb1 Kh2 33. Rb3 Kg2 34. Rb1 Kh2 35. Rb3 Kg2 36. Rb1 Kh2 37. Rb3 Kg2 38. Rb1 Kh2 39. Rb3 Kg2 40. Rb1 Kh2 41. Rb3 Kg2 42. Rb1 Kh2 43. Rb3 Kg2 44. Rb1 Kh2 45. Rb3 Kg2 46. Rb1 Kh2 47. Rb3 Kg2 48. Rb1 Kh2 49. Rb3 Kg2 50. Rb1 Kh2 51. Rb3 Kg2 52. Rb1 Kh2 53. Rb3 Kg2 54. Rb1 Kh2 55. Rb3 Kg2 56. Rb1 Kh2 57. Rb3 Kg2 58. Rb1 Kh2 59. Rb3 Kg2 60. Rb1 Kh2 61. Rb3 Kg2 62. Rb1 Kh2 63. Rb3 Kg2 64. Rb1 Kh2 65. Rb3 Kg2 66. Rb1 Kh2 67. Rb3 Kg2 68. Rb1 Kh2 69. Rb3 Kg2 70. Rb1 Kh2 71. Rb3 Kg2 72. Rb1 Kh2 73. Rb3 Kg2 74. Rb1 Kh2 75. Rb3 Kg2 76. Rb1 Kh2 77. Rb3 Kg2 78. Rb1 Kh2 79. Rb3 Kg2 80. Rb1 Kh2 81. Rb3 Kg2 82. Rb1 Kh2 83. Rb3 Kg2 84. Rb1 Kh2 85. Rb3 Kg2 86. Rb1 Kh2 87. Rb3 Kg2 88. Rb1 Kh2 89. Rb3 Kg2 90. Rb1 Kh2 91. Rb3 Kg2 92. Rb1 Kh2 93. Rb3 Kg2 94. Rb1 Kh2 95. Rb3 Kg2 96. Rb1 Kh2 97. Rb3 Kg2 98. Rb1 Kh2 99. Rb3 Kg2 100. Rb1 Kh2 101. Rb3 Kg2 102. Rb1 Kh2 103. Rb3 Kg2 104. Rb1 Kh2 105. Rb3 Kg2 106. Rb1 Kh2 107. Rb3 Kg2 108. Rb1 Kh2 109. Rb3 Kg2 110. Rb1 Kh2 111. Rb3 Kg2 112. Rb1 Kh2 113. Rb3 Kg2 114. Rb1 Kh2 115. Rb3 Kg2 116. Rb1 Kh2 117. Rb3 Kg2 118. Rb1 Kh2 119. Rb3 Kg2 120. Rb1 Kh2 121. Rb3 Kg2 122. Rb1 Kh2 123. Rb3 Kg2 124. Rb1 Kh2 125. Rb3 Kg2 126. Rb1 Kh2 127. Rb3 Kg2 128. Rb1 Kh2 129. Rb3 Kg2 130. Rb1 Kh2 131. Rb3 Kg2 132. Rb1 Kh2 133. Rb3 Kg2 134. Rb1 Kh2 135. Rb3 Kg2 136. Rb1 Kh2 137. Rb3 Kg2 138. Rb1 Kh2 139. Rb3 Kg2 140. Rb1 Kh2 141. Rb3 Kg2 142. Rb1 Kh2 143. Rb3 Kg2 144. Rb1 Kh2 145. Rb3 Kg2 146. Rb1 Kh2 147. Rb3 Kg2 148. Rb1 Kh2 149. Rb3 Kg2 150. Rb1 Kh2 151. Rb3 Kg2 152. Rb1 Kh2 153. Rb3 Kg2 154. Rb1 Kh2 155. Rb3 Kg2 156. Rb1 Kh2 157. Rb3 Kg2 158. Rb1 Kh2 159. Rb3 Kg2 160. Rb1 Kh2 161. Rb3 Kg2 162. Rb1 Kh2 163. Rb3 Kg2 164. Rb1 Kh2 165. Rb3 Kg2 166. Rb1 Kh2 167. Rb3 Kg2 168. Rb1 Kh2 169. Rb3 Kg2 170. Rb1 Kh2 171. Rb3 Kg2 172. Rb1 Kh2 173. Rb3 Kg2 174. Rb1 Kh2 175. Rb3 Kg2 176. Rb1 Kh2 177. Rb3 Kg2 178. Rb1 Kh2 179. Rb3 Kg2 180. Rb1 Kh2 181. Rb3 Kg2 182. Rb1 Kh2 183. Rb3 Kg2 184. Rb1 Kh2 185. Rb3 Kg2 186. Rb1 Kh2 187. Rb3 Kg2 188. Rb1 Kh2 189. Rb3 Kg2 190. Rb1 Kh2 191. Rb3 Kg2 192. Rb1 Kh2 193. Rb3 Kg2 194. Rb1 Kh2 195. Rb3 Kg2 196. Rb1 Kh2 197. Rb3 Kg2 198. Rb1 Kh2 199. Rb3 Kg2 200. Rb1 Kh2 { the audit finds no mate from here in this configuration: the line repeats } *

So the invariant that carries the method is narrower than "the escort", and can
now be stated exactly: **the rook may never be capturable** — globally, in every
one of the 175,168 outputs — **and within the cage and shrink rules it may not
advance beyond its own king's support.**  The second clause is scoped to those
rules and is not a property of the action map as a whole, which leaves the rook
away from our king 74,816 times.  Where our own king stands is otherwise a
matter of moves, not of soundness.

## The file-then-rank route decides 41% of the method

`qrule` says the setup fallback — the rook cannot reach a square our king
protects in one move, so it plays the first leg of an L — decides **72,640 of
the 175,168 positions**.  **The route and both orderings are Daniel's from the
original dictation** — the centre-file target first with the side squares as the
fallback, and the vertical leg of the L before the horizontal.  Commits
`977683cc` and `9b6b2734` record both.  What is *claimed, not established* is one key inside
the fallback: which of the two side squares to prefer, which the code decides by
distance from the rook.  No record ORDERS the two side squares; `d675fb5` does
record this project claiming the key for the audit, which is a claim and not a
settlement.  `QLSIDE=rev` prices it at
980 outputs.

What is also Daniel's is that the intermediate square is never chosen by what it
*does*: the orderings are positional, not evaluative.

*(This section has said all three things: first that the whole route was
Daniel's rule without qualification, then that both orderings were the audit's.
The second was the error behind the retracted 42.11% figure.)*

**Are Daniel's three target squares enough?**  Yes, proved: aiming the L at any of
the up-to-eight squares beside our king, Daniel's three still first
(`QLTARGETS=all`), changes **0 of 175,168 moves**.

**Is the shipped ordering the best?**  No, but the change is enormous for the gain:

| how the intermediate square is chosen | moves changed | conversion | mean | saving |
| --- | ---: | ---: | ---: | ---: |
| **the shipped ordering** | — | **100.0000%** | **21.185** | — |
| the intermediate square cages the black king smallest (`QLROUTE=via`) | 45,596 | 100.0000% | 21.010 | 0.175 |
| …and aiming at any square beside our king (`QLROUTE=via QLTARGETS=all`) | 46,516 | 100.0000% | **20.949** | 0.236 |

The 0.236 belongs to the **combined** controller on the last row; `QLROUTE=via`
on its own is worth 0.175, and an earlier draft attached 0.236 to it.

Note also what `QLROUTE=via` does **not** do: it prepends a cage score and keeps
**Daniel's two orderings** as the final tie-breaks.  Under it, reversing the
target order still changes **2,212** outputs and taking the horizontal leg first
**1,128**, overlap 520, union **2,820**.  So it is not an alternative to them —
it is a rule in front of them, and they still decide what it leaves equal.  (The
unsettled key inside the route is the side-to-side ordering, `QLSIDE`,
`claimed, not established`; this paragraph used to call all of it "the two audit
keys".)

## Against the half-board method, as both now stand

    quarter     100.0000%   mean 21.185   worst 32
    half-board  100.0000%   mean 16.374   worst 33

    quarter faster in     34,228 positions
    half-board faster    132,104
    equal                  8,836

The quarter-board method keeps the better **worst case** — 32 against 33 — and loses
the average by 4.8 moves.  Where the moves go, both methods walked from every
position against the defence that holds out longest, tallied by how many squares
the black king could still reach, a measure that mentions neither cages nor
fences:

| squares the black king can still reach | quarter | half-board | difference |
| ---: | ---: | ---: | ---: |
| 1–2 | **3.93** | 0.03 | **+3.90** |
| 3–4 | **3.04** | 0.24 | **+2.80** |
| 5–8 | 4.47 | 8.35 | −3.88 |
| 9–16 | 4.45 | 4.24 | +0.21 |
| 17–32 | 4.66 | 3.04 | +1.62 |
| 33+ | 0.63 | 0.49 | +0.14 |
| **total** | **21.185** | **16.374** | **+4.811** |

The endgame grind — 6.97 moves per game once the black king is down to four
squares, against the half-board method's 0.27 — is still the whole story, and it
is the price of shrinking a cage square by square with an escorted rook.

## Daniel's cage definition against the loose box measure — settled

The open item of 2026-08-16 was that the method used the loose `box_area_k` in
places where Daniel's definition of a cage belonged.  Each was made switchable and
measured over all 175,168 moves; all of them change **0 moves**, and the reason
is not luck:

**Wherever a cage exists by Daniel's definition, the two measures return the same
number.**  Checked by an independent reimplementation over the legal
White-to-move population: 103,880 of those positions have a cage, and in **0**
of them do the two disagree.  (Widening the population does not change the
answer: 106,624 cages over all distinct-piece placements, 109,760 over every raw
three-square triple, zero disagreements in both.)  They differ only where there is no cage, and the rules that reach
those positions — cage creation, the same-line rule — get there first.

*(The check rule's explanation no longer leans on the cage gate, which is
opt-in and off as shipped: a checking move can never be a shrink because a check
puts the black king on the rook's line, where no cage exists by the definition —
gate or no gate.)*

One of the three switches can still be shown to be live: with the blocked-cut
measure restored so the two can disagree, `QBOX=1 QSHRINK=cage` changes **720**
moves against `QBOX=1`.  The other two — `QFORCEM=cage` and `QWTIE=cage` —
change 0 moves in every configuration tried, including with `QBOX=1`,
`QGATE=size`, `QCAGE=strict`, `QCREATE=0` and `QSAMELINE=0`.

*(This paragraph previously claimed 8 and 28 for those two.  Those figures were
measured on an earlier configuration and no command reproduces them on this
build; they are retracted rather than carried forward.)*

## Flag audit

Every switch that reaches the quarter-board method, diffed over all 175,168 moves.
This is the check that caught `entry4` on the half-board, where a flag did not
control the rule it named.

*(This list is maintained by hand and had gone stale: it was missing every
switch added since review 8 — including the largest deltas in the document and
the controls the provenance audit rests on.  Re-measured on this build.
Codex review 10, P2-23.)*

Live: `QCHECK=0` 1,512 · `QWAIT=0` 76 · `QCREATE=0` 376 · `QCONFINE=0` 92 ·
`QCONFINE=off` 92 · `QCONFINE=cageonly` **88** · `QSAFE=untouched` 12,032 ·
`QSETUPCAGE=0` 46,716 · `QSETUPCAGE=loose` 4,024 · `QCENTRE=0` 1,056 ·
`QGATE=size` 48 · `QGUARD=strict` 600 · `QCORNER=1` 44 · `QWTIE=box` 20 ·
`QCENTRETB=0` 68 · `QRANK=0` 92 · `QLROUTE=via` 45,596 · `QLTORD=rev` **72,076** ·
`QLLEG=horiz` **47,288** · `QLSIDE=rev` **980** · `QSTALE=0` **56** ·
`QCREATETIE=0` **928** · `QSHRINKTIE=0` **1,000** ·
`QWAITSEL=strict` **12** · `QWAITSEL=all` **8** · `QORD=danielonly` **324** ·
`QORD=danielraw` **924** · `QESCORT=6` 432 · `QADVANCE=6` 1,720 · `QOPP=1` 48 ·
`QBOX=1` 720 · `QNEARER=1` 8 · `QSETUP=8` and up.

Zero moves and worth naming as such: `QSETUPNEAR=0` (see the setup rule).
`QQ6GATE` is listed only to be excluded — it restores the half-board `q6` gate's
older behaviour and **does not reach the quarter-board method at all**, so it does not
belong in a quarter inventory any more than `QWCTRL` did.

**`QOFFLINE` reaches the method without changing an action**, which is why an
action-map-only audit misses it.  Under `QCONFINE=0`, toggling `QOFFLINE`
changes **0 actions** and both variants stay universal at mean 21.195 / worst
32 — but the confinement diagnostic row goes from **176 consultations to absent**
and close-in rises from **4,288 to 4,464**.  Execution reachability and action
equality are different questions, and the flag audit measures only the second.

Two more that DO reach the quarter path and were missing: **`QOFFLINE`**, which
participates once the confinement branch is disabled, and **`QFORCE`**, which
moves the forced-gate threshold.  `QFORCE` is the sharper omission, because its
root-action delta hides its effect: against the `QGATE=size` variant (universal,
mean 21.193, worst 32) `QFORCE=0` changes only **8** actions but leaves 6,756
valued roots and 168,412 loops, and `QFORCE=3` changes a disjoint **8** and
leaves 28,752 valued roots and 146,416 loops.  A small action delta is not a
small effect.

*(`QWCTRL=raw` was listed here and does not belong: the quarter path returns
before that controller, and quarter baseline and `QWCTRL=raw` action maps are
identical.  A whole-file grep cannot establish method reachability, which is how
a half-board switch got into a list headed "every switch that reaches the
quarter-board method".  Codex review 14, P2-8.)*

The grep below lists the switches the code *reads*; it does not establish which
method reaches them, so it is a starting point and not the inventory:

    grep -oE 'env::var\("Q[A-Z0-9_]*"\)' src/bin/krk_daniel.rs | grep -oE 'Q[A-Z0-9_]*' | sort -u

Zero moves, each for a reason that can be stated in one sentence: `QCAGE=strict`,
`QCHECKRULE=1` and `QWTIE=check`, the restore flags of three rules dropped as
free, which is what "dropped without changing a move" means, checked in both
directions; `QSAMELINE=0`, which changes no move but changes what the shrink
means — see above; `QSHRINK=cage`, `QFORCEM=cage` and `QWTIE=cage`, because Daniel's
cage definition and the loose box agree wherever a cage exists; `QCENTRE=rank`,
because weighing "nearer the centre" as rank-then-file or rank-plus-file picks
the same square everywhere; `QLTARGETS=all`, because Daniel's three setup squares are
always enough; and `QORD=manhopp`, which **cannot** change anything, since an
opposition square is exactly a square at Chebyshev distance 2 *and* Manhattan
distance 2 — being one is a function of the two keys ahead of it, so it can
never separate two moves that tie on both.

**Three restore flags have stopped being free, and that is worth recording.**
`QOPP=1`, `QBOX=1` and `QNEARER=1` restore rules that changed 0 moves when he
dropped them on 2026-08-16.  Measured today they change 48, 720 and 8 moves:

| restored rule | diff | conversion | mean |
| --- | ---: | ---: | ---: |
| the opposition rule (`QOPP=1`) | 48 | 100.0000% | 21.193 |
| the box discounting a blocked cut (`QBOX=1`) | 720 | 100.0000% | 21.245 |
| "never increase the distance" (`QNEARER=1`) | 8 | **99.9589%** | 21.187 |

They were free when they went; the method around them has changed since.  Two
would now merely cost moves, and the third — the audit's own rule, not Daniel's —
would now **fail in 72 positions**.  A rule dropped as free does not stay free,
and that is an argument for re-running this audit after every ruling rather than
carrying figures forward.

## What is still open, and it is all Daniel's to decide

- **The six selectors not established as Daniel's** — the Manhattan closing key,
  the shrink's smallest-cage ordering, the file-then-rank route's side-to-side ordering, the
  confinement rule's entry test, the waiting move's box/cage tie-break, and
  Wait's no-admissible-move path.  Daniel has ruled on none of the six, and the
  provenance review establishes none of them as the audit's either: all six are
  `claimed, not established`, and the
  confinement and Wait *parent* rules carry commits that credit them to
  Daniel.  (A seventh key, the setup's near-rook tie-break, is `claimed, not
  established`; it changes 0 actions and so has no line to show.)

  Two measurements, and they are different numbers because they answer
  different questions: the union of the six **individual** baseline-versus-
  control action-delta sets is **2,412**, and throwing all six **simultaneously**
  changes **2,346** (80 roots from the individual union are suppressed and 14
  new ones appear).  Neither is a share of the method's authorship, and neither
  says how many decisions the rules participate in.

  A seventh key, the setup's nearest-the-rook tie-break — *claimed, not
  established*, with the record showing only that Daniel's rule superseded it in
  `e52bb840` — **separates 1,760 decisions and changes 0 baseline actions**.  It
  does not "decide 0", which an earlier draft said by reading an action delta as
  a decision count.

  *(This bound has been wrong three times: 76,276 / 43.54% by summing
  consultation counts; 72,756 / 41.53% with two selectors missing and a
  confounded confinement control; and 73,760 / 42.11% by counting the file-then-rank route's
  two orderings as the audit's when the introducing commit records both as
  Daniel's.  Each correction is documented in the provenance section.)*

- **The setup tax is refundable**: not retreating a rook that already cages the black king
  safely is worth 1.55 moves per game at 100% and worst case 32.
- **The file-then-rank route**: ordering its intermediate square by the cage is worth 0.175
  on its own (`QLROUTE=via`); 0.236 is the combined
  `QLROUTE=via QLTARGETS=all` controller.  Neither replaces Daniel's target and
  leg orderings — both remain as final tie-breaks beneath the cage score.
- **The same-line rule against the cage gate**: two ways to keep the shrink
  honest, Daniel's to choose; the shipped one is 0.047 moves per game cheaper.

## Reproduction

```bash
cargo build --release --bin krk_daniel
./target/release/krk_daniel selftest
./target/release/krk_daniel --quarter full
.venv/bin/python tools/krk_validate.py --quarter
```

`full` prints the conversion, the length distribution, the worst case, and the
tie count for each choice point that fired (thirteen slots are defined; a
shipped run prints the nine with a nonzero count).  Any switch above can be
put in front of it, and

```bash
./target/release/krk_daniel --quarter allmoves
```

dumps White's move in all 175,168 positions, which is how every "changes N
moves" figure here was obtained.  For a line from any position:

```bash
printf '8/8/8/8/8/2R5/8/K2k4 w - - 0 1\n' | .venv/bin/python tools/krk_pgn.py --quarter
```

## Where the history went

This document used to carry 486 lines of development record above the method: a
first quarter-board method that was deleted, thirteen rules that became eight, and the
figures of every intermediate build, each under a "superseded" banner.  It is
gone, on Daniel's call (2026-08-17) and Codex's suggestion.

The reason it is no better than gone: two independent reviews found stale claims
hiding in it, and a reader had to work out which of several descriptions was
live.  What survives here is not the narrative but the part that constrains
future work — the readings and relaxations that were tried and **fail**, with
their numbers, so that they are not tried again.

The full record is in `git log` for this file, and the adversarial reviews and
their point-by-point dispositions are in `docs/review1.md`, `docs/review2.md`,
`docs/review3.md` and the matching `*-response.md`.
