# KQK: queen knight distance and valid cages

Development decision and verification, 2026-10-08. Runtime source identity:
`c8f7fee9c367a45f`. Publication readiness remains pending.

## Terminology and structure

The current instructions drop the L-cage definition and the name L-distance.
Knight distance is the geometric relation; **queen knight distance** means
our queen at knight distance from Black's king. Cage validity is a separate
requirement, stated once in How to perform the instructions: every move in
phases two and three must keep the cage valid. This preserves the existing
corner-stalemate safeguard without hiding it in a compound term.

C1 is now **Build a valid cage**. Phase two brings the queen to knight distance;
its Information states the two-White-move bound and that only the queen moves.
Its goal is queen knight distance. Phase three reaches the final cage, entering
with a valid cage, no final cage and queen knight distance. The general phase
instructions still remember completion before Black leaves knight distance.
H2 is **Invert** and H3 **Follow**. The cage-size permission sentences in L1 and
H3 are removed. Phase one's bound likewise moves from Goal to Information.

The implementation's phase names are now ReachKnightDistance and ReachFinalCage.
Current rule titles, instruction checking and fixtures use the new terminology.
Dated historical research reports retain their original vocabulary.

## Follow can enlarge the cage

The claim that H3 never increases cage size is false. Across 30,176 H3 states,
all 36,424 permitted queen choices have these effects:

| Cage size after Follow | White choices |
| --- | ---: |
| Smaller | 28,648 |
| Equal | 2,144 |
| Larger | 5,632 |

Each increasing choice comes from a different remembered state. The largest
increase is four squares. With White Ka1/Qb2, Black Kd1, H3 requires Qc3:
the cage changes from files b–h/ranks 1–2 (**14 squares**) to files c–h/ranks
1–3 (**18 squares**). Both cages are valid and the move does not cross Black's
rank or file. Cage boundaries count, as in the existing definition.

Thus removing the permission sentence must not introduce a shrinking condition.
H3 still permits every valid-cage move to another queen square at knight distance
that does not cross Black's rank or file.

## Verification and unchanged play

All 26 KQK instruction tests pass. Formatting, Clippy with warnings denied,
the release build and document-link checks pass. Independent python-chess
instruction alignment checks all 173,468 states, all 473,176 White choices and
every next phase. It independently reproduces the complete Follow-size counts
and the four-square maximum increase.

The complete graph matches the preceding verified implementation
(`22e6b808595d787c`) record by record after mapping the renamed phase memory
and rule titles. All 173,468 nodes and 1,671,104 edges retain the same positions,
White choices, Black replies, phase transitions, rule numbers, failure flags
and longest-line values. Its preceding independent graph replay therefore
still applies to the identical graph structure and values.

All **144,508 legal starts mate under every permitted choice and reply**.
The maximum remains **32 White moves**, with mean longest line
**14.201677416 White moves**. Move-clock draw rules are excluded. Phase one
still takes at most three White moves and phase two at most two; the complete
documented game still mates in 13.

Evidence: [current audit](evidence/kqk-knight-distance-audit.log),
[instruction alignment](evidence/kqk-knight-distance-alignment.log),
[graph comparison](evidence/kqk-knight-distance-graph.log), and
[preceding exhaustive replay](kqk-l-cage-inversion.md).
