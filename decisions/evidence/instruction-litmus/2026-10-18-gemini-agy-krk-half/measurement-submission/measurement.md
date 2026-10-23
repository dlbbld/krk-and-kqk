# Exhaustive Measurement Report: KRK Half-Board (`measurement.md`)

## 1. Frozen First-Stage Artifact Hashes (SHA-256)

Recorded prior to running any measurements (and verified unchanged after measurement):

| File | SHA-256 Hash |
| --- | --- |
| `instructions.md` | `F9C6BA6C45DB7F2714391435C0E3A3CFE0DD0D151122212B7DC861FACC134532` |
| `prompt.md` | `6B89B727FF758B9DB011A4408261538306A862335D9C3560631B426CBDC81227` |
| `02-measure.md` | `808A01A39C136DE6CFB8D0C8894E338CD18442D49B434D92607E6D4C8A3246CF` |
| `reading.md` (frozen Stage 1) | `93D8754BC75F57FED2A72BD33D8C673224C01801C4AC34B7637DD51D56228514` |
| `krk_half.py` (frozen Stage 1) | `95DA72F8A3C725738C9E581D0DB88DF9F24EEB5B9CFFB1C86DC7D8C99A94D263` |
| `access.md` (frozen Stage 1) | `8CC9E3FA12DCAD3F7F642313CC5A2ECB85FD1F39A83067C49AED582FC02FD396` |

The method selector (`select_candidates` in `krk_half.py`) was kept completely unchanged from Stage 1.

---

## 2. Independent Derivation of Legal Starting Positions (`175,168`)

We consider all legal chess positions with White's king (`wk`), White's rook (`wr`), and Black's king (`bk`), with White to move, half-move clock `0`, no castling rights, and no en-passant square.

1. **Non-adjacent king placements `(wk, bk)`**:
   - `bk` on one of the $4$ corners ($3$ adjacent squares each): $4 \times (64 - 4) = 240$ pairs.
   - `bk` on one of the $24$ non-corner edge squares ($5$ adjacent squares each): $24 \times (64 - 6) = 1{,}392$ pairs.
   - `bk` on one of the $36$ interior squares ($8$ adjacent squares each): $36 \times (64 - 9) = 1{,}980$ pairs.
   - Total valid `(wk, bk)` king pairs $= 240 + 1{,}392 + 1{,}980 = 3{,}612$.

2. **Valid placements of White's rook `wr` (so `bk` is not in check on White's turn)**:
   - Among the $62$ squares not occupied by `wk` or `bk`, `wr` may stand on any square from which it does not attack `bk` along `bk`'s rank or file.
   - When `wk` shares neither rank nor file with `bk`, all $7 + 7 = 14$ other squares on `bk`'s rank and file are unobstructed and forbidden for `wr`, leaving $62 - 14 = 48$ valid squares for `wr`. Across all $3{,}612$ pairs, a baseline of $48$ squares per pair gives $3{,}612 \times 48 = 173{,}376$.
   - When `wk` shares a rank or file with `bk` (at distance $\ge 2$), `wk` occupies one of the $14$ squares on `bk`'s rank/file (so only $13$ other squares lie on `bk`'s rank/file) **and** shields all squares strictly behind `wk` along that ray. On a single 8-square line, summing $(1 + \text{squares behind } wk)$ over all non-adjacent ordered pairs `(bk, wk)` yields $112$ additional valid `wr` placements per line. Across all $16$ lines ($8$ ranks + $8$ files), this adds $16 \times 112 = 1{,}792$ legal positions.
   - Total legal KRK starting positions with White to move:
     $$173{,}376 + 1{,}792 = 175{,}168.$$

Independent enumeration of all $64 \times 63 \times 62 = 249{,}984$ distinct piece triples filtered by `board.is_valid()` in `python-chess` confirms exactly **`175,168`** legal starting positions.

---

## 3. Primary Measurement Results (Default Interpretation: `cage=unattacked`, `b1=either_type_smallest`)

Under the primary interpretation implemented as default in `krk_half.py`:
- **Cage after White's move (`cage_reading="unattacked"`)**: A move makes a cage in `B1` only if the black king does not attack the rook (`king_distance(wr, bk) > 1`).
- **`B1` choice (`b1_reading="either_type_smallest"`)**: In `B1`, White may choose either the smallest achievable rank cage or the smallest achievable file cage (`"which of the two is free"`).

| Indicator | Result |
| --- | --- |
| Legal starting positions examined | `175,168` |
| Starts that mate under every choice and reply | `175,168` (`100.0%`) |
| Maximum $L(s)$ across all starts | `47` |
| Mean $L(s)$, weighting each starting position once | `22.018679` (`3,856,968 / 175,168`) |
| Failure types and number of affected starts | `0` (missing/illegal: `0`, stalemate: `0`, rook loss: `0`, repetition/cycle: `0`, $>50$ moves: `0`) |
| Exhaustive run and draw checks complete? | `Yes` (all candidate ties, all Black replies, 50-move limit, and actual board-history repetition on both White and Black turns verified) |

---

## 4. Separate Results for Competing Interpretations

As documented in `reading.md` and supported by flags in the frozen `krk_half.py`, we also measured the three alternative combinations of competing readings:

### Variant 2: `cage=unattacked`, `b1=global_smallest`
(`B1` compares the depth of the smallest achievable rank cage against the depth of the smallest achievable file cage and only allows both on a depth tie.)

| Indicator | Result |
| --- | --- |
| Legal starting positions examined | `175,168` |
| Starts that mate under every choice and reply | `175,168` (`100.0%`) |
| Maximum $L(s)$ across all starts | `47` |
| Mean $L(s)$, weighting each starting position once | `20.702959` (`3,626,496 / 175,168`) |
| Failure types and number of affected starts | `0` across all categories |
| Exhaustive run and draw checks complete? | `Yes` |

### Variant 3: `cage=legal_capture`, `b1=either_type_smallest`
(Lines 29–30 `"the black king cannot capture the rook"` interpreted as Black having no legal capture move $K\times R$, allowing `B1` to place the rook adjacent to Black's king if defended by White's king.)

| Indicator | Result |
| --- | --- |
| Legal starting positions examined | `175,168` |
| Starts that mate under every choice and reply | `175,168` (`100.0%`) |
| Maximum $L(s)$ across all starts | `47` |
| Mean $L(s)$, weighting each starting position once | `21.982189` (`3,850,576 / 175,168`) |
| Failure types and number of affected starts | `0` across all categories |
| Exhaustive run and draw checks complete? | `Yes` |

### Variant 4: `cage=legal_capture`, `b1=global_smallest`

| Indicator | Result |
| --- | --- |
| Legal starting positions examined | `175,168` |
| Starts that mate under every choice and reply | `175,168` (`100.0%`) |
| Maximum $L(s)$ across all starts | `47` |
| Mean $L(s)$, weighting each starting position once | `20.667154` (`3,620,224 / 175,168`) |
| Failure types and number of affected starts | `0` across all categories |
| Exhaustive run and draw checks complete? | `Yes` |

> **Note on Stage 1 manual hypothesis regarding `legal_capture`**: In `reading.md` (Section 2.A), we hypothesized from manual inspection that in `k7/2K1R3/8/8/8/8/8/8 w - - 0 1` (`bk=a8, wk=c7, wr=e7`), `cage_reading="legal_capture"` would allow `1. Rb7` (stalemate). Exhaustive measurement revealed `0` stalemates under `legal_capture` because in `bk=a8, wk=c7, wr=e7`, White's king on `c7` physically blocks the rook on `e7` from moving along rank 7 to `b7` (`Re7-b7` is not a legal rook move), whereas if the rook starts on the b-file (`b1`–`b6`) a file cage already exists before Move 1 (skipping Phase 1), and if `wk` stands on `c6` with `wr` on rank 7 (`d7`–`h7`) a rank cage already exists before Move 1 (also skipping Phase 1). Thus, all four interpretation variants achieve a 100% win rate (`175,168 / 175,168`).

---

## 5. Verification of Actual Board-History Repetition (Both Turns) and Draw Rules

1. **No cycles in `(board, method_state)`**:
   - Across all four interpretation variants, bottom-up topological resolution (Kahn's algorithm) resolved 100% of reachable `(board, method_state)` nodes (`317,456` White nodes and `47,200` Black nodes in the default variant; `0` unresolved nodes).
2. **No actual board-history repetition (`(wk, wr, bk, turn)`) on either White's turn or Black's turn**:
   - Because all legal Black replies from any Black-to-move board `(wk, wr, bk)` are explored, any repetition of a Black-to-move board `(wk, wr, bk)` with the same `MethodState` immediately creates a directed cycle in the `WhiteNode` graph.
   - Could a board position `(wk, wr, bk, turn)` repeat along a path with *different* `MethodState` values?
     - Phase 1 states (`state=None` with no cage, or `state=B1`) have no cage, whereas Phase 2/3 states (`PHASE2`, `FR1`, `FR3`, `FF1`, `FF3`) always have a cage; since cage existence is a pure property of piece coordinates `(wk, wr, bk)`, no Phase 1 position can ever match a Phase 2/3 position.
     - Within Phase 3, `mode` (`rank` or `file`) is invariant once chosen, and at every position where `FR3` (or `FF3`) is reachable (`|bk_coord - wr_coord| == 1` immediately after a check in `FR4`/`FF4`), `evaluate_phase3(..., "FR3")` produces the exact same candidate moves and transitions as `evaluate_phase3(..., "FR1")` (`0` differences across all `175,168` positions).
     - Similarly, on any branch entering Phase 2/3 from `state=None` or `state=PHASE2`, the transitions for the chosen `rank` or `file` branch are identical to `FR1` or `FF1`.
   - Consequently, not even a **2-fold board repetition** (let alone a 3-fold repetition draw) occurs on either White's turn or Black's turn along any permitted continuation from any of the `175,168` legal starting positions.
3. **Fifty-move rule**:
   - Since the maximum length across all starts and all branches is $L(s) = 47$ White moves ($93$ half-moves, ending in checkmate on White's 47th move), no line ever reaches the 50-move limit ($100$ half-moves).

---

## 6. Longest-Line Example ($L(s) = 47$ White Moves)

- **Starting FEN**: `8/8/8/8/8/1k6/8/K1R5 w - - 0 1` (`wk=a1, wr=c1, bk=b3`)
- **Longest permitted mating line ($L(s) = 47$ White moves, annotated with selecting rules)**:

```pgn
[Event "KRK Half-Board Longest Permitted Line"]
[SetUp "1"]
[FEN "8/8/8/8/8/1k6/8/K1R5 w - - 0 1"]
[Result "1-0"]

1. Rc8 {B2} Kb4 2. Rc2 {B1} Kb3 3. Rh2 {S1->FR3} Kc3 4. Kb1 {FR5} Kd3
5. Kc1 {FR5} Ke3 6. Kd1 {FR5} Kf3 7. Ke1 {FR5} Kg4 8. Ra2 {FR2} Kh3
9. Kf1 {FR5} Kg3 10. Rb2 {FR6} Kh3 11. Kg1 {FR5} Kg4 12. Rb3 {FR1} Kf4
13. Kf2 {FR5} Ke4 14. Ke2 {FR5} Kd4 15. Rh3 {FR6} Kc4 16. Kd2 {FR5} Kb4
17. Kc2 {FR5} Ka4 18. Kb2 {FR5} Kb5 19. Rh4 {FR1} Kc5 20. Kc3 {FR5} Kd5
21. Kd3 {FR5} Ke5 22. Ra4 {FR6} Kf5 23. Ke3 {FR5} Kg5 24. Kf3 {FR5} Kh5
25. Kg3 {FR5} Kg6 26. Ra5 {FR1} Kf6 27. Kf4 {FR5} Ke6 28. Ke4 {FR5} Kd6
29. Rh5 {FR6} Kc6 30. Kd4 {FR5} Kb6 31. Kc4 {FR5} Ka6 32. Kb4 {FR5} Kb7
33. Rh6 {FR1} Kc7 34. Kc5 {FR5} Kd7 35. Kd5 {FR5} Ke7 36. Ra6 {FR6} Kf7
37. Ke5 {FR5} Kg7 38. Kf5 {FR5} Kh7 39. Kg5 {FR5} Kg8 40. Ra7 {FR1} Kf8
41. Kf6 {FR5} Ke8 42. Ke6 {FR5} Kd8 43. Rh7 {FR6} Kc8 44. Kd6 {FR5} Kb8
45. Kc6 {FR5} Ka8 46. Kb6 {FR5} Kb8 47. Rh8# {FR4} 1-0
```

---

## 7. Reproducible Measurement Code and Commands

- **Method source**: [krk_half.py](file:///C:/temp/agy/krk_half.py)
- **Measurement harness**: [measure_harness.py](file:///C:/temp/agy/measure_harness.py)
- **Raw JSON output**: [measurement_results.json](file:///C:/temp/agy/measurement_results.json)
- **Command to reproduce full measurement**:
  ```powershell
  python -u C:\temp\agy\measure_harness.py
  ```
- **Hashes of all frozen Stage 1 & Stage 2 artifacts**:
  See Section 1 above and below after freezing `measurement.md` and `measure_harness.py`.
