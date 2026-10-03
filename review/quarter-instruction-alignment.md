# Quarter-board instruction alignment — 3 October 2026

This records the alignment before permission to execute harnesses. Daniel
subsequently authorised execution; the completed checks and the remaining
instruction problem are recorded in [quarter-verification.md](quarter-verification.md).

The ordinary selector and the multi-valued measurement now use the written
quarter-board instructions. Behavioural verification remains pending: Daniel
has prohibited harness runs until he authorises them. No tests, measurements
or replay harnesses were executed for these changes.

## Rule-by-rule changes

| Section | Correspondence with the instructions |
| --- | --- |
| Q1 | Recognise the complete legal entry geometry once at startup; retain all equally shortest mating moves and every Black reply; require every branch to finish within three White moves. Exclude Q1 only from ordinary starts. |
| C1 | Prefer the smallest available protected rook cage, retaining all ties. If none makes a cage, retain every protected rook destination. |
| C2 | Retain both file-then-rank and rank-then-file routes to every protected target; require the first destination not to be attacked by Black. Deduplicate equivalent first moves. |
| B1 | Retain every protected rook move making a cage, including cages of different sizes. |
| B2 | When B1 is unavailable, retain every protected king move making the smallest available cage. |
| B3 | When neither cage creator is available, retain both legal one-square perpendicular rook steps. |
| R1 | Retain every protected rook move making a strictly smaller cage, including one-square and two-square shrinks. |
| R2 | Use the two stated rook-facing orthogonal targets, king distance, every tied target and nearest legal step, and the prescribed blocked-diagonal detour. |
| PR1 / PF1 | Move along the cage axis towards Black as far as protection permits while retaining at least two squares and the same target corner. |
| PR2 / PF2 | Use the fixed corner target. Choose every legal step nearest by king distance, outside the complete cage and protecting the rook. This is Daniel's explicit choice of 3 October. |
| FR1 / FF1 | Enter F only with the last cage and the king on its target; execute the stated mating rook move. |
| FR2 / FF2 | Execute the one-square rook step away from the edge, then complete the prescribed mate after Black enters the corner. There is no F1 king approach. |

The cage helpers now agree on the complete rectangle, including its rook rank,
file and square. Cage size still excludes the bordering rook rank and file.
The current selector applies C before any cage or finish rule. Its exact F
continuation shape supplies the exception after the prescribed waiting move.
The historical selector remains under the explicit name `quarter_legacy`;
the current ordinary selector does not call it or apply its environmental
tie-break controls.

## Every choice and the longest line

`quarter_rule_moves` supplies the explicit, deduplicated allowed set.
`krk_multi quarter-free` computes the maximum over every allowed White move
and every legal Black reply. A stalemate, rook capture, missing move or cycle
in any permitted branch prevents that starting position from being counted
as a forced mate. Failed branches are not discarded.

`quarter-free-worst` uses those same values and checks that its complete mating
line has the measured number of White moves. It reports a position without a
forced mate instead of displaying a shorter successful branch as its longest
line. Q1 uses its own complete all-choices evaluator at startup.

The board-only `krk_daniel qrule` probe reports the actual C/B/R/PR/PF/FR/FF
label and one representative move. That probe must not reapply Q1 during
ordinary play. The older deterministic `full` and `game` modes remain ordinary
representative diagnostics and do not model the startup task or all White
choices. The current complete-method measurement is `krk_multi quarter-free`.
Earlier quarter statistics have been removed from the deterministic self-check;
earlier gate/key experiments now reject use as current-method measurements.

## Documentation and prepared checks

The playing instructions, explanations and concrete examples are separate.
Rank and file cages have separate P and F instructions. The document and
README identify earlier measurements as historical; no earlier percentage or
longest-line figure is a claim about this revision.

Prepared checks cover Q1's entire entry population against the independent
retrograde mate table; C/B/R/P/F examples under every rotation and reflection;
choices previously removed by extra tie-breaks; F's waiting continuation; and
the measurement's longest-choice and failing-branch behaviour. Compilation
checks their syntax and types only. It does not establish their results.

The added instruction module is included in the source-identity lists and the
method-separation harness. Published games and evidence have not been
regenerated. Half-board and KQK method code has not been changed.

Before claiming the revised method always mates, authorise and run the prepared
checks and exhaustive multi-valued measurement, investigate any counterexamples,
and regenerate the applicable evidence. The earlier 985 stalemating starts
cannot yet be classified as resolved or persisting under these rules.
