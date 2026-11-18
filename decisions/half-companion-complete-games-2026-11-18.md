# Two complete half-board walkthroughs - 2026-11-18

This records the twelve-move examples and checker at commit
`a477c9c75fd62c998d4966b2ff5924adb17f333d`. The current files have since been
revised to show three-move construction; see the
[replacement construction record](companion-cage-construction-2026-11-18.md).
The results below describe the retained earlier snapshot, not the revised games.

Daniel requested a simpler companion: one rank-play game and one file-play
game, beginning without a cage and covering the ordinary rules within each
game. Show Black's mate-trap refusal as a variation, then continue the main
line with Black retreating. This replaces the seven separate main walkthroughs.

## Selected games

The [rank game](../docs/methods/examples/krk-half-illustrated-complete-rank.pgn)
starts with White Kc3/Re7 and Black Kc5, with no half cage:

`1.Re4 Kd5 2.Rh4 Kc6 3.Rh5 Kd6 4.Kd4 Ke6 5.Ra5 Kd6 6.Ra6+ Kc7
7.Kd5 Kb8 8.Rh6 Ka7 9.Kc5 Kb7 10.Rh7+ Ka8 11.Kb6 Kb8 12.Rh8#`

At move 10, the complete refusal variation is
`10...Ka6 11.Rg7 Ka5 12.Ra7#`.

The [file game](../docs/methods/examples/krk-half-illustrated-complete-file.pgn)
exchanges ranks and files throughout, including the variation and captions.
Both games have twelve White moves in each branch. Their main lines show:

| Feature | White move |
| --- | --- |
| Build the first cage, depth five | 1 |
| Evade the attacked rook | 2 |
| Tighten the cage with the ordinary tightening rule | 3 |
| King approach, first diagonal then straight | 4, 7 |
| Rook waiting move | 5 |
| Interior opposition check, shrinking the cage | 6 |
| Tightening square attacked | 8 |
| Mate-trap check: retreat in main line, refusal in variation | 10 |
| Opposition checkmate at the edge | 12 |

The caption at the check introduces both replies. The variation is illustrated
immediately afterwards, before resuming the main line. Four short entry cases
retain phase zero and the alternative cage-building routes. Older PGNs remain
available as retained examples; they are no longer separate main walkthroughs.
The manuscript's references to the former Game 2 now identify it as the
edge-and-corner entry example.

## Quarter-board opening

Daniel also requested that the opening explain connection first and emphasize
the king's guard of the rook as the central feature of cage play, through
construction, reduction and preparation for mate. This describes the existing
plan, without adding a playing condition or changing the separate corner mating
task. Both main PGNs were checked: after connection the rook remains guarded
at every position before the final mating move.

## Verification

The PGNs identify committed production source
`a73d303a62998f82babf30f084705c027b58ff76`, runtime identity
`f22ca3c8c77ccf8d`. The game search used that production controller; no method
instruction or source changed. These are selected illustrative replies, not
claims of optimal defence or new whole-domain measurements.

The [feature checker](../tools/checks/half_companion_complete_games.py) checks
both games and both branches against python-chess and the current stateful
controller. All 48 White choices and their rule labels pass. It also checks
the initially absent cage, depth-five construction, seven-rule coverage,
diagonal-then-straight first approaches, interior check, both mate-trap outcomes,
final opposition mate and absence of repetition or fifty-move draws. The
[result](evidence/half-companion-complete-games-2026-11-18/features.json) is retained.
Controller execution uses Ubuntu/WSL.

Every approach square named in a new main-line caption is checked against the
written coordinate definition. The existing illustrated-game checker also
passes for all 53 retained main lines, covering 464 White choices, all rule
labels and rejection of a deliberately false label; its
[result](evidence/half-companion-complete-games-2026-11-18/all-games.json) is retained.
The document gate passes for 1,761 governing documents.

The half-board companion is rebuilt as 12 pages, down from 16. Its rendered
pages, including both inline variations and returns to the main line, were
visually checked. The quarter-board PDF retains 15 pages; only its opening
page changes visually. The 25-page paper reading copy is rebuilt without
TeX warnings; only the two pages with corrected example references change
visually. The playing instructions and controller remain unchanged.
