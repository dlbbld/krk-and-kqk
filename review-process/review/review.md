# Stage one: preparation for later independent AI review

Reviewed commit: `e558b92e34fabd34db6e9d70bf10f05890551c3b`.
Runtime source identity: `fec095d1e64333dd` (both current Linux executables).
Reviewer: Codex, 2026-10-31; code-aware, high-level development audit.
This is preparation, not an independent instruction-first AI review.

Subsequent status: [stage two](stage-two.md) passed, H1–H5 were completed in
`d879824`, and the [stage-three report](stage-three.md) records the full run.
The [closure report](stage-three-closure.md) closes C1 after explicit agreement
and follow-up verification. This stage-one snapshot is retained as the original audit.

## Result and limits

All six methods pass the current public rule-number/title inventory and
static continuation-text checks. Five cleanup findings remain below. None
demonstrates a playing-rule failure; playing correctness was not tested in
this stage. No method change is proposed or adopted here.

No games were run, no complete graph was generated, and no independent AI
review was started. Earlier exhaustive results were not rerun. No claim of
publication readiness or tested practical usability follows from this audit.
Production source, playing instructions, examples and paper artifacts were
left unchanged. The new checker and standalone follow-up tasks are retained
in the reviewed commit.

| Method | Public labels | Parent rule bullets | Inventory / static continuations |
| --- | ---: | ---: | --- |
| KRK half-board (including optional switches) | 19 | 19 | Pass |
| KRK quarter-board | 27 | 26 | Pass |
| KQK Knight Follow | 11 | 11 | Pass |
| KQK half-board | 16 | 16 | Pass |
| KQK quarter-board | 17 | 16 | Pass |
| KQK Knight Push | 20 | 20 | Pass |

The total is 110 public labels and 108 parent rule bullets. The difference
is the compulsory second step in KRK quarter-board 3.2(2) and KQK
quarter-board 3.3(2). Neither step is counted as an extra parent rule.

## Findings for the next implementation pass

### H1 — stale generated Knight Push appendix (low severity)

`paper/generated/instructions-kqk-knight-push.tex:27,29` still says
"queen quarter cage's corner" in the rank-count and file-count definitions.
The current Markdown definitions say "quarter cage's corner". Its saved
excerpt SHA-256 is also stale. Regenerating the appendix in memory produces
only these two wording changes and the digest change. The other two generated
instruction appendices match their current Markdown.

Regenerate this TeX file from the current instructions. The PDF reading copy
is explicitly documented in `paper/README.md` as a snapshot of older paper
sources; that declared historical status is not a new defect. Do not silently
claim that the saved PDF reflects the current sources.

### H2 — instruction-packet heading counts five methods (low severity)

`tools/make_instruction_litmus.py:111` generates the heading
`# Five-method instruction litmus test`, while its next paragraph says six
tests and the registry contains six methods. Correct the current generator's
heading. Preserve frozen old packets. The package builder was exercised only
in memory with dummy prompts; no reviewer input workspace or new packet was
created or sent.

### H3 — historical numbering checker presented as current-use guidance (moderate severity)

`docs/rule-numbering.md:179–188` directs readers to
`rule_numbering_check.py` without explaining its now-historical applicability.
That checker requires every runtime file to equal a label-only transformation
of retained base `c97619c33acdf39d0e474543db8fa062bee50ed3`.
Later adopted playing changes make that contract inappropriate for the current
candidate. Its inventory at `tools/checks/rule_numbering_check.py:59` also
excludes only KRK's compulsory 3.2(2), not the newly added KQK 3.3(2).

Keep the research checker and its pin intact. Mark the guidance as historical
and document the new `method_surface_check.py` command for current inventories.
Do not relax the old source-equivalence assertion to make a current run pass.
This finding comes from static inspection; the pinned migration check was
not executed or overridden.

### H4 — Knight Follow CLI labels appear out of phase order (low severity)

`src/kqk/knight_follow.rs:29–30` places M1/M2 first in the display `RULES`
array. Consequently `labels` prints 4.1/4.2 before 1.1–3.5. All numbers and
titles are correct. Consider printing the public inventory in document phase
order. This is a presentation advisory: the controller selects rules through
its phase-specific code, so this observation does not establish a playing
priority error. Keep its actual priorities unchanged.

KRK half-board's optional rules are deliberately printed within their branches
but documented in a separate extension. That difference is not flagged.

### H5 — KQK quarter-board source comments omit the new manoeuvre (low severity)

`src/kqk/quarter.rs:385–386` describes "R1--R4" and says every other rule
restarts at R1. Line 421 similarly describes "R2--R4" and a universal restart.
These comments omit R5 and its compulsory queen continuation through
`Next::RestoreQuarter`. Update the comments to describe the adopted behaviour.
The continuation is present in the implementation; no production change or
new playing condition is requested by this finding.

## Checks performed

- `python -X utf8 tools/doc_gates.py`: pass; links in 786 governing documents,
  glossary consistency and exchange-dependency checks pass.
- `rule_form_check.py` and `unused_definition_check.py`: all six methods and
  their historical negative controls pass. Receipts are alongside this report.
- `test_rule_labels.py`: five tests pass; `test_doc_gates.py`: 24 tests pass.
- `cargo check --all-targets --target-dir target/wsl-tests` and
  `cargo fmt --check`: pass using Ubuntu/WSL. This is Linux build validation;
  native Windows executable execution was not validated in this stage.
- `method_surface_check.py`: both binaries match the current runtime source
  identity; all 110 rule numbers, 108 parent-rule titles and static
  continuation-text probes pass. Both compulsory-step identifiers occur in
  the instructions; their CLI descriptions are not compared as parent titles.
  Eighteen mutations (removed label, duplicate label and incorrect title
  for each method) are rejected. Current instruction excerpt extraction and
  generated-appendix comparison were exercised. The JSON records excerpt
  digests and the checker's SHA-256 after CRLF-to-LF normalization.
- Static PGN inventory: 178 rule annotations in 18 annotated games use known
  labels. This did not replay moves or validate legality.
- Retired selectors `--knight-approach` and `--cage-knight` are rejected.
  A current-name scan of the main Markdown/TeX surfaces found no additional
  stale public names; historical rename notes are intentional.

The surface checker exits 1 because it reports H1, H2 and H4; this is its
intentional findings status, not an aborted run. H3 and H5 are manual findings.
The checked source and checker are committed at the reviewed revision.

Reproduce the bounded inventory check under Ubuntu/WSL from the repository:

```sh
python3 tools/checks/method_surface_check.py \
  --binary-dir target/wsl-tests/release \
  --output target/stage-one-surface.json
```

The saved machine output is [surface-check.json](surface-check.json).
The other receipts are [rule-forms.json](rule-forms.json) and
[unused-definitions.json](unused-definitions.json). They are development-audit
receipts, not full-domain mating measurements.

## Next stages — pending, not run

First resolve the five cleanup findings. Then stage two should use bounded
positions and targeted rule boundaries across all six methods, with emphasis
on the two KRK methods and Knight Follow that Daniel named for later review:

- KRK half-board: preparation, direction selection, optional switches and
  explicit continuations.
- KRK quarter-board: the explicit mating task and compulsory rook second step.
- Knight Follow: maximum-shrink entry, inversions, follow choices and mating entry.
- KQK half-board: cage construction, close/wait boundaries and finishing entry.
- KQK quarter-board: king-target eligibility, edge opposition, temporary cage
  loss, compulsory queen restoration and transition to line following.
- Knight Push: inclusive counts, rank/file direction, one-line phase-four entry
  and finishing rows. Include board reflections in the targeted cases.

Stage three should run the complete current technical suite and exhaustive
permitted-game verification, with document/controller comparisons, continuation
memory, priority, exits, termination and board-history checks against an exact
committed candidate. Passing stage one supplies none of those deeper results.
Prepare the later isolated independent AI review only after that work. This
pass does not change the existing paper draft's selection of methods.

## Previous exchange processed

Claude's prior reply to NP1–NP3 has been read. Its current wording/evidence
pointers were checked at high level; its old numerical claims were not rerun.
Lasting Knight Push audit information remains in
`decisions/knight-push-phase-four-review-2026-10-30.md` and the retained step-one
receipt under `decisions/evidence/`. Current open work is stated independently
in `TASKS.md`. This report replaces our prior review after processing that
reply; the feedback folder is untouched. No independent-review evidence is
created by either exchange.
