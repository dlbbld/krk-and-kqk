# Review of 3a06eab — the quarter-board revision

Reviewed 13 October 2026 at Daniel's request, on commit **3a06eab** of branch
`further-grinding`, "Simplify quarter-board phases and adopt non-crossing
minimum shrink". Runtime source identity **`2fc49d89230d477f`**. Scope: **KRK
quarter-board**, re-derived rather than diffed — the document and
`src/quarter.rs` were both read from their first lines, and
[review13_check.py](review13_check.py) implements every rule from the new
document alone before comparing with the implementation.

**This review does not count towards the publication gate's two independent AI
reviews.**

**What was run.** `cargo test --all-targets` (60 tests), `cargo fmt --check`,
`cargo clippy --all-targets -D warnings`, `tests/evidence_harness.py`,
`krk_daniel --quarter audit`, `graph`, `moves`, `review13_check.py`, and one
patched build to attribute the cost.

## Verdict

**The revision is faithfully implemented.** All twenty-one rules agree with the
implementation on **all 180,048 states and 528,616 White choices** — zero
differences against an implementation written from the new document's words,
including the mating task's whole-task budget, the new cage definition with its
guarded rook, R1's non-crossing minimum, and R2 through R5.

**Every finding of [review12.md](review12.md) is addressed**, and the one that
mattered is closed in the stronger direction: the mating task now states a limit
that belongs to the whole task, the implementation counts it down, and it now
returns **every** move the licence allows rather than only the shortest. So the
measured guarantee covers the document's own wording instead of a subset of it,
which is what the project promises and what was not true before.

**The 3-move rise is entirely the non-crossing restriction**, and it buys
something real: R1's permitted shrinks always lie on one axis, and the smallest
is always the farthest move along it, so the rule is playable with no area
comparison at all. Measured below.

**One new simplification, at no cost**: R5's king-distance comparison never
discriminates — not merely in reachable play but in **every** legal position
matching its condition (R13-3). **One review12 item remains open**: B4 still
presupposes a shared line (R13-4).

## Reproduced

Independently, and in agreement with
[krk-quarter-noncrossing-adoption.md](krk-quarter-noncrossing-adoption.md)
figure for figure.

| claim | result |
| --- | --- |
| 175,168 / 175,168 starts mate under every choice and reply | reproduced |
| longest line 36 White moves, mean 24.956658750 | reproduced |
| 180,048 states, 528,616 White choices | reproduced |
| source identity `2fc49d89230d477f` | `build-id` matches |
| "one pass through the phase's rules always provides a move" | **0** states with no instructed move |
| the mating task takes at most three White moves | 4,548 task states, budget 3 → 2 → 1, **0** with the budget exhausted and no move |
| connection 2, cage building 2, reduction 30, final cage 12, finish 2 | all six stated bounds reproduced exactly |
| R2 restoration: 1,392 states, each with exactly one move | reproduced |
| the ten-row Q1/Q2/Q3 table | every quoted first move permitted |
| `Kc1 Rd1` vs `Ka2`: B4 `Rd2`, then B1 | reproduced, `Rd2` unique |
| `Kc1 Re3` vs `Ka2`: C4 permits `Re2+`, then C1 owns the mate; `Rb2` excluded | reproduced |
| `Ke5 Rd4` vs `Ke3`: **R4** requires `Kd5`; then R3 reaches the target and R2 restores | reproduced, including the rule names |
| `1...Kf3 2.Re4` is R1 instead | reproduced |
| the rank-cage and file-cage finishes at a1 | both replay to mate |
| the harness: full graph replay and 400 sample games | passes |

## R13-1 What review12 asked for, and what landed

- **Q12-1, the Quick defect — fixed, and better than I suggested.** The new
  **Mating task** paragraph says the limit "applies to the whole task" and that
  once started it must be completed. `Play` now carries `quick_remaining`,
  counting 3 → 2 → 1, and `quick_mate_moves_within` returns every move forcing
  mate inside the remaining budget. Two consequences, both verified: the shuffle
  I showed from `Kc1 Rd1` against `Ka1` cannot recur, because the budget is part
  of the task rather than re-read each move; and the implementation is no longer
  narrower than the document, so the 175,168-start guarantee now applies to the
  wording a reader follows. In 4,548 task states the budget is never exhausted
  with no move available.
- **Q12-2, no stated goals — fixed.** Every phase has **Enter if:** and
  **Result:**, and the procedure now reads "proceed to the next phase if the
  current phase's Result is reached. Otherwise follow the rule's continuation."
- **Q12-3, no stated bounds — fixed.** Six Information lines, and all six match
  my measurements: 3, 2, 2, 30, 12, 2.
- **Q12-5, C2's smallest cage — adopted.** C2 now keeps every cage-making move,
  1 to 3 of them.
- **Q12-4, the unstated invariants — two of three now stated.** R2 names the
  cage-loss case and its uniqueness ("the only rook move that re-establishes
  it"), verified at 1,392 states with one move each. FR2's would-be empty case
  is still unstated and still unreachable (**0** states). B4 is R13-4.

## R13-2 Phase three is now almost forced, and R1 needs no counting

Choices per rule, over the reachable domain:

| rule | moves offered |
| --- | --- |
| R1 Shrink | **always 1** (6,720 states) |
| R2 Restore | always 1 (1,392) |
| R3 Reach a shrink target | always 1 (1,440) |
| R4 Move aside | always 1 (480) |
| R5 Approach | always 2 (1,600) |
| FR1/FF1, FR2/FF2, MR1/MR2, MF1/MF2 | always 1 |

So from the moment a cage exists the method is forced, except for one two-way
choice in R5. That is worth saying in the explanations: it is the strongest
readability property the method has, and a reader who knows it can stop looking
for alternatives.

More importantly, the phase-three explanation's practical claim is exactly true.
It says a non-crossing shrink "uses only one axis, and moving as far as possible
along it while keeping the cage selects the minimum". Verified over all 6,720 R1
states: the permitted shrinks lie on **one axis in every one**, and the chosen
move is the **farthest along that axis in every one**. So R1 is played by pushing
the rook as far as it goes along the single axis that works — no cage areas
compared, which is the same kind of gain as KQK's adjacency rule.

## R13-3 R5's distance comparison never discriminates

R5 reads:

> Choose the shrink target nearer our king by king distance; if equally near,
> either may be chosen. Move our king to the square that guards the rook and
> reduces its king distance to the chosen target by one.

Over **every legal position** matching R5's condition — 1,600 of them, not only
the reachable ones — both shrink targets are at king distance exactly **two**.
They are always equally near, so the comparison and its tie-break never do any
work, and R5's two permitted moves are one per target.

So R5 can read **"Choose either shrink target"** and lose a sentence, with no
scope caveat, no change of play and nothing to measure. After that, king
distance is used only by FR2/FF2 and the Information lines.

## R13-4 B4 still presupposes a shared line

Unchanged from review12's Q12-4: "Move the rook one square perpendicular to the
rank or file it shares with our king" has no meaning when the pieces are only
diagonally adjacent, and the implementation yields nothing there. It never
matters — of the 2,460 phase-two states with the pieces diagonally adjacent,
every one is taken by B2 (2,452) or B1 (8) first — but the reason is invisible
on the page. A clause in B4, or a line in the phase-two explanation saying the
pieces always share a line by the time B4 is reached, closes it.

## R13-5 What the non-crossing restriction cost, attributed

| | longest | mean |
| --- | ---: | ---: |
| before this commit (`b7a958e86f1a9c91`) | 33 | 23.828210632 |
| adopted (`2fc49d89230d477f`) | **36** | 24.956658750 |
| adopted, but R1 allowed to cross again | **33** | 24.074168798 |

Measured on a patched build: with everything else as adopted and only R1's
non-crossing filter removed, the maximum returns to 33. So the non-crossing
restriction accounts for the **whole** 33 → 36 rise and for 0.88 of the 1.13
move rise in the mean; every other change in this commit together costs 0.25 in
the mean with the maximum unchanged.

That is the honest price of the decision, and it looks well spent: three
worst-case moves to replace an area comparison with "push the rook as far as it
goes along the one axis that works". Worth recording alongside the rejected
optional crossing tip, since this is the number that decision turns on.

## What was not checked

The half-board and KQK methods. No human play was observed, so every statement
here about ease of play is a prediction — including that a one-axis push is
easier than comparing cage areas, which is the justification for the three
moves. R13-3 is a wording change with no effect on measured play; R13-4 is
wording only.
