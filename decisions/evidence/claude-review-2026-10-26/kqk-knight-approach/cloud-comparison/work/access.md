# Access and provenance record

## Model and run

- **Model:** this Claude Code session is configured for `claude-opus-5-5`
  (Claude Opus 5.5). The runtime can serve a turn with a different model, and I
  cannot verify which model served each turn, so the serving model is
  *configured, not verified*.
- **Reasoning effort:** "high" was requested by the user. I cannot observe or
  verify the effort setting applied by the runtime. No model was switched by me,
  and no usage purchase or billing change was made.
- **Provider / surface:** Anthropic, Claude Code on the web (remote sandbox,
  Linux). Exact model build/version: unknown.
- **Date:** 2026-10-26 (session date given by the environment).
- **No request rejection or usage block** was encountered during this stage.

## Inputs

- **Repository as received:** branch `instruction-only`, one commit
  `4b25a3c Freeze instruction-only first-reading inputs` (author "Review
  coordinator"), containing only `prompt.md` and `instructions.md`. No git
  remote.
- **Files read (project):** `prompt.md`, `instructions.md`. Both are unchanged.
- **Files read or listed (environment, not project material):**
  - a listing of `~/.claude` (projects, skills, plugins directories);
  - `~/.claude/launcher-settings.json` (a Stop hook running a git check;
    permission to use skills);
  - the first 40 lines of `~/.claude/stop-hook-git-check.sh` (checks for
    uncommitted or unpushed work; does nothing when there is no remote).
  - A search for `CLAUDE.md` found none, and no memory files exist.
- **Not accessed:** the author's repository, code, tests, measurements,
  examples, explanations, previous reviews and development conversations. No
  web browsing or web search was used. No other repository was connected.

## Automatically loaded context

- Claude Code's generic system prompt for the web surface: tool descriptions,
  git and communication guidance, model-identity note, scratchpad path.
- A system reminder with the user's account email (used for nothing in this
  work) and git attribution lines for commits.
- A listing of available skills (Anthropic default skills such as docx, pdf,
  xlsx, artifact-design, code-review, session-start-hook; none is about chess or
  this project). **No skill was invoked.**
- No project `CLAUDE.md`, no saved memories, no previous-session transcripts
  were loaded or read.
- Prior knowledge: I have no recollection of this project, its instructions or
  any implementation of it. I used ordinary chess knowledge (KQK mating and
  stalemate patterns) and general programming knowledge. I cannot certify
  isolation beyond this statement.

## Clarifications and additional inputs received (all from the user/coordinator during this session)

1. The initial task message: perform the first stage described in `prompt.md`
   (save reading.md, independent source, games.md, usability.md, access.md;
   commit; then stop).
2. A follow-up: keep the initial-stage boundary; only the two files and
   ordinary chess mechanics are authorised inputs; preserve partial artifacts
   if usage limits block work; do not purchase usage, change billing or switch
   models. Stated to add no method clarification.
3. A follow-up: continue the task with Opus 5.5 at high effort; do not stop
   merely because of a usage banner; keep inputs unchanged; no author material;
   no exhaustive measurement; commit and report commit and hashes. Stated to
   add no playing instruction or intended interpretation.

None of these messages contained a playing instruction or interpretation of
the method, and none was used as one.

## Tools and libraries

- Claude Code tools: Bash, Read, Write, Edit, Glob/Grep (none for web).
- Python 3.13.17, standard library only.
- **Chess library:** none used. `pip install chess==1.11.2` (python-chess) was
  attempted for a mechanics cross-check and failed to build. It was not
  installed and not used. Chess legality comes from my own `src/kqk_mechanics.py`
  (king and queen moves, check, mate, stalemate, FEN), checked by
  `src/test_mechanics.py` on known positions. No engine or tablebase was used.
- Git (local commits only; nothing pushed, no pull request).

## Computation performed

- The five games in `games.md`; 13 single positions in `positions.md`; 128
  small trial games from 8 hand-picked starts (`src/trial_games.py`); a few
  exploratory runs of the same kind from hand-picked starts while choosing the
  games (six of those hand-typed FENs were illegal and were rejected by the
  program).
- No enumeration of starting positions, no exhaustive game search, no
  measurement of success rates.
