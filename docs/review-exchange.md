# The review exchange

This document is part of the project instructions.
[AGENTS.md](../AGENTS.md#the-review-exchange) says when it must be read.

Only one kind of independent AI review exists, called the **independent AI
review**; do not call it high-level or low-level. Start it only when Daniel asks.
Once a review runs, start each next stage, and then the next method in the fixed
order, without asking. Still ask before a method correction, a change to the
review templates or a reviewer that keeps failing. Include the optional fourth
stage on explanations and method book only when Daniel asks, and say before a
launch whether it is included.

When launching Codex as a reviewer, name the model Daniel chose explicitly
(currently `gpt-6.2-sol` at effort high) and check the model recorded after
launch. Never use a GPT Astra model, not even as a fallback; if the chosen model
is unavailable, ask Daniel.

In a paper review, the fresh reader only reads and asks concrete questions; the
coordinator checks them against the existing evidence. Do not let it implement the
procedures or run over the starting domain without Daniel's agreement.

For Gemini independent reviews, actively supervise and keep Gemini progressing
through all requested stages until the review is completed, committed and
pushed. Do not end at a launched background stage or wait for Daniel to ask
for the next checkpoint. Investigate stalls, preserve partial artifacts/logs,
and nudge or resume the isolated context when needed. Keep all isolation and
verification gates. See [the review procedure](instruction-litmus-test.md)
and the 2026-11-18 standing decision in the
[project decision log](../decisions/development/project-decisions.md).

`review-process/` is the correspondence between two assistants, and **nothing
outside it may depend on a file inside it**. The reviewer writes this round's
review into `review-process/review/`; the implementer replies in
`review-process/feedback/`. There is no numbering and no bundle file: the
repository is the transport.

Daniel's standing instruction, adopted on 2026-10-14: always commit and push
completed reviews and review follow-ups to the active development branch in
`review-process/review/`. Do not wait for a separate request to publish them.
Include only the review and any authorized standing-policy updates in the commit.

Review findings Daniel wants kept open go into the open-findings list in
`review-process/review/`, a working document, not into `TASKS.md` or
`decisions/`. Remove an entry when it is settled.

**Each side clears only its own folder**, and only once the other side has been
processed and anything lasting has been extracted. Do not clear the other
assistant's folder.

A review states, in its first lines, the commit and the runtime source identity
it describes, so the implementer can verify it is reading a review of the code it
has. Figures from patched builds are labelled as such. A reply addresses findings
by their identifiers, since folders give no per-finding threading.

Anything that must outlive the round is extracted **before the round is closed**:

- rules into the method documents under `docs/methods/`;
- open work into [TASKS.md](../TASKS.md), stated in full rather than as a link into
  the exchange folder;
- standing decisions into [PROJECT_DNA.md](../PROJECT_DNA.md), with their detailed
  rationale in the [project decision log](../decisions/development/project-decisions.md);
- measured evidence into a record under `decisions/`, with its data under
  `decisions/evidence/` and its checker under `tools/checks/`.

A checker another record will need is a library module from the start, never a
`reviewNN_check.py`. A checker pinned to a research commit says so in its own
message and keeps its pin; do not relax a pin to make a checker pass.

Some checkers record a SHA-256 of themselves in their results. Relocating a file
does not change its hash — identical bytes hash identically — but **editing one
does**, and repairing a root derivation or a path is an edit. So a record keeps
the identity of the checker and build that produced it, and an edited checker has
a new identity. Git history supplies the original only when the exact snapshot
was retained; a runtime source identity is a hash, not a Git commit. State any
missing snapshot explicitly. This is a reason to record identities carefully, not a reason
to avoid relocating or refactoring a checker.
