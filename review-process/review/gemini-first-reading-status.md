# Gemini first readings and example errata frozen

Instruction commit: `2d007c8`, associated runtime identity `228c59ff10688b16`.
Later author comparison: `8778492`, identity `e4e7d81c5b593e36`; not yet exposed.

Gemini 4 Argon High has independently written both KQK half-board and quarter-board
accounts, selectors, example games, usability predictions and access reports in
separate isolated contexts. The [permanent record](../../decisions/gemini-review-2026-10-26.md)
retains the original artifacts and provider interruption statuses.

A coordinator mechanics replay validates four selected games per method and
rejects one selected initial position per method because Black is already in
check. Original examples are retained. Gemini supplied separate errata and legal
replacement games; all five corrected examples per method replay to mate.
Neither method nor selector has been changed. The initial quarter-board R1
double-choice counterexample was also illegal and is explicitly rejected.

No exhaustive measurement or code-equivalence verdict exists yet. Freeze the
measurement harness in Git before a full run, then freeze the result before
revealing author code. The Claude allocation is complete and separate.

Both local full measurements are now running from exact committed Argon-derived
selectors and harnesses, after preserving original command and memory failures.
The quarter harness's descendant-audit memo defect has a separately frozen
correction with negative controls. Author-code access remains closed.

Daniel approved a switch after Argon quota exhaustion and confirmed the installed
`gemini-3.8-flash-high` model with high effort. The quarter Flash handoff is saved;
the half handoff is still running. This is a mixed-model continuation in each
existing isolated context, not another independent review. The permanent record
retains source identities, controls, limitations and traces. Reusable CLI/model
instructions are now in `docs/instruction-litmus-test.md` and PROJECT_DNA.md.
