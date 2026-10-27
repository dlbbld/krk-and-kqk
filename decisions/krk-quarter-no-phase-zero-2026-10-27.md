# KRK quarter-board: phase zero removed, no two-by-two rook quarter cage

Development change, 2026-10-27, on `further-ai-review`, requested by Daniel
after the measurement below.

## Change

- Phase zero ("check for an early finish", Z1 with its three pictures) is
  removed. C1 and B1 still start the mating task at corner opposition.
- The rook quarter cage excludes the two-by-two block, the rook diagonally next
  to the block's corner. At Daniel's request the definition carries the note:
  "Excluding this two-by-two block is essential to avoid stalemate, an
  immediate draw. With the rook diagonally next to the block's corner and
  guarded by our king, Black's king in that corner has no legal move." The
  glossary carries the same definition.
- The explanations keep the mating task (now its own section) and drop the
  phase-zero pictures and the table of phase-zero positions.

## Measurement

| Variant | Starts that mate | Longest | Mean |
| --- | --- | ---: | ---: |
| Before | 175,168 of 175,168 | 36 | 24.956932773 |
| No phase zero, 2×2 cages allowed | 174,764 (404 fail) | 36 | 25.060103912 |
| KRK half-board phase zero A/B, 2×2 allowed | 174,772 (396 fail) | 36 | 25.059094134 |
| KRK half-board phase zero A/B, no 2×2 | 175,168 of 175,168 | 36 | 25.041605773 |
| **No phase zero, no 2×2 (adopted)** | 175,168 of 175,168 | 36 | 25.041605773 |

The adopted method has 177,480 states (before 180,056).

## Controller and checks

`krk::quarter::Play::new` no longer starts the mating task; `cage_size`
returns no cage for a two-by-two block. The document model
(`krk_quarter_instruction_model.py`) and its pairing check, the exit-state and
continuation checkers drop phase zero; the model excludes the two-by-two block.
Tests: the two-by-two block is no cage; the mating task starts with C1; the
entry test no longer covers a KRK quarter-board phase zero.

After the removal no defined term became unused (unused-definition check and
a manual review).

These are implementation checks, not independent reviews or human practice.
