# KQK half-board: phase zero B removed, phase one entry extended

Development change, 2026-10-27, on `further-ai-review`, proposed by Daniel:
"Please check if we can remove phase zero B. If so, remove it."
Runtime source before: `bf34936d18c8d843`; after: `34496324f395cb47`.

## Change

Phase zero B ("corner finish", ZB1–ZB7) is removed. Phase zero A (corner
opposition, ZA1) remains. Phase one's entry condition becomes:

> **Enter if:** there is no half cage, or the queen is a knight's move from a
> corner and Black's king is in that corner or at king distance one from it.

The added case is the one B1 already excludes as a destination. Example
(Daniel's): Black Ka8, White Kd8 Qc7. A file cage exists, but phase one is
entered; B1 permits Qc8+ and Qc6 to Qc1, each the smallest file cage. Play
then continues as ordinary file-cage play.

The phase-one explanation says why the case enters phase one, and the
examples show Daniel's position. The phase zero B rules, explanation,
example and the corner-finish example games are removed.

Removing phase zero B left eleven definitions unused, which are removed
from the method: available square, queen quarter cage, one-line, one-rank
and one-file cage, final cage, Black's starting corner, cage lock squares,
cage lock square of a one-line cage, support mating square and mating
square, with the finishing table. The glossary gate now requires the
finishing table only in a queen method that defines cage lock squares.

## Controller and checks

`kqk::half` loses `Rule::ZB1`–`ZB7` (17 rules) and the corner-finish
phases and functions. `Play::new` starts in `Phase::Build` (phase one) when
the queen is a knight's move from a corner with Black's king in or next to
it; B1's exclusion uses the same test (`knight_trap`).

- Tests: the ZB tests are replaced by one for Daniel's position in all eight
  orientations and one that corner opposition precedes phase one;
  `phase_zero_entries.rs` expects 376 KQK half-board phase-zero starts.
- `kqk_half_external_corner_finish_check.py` and its PGN are removed; the
  continuation, skipped-condition, exit-state and terminal-choice checkers
  drop the ZB rules.

## Effect

| Measurement | Before | After |
| --- | ---: | ---: |
| Mating / legal starts | 144,508 / 144,508 | 144,508 / 144,508 |
| Position-and-memory states | 202,860 | 202,372 |
| Longest line, White moves | 47 | 47 |
| Mean longest line per start | 19.258089518 | 19.282780192 |
| Longest run of phase-one moves | 3 | 3 |

448 starts change, all longer: by 1 (24 starts), 2 (40), 3 (40), 4 (8),
5 (8), 6 (8), 8 (24), 9 (56), 10 (136), 11 (88), 12 (8) and 13 (8) White
moves. Their longest line was at most 9 and is now at most 19. Daniel's
example, Ka8 against Kd8 Qc7, goes from 5 to 18.

Removing phase zero B without the new entry condition leaves 368 starts
without mate, so the entry change is needed.

These are implementation checks, not independent reviews or human practice.
