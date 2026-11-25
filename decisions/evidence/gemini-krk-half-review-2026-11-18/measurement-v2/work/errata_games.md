# Errata: Game Verification and Transcription Corrections

**Document Version:** 1.0  
**Date:** 2026-11-17  
**Status of Prior Documents:** `/work/games.md` and `/work/krk.py` remain frozen with cryptographic hashes and preserved without modification. This document records the verification findings and transcription corrections identified by actual executable replay in `/work/check_games.py`.

---

## 1. Executive Summary of Execution Check

The executable replay script `/work/check_games.py` replayed all 4 games in `/work/games.md` turn-by-turn against the literal rules of the KRK method via `/work/krk_v2.py` and `python-chess`.

- **Game 1 (Phase 0.1 Corner Manoeuvre):** 100% PASS. All pre-move FENs, selecting rules (`0.1.1`, `0.1.2`, `0.1.3`), candidate move sets, and checkmate matched actual execution.
- **Game 2 (Phase 1 Transition & 2.R5 Mate Trap):** Moves, selecting rules, candidates, and checkmate outcome matched actual execution 100%. Two typographical transcription errors were detected in the prose pre-move FEN strings for Moves 4 and 5 (detailed below).
- **Game 3 (Rank Play Long Defence):** 100% PASS across all 15 moves. Every listed pre-move FEN, selecting rule, candidate move, and state transition matched actual board execution.
- **Game 4 (Dedicated File Play):** 100% PASS across all 13 moves. Every listed pre-move FEN, selecting rule, candidate move, and state transition matched actual board execution.

---

## 2. Specific Transcription Corrections in Game 2

### Move 4 Pre-Move FEN Correction
- **Listed in `games.md`:** `8/8/8/k6R/2K5/8/8/8 w - - 6 4`
- **Actual Board FEN from Execution:** `8/8/7R/k7/2K5/8/8/8 w - - 6 4`
- **Cause of Discrepancy:** On Move 3, White played `3. Rh6+` (placing the rook on `h6`, rank 6). Black replied `3... Ka5` (stepping onto rank 5). In the prose table of `games.md`, the rook was accidentally transcribed as occupying rank 5 (`k6R`) rather than rank 6 (`7R`).
- **Chess Impact:** The underlying chess moves, rule selection (`2.R5.step1`), candidate set (`[Rg6]`), and successor state were completely unaffected and executed accurately.

### Move 5 Pre-Move FEN Correction
- **Listed in `games.md`:** `8/8/8/8/k1K5/8/8/6R1 w - - 8 5`
- **Actual Board FEN from Execution:** `8/8/6R1/8/k1K5/8/8/8 w - - 8 5`
- **Cause of Discrepancy:** On Move 4, White played `4. Rg6` (rook moving along rank 6 from `h6` to `g6`). Black replied `4... Ka4` (stepping along file a from rank 5 to rank 4). In the prose table, the rook on `g6` was typographically transcribed on rank 1 (`6R1` on the 8th rank slice) rather than rank 6 (`6R1` on the 3rd rank slice).
- **Chess Impact:** The move `5. Ra6#`, selecting rule (`2.R5.step2`), and immediate checkmate outcome were fully verified by execution.
