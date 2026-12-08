# Access addendum, stage four

Dated 2026-12-02. `access.md`, `access-stage2.md`, and `access-stage3.md` are unchanged. `selector.py`, `reading.md`, `instructions.md`, `games.md`, `usability.md`, `measurement.md`, and `comparison.md` are unchanged. There is no `selector-corrected.py`.

- Model: Grok 4.7, released by xAI, as named in the session instructions.
- Provider and version: xAI, Grok 4.7. No finer build id was given.
- New input: `04-explanations-and-companion.md` and `04-written-material.zip`. No further clarification.

## Program

`replay_companion.py` replays the companion games and the method examples with `selector.py`. It does not enumerate all legal starts and it does not compare programs.

```text
python3 replay_companion.py
```

If `/tmp/krk-written` is absent, the program extracts `04-written-material.zip` there. The report is written to `/tmp/stage4-report.txt`.

## Tools and libraries

- Python 3 and python-chess 1.11.1, for PGN parsing, legality, check, checkmate, and stalemate. The selector decides the moves.
- The SVG diagrams were read as XML: description boards, piece transforms, arrow coordinates, `data-uci`, circle centers, and square fills. They were not viewed as pictures.
- No browser, no web search, no network fetch, no engine, and no tablebase.
- No measuring program and no comparing program. The phase-zero check inside the replay covers the 56 legal corner-entry positions only. A short search for one 1.4 position with two moves stopped at the first hit.

## Files read

Stage instruction: `04-explanations-and-companion.md`.

From `04-written-material.zip`:

- `method.md`, read in full.
- `companion/companion.md`, read in full.
- All 15 files in `companion/games/`, parsed by the replay. Opened in full while writing the review: `krk-half-illustrated-complete-rank.pgn`, `krk-half-illustrated-corner.pgn`, `krk-half-illustrated-both-checks.pgn`, `krk-half-illustrated-interior-check.pgn`, `krk-half-illustrated-rank.pgn`, `krk-half-illustrated-file.pgn`, `krk-half-illustrated-trap-rank.pgn`, `krk-half-illustrated-rank-refusal.pgn`, `krk-half-illustrated-rank-retreat.pgn`, `krk-half-illustrated-file-refusal.pgn`, `krk-half-illustrated-file-retreat.pgn`, and `krk-half-illustrated-trap.pgn`.
- All 45 files in `companion/images/`, parsed as XML by the replay. `krk-half-illustrated-trap-01.svg` and `krk-half-illustrated-complete-rank-01.svg` were also opened as markup while checking the coordinate scheme.

Frozen text consulted, not edited: `reading.md`, `instructions.md`, `selector.py`, `selector-interface.md`, `measurement.md` (the recorded maximum of 37), and `access-stage3.md` (the addendum's shape).

## Environment loaded automatically

The session already held the first three stages. The system reminder listed skill documents. Their files were not opened and they were not used.

## Written this stage

- `explanations-review.md`
- `companion-review.md`
- `replay_companion.py`
- this addendum
