# Fastest method mates from the three longest-game starts

Development measurement, 2026-10-08. Runtime source identity:
`c8f7fee9c367a45f`. Only moves permitted by the current KQK instructions are used.
No playing rule was changed.

| Position | Initial pieces | Fastest guaranteed against best defence | Absolute shortest with cooperative Black | Longest permitted line |
| --- | --- | ---: | ---: | ---: |
| 1 | White Ka1, Qh3; Black Kc2 | 21 | 11 | 32 |
| 2 | White Kb1, Qa1; Black Kd2 | 20 | 9 | 32 |
| 3 | White Kc1, Qb1; Black Ke2 | 15 | 7 | 32 |

All lengths count White moves, including the mating move.

## Fastest guaranteed play

White chooses the fastest among the moves permitted by the first applicable
instruction. Black chooses replies that delay mate as long as possible against
that White policy. These bounds are exact: White can guarantee them, and Black
can prevent a faster forced mate under the method.

Download [all three games against best defence](evidence/kqk-fastest-examples/best-defence-three-games.pgn),
or [game 1](evidence/kqk-fastest-examples/best-defence-1.pgn),
[game 2](evidence/kqk-fastest-examples/best-defence-2.pgn),
[game 3](evidence/kqk-fastest-examples/best-defence-3.pgn).

Read the explanations before the complete move list:
[game 1 by phase](evidence/kqk-fastest-examples/walkthrough-1.md),
[game 2 by phase](evidence/kqk-fastest-examples/walkthrough-2.md),
[game 3 by phase](evidence/kqk-fastest-examples/walkthrough-3.md).
Each explains why the rules supply the moves and exactly when a phase starts
and ends. The [explanatory PGNs](evidence/kqk-fastest-examples/phase-walkthroughs.pgn)
also include these decisions as move comments.

The written instructions permit these choices but do not specify this optimizing
policy. These figures therefore differ from the 32-move maximum over all White
choices. This is optimization within the method, not unrestricted tablebase play.

## Absolute shortest lines

Here both White and Black choose moves that minimize the time to mate. These are
the shortest possible method-compliant games, rather than guarantees against
resistance.

Download [all three cooperative games](evidence/kqk-fastest-examples/cooperative-three-games.pgn),
or [game 1](evidence/kqk-fastest-examples/cooperative-1.pgn),
[game 2](evidence/kqk-fastest-examples/cooperative-2.pgn),
[game 3](evidence/kqk-fastest-examples/cooperative-3.pgn).

## Calculation and verification

The complete graph was restricted to every state reachable from these three
starting positions, retaining all White choices and Black replies: **2,389
position-and-memory states**. The executable and graph identities were checked
against the historical checkout named above.

At each White state, evaluate each permitted White move by the longest successor
under Black's replies, then choose the smallest such value. Add one for the
current White move; a terminal mating move has value one. For cooperative play,
use the shortest successor instead. The existing all-choice maximum strictly
decreases along every graph edge, so both recurrences can be evaluated exactly
in increasing order of that maximum.

For every one of the 2,389 reachable states, the independent instruction checker
agreed with the graph's complete White move set, first applicable rule and next
phase. Python-chess independently checked every Black reply set and resulting
position, including terminal checkmates. Every exported game was also replayed
against the instructions and verified to end in mate at its calculated length.

For historical reproduction, use commit `0c86e9f`, source
`c8f7fee9c367a45f`, and its original `review/` scripts. Build that checkout,
export its KQK graph, and run
`python review/kqk_fastest_examples.py <historical-graph.tsv>`.
The relocated driver refuses today's source.

Evidence: [calculation script](../tools/checks/kqk_fastest_examples.py),
[exact measurements and game moves](evidence/kqk-fastest-examples/measurement.json),
[original 32-move examples](kqk-longest-examples.md).

The phase explanations can be regenerated with
`python review/kqk_explain_fastest_games.py` in that same historical checkout. This checks the applicable rules,
phase changes, the blocked queen alternatives at H4, and target-band distances
against the independent instruction functions before writing the explanations.
