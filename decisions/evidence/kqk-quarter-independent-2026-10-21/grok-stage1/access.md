# Access

## Model

The session identifies the assistant as Grok 4.7, released by xAI. No finer build or snapshot id was given. This is the identity in the session prompt, not a certificate that the process was isolated.

## Date

2026-10-21.

## What was read

- `C:\temp\grok-kqk-quarter-board\instructions.md`
- `C:\temp\grok-kqk-quarter-board\prompt.md`

The workspace `C:\temp\grok-kqk-quarter` was listed before writing. It was empty. No other project file, test, measurement, review, or author implementation was opened. The web was not searched. The connected MCP server named `tasks` was not called.

## What the session had already loaded

The session prompt named the assistant, the date, the workspace, and the shell (PowerShell). It included an empty global memory index and an empty workspace memory index. It listed skill names and two workflow names. Their files were not opened. It included user rules on writing style and on checking web-application changes in a browser. No clarification and no other input arrived after the two paths.

I cannot see whether the host attached further context that was not shown in the prompt. Ordinary chess knowledge was used. There is no remembered implementation of these rules from an earlier session in the memory index, which was empty.

## Tools and libraries

- File read of the two inputs above, a directory listing, and the shell.
- Python 3.12.10, standard library only (`argparse`, `json`, `random`, `collections.deque`).
- No chess library, engine, or tablebase. Legal king and queen moves, check, checkmate, and stalemate for this three-piece endgame are implemented in `kqk.py`. Z1 tests each legal move for checkmate. M2 plays the stated square.

## Files written

- `C:\temp\grok-kqk-quarter\kqk.py`
- `C:\temp\grok-kqk-quarter\reading.md`
- `C:\temp\grok-kqk-quarter\access.md`

## Command

```
py -3 C:\temp\grok-kqk-quarter\kqk.py candidates "FEN"
```

Optional continuation, the JSON printed as "Next state":

```
py -3 C:\temp\grok-kqk-quarter\kqk.py candidates "FEN" --state-file state.json
```

A demo that picks one permitted candidate and plays Black with a fixed policy:

```
py -3 C:\temp\grok-kqk-quarter\kqk.py play "FEN" --black flee
```

`py -3 C:\temp\grok-kqk-quarter\kqk.py selfcheck` checks the table, the Ka8 sentences, and sample games. Those runs are checks of this program. They were not compared with an author implementation or with published measurements.
