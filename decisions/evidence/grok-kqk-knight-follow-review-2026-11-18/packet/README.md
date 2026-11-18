# KQK knight follow: independent review — 2026-11-18

Coordinator guide. Give each reviewer only 01-initial.zip, or its two files,
prompt.md and instructions.md. Do not give this entire directory to a reviewer
at the initial stage. No AI review or measurement has been run by this export.

Review order for every round: KRK half-board, KRK quarter-board, KQK knight
approach, KQK half-board, KQK quarter-board. Do not change the method
instructions during a round.

1. Use separate fresh Gemini and Grok contexts and workspaces. Copy the two
   files into a new, empty folder outside every repository and away from
   earlier review workspaces; never point a reviewer at files inside the
   author's checkout. Start each CLI from that folder in a new session, one
   per method and reviewer. Do not reuse the prior method's conversation,
   code, review or results. If prior project knowledge remains, disclose it
   and choose a fresh context; asking an AI to forget does not establish
   independence.
   Before launch, inspect the CLI's persistent memory, knowledge items and
   session store; record what is there and clear or disable anything about
   this project. Disable web search and fetch tools where the CLI allows it;
   the project is public. Prefer one non-interactive prompt per stage. Answer
   any clarification request only with this recorded sentence: "No
   clarification is available; record the uncertainty as a finding."
   Keep the CLI's own transcript or tool log where it provides one.
2. Initially supply only the two files inside 01-initial.zip. They contain the
   Starting domain, definitions (including definition tables), reading guidance
   and playing instructions, with the Note convention where present.
   Explanations, example games, author code/tests, history and prior measurements
   are excluded. Both reviewers receive identical initial bytes. Keep their
   outputs, questions and any author replies separate; never give one reviewer's
   findings to the other as part of an independent first reading.
3. Retain reading.md, independent code, games.md, usability.md, access.md,
   every supplied input and the complete conversation/tool trace if available.
   Snapshot and hash these artifacts before supplying 02-measure.md. Stage two
   may continue the session or start a new one that reads only its own frozen
   stage-one files and 02-measure.md; record which.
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
