# How long does random winning play take to give mate?

Suppose White can tell whether a move keeps a forced win, but has no idea
which winning move makes progress. White picks uniformly among all winning
moves. Black always chooses a longest tablebase defence. How many White
moves will it take, on average, to checkmate the lone king?

For each endgame we start from one position with the longest **distance
to mate** (DTM) under perfect play. The last column gives the first 18
decimal places of the mean, certified by exact rational bounds. The count
includes the mating move.

| Endgame | Perfect play, White moves | Winning first moves / legal | Expected White moves under random winning play |
| --- | ---: | ---: | ---: |
| King and queen (KQK) | 10 | 22 / 24 | 714,850.823417811795696553… |
| King and rook (KRK) | 16 | 12 / 18 | 27,714,941,952.368893290257099826… |
| King, bishop and knight (KBNK) | 33 | 1 / 16 | 958,305,983,265,910,998,165,319.628837309284179676… |

In these positions the expected wait for rook mate is about **38,770
times** the wait for queen mate. The expected wait for bishop and knight
mate is about **34.6 trillion times** the wait for rook mate. The ratio
between KBNK and KQK is about **1.34 × 10¹⁸**.

White can give back progress repeatedly while keeping a forced win
available. Even a mate in one receives just one share of the probability.
The figures concern the three starting positions below. Maximizing
perfect-play DTM and maximizing the random player's expected wait are
different questions.

[Exact bounds and counts](evidence/random-measure.txt) ·
[Calculation](#the-calculation) · [Reproduction](#reproduce-the-results)

## Play from the three positions

All three starts have White to move, with no castling rights. Ignore
repetition and move-count draws. Returning to a position gives the same
choices and fresh probabilities as before.

1. White chooses uniformly among the legal moves after which White can
   still force mate against every defence. Immediate checkmates qualify.
   Stalemates, immediate losses of material and moves that let Black force
   a draw later are excluded. With four winning moves, each has probability
   1/4. Rejected moves consume no turns.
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

## The calculation

### Build the distance-to-mate table first

Enumerate distinct piece placements with nonadjacent kings. On White's
turn Black must be out of check. A legal capture by Black leaves too
little material for mate in all three endgames. Mark those Black
positions and stalemates as draws. Give checkmates distance zero.

Work backwards in layers. A White position enters layer $d$ when a move
first reaches a Black position at distance $d-1$. A Black position joins
layer $d$ once **all** replies lead to White wins and the largest of their
distances is $d$. Only White moves advance the count. When no more wins
can be added, the remaining positions admit a drawing defence. This step
detects the delayed knight trap.

| Endgame | Legal White starts | Won for White | Starts at maximum DTM | Reachable White classes | Reachable Black classes |
| --- | ---: | ---: | ---: | ---: | ---: |
| KQK | 144,508 | 144,508 | 8 | 13,124 | 25,143 |
| KRK | 175,168 | 175,168 | 916 | 14,235 | 24,418 |
| KBNK | 10,875,504 | 10,822,184 | 1,104 | 943,929 | 1,325,649 |

The first three counts include every board orientation. The last two
count positions reached from the chosen start under the sampling rules,
identifying rotations and reflections. The Black counts include mates.
The code keeps White and Black turns separate so that each average runs
over the correct set of moves.

### Why mate occurs with probability one

Let $T$ count White moves to mate. In each endgame let $D$ be the maximum
DTM and $M$ an upper bound on the number of legal White moves. We may
take $(D,M)$ equal to $(10,35)$, $(16,22)$ and $(33,29)$ respectively.
For example, a bishop has at most 13 moves, a knight eight and a king
eight.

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
probabilities in blocks gives $\mathbb E[T]\le D/p<\infty$. The block bound proves finiteness but is far too large to estimate the
mean accurately.

Why is there no fixed deadline? In each example the certified mean
exceeds the number of reachable White classes. Some path must therefore
revisit a class before mate. Every move along that cycle has positive
probability, so the cycle can occur arbitrarily many times.

### Turn the chess choices into equations

Write $W(s)$ for the winning moves from a White position $s$, and $B(s,a)$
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
builds all three tablebases locally from the move rules.

From the repository root on Linux or in Ubuntu under WSL, run

```sh
python3 tools/checks/random_measure.py
```

To calculate just one endgame, append `KQK`, `KRK` or `KBNK`. For example,

```sh
python3 tools/checks/random_measure.py KQK
```

The two three-piece runs are short. Allow several minutes for KBNK. The
default is six OpenMP threads. Set `OMP_NUM_THREADS` to choose a different
count. The score search uses 1,099 updates for each three-piece game and
4,749 for KBNK. Progress goes to standard error. Compilation, move lists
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
black king. Use the smallest label over all eight symmetries.

### Recorded source

The run of 15 December 2026 used the two standalone checker files at
[commit `a6d2f93f`](https://github.com/dlbbld/krk-and-kqk/commit/a6d2f93f689ae8dd8abd21b8e931343a806be1b0).
The inputs are the three piece placements in the C++ source. Both files
matched their Git blobs byte for byte. SHA-256 hashes of the LF bytes are

```text
56bcd1956551c1ad90924335aa6d4d8e763be0a1e81ae1176711d7f94587d7d4  tools/checks/random_measure.cpp
678e7b21163cec48935ddf0d8d6bb7d410ccb2080c9c5ec6a3522b29d939bb28  tools/checks/random_measure.py
```
