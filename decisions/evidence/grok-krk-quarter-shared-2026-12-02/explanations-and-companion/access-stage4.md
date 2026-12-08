# Access addendum, stage four

The first-stage `access.md`, the stage-two `access-stage2.md`, and the stage-three `access-stage3.md` are unchanged.

- Model: Grok 4.7, as named in the session by xAI. No finer build id was available.
- Provider stack beyond that name: unknown.
- Date: 2026-12-02.

This note does not certify isolation.

## Additional input

The user asked to read `04-explanations-and-companion.md` and follow it. The new archive is `04-written-material.zip`. A continuation summary of stages 1–3 was loaded with this turn. No corrected selector was produced in stage two, so the frozen `selector.py` is the reading used here.

## Program

`replay_companion.py` replays `companion/games/` with `decide` and `after_reply`, and reads the SVG diagrams. It does not enumerate starting positions and it does not measure or compare implementations.

```text
python3 replay_companion.py
```

Run it from this folder. If `/tmp/krk-written` is absent, the script unpacks `04-written-material.zip` there.

## Files read

- `04-explanations-and-companion.md`
- From the zip: `method.md` (opening, Plan of play, the Note lines, and the Explanations section) and `companion/companion.md` (full)
- All fourteen PGNs under `companion/games/`, through the replay program. `krk-quarter-illustrated-b4.pgn` was also opened as text, `krk-quarter-illustrated-c1-mate.pgn` for its rule label, and `krk-quarter-illustrated-two-replies.pgn` for the `Rc7` comment
- All 48 SVGs under `companion/images/`, through the replay program
- `instructions.md`, for the playing sentences quoted against the new text
- `reading.md`, from the terms through the main wording points
- `games.md`, for the coverage lines that were then replayed
- `measurement.md`, the recorded maximum and the recorded 36-move line
- `selector.py`, the cage and lock helpers the replay program calls. The file was not edited. SHA-256 `9909c060fba0c04ff8d6a44703265b8a3e9c09821dbf90a1bd5e5292fd948433`
- `access-stage3.md`, as the pattern for this note

`reading.md` SHA-256 `b78c3d0c173bd51dc0009940e14a7ef77258894beab2aef726b3c42f6225353e`. `instructions.md` SHA-256 `55b00c597dcf2bd807a68f2779e827535ce62a57a45ea95de8cd220f55789c9d`. Those three frozen files match the hashes recorded in the earlier stages.

## Tools and libraries

- File read and file write.
- The terminal: `python3`. The script uses `zipfile` when it has to unpack the archive.
- `python-chess` 1.11.1, for legal moves, check, checkmate, stalemate, and PGN.
- The frozen selector, for every method move reported in `explanations-review.md` and `companion-review.md`.

No measuring program and no comparing program was written. The 175168 starts were not enumerated again.

## Environment documents

The session listed skill names as available. Those skill files were not opened and were not applied. The continuation summary of the earlier stages was loaded automatically. No project instruction file was presented as a loaded document in this turn.
