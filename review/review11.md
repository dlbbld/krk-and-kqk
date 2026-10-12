# Review of b7c7c66 — adjacency instead of area in phase two

Reviewed 12 October 2026 at Daniel's request, on commit **b7c7c66** of branch
`further-grinding`, "Adopt adjacency-based KQK preparation with K3 final cage".
Runtime source identity **`4551d43e2955e6a7`**. Scope: **the change** — phase
two's K1/K2/K3, the `ContinuePreparation` continuation, and everything they
touch. The rest of the method was re-derived in [review10.md](review10.md) and
is only re-checked here where this change could have disturbed it.

[review11_check.py](review11_check.py) implements the instructions from
`docs/kqk-cage-knight-method.md` alone — including the new adjacency test and
the new continuation — and compares them with the implementation over the whole
reachable domain. Two figures come from throw-away builds and are named as such.

**This review does not count towards the publication gate's two independent AI
reviews.**

**What was run.** `cargo test --all-targets` (58 tests), `cargo fmt --check`,
`cargo clippy --all-targets -D warnings`, `kqk_daniel audit`, `graph`, `moves`,
`band`, `review11_check.py`, and one patched build to price a design choice.

## Verdict

**The change is sound, and cheaper than it looks.** Dropping the
smallest-cage requirement costs **nothing in the worst case** — the maximum
stays at 32 White moves — and **0.063 moves on average**. In exchange, the
hardest thing phase two asked of a player is gone: no areas to compare, no
counting. "Is my queen's file next to his file, or my rank next to his rank"
is a glance.

**The document and the implementation agree everywhere**: all **193,772**
states and **520,928** White choices, against an implementation written from
the document's words. Zero differences, including the new remembered state.

**Every claim the new explanation makes holds.** K2 never reaches knight
distance by itself; K3 is always unique and always has Black in a corner;
phase two's bound is exactly the three moves now stated; the three-move
example is reproduced move for move.

No defect. Four small items below, the first of which is now a one-line change
with a measurable payoff.

## Reproduced

Independently, and in agreement with
[kqk-knight-adjacent-finish-adoption.md](kqk-knight-adjacent-finish-adoption.md)
figure for figure.

| claim | result |
| --- | --- |
| 144,508 / 144,508 starts mate under every choice and reply | reproduced |
| maximum 32 White moves | reproduced |
| mean longest line 14.722672793 | reproduced |
| 193,772 states, 520,928 White choices | reproduced |
| source identity `4551d43e2955e6a7` | `build-id` matches |
| phase two takes at most three White moves, queen only | longest run **3**, every rule a queen move |
| phase one ≤ 3, phase three ≤ 23, phase four ≤ 6 | unchanged by this commit |
| "one pass through the phase's rules always provides a move" | **0** states with no instructed move |
| "K2 cannot itself reach knight distance" | **0** of 33,200 K2 moves reach it |
| "Whenever K3 is reached, Black is in a corner and exactly one queen move creates the final cage" | **2,848** states, Black in a corner in every one, exactly one move in every one |
| K2 permits several moves | 2 to 5 choices, never fewer than two |
| the four phase-two examples | all four reproduce exactly |
| the three-move example `1. Qf5 Kh8 2. Qd7 Kg8 3. Qe7` | K2, K2, K1; `Qe7` does make the final cage g8/h8, band f6/g6/h6 |
| the complete game still mates in 13 | C1, K1, six F3, three T2, T1, M1 |

The cost of the change, against the previous source `296768064c0f1e99`:

| | smallest cage | wall next to Black |
| --- | ---: | ---: |
| mating starts | 144,508 / 144,508 | 144,508 / 144,508 |
| longest line | 32 | **32** |
| mean | 14.659506740 | 14.722672793 |
| phase-two bound | 2 moves | 3 moves |
| states | 171,108 | 193,772 |
| counting required in phase two | yes | **no** |

Also fixed in this commit, and verified: the sentence restoring rule order and
choice is back in "How to perform the instructions", which closes review10's
R10-1 and R10-2 together.

## R11-1 Counting now survives in exactly one place, and can be removed

No rule mentions cage size any more. "Cage size" remains in the Words for one
reason only: to define **Valid cage** as "a cage with a cage size greater than
two". That is now the sole arithmetic in the entire method.

It is removable, and the substitute is exact. Over **all 80,980** cage
placements with the queen safe and our king outside:

> **Valid cage.** A cage is valid unless the queen stands diagonally next to,
> or a knight's move from, the board corner inside the cage.

gives **zero disagreements** with the area test. It is not an approximation but
the same statement: the interior is exactly the queen's two distances from that
corner multiplied, so an area of one or two means those distances are (1,1),
(1,2) or (2,1) — the queen diagonally beside the corner, or a knight's move from
it. Three squares per corner, twelve on the board, and the player never counts.

`kqk-knight-adjacent-finish-adoption.md` calls this "the practical
corner-specific validity explanation … a separate tracked task". It is worth
promoting: with K2's area comparison gone, this is all that stands between the
method and needing no arithmetic anywhere.

## R11-2 Phase two's stated Result is now one of three

The header still reads **Result:** queen knight distance. Phase two can now also
end in the final cage — that is K3's whole purpose, and the explanation says K1
and K2 can do it too. The three continuations are right and the explanation is
honest; it is the one-line Result that has fallen behind. "Queen knight
distance, or the final cage" would cover it.

## R11-3 "one wall next to Black" cannot mean exactly one

K2 says "to a valid cage with one wall next to Black", which can be read as
*exactly* one. It never is: **0 of 33,200** permitted K2 moves put both walls
next to Black, and that is provable rather than lucky — both walls adjacent puts
the queen diagonally beside Black, which leaves an interior of one square and so
no valid cage at all. Reading "a wall" instead of "one wall" removes the
question without changing anything.

## R11-4 K3's guarantee depends on how you arrived

The document scopes it correctly — "Whenever K3 is reached" — and over the 2,848
reachable states it is exact. Over every legal position matching K3's *visible*
condition (a valid non-final cage, the queen not at knight distance, a wall
already next to Black, and no K1 move):

| finishing moves available | positions |
| --- | ---: |
| exactly one | 1,648, of which 16 do not have Black in a corner |
| none | **80**, none with Black in a corner |

Phase two has no rule after K3, so a learner who sets up one of those 80
positions from a diagram finds nothing to play. This is the same class as F1's
scope note in review09, and far smaller — 80 positions against F1's 2,644 — but
it is the second rule whose availability rests on the route rather than on
anything visible. If F1 ever gets its precondition stated in the rule, K3's
"Black is in a corner" belongs there for the same reason.

## R11-5 Skipping the entry check after K2 is almost free

The explanation is explicit that this is deliberate: "After K2, continue directly
with K1, even if Black's reply puts the queen at knight distance; the phase entry
condition is not checked again." It bites in **3,528** of the 22,760
`ContinuePreparation` states, and K1 supplies a move in every one of them, so
there is no dead end — which is what made the same wording unsafe before K3
existed.

Priced on a patched build: re-checking the entry condition instead gives mean
**14.715642041** against the adopted **14.722672793**, with the same 32-move
maximum and the same 193,772 states. Seven thousandths of a move. The
simplification is justified by its own measurement, and the document is right to
state the choice rather than leave it implicit.

## R11-6 Vocabulary left behind by the two definition changes

Validity has been stated by area since `97f4ad4` and will likely be stated by
picture next, but the older wording survives in three places that read like the
criterion rather than an explanation of it:

- the phase-three explanation, "would leave only one unattacked square in the
  cage. Such a cage is invalid";
- the Qc7 example, "a8 is the cage's only unattacked square";
- the phase-three table heading, "Queen positions leaving only one unattacked
  square".

The phase-one explanation's use of "unattacked" is different and should stay:
there it explains *why* a size-two cage fails. The examples heading "Invalid
cage sizes" is the only other surviving mention of cage size.

## Still open from review10

Unaffected by this commit: no Information paragraph for phases three, four and
five (measured again here: 23, 6 and 1 White moves); Z1's list of mates omitting
the queen stepping between the kings (`Qb1` with our king on c1, `Qa2` with it on
a3); "Three squares opposite the final cage" describing a band that is parallel;
and "King distance" now being needed only to define the target band distance.

## What was not checked

The two KRK methods, untouched by this commit. No human play was observed, so
every statement here about ease of play is a prediction — including the central
one, that adjacency is easier than area, which is the change's whole
justification and the one thing measurement cannot confirm.
