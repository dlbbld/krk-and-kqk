# How much mate recognition does Knight Follow need on move one?

Reviewed commit `2ab8e671`, adopted runtime source identity `fc46cb6b5a29dbd7`. This follow-up compares two proposed opening rules using the patched L and O graphs, runtime source identity `438ea4a5d5efde1e`. It changes no playing instruction.

## KF-1 follow-up. A single corner pattern suffices

I recommend the once-only guarded diagonal corner mate from the [previous review](knight-follow-opening-mate-second-opinion-2026-11-25.md), followed by reading O's ordinary cage play. Its cage-building and knight-distance rules exclude the two-by-two block. On the opening turn, a player can skip the mate check as soon as they see that Black's king is away from the corner. At a corner there is exactly one square to inspect.

> **Phase zero — corner mate.** Before the first move, if Black’s king is in a corner and our king guards the square diagonally next to it, move our queen there if she can reach it. This is mate. Otherwise proceed to phase one.

The following results cover every legal White-to-move KQK start with the clock at zero. For each start satisfying the opening rule, every allowed choice mates in one. The other starts take their exact longest-game values from O. This replaces the first choice only. I also checked that none of O’s special phase-one mating states has an incoming move, so moving that check out of the phase leaves no later invocation to reproduce.

| Once-only opening rule before ordinary play | Starts supplying a move | Starts guaranteed to mate | Longest in White moves | Mean of each start’s longest game |
| --- | ---: | ---: | ---: | ---: |
| Guarded queen diagonally next to the cornered king | 192 | 144,508 | 31 | 14.382788496 |
| Any legal mate in one | 2,448 | 144,508 | 31 | 14.308328951 |

Daniel's diagram has White Kd3, Qa1 and Black Kc1. It shows a completed mate with **Black** to move. The supplied White-to-move FEN already has Black in check, so it is outside the starting domain. The queen on a1 covers b1, d1 and b2. The white king covers c2 and d2. The same diagram illustrates why the universal rule takes more recognition. An edge-line mate can use offset kings even away from a corner. In 328 legal starts, every immediate mate uses this off-corner offset pattern. The book could illustrate the position without making it a required opening test.

**Correction to the earlier experiment discussion.** The claim that a cage move can give mate only on the first move does not hold for reading L's phase two. With White Kc1, Qf1 against Black Ka2, White has no mate in one. The permitted line **1. Qb5 Ka1 2. Qb2#** ends in a phase-two mate. The experimental graph labels its adjacent-line rule with the old shrink label. In the drafted wording it is 2.2. I found 72 such phase-two mating states reached directly after one White move and one Black reply from starts without a mate in one. This is why the opening check alone does not remove incidental mates from ordinary play. Reading O supplies the additional cage exclusion and has no such later mate.

## Reproduction

Use the patch `knight-follow-skip-shrink-2026-11-24/experiment-switch.patch` at commit `536adae4` on source commit `70a9ac13`. Build the patched `kqk_daniel` in release mode. Export `--knight-follow graph` once with `KF_SKIP=12` (L) and once with `KF_SKIP=15` (O). Both graphs were regenerated in Ubuntu through WSL. Run [the opening checker](knight-follow-opening-mates/verify.py) with Python, python-chess, and the paths to the L and O graphs in that order.

The checker first enumerates mated boards, then tests every legal White move against them across the starting domain. It considers king moves as well as queen moves. It compares per-start values after applying the opening rules. This is a design experiment, not an independent review of final playing instructions.
