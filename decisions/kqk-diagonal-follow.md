# KQK: prefer the diagonal F3 Follow move

Development research, 2026-10-10, on `experiment/mandatory-one-strip-switch`
at `97f4ad4`, runtime source `c9bda8d47ee924c4`.
This proposal changes **F3 only**. The then-current F4 reduce-or-maintain king
distance rule is retained. K1, F1, F2 and every other instruction are unchanged.
The investigation did not change the instructions or production implementation.
F4 was subsequently simplified; these diagonal measurements remain evidence
for the earlier F4 rule, not the combined alternatives. Reproduce them at
research commit `1931ae7`.

Follow-up: [local-choice and mean-game statistics](kqk-diagonal-follow-statistics.md)
confirm slower diagonal choices under both later policies and distinguish the
mean longest line from mean game length. The follow-up recommends keeping F3
open for now, with a qualified optional tip; the mandatory variant remains
available as a checked development proposal.

## Findings

**Yes:** whenever reachable F3 offers two moves, exactly one is straight along
a rank or file and exactly one is diagonal. The diagonal choice is unique;
no tie among diagonal F3 choices needs a playing instruction.

Preferring that diagonal choice preserves guaranteed mate from every legal
start and reduces the overall maximum from **32 to 25 White moves**. The
phase-three maximum falls from **23 to 17 White moves**.

## Proposed F3 change

Retain the current Follow task and its continuation; add this selection rule:

> If two Follow moves are available, choose the diagonal one.

Equivalently, prefer a permitted diagonal Follow move whenever one exists;
otherwise use the available straight Follow move. This does not authorize
crossing Black's rank or file, abandoning the valid cage, or overriding F1 or
F2. In particular, the edge inversion remains its prescribed straight move.

## Geometry checked against every reachable choice

The graph contains **171,108 position-and-memory states**, including every
permitted choice and Black reply from **144,508 legal White-to-move starts**.
The checker counts identical board positions once for the geometry question.

| Permitted F3 moves | Distinct boards |
| --- | ---: |
| One diagonal move | 8,128 |
| One straight move | 8,248 |
| One diagonal and one straight move | 6,256 |
| More than two moves, or more than one diagonal move | 0 |
| Total | 22,632 |

Thus a diagonal-only instruction without a straight fallback would leave
**8,248 reachable boards** without their required Follow move.

In each of the 6,256 two-choice F3 boards, the diagonal move travels **one square**
and the straight move **two squares**. This is another visible way to distinguish
the choices within that reachable scope.

The same one-straight/one-diagonal pattern also holds for all **7,024 reachable
K1 boards with two choices**, but K1 is not changed in this experiment.

There is a geometric reason for the pattern. Keeping the queen on the same
side of Black's rank and file leaves just two possible knight-distance squares
in that quadrant: offsets (1,2) and (2,1). They are diagonally adjacent.
Both queen routes could be straight only if the queen stood at offsets (1,1)
or (2,2), giving check. A king outside the cage cannot block that diagonal to
Black, so those are not legal White-to-move cage positions. Both routes could
be diagonal only from their common diagonal; the only squares on it still
inside that quadrant are the two knight-distance destinations themselves.
Starting on either leaves only the move to the other. Consequently, whenever
both destinations can be reached, one route is straight and one diagonal.

These claims concern permitted moves that keep the valid cage and respect
Black's rank and file. They do not describe arbitrary queen moves to any of
the eight knight-distance squares around Black.

## Complete-method measurements

Every remaining White choice and every legal Black reply is retained. Each
length is the maximum over both White choices and Black replies, with phase
memory included. All counts are White moves; move-clock draw rules are excluded.

| Measurement | Current F3 | Prefer diagonal F3 | Prefer straight F3, for comparison |
| --- | ---: | ---: | ---: |
| Failing starts | 0 | 0 | 0 |
| Overall maximum | 32 | 25 | 32 |
| Phase-three maximum | 23 | 17 | 23 |
| Mean longest game across starts | 14.290004706 | 12.859883190 | 14.261106652 |
| Mean longest phase three across starts | 7.975807568 | 6.776427603 | 7.947352396 |

The mean longest game decreases by **1.430121516 White moves**.
The means uniformly weight legal starting positions and their worst
continuations; they are not observed averages from human games. The phase-three
mean includes zero for starts that skip the phase and maximizes phase-three
length separately from total game length.

**71,788 starts become shorter; 72,720 retain their longest-line length; none
becomes longer.** An individual start improves by up to ten White moves.
The full distribution is retained in the [results](evidence/kqk-diagonal-follow-results.json).

There is now **exactly one F3 move** at every reachable F3 state. This is a
plausible benefit for remembering and playing the method: the player resolves
the queen-choice question with one visible preference. Actual human usability
still needs practice evidence.

The verified [longest proposed-rule game](evidence/kqk-diagonal-follow-longest.pgn) mates
in 25 moves and spends 17 in phase three. It starts with White **Ka1/Qf1** and
Black **Ke4**, with White to move. It uses current F4 at move ten.

## Daniel's move-nine example

Before White's ninth move in the [current-rule example](evidence/kqk-f4-current-largest-cost.pgn),
White has **Kc3/Qg6**, Black **Kd8**, with remembered phase three.
F3 permits **Qe6** (straight) and **Qf7** (diagonal).

Measured from this position, counting the selected queen move:

| First move | Longest remaining line with current F3 | With diagonal F3 afterwards |
| --- | ---: | ---: |
| Qe6 | 10 | 10 |
| Qf7 | 7 | 7 |

Qf7 is therefore better in this example even when all later current choices
and all Black replies are included. Applying the diagonal preference throughout
F3 reduces that example's full starting-position maximum from **18 to 15**.

## A diagonal move can be slower locally

The global improvement does not mean diagonal is the fastest first move at
every paired F3 position. Using the diagonal preference after the first move,
the paired-board comparison is:

| Diagonal versus straight first move | Boards |
| --- | ---: |
| Diagonal has a shorter worst continuation | 2,832 |
| Same length | 704 |
| Diagonal has a longer worst continuation | 2,720 |

For example, remembered phase three with White **Ka1/Qc1** and Black **Kf3**
permits **Qd2** (diagonal) and **Qe1** (straight). With the diagonal preference
thereafter, their longest remaining lines are **18 and 15 White moves**,
respectively. This state is actually reachable: from White Ka1/Qb1, Black Ke2,
phase-two K1 permits **1.Qc1 Kf3**, completing phase two before Black's reply.

Choosing a consistent diagonal preference still lowers the whole method's
maximum substantially. The original method permits both first moves and all
later choices, so restricting that choice cannot increase its existing
starting-position worst-case values. The experiment measures the resulting
improvement; it does not silently replace the preference with a locally optimal
selector.

## Verification and reproduction

With python-chess installed:

```text
cargo build --release --bin kqk_daniel
python ../tools/checks/kqk_diagonal_follow_check.py
```

The [checker](../tools/checks/kqk_diagonal_follow_check.py) regenerates the baseline graph and
independently checks all **470,360 White choices**, all **1,665,600 complete
reply edges**, and every successor phase using the existing instruction model
and python-chess. It then restricts only F3's choice set, preserving every reply
and continuation of each retained move. It reconstructs reachability and
recomputes both game and phase-three lengths using the all-successor maximum
calculation. Captures, stalemates, missing moves and cycles cannot count as
finite guaranteed mates. The longest witness game is independently replayed
to checkmate and its measured length checked.

The [verification log](evidence/kqk-diagonal-follow-verification.log) records the run;
the [results](evidence/kqk-diagonal-follow-results.json) contain the full distributions,
geometry, example comparisons, base commit and source hashes. The large graph
stays in ignored `target/kqk-diagonal-follow`.

This independent software calculation is part of the same AI investigation,
not a separate independent AI review or actual human practice. Publication
readiness remains pending.
