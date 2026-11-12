# KRK half-board: phase zero Stalemate trap — 2026-11-12

Daniel decided that the corner stalemate trap gets its own **phase zero**,
which mates with three rook moves. It replaces rule **1.0 Stalemate trap** of
phase one. His answers: "Yes, phase zero" to adopting it, and "Include them"
to entering from the shape alone.

## The rule

**Enter if:** Black's king is in a corner, the kings are in opposition, and
either the kings share a rank and the rook stands on the neighbouring rank,
or the kings share a file and the rook stands on the neighbouring file.
No half-cage test is part of the entry. Phase zero is entered only from a
starting position; phases go forward only.

**0.1 Stalemate trap** is one rule with two cases, rank first. Our king stays
where it is.

1. Move the rook one line further from the kings' shared line.
2. Move the rook along its new line to any square where Black's king does not
   attack it.
3. Move the rook along that line onto the edge line of Black's king: mate.

Rank case, White Kc1, Rf2 v Black Ka1, White to move:
**1. Rf3 Ka2 2. Rc3 Ka1 3. Ra3#**.
File case, White Ka3, Rb6 v Black Ka1, White to move:
**1. Rc6 Kb1 2. Rc3 Ka1 3. Rc1#**.

Phase one keeps **1.1–1.4** as before 1.0 existed: 1.1 Half cage now,
1.2 Enter an empty edge line, 1.3 Go to a corner, 1.4 Go to another corner.
Phase two is unchanged.

## What changes

The shape has **56** legal White-to-move starts: 48 without a rook half cage
and 8 with the rook next to Black's king, for example White Ka3, Rb2 v Black
Ka1: 1. Rc2 Kb1 2. Rc3 Ka1 3. Rc1#. Play changes only from these starts.
Earlier rules needed up to 11 White moves there.

| Measurement | Core | Optional optimization |
| --- | ---: | ---: |
| Starts mated | 175,168 / 175,168 | 175,168 / 175,168 |
| Longest line, White moves | 37 | 31 |
| Mean longest line | 18.143610705 | 16.770574534 |
| Earlier mean | 18.146076909 | 16.773040738 |
| Reachable states | 242,840 | 241,040 |

Runtime source identity at measurement: `bf969bae30f49444`.

## Checks

- `tests/phase_zero_entries.rs` enumerates the shape independently of the
  controller: 56 starts, 288 lines (48 × 5 + 8 × 6), every line three rook
  moves ending in mate, Black with one reply each time.
- The exit-state check reads phase zero's exit state as mate; the
  continuation check splits 0.1 into its two cases, requires the file case to
  mirror the rank case and follows steps 1 → 2 → 3; the move-choice check
  requires the uniqueness marker on steps 1 and 3 only.
- The half-board examples and the illustrated trap game were regenerated.

## Consequences

- Grok's independent review recorded in `ffcb9ca` covered the candidate with
  rule 1.0, before this change.
- The [B0 adoption pairing](krk-half-b0-adopted-2026-10-28.md) describes the
  earlier source. It no longer covers play from the 56 trap starts; the
  measurement and checks above do.
- Historical decisions, frozen review inputs and evidence keep **B0** and
  **1.0**. The model identifier of the new rule is Z1 with steps Z1.1–Z1.3.
- The illustrated companion's provenance pins were already out of date
  before this change and are not repaired here.
