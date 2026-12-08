# Access addendum, stage two

Date: 2026-12-02. The first-stage `access.md` is unchanged.

Model and provider, as stated in this session's system prompt: Grok 4.7, released by xAI. That identity is not certified from the prompt alone.

Tools and libraries: the file reader, the shell, and python-chess 1.11.1 through the frozen `selector.py`. python-chess was used only to replay the checker's longest line (legal replies, checkmate). No engine, no tablebase, no network search, no measuring program. `selector.py` was not edited.

Files read: `02-measure.md`; `blind-result/summary.json` (whole); `blind-result/findings.jsonl` (empty); the first lines of `blind-result/per-start.tsv` and `blind-result/reached.tsv`; the one `per-start.tsv` row for `8/8/8/8/8/7Q/2k5/K7 w - - 0 1`. SHA-256 was taken of `selector.py`, `reading.md` and `instructions.md`. The rest of `per-start.tsv` and `reached.tsv` was not read. No author results, author code, or second-reading directory. There is no `blind-result-<name>/`.

Automatically loaded environment: the system prompt's list of bundled skill and workflow paths. Those files were not opened. The prior turn's artifacts and the instruction to follow `02-measure.md` were the task context. No clarification and no other input.
