# Access and Prior Knowledge Record

## Prior Knowledge Disclosure
- **Project-specific knowledge:** None. Before reading [prompt.md](file:///work/prompt.md) and [instructions.md](file:///work/instructions.md) in this session, I had no recollection or prior knowledge of this "KRK half-board" project, its rule numbering (`0.1`–`0.2`, `1.1`–`1.4`, `2.R1`–`2.R7`, `2.F1`–`2.F7`), its specific definitions (e.g., half cages, king approach square), its author, repository, tests, or prior reviews.
- **General background knowledge:** Standard rules of chess, FEN/algebraic notation, general programming in Python, and standard textbook KRK endgame principles. General chess knowledge is not used to fill gaps or override literal rule text.
- **Isolation caveat:** While this session started with no conversation history or project memories visible in context, I cannot independently verify host-level workspace isolation or pretraining corpus contents from inside the session alone.

## Environment, Model, and Date
- **Assistant / Provider:** Antigravity (Google DeepMind).
- **Model:** Reported via session settings metadata as Gemini 4 Carbon (High). Exact model weights, build identifier, and pretraining history are unknown inside the session.
- **Date (UTC):** 2026-12-01 (`2026-12-01T07:16:29Z` initial turn; resumed `2026-12-01T07:38:08Z` after a server restart notice).

## Files Read and Inputs Received
- **Project files read:**
  - [prompt.md](file:///work/prompt.md) (lines 1–118)
  - [instructions.md](file:///work/instructions.md) (lines 1–265)
- **Workspace inspection:** Listed `/work` (`ls -la /work`) and checked `chess.__file__` (`/work/chess/__init__.py`). No other files were read.
- **Additional user inputs:**
  1. Initial task request specifying isolated first-stage reading, selector implementation, sample games, usability, and access records without browsing, delegation, or model switching.
  2. Continuation request (`2026-12-01T07:38:08Z`) after a system server-restart notice, instructing: save `access.md` immediately, write `reading.md` incrementally (saving after each phase), and stop after the `reading.md` checkpoint before implementation.
- **Clarifications / author material received:** None.
- **Automatically loaded context:** Standard Antigravity system prompt and built-in CLI skill descriptions (no skill `SKILL.md` files were opened; no workspace memories or repository instructions were present).

## Tools and Libraries Used (to this checkpoint)
- **Agent tools:** `read_file`, `run_command` (sandboxed), `update_steps`, `write_file` (and `edit_file` for incremental updates to `reading.md`). No web search, subagents, workflows, or external network access used.
- **Runtime / libraries verified available in `/work`:** Python `3.14.4` (`GCC 15.2.0`) and `python-chess` `1.11.2` bundled at `/work/chess`.
