# KQK H1: remove the redundant crossing condition

Development decision and verification, 2026-10-08. Runtime source identity:
`1e7cc6cccea55433`. Publication readiness remains pending.

H1 now reads: **Build the final cage. If a queen move can make the final cage,
play it.** The implementation and independent instruction evaluator likewise
consider all legal final-cage queen moves, without a rank/file-crossing test.
H2 retains its own crossing restrictions for making L cages.

The exhaustive crossing check examined all 39,104 reachable phase-three states
and found 2,472 final-cage moves, none crossing Black's rank or file. Removing
this condition therefore simplifies the instructions without changing play.

The scope matters: among arbitrary valid, non-final cages, 192 crossing
final-cage moves do exist. Their starts belong to phase two. For example,
White Kh8/Qe1, Black Ka2 permits Qb4 across Black's second rank, safely making
the final cage. This check does not change phase two's instructions.

## Verification

The release build's exported graph was compared record by record with the
immediately preceding verified implementation (`3b7b4fc144d49b37`). All
173,468 nodes and 1,674,368 edges are identical apart from the source header:
every White choice, Black reply, remembered phase, rule label, failure flag and
longest-line value is unchanged. The graph still has 474,520 White choices.

The current audit again reports **144,508 / 144,508 legal starts mating**, zero
failures, a **32 White-move maximum**, and mean longest line **14.235170371**.
Formatting, Clippy with warnings denied, the release build and document-link
checks pass. Windows Application Control blocked the targeted KQK test
executable on this run; no policy bypass was attempted. The complete exported
graph comparison ran successfully.

Evidence: [graph comparison](kqk-h1-simplification-graph.log),
[current audit](kqk-h1-simplification-audit.log), and the
[preceding exhaustive verification](kqk-final-cage-priority.md), including
independent instruction alignment and graph replay.
