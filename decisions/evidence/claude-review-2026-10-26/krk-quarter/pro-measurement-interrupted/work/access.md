# Access and provenance

- **Model:** Claude, model ID reported by the environment as `claude-opus-5-5` (Opus 5.5),
  running as an agent in Claude Code / Claude Agent SDK. I cannot independently verify
  the serving provider, build or exact weights beyond that self-report.
- **Date:** 2026-10-26 (from the environment).
- **Workspace:** `/work` on Linux (WSL2). It was not a git repository and initially
  contained only `prompt.md` and `instructions.md`.
- **Files read:** `/work/prompt.md`, `/work/instructions.md`. Nothing else from the
  project. No author code, tests, measurements, reviews or history were seen.
- **Tools:** bash, file read/write/edit tools. No web access was used; nothing was
  downloaded.
- **Libraries:** Python 3.14.4, python-chess 1.11.2, used only for board representation,
  move legality, check/checkmate/stalemate detection and SAN/FEN formatting. No engine or
  tablebase. The mating-task search is my own code, written to interpret the delegated
  mating task.
- **Clarifications / additional inputs:** none received. The user's message asked for the
  first-reading stage only.
- **Automatically loaded context:** the harness system prompt (generic agent and tool
  instructions, environment facts such as date and model ID) and an automatically attached
  user e-mail address used only for attribution. It was not used in any artifact content.
  No project-specific memories, skills, CLAUDE.md files or other project documents were
  loaded, as far as I can see.
- **Memory of the project:** none. I have no recollection of this method, its author or
  earlier versions. This is a self-report: I can't certify isolation of the training data or
  serving environment from this prompt alone.
- **Input history:** the conversation began with the user's single request. No earlier turns
  existed in this context.
- **Artifacts produced:** `reading.md`, `games.md`, `usability.md`, `access.md`,
  `src/krk_method.py`, `src/krk_play.py`, `src/krk_probe.py`, `src/make_games.py`,
  `src/README.md`.
- **Scope kept:** no enumeration of starting positions and no exhaustive game search. Only
  the five games in `games.md`, a few trial games (five automatic runs and two hand-directed
  runs during development, reflected in the kept games or in `reading.md`), and individual
  probed positions quoted in `reading.md`.
