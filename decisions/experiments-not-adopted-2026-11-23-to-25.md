# Potential improvements to the methods

## Proposals examined on 28 November 2026

### KQK Knight Follow 1.3 — allowing any unattacked edge square

**Decision: keep 1.3 “Go to a corner”.** When 1.3 applies, the queen is
already on an edge and 1.1 cannot build a valid quarter cage. Moving to any
permitted corner guarantees that 1.1 can build the cage after every legal
Black reply. The proposal would also allow the queen to move to another
unattacked edge square, then resume at 1.1.

The idea arose in a practice game with White Kc8/Qb8 against Ke7.
**1.Qh2** works there: after every legal Black reply, **2.Qd2** builds a
valid quarter cage. Two other legal starts show why this cannot be a general
permission.

- **Stalemate.** White Kc3/Qa4 against Kb1, White to move
  (`8/8/8/8/Q7/2K5/8/1k6 w - - 0 1`). The proposed **1.Qa3** lands on
  an unattacked edge square. Black has no legal reply and is not in check.
- **Repetition.** White Ka1/Qh3 against Kc2, White to move
  (`8/8/8/8/8/7Q/2k5/K7 w - - 0 1`). After **1.Qc8 Kb3**, rule 1.1
  still has no cage-building move. The proposal permits **2.Qh3 Kc2**,
  restoring the starting position with White to move. Repeating the line
  gives a third occurrence. Both queen moves change edge lines, so even
  requiring a different edge line would permit this repetition.

### KRK quarter-board — phase one without 1.2, and 2.3 as a two-move manoeuvre

**Decision: keep rule 1.2 and the continuation of 2.3.** Daniel's idea was a
phase one that only connects king and rook, with the cage left to phase two,
and a 2.3 laid out as two moves: step the rook to a square diagonally next
to our king; after Black's reply proceed to phase three if there is a valid
quarter cage, otherwise build one with a guarded rook move.

| Across 175,168 legal starts | Present method | A: Connect to any guarded square | B: A, but not into an invalid cage |
| --- | ---: | ---: | ---: |
| Starts that mate in every line | 175,168 | 174,776 | 175,168 |
| Starts with a line that does not mate | 0 | 392 | 0 |
| Longest game | 36 | 36 | 36 |
| Mean of each start's longest game | 24.9089 | 25.7801 | 25.7722 |

Without 1.2, “Connect” can stalemate. In 72 positions a guarded square puts
the rook diagonally next to a cornered Black king. With White Kc2/Rb4
against Ka1, Rb1+, Rb2 and Rb3 are all guarded; Rb2 is stalemate. The
present 1.2 permits only Rb3. Wherever the stalemating square is in reach, a
square that leaves a valid cage is in reach too, so 1.2 excludes the
stalemate without naming it. Experiment B names it.

With the exclusion every start mates and the longest game stays at 36, but
46,032 starts get a longer longest game and none a shorter one: 37,196 by
one to three moves, 6,460 by four to ten and 2,376 by eleven to twenty-one.
With White Ka1/Rc2 against Ka3 the present method plays Rb2, mate within 14;
the experiment also permits Ra2+, mate within 34. The cage test is not
saved: after a connection without a valid cage, 2.2 asks for the same
guarded cage-building square one move later.

Read as a two-move manoeuvre, 2.3 lacks a second move in eight continuations
of its 9,920. They are one position in its eight board symmetries. After
White Kc1/Rd1 against Ka2, **1.Rd2 Ka1**, no guarded rook move builds a
valid cage: Rb2 and Rc2 stalemate. The present continuation resumes at 2.1
and mates by **2.Rd3 Ka2 3.Re3 Ka1 4.Ra3#**. A manoeuvre would need that
corner test between its steps, and would then say what “Otherwise, continue
with 2.1” says.

Two parts of the idea were adopted on the same day: the open wording of the
step, and a note that 2.3 is played at most once. See the
[project decision](development/project-decisions.md#krk-quarter-board-step-off-the-shared-line-2026-11-28).

The [checker](../tools/checks/krk_quarter_connect_experiment.py) reads the
present graph and the two experiment graphs. The patches
[A](evidence/krk-quarter-connect-experiment-2026-11-28/experiment-a.patch)
and
[B](evidence/krk-quarter-connect-experiment-2026-11-28/experiment-b.patch)
apply to commit `2079f091`, runtime identity `e12c53eb938e0188`; the builds
have identities `e672f8b6b3d36462` and `517df06e4e3aab9e`. The
[result file](evidence/krk-quarter-connect-experiment-2026-11-28/summary.json)
holds the totals. Repetition of positions and the continuation and
exit-state checks were not run for the experiment builds.

## Proposals examined on 27 November 2026

### KQK Knight Follow 3.4 — prefer the diagonal when two Follow moves are available

**Decision: keep either move.** The experiment changes only rule 3.4 when it offers two legal queen destinations at knight distance that keep a valid cage with the same corner. Exactly one move is diagonal. It can be a move back to knight distance after Black has stepped out of it. Phase two, edge inversions and single-choice Follow moves keep their ordinary rules.

| Across 144,508 legal White-to-move starts | Current method | Always choose the diagonal at a 3.4 tie |
| --- | ---: | ---: |
| Maximum White moves to mate | 31 | 25 |
| Mean of each start’s longest permitted game | 14.3828 | 13.1246 |

The preference shortened the longest line from 66,204 starts. The other starts kept their original lengths. This comparison retains every legal Black reply. Removing a White choice can only lower or preserve a start’s worst case.

A player choosing between two moves asks a different question: which of these moves leads to the shorter game **from this position**? Counting the current move and allowing every ordinary continuation thereafter, the diagonal had a shorter longest line in 2,856 choice positions, an equal one in 656 and a longer one in 2,744. With White Ka1/Qf7 against Kh4, Qg6 takes at most nine White moves and Qf5 takes twelve. With White Kd2/Qe4 against Kg1, Qe2 reaches the h1 lock immediately and takes at most four; the diagonal Qf3 takes five. Keeping either move lets a player use the first permitted destination they see. The diagonal preference is neither a playing requirement nor an island-book tip.

### KRK quarter-board 2.3 — could stepping off the shared line introduce a two-step manoeuvre?

**Retain for reference. Keep the current continuation.** Stepping the rook off the rank or file it shares with our king leaves the rook diagonally beside our king. After Black replies, White never needs a second 2.3 step. Across all 1,312 positions where 2.3 applies, the 2,392 permitted rook steps and their legal replies gave three outcomes:

| Position after Black’s reply | Continuations | What White does |
| --- | ---: | --- |
| A valid cage already exists | 1,920 | Proceed to phase three, applying its entry condition. |
| No valid cage; Black’s king is in a corner and the kings are in opposition | 8 | Rule 2.1 calls the corner mating task. |
| No valid cage and no corner opposition | 8,992 | Rule 2.2 can build a valid cage immediately with a guarded rook move. |

For the exceptional case, take White Kc1/Rd1 against Ka2. After **1.Rd2 Ka1** the kings are in corner opposition. An unconditional “then build the cage” would miss the mating task. A two-step presentation would have to include both the early exit and the 2.1 test before the build. The existing wording already does that by resuming at 2.1. [Current phase two](../docs/methods/krk-quarter-board-method.md#phase-two-build-a-valid-quarter-cage)

### Consistent valid-cage wording for KRK quarter-board

**Wording decision, 2026-11-28.** Knight Follow already uses “build a valid quarter cage” and “there is no valid quarter cage” in its phase one. The parallel changes belong to the rook method.

| Location in KRK quarter-board | Proposed wording |
| --- | --- |
| Phase two heading | **Phase two: build a valid quarter cage** |
| Phase two entry | **Enter if:** there is no valid quarter cage. |
| Rule 1.2 heading | **Build a valid quarter cage.** |
| Rule 2.2 heading | **Build a valid quarter cage.** |

On 2026-11-28 Daniel gave rule 1.2 the heading “Connect with a valid quarter cage” instead; see the [project decision](development/project-decisions.md#krk-quarter-board-rule-12-connects-2026-11-28). Daniel adopted the other three rows. The phase-two entry covers the same positions and 2.2 permits the same rook moves.

The new entry covers both cases in the earlier wording: no cage at all or an invalid cage. Keep the operative 1.2 condition that the rook moves to a square guarded by our king and leaves a valid cage. A cage may already exist before the move: in the companion’s **1.Rb5+ Kc2 2.Rb4**, the move connects the pieces and reduces an existing cage. The heading must not add a requirement that the cage be newly created. [KRK quarter-board instructions](../docs/methods/krk-quarter-board-method.md#playing-instructions) · [Knight Follow wording](../docs/methods/kqk-knight-follow-method.md#phase-one-build-a-valid-quarter-cage)

### KRK quarter-board 1.4 — prepare only on an adjacent file or rank

The related proposal would exclude preparations on our king’s own file or rank unless the destination also qualifies by the other coordinate. Whenever a retained preparation reaches 1.3 after Black replies, a diagonally adjacent connection is available (149,736 continuations). But in 12 of the 73,248 positions reaching 1.4 the proposed restriction leaves no move. With White Ka1/Rd3 against Kc2, Black attacks both b3 and d2. The current rule permits **1.Ra3 Kc1 2.Ra2**. A preference for an adjacent line would need a fallback to the present rule; this remains an experiment.

### Reproducing the November 27 checks

The [checker](../tools/checks/follow_and_rook_preparation.py) at commit `04f21cc2` reads two unmodified production graphs from source commit `bda70d2a`, runtime identity `c2ae5cb5aed561e8`. The variant is the checker’s edge filter. It recomputes longest continuations in increasing order of the original node values. The rook check follows every edge from 1.4 or 2.3 to the rule actually selected after Black’s reply. The [result file](evidence/follow-and-rook-preparation-2026-11-27/summary.json) includes both graph hashes and exact totals.

From the repository root on Linux or WSL, using a separate build directory:

```sh
cargo build --locked --release --bins --target-dir target/wsl-tests
target/wsl-tests/release/kqk_daniel --knight-follow graph > target/knight-follow.tsv
target/wsl-tests/release/krk_daniel --quarter graph > target/krk-quarter.tsv
python3 tools/checks/follow_and_rook_preparation.py target/knight-follow.tsv target/krk-quarter.tsv
```

## Earlier experiments, 23–25 November 2026

Between 2026-11-23 and 2026-11-25 Daniel asked a series of design questions
about the three article methods, most of them about KQK Knight Follow. Claude
measured each proposal on a patched build or on the exported graph. Two
changes were adopted and have their own records: the
[single support mating square](kqk-knight-follow-support-square-2026-11-23.md)
and [phase zero with the new phase two](kqk-knight-follow-establish-knight-distance-2026-11-25.md).
This record keeps the measurements of everything that was **not** adopted,
the structural facts counted on the way, and the questions that are still
open. No instruction and no controller follows from it.

None of this is an independent instruction-first review, and none of it
counts towards the two independent AI reviews of the publication gate.

All figures are in White moves over every legal start with White to move and
the halfmove clock at zero. "Longest" is the longest game over every
permitted White move and every legal Black reply; "mean" is the mean of each
start's longest game.

## Which method each experiment was measured against

Knight Follow changed three times in these days, so the baselines differ.

| Baseline | Commit | Runtime source identity | Longest | Mean |
| --- | --- | --- | ---: | ---: |
| Knight Follow before 2026-11-23 | `f17b3a26`, `73554d8a` | `f22ca3c8c77ccf8d` | 32 | 14.7251 |
| Knight Follow with the single support mating square | `9e03d172`, `70a9ac13` | `b3b10fc94a20f447` | 31 | 14.0477 |
| Knight Follow today | `b18c7811` | `c2ae5cb5aed561e8` | 31 | 14.3828 |
| KRK quarter-board, unchanged through all three | | | 36 | 24.9089 |
| KRK half-board, unchanged through all three | | | 37 | 18.1436 |

A Knight Follow figure below describes the baseline named in its section.
It does not carry over to today's method without a new measurement.

## Experiment builds

Each experiment is a base commit plus a patch in
[the evidence folder](evidence/experiments-2026-11-23-to-25/). The patches
add environment switches; with every switch unset the program plays its base
method.

| Patch | Base commit | Identity of base plus patch | Recorded at the time |
| --- | --- | --- | --- |
| `free-rule-choices/experiment-switches.patch` | `73554d8a` | `83a3042e07599886` | not recorded |
| `support-square-and-line-priority/experiment.patch` | `f17b3a26` | `8fd74ae08c2842f9` | not recorded |
| `inversion/experiment-switches.patch` | `f17b3a26` | `8e0b12a03f07f1f7` | `0874c3590ab0a05e` |
| `crossing/experiment-switches.patch` | `f17b3a26` | `e76d697963a0a20e` | `cc96ba56c9472715` |
| `phase-two-readings/experiment-switch.patch` | `70a9ac13` | `438ea4a5d5efde1e` | `438ea4a5d5efde1e` |

The two identities that differ are explained: the working copy of
2026-11-23 and 2026-11-24 still held the half-board switches of the scan.
Applying the half-board part of the scan patch together with the inversion
patch gives `0874c3590ab0a05e`, and together with the crossing patch
`cc96ba56c9472715`. The half-board switches do not touch the queen program.

On 2026-11-26 all five programs were rebuilt from base commit and patch
alone, on macOS, and the measurements were run again. Every figure in this
record that the scripts print was reproduced, with one exception noted under
the half-board scan. The output is in
`evidence/experiments-2026-11-23-to-25/remeasurement-2026-11-26.txt`.

## Scan of the free choices, 2026-11-23

Question: does any of the three methods contain an instruction that a simple
rewording would make shorter? Measured on the baseline before 2026-11-23.

Result in short:

1. One fixed instruction was simply worse than an equally simple one: the
   Knight Follow support mating square. It is adopted since.
2. The methods say "any" or "either" in several rules, and the published
   figures count the worst permitted choice. A one-line tie-break in those
   rules would shorten the figures: about 3.5 moves in Knight Follow, 4.1 in
   the quarter-board method and 1.3 in the half-board method. These freedoms
   are recorded decisions, not slips.
3. Every simple change to a forced rule made play longer or lost the mating
   guarantee.

A tie-break only removes permitted moves, so every remaining game is one the
method already allows and no start can get longer.

### KQK Knight Follow, against longest 32, mean 14.7251

Rule numbers are those of the baseline: 1.1 build, 3.4 restore, 3.5 follow,
3.6 king waiting move.

| Change | Longest | Mean | Starts shorter | Starts longer |
| --- | ---: | ---: | ---: | ---: |
| 4.1: king to the inner square (adopted since) | 31 | 14.0477 | 99,780 | 1,888 |
| 1.1: build the smallest valid quarter cage | 32 | 12.0371 | 59,840 | 0 |
| 3.4: of several restoring squares, the smaller cage | 25 | 13.2061 | 72,472 | 0 |
| 3.4: the diagonal queen move if there is one | 25 | 13.2228 | | 0 |
| 3.6: king step next to the queen | 32 | 14.2629 | 37,080 | 0 |
| 1.1 and 3.4 together | 24 | 11.1797 | 87,684 | 0 |
| 1.1, 3.4 and inner square | 24 | 10.8114 | 118,772 | 1,528 |
| 1.1, 3.4, inner square and 3.6 | 24 | 10.6834 | 121,396 | 1,304 |
| Best permitted pick in every free rule | 24 | 10.5551 | | 0 |

Dropping the single shrink of phase two loses the guarantee from 39,476
starts.

Against exact play (queen: longest 10, mean 5.6167) the method's longest
games lose 9.11 moves per start: following 3.18, restoring 2.69, king waits
1.30, king walk 0.75, building 0.64, shrinking 0.52.

### KRK quarter-board, against longest 36, mean 24.9089

| Change | Longest | Mean |
| --- | ---: | ---: |
| 1.4: prepare on the square whose rank and file enclose Black in the smallest rectangle | 36 | 22.6891 |
| 1.2 and 2.2: build the smallest valid quarter cage | 36 | 24.4623 |
| 1.3: connect with the shortest rook move | 35 | 24.2167 |
| 2.3: step the rook towards the board centre | 36 | 24.5559 |
| 3.4: king onto the short side of the cage | 36 | 24.4430 |
| 1.4 with 1.2 and 2.2 | 36 | 21.8244 |
| All five | 35 | 20.8421 |
| Best permitted pick in every free rule | 34 | 20.4927 |

"Smallest rectangle" in 1.4 counts the rectangle between the rook's new
square and the corner on Black's side; a square on Black's rank or file
counts as largest. Our king may still be inside it. "Short side" in 3.4:
onto the rook's file if the cage has no more ranks than files, otherwise
onto the rook's rank. These rows are graph calculations and were not built
into the program. The working note also gave the starts that get shorter
(58,972 for 1.4 alone, 91,136 for 1.4 with 1.2 and 2.2, 132,912 for all
five); the scripts do not print them and they were not counted again.

Against exact play (rook: longest 16, mean 9.8648) the method's longest
games lose 15.04 moves per start. The finish is tight: the rules of phases
four and five together lose 0.17. The loss sits in phase three: the rook
step of the two-move shrink 7.36 moves per start, of which its king step
wins 1.19 back, 3.1 3.61 and 3.4 1.49. That is the design of the method, not
its wording.

### KRK half-board, against longest 37, mean 18.1436

| Change | Longest | Mean | Starts shorter |
| --- | ---: | ---: | ---: |
| 1.1: of the two smallest cages, the one with the smaller depth | 37 | 17.2702 | 18,456 |
| Direction when both cages exist: the smaller depth | 37 | 17.7641 | 8,832 |
| Both | 37 | 16.8906 | 27,288 |
| Best permitted pick in every free rule | 37 | 16.7087 | |

Changes to forced rules, each as a program experiment:

| Change | Outcome |
| --- | --- |
| King approach square on our king's side instead of by Black's half of the board | Longer: longest 49, mean 22.5233 |
| Evade (2.R3, 2.F3) only when our king does not guard the rook | 63,864 starts no longer mate |
| With Black on the a- or h-file, approach square on file c or f | 512 starts still mate |
| Tighten onto a square our king guards | Never arises; the graph is unchanged |

The working note gave 63,868 for the second row. The count of 2026-11-26
uses `worst.py`, which counts a stalemating move as mate; the difference of
four starts was not examined.

Against exact play the half-board method loses 8.28 moves per start: the run
to the far edge when the tightening square is attacked (2.R2, 2.F2) 3.21,
tightening 2.04, the opposition check 1.35, evading 1.33, building 0.89.
The rook waiting moves lose 0.09, and the king approach wins 0.75 back.

### Not proposed

"Play every mate in one" would save 0.79 moves in Knight Follow (0.69 of it
was the support square), 0.10 in the quarter-board method and 0.05 in the
half-board method. It asks the player to search for mates, which the methods
avoid on purpose.

### Open

Daniel has not decided whether the free rules of the two rook methods get a
tie-break. [TASKS.md](../TASKS.md) tracks that decision. The November 27 check above resolves the diagonal Follow proposal on the revised Knight Follow rules. Other November 23 Knight Follow measurements apply to their recorded baseline.

## Support mating square and one-line priority, 2026-11-23

Measured against longest 32, mean 14.7251. The inner square was adopted; the
other rows were not.

| King's support square | Longest | Mean | Shorter | Equal | Longer |
| --- | ---: | ---: | ---: | ---: | ---: |
| Inner square only (adopted) | 31 | 14.0477 | 99,780 | 42,840 | 1,888 |
| Nearer of the two | 31 | 14.0346 | 99,780 | 44,728 | 0 |
| Nearest of the old three | 31 | 14.0308 | 100,324 | 44,184 | 0 |

Offering a choice of squares gains another hundredth of a move and removes
the 1,888 longer starts, at the price of a second square to know.

The one-line priority is the proposal in the
[direct-line record](kqk-knight-follow-direct-line-and-waits.md): in phase
three, take a valid one-line quarter cage when a safe queen move makes one,
and then stay on its wall. Two rows there agree with the first two below.

| Procedure | Longest | Mean | Shorter | Equal | Longer |
| --- | ---: | ---: | ---: | ---: | ---: |
| Priority before 3.1 | 29 | 14.4996 | 44,480 | 58,264 | 41,764 |
| Priority after 3.3, before 3.4 | 29 | 14.4996 | 44,480 | 58,264 | 41,764 |
| Build only where the king would wait | 30 | 14.0986 | 38,988 | 104,232 | 1,288 |
| Priority and inner square | 28 | 13.7940 | 80,624 | 35,952 | 27,932 |
| Build only where the king would wait, and inner square | 29 | 13.3663 | 115,572 | 25,768 | 3,168 |

The place of the priority in the rule order makes no difference. "Build only
where the king would wait" replaces the king waiting move and has no
priority over the queen's ordinary moves. With priority the changes range
from nine moves shorter to eight longer; taking the line early commits to
the far corner of that edge, where the inversion would have chosen the
nearer one. The proposal adds four rules and does not replace the
explanation of the chase.

## Play without the edge inversions, 2026-11-23

Rules 3.2 and 3.3 switched off, measured against longest 31, mean 14.0477.

| Without inversion | Starts |
| --- | ---: |
| Mate guaranteed for every permitted White choice | 94,016 |
| Mate only if White chooses well among the permitted moves | 26,548 |
| Black can avoid mate against every permitted White choice | 23,944 |

So 50,492 of 144,508 starts lose the guarantee. One loop, from White Kd2,
Qa4 against Black Kb6: 1.Kc2 Kc5 2.Qb3 Kd4 3.Kd2 Kc5 4.Qa4 Kb6, and the
position is back with White to move. For today's method the count is
53,252; the
[adoption record](kqk-knight-follow-establish-knight-distance-2026-11-25.md)
has that measurement, and the method book quotes it.

Counted on the same baseline: once the valid quarter cage is built, the
total of its files and ranks never rises.

| Rule | Total falls | Total equal | Total rises |
| --- | ---: | ---: | ---: |
| 1.1 Build, from an invalid quarter cage | 24 | 0 | 5,640 |
| 2.1 Shrink | 61,296 | 5,280 | 0 |
| 3.1 Corner finish | 1,400 | 0 | 0 |
| 3.2 and 3.3 Invert | 4,344 | 0 | 0 |
| 3.4 Restore knight distance | 24,056 | 0 | 0 |
| 3.5 Follow | 0 | 11,816 | 0 |
| 3.6 King waiting move | 0 | 5,264 | 0 |
| 4.1 King to the support mating square | 0 | 2,520 | 0 |
| 4.2 Mate | 16 | 0 | 0 |

Every inversion changes the cage corner, lowers the total by 3 or by 5 and
saves between 6 and 35 squares. The number of squares can rise on a follow:
White Ka1, Qb2 against Black Kd1, 3.5 plays Qc3, from seven files and two
ranks to six files and three ranks.

Daniel decided on 2026-11-23 that the book explains only why the inversion
is necessary, with the loop above, and not that it shrinks the cage.

## The chase to the lock square, 2026-11-23

Facts counted for a chapter of the Knight Follow book that proved in three
steps that the queen reaches a lock square. Daniel decided on 2026-11-23
that the proof does not belong in a book for playing; the chapter is in the
book at commit `e37a7ebc`. The argument is that of the
[development proof](kqk-knight-follow-chase-proof.md) with one measure, the
cage total: files plus ranks of the quarter cage, walls included. At knight
distance it equals 5 plus Black's file-plus-rank distance to the cage corner
(45,480 of 45,480 cases).

Counted on the graph with identity `b3b10fc94a20f447`, phase three only:

| Rule | Change of the cage total |
| --- | --- |
| 3.1 Corner finish | −1 (768), −2 (632) |
| 3.2 and 3.3 Invert | −3 (2,424), −5 (1,920) |
| 3.4 Restore | −1 (8,200), −2 (14,712), −3 (1,144) |
| 3.5 Follow | 0 (11,816); every follow is one diagonal step |
| 3.6 King waiting move | 0 (5,264); the queen is already at knight distance |

- Black's replies at knight distance: one straight step nearer the corner
  (34,440 edges), one diagonal step nearer (27,616), or a diagonal step that
  keeps the distance and knight distance (36,464). No other reply occurs.
- Runs of follows and king waits: the longest has 10 White moves and no run
  has more than one king wait. Two follows in a row go the same way (21,552
  pairs); a follow after a king wait is reversed (9,888).
- The cage total in the chase is between 6 and 15. Every queen on a lock
  square has total 6. With total 6 the queen is on a lock square (3,592
  edges) or on the square between the two; from there the next follow locks
  (2,496), or one king wait and then the follow (192).
- The longest chase has 23 White moves, for example from White Ka1, Qg2
  against Black Ke3.

Daniel's proposal to prove only the arrival at a one-line quarter cage does
not hold for the adopted rules: with White Ka1, Qb2 against Black Kd1 the
follow Qc3 widens a one-rank cage to two ranks.

## Crossing Black's file or rank when the cage shrinks, 2026-11-24

Question: may a restore or a follow also cross the file or rank of Black's
king, from any square, whenever the move keeps a valid quarter cage and the
cage gets smaller? Measured against longest 31, mean 14.0477. "Smaller" in
squares and as files plus ranks gives the same figures.

| | Baseline | Crossing allowed | Crossing required |
| --- | ---: | ---: | ---: |
| Starts guaranteed to mate | 144,508 | 144,508 | 144,508 |
| Longest | 31 | 39 | 32 |
| Mean | 14.05 | 17.02 | 14.91 |
| Starts that get shorter | | 784 | 18,672 |
| Starts that get longer | | 80,988 | 57,516 |
| Longest if White picks its best permitted move | 24 | 22 | 29 |
| Mean if White picks its best permitted move | 10.22 | 9.98 | 11.28 |

The method still always mates and gets longer in both readings. A crossing
is sometimes the better move and often the worse one, and the condition "the
cage gets smaller" does not tell the two apart.

Example, White Ka1, Qc2 against Black Kd4, White to move, cage corner h8 with
42 squares:

| Move | Cage after the move | Baseline | Allowed | Required |
| --- | --- | ---: | ---: | ---: |
| Qb3, follow with the same corner | corner h8, 42 squares | 20 | 34 | not permitted |
| Qc6, crosses Black's rank | corner h1, 36 squares | not permitted | 29 | 23 |
| Qe2, crosses Black's file | corner a8, 35 squares | not permitted | 32 | 27 |

## Readings of phase two, 2026-11-24 and 2026-11-25

The discussion that ended in today's phase two started from a game in which
Daniel built the cage at knight distance and then followed instead of
shrinking. Sixteen readings were measured against longest 31, mean 14.0477,
where phase two was one largest shrink.

| Reading | What it changes | Starts guaranteed | Longest | Mean | Shorter | Longer |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| A | after 1.1, phase three if at knight distance after White's move | 144,508 | 31 | 14.063 | 1,056 | 2,400 |
| B | the same, after Black's reply | 144,508 | 31 | 14.077 | 2,024 | 5,740 |
| C | the same, at every entry to phase two | 144,508 | 31 | 14.078 | 2,216 | 6,236 |
| No phase two | | 105,032 | | | | |
| D | the shrink only when knight distance is out of reach | 144,508 | 31 | 14.324 | 9,776 | 26,400 |
| E | the shrink inside phase three; 3.1 only if a lock square is in reach | 144,508 | 29 | 13.573 | 47,000 | 18,784 |
| G | a move to an adjacent rank or file, one-move phase two | 127,352 | | | | |
| H | the same inside phase three; condition on 3.1 as in E | 144,508 | 31 | 14.359 | 10,088 | 28,696 |
| I | as G, a diagonal move first | 133,348 | | | | |
| J | adjacent rank or file, phase two repeated while knight distance is out of reach | 144,508 | 31 | 14.394 | 10,088 | 33,016 |
| K | repeated with no condition on knight distance | 58,924 | | | | |
| L | J, no phase two while a target cage is on the board | 144,508 | 31 | 14.386 | 10,088 | 32,576 |
| M | L, the two-by-two block not a valid quarter cage | 144,500 | 31 | | | |
| N | baseline, the two-by-two block not a valid quarter cage | 144,500 | 31 | | | |
| O | M with the two-by-two mate as first rule of phase one | 144,508 | 31 | 14.385 | 10,152 | 32,576 |
| P | L with the two-by-two mate as first rule | 144,508 | 31 | 14.385 | 10,152 | 32,576 |

There is no reading F. Today's method is reading O with the corner mate
moved into a phase zero of its own. Phase zero is checked before any phase
is chosen, so it also applies when a valid quarter cage is already on the
board: 192 starts instead of 72, mean 14.3828.

Why the failing readings fail, each with its position, is in the
[adoption record](kqk-knight-follow-establish-knight-distance-2026-11-25.md)
under "What was tried and not adopted". Further counts:

- E is the shortest reading but keeps the comparison of cage sizes, and the
  shrink is then played up to three times in a game.
- In M and N eight starts lose the guarantee, two for each corner. White
  Kc1, Qc2 against Black Ka1: without 1.Qb2 mate, the rule that reaches a
  king-free edge line permits 1.Qh2, stalemate. `worst.py` counts a
  stalemating move as mate and reports these starts as guaranteed; the eight
  were counted with python-chess.
- A diagonal queen move does not always tighten more: of 10,168 positions
  with both a diagonal move and a move along a rank or file to an adjacent
  line, a move along a rank or file gives the smaller cage in 5,504.
- In L, 520 starts are shorter than in J and none is longer. In L a
  phase-two move can still mate later in a game, as in White Kc1, Qf1
  against Black Ka2: 1.Qb5 Ka1 2.Qb2 mate. 72 such mating states are reached
  after one White move and one reply from a start without a mate in one.
  Reading O has none.

### How much mate recognition on move one

Two opening rules were compared on reading O (Codex, 2026-11-25).

| Once-only opening rule | Starts supplying a move | Longest | Mean |
| --- | ---: | ---: | ---: |
| Guarded queen diagonally next to the cornered king (adopted) | 192 | 31 | 14.382788496 |
| Any legal mate in one | 2,448 | 31 | 14.308328951 |

In 328 legal starts every immediate mate uses an edge-line pattern with
offset kings away from a corner, which a player would have to recognise
under the universal rule. The single corner pattern needs one square to be
inspected, and only when Black's king is in a corner.

## Why the rook methods work, 2026-11-23

Facts counted for a chapter "why the method always works" in each KRK island
book. Daniel decided on 2026-11-23 that the two books do not carry this
explanation; the chapters are in the books at commit `06e1c68a`. The facts
were counted again on 2026-11-26 on today's graphs (runtime source identity
`c2ae5cb5aed561e8`) with the same results.

### KRK half-board: the depth of the cage

The depth never rises, it cannot stay the same for more than twelve White
moves, and at depth two the opposition check is mate. Rank play; file play
is the mirror image.

| Rule | Depth after White's move and Black's reply |
| --- | --- |
| 2.R1 Tighten | falls (140,732 edges) |
| 2.R2 Tightening square attacked | same (41,844) |
| 2.R3 Evade rook | same (35,404) |
| 2.R4 Check in king opposition | falls (2,280) or mate (164) |
| 2.R5 Check with mate trap | falls (1,080), or Black comes forward (440) and the manoeuvre mates |
| 2.R6 King approach | same (92,764) |
| 2.R7 Rook waiting move | same (3,008) |

- With Black's king away from the fence only 2.R1 or 2.R2 is played, and
  2.R2 only when it is exactly two ranks from the fence.
- At one depth: at most 12 White moves, among them at most 9 king steps, at
  most 5 king steps below the approach rank, at most 3 slides and evades
  together and at most 1 rook waiting move.
- After the rook waiting move Black's reply is in front of our king (then
  2.R4), back (then 2.R1) or away along the fence (then 2.R6).
- At depth two, 2.R4 is mate in all 164 cases.
- Phase one takes at most 4 White moves, phase zero 3, a whole game 37.

No single simple quantity falls with every move pair at one depth: the
rook's slides away from an attack give Black free moves, and the approach
square changes sides when Black's king crosses between the d-file and the
e-file. The bound of twelve is a count, not an argument.

### KRK quarter-board: the size of the cage

The cage never grows, a rook cut comes at least every four White moves until
Black has one line left, on one line both pieces reach their lock squares,
and from there mate takes at most two moves.

- 3.1 always makes a smaller valid cage (32,080 edges). The two-move shrink
  3.2, 3.2(2) always restores a smaller cage with the same corner and cuts
  exactly one line (28,368).
- In phase three our king stands on one of five squares next to the rook.
  3.4 is played only from the diagonal square away from the corner. 3.3 is
  played only with Black's king diagonally next to the rook (1,440 of
  1,440).
- After 3.4 comes 3.1, 3.2 or 3.3; after 3.3 comes 3.1 or 3.2. At most 3
  White moves pass in phase three before a rook cut.
- Phase three takes at most 30 White moves, phase four at most 12, phase
  five at most 2, phases one and two together at most 6, a whole game 36.
- Phase four: 4.R1 and 4.F1 always cut 1 or 2 squares; after the backward
  step 4.R3 or 4.F3 Black has exactly one reply (40 of 40) and the rook cuts
  next; at most 3 king moves pass between two rook cuts.

## Reproduction

For a patched build, export the base commit into a separate folder, apply
the patch with `patch -p1`, run `cargo build --release` and check
`kqk_daniel --knight-follow build-id` against the table above. Export graphs
with `kqk_daniel --knight-follow graph`, `krk_daniel --quarter graph` and
`krk_daniel --half graph`, with the switches set in the environment. The
scripts need Python 3 and, where they check legality, python-chess. All
paths below are in `evidence/experiments-2026-11-23-to-25/`.

| Folder | Switches and scripts |
| --- | --- |
| `free-rule-choices/` | `KF_BUILD`, `KF_RESTORE`, `KF_WAIT`, `KF_SUPPORT`, `KF_NOSHRINK`, `KF_LINE`, `KH_SIDE`, `KH_EVADE`, `KH_EDGE`, `KH_TIGHT`, each set to 1. `kf_pref.py`, `kf_pref2.py`, `q_pref.py`, `q_pref2.py` and `h_pref.py` take the unpatched graph and compute the tie-breaks; `choice.py` the best permitted pick; `scan.py` and `potential.py` the one-move lookahead; `dtm.py` and `account.py` the exact distances and the loss per rule. |
| `support-square-and-line-priority/` | `KF_SUPPORT`: 1 inner square, 4 nearer of the two, 5 nearest of three. `KF_LINE`: 2 priority before 3.1, 3 before 3.4, 4 build only where the king would wait. `values.py <first graph> <graph> ...` pairs every start with the first graph; `verify.py` replays a graph with python-chess. |
| `inversion/` | `KF_SUPPORT=1 KF_NOINVERT=1`. `worst.py` counts the starts guaranteed to mate, `loop.py` the starts White can still win by choosing well, `sums.py` the files-plus-ranks table on the unpatched graph. |
| `chase/` | `chase.py` and `six.py` on the graph with identity `b3b10fc94a20f447`. |
| `crossing/` | `KF_SUPPORT=1` with `KF_CROSS`: 1 allowed, smaller in squares; 2 allowed, smaller in files plus ranks; 3 and 4 the same with crossing required. `cross.py <baseline graph> <experiment graph>`, `look.py <graph> <FEN> ...`. |
| `phase-two-readings/` | `KF_SKIP`: 1 A, 2 B, 3 C, 4 no phase two, 5 D, 6 E, 7 G, 8 H, 9 I, 10 J, 11 K, 12 L, 13 M, 14 N, 15 O, 16 P. `stuck.py`, `diag.py`, `exits.py` and `shrinks.py` give the counts of the single readings. `stalemate_lines.py`, added on 2026-11-26, counts the starts of M and N with a line into stalemate. `cross.py` cannot pair the graphs of J, L, O and P with the baseline; `values.py` does. |
| `opening-mate/` | `verify.py <graph of L> <graph of O>`. |
| `krk-structure/` | `half_depth.py`, `half_facts.py` and `half_table.py` on the half-board graph; `quarter_phases.py`, `quarter_cycle.py` and `quarter_squares.py` on the quarter-board graph. |

Limits: the figures of the readings come from the patched builds, not from
an implementation of drafted instructions, and no variant here has had an
instruction-first review. No repetition check was run on the experiment
graphs beyond what `worst.py` does, which treats any return to a state on
the current line as no mate.
