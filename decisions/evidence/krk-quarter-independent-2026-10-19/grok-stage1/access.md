# Access

- Model: Grok 4.7, xAI.
- Date: 2026-10-19.
- Workspace: `C:\temp\grok-krk-quarter`. It was empty at the start.

## Files read

- `C:\temp\krk-quarter-independent-2026-10-19\prompt.md`
- `C:\temp\krk-quarter-independent-2026-10-19\instructions.md`

No other project file, repository, test, measurement, example, review, or earlier instruction was read. Nothing was retrieved from the web. No clarification and no additional input was received.

## Tools

File reads, directory listing, search, and edits inside this workspace. PowerShell was used to run the program.

## Libraries

- Python 3.12.10.
- python-chess 1.11.2, for FEN handling, legal moves, check, checkmate, stalemate, the half-move clock, and repetition.

python-chess does not choose the method's moves. No engine and no tablebase is used. The mating task is a search written in `krk_quarter.py`.

## Command

From this directory:

```
python krk_quarter.py --fen "4k3/8/8/8/8/8/8/R3K3 w - - 0 1"
```

Omit `--state` to start at phase zero. To continue, save the chosen candidate's `state` object as JSON and pass it back with the FEN after Black's reply:

```
python krk_quarter.py --fen "FEN-AFTER-BLACK" --state state.json
```

Each candidate is labeled with its rule. Every candidate of that rule is listed. The candidate's `state` is the memory for the next White turn.

`python krk_quarter.py --self-check` checks the geometry and the rule selection on the positions named in the source. It is not a measurement of the method.
