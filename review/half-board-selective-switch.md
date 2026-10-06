# Selective diagonal switch to a one-line cage

Measured on 2026-10-06 against release **0.2.0**, commit
`64c6e0ecf4226fc1cbbf98f4ca5392d24e30fa64`.
Branch: `experiment/mandatory-one-strip-switch`.

## Rule being measured

This is a selective addition to the **KRK half-board method**:

- In rank play with cage depth **2–6**, the kings are on the same diagonal,
  two squares apart, with one square between them. Black is on the a-file
  or h-file. If the rook can legally slide along its rank to the square
  between the kings, **it must do so**, establishing a one-file cage.
  Continue with file play after Black's reply.
- Apply the transposed instruction in file play: Black is on rank 1 or 8,
  and the rook moves along its file to the square between the kings,
  establishing a one-rank cage. Continue with rank play.
- With current cage depth **one**, retain the original instructions.
- All other switches retain their original optional status and eligibility.
  Startup Q1, preparation, initial free axis selection, and the other
  instructions are retained. The mandate is applied within the selected axis.

The new rook square is attacked by Black but protected by White's king;
the rook cannot be captured. Recognising the geometric pattern is sufficient:
the player does not have to calculate whether Black's previous move maximised
the delay. Every legal Black reply remains included in the measurement.

## Results

Lengths count **White moves**, including the mating move. Each starting
position's value is its longest continuation over **every permitted White
choice and every legal Black reply**, rather than shortest mate with optimal
White play. The average gives every legal starting position equal weight.
Move-clock draw rules are excluded, as in the release measurement.

| Measurement | Release 0.2.0 | Selective mandate | Difference |
| --- | ---: | ---: | ---: |
| Mating legal starts | 175,168 / 175,168 | 175,168 / 175,168 | No failures |
| Longest line | 47 | **37** | **10 fewer (21.28%)** |
| Mean longest continuation | 21.982188528 | **18.162974973** | **3.819213555 fewer (17.37%)** |
| Reachable position-and-method states | 242,784 | 242,784 | Same state count |

Across all starts, **136,848 (78.12%)** become shorter, **38,320** are
unchanged, and **none** become longer. The largest individual reduction is
**33 moves**, from 44 to 11, at eight symmetric starting positions.
There are 60 starts attaining the old 47-move maximum and 60 attaining the
new 37-move maximum; the two sets of starting positions are identical.

### The requested example

White king **f2**, rook **b3**, Black king **h4**, White to move:

`8/8/8/8/7k/1R6/5K2/8 w - - 0 1`

The release permits both **Rg3** and **Kg2**. The experiment requires
**Rg3**, switching from the five-rank cage to a one-file cage.
The longest continuation falls from **30 to 10 White moves**:

```text
1. Rg3 Kh5 2. Kf3 Kh4 3. Rg8 Kh5 4. Kf4 Kh6 5. Kf5 Kh7
6. Rg1 Kh8 7. Kf6 Kh7 8. Rg2 Kh8 9. Kf7 Kh7 10. Rh2#
```

### A global longest line

White king **a1**, rook **c1**, Black king **b3**, White to move:

`8/8/8/8/8/1k6/8/K1R5 w - - 0 1`

This same start attains both the release maximum of **47** and the
experimental maximum of **37**. One experimental longest line is:

```text
1. Rc8 Kb4 2. Rc2 Kb3 3. Rh2 Kc3 4. Kb1 Kd3 5. Kc1 Ke3
6. Kd1 Kf3 7. Ke1 Kg4 8. Ra2 Kh3 9. Kf1 Kg3 10. Rb2 Kf4
11. Rb3 Ke4 12. Ke2 Kd4 13. Rh3 Kc4 14. Kd2 Kd5 15. Rh4 Ke5
16. Kd3 Kf5 17. Ke3 Kg6 18. Ra4 Kh5 19. Kf3 Kg5 20. Rb4 Kf6
21. Rb5 Ke6 22. Ke4 Kd6 23. Rh5 Kc6 24. Kd4 Kd7 25. Rh6 Ke7
26. Kd5 Kf7 27. Ke5 Kg8 28. Ra6 Kh7 29. Kf5 Kg7 30. Rb6 Kf8
31. Rb7 Ke8 32. Ke6 Kd8 33. Rh7 Kc8 34. Kd6 Kb8 35. Kc6 Ka8
36. Kb6 Kb8 37. Rh8#
```

Black's longest defence changes. For instance, after **10.Rb2**, the old
longest line has **10...Kh3**, permitting the king approach that prolongs
rank play. In the experiment, **10...Kh3** triggers **11.Rg2**; the new
longest line uses **10...Kf4** instead. The exhaustive result includes this
adaptation by Black.

### Largest individual improvement

White king **c1**, rook **c2**, Black king **a3**, White to move:

`8/8/8/8/8/k7/2R5/2K5 w - - 0 1`

The longest continuation falls from **44 to 11**, beginning with mandatory
**1.Rb2**. The PGN evidence includes both complete lines.

## Reproduction and evidence

The released rule implementation in `src/half.rs` is preserved. The
experimental wrapper is `src/half_one_strip.rs`; its separate executable is
`krk_one_strip_experiment`. Existing method selectors still access the
released rules.

```text
cargo test --all-targets
cargo build --release --bins
cargo clippy --all-targets -- -D warnings
python -m unittest discover -s tests -p "test_*.py"
python tools/measure_one_strip.py --output work/one-strip-results --verify-graph
```

The reproduction script compares every starting position, independently
checks both complete graphs with python-chess, recomputes every longest-line
value, verifies the exact selective change against the release choices at
every reachable state, and independently replays 403 complete longest-line
games per version (400 deterministic samples plus three representative starts).
The Rust regression checks cover depths 1–6 in all eight board symmetries and
confirm that a non-diagonal one-line switch remains optional.

All checks passed: **48 Rust tests**, **11 Python tests**, formatting, Clippy
with warnings denied, independent complete-graph verification of both versions,
and **806** complete game replays. The independent policy comparison checked
all **242,784** reachable position-and-method states. Exactly **480** states
change their allowed choices, with **96** at each depth 2, 3, 4, 5 and 6;
all other states retain precisely the release choices. Thus the improvement
comes from a very selective restriction that also shortens earlier positions.

Runtime source identity: `4b2d91e16e14f91e`.

The evidence directory `review/one-strip-experiment/` contains the summary
with all maximum-length starting positions and before/after PGNs. The
reproduction script also exports a CSV containing all 175,168 comparisons.
