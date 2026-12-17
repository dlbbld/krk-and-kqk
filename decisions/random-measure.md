# How long does random winning play take to give mate?

Suppose White can tell whether a move keeps a forced win, but has no idea
which winning move makes progress. White picks uniformly among all winning
moves. Black always chooses a longest tablebase defence. How many White
moves will it take, on average, to checkmate the lone king?

For each endgame we start from one position with the longest **distance
to mate** (DTM) under perfect play. For two rooks we use that same position
twice, changing only whether White may offer a rook. The last column gives
the first 18 decimal places of the mean, certified by exact rational
bounds. The count includes the mating move.

| Endgame | Perfect play, White moves | Eligible first moves / legal | Expected White moves under random winning play |
| --- | ---: | ---: | ---: |
| Two rooks, captures allowed (KRRK) | 7 | 21 / 21 | 27,713,591,825.978272891998664411… |
| Two rooks, keep both (KRRK-safe) | 7 | 18 / 21 | 6,107.788585943880058689… |
| King and queen (KQK) | 10 | 22 / 24 | 714,850.823417811795696553… |
| King and rook (KRK) | 16 | 12 / 18 | 27,714,941,952.368893290257099826… |
| Two opposite-coloured bishops (KBBK) | 19 | 7 / 19 | 1,610,861,095,610.585150228334165630… |
| King, bishop and knight (KBNK) | 33 | 1 / 16 | 958,305,983,265,910,998,165,319.628837309284179676… |

**Why two results for two rooks?** Losing a rook can leave a forced win.
Under the original rule, Black takes a rook on the first move with
probability 1/7 and may take one later. Play then continues with one
rook from the resulting position. The KRRK mean is within 0.005% of the KRK mean.
Requiring White to keep both rooks reduces the mean by a factor of about
**4.54 million**. Both runs use the same tablebase defence and
exclude stalemate. [See the three first moves that allow a capture](#two-rooks).

The two bishops take about **58.1 times** as long on average as one rook
in the selected positions. The expected wait for rook mate is about **38,770
times** the wait for queen mate. The expected wait for bishop and knight
mate is about **34.6 trillion times** the wait for rook mate. The ratio
between KBNK and KQK is about **1.34 × 10¹⁸**.

White can give back progress repeatedly while keeping a forced win
available. Even a mate in one receives just one share of the probability.
The figures concern the five starting positions below. Maximizing
perfect-play DTM and maximizing the random player's expected wait are
different questions.

[Checkmate positions](#reachable-checkmate-positions) ·
[Exact bounds and counts](evidence/random-measure.txt) ·
[Calculation](#the-calculation) · [Reproduction](#reproduce-the-results) ·
[Independent verification](#independent-verification)

## Reachable checkmate positions

How many different final boards can occur from each [starting position](#play-from-the-five-positions)?
Count a checkmate once, however many move sequences lead to it. A board
qualifies if at least one sequence follows the study's rules throughout.
The final boards can have very different probabilities.

| Run | Distinct checkmate positions | Checkmate classes up to rotation and reflection |
| --- | ---: | ---: |
| KRRK, captures allowed | 48,944 | 6,118 |
| KRRK-safe, keep both rooks | 48,728 | 6,091 |
| KQK | 364 | 46 |
| KRK | 88 | 11 |
| KBBK, opposite colours | 568 | 71 |
| KBNK | 40 | 10 |

Both two-rook runs reach the same 48,728 mates with both rooks still on
the board. Allowing a capture adds **216** one-rook mates (27 classes).
Black can leave White many different KRK starting positions by taking a
rook. From the single KRK start chosen for this study, only **88** of
those 216 mates are reachable.

The first count distinguishes different squares on the board. Swapping
two identical pieces leaves the position unchanged. The checker traverses
the game from the specified start twice, once on the full board and once
grouping rotations and reflections. In KBNK the bishop starts on g5 and
stays on that square colour. Only four orientations of each reachable
mate class occur.

## Play from the five positions

All five starts have White to move, with no castling rights. Ignore
repetition and move-count draws. Returning to a position gives the same
choices and fresh probabilities as before.

1. White chooses uniformly among the legal moves after which White can
   still force mate against every defence. Immediate checkmates qualify.
   Stalemates and moves that let Black force a draw, immediately or later,
   are excluded. Only KRRK-safe adds the requirement to keep both rooks.
   With four eligible moves, each has probability 1/4. Rejected moves
   consume no turns.
2. After a non-mating move, Black chooses uniformly among all legal replies
   that maximize the remaining DTM against **perfect** White play. Black
   uses the ordinary mate tablebase throughout, including when the random
   player could be delayed longer by some other policy.
3. Repeat until checkmate. Each player chooses among individual moves,
   so two moves leading to symmetric positions still get two shares.

### Queen

White Ka1, Qb2. Black Kf5.

```text
8/8/8/5k2/8/8/1Q6/K7 w - - 0 1
```

The eight positions at the maximum are the eight board symmetries of this
one. Only **1.Qe5+ Kxe5** and **1.Qf6+ Kxf6** give away the win. Each of
the other 22 first moves has probability 1/22. They all allow mate in ten
White moves counting the first move, with perfect play thereafter.

### Rook

White Kb1, Rc2. Black Kd3.

```text
8/8/8/8/8/3k4/2R5/1K6 w - - 0 1
```

White can move the rook next to the black king or leave the attacked rook
undefended by moving the white king. Six moves allow immediate capture.
Each of the remaining twelve has probability 1/12. Ten keep mate in 16.
**1.Rf2** and **1.Rc6** allow Black to prolong the game to 17 White moves,
counting White's first move. Both are still winning moves.

### Bishop and knight

White Kb1, Bg5, Nh1. Black Kf3.

```text
8/8/8/6B1/8/5k2/8/1K5N w - - 0 1
```

**1.Bh4!** is forced even for the random player. Four moves allow an
immediate capture. After each of eleven further moves, Black
can play **1...Kg2!** and trap the knight. For example, after **1.Ka1 Kg2**
the knight can stay on h1 or move to f2 or g3. Black can take it in all
three cases. Checking only for a capture on the next move would admit
these eleven blunders.

The bishop on h4 guards both escape squares. Even here the distinction
matters. After **1.Bh4 Kg2**, **2.Nf2** wins, while **2.Ng3 Kh3!** draws
with best play. In the measured game Black chooses **1...Kg4**, the
unique longest defence after **1.Bh4**.

### Two bishops on opposite colours

White Ka1, Bd1, Bb4. Black Kc4.

```text
8/8/8/8/1Bk5/8/8/K2B4 w - - 0 1
```

The bishop on b4 is attacked. Of 19 legal moves, twelve allow an
immediate capture. White chooses with probability 1/7 each among
**1.Ba3, 1.Ba5, 1.Bd2, 1.Bd6, 1.Be1, 1.Be7 and 1.Bf8**. Each preserves
mate in 19 with best play. For example, **1.Bd2** moves the attacked
bishop to safety. The two bishops must occupy opposite square colours
throughout the study.

### Two rooks

White Ka1, Rb1, Rc1. Black Kd4.

```text
8/8/8/8/3k4/8/8/KRR5 w - - 0 1
```

The ordinary tablebase gives mate in seven. All 21 legal moves retain a
forced win, even though only ten retain mate in seven. Three choices
illustrate what the definition of the measure means here.

| White move | Black's unique longest defence | Remaining DTM after capture, White moves |
| --- | --- | ---: |
| 1.Rc3 | 1...Kxc3 | 14 |
| 1.Rc4+ | 1...Kxc4 | 14 |
| 1.Rc5 | 1...Kxc5 | 13 |

**Allow one rook to be taken (KRRK).** Each of the 21 moves has probability
1/21. Black therefore captures a rook immediately with probability
3/21 = 1/7. After **1.Rc4+ Kxc4**, for instance, play continues with
White Ka1, Rb1 and Black Kc4, White to move. The calculation includes
the expected time from that particular KRK position. Black may take a
rook later as well, whenever a capture is a longest defence. Once only
one rook remains, White must keep it to preserve the win.

**Keep both rooks (KRRK-safe).** Here White also rejects any move that
would allow a legal rook capture on Black's next turn, even if Black
would prefer another reply. White chooses among 18 first moves with
probability 1/18 each. This restriction applies on every White turn.
The ordinary DTM table is computed first and used for Black in both
runs. The two runs use the same start and differ only in White's filter.
Each excludes stalemates. The checker verifies that White has an eligible
move in every reachable White position.

Allowing the capture applies the same test in all five endgames. A
move qualifies whenever White can still force mate. The second
measurement isolates the effect of retaining both rooks.

## The calculation

### Build the distance-to-mate table first

Enumerate distinct piece placements with nonadjacent kings. On White's
turn Black must be out of check. For KBBK require one bishop on a light
square and one on a dark square. Count identical pieces as an unordered
pair. Give checkmates distance zero and mark stalemates as draws.

When Black can take the queen, the last rook, a bishop or a knight,
the remaining material cannot force mate. Mark these Black positions as
draws. When Black can take one of two rooks, include the capture as an
ordinary reply leading to the resulting White-to-move KRK position.
Solve the combined graph so the KRK distance competes with the distances
of all other replies, including ties.

Work backwards in layers. A White position enters layer $d$ when a move
first reaches a Black position at distance $d-1$. A Black position joins
layer $d$ once **all** replies lead to White wins and the largest of their
distances is $d$. Only White moves advance the count. When no more wins
can be added, the remaining positions admit a drawing defence. This step
detects the delayed knight trap.

| Endgame | Legal White starts | Won for White | Starts at maximum DTM | Reachable White classes | Reachable Black classes |
| --- | ---: | ---: | ---: | ---: | ---: |
| KRRK | 4,162,592 | 4,162,592 | 11,428 | 396,190 | 815,768 |
| KRRK-safe | 4,162,592 | 4,162,592 | 11,428 | 374,006 | 670,302 |
| KQK | 144,508 | 144,508 | 8 | 13,124 | 25,143 |
| KRK | 175,168 | 175,168 | 916 | 14,235 | 24,418 |
| KBBK | 2,504,128 | 2,503,608 | 120 | 217,794 | 335,122 |
| KBNK | 10,875,504 | 10,822,184 | 1,104 | 943,929 | 1,325,649 |

The first three counts use ordinary chess and include every board
orientation. For both rook-pair rows these counts concern only starts
with two rooks. The last two columns count positions reached from the
chosen start under the sampling rules, identifying rotations and
reflections. The Black counts include mates.
The KRRK reachable counts include the one-rook continuations. Of its
396,190 White classes, 21,717 have one rook. In KRRK-safe every reachable
White class still has both rooks.

### Checkmates by material

For comparison, remove the restriction to a particular start. A **static
checkmate** is a placement with Black in check and no legal reply. Some
such placements have no possible last move in the endgame. The last
column keeps only boards that White can reach in one legal move from
some position with the same material. Both columns count distinct boards
in all orientations, including both bishop colours in KBNK.

| Material at mate | Static checkmates | Checkmates with a legal last move |
| --- | ---: | ---: |
| KRRK | 72,392 | 58,040 |
| KQK | 364 | 364 |
| KRK | 216 | 216 |
| KBBK, opposite colours | 1,552 | 1,488 |
| KBNK | 464 | 456 |

For the [counts from the five starts](#reachable-checkmate-positions),
the checker follows all eligible White moves and all tied longest Black
replies. It counts each visited Black position at DTM zero once.
[Full checkmate counts](evidence/random-measure-mates.txt)

### Why mate occurs with probability one

Let $T$ count White moves to mate. For the original rule, take $D$ to be
an upper bound on perfect-play DTM over **all reachable White positions**
and $M$ an upper bound on the number of legal White moves. We can use
$(10,35)$ for KQK, $(16,22)$ for KRK, $(19,34)$ for KBBK and $(33,29)$
for KBNK. For KRRK use $(16,36)$ because a capture can leave KRK, where
the maximum DTM is 16. The seven-move maximum applies to positions with
both rooks.

Every White turn begins with a forced win still available. On that turn
the probability of picking a DTM-optimal move is at least $1/M$. A run
of optimal choices forces mate within $D$ White moves, regardless of
Black's replies. Thus, conditional on **any** surviving history, the
chance of finishing in the next block of $D$ moves is at least
$p=M^{-D}$. Multiplying the successive conditional survival bounds gives

$$
\Pr(T>nD)\le (1-p)^n.
$$

This tends to zero, so mate occurs with probability one. Summing the tail
probabilities in blocks gives $\mathbb E[T]\le D/p<\infty$. The block
bound is far too large to estimate the mean accurately.

For **KRRK-safe**, the extra filter could remove an optimal move. The
positive expected decrease $L$ verified below gives a direct proof.
Stop after $n$ White moves or at mate, whichever comes first. Since the
score stays nonnegative, $L\,\mathbb E[\min(T,n)]\le V(s_0)$. Letting
$n$ increase proves a finite mean and thus almost sure mate, even with
the extra restriction.

Why is there no fixed deadline? For the original rule each certified mean
exceeds the number of reachable White classes. Some path must revisit
a class, and its cycle has positive probability of repeating arbitrarily
often. For KRRK-safe, **1.Rc8 Ke5 2.Rh8 Kd4 3.Rc8** returns to the
position after 1.Rc8. Both Black replies are longest defences.

### Turn the chess choices into equations

Write $W(s)$ for the eligible moves from a White position $s$, and $B(s,a)$
for Black's longest replies after White plays $a$. Let $s_{ab}$ be the
position after both moves. The expected remaining number of White moves
is $E(s)$. Define the continuation after the first move by

$$
C(s,a)=
\begin{cases}
0 & \text{if } a \text{ mates},\\
\displaystyle\frac{1}{|B(s,a)|}\sum_{b\in B(s,a)} E(s_{ab})
 & \text{otherwise}.
\end{cases}
$$

Then the first White move costs one, regardless of what happens next.

$$
E(s)=1+\frac{1}{|W(s)|}\sum_{a\in W(s)} C(s,a).
$$

For example, with four winning moves, a White move with a single longest
reply contributes probability $1/4$ to its successor. Another White move
with three tied longest replies contributes $1/12$ to each. Sampling all
move pairs uniformly would give a different answer.

This is an **absorbing Markov chain**. Each White turn is one step, and
mate is the absorbing state. Let $Q$ contain the transition probabilities
between White turns, with mate omitted. Its row sum is one minus the probability of immediate mate.
Cycles are allowed. All the equations hold simultaneously, including
when a position comes back later.

$$
(I-Q)E=\mathbf 1,\qquad E=(I-Q)^{-1}\mathbf 1.
$$

The survival bound implies that the row sums of $Q^n$ tend to zero
geometrically in blocks, so the inverse exists. All coefficients are
rational. For an exact expression, let $A=I-Q$ and replace the column
of $A$ for the start $s_0$ by ones to form $A_{s_0}$. Then

$$
E(s_0)=\frac{\det A_{s_0}}{\det A}.
$$

The computation certifies digits of this rational number without expanding
the two determinants. It works with the two lists of chess moves directly,
so it never needs a dense matrix or a simulation lasting trillions of moves.

### How to certify the digits

Imagine assigning a positive integer score $V(s)$ to every White position,
with score zero at mate. Calculate the **expected decrease** in score over
one White move and the reply, using the two averages above.

$$
d(s)=V(s)-(QV)(s),\qquad L=\min_s d(s),\quad U=\max_s d(s).
$$

If the decrease were exactly one everywhere, the score would solve the
expectation equations. More generally, if $L>0$, the expected decrease on
each turn before mate lies between $L$ and $U$. The total decrease along
a finished game telescopes to the initial score. Taking expectations gives

$$
L\,\mathbb E[T]\le V(s_0)\le U\,\mathbb E[T],
\qquad
\boxed{\frac{V(s_0)}{U}\le\mathbb E[T]\le\frac{V(s_0)}{L}}.
$$

One can first telescope up to $\min(T,n)$ and then let $n$ grow. The
remaining score tends to zero in expectation because the state space is
finite and the survival probability tends to zero. This proof works for
**any** score that passes the decrease check.

To find a good score, the [C++ program](../tools/checks/random_measure.cpp)
uses $S=2^{224}$ and starts with $h=0$ at White positions and $h=S$ at
mate. Average $h$ over Black replies and then White moves, rounding each
average down to an integer. Call the result $f$. Update every White row
simultaneously to $h(s)=f(s)-\min_t f(t)$, keeping the mate value fixed.
Subtracting the common minimum holds the smallest value at zero while
the differences between positions settle. The resulting score is $V=S-h$.

The [Python checker](../tools/checks/random_measure.py) recomputes the
decreases from the graph and scores with unbounded integers. It multiplies
the Black averages by 840, the least common multiple of 1 through 8,
so every division by a reply count is exact. It then divides by 840 times
the number of White moves, retaining the result as a rational number.
It finds both extrema over **every reachable White row**, checks positivity
and computes the two rational bounds. The rounding used to find the score
plays no role in this check.

The output reports a decimal prefix only if the two bounds have the same
integer part after multiplication by $10^{18}$. The digits are truncated.
The [recorded output](evidence/random-measure.txt) gives the fractions
that certify them. The Python check uses the graph generated by C++ and
checks the arithmetic independently of the procedure that found the score.

## Reproduce the results

The recorded run used x86-64 Ubuntu under WSL, Python 3.14.4 and g++ 15.2.0.
Use Python 3.10 or newer with assertions enabled, a C++17 compiler
available as `g++` with OpenMP support, and a writable temporary directory
that permits execution. Python uses only its standard library. The program
builds all five tablebases locally from the move rules.

From the repository root on Linux or in Ubuntu under WSL, run

```sh
python3 tools/checks/random_measure.py
```

To select one run, append `KQK`, `KRK`, `KBNK`, `KBBK`, `KRRK` or
`KRRK-safe`. To repeat the three measurements with identical pieces, run

```sh
python3 tools/checks/random_measure.py KBBK
python3 tools/checks/random_measure.py KRRK
python3 tools/checks/random_measure.py KRRK-safe
```

To count checkmates without running the score search, use

```sh
python3 tools/checks/random_measure.py --mates
```

The same optional endgame names work with `--mates`. Compare the output
with [the checkmate record](evidence/random-measure-mates.txt). Each run
prints symmetry classes first and distinct boards second. In both KRRK
runs the one-rook table is available for comparison. KRRK-safe reaches
none of its positions.

Allow several minutes for the four-piece runs. The default is six OpenMP
threads. Set `OMP_NUM_THREADS` to choose a different count. The score
search uses 1,099 updates for each three-piece game, 4,749 for KBNK,
3,500 for KBBK, 2,800 for KRRK and 2,400 for KRRK-safe.
Progress goes to standard error. Compilation, move lists
and scores use a temporary directory that is removed when the run ends.

To compare a fresh run with the stored evidence, use

```sh
mkdir -p target
python3 tools/checks/random_measure.py > target/random-measure.txt
diff --strip-trailing-cr decisions/evidence/random-measure.txt target/random-measure.txt
```

An empty diff means the counts, bounds and decimal prefixes agree. To read
the start labels in the output, number squares from a1 = 0 through h8 = 63.
Pack the white king, queen or rook, and black king as base-64 digits, most
significant first. In KBNK the four digits are white king, bishop, knight,
black king. For an identical pair, use the lower and higher square numbers
as the second and third digits after each transformation. Use the smallest
label over all eight symmetries. Within the combined KRRK graph, add
$2^{24}$ to each KRK label to keep the two material classes distinct.

### Recorded source

The measurements on 16 December 2026 used the two checker files at
[commit `5af387a1`](https://github.com/dlbbld/krk-and-kqk/commit/5af387a1faafcf371494c72145da13e6c1d9b5ce).
The inputs are the five starting positions in the C++ source. The files
matched their Git blobs byte for byte. SHA-256 hashes of the LF bytes are

```text
0b88ffeb5229af2b3ac5d967e734abc13e54c49e912934a0f0ab97b37c82bae8  tools/checks/random_measure.cpp
6d40208607687daa167be05f5b8124eb05296f16587788fdc84290a5620a1012  tools/checks/random_measure.py
```

The checkmate counts on 17 December 2026 used the checker at
[commit `b01cd0d4`](https://github.com/dlbbld/krk-and-kqk/commit/b01cd0d42176140aca41d8b06c4a6f0b83b7e541)
under Ubuntu on WSL with the same compiler and Python versions. The
SHA-256 hashes of the LF bytes matched the committed sources.

```text
53e7107f783f6f6b3acea2c74b2f1efd38fb18adb29c10f169e127b284294380  tools/checks/random_measure.cpp
becda520654f7dddda0dd00e850ef11757d5e621f325c2274809249bcdae77cc  tools/checks/random_measure.py
```

## Independent verification

A second check reached the same six means without the study's C++ or
Python files. It was written from this document alone. Its
[sources](../tools/checks/random_measure_independent/) and
[recorded output](evidence/random-measure-independent.txt) are in the
repository.

**The same chain.** A separate program builds the five tablebases and the
sampling graph from the move rules. It reproduces the following counts in the
[original study output](evidence/random-measure.txt):
legal and won starts, maximum DTM, starts at the maximum, eligible first
moves, reachable White and Black classes, single-rook classes, both edge
counts and the start labels. The edge counts are the number of eligible
White moves summed over the reachable White classes, and the number of
longest Black replies summed over the reachable Black classes.

**A different way to find the score.** Write $r$ for the probability of
immediate mate. The check computes $a_n=Q^n r$, the probability that mate
comes on White move $n+1$, in 256-bit fixed point. After a few hundred
moves every position loses probability at the same rate, so the remaining
tail of $E=\sum_k Q^k\mathbf 1$ is a geometric series. Adding that tail
gives an estimate of $E$ at every White position. Multiplied by a power
of two and rounded down, the estimate becomes the score for the bound in
[How to certify the digits](#how-to-certify-the-digits). A separate
Python program computes the decreases exactly with integers and reports
the two rational bounds.

| Endgame | Decimals certified by the check | The 18 decimals in the table |
| --- | ---: | --- |
| KRRK | 37 | agree |
| KRRK-safe | 40 | agree |
| KQK | 40 | agree |
| KRK | 37 | agree |
| KBBK | 35 | agree |
| KBNK | 24 | agree |

**Further cross-checks.**

- Direct state elimination in double precision, a method with no score at
  all, gives 714,850.82341781084 for KQK and 27,714,941,952.368916 for
  KRK. These agree with the certified values to 14 and 15 significant
  digits.
- A third program, written in Rust, repeats KQK and KRK on the graph
  without identifying symmetric positions: 104,892 and 113,512 White
  positions. Its own certificate gives 38 significant digits for each.
  For KQK, 10,000 simulated games average 717,029 moves with a standard
  error of 7,169. [Output](evidence/random-measure-second-engine.txt).
- The public Lichess tablebase confirms every move list, distance to mate,
  longest defence and draw in [Play from the five positions](#play-from-the-five-positions),
  including the KRRK-safe cycle. [Output](evidence/random-measure-tablebase-claims.txt).

### Reproduce the verification

The main check needs a C++20 compiler, GMP, MPFR and Python 3. From the
repository root, run

```sh
sh tools/checks/random_measure_independent/core/run.sh
```

Add `--direct` to include the direct elimination for KQK and KRK, which
takes about ten minutes each. Set `RUNS` to choose endgames, for example
`RUNS="KQK KRK"`. The Rust program runs with
`cargo run --release -- both 10000` in
`tools/checks/random_measure_independent/second_engine`. The tablebase
check needs python-chess and network access:
`python3 tools/checks/random_measure_independent/tablebase_claims/verify.py`.
It sends only positions to the Lichess tablebase.

The recorded runs on 16 December 2026 used macOS 26.6 on Apple M3, Apple
clang 17.0.0, GMP 6.3.0, MPFR 4.2.2, Python 3.12.8, python-chess 1.11.1 and
rustc 1.97.1.
