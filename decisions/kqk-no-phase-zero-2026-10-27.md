# KQK methods: phase zero removed

Development change, 2026-10-27, on `further-ai-review`, requested by Daniel
after the measurement in [the phase-zero record](kqk-phase-zero-2026-10-27.md)
and the example games from White Kc1/Qh3 against Ka1.

## Change

Phase zero ("corner opposition", Z1 "Play any mate in one") is removed from
the knight approach, KQK half-board and KQK quarter-board. Each method now
starts with phase one. The explanations and examples of phase zero are
removed. Three definitions became unused and are removed from the methods,
as the unused-definition check requires: bordering edge (all three) and
opposition (knight approach and quarter-board; half-board still uses it in
rank and file play).

Corner-opposition starts now go to phase one. Every mate there is made by a
rule with a written mate ending (C1, B1, A1, M2 or FR4/FF4). Example: White
Kc1/Qh3 against Ka1 previously played 1. Qa3# (Z1); see
[the longest lines](#example) below.

## Controllers and checks

`Rule::Z1` is removed from `kqk::knight_approach` (12 rules), `kqk::half`
(16 rules) and `kqk::quarter` (14 rules), with `Phase::Quick`,
`Phase::Start` and the quarter-board's phase-zero entry. The quarter-board
controller now starts with "proceed to phase one". Tests check that every
legal start has a first move and that corner-opposition starts use phase one.
The two document models, the continuation, exit-state and terminal-choice
checkers drop phase zero. The instruction export now requires a first phase
(zero or one) instead of phase zero.

## Effect

| Method | States before → after | Mean longest line | Longest line | Starts that change |
| --- | --- | --- | --- | ---: |
| Knight approach | 171,108 → 171,044 | 15.509867966 → 15.517175520 | 33 | 368 |
| KQK half-board | 202,372 → 202,356 | 19.282780192 → 19.298059623 | 47 | 328 |
| KQK quarter-board | 293,424 → 293,464 | 15.548398705 → 15.555208016 | 37 | 328 |

All 144,508 legal starts mate in each method. The changed starts took one
White move; they now take at most 6 (knight approach), 9 (half-board) and 6
(quarter-board).

## Example

White Kc1, Qh3 against Black Ka1, longest lines:

- Knight approach: 1. Qh1 (C3) Ka2 2. Qb7 (C1) Ka3 3. Qb5 (K1) Ka2
  4. Qb4 (F3) Ka1 5. Kc2 (M1) Ka2 6. Qb2# (M2).
- KQK half-board: 1. Qh8+ (B3) Ka2 2. Qb8 (B1) Ka3 3. Kc2 (FF5) Ka4
  4. Kc3 (FF5) Ka5 5. Kc4 (FF5) Ka6 6. Kc5 (FF5) Ka5 7. Qa8# (FF4).
- KQK quarter-board: 1. Qh1 (B3) Ka2 2. Qb7 (B1) Ka3 3. Qb5 (A1) Ka2
  4. Qb4 (L1) Ka1 5. Kc2 (M1) Ka2 6. Qb2# (M2).

These are implementation checks, not independent reviews or human practice.
