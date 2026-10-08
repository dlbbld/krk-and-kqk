# KQK phase three: how many queen choices?

Development measurement, 2026-10-08. Runtime source identity:
`c8f7fee9c367a45f`. No playing rule was changed.

## Scope

The complete graph starts from all 144,508 legal White-to-move KQK positions
and includes every permitted White choice and legal Black reply. It contains
173,468 position-and-memory states. Of these, 39,104 actively use a phase-three
instruction, H1 through H4. Completed phase-three states are excluded.

After counting identical piece placements only once, there are **27,864 distinct
White-to-move phase-three positions**. Symmetric placements on different board
squares are counted separately. These are position counts, not frequencies
weighted by how likely a game is to reach them.

## Choices permitted by the current instructions

A choice means a legal queen move to a different square at knight distance,
keeping the cage valid. H1 and H2 have their existing priority; H2 permits its
inward inversion without the ordinary rank/file restriction. A final-cage move
under H1 counts here only when its destination is also at knight distance.

| Queen moves to knight distance | Positions | Share |
| --- | ---: | ---: |
| None | 1,336 | 4.79% |
| One | 20,280 | 72.78% |
| Two | 6,248 | 22.42% |
| More than two | 0 | 0% |
| Total | 27,864 | 100% |

The 1,336 positions with no such queen move comprise 920 H4 king-march positions
and 416 H1 positions whose required final-cage move is not at knight distance.
They are not positions with no permitted move.

The phase-three rule breakdown is:

| First applicable rule | Positions | Permitted moves to knight distance |
| --- | ---: | --- |
| H1 Build the final cage | 2,048 | One in 1,632 positions; none in 416 |
| H2 Invert | 2,304 | Exactly one |
| H3 Follow | 22,592 | One in 16,344 positions; two in 6,248 |
| H4 King march | 920 | None |

## Ordinary Follow after H1 and H2 do not apply

This is the direct count of the ordinary choice, respecting Black's rank and
file and keeping the cage valid, before falling back to a king move:

| Available Follow moves | Positions | Share of these 23,512 positions |
| --- | ---: | ---: |
| None: H4 applies | 920 | 3.91% |
| One: H3 applies | 16,344 | 69.51% |
| Two: H3 applies | 6,248 | 26.57% |
| More than two | 0 | 0% |

If the queen is also required to be off every board edge, the corresponding
total is 19,928 positions: 920 with no Follow move, 14,360 with one and 4,648
with two.

For comparison, ignoring H1/H2 priority and counting every ordinary legal
knight-distance queen move without crossing either Black line gives, over all
27,864 positions: 2,632 with none, 18,208 with one and 7,024 with two. These
are geometric candidates, not necessarily moves permitted by the first rule.

## Reproduction and checks

Run `python review/kqk_phase_three_choices.py` with python-chess installed and a
current release executable. The script checks the executable against the checkout's
source identity, exports the complete graph and independently enumerates legal
queen moves using python-chess. Cage validity is computed from the rectangle,
piece occupancy and both White attack maps.

It checks that H3 agrees exactly with the independently enumerated candidates,
H4 has none, H2 has its unique legal inward move, and duplicate board positions
have identical applicable instructions and moves. The complete graph previously
passed independent instruction alignment at this same runtime identity; this
measurement adds the distinct-position choice counts.

Evidence: [counting script](kqk_phase_three_choices.py),
[count output](kqk-phase-three-choices-count.log),
[existing instruction verification](kqk-knight-distance.md).
