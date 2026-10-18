# Access

- Model: Grok 4.7, provider xAI. Version as identified in this session.
- Date: 2026-10-18.
- Workspace: `C:\temp\grok`. It was empty. The artifacts are `krk_half.py`,
  `reading.md`, and this file.

## Tools and libraries

- The editor read the two files named in the request.
- Python 3.12.10, run from the shell, to execute `krk_half.py`.
- python-chess 1.11.2. It parses FEN, lists legal moves, reports check,
  checkmate, stalemate, and illegal positions, and prints SAN. Cage
  geometry, king targets, opposition, and rule choice are in `krk_half.py`.
  No chess engine and no tablebase was called.

## Files read

- `C:\Users\danie\Documents\Codex\2026-10-06\so-just-made-a-release-on\work\repo\target\instruction-litmus-2026-10-18\five-method-litmus\krk-half\01-initial\prompt.md`
- `C:\Users\danie\Documents\Codex\2026-10-06\so-just-made-a-release-on\work\repo\target\instruction-litmus-2026-10-18\five-method-litmus\krk-half\01-initial\instructions.md`

No other file in that repository was opened. No author implementation,
tests, measurements, examples, or reviews were read.

## Input received

The user message gave those two paths and said to follow `prompt.md`.
No clarification and no further input was received.

## Command

```
python krk_half.py "FEN"
python krk_half.py "FEN" --state rank:FR3
python krk_half.py --self-check
```

`--self-check` repeats the counts in `reading.md`. It takes about two
minutes. Example positions inside it passed on 2026-10-18, and the census
of 175168 legal positions was run the same day.
