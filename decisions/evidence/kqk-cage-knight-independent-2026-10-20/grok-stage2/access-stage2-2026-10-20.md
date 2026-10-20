# Access addendum, stage two

Date of this work: 2026-10-20.

This file is the stage-two access record. `access.md` is the frozen stage-one record and was not edited. Its SHA-256 remains `9a9979a2c2a4f27e9597e6ec0302bbdeebd6d384cfe9dd58534e75a825b00d31`.

## Model

Session text identifies the model as Grok 4.7, released by xAI. There is no separate provider version string in the session. That label is what the session text says.

## Tools and libraries

- Python 3.12.10.
- python-chess 1.11.2. The harness uses it for legality, check, checkmate, stalemate, `Board.is_valid`, and the draw-claim predicates `can_claim_fifty_moves` and `is_repetition`. It was not asked to choose a move. No engine and no tablebase were called.
- The measurement program also uses the Python standard library (`hashlib`, `json`, `collections`, `datetime`, `traceback`, `os`, `time`).
- Tools used while preparing and checking the harness: read files, search file text, list the workspace, edit `measure.py` and the log watcher, run PowerShell, and watch the measurement log until the process exited.
- The connected MCP server named `tasks` was listed in the session. It was not called.

## Files read

Instruction and frozen inputs:

- `C:\temp\kqk-cage-knight-review-2026-10-20\02-measure.md`
- `C:\temp\kqk-cage-knight-review-2026-10-20\01-initial\instructions.md` and `prompt.md`, as bytes, when the harness checked their SHA-256. Their text was the stage-one input. Stage two did not re-interpret the method from them.
- `C:\temp\grok-kqk-cage-knight\reading.md`, `cage_knight.py`, and `access.md`, as bytes, for the same check. `cage_knight.py` is imported by the harness as `decide` and `initial_state`. The selector source was read while the first implementation was written. It was not edited in stage two.
- `C:\Users\danie\AppData\Local\Programs\Python\Python312\Lib\site-packages\chess\__init__.py`, the fifty-move and repetition functions, while the harness thresholds were set.

Harness, results, and watcher:

- `C:\temp\grok-kqk-cage-knight\measure.py`, and the preserved copies `measure-v1.py`, `measure-v2.py`, `measure-v3.py`, and `measure-v4.py`.
- `measurement-v1.log`, `measurement-v2.log`, `measurement-v3.log`, `measurement-v4.log`.
- `measurement-v2.md`, `measurement-summary-v2.json`, `measurement-v3.md`, `measurement-summary-v3.json`, `measurement.md`, and `measurement-summary.json`.
- `C:\Users\danie\.grok\bundled\skills\long-running-background-tasks\SKILL.md`
- `C:\Users\danie\AppData\Local\Temp\watch-kqk-measure.ps1` (the path inside it was pointed at `measurement-v4.log` before that run).

## Automatically loaded context

The session prompt included the tool list, user rules, a skills index by name and path, a note that an MCP server named `tasks` was connected, and both memory indexes. Both indexes contained no topics. `MEMORY.md` was not opened. The user-guide directory was named in the prompt and was not opened. No skill other than the long-running-background-tasks skill was opened. The web was not searched. The author's repository, results, and code were not opened.

## Conversation trace

This stage-two work is one session that was continued after the context was compacted. The continuation supplied a written summary of the earlier portion. Compaction segments exist at:

`C:\Users\danie\.grok\sessions\C%3A%5Ctemp%5Cgrok-kqk-cage-knight\01a15a20-6c56-72b3-a4d2-9f26ed92fab9\compaction\`

`INDEX.md` lists `segment_000.md` and `segment_001.md`. Those segment files were not opened in the continued portion, and none of the compaction files were modified. The full original stage-one tool trace is not retained in this context. What the continued portion can certify is the summary it was given, the files it opened, and the command output it saw.

## Measurement identities

The selector was not changed. SHA-256 of `cage_knight.py` after the v4 run: `9fd13a5a4dea8d81d0a52d3d52149dbfdd61a48107654a4a3f4c64e181c85fc6`.

- Harness v1 `e53db50285dc3fbc525a1b216959cecb3e00892761649248866d820093ac5758` exited before the search. It examined no positions. Log: `measurement-v1.log`.
- Harness v2 `632a5699e00255194260bbdbef117c1b8e5b65c2135e683e0b9dd5213d169ad4` built the graph. Its repetition pass stopped at a memory guard. The preserved log records harness exit 2. The all-start maximum and mean were left undefined. The game graph was not saved.
- Harness v3 `4968aec13a4761aa3f8de6e577b056497bb147f271fde53019e1626c260db030` finished the domain and both draw checks, exit 0, in `measurement-v3.log`. Its write-up is preserved as `measurement-v3.md` (`5b4597232ef5e78f4ee47ad6f2dee019e9b1c620918e3bd3d480d51f4ab7fec6`) and `measurement-summary-v3.json` (`ea7f67426453d0ad72056828ff73ae6bfa7e6c49a3e9989cf5bae54c6eac7800`). The length aggregate is the same histogram as v4. The PGN in that write-up has 20 white moves.
- Harness v4 `4e27dc145bb577690f63d2926c1a113503ff0348556ebc8039b35326efe7c3ac` was hashed before the domain run. Command: `cmd /c "python -u measure.py > measurement-v4.log 2>&1"`. Working directory: `C:\temp\grok-kqk-cage-knight`. Started `2026-10-20T18:21:24.395808+00:00`, ended `2026-10-20T18:25:18.820100+00:00`, elapsed 234.424 seconds, exit 0. The process replayed the published line before writing the result. `measurement.md` SHA-256 `659259d7b4a4e88997574ac8628b386d8f27e60c23f891debc76903fe7491fb9`. `measurement-summary.json` SHA-256 `5e79f4db4c64abe2b15ea12146f5cb6e1f458d8a2f8b8d88f30f5ca69b16dc72`. `measurement-v4.log` SHA-256 `361d591af8db48a69f823f9293afab5aeb8a1e1062a5c65f3e12e157ff65d1d0`. After that run, those two result files were copied to `measurement-v4.md` and `measurement-summary-v4.json`.

The game graph was not serialized in any version. Per-start rows were not written. No later comparison with the author's implementation is included.
