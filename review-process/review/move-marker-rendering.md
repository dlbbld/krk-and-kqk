# Plain asterisk rendering correction

Reviewed adaptation: `593b6e4`, based on `b42779d`.
Runtime source identity: `cb118d80c3a47924`, unchanged.
Codex, 2026-10-21. Presentation fix prompted by Daniel's screenshot.

The screenshot displays a backslash before the uniqueness asterisk. That
escape is unintended reader-facing text. All five methods now use plain ASCII
asterisks separated by a space. The shared legend starts with "(*)" so it
does not become a Markdown bullet. All 61 instruction markers stay in place,
including the six Q1/Q2 steps and both R3 steps.

PowerShell's Markdown renderer produces exactly the expected plain asterisks
in each instruction excerpt: 21, 17, 5, 15 and 8 including the five legends.
No rendered excerpt contains a backslash-asterisk sequence. The reported R1
line renders its bold title followed by a single plain asterisk. This verifies
the source in that renderer; it does not claim a direct observation of the
user's original viewer after the fix.

The updated formatting checker confirms all placements against the frozen
complete graph counts. Its current LF SHA-256 is
`f5878d5b68d3e572db6372be8a1fb9d59747d2444115f1d3a4a2811e82df5aa6`.
Canonical comparisons establish that every document differs from the prior
commit only in marker typography. All five continuation tables, three
continuation-condition checks, six instruction-litmus checks and the document
and whitespace gates pass. No new graph measurement is claimed.

The permanent presentation record and standing guidance are updated. Original
independent-review inputs and measurement evidence remain frozen.
