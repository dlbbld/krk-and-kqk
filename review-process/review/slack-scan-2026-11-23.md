# The three article methods: scan for simple instructions that cost moves

Asked by Daniel in chat on 2026-11-23, after the support mating square of
Knight Follow turned out to cost two thirds of a move
([earlier record](kqk-knight-follow-support-square-and-line-priority-2026-11-23.md)).
Question: does any of the three methods contain another instruction that a
simple rewording would make shorter?

Reviewer: Claude, 2026-11-23, on commit `73554d8a` of `codex/post-0.7.0`.
Adopted runtime source identity `f22ca3c8c77ccf8d` for all three graphs.
Everything here is an **experiment**; no instruction and no controller is
changed. This is not an independent instruction-first review and does not
count towards the two independent AI reviews of the publication gate.

All figures are White moves over every legal start: the longest game over every
permitted White move and every Black reply, and the mean of those per start.

## Result in short

1. **A fixed instruction that is simply worse than an equally simple one:**
   only the Knight Follow support mating square. No second case of that kind
   in any of the three methods.
2. **Free choices.** The methods say "any" or "either" in several rules, and
   the published figures count the worst permitted choice. A one-line tie-break
   in those rules shortens the figures far more than the support square does:
   about 3.5 moves in Knight Follow, 4.1 in the quarter-board method and 1.3 in
   the half-board method. These freedoms are recorded decisions, not slips.
3. **Forced rules.** Every simple change I tried either made play longer or
   lost the mating guarantee.

## How I looked

- **One-move lookahead.** In every position each method reaches, every legal
  White move was valued by the method's own value of the worst reply. Summed
  per rule this shows where a different move would help. The check finds the
  support square: its rule 4.1 shows 0.69 moves.
- **Best permitted pick.** Per rule: the figures if White always chose the
  best of the moves the rule already permits. This bounds what any tie-break
  can gain.
- **Tie-breaks.** Simple preferences were tried in each free rule. A tie-break
  only removes permitted moves, so every remaining game is one the adopted
  method already allows, and no start can get longer.
- **Exact distance to mate.** I built the exact tables (queen: longest 10,
  mean 5.62; rook: longest 16, mean 9.86) and booked, along each start's
  longest game, how many moves each rule loses against exact play.
- **Program experiments** for changes that are not tie-breaks.

## KQK Knight Follow (adopted: longest 32, mean 14.7251)

| Change | Longest | Mean | Starts shorter | Starts longer |
| --- | ---: | ---: | ---: | ---: |
| 4.1: king to the inner square (c6 type) | 31 | 14.0477 | 99,780 | 1,888 |
| 1.1: build the **smallest** valid quarter cage | 32 | 12.0371 | 59,840 | 0 |
| 3.4: of several restoring squares, the **smaller cage** | 25 | 13.2061 | 72,472 | 0 |
| 3.6: king step next to the queen | 32 | 14.2629 | | 0 |
| 1.1 and 3.4 together | 24 | 11.1797 | 87,684 | 0 |
| 1.1, 3.4 and inner square | 24 | 10.8114 | 118,772 | 1,528 |
| 1.1, 3.4, inner square and 3.6 | 24 | 10.6834 | 121,396 | 1,304 |

- Best permitted pick in every free rule: longest 24, mean 10.5551. The two
  tie-breaks in 1.1 and 3.4 take most of that.
- For 3.4, "take the diagonal queen move if there is one" is almost the same
  (longest 25, mean 13.2228). The project direction of 2026-10-10 already
  names the diagonal preference as an optimization idea that was left open.
- The rows with the inner square and the combined rows were built into the
  experimental program and agree with the graph calculation to four decimals.
  The last row was replayed with python-chess without a problem.

Tried and not valid: dropping phase two (the single shrink) loses the mating
guarantee from 39,476 starts.

Where the moves go on the longest games, against exact play (9.11 moves in
all): following 3.18, restoring 2.69, king waits 1.30, king walk 0.75,
building 0.64, shrinking 0.52.

## KRK quarter-board (adopted: longest 36, mean 24.9089)

| Change | Longest | Mean | Starts shorter |
| --- | ---: | ---: | ---: |
| 1.4: prepare on the square whose rank and file enclose Black in the **smallest rectangle** | 36 | 22.6891 | 58,972 |
| 1.2 and 2.2: build the **smallest** valid quarter cage | 36 | 24.4623 | |
| 1.3: connect with the **shortest** rook move | 35 | 24.2167 | |
| 2.3: step the rook **towards the board centre** | 36 | 24.5559 | |
| 3.4: king onto the rook's file if the cage has no more ranks than files, otherwise onto the rook's rank | 36 | 24.4430 | |
| 1.4 with 1.2 and 2.2 | 36 | 21.8244 | 91,136 |
| All five | 35 | 20.8421 | 132,912 |

- Best permitted pick in every free rule: longest 34, mean 20.4927.
- No start gets longer in any row.
- "Smallest rectangle" in 1.4 counts the rectangle between the rook's new
  square and the corner on Black's side; a square on Black's rank or file
  counts as largest. Our king may still be inside it.
- These rows are graph calculations; they were not built into the program.

The finish is tight: in phases four and five the method loses less than 0.01
move per move against exact play, and one-move lookahead finds nothing. The
loss sits in phase three (reducing to one line): 3.2's rook step 7.36 moves
per start, 3.1 3.61, 3.4 1.49. That is the design of the method, not wording.

## KRK half-board (adopted: longest 37, mean 18.1436)

| Change | Longest | Mean | Starts shorter |
| --- | ---: | ---: | ---: |
| 1.1: of the two smallest cages, the one with the **smaller depth** | 37 | 17.2702 | 18,456 |
| Direction when both cages exist: the one with the **smaller depth** | 37 | 17.7641 | 8,832 |
| Both | 37 | 16.8906 | 27,288 |

- Best permitted pick in every free rule: longest 37, mean 16.7087.
- No start gets longer.

Tried and not valid, each as a program experiment:

| Change to a forced rule | Outcome |
| --- | --- |
| King approach square on our king's side instead of by Black's half of the board | Longer: longest 49, mean 22.5233 |
| Evade (2.R3, 2.F3) only when our king does not guard the rook | 63,868 starts no longer mate |
| With Black on the a- or h-file, approach square on file c or f | Almost no start mates |
| Tighten onto a square our king guards | Never arises: our king is on the other side of the rook |

Where the moves go against exact play (8.28 in all): the run to the far edge
when the tightening square is attacked (2.R2, 2.F2) 3.21, tightening 2.04,
the opposition check 1.35, evading 1.33, building 0.89. King approach and
rook waiting moves lose nothing.

## Not proposed

"Play every mate in one" would save 0.79 moves in Knight Follow (0.69 of it is
the support square), 0.10 in the quarter-board method and 0.05 in the
half-board method. It asks the player to search for mates, which the methods
avoid on purpose.

## Reproduction

Scripts and the program patch are in
[slack-scan-2026-11-23](slack-scan-2026-11-23). Export each method's graph
(`kqk_daniel --knight-follow graph`, `krk_daniel --quarter graph`,
`krk_daniel --half graph`), then from that folder:

- `scan.py <graph> <Q|R> <out.pickle>`, `potential.py <graph> <out.pickle>`,
  `choice.py <graph>`: one-move lookahead and best permitted pick per rule.
- `kf_pref.py`, `kf_pref2.py`, `q_pref.py`, `q_pref2.py`, `h_pref.py`, each
  with `<graph>`: the tie-breaks.
- `dtm.py <Q|R> <out.pickle>` and `account.py <graph> <dtm.pickle>`: exact
  distances and the loss per rule.
- `experiment-switches.patch` on commit `73554d8a`: environment switches
  `KF_BUILD`, `KF_RESTORE`, `KF_WAIT`, `KF_SUPPORT`, `KF_NOSHRINK`, `KF_LINE`,
  `KH_SIDE`, `KH_EVADE`, `KH_EDGE`, `KH_TIGHT` (1 switches each on; unset, the
  programs play the adopted methods). `values.py <adopted graph> <graph> ...`
  compares the exported graphs.

## For Daniel's decision

1. Knight Follow: the inner square (asked earlier), and whether 1.1 should
   build the smallest cage and 3.4 take the smaller cage.
2. Quarter-board: whether the free rules 1.4, 1.2/2.2, 1.3, 2.3 and 3.4 get a
   tie-break.
3. Half-board: whether 1.1 and the choice of direction prefer the smaller
   depth.
