# Lean verification of the KRK methods and KQK Knight Follow

**Lean 4.36.0, release 1.0.0.** For each of the three article methods,
KRK half-board, KRK quarter-board and KQK Knight Follow, Lean proves mate
within 37, 36 and 31 White moves from every legal starting position and
excludes threefold repetition. The theorems over all starting positions use
one `native_decide` step each and therefore trust Lean's compiler and C
toolchain as well as its kernel. The kernel alone replays a longest permitted game of each
method.

In the [final verification run](../decisions/whole-method-verification-1.0.0-2026-12-08.md#lean-proofs)
of 8 December 2026, at commit `4bb074e3`, all 86 Lean jobs built, and the
Lean rules were compared with the controller's graphs by play from every
starting position: 313,984, 289,888 and 288,336 paired states, with no
difference.

The Lean method files were last changed on 30 November 2026, to match the
playing instructions as fixed that day. The comparison by play covers them.
A reading of the changed files against the written instructions, as done
earlier for the [Knight Follow proof](#kqk-knight-follow), has not been
repeated.

The Lean work began with Daniel's question whether the KRK half-board
mating guarantee can also be proved in a proof system, as an independent
backup to the exhaustive graph check. It can, with a proof that trusts
Lean's compiler; not with Lean's kernel alone in the form tried. The
sections below also record earlier runs and reviews, such as the
[review](#review) of the first mating proof at `63c1ec4` and the comparisons
with earlier program versions. Those figures describe the program and Lean
files of their dates; the current comparison is the one above.

## What is proved

[Theorem.lean](Theorem.lean) ends with:

```lean
theorem krk_half_board_mates (wk bk r : Nat) (hw : wk < 64) (hb : bk < 64) (hr : r < 64)
    (hl : wtmLegal ⟨wk, bk, r⟩ = true) :
    wins 37 ⟨⟨wk, bk, r⟩, .start⟩ = true
```

In words: from every legal position with White to move, every game in
which White plays moves the instructions permit and Black plays any legal
move ends in checkmate within 37 White moves.

`wins n s` is defined in [Game.lean](Game.lean). It holds when, in state
`s`, the method permits at least one move, and every permitted move

- is a legal chess move, and
- either mates at once,
- or leaves Black unable to capture the rook and not stalemated, and after
  every Black move reaches a state with `wins (n - 1)`.

A state is a position together with what the player remembers: the phase,
the playing direction, and the step of a manoeuvre.

A position is three squares and nothing else. It carries no castling rights,
which matches the project's domain. A second theorem, `legal_start_count`,
states that `wtmLegal` accepts 175,168 placements; these are the starts the
main theorem covers.

Lean reports that the main theorem depends on three axioms: `propext` and
`Quot.sound`, which are standard, and one `native_decide` axiom. The last
one stands for a computation run as compiled code. The proof therefore
trusts Lean's compiler and the C compiler shipped with Lean, in addition to
Lean's kernel.

## Repetition, sharpness and the quarter-board finish

[History.lean](History.lean) represents a game by legal Black replies and
permitted White moves, one half-move at a time. Its certificate covers every
legal start and is closed under every continuation. Each half-move strictly
decreases a height depending only on the pieces, side to move and stage.
An opening can lead to ordinary rank or file play, or to one of the two
phase-zero manoeuvres. Once entered, that stage is kept.
[HistoryTheorem.lean](HistoryTheorem.lean) proves that three ordered visits
on one path cannot all have the same pieces and side to move. Two equal
positions within one stage would have the same height. A game visits at
most two stages. The initial board and positions with Black to move,
including the final mating position, are part of the path. The certificate
is evaluated in [HistoryCertificate.lean](HistoryCertificate.lean) by
`native_decide`.

[HalfWitness.lean](HalfWitness.lean) replays all 73 half-moves of a game
from Ka1/Rc6 against Kb3, ending with 37.Rg8#. It is the game printed as a
longest defence in the method text, its example PGN and the method book.
Every step is checked against
the same method and Black reply definitions. The kernel checks this witness
without a native computation axiom. Together with the upper bound, this
establishes that 37 is the exact worst case.

[QuarterFinish.lean](QuarterFinish.lean) derives the target cages from
the quarter-board definitions and implements 5.R1–5.F2, keeping the axis
through the waiting move. [QuarterTheorem.lean](QuarterTheorem.lean)
counts 16 legal target-cage starts and proves mate in one or two White
moves from every one. The certificate checks the waiting move's uniqueness
and legality, rook safety, the existence of a Black reply and mate after
every reply. The full quarter-board result below connects the earlier phases.

A clean native Windows build of the pinned source passed with Lean 4.36.0.
Two rejection checks used a disposable copy: replacing every history height
by zero made the repetition certificate fail, and changing the witness's
last move from g7h7 to g7g6 made the kernel reject the replay. That witness
started from Ka1/Rc1 against Kb3. The current witness was built on macOS on
2026-12-08: the kernel accepts it, and rejects it when its last move is
changed from g7g8 to g7g6.

## Full KRK quarter-board proof

[QuarterMethod.lean](QuarterMethod.lean) implements phases one through five
and the rare corner start mate. It retains the second step of the king-and-rook
shrink and both lock squares through the corner and axis selected for phase
four. The final phase uses the same mating and waiting moves as the
target-cage theorem.

[QuarterFullTheorem.lean](QuarterFullTheorem.lean) proves mate within
36 White moves and excludes threefold repetition from all 175,168 legal
starts. A repetition compares the board and the player to move, including
the initial position. The certificate gives each such position two possible
heights, one for the corner waiting step or prescribed final mate and one
for other continuations. Each half-move strictly lowers the height. Three
visits to the same position would give two visits with the same height.
The mating proof separately checks legality, nonempty choices, safety of
the rook, every Black reply and a decreasing White-move bound.

Since 2026-12-05 [QuarterWitness.lean](QuarterWitness.lean) replays all 71
half-moves of a game from Kb1/Rh8 against Ke3, ending with 36.Rf8#, as the
half-board and Knight Follow witnesses do for their methods. The kernel
checks it without a native computation axiom, so 36 is the exact worst case
in the Lean model too. Changing the last move to f6f7 made the kernel reject
the replay.

The [reproduction record](../decisions/krk-quarter-lean-full-2026-11-25.md)
describes the proof at source `b2720ccf`.

On 2026-11-30 the Lean method was brought into line with the instructions as
reworded since then. No permitted move changed.

- **2.3** permits every rook move to a square diagonally next to our king.
- **3.3 Approach** now comes before the king waiting move and has its own
  condition: our king at king distance two from both king shrink targets.
  Both of its moves are permitted without a legality test of their own, so
  the theorem also shows that both are always legal.
- **3.4 King waiting move** follows the opposition wording: out of opposition
  to the square next to the rook, otherwise into opposition.
- **The mating moves** of phase five and of the rare corner start mate, and
  step 1 of that manoeuvre, name only the rank or file the rook moves to.
  Every legal rook move ending there is permitted.

Both theorems were rebuilt with these definitions. The Lean table and moves
were then compared by play, with [compare_reachable.py](compare_reachable.py),
against the graph exported by `krk_daniel --quarter graph`, runtime identity
`db1eaa23ea7883df`: 289,888 pairs with 3,410,808 edges, all 176,672 graph
nodes in a pair, longest line 36, sum of longest lines 4,363,236, no
difference, and all four negative controls reported. These are readings from
one run on an iMac, not recorded measurements. Later that day the program
took over the instructions' labels and the order of rules 3.3 and 3.4,
runtime identity `893b5879864c4c90`; its graph differs only in those labels,
and the comparison by play gives the same figures with no difference.

## KQK Knight Follow

Three theorems, for every legal position of king and queen against king
with White to move. There are 144,508 such positions; the theorem
`legal_start_count` states this number.

- **Mate within 31.** `knight_follow_mates` in
  [KnightFollowTheorem.lean](KnightFollowTheorem.lean): every game in which
  White plays moves the instructions permit and Black plays any legal move
  ends in checkmate within 31 White moves. `wins` has the same meaning as
  for half-board, with the queen in place of the rook: a permitted move must
  be legal, and must mate or leave Black unable to capture the queen and not
  stalemated.
- **No threefold repetition.** `knight_follow_no_threefold` in
  [KnightFollowHistoryTheorem.lean](KnightFollowHistoryTheorem.lean): on one
  game, three visits cannot all have the same pieces and side to move. The
  technique is that of the half-board history proof. The later stage begins
  with a move carrying a continuation to phase three, within phase three
  or in phase four. A game can skip 2.1 and enter that stage directly.
  Within one stage every half-move lowers a height that depends only on the
  pieces, the side to move and the stage, so a position occurs at most once
  per stage.
- **31 is reached.** `knight_follow_attains_31` in
  [KnightFollowWitness.lean](KnightFollowWitness.lean) replays all 61
  half-moves of a game from Ka1/Qh3 against Kc2, ending with 31.Qb7#. It is
  the game printed as a longest defence in the method text, its example PGN
  and the method book. The kernel checks it without a native computation
  axiom. The witness was built on macOS on 2026-12-08: the kernel accepts
  it, and rejects it when its last move is changed from b5b7 to b5b6.

The first two theorems each depend on one `native_decide` axiom, as the
half-board theorems do.

| file | holds |
| --- | --- |
| [KqkChess.lean](KqkChess.lean) | the chess rules for king and queen against king |
| [KnightFollow.lean](KnightFollow.lean) | the method, rules 0.1 to 4.4, as the list of permitted moves in each state |
| [KnightFollowGame.lean](KnightFollowGame.lean) | `wins`, the numbering of states, `sound`, the table and its check |
| [KnightFollowTheorem.lean](KnightFollowTheorem.lean) | the count of starts and the mating theorem |
| [KnightFollowHistory.lean](KnightFollowHistory.lean), [KnightFollowHistoryCertificate.lean](KnightFollowHistoryCertificate.lean), [KnightFollowHistoryTheorem.lean](KnightFollowHistoryTheorem.lean) | the repetition certificate, its run, and the theorem |
| [KnightFollowWitness.lean](KnightFollowWitness.lean) | the 31-move game |
| [KnightFollowStats.lean](KnightFollowStats.lean), [KnightFollowDump.lean](KnightFollowDump.lean) | diagnostics: figures, a longest game, and files for the comparison |
| [compare_reachable.py](compare_reachable.py) | comparison with the project's exported graph, by play and without state labels |

### How the method was written down

[KnightFollow.lean](KnightFollow.lean) was written from
[the instructions](../docs/methods/kqk-knight-follow-method.md) as they
stand at commit `ce12aaf`; the file was last changed on 2026-11-26, for
rule 4.1 as described below. The
session that wrote it had not read the Rust controller for Knight Follow.

A state is a position and one of eight memories: the start, and where the
last rule said to continue (after 1.1, after 1.2, after 1.3 or 1.4, after 2.1
and 2.2, at 3.1, at 4.1). Proceeding to a phase checks its entry condition and otherwise goes on
to the next phase, as the text says.

Where the text leaves a case open, the Lean method supplies no move there,
so the proved theorem shows these cases never arise:

- A prescribed move that is not a legal chess move is not repaired.
- A rule whose condition holds must supply its move; play does not fall
  through to the next rule.
- 2.1, 2.2, 3.4 and 3.5 need a valid quarter cage, and phase four needs a
  target cage.
- Resuming at 1.1 needs a position without a valid quarter cage.
- 3.1 and 4.3 are marked as allowing exactly one move. They supply a move
  only when exactly one fits: 3.1 when the queen can reach exactly one queen
  cage lock square, 4.3 when our king stands on exactly one edge line.
- A move the text calls mate has no continuation.

The Lean method was not adjusted after its first run. It proved the mating
theorem as first written. The first stage split tried for the repetition
certificate passed.

On 2026-11-26 the first sentence of rule 4.1 lost the clause "staying
outside the valid quarter cage". The Lean rule follows: the step along the
support mating square's rank or file is no longer tested against the cage.
All theorems were rebuilt with this rule, and the comparison below was
repeated with the same figures and no difference.

On 2026-11-30 the Lean method took over the playing instructions as fixed
at commit `428b727e`. Unlike the two rook methods, this changes permitted
moves:

- **1.2 Reach the edge:** a queen off the edge moves to any edge square
  that Black's king does not attack. The earlier rule used the king-free
  edge lines.
- **1.3 Go to a corner** and **1.4 Go to another corner** replace the
  earlier 1.3. Both permit any free corner not attacked by Black's king.
- **Phase two** is entered when there is no target cage and the queen is
  not at knight distance. The entry condition no longer names the valid
  quarter cage; 2.1 and 2.2 still need one.
- **Phase four** is 4.1 Mate, 4.2 Approach along a rank or file, 4.3 Walk
  around the queen and 4.4 Approach diagonally. 4.3 replaces the earlier
  test against the valid quarter cage.

The three theorems were rebuilt with this method and hold as stated: mate
within 31, no threefold repetition with the same stage split, and the same
31-move game. The figures changed slightly: the sum of longest lines over
the 144,508 starts is 2,078,284, and 56 starts have the longest line. These
are readings from one run on an iMac, not recorded measurements.

### Comparison with the project's graph

The Lean table and moves are compared with the graph exported by
`kqk_daniel --knight-follow graph`. The program has followed the phase-one
and phase-four rules of 2026-11-28 since 2026-11-30, build identity
`893b5879864c4c90`. Until then it played the earlier rules, and its graph
differed from the Lean method of 2026-11-30 in 96 of 287,568 compared pairs.
The figures below are readings from one run on 2026-11-30, not recorded
measurements. The earlier method and program agreed in the same way on
2026-11-25, build identity `c2ae5cb5aed561e8`: 288,744 pairs, sum 2,078,428,
195,172 graph nodes.

[compare_reachable.py](compare_reachable.py) uses no state labels. It pairs
each legal start of the graph with the Lean start on the same board. A pair
must agree in its move count and its set of White moves and Black replies;
the states after each move and reply form the next pairs.

| | project graph | Lean |
| --- | --- | --- |
| legal starts | 144,508 | 144,508 |
| longest line, White moves | 31 | 31 |
| starts with the longest line | | 56 |
| sum of longest lines over starts | 2,078,284 | 2,078,284 |
| nodes, edges | 195,148 and 1,774,864 | |
| pairs compared | | 288,336, with 2,082,784 edges |
| graph nodes in a pair | | all 195,148 |
| differences | | 0 |

The script ends with negative controls: one move count lowered and one edge
removed, for a start state and for a later state. All four alterations are
reported. Run on the half-board files, the same script compares 313,984
pairs without a difference, the number the label-based half-board script
reports.

### What it does not cover

- Reading the Lean definitions against the instructions is a judgment, and
  only the session that wrote them has done it. The graph comparison
  supports them, but both sides could share a misreading.
- The starred claims of 3.2, 3.3, 4.1, 4.2 and 4.4 are not checked
  separately: those rules name a single destination by construction or by
  the legality test.
- The note that 1.3 and 1.4 are played at most once in total is not checked.
- The other three queen methods are not covered.

## The quarter-board finish, checked again

On 2026-11-25 the session that wrote the Knight Follow proof read
[QuarterFinish.lean](QuarterFinish.lean) and
[QuarterTheorem.lean](QuarterTheorem.lean) against the quarter-board
definitions and phase five, and rebuilt them on Linux. It found nothing to
correct. The quarter cage, the valid cage, the lock squares and the target
cage match the text, and so do 5.R1, 5.R2, 5.F1 and 5.F2. The 16 targets are
the two Black king squares for each of four corners and two directions, for
example Kb3/Rc2 against Kb1 with the finish Rc3, Ka1, Rc1#.

Two alterations in a scratch copy were rejected as they should be. With the
waiting move sent to the other square on its line, 8 of the 16 targets fail.
With the mating move taken along the other line, all 16 fail.

## The files for the original mating proof

| file | holds |
| --- | --- |
| [Chess.lean](Chess.lean) | the chess rules for king and rook against king: legal positions, White's and Black's moves, check, capture of the rook, checkmate |
| [Shared.lean](Shared.lean) | geometry, placement numbering and table checks used across the three proofs |
| [Method.lean](Method.lean) | the method, rules 0.1 to 2.F7 and the trap mate, as the list of permitted moves in each state |
| [Game.lean](Game.lean) | `wins`, the numbering of states, and the theorem `sound` |
| [Table.lean](Table.lean) | the computation of a move count for every state, and the check `certified` |
| [Theorem.lean](Theorem.lean) | the run of the check and the final theorem |
| [Stats.lean](Stats.lean), [Dump.lean](Dump.lean) | diagnostics: figures, and files for the comparison below |
| [compare_with_graph.py](compare_with_graph.py) | comparison with the project's exported graph |
| [Probe.lean](Probe.lean), [Native.lean](Native.lean), [Kernel.lean](Kernel.lean) | the earlier feasibility probe: the count of 175,168 with its own legality test, which no lemma links to `wtmLegal` |

## How the proof works

1. `computeTable` gives every state a number: the White moves needed to
   mate it. How this table is computed needs no trust.
2. `certified` checks the table. For every state numbered 37 or less: the
   number is positive, every permitted move is legal, and every permitted
   move mates or leads, after every Black reply, to a state with a smaller
   number. And every legal start is numbered 37 or less.
3. `sound` is an ordinary Lean proof by induction, checked by the kernel:
   if the check holds, each such state satisfies `wins` with its number.
4. `table_certified` runs the check by `native_decide`. This is the one
   compiler-trusted step.

There are 13 memories for each of the 262,144 piece placements, so the check
runs over 3,407,872 state numbers. The table assigns a number to 555,360 of
them; this includes states no game reaches.

## How the method was written down

[Method.lean](Method.lean) was written from
[the instructions](../docs/methods/krk-half-board-method.md) as they stand
at commit `9eaaf80`. The session that wrote it had not read the Rust
controller. It had seen the controller's state labels in the exported graph,
and it read this directory's earlier notes.

Where the text leaves a case open, the Lean method supplies no move there.
The theorem would then fail for any start that can reach such a case, so
the proved theorem shows these cases never arise:

- A prescribed move that is not a legal chess move is not repaired.
- A rule whose condition holds must supply its move; play does not fall
  through to the next rule.
- Rank play needs a rank cage and file play a file cage, except in the
  trap mate.
- Resuming at 1.1 needs a position without a half cage.
- A move the text calls mate has no continuation.
- Where the text names only the rank or file the rook moves to, every legal
  rook move ending there is permitted.

One shortcut: the file instructions are obtained from the rank instructions
by exchanging files and ranks, and 0.2 from 0.1 in the same way. The written
text gives both directions in full. That they mirror each other was checked
by reading, not inside Lean.

The Lean method was not adjusted after its first run. It proved the theorem
as first written.

It has been changed twice since, each time to follow the text. On 2026-11-28
rule 1.2 became "Reach the edge". On 2026-11-30 it took over the rewording of
that day, at commit `428b727e`; no permitted move changed:

- **0.1 and 0.2, step 1:** to file c or f, or to rank 3 or 6, by the kings'
  edge line.
- **2.R2:** Black's king a knight's move from the rook with one rank between
  them.
- **2.R5:** our king, the rook and Black's king on three neighbouring ranks
  with the rook on the middle one, and Black's king not on rank 1 or rank 8.
- **The trap mate** is the two-move finish after the 2.R5 or 2.F5 check, now
  a section of its own in the text.
- **Rook moves to a named line** (0.1 step 3, 2.R2, 2.R3, 2.R4, 2.R5, 2.R7
  and both steps of the trap mate) are every legal rook move ending on that
  rank or file.

The mating theorem, the repetition theorem and the 37-move witness were
rebuilt with these definitions and hold unchanged.

## Comparison with the project's graph

On 2026-11-28 the Lean table and moves for the adopted rule 1.2 were
compared with the graph exported by `krk_daniel --half graph` from
commit `9bce7c72`, runtime identity `e12c53eb938e0188`. The
[adoption record](../decisions/krk-half-reach-edge-2026-11-28.md)
identifies the Lean source and gives the reproduction steps.

A graph node that is a legal start and is also reached during play has two
Lean states: one for starting there, one for arriving there. Both are
compared. The first version of the comparison checked only the start state
of such nodes; the review found this.

| | project graph | Lean |
| --- | --- | --- |
| legal starts | 175,168 | 175,168 |
| longest line, White moves | 37 | 37 |
| starts with the longest line | | 60 |
| sum of longest lines over starts | mean 18.143610705 | 3,178,180, the same mean |
| nodes, edges | 242,840 and 1,100,320 | |
| nodes with two Lean states | | 71,144 |
| Lean states compared | | 313,984, with 1,405,240 edges |
| states with a different move count | | 0 |
| states with different moves, replies or next states | | 0 |

So the two implementations agree on every reachable state: the same
permitted White moves, the same Black replies, the same next states and
the same move counts.

On 2026-11-30 the comparison was repeated for the Lean method as reworded
that day, against the graph of runtime identity `db1eaa23ea7883df`. Every
figure in the table is the same, by labels and by play, with no difference
and all negative controls reported. This is a reading from one run on an
iMac, not a recorded measurement. Later that day the program took over
the instructions' labels, runtime identity `893b5879864c4c90`; the half-board
graph is unchanged, and the comparison by play again shows no difference.

The comparison ends with negative controls. At node 14 (Ka1, Rb1 against
Kc4; Lean states 5760 and 2102912) it lowers one move count and removes one
edge, for each of the two states. All four alterations are reported as
differences.

## Measurements on one computer

A cloud Linux machine with 4 cores and 16 GB of memory, Lean 4.36.0.

| build | time | peak memory |
| --- | --- | --- |
| `lake build Theorem`, modules compiled first | 24 s | not measured |
| `lake build Theorem`, without compiling the modules first | 1,310 s | 0.6 GB |
| `lake build Kernel`, the count of 175,168 by the kernel alone | 121 s | 13.2 GB |
| `lake build KnightFollowTheorem`, modules compiled first | 58 s | not measured |
| the Knight Follow repetition certificate | 56 s | not measured |
| clean `lake build`, all default targets | 66 s | not measured |

The kernel-only run settles the open question of the earlier probe. The
kernel needed two minutes and 13 GB to evaluate one legality test on
262,144 placements. The full check evaluates move generation and the
method's rules on thirteen times as many state numbers. In this form a
kernel-only proof is out of reach. Other forms may exist; see below.

## What the proof does not cover

- **The step from the prose to Lean.** Agreement with the prose is a
  reading judgment. The review included both the rank and file instructions.
- **Prior history.** The starting position counts as the first occurrence.
  The fifty-move rule cannot apply within 37 White moves from a halfmove
  clock of zero.
- **Castling rights.** Starts in which White may still castle are outside
  the domain.
- **Other variants.** The full-domain theorems cover the three article
  methods. Experimental variants in the program are outside their scope.

The build compiles the Lean modules to a shared library
(`precompileModules`). The earlier 22-minute fallback timing was for
`lake build Theorem` with that line removed. It predates the history and
quarter-board targets.

## Review

Codex reviewed commit `63c1ec4` on 2026-11-25. As it reports:

- It rebuilt the theorem with the same three axioms on Daniel's notebook:
  under Ubuntu through WSL in 44 s, and with native Windows Lean in 72 s.
  Without `precompileModules` the WSL build took 28 minutes.
- It read `Chess.lean`, `Method.lean` and `Game.lean` against the
  instructions, including the written file rules against the mirroring, and
  found no change in the moves available to a player on a reachable board.
- With the bound and theorem changed to 36 in a copy, the build failed at
  `table_certified`.
- The project's repetition check on the exported graph found no third visit
  of a position on one game path, on either player's turn. This comes from
  the graph, not from Lean. It was not repeated in the session that wrote
  the proof.

Its two findings, both corrected in this directory:

- **L1.** The comparison script checked only one of the two Lean states of
  70,496 graph nodes. It now checks both and runs negative controls.
- **L2.** `Chess.lean` said castling cannot occur. It now says positions
  carry no castling rights.

It also noted that no lemma links the probe's count to `wtmLegal`. The
theorem `legal_start_count` now states the count for `wtmLegal` directly.

One review of a development experiment is not confirmation of a finished
proof.

## How to run it

Install Lean's version manager `elan` (<https://lean-lang.org/install/>).
The [lean-toolchain](lean-toolchain) file selects version 4.36.0.

In this directory:

```
lake build
```

builds all three full-domain mating and repetition proofs, the half-board,
quarter-board and Knight Follow sharpness witnesses, and the quarter-board
target-cage theorem. It prints the axiom dependencies of the main results.

```
lake build KnightFollowStats
```

prints the Knight Follow figures and a longest game.
`lake build KnightFollowDump` writes the files for
[compare_reachable.py](compare_reachable.py); the usage is at its top.

```
lake build Stats
```

prints the figures: starts, failing starts, longest line, sum.

```
lake build Dump
```

writes `table.bin` and `edges.txt` for the comparison; the usage is at the
top of [compare_with_graph.py](compare_with_graph.py).

```
lake build Kernel
```

repeats the kernel-only count. It needs about 13 GB of memory.

## Possible next steps

None of these has been decided.

1. Have the Lean chess rules and method read against the instructions
   again, after any change to either.
2. Write the file instructions and 0.2 out in Lean as the text does, and
   let Lean prove they equal the mirrored rank instructions.
3. State the half-board mating theorem over a structure with readable names
   in place of the three square numbers.
4. Try a kernel-only form: for example binary numbers and a table stored as
   a literal, checked in pieces. Whether this fits in memory is unknown.
5. Add lemmas a player would recognise, as in the route below.

## Routes that were considered

1. **Proof by computation.** Give every state a number and let Lean check
   state by state that each permitted move followed by each reply mates or
   reaches a smaller number. This is what was built.
2. **Proof from named lemmas.** State facts a player would recognise, for
   example: phase zero mates in three moves; phase one makes a half cage
   within four White moves; the rook is never captured. Let Lean check each
   over all positions and combine them. This also explains why the method
   works. It is more work, and it needs a simple quantity that always
   decreases; whether one exists for this method is not known.
3. **A written mathematical proof**, formalised line by line. Not cheap.

## Prior work

- Marić, Janičić and Maliković proved a variant of Bratko's KRK strategy
  correct in Isabelle/HOL with the Z3 solver (CADE 2015). Their later paper
  reports, for a deterministic version of the strategy, a bound of 33 White
  moves over the same 175,168 positions, and compares a plain program, a
  constraint solver and a proof assistant:
  <https://arxiv.org/abs/1801.07528>. Their proof follows route 2. Details
  of its size and effort were not verified here.
- Hurd built endgame tables in HOL4 that follow formally from the laws of
  chess: <https://gilith.com/papers/chess.pdf>.
