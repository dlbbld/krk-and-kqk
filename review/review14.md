# Review of 1647a62 — the half-board method, and what the headline number hides

Reviewed 13 October 2026 at Daniel's request, on commit **1647a62** of branch
`further-grinding`. Runtime source identity **`b7a958e86f1a9c91`**. Scope: the
**KRK half-board method**, the one method no review of mine had touched —
review08 to review13 covered KQK and the quarter-board. Read from the first line
of `docs/krk-half-board-method.md` and the first line of `src/half.rs`.

[review14_check.py](review14_check.py) implements the whole method from the
document alone — both cages and their depths, P1–P3, CR1–CR6 and CF1–CF6
including the optional switch's three comparison clauses — and compares it with
the implementation over the whole reachable domain. It also tests the claims in
"Why the method works", the Q1 sequence, and the best line available within the
instructions. Three figures come from throw-away builds and say so.

**This review does not count towards the publication gate's two independent AI
reviews.**

**What was run.** `cargo test --all-targets` (60 tests), `cargo fmt --check`,
`cargo clippy --all-targets -D warnings`, `tests/evidence_harness.py`,
`krk_daniel --half audit`, `graph`, `review14_check.py`, and three patched
builds.

## Verdict

**The method is correct and the document is accurate.** All sixteen rules agree
with the implementation on **all 242,624 ordinary states and 307,064
rule-and-move pairs** — zero differences against an implementation written from
the document's words, including the optional switch's nested comparisons. Every
claim in "Why the method works" holds, and the Q1 sequence is exact: 56 starting
positions, all mating in three White moves, with exactly one Black reply at each
of the two intermediate turns. I found no defect.

**So this review has no finding, in the sense of a fault.** What follows is a
verification and one recommendation, and they should not be read as the same
thing.

The recommendation is this. The maximum is stated everywhere as **47 White
moves**, which is the worst case for a player who declines every optional switch
they are offered — and the document says so plainly, in the sentence quoted in
R14-2. What was missing is the other number: a player who takes the switches
mates within **31** against any defence, and a switch is never worse than
declining in any of the 11,896 positions that offer both. So dropping the word
"optional" would take the worst case from 47 to 31 without adding a rule.

That is a proposal for Daniel to weigh, not a defect in the method or in the
document. Practically it is worth weighing: 47 of the fifty-move rule's 50 leaves
three moves of margin, 31 leaves nineteen.

**A second correction.** The first version of this verdict called the 47 "badly
misleading". That was unfair. The document states its measurement convention
exactly, and this report quotes it approvingly two sections later. The convention
is sound; only the second number was absent.

## Reproduced

| claim | source | result |
| --- | --- | --- |
| 175,168 / 175,168 starts mate under every choice and reply | the document, line 296 | reproduced |
| mean 21.982188528, maximum 47, 242,784 states | the same | reproduced exactly |
| "Ordinary play cannot enter Q1's starting shape" | line 207 | **0** non-root states match it |
| "only one legal reply after the first rook move … and only one after the second … The third rook move mates" | line 203 | **56** Q1 starts, all mate in 3, **one** reply at each intermediate turn |
| "a cage is established within at most **four White moves**" | line 224 | longest run of P moves **4**, and tight |
| "Once a cage exists, it is kept" | line 232 | the held cage never disappears |
| "keeps our king off the rook's rank in rank play, or its file in file play" | line 287 | no violation in any held-axis state |
| "no move permitted by the remaining instructions produces stalemate" | line 215 | no stalemate anywhere; **0** failing starts |
| "The rook cannot be captured" | line 250 | no permitted move allows a capture |
| "one pass … always provides a move" implied by the structure | — | **0** states with no instructed move |

## R14-1 The 47-move maximum measures a player who declines every switch

Three regimes, all measured. The first column is the project's convention —
every permitted White choice counted, worst case. The second is what a player
gets who always takes the best instructed move, with **Black still choosing
freely**, so it is a genuine guarantee and not a best case against cooperative
defence.

| half-board | every choice counted | best instructed play |
| --- | ---: | ---: |
| switch optional (current) | **47** / 21.982188528 | **31** / 15.785166240 |
| switch removed entirely | 47 / 21.982188528 | 47 / 19.863993423 |
| switch compulsory whenever available | **31** / 16.770574534 | 31 / 15.785440 |

> **Correction, 13 October 2026.** The first version of this report gave 58 for
> the compulsory row. That figure was wrong: the patch that produced it cleared
> the same-axis moves, which made `play_cage` fall through into `follow_cage` and
> offer CR2–CR6 moves the method never permits in those positions. It measured a
> rule set that is not the method. Daniel challenged the number; forcing the
> switch correctly — returning only the switch moves — gives **31**, and the
> conclusion below is reversed accordingly.

Read the first two rows together. Removing the optional switch changes the
project's headline figures **not at all** — the maximum stays 47 and the mean is
identical to nine decimal places, so not one starting position's worst case
moves, even though 944 states disappear from the graph. By that measurement the
switch is inert. By the measurement a player experiences it is worth **16 moves
in the worst case** and 4.08 in the mean: it shortens the best available line in
**125,960 of 175,168** starting positions and lengthens it in none.

The reason is structural. An optional rule can only ever *add* permitted moves,
and a maximum over permitted moves can only rise. So the project's primary number
is guaranteed to be insensitive to the value of every optional rule, and
sensitive only to their cost. The half-board method is where that bites, because
it is the only method with an optional rule.

### R14-1a A switch never costs anything, so "optional" is what costs 16 moves

Across all **11,896** positions that offer both a switch and a decline, I
compared the all-choice value of the position after the best switch with the
value after the best decline:

| taking the best switch, against declining | positions |
| --- | ---: |
| strictly better, by 1 to 33 moves | **11,776** |
| exactly equal | 120 |
| worse, by any amount | **0** |

So a switch is **never** worse than declining — the worst case for switching is
**0 moves**, not the one move Daniel estimated and nowhere near a loss — and it
saves up to 33. The 47-move figure is therefore not the price of the switch; it
is the price of the *licence to decline* it, exercised repeatedly.

Deleting the word "optional" needs no new rule and no new condition. CR1/CF1
already specify exactly when a switch is available; only the permission to refuse
goes away. The result is maximum **31** instead of 47 and mean **16.771** instead
of 21.982, with all 175,168 starts still mating and no position harmed.

For comparison, [half-board-selective-switch.md](half-board-selective-switch.md)
measured a *new* selective diagonal mandate at **37**. Making the switch already
written into the instructions compulsory does better — 31 — and adds nothing to
the page. The two experiments are complementary rather than contradictory: that
one introduces a rule, this one removes a permission.

Two more things fall out of the same table:

- **Without the switch, nothing else in the method beats its worst case.** Best
  instructed play and every-choice play both give 47. Every other choice the
  method offers — which cage to make in P3, which axis to adopt, which waiting
  square — affects the mean but not the maximum. The switch is the only lever.
- **Making the switch compulsory is better on every number measured, and it
  never costs anything.** See R14-1a.

## R14-2 What the documents should say

`docs/krk-half-board-method.md` explains its convention carefully — "The current
measurement retains every optional CR1/CF1 switch and every permitted choice to
decline it. The longest allowed continuation counts." That is honest about what
47 means. What is missing is the other number, and it is the one a learner will
actually meet:

> Taking the switches whenever CR1 or CF1 offers one, mate follows within **31**
> White moves against any defence. The 47-move figure is the worst case for a
> player who declines every switch.

The same two numbers belong in the README table and in the fifty-move-rule
discussion that `review/publication-readiness.md` asks for — "a measured maximum
alone is not error tolerance". Three moves of margin and nineteen are different
situations, and the method is entitled to the better one.

On R14-1a, the plainest form of the change is to drop "This switch is optional"
from CR1 and CF1 and say instead that an available switch must be taken.

I would also reconsider the framing of the switch in the instructions. It is
currently presented as an aside inside CR1/CF1 — "Instead, you may move the
rook to make the smallest available file cage, provided it is strictly smaller
than …" — three nested comparisons in the middle of the tightening rule, and the
hardest prose in the method. On these numbers it is not an aside; it is where
most of the method's efficiency lives. Whether to promote it to its own rule,
and whether to keep it optional, are Daniel's calls, but a reader who skips it
because it reads like a refinement loses sixteen moves.

## R14-3 Smaller notes

1. **Two unstated invariants the implementation relies on.** CR5/CF5 prescribes
   one king step towards the target and `src/half.rs` returns nothing if that
   step is illegal; CR2/CF2 and CR3/CF3 send the rook to the far end of its line
   and return nothing if that square cannot be reached. Both are safe — **0**
   states have no instructed move — and the document's "Why the method works"
   asserts the second ("that move is reachable and safe") without the first. One
   sentence would cover the approach step too.
2. **CR5's "a knight's move from the black king" is accurate but incidental.**
   The implementation computes the target from Black's file and the rook's rank
   and never tests a knight relation. It happens to be a knight's move in every
   CR5/CF5 state because the black king is always exactly one line from the
   rook's line there — in all 21,628 CR5 and 19,272 CF5 states. So the three
   properties the document gives do identify one square, but a reader who starts
   from the knight relation is relying on a fact the rule never states. Saying
   "Black is then always on the line next to the rook's" would make the
   description self-supporting.
3. **A node can carry two rule labels.** When same-axis tightening is impossible,
   CR1 offers the switch *and* play falls through to CR2–CR6, so one position can
   be labelled CR1 and CR5 at once. That is correct and matches the document
   ("If you cannot tighten and decline the switch, continue with CR2 below"), but
   it is worth knowing for anyone reading the exported graph, where the rule
   column then looks ambiguous.

## What was not checked

The quarter-board and KQK methods, reviewed at review13 and review11. No human
play was observed, and that is the sharpest limit on R14-1: 31 is the bound for a
player who always picks the best instructed move and 47 for one who always picks
the worst, and nothing here measures where a real learner falls between them.
That gap is exactly what the publication gate's human-practice requirement is
for.
