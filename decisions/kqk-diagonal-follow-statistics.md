# Diagonal F3: local choices, whole-game bounds and ordinary play

Development follow-up, 2026-10-10, to the
[diagonal Follow investigation](kqk-diagonal-follow.md), at `97f4ad4`.
The F4 distance rule at that commit is retained throughout. This investigation
did not adopt a new playing rule. F4 was subsequently simplified; these
statistics do not measure that combined variant. Reproduce this historical
comparison at research commit `1931ae7`.

## Assessment

**Recommendation: keep both F3 choices permitted for now and describe the
diagonal preference as a qualified optional tip in the explanations.**

Consistently choosing the diagonal is a useful way to improve the worst-case
bound: 32 becomes 25 White moves, with every start still guaranteed to mate.
It is not a universally faster local choice. The reduction of 1.430 moves in
the **mean longest line** is not a measured reduction of that size in ordinary
games. Illustrative calculations with different assumptions about move choices
show little change in mean game length and some positions with increased
expected length.

For the aim of a short, memorable basic method, these checks support preserving
the existing freedom and putting the preference among the optimization tips.
Mandating it would add a selection condition to remember and check, but would
make F3 deterministic and secure the stronger 25-move overall bound. That is a
real trade-off. Human practice could justify choosing the mandatory version;
these calculations do not measure whether it is easier for a beginner.

An optional tip leaves the formal method's overall bound at **32**. The **25**
bound belongs to the variant that follows the preference every time. The tip
must not imply that taking a straight move is incorrect or that diagonal always
finds the fastest finish.

## Checked slower-diagonal example

White **Ka1/Qc1**, Black **Kf3**, White to move in remembered phase three.
This is reachable by **1.Qc1 Kf3** from White Ka1/Qb1 and Black Ke2: K1 brings
the queen to knight distance before Black's reply and queues phase three.

F3 permits **Qd2** (diagonal) or **Qe1** (straight). Keeping the same later
policy for both first moves gives:

| First move | Current F3 afterwards | Diagonal preference afterwards |
| --- | ---: | ---: |
| Qd2 | 20 White moves remaining | 18 White moves remaining |
| Qe1 | 17 White moves remaining | 15 White moves remaining |

Each count includes the selected queen move and maximizes over every remaining
White choice and Black reply. The diagonal costs three moves here under either
later policy. These are not shortest chess mates or a comparison of different
Black replies chosen in White's favour.

All four full witness lines were independently replayed to mate:
[current after Qd2](evidence/kqk-follow-local-current-c1d2.pgn),
[current after Qe1](evidence/kqk-follow-local-current-c1e1.pgn),
[diagonal preference after Qd2](evidence/kqk-follow-local-diagonal-c1d2.pgn), and
[diagonal preference after Qe1](evidence/kqk-follow-local-diagonal-c1e1.pgn).

## Local first-move statistics

Across all **6,256 distinct reachable F3 boards with two choices**, compare the
two first moves, then follow the same policy afterwards. Current F4 is used
in both columns.

| Outcome of diagonal first move | Current F3 afterwards | Diagonal F3 afterwards |
| --- | ---: | ---: |
| Shorter worst continuation | 2,784 (44.50%) | 2,832 (45.27%) |
| Same length | 800 (12.79%) | 704 (11.25%) |
| Longer worst continuation | 2,672 (42.71%) | 2,720 (43.48%) |

The earlier 2,720 count used diagonal F3 **afterwards**. The new current-policy
column confirms the disadvantage also occurs with the existing later rules.
These board counts are not frequencies of encountering the positions in human
games.

## Full-game starting-position statistics

Apply the diagonal preference consistently at every F3 tie. Compare each of the
**144,508 legal starts** with its current-rule **longest** continuation.

| Reduction in the longest mating line | Starts | Share |
| --- | ---: | ---: |
| No change | 72,720 | 50.32% |
| 1 White move | 20,536 | 14.21% |
| 2 White moves | 22,808 | 15.78% |
| 3–5 White moves | 16,200 | 11.21% |
| 6–10 White moves | 12,244 | 8.47% |

**49.68%** of starts improve; **50.32%** retain their longest-line length.
None gets a longer **worst-case bound**, because the proposed variant removes
choices from the current method and retains all replies to the remaining moves.

The mean saving is **1.430121516 White moves across all starts**, and
**2.878809829 among the starts whose longest line improves**. The overall
maximum falls from **32 to 25**, and phase three from **23 to 17**.

These measurements do not establish improvement in nearly every actual game.
They compare maxima over all permitted White choices and Black replies. A
mandatory preference can increase the length compared with a particular
quicker line that the unrestricted method also permits.

## Illustrative mean-game calculations

To investigate the difference between mean game length and mean longest line,
the supplementary checker computes exact expected lengths on the acyclic
graph under explicit, artificial move-selection assumptions. Starting positions
are uniformly weighted. White chooses each permitted move with equal
probability; in the diagonal variant F3 is its single prescribed move.

| Assumption about Black | Current mean game length | Diagonal F3 mean game length | Mean saving |
| --- | ---: | ---: | ---: |
| Every legal reply equally likely | 9.207045410 | 9.214016307 | −0.006970897 |
| Chooses the reply maximizing expected remaining game length | 11.504120726 | 11.471287034 | 0.032833692 |

The first model slightly increases mean length; the second slightly decreases
it. Neither is a model validated against people. Their role is to show that
the 1.430 improvement in **mean longest lines** cannot be substituted for a
general mean saving in played games.

Under uniform Black replies, the diagonal variant decreases expected length
at 50,592 starts, leaves it unchanged at 40,096, and increases it at 53,820.
Under Black replies maximizing expected length, those counts are 25,316,
112,904 and 6,288 respectively. These are counts of starting-position
**expectations**, not counts of faster or slower individual games.

The calculation averages successor lengths within each move's reply set,
or takes its maximum for the second Black model, then averages over White's
distinct choices. It does not weight White moves by their number of replies.
All descendants are computed first; all graphs have already been verified to
terminate under every choice and reply. No sampling error is involved.

## Candidate explanation tip

> **Optional tip:** When F3 offers two moves, prefer the diagonal one.
> Using this preference consistently improves the worst-case move bound,
> though the straight move can finish sooner in individual positions.

This is a draft tip for the explanations, not an adopted addition to the
playing instructions. The exact structure of an optimization section remains
to be decided.

## Verification

For historical reproduction, use research commit `1931ae7`, source
`c9bda8d47ee924c4`. Build that checkout's KQK executable and use its original
`python review/kqk_diagonal_follow_stats.py`, rather than today's executable.
The historical raw-hash checks require mixed newline forms: keep
`review/kqk_diagonal_follow_check.py` and `review/kqk_f4_check.py` as LF,
and `review/review07_check.py` as CRLF. Restore these byte forms explicitly
before running the statistics driver; an all-LF Linux checkout or uniform
Windows automatic conversion will fail its hash checks. This affects raw
checker hashes, not the normalized runtime source identity. Do not change the
saved hashes to fit the checkout. The [supplemental checker](../tools/checks/kqk_diagonal_follow_stats.py)
regenerates the baseline graph, checks source and prior-checker identities,
recomputes current and diagonal longest-line values, and checks their
distribution against the preceding independently verified investigation.
It compares both first moves with identical later policies, computes the
illustrative expectations, and legally replays all four local witness games.

The [statistics](evidence/kqk-diagonal-follow-statistics.json) retain the exact
distributions, local outcome counts, model assumptions represented by their
labels, example values and source identity.
The [run log](evidence/kqk-diagonal-follow-statistics.log) records the checks.

This is software evidence from the same investigation. It is not additional
independent AI review or actual human practice evidence.
