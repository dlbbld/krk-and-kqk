# KQK reference and playing section hierarchy

Reviewed documentation and exporter commit:
`7d8fdc04d342a1cd0efbfaa1d938cf578c11d5f4`.
Runtime source identity: `5aea58a16fad4193` (unchanged).
Reviewer: Codex. Date: 2026-10-19. Heading alignment only.

- **KL1 — Matching structure.** All three KQK documents use H2 The words
  before H2 How to play, with H3 glossary subsections. The glossary already
  had the required level; rename the following Instructions/The instructions
  heading to How to play. All other document text is unchanged.
- **KL2 — Export compatibility and validation.** The instruction exporter
  recognizes How to play as a playing-section heading. Its input boundaries
  and isolation checks remain intact; frozen packets remain unchanged.
  Exact per-document comparisons, written-continuation checks, all six
  instruction-export tests, documentation links/dependencies and whitespace
  checks pass. Runtime source is unchanged; no new graph measurement is claimed.

The standing hierarchy decision is recorded in PROJECT_DNA.md.
