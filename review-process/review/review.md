# KRK half-board rule 1.2 as adopted, and the proposed KRK quarter-board wording

Review by Claude Code, 28 November 2026.

Checked at commit `2079f09144f3e7c3b83c1c6c9cf46e6a5e2cd0a7`, runtime source
identity `e12c53eb938e0188`. Three checkers beside this file were written
from the method documents, not from the program:
[half_board_phase_one_check.py](half_board_phase_one_check.py),
[tightening_square_check.py](tightening_square_check.py) and
[krk_quarter_valid_cage_wording.py](../../tools/checks/krk_quarter_valid_cage_wording.py). This is a
development check by an assistant that knows the code. It is not one of the
two independent AI reviews of the publication gate.

Two things were checked:

- **KRK half-board:** the adopted rule 1.2 “Reach the edge” and the adopted
  sentences of 2.R2 and 2.F2.
- **KRK quarter-board:** the wording proposal in `TASKS.md`, phase-two
  heading and entry and the headings of 1.2 and 2.2
  ([candidate wording](../../decisions/experiments-not-adopted-2026-11-23-to-25.md#consistent-valid-cage-wording-for-krk-quarter-board)).
  Nothing of it is adopted.
- **Added later the same day:** Daniel's experiment of a phase one without
  rule 1.2 and of 2.3 as a two-move manoeuvre, in
  [its own section](#experiment-phase-one-without-12-and-23-as-a-two-move-manoeuvre).

## Verdict

**KRK half-board.** Instructions, program and Lean model agree. Every figure
of the [adoption record](../../decisions/krk-half-reach-edge-2026-11-28.md)
was reproduced. No playing rule needs a correction. Six follow-ups are
listed [below](#half-board-follow-ups); the first matters before readers are
sent to the book.

**KRK quarter-board.** Three of the four proposed changes are good. The
heading proposed for 1.2, “Build a valid quarter cage”, is wrong for 78% of
the moves of that rule: a valid quarter cage is already there. See
[the counts](#rule-12-does-not-build).

## KRK half-board: rule 1.2 “Reach the edge”

> **1.2 Reach the edge.** If the rook is off the edge, move it to any edge
> square that Black's king does not attack - Then after any Black move,
> continue with 1.1.

### The document against the program

My model reads rules 1.1 to 1.4 in order. Compared at every position where
the program is in phase one:

| | |
| --- | ---: |
| Positions in phase one | 87,312 |
| Rule and set of moves differ from the program | 0 |
| 1.1 played | 82,404 |
| 1.2 played | 2,504 |
| 1.3 played | 2,072 |
| 1.4 played | 332 |
| A rule applies but supplies no move | 0 |
| 1.1 moves with Black's reply: a half cage afterwards, play in phase two | 408,424 of 408,424 |
| 1.2, 1.3, 1.4 moves with Black's reply: play resumes in phase one | 55,984 of 55,984 |
| A phase-one position in which a half cage already exists | 0 |
| Legal starts beginning in phase zero, one, two | 56, 87,312, 87,800 |

Phase one takes at most four White moves, as the explanation says: one move
from 82,404 positions, two from 2,884, three from 1,520, four from 504.

### The rule always has a move

Rule 1.2 says “if the rook is off the edge, move it”. It names no second
condition, so an unattacked edge square must always be in reach. It is, on
every legal placement and not only on reached ones:

| Rook off the edge, of 175,168 legal placements | 98,760 |
| --- | ---: |
| Unattacked edge squares in reach: one | 176 |
| two | 5,644 |
| three | 39,832 |
| four | 53,108 |
| none | 0 |

The program would pass on to 1.3 if there were none; the Lean model would
not. The count shows the two cannot differ.

### What changed in play

The two rules were compared position by position, from the graph of commit
`9070c02e` (identity `c2ae5cb5aed561e8`) and the present graph.

| Phase-one positions | 87,312 |
| --- | ---: |
| Same rule and same moves | 86,500 |
| Rook in the interior: earlier moves stay, destinations are added | 452 |
| Rook on an edge line that holds a king: earlier 1.2, now 1.3 | 360 |

One position of each kind, White to move, with the longest game counting
the move:

| White | Black | Earlier rule | Adopted rule |
| --- | --- | --- | --- |
| Ka1, Rd3 | Kc2 | 1.2: Rd8 (37), Rh3 (37) | 1.2: Ra3 (37), Rd8 (37), Rh3 (37) |
| Ka1, Rc1 | Kb3 | 1.2: Rc8 (37), Rh1 (37) | 1.3: Rh1 (37) |

In the 452 positions 480 destinations are added. None of them is shorter
than every earlier move. In 56 positions an added move is longer than every
earlier move; the document's own example is one: White Kc1, Rb3 against Ke2
permits Ra3 (27), Rb8 (34), Rh3 (27) and now Rb1 (35). In the 360 positions
one move each is no longer permitted, the one that was not a corner move.

So the adopted rule is simpler to read and costs nothing in the guarantee.
It does not make play faster.

### Figures of the adoption record

| Figure | Record | Reproduced |
| --- | --- | --- |
| Mating starts, longest game, starts at 37 | 175,168, 37, 60 | the same, both rules |
| Sum of longest games | 3,178,180 | the same, both rules |
| Starts with the same bound | 175,064 | 175,064 |
| Shorter by 5, 2, 1 | 8, 8, 32 | 8, 8, 32 |
| Longer by 1, 2 | 24, 32 | 24, 32 |
| Ka1, Rc6 against Kb3: Ra6, Rc1, Rc8, Rh6 | 37, 37, 37, 36 | the same |
| Lean states and edges compared, differences | 313,984, 1,405,240, 0 | the same; 4 of 4 negative controls reported |

`lake build Theorem HistoryTheorem HalfWitness Dump` built here in 32
seconds; the mating theorem, the repetition theorem and the 37-move witness
compiled. Nine live checks passed in a clean worktree of the commit:
continuations, rule forms, unused definitions, move-choice markers, the
optional optimization, the example games, exit state, skipped condition and
board history of KRK half-board. The document gate and the 142 tests pass.
The half-board book checker reports 0 differences, also with the graph of
the earlier 47-move method (commit `e17384b0`): the book's comparison game
now starts from Ka1, Rc6 against Kb3 and is permitted play of 47 moves
there.

### Readability of the new rule

1. **Shorter, and one term fewer.** The definition “King-free edge line”
   and its note are gone. The reader no longer tests two kings against four
   lines.
2. **“Off the edge”, optional.** Rule 1.3 says “If the rook is not in a
   corner”. In the same form 1.2 would read “If the rook is not on the
   edge”. The explanation and the book say “in the interior”. “Off the
   edge” can also be read as “away from the edge by some distance”. The
   meaning is not in doubt; the parallel form is plainer.
3. **A corner is not in reach.** From an interior square a rook move never
   ends in a corner, so the dropped words “including a corner” are not
   missed.
4. **1.3 has more to do.** It now also starts from an edge line that holds a
   king, for example the rook on b1 beside our king on c1. A corner that
   Black does not attack is in reach in all 2,072 positions.

## KRK half-board: 2.R2 and 2.F2 as adopted

> **2.R2** … If Black's king is a knight's move from the rook and there is
> one rank between them, …
>
> **2.F2** … If Black's king is a knight's move from the rook and there is
> one file between them, …

The checker now reads these sentences. The counts are those of my answer to
the request, on the new graph:

| | Rank play | File play |
| --- | ---: | ---: |
| Placements with the cage | 50,176 | 50,176 |
| Earlier condition holds | 3,360 | 3,360 |
| Adopted condition holds | 3,360 | 3,360 |
| Disagreements | 0 | 0 |
| Positions where a rule 1 to 7 is chosen | 83,796 | 83,796 |
| Program plays rule 2 | 6,180 | 6,180 |
| Adopted condition holds | 6,180 | 6,180 |
| Adopted condition holds under another rule | 0 | 0 |

“One rank between them” has the form of the Opposition definition, “one
square between them”. The sentence holds one number, so the swap of two
numbers that the first proposal risked cannot happen.

## Half-board follow-ups

Nothing here was changed. In order of weight:

1. **The book note names an edition with the earlier rule.**
   [krk-half-board-method-book-notes.md](../../docs/methods/book/krk-half-board-method-book-notes.md)
   and the task “Arrange an HTML-only reading” in `TASKS.md` still name
   commit `19ded626`. The half-board book changed three times since
   (`8e8c9a92`, `06da6e21`, `2a8de45c`). A reader following the note gets
   “king-free edge line” and the earlier 2.R2.
2. **No changelog entry.** `CHANGELOG.md` mentions neither rule 1.2 nor the
   new 2.R2 and 2.F2 sentences.
3. **Damaged characters in a source comment.** `src/krk/half.rs`, line 4,
   reads `B1â€“B4 and phase-two rules 1â€“7`; the dashes were damaged in
   commit `9bce7c72`. Repairing them changes the runtime source identity,
   so it belongs with the next change of that file.
4. **An assertion of the earlier rule.**
   `tools/krk_half_board_examples.py`, lines 149 and 150, still tests
   “on a king-free edge line” for 1.3 and 1.4. It passes with the present
   examples. The adopted rule would test “on the edge”.
5. **Place of the decision entry.** “KRK half-board reaches the edge” is
   the last section of the decision log, in another heading form. The
   entries of the same day stand at the top.

6. **The pinned-games check fails since the adoption** (found later the
   same day). `tools/checks/illustrated_guides_check.py`, the check
   described in [the guide index at 2079f091](https://github.com/dlbbld/krk-and-kqk/blob/2079f09153aa07f75b837e4ba619b936601bc3e4/docs/methods/illustrated/README.md), stops at
   `AssertionError: src/krk/half.rs` from commit `9bce7c72` on. Games pinned
   to earlier commits are compared with the present `half.rs`, and the new
   rule 1.2 has no approved entry there. It is not one of the live checks.
   With that file set aside, all 63 games replay with matching labels.
   Repaired on Daniel's request the same day: the check has an approved
   entry for the adopted `half.rs`, and the 25 games of the two previous
   identities are pinned to commit `0bee98b3`, identity `188249e2f85ea5e6`,
   because four feature checks of the README list require the current
   identity for the main games.

Two half-board games,
`krk-half-illustrated-phase-zero-file.pgn` and
`krk-half-illustrated-both-checks.pgn`, keep the pin of the earlier
identity. Neither plays 1.2 or 1.3, and the example-game check accepts
them.

## KRK quarter-board: the proposed wording

| Location | Present | Proposed | Verdict |
| --- | --- | --- | --- |
| Phase two heading | build the quarter cage | build a valid quarter cage | Good. The plan of play already says “Build a valid quarter cage.” |
| Phase two entry | there is no quarter cage or there is an invalid quarter cage | there is no valid quarter cage | Good. The same condition. |
| Rule 2.2 heading | Build with the rook. | Build a valid quarter cage. | Good. True of every 2.2 move. |
| Rule 1.2 heading | Build the quarter cage. | Build a valid quarter cage. | Not good. See below. |

### The entry is the same condition

A placement has at most one quarter cage: Black's king stands in one of the
four blocks at most. Of the 175,168 legal placements 87,808 have one quarter
cage and 87,360 have none. “No quarter cage or an invalid one” and “no valid
quarter cage” therefore never differ. On the graph a phase-two rule is
played in 8,504 positions: 8,484 without a quarter cage and 20 with an
invalid one. Those are all connected placements without a valid cage.

### Rule 2.2 builds

All 8,072 moves of 2.2 start without a valid quarter cage, 8,048 without any
and 24 with an invalid one, and end with one.

### Rule 1.2 does not build

Rule 1.2 connects the pieces so that there is a valid quarter cage. Before
the move the rook is not guarded, but a quarter cage needs no guard.

| Moves of rule 1.2 | 93,144 | |
| --- | ---: | ---: |
| From a position without a quarter cage | 20,128 | 21.6% |
| From an invalid quarter cage | 192 | 0.2% |
| From a valid quarter cage to a smaller one, same corner | 18,528 | 19.9% |
| From a valid quarter cage to a larger one, same corner | 30,608 | 32.9% |
| From a valid quarter cage to one with another corner | 23,688 | 25.4% |

One position for each of the three last rows, White to move:

| White | Black | Before | Move | After |
| --- | --- | --- | --- | --- |
| Ka1, Rc2 | Ka3 | valid, corner a8 | Rb2 | smaller, corner a8 |
| Ka1, Rc1 | Kd2 | valid, corner h8, 48 squares | Rb1 | larger, corner h8, 56 squares |
| Ka1, Rc2 | Kb3 | valid, corner a8 | Ra2 | valid, corner h8 |

A heading that says “build” is wrong for 72,824 of the 93,144 moves, and in
30,608 of them the cage grows. The present heading has the same fault. The
candidate note says so itself: “The heading must not add a requirement that
the cage be newly created.”

What the rule does every time is connect. A heading in the words of its
neighbours, which Daniel adopted for 1.2 later the same day:

> - **1.2 Connect with a valid quarter cage.** …
> - **1.3 Connect.** …
> - **1.4 Prepare the connection.** …

The companion already says it this way: “Rb4 can connect the pieces with a
valid quarter cage.”

### The 1.2 explanation and the 2.Rb4 example

Two sentences of the explanations say “creates” and “builds”:

- “1.2 connects the pieces and creates a valid quarter cage, so play can
  proceed directly to phase three.”
- “**2. Rb4** connects the pieces and builds a valid quarter cage.”

With our king a3, rook b5 and Black's king c2 a valid quarter cage of 35
squares with corner h1 exists before 2.Rb4. The move leaves one of 28
squares. “Leaves” is true in both sentences: “connects the pieces and leaves
a valid quarter cage”. The book's caption for the same position, “Connect
and build in one move … Rb3 also builds a valid cage”, has the same wording;
whether it follows is a separate decision.

### What follows if the wording is adopted

- **“Invalid quarter cage” becomes an unused definition.** The phase-two
  entry is the only instruction that uses it. With the proposed entry the
  live check `unused-definitions` fails for KRK quarter-board
  (`invalid_rook_quarter`); tried in a scratch copy. The definition would
  go, and its note and the explanation “Why two times two quarter cages are
  invalid” would say “a quarter cage of two times two squares”. Knight
  Follow already has only “Valid quarter cage”.
- **The rule headings are also the program's labels.** `src/krk/quarter.rs`
  holds “1.2 Build the quarter cage” and “2.2 Build with the rook”. New
  headings change the runtime source identity of all three methods, so the
  example games are pinned again and the companion is rebuilt. The phase
  heading and the entry alone do not touch the program.
- `paper/generated/instructions-krk-quarter.tex` is regenerated. The
  explanations section repeats the phase-two heading. The companion prints
  “Phase 2 - 2.2: Build with the rook.” twice.
- The frozen Gemini and Grok quarter-board reviews cover the present
  wording.

## Experiment: phase one without 1.2, and 2.3 as a two-move manoeuvre

Daniel's idea of 28 November 2026, measured in throw-away builds. Afterwards
Daniel kept rule 1.2 and the continuation of 2.3, and adopted the open
wording of the step and the note; see the
[project decision](../../decisions/development/project-decisions.md#krk-quarter-board-step-off-the-shared-line-2026-11-28).
The reading:

- **Phase one** only connects: 1.1 stalemate prevention, then “Connect”, the
  rook to any square guarded by our king, then “Prepare the connection”. The
  present 1.2 is removed. After Black's reply the entry of phase two decides.
- **Phase two** is entered if there is no valid quarter cage. 2.1 and 2.2
  stay. 2.3 becomes a two-move manoeuvre: step 1 moves the rook to a square
  diagonally next to our king; after Black's reply a valid quarter cage
  means phase three, otherwise step 2 builds a valid quarter cage with a
  guarded rook move, then phase three.

Experiment A is the first point as stated
([patch](../../decisions/evidence/krk-quarter-connect-experiment-2026-11-28/experiment-a.patch), identity
`e672f8b6b3d36462`). Experiment B adds one exclusion that A turned out to
need ([patch](../../decisions/evidence/krk-quarter-connect-experiment-2026-11-28/experiment-b.patch), identity
`517df06e4e3aab9e`). Phase two is the same program in both; the manoeuvre
was read on the graph by
[krk_quarter_connect_experiment.py](../../tools/checks/krk_quarter_connect_experiment.py).

### Result

| Across 175,168 legal starts | Present method | A: Connect to any guarded square | B: A, but not into an invalid cage |
| --- | ---: | ---: | ---: |
| Starts that mate in every line | 175,168 | 174,776 | 175,168 |
| Starts with a line that does not mate | 0 | 392 | 0 |
| Longest game | 36 | 36 | 36 |
| Mean of each start's longest game | 24.9089 | 25.7801 | 25.7722 |

Two cases of the idea as stated have no sound move. Each would need a
correction; neither is adopted.

**1. “Connect” can stalemate.** In 72 positions a guarded square makes an
invalid quarter cage: Black's king is in the corner, and the rook lands
diagonally next to it. From 392 starts play can reach such a move. White
Kc2, Rb4 against Ka1, White to move, phase one:

| Move | Present method | Experiment A |
| --- | --- | --- |
| Rb1+ | not permitted | permitted, mate within 14 |
| Rb2 | not permitted | permitted: stalemate, draw |
| Rb3 | 1.2, mate within 3 | permitted, mate within 3 |

The present 1.2 excludes Rb2 without naming it: wherever the stalemating
square is in reach, a square that leaves a valid cage is in reach too.
Experiment B excludes it in words, “to a square guarded by our king that
does not make an invalid quarter cage”, and mates from every start.

**2. Step 2 of the manoeuvre can have no move.** After step 1 and Black's
reply:

| | Continuations |
| --- | ---: |
| A valid quarter cage exists, phase three | 1,920 |
| No valid cage, step 2 builds one | 8,992 |
| No valid cage, and no guarded rook move builds one | 8 |
| 2.3 is needed a second time | 0 |

The eight are one position in its eight board symmetries. White Kc1, Rd1
against Ka2, White to move, phase two:

| Move | White | Black |
| --- | --- | --- |
| 1 | Rd2, step 1 | Ka1 |
| 2 | no building move: Rb2 and Rc2 stalemate, Rd1 leaves no cage | |

The present text continues with 2.1 here and mates by the corner mating
task: 2.Rd3 Ka2 3.Re3 Ka1 4.Ra3#. A manoeuvre would need that test between
its two steps.

### What the observation gets right

- **2.3 is played at most once.** After the step and Black's reply it is
  never needed again, in all 9,920 continuations of its 1,312 positions.
  Phase two takes one White move from 7,160 positions, two from 1,304, three
  from 32 and four from 8; three and four occur only with the corner mating
  task.
- **The open wording of the step is the same rule.** “Move the rook to a
  square diagonally next to our king” permits exactly the present moves in
  all 1,312 positions, 2,392 moves, each one square long. It replaces the
  two sentences that distinguish rank and file.

### What removing 1.2 costs

The guarantee holds in experiment B, and the longest game stays at 36. The
games get longer:

| Longest game of a start, B against the present method | Starts |
| --- | ---: |
| The same | 129,136 |
| Longer by 1 to 3 | 37,196 |
| Longer by 4 to 10 | 6,460 |
| Longer by 11 to 21 | 2,376 |
| Shorter | 0 |

In 29,656 of the 60,456 positions where the present method plays 1.2 the
experiment permits further connecting moves, 43,064 in all. In 23,264 of
those positions a further move is longer than every present move. White Ka1,
Rc2 against Ka3, White to move, phase one:

| Move | Present method | Experiment B |
| --- | --- | --- |
| Ra2+ | not permitted | permitted, mate within 34 |
| Rb2 | 1.2, mate within 14 | permitted, mate within 14 |

The test that 1.2 asks for is not saved either. After a connection without
a valid cage, 2.2 asks the same question one move later: is there a guarded
square that builds a valid quarter cage?

### Assessment

1. **Removing 1.2:** not recommended. It needs a stalemate exclusion in
   “Connect”, so the rule is not free of thought; it lengthens 46,032 starts
   and shortens none; and the cage test only moves to the next turn.
2. **2.3 as a manoeuvre:** not recommended as stated. It needs the corner
   test between the steps. With that test it says what “Otherwise, continue
   with 2.1” says now.
3. **The open wording of the step:** sound, and independent of 1 and 2.
4. **“At most once”:** true, and can be shown without changing a rule, as a
   note under 2.3, for example: “**Note:** 2.3 is played at most once. After
   Black's reply there is a valid quarter cage, or 2.1 or 2.2 supplies the
   move.”

Not measured for the experiments: repetition of positions, and the
continuation and exit-state checks.

## Reproduction

```sh
cargo build --release
target/release/krk_daniel --half graph > target/krk-half-graph.tsv
target/release/krk_daniel --quarter graph > target/krk-quarter-graph.tsv
python3 review-process/review/half_board_phase_one_check.py target/krk-half-graph.tsv BEFORE.tsv
python3 review-process/review/tightening_square_check.py target/krk-half-graph.tsv
python3 tools/checks/krk_quarter_valid_cage_wording.py target/krk-quarter-graph.tsv
```

`BEFORE.tsv` is the half-board graph of commit `9070c02e`, built in a
separate folder. Without it the comparison of the two rules is left out.

For the experiment, apply each patch to a separate copy of this commit,
build `krk_daniel` there and export `--quarter graph` as `A.tsv` and
`B.tsv`:

```sh
python3 tools/checks/krk_quarter_connect_experiment.py target/krk-quarter-graph.tsv A.tsv B.tsv
```

## Not checked

- The two printable files `output/pdf/krk-half-board-illustrated.pdf` and
  `output/pdf/paper-draft.pdf` were not opened.
- The other live checks, for the quarter-board and the queen methods, were
  not run; their source files did not change.
- The remaining points of
  [remaining-player-wording-findings.md](remaining-player-wording-findings.md)
  are not part of this answer.
