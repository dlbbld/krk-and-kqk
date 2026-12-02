# KRK quarter-board: independent review — 2026-12-02

Coordinator guide. Give each reviewer only 01-initial.zip, or its three files:
prompt.md, instructions.md and selector-interface.md. Do not give this entire
directory to a reviewer at the initial stage. No AI review or measurement has
been run by this export.

Review order for every round: KRK half-board, KRK quarter-board, KQK Knight
Follow. Do not change the method instructions during a round.

The reviewer writes a selector and no measuring or comparing program. You run
both programs; manifest.json names their hashes at the packet's commit. Use
exactly those versions for every reviewer of the round.

1. Use separate fresh Gemini and Grok contexts and workspaces. Copy the three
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
2. Initially supply only the three files inside 01-initial.zip. They contain
   the Starting domain, definitions (including definition tables), reading
   guidance and playing instructions, with the Note convention where present,
   and the method-neutral form of the selector. Explanations, example games,
   author code/tests, history and prior measurements are excluded. Both
   reviewers receive identical initial bytes. Keep their outputs, questions
   and any author replies separate; never give one reviewer's findings to the
   other as part of an independent first reading.
3. Retain reading.md, selector.py, games.md, usability.md, access.md, every
   supplied input and the complete conversation/tool trace if available.
   Snapshot and hash these artifacts.
4. Run the checker on the frozen selector, outside the reviewer's workspace:
   python tools/review_checker.py --selector <frozen>/selector.py --piece R --output <blind-result>
   Freeze the result. Copy summary.json, per-start.tsv, reached.tsv and
   findings.jsonl into the reviewer's workspace as blind-result/, then
   supply 02-measure.md. The checker always ends: it follows no line beyond
   fifty moves and stops at its state limit with a failure.
   A second reading or a corrected selector is a separately identified run.
5. Freeze the reviewer's assessment. If blind exploration was incomplete, record
   the result as inconclusive, keep the frozen selector and stop before pairing.
   Otherwise export the author's graph at the
   packet's commit (krk_daniel --quarter graph) and run, outside the reviewer's
   workspace:
   python tools/review_paired_compare.py --selector <frozen>/selector.py --piece R --graph <graph> --blind-summary <blind-result>/summary.json --output paired.json --states comparison-states.jsonl --differences differences.jsonl
   Use fresh output paths for each run. If paired.json is missing or unreadable,
   stop and record the program error. If pairing exits 2, record the reason in paired.json, retain any partial traces
   and stop. A work limit is inconclusive. Continue only with exit 0 or 1
   and a result that records a completed comparison. Then run:
   python tools/high_level_review_compare.py --graph <graph> --per-start <blind-result>/per-start.tsv --reached <blind-result>/reached.tsv --output by-board.json
   Freeze the results. Only then copy paired.json, differences.jsonl and
   by-board.json into the reviewer's workspace as comparison/ and provide
   03-compare.md and 03-author-source.zip. Keep original findings when
   reconciling differences. Do not infer human usability from machine
   success.
   Freeze the reviewer's comparison report and access addendum.

manifest.json identifies the exact committed source, runtime identity, extraction
boundaries, templates, review programs and input/archive hashes. This
preparation is development review work, not publication certification. Later
prompts and author source are
coordinator-only until their stage. Existing review packets remain unchanged.

After the comparison report is frozen, supply 04-explanations-and-companion.md and 04-written-material.zip. Freeze both written assessments and the access addendum.
