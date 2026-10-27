# Stage-two access addendum (dated 2026-10-26)

This addendum adds to the frozen first-stage record `access.md` (SHA-256
`450834a4…6433385`, unchanged; checked against `stage2/stage1-hashes-before-stage2.txt`).
It covers three parts of stage two, kept apart:

- **(A)** my first stage-two session, which was interrupted;
- **(B)** the coordinator's execution of the full run (no AI involved);
- **(C)** this completion session.

## Model and provider

- **(A) and (C):** Claude, model ID `claude-opus-5-5` (Opus 5.5), reported by the
  environment and, for (A), by the retained trace (`"model": "claude-opus-5-5"`,
  `"provider": "firstParty"`). Claude Code CLI 2.1.310 (from
  `coordinator-provenance/measurement-access.json`). Access was through the user's
  claude.ai **Pro** login, not an API key (`"apiKeySource": "none"`).
- (A) was launched with `--effort high` and a $20 budget cap. The effort setting for (C)
  isn't visible to me. I can't independently verify the serving build or weights.
- (C) is a fresh context. I have no memory of (A) beyond what its retained trace shows.
- **(B):** no model. The coordinator ran the committed harness. Their record says:
  "Coordinator execution of frozen independent quarter-board harness; no AI call".

## Dates

- **(A):** 2026-10-26, 06:22:36 to 06:37:28 UTC. It ended with an account/session limit
  ("You've hit your session limit", `terminal_reason: api_error`, exit code 1).
- **(B):** 2026-10-26, 06:49:06.87 to 07:05:27.23 UTC.
  - Start count: `count_starts.py`, exit 0.
  - Full run: `krk_exhaust.py`, exit 0, 980.4 s.
- **(C):** 2026-10-26, from about 11:29 UTC (workspace timestamps) to the time of
  writing (about 12:15 UTC). The last hash list was written at about 12:14 UTC.

## Tools and libraries

- **(A) and (C):** agent tools Bash, Read, Write and Edit only. No web access, no
  subagents, no MCP servers.
  - (A)'s launch command disallowed WebFetch, WebSearch, Agent, `mcp__*`, curl, wget
    and git.
  - (C) used no web or project retrieval. Nothing was downloaded.
- Python 3.14.4 and python-chess 1.11.2, used for board representation, legality,
  check, mate and stalemate detection, and FEN/SAN. The stage-one rule still holds:
  no engine and no tablebase. The standard library supplied `multiprocessing`,
  `hashlib` and `json`.
- **(B):** `bwrap` with `--unshare-net` (no network), the python-chess package mounted
  read-only at `/mechanics/chess`, `PYTHONDONTWRITEBYTECODE=1`, and 4 worker processes.

## Files read

### (A), from the retained trace

- **Read in full:** `02-measure.md`, `access.md`, `instructions.md`, `prompt.md`,
  `src/README.md`, `reading.md`, `src/krk_method.py`, `src/krk_play.py`,
  `src/krk_probe.py`.
- **Read in part:** the first 50 lines of `games.md`, and the `Start:` lines of
  `games.md` (via grep).
- **Inspected only:** machine facts (`nproc`, `free`, `df`), the `/mechanics/chess`
  listing, `sys.path` and `pip list`.
- **Hashed but not read:** `usability.md`, `src/make_games.py`.
- **Own files written and read back:** the stage-two harness, controls and smoke-run
  outputs.

### (C), this session

- **Read in full:** `02-measure.md`, `access.md`, `prompt.md`, `instructions.md`,
  `reading.md`, `src/krk_method.py`, `src/README.md`.
- **Read in part:** the first 60 lines of `games.md`.
- **Harness and controls:** all of `stage2/harness/*.py` and `stage2/controls/*.py`,
  `stage2/controls/controls_result.json`, `stage2/smoke/smoke_harness_sha256.txt` and
  `stage2/stage1-hashes-before-stage2.txt`.
- **Full-run outputs:** all of `full-v1/*`. `per_start.jsonl` was read by script, not
  displayed.
- **Coordinator records:** all of `coordinator-provenance/*`. That includes the
  interrupted trace `measurement-stream.jsonl`, which I read selectively by script:
  tool calls, texts and the last tool results.
- **Hashed but not read:** `usability.md`, `src/krk_play.py`, `src/krk_probe.py`,
  `src/make_games.py`, and the smoke-run outputs and logs under `stage2/smoke/`.

### No author material

No author code, results, tests, explanations or intended resolutions were seen in (A),
(B) or (C). The coordinator records `"author_code_available": false`.

## Automatically loaded environment documents

- **(A):** per the trace init record:
  - no skills, no MCP servers, no slash commands;
  - built-in plugins `cc-plugin-agents-md`, `cc-plugin-telemetry` and
    `cc-plugin-plugin-authoring`;
  - `--setting-sources ""`, `CLAUDE_CODE_DISABLE_AUTO_MEMORY=1` and
    `--no-session-persistence`.

  The trace shows no project document loaded by those plugins. No AGENTS.md or
  CLAUDE.md exists in the workspace.
- **(C):** the harness system prompt, which carries generic agent instructions and
  environment facts such as date, platform and model ID. It also auto-attached the
  user's e-mail address and a git-attribution reminder. I used neither in any artifact
  apart from this mention. I saw no project memories, skills, CLAUDE.md or other
  project documents.

## Additional inputs (all stages)

1. **To (A):** the coordinator's launcher prompt, recorded in
   `coordinator-provenance/measurement-access.json`.
2. **Not received by (A):** the coordinator's "harness committed" signal
   (`harness-committed.json`). (A) was interrupted before writing
   `measurement-plan.md` or `measurement-ready.json`. **Neither file exists**, so (A)
   never verified a commit signal. The coordinator committed the workspace as it stood
   (`source_git_commit 5d7d846`) and ran it unchanged. Their record says
   `"selector_or_harness_changes": "None; four workers selected as execution resource
   setting only"`.
3. **To (C):** the user's message. It says that:
   - the earlier preparation was interrupted by an account limit;
   - the coordinator committed and executed the harness unchanged in a network-isolated
     workspace;
   - original outputs are in `full-v1/` and provenance is in `coordinator-provenance/`;
   - no clarification is available and no web project retrieval is permitted.
4. **Coordinator-supplied files in (C):** `full-v1/*` and `coordinator-provenance/*`.
   Their hashes match `coordinator-provenance/manifest.json` (see
   `stage2/reanalysis/verify_outputs.log`).
5. No clarifications or author information were received at any stage.

## Conversation and tool traces

- **(A):** the trace is retained as `coordinator-provenance/measurement-stream.jsonl`
  (SHA-256 `07d54042…02241e5`), with an empty `measurement-stderr.log`.
- **(B):** stdout and stderr logs are retained in `coordinator-provenance/`.
- **(C):** no trace file is available to me inside the workspace. My actions are
  documented by:
  - the retained scripts and logs in `stage2/reanalysis/`;
  - the hash list `stage2/reanalysis/reanalysis_sha256_before_full.txt`;
  - `measurement.md` §10.

  Any conversation transcript is held by the coordinator, if they keep one.

## Workspace side effects in (C)

- Loading the frozen `src/krk_method.py` by path in my reanalysis scripts made Python
  write `src/__pycache__/krk_method.cpython-314.pyc` (11:35:27 UTC). That is a bytecode
  cache. `src/krk_method.py` itself is unchanged; its hash was checked after this
  happened.
- The original `stage2/controls/controls_result.json` was not overwritten. The committed
  controls were run through a wrapper that writes
  `stage2/reanalysis/controls_committed_result.json`.
