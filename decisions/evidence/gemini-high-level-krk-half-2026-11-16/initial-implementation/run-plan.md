# Verification and Exhaustive Enumeration Plan (`run-plan.md`)

## 1. Source Files Ready to Freeze at Checkpoint
The independent implementation and verification suite consists of the following files in `/work`:
- `/work/krk_method.py`: Pure, self-contained implementation of the KRK half-board method ("Definitions", "How to follow the instructions", and "Playing instructions" from `/work/method.md`). Uses `/work/chess` (`python-chess 1.11.2`) exclusively for board representation, legal move generation, and checkmate/stalemate detection. Tracks the full remembered state (`MethodState`), returns every permitted White move with its selecting rule number, and explicitly reports any instruction gap (`InstructionGap`) or one-move `(*)` rule violation without silent repair.
- `/work/verify_examples_and_companion.py`: Replays and verifies all 34 worked examples and 8 inline prose examples in `/work/method.md`, all 9 annotated PGN games in `/work/companion/games/*.pgn`, all 42 SVG diagrams in `/work/companion/images/*.svg`, and all walkthrough move sections in `/work/companion/companion.md`.
- `/work/run_enumeration.py`: Enumerates all legal KRK starting positions with White to move and half-move clock zero, explores the complete reachable game graph under every permitted White move and every legal Black reply, checks for cycles and threefold board repetition on both sides' turns, and writes `/work/measurement.md`, `/work/per-start.tsv`, and `/work/reached.tsv`.

## 2. Pre-Checkpoint Bounded Verification Executed
Prior to stopping at the operational checkpoint, the following bounded checks were run and passed with zero errors:
1. **Worked Examples and Companion Verification:**
   ```bash
   python3 /work/verify_examples_and_companion.py
   ```
   - 34/34 worked examples and 8/8 inline prose examples in `/work/method.md` matched.
   - 9/9 PGN games in `/work/companion/games/` replayed with exact move, rule, phase, and checkmate agreement.
   - 42/42 SVG diagrams in `/work/companion/images/` verified for piece coordinates, move/reply arrows, cage shading, check highlights, and target circles.
2. **Bounded Smoke Check (200 Starting Positions):**
   ```bash
   python3 /work/run_enumeration.py --smoke-limit 200
   ```
   - Verified 200 sample starting positions with 0 instruction gaps and 0 illegal moves.

## 3. Full-Run Command (Post-Checkpoint Execution)
After the coordinator freezes the source files with hashes and retains them in Git, execute the full exhaustive enumeration with:

```bash
python3 /work/run_enumeration.py --full
```

## 4. Post-Checkpoint Verification and Completion Steps
1. Run `python3 /work/run_enumeration.py --full` in `/work` to generate:
   - `/work/measurement.md` (with all 11 required table indicators, starting-position count derivation, witnesses for any non-zero failure/gap/one-move/continuation entries, longest mating line witness with rule labels, and reproduction commands).
   - `/work/per-start.tsv` (`FEN<TAB>L<TAB>moves`, one line per legal starting position).
   - `/work/reached.tsv` (`FEN<TAB>move:rule move:rule ...`, one line per board occurring with White to move in any permitted game from any start).
2. Verify the generated `/work/per-start.tsv` and `/work/reached.tsv` formatting, line counts, tab-delimited columns, and witness lines.
3. Update `/work/text-gaps.md` and `/work/companion-review.md` to incorporate the final exhaustive enumeration findings (replacing pre-checkpoint status notes and adding the exact longest-defence witness game to `/work/companion-review.md`), and update `/work/access.md` if any additional files were read.
