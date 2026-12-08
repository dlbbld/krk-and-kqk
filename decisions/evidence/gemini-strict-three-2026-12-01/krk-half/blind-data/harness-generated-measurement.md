# Measurement Report: KRK Half-Board (`measurement.md`)

## Summary Table

| Indicator | Result |
| --- | --- |
| Legal starting positions examined | 175,168 |
| Starts that mate under every choice and reply | 175,168 |
| Maximum L(s) across all starts | 37 |
| Mean L(s), weighting each starting position once | 18.143611 (3178180/175168) |
| Failure types and number of affected starts | None (0 affected starts) (union failed starts: 0) |
| DEEP RED instruction/continuation mismatches and affected starts | 0 nodes, 0 affected starts ({}) |
| One-move claim violations, rules and affected starts | 0 nodes, 0 affected starts ({}) |
| Instruction-gap results, rules and affected starts | 0 nodes, 0 affected starts ({}) |
| Exhaustive run and draw checks complete? | Yes (exhaustive KRK start enumeration; cycles, cross-memory 2nd/3rd board repetition on both turns, and 50-move limit all checked) |

## Universally Successful Starts Cohort

- **Cohort:** `universally_successful_starts`
- **Denominator:** `175,168`
- **Exact sum of L(s):** `3,178,180`
- **Range of L(s):** min `1`, max `37`
- **Mean L(s) on cohort:** `18.143611` (`3178180/175168`)

## Frozen Input and Harness SHA-256 Hashes

- `instructions.md`: `2be3ea6db90f9e6a342ea10007eccb246f9ee9f3f362136bdb9950e810dc2e8c`
- `prompt.md`: `bcd74f9c65a077d5638b3132658fa28583a3c8ae4d845ef2567855de775e84c7`
- `02-measure.md`: `58c8c97fb696ebdc00577b4ab8bc744f2dd6c9eaf51994b1150164a59764f1df`
- `reading.md`: `815b4092ce727dd7c3262b104bae4115c13e8d323d3c4d56dc004070611e7f01`
- `selector.py`: `a3dfb5cda226470862b0e341d2347bf7439a08eed56f55bb9171ac89ee3f0f9c`
- `measure_harness.py`: `5206401bce79f0e7e79933e1f8f4f16b6f764b48f7c86236111de7ca6422a651`
- `run-measure.sh`: `a7d2556434e50dadf06886cdf81babff3eb8d450162e7d909b9bee230af87a5a`

## Run Provenance

- **Command:** `/usr/bin/python3 /work/measure_harness.py --all-starts --resume --checkpoint-every 50000 --out-dir /work/blind-results --report-md /work/measurement.md`
- **Started (UTC):** `2026-12-01T08:56:48Z`
- **Completed (UTC):** `2026-12-01T08:57:38Z`
- **Peak RSS:** `515.33 MiB`

## Longest Permitted Mating Line Witness

- **Starting FEN:** `8/8/8/8/8/1k6/8/K1R5 w - - 0 1`
- **Length L(s):** `37` White moves (`73` plies)
- **Final FEN:** `7R/8/8/8/8/8/5K1k/8 b - - 73 37`
```pgn
[Event "KRK Half-Board Measurement Witness"]
[Site "/work"]
[FEN "8/8/8/8/8/1k6/8/K1R5 w - - 0 1"]
[SetUp "1"]
[Result "1-0"]

1. Rh1 {1.3} Kc3 2. Rb1 {1.1} Kd2 3. Rb8 {2.F2} Kc3 4. Ka2 {2.F6} Kc4 5. Ka3 {2.F6} Kc5 6. Ka4 {2.F6} Kc6 7. Ka5 {2.F6} Kd7 8. Rb1 {2.F2} Kc6 9. Rb2 {2.F7} Kc7 10. Ka6 {2.F6} Kd6 11. Rc2 {2.F1} Kd5 12. Kb5 {2.F6} Kd4 13. Rc8 {2.F7} Kd3 14. Kb4 {2.F6} Ke4 15. Rd8 {2.F1} Ke5 16. Kc4 {2.F6} Ke6 17. Kc5 {2.F6} Kf7 18. Rd1 {2.F2} Ke6 19. Rd2 {2.F7} Ke7 20. Kc6 {2.F6} Kf6 21. Re2 {2.F1} Kf5 22. Kd5 {2.F6} Kf4 23. Re8 {2.F7} Kf3 24. Kd4 {2.F6} Kg4 25. Rf8 {2.F1} Kg5 26. Ke4 {2.F6} Kg6 27. Ke5 {2.F6} Kh7 28. Rf1 {2.F2} Kg6 29. Rf2 {2.F7} Kg7 30. Ke6 {2.F6} Kh6 31. Rg2 {2.F1} Kh5 32. Kf5 {2.F6} Kh4 33. Rg8 {2.F7} Kh3 34. Kf4 {2.F6} Kh2 35. Kf3 {2.F6} Kh1 36. Kf2 {2.F6} Kh2 37. Rh8# {2.F4} 1-0
```

## Untested Claims and Required Interpretations

- **Interpretations inherited from Stage-1 frozen `selector.py`:** See `reading.md` Sections 2–5 (candidate legality filtering via `python-chess`, scoping `'such a move'` over safe rook moves in `1.1`, evaluating rule conditions separately from candidate generation so broken guarantees raise `InstructionGap`, and tracking `(move, rule, next_memory)` branches separately when both half cages exist at Phase two entry).
- **Human usability claims:** Not tested by algorithmic enumeration (`usability.md` predictions remain empirical hypotheses about human play).
