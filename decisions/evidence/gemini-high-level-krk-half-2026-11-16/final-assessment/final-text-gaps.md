# Final Report on Instruction Sufficiency and Text Gaps (`final-text-gaps.md`)

This final report completes **Task 4** of [prompt.md](file:///work/prompt.md#L151-L166) using our frozen reading ([reading.md](file:///work/reading.md)), our independent implementation ([krk_method.py](file:///work/krk_method.py)), our bounded verification controls ([test_verification_controls.py](file:///work/test_verification_controls.py)), and the complete exhaustive enumeration outputs in `/work/independent-results/` ([measurement.md](file:///work/independent-results/measurement.md), [per-start.tsv](file:///work/independent-results/per-start.tsv), and [reached.tsv](file:///work/independent-results/reached.tsv)).

We explicitly distinguish:
- **Retracted initial observations** (disproven by our bounded controls and exhaustive enumeration),
- **Verified results** (tested across all `175,168` legal starting positions and `313,336` reachable White states), and
- **Optional wording / terminology suggestions** (kept short and separate from findings).

---

## 1. Needed Help

**Verified Conclusion:** The authoritative sections of [method.md](file:///work/method.md)—"Definitions" (lines 28–89), "How to follow the instructions" (lines 90–134), and "Playing instructions" (lines 135–268)—**were sufficient everywhere on their own** to settle the implementation of every phase, rule, tie-break, remembered state, and continuation. No rule required importing logic from the "Explanations" section, the worked examples, or `/work/companion/` to decide what a rule means or which moves it permits.

During our initial reading, we cross-checked three concise phrases in the playing instructions against the Explanations and confirmed that the definitions and playing instructions already settle them:

1. **Rule `1.1 Half cage now` (*"If the rook can make a half cage by moving to a square..."*, [method.md](file:///work/method.md#L168-L172)):**
   - Settled directly by the definitions of **Rank cage**, **File cage**, **Half cage**, and **Depth** (lines 39–50). Furthermore, because Phase 1 is entered only when no half cage exists (line 165) and rules `1.2`–`1.4` always place the rook on one of the four outer edge lines (`rank 1`, `rank 8`, `a-file`, `h-file`), where a half cage is geometrically impossible, no half cage ever exists on the board at the start of a turn that checks `1.1`. (Confirmed in "Explanations", lines 475–479, e.g., on `8/8/k7/8/2K5/8/8/3R4 w - - 0 1`, where `1.1` permits `d1b1` and `d1d5`).
2. **Rules `2.R2` and `2.F2` (*"but that square is attacked"*, [method.md](file:///work/method.md#L205-L208) and [L239-L242](file:///work/method.md#L239-L242)):**
   - Immediately follows `2.R1`/`2.F1` (*"moving the rook to a square Black's king does not attack"*), and in KRK Black's only piece is Black's king, so *"attacked"* unambiguously means attacked by Black's king. (Confirmed in "Explanations", lines 598–600, e.g., on `8/8/8/8/2k5/8/1R6/K7 w - - 0 1`).
3. **Rules `2.R5(1)`, `2.R7`, `2.F5(1)`, and `2.F7` (*"If it is already on that file [or rank], move it one square inward instead"*, [method.md](file:///work/method.md#L224-L225), [L231-L233](file:///work/method.md#L231-L233), [L258-L259](file:///work/method.md#L258-L259), [L265-L267](file:///work/method.md#L265-L267)):**
   - Settled directly by the definition of **Inward** (lines 34–35: *"Away from the specified board edge or edges, towards the board's interior"*): when the rook is on the farthest edge file (`a` or `h`) in rank play, one square inward along its rank is `b` or `g`; when on the farthest edge rank (`1` or `8`) in file play, one square inward along its file is `2` or `7`. (Confirmed in "Explanations", lines 768–775, e.g., on `8/8/8/8/8/4k3/R7/3K4 w - - 0 1`).

---

## 2. Contradictions

### 2.1 Verified Result: Zero Contradictions
Across all **175,168** legal starting positions, **313,336** reachable White states, **34** worked examples and **8** inline prose examples in [method.md](file:///work/method.md), **9** annotated PGN games in `/work/companion/games/`, and **42** SVG diagrams in `/work/companion/images/`, there are **zero contradictions** between the playing instructions, the explanations, the worked examples, and the companion.

### 2.2 Explicit Retraction of Initial Pre-Enumeration Observation on Phase 1 Checkmates
- **What we initially wrote in pre-checkpoint `text-gaps.md` (Section 2.2):**
  During our initial manual reading, we claimed that in two starting positions—`7k/8/6K1/8/8/8/7R/8 w - - 0 1` (`Kg6, Rh2, kh8` $\rightarrow$ `1. Rh7+` under `1.1`) and `7k/8/6K1/8/8/8/8/6R1 w - - 0 1` (`Kg6, Rg1, kh8` $\rightarrow$ `1. Rh1+` under `1.3`)—White's move delivered immediate checkmate on move 1 in Phase 1, which would have contradicted Phase 1's stated exit state (`a half cage`, line 167) and the continuation text of `1.1` and `1.3`.
- **Why it is retracted (verified by bounded controls and exhaustive enumeration):**
  1. In both `7k/8/6K1/8/8/8/7R/8 w - - 0 1` after `1. Rh7+` and `7k/8/6K1/8/8/8/8/6R1 w - - 0 1` after `1. Rh1+`, Black's king on `h8` is **not** checkmated because `1... Kg8` is a legal move (`g8` is two squares away from White's king on `g6` and is not attacked by `Rh7` or `Rh1`).
  2. Furthermore, as proved geometrically in [verification-followup.md](file:///work/verification-followup.md#L76-L82) and confirmed empirically by the exhaustive run in [measurement.md](file:///work/independent-results/measurement.md#L15), **zero** moves across the entire reachable state space (`313,336` White states) end the game (by checkmate or stalemate) under any rule whose text requires a Black reply and a continuation. Every checkmate in the entire method occurs exclusively on the explicitly designated mating rules (`0.1` step 3, `0.2` step 3, `2.R4` on rank 1 or 8, `2.R5` step 2, `2.F4` on the a-file or h-file, and `2.F5` step 2).

---

## 3. Open Gaps

**Verified Result: None (`0` open gaps).**
- Across all `175,168` legal KRK starting positions and all `313,336` reachable White-to-move states ([measurement.md](file:///work/independent-results/measurement.md#L13-L14)):
  - **Instruction-gap results:** `0` states (`0` affected starts).
  - **One-move `(*)` rule violations:** `0` states gave `0` moves or `>1` moves when applicable (`0` affected starts). Every rule marked with `(*)` (`0.1` steps 1–3, `0.2` steps 1–3, `2.R1`–`2.R7`, `2.F1`–`2.F7`) supplied **exactly one** legal move in every reachable state where its condition held.
  - **Conditional definition of the King approach square (`2.R6` and `2.F6`):** Although the **King approach square** is defined only when Black's king stands on a rank (or file) immediately next to the rook's rank (or file) ([method.md](file:///work/method.md#L65-L66) and [L75-L76](file:///work/method.md#L75-L76)), exhaustive enumeration confirmed that `2.R6` and `2.F6` are **never** reached when Black's king is two or more ranks/files from the rook (because `2.R1`/`2.F1` or `2.R2`/`2.F2` always triggers first).

---

## 4. Undefined or Inconsistent Terms

No undefined term in the authoritative definitions or playing instructions affects move selection. Across the broader packet (comparing the authoritative instructions with the "Explanations" section and `/work/companion/`), we note four minor terminology/notation differences:

1. **"fence" / "rook fence" / "rank fence" / "file fence" (Companion vs. Method Document):**
   - [companion.md](file:///work/companion/companion.md) and the PGN comments in `/work/companion/games/*.pgn` use *"fence"* throughout (e.g., *"Build a fence"*, *"only rank fence between the kings"*, *"Move along the fence"*), whereas [method.md](file:///work/method.md#L39-L48) uses only **rank cage**, **file cage**, and **half cage**. Note that [companion.md](file:///work/companion/companion.md#L11) explicitly glosses this on first use: *"A rook fence (the rook's rank or file, which bounds the half cage) separates the kings."*
2. **"target" / "target rank" / "target file" / "approach or waiting target" (Explanations & Companion vs. Definitions & Playing Instructions):**
   - "Definitions" ([method.md](file:///work/method.md#L65)) and "Playing instructions" (`2.R6` line 228, `2.F6` line 262) define and use **king approach square**, whereas "Explanations" ([method.md](file:///work/method.md#L692-L785) and [L902-L985](file:///work/method.md#L902-L985)) and [companion.md](file:///work/companion/companion.md#L20) also refer to it informally as the *"target"*, *"rank-play target"*, *"file-play target"*, *"target rank"*, *"target file"*, or *"approach or waiting target"*.
3. **"axis" / "playing axis" (Explanations & PGN Headers vs. Playing Instructions):**
   - "Playing instructions" ([method.md](file:///work/method.md#L191-L198)) uses **playing direction** (*"rank play"* or *"file play"*), whereas "Explanations" ([method.md](file:///work/method.md#L330), [L394-L400](file:///work/method.md#L394-L400), [L472](file:///work/method.md#L472)) and the PGN headers (`[StartingAxis "..."]`) also call it the *"axis"* or *"playing axis"*.
4. **Parenthesized Manoeuvre Step Labels `0.1(1)`–`0.1(3)`, `0.2(1)`–`0.2(3)`, `2.R5(1)`–`2.R5(2)`, `2.F5(1)`–`2.F5(2)` (Companion vs. Method Document):**
   - "How to follow the instructions" ([method.md](file:///work/method.md#L99-L103)) defines `0.1`, `0.2`, `2.R5`, and `2.F5` as the rule numbers and their numbered items `1.`, `2.`, `3.` as the moves of a manoeuvre within their rule. [companion.md](file:///work/companion/companion.md#L480-L505) and `/work/companion/games/*.pgn` append parenthesized step numbers (`0.1(1)`, `2.R5(1)`, etc.) in `[%rule ...]` tags and headings.

---

## Separate Optional Wording Suggestions for the Instructions

*(Note: The playing instructions require no correction for correctness or completeness. The two suggestions below are purely optional stylistic clarifications.)*

1. **Rules `2.R2` and `2.F2` ([method.md](file:///work/method.md#L206) and [L240](file:///work/method.md#L240)):**
   - Optionally replace *"but that square is attacked"* with *"but Black's king attacks that square"* to mirror the phrasing of `2.R1` and `2.F1`.
2. **"How to follow the instructions" ([method.md](file:///work/method.md#L102-L103)):**
   - Optionally add: *"In the companion, step $k$ of a manoeuvre within rule $X$ is written $X(k)$ (for example, `0.1(1)` or `2.R5(1)`)."*
