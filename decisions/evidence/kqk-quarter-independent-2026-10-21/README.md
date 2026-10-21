# KQK quarter-board: independent review — 2026-10-21

Coordinator guide. Give each reviewer only 01-initial.zip, or its two files,
prompt.md and instructions.md. Do not give this entire directory to a reviewer
at the initial stage. No AI review or measurement has been run by this export.

1. Use separate fresh Gemini and Grok contexts and workspaces, outside the
   author's repository. Restrict project-file access to the supplied workspace.
   Do not reuse the prior method's conversation, code, review or results.
   If prior project knowledge remains, disclose it and choose a fresh context;
   asking an AI to forget does not establish independence.
2. Initially supply only the two files inside 01-initial.zip. They contain the
   Plan of play, The words (including definition tables) and How to play.
   Explanations, example games, author code/tests, history and prior measurements
   are excluded. Both reviewers receive identical initial bytes. Keep their
   outputs, questions and any author replies separate; never give one reviewer's
   findings to the other as part of an independent first reading.
3. Retain reading.md, independent code, access.md, any games, every supplied
   input and the complete conversation/tool trace if available. Snapshot and
   hash these artifacts before supplying 02-measure.md.
4. Freeze the independent measurement separately, including exact selector and
   harness hashes, raw logs, result, games and the stage-two access addendum.
   Revised readings/selectors/harnesses remain separately identified runs.
5. Only then provide 03-compare.md and 03-author-source.zip for code comparison.
   Keep original findings when reconciling differences. Do not infer human
   usability from machine success.

manifest.json identifies the exact committed source, runtime identity, extraction
boundaries, templates and input/archive hashes. This preparation is development
review work, not publication certification. Later prompts and author source are
coordinator-only until their stage. Existing review packets remain unchanged.
