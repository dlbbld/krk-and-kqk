# Companion Review (Incremental Draft)

This report is written incrementally for Task 3 (`companion-review.md`) and will be completed with full programmatic checks of all 17 PGNs, all 25 SVG diagrams, and all captions/text claims in `/work/companion/companion.md`.

## 1. Correctness
- **PGN Replay Scope:** All 17 supplied PGN files in `/work/companion/games/` (the 9 linked in `companion.md` plus the 8 additional PGNs in `companion/games/`) are replayed against the independent implementation `kqk_method.py`.
- **Diagram and Caption Audit Scope:** Programmatic check of all 25 SVG files in `/work/companion/images/` (board position in `<desc>` and `<use>` coordinates, shaded cage squares, orange White move arrow, blue Black reply arrow and `data-uci`, red target rings on lock and support squares, orange mating square highlight) and every factual claim in the captions and PGN comments.

*(Detailed findings table and complete/partial/uncheckable breakdown to be populated by `audit_companion.py`.)*

## 2. Coverage
- **Inventory of rules covered by `companion.md` vs. `companion/games/`:**
  - Notably, `companion/games/` contains 17 PGNs, whereas `companion.md` only embeds or links 9 of them (`complete`, `corner-mate`, `guarded-build`, `edge-line-cage`, `edge-line-no-cage`, `adjacent-line`, `corner-finish`, `follow-enlarges`, `longest`).
  - The 8 unlinked PGNs in `companion/games/` cover rules and situations that are missing or only briefly mentioned in `companion.md` (such as rule `3.2` invert from edge rank in `edge-rank.pgn`, rule `4.1` king detour around the quarter cage wall in `king-detour.pgn`, etc.).

*(Full coverage matrix and proposed examples from `kqk_method.py` to follow.)*

## 3. Explanation
*(Audit of potentially misleading generalizations in captions and differences between `companion.md` and `method.md` explanations to follow.)*
