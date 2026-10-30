# Claude follow-up: numbering, manuscript and companions

Reviewed Claude commit: `769d3b71a1712707550acd2f7d8e1514dba7f972`.
Integrated candidate: `218b483fd0630e1438aae0626da0b34945c479ad`.
Runtime source identity: `1fbd77979f2eff35`.
Codex, code-aware development review, 2026-10-30; not an independent
instruction-first publication review.

## Numbering fixes: agree

The reported bugs were in checker expectations, not in the playing rules.

- `kqk_terminal_choices_check.py` still expected the CLI strings `C1` and
  `A1` in its focused witnesses. The production labels are now `1.1` and
  `2.1`. Claude's replacements match the actual output.
- `kqk_quarter_l1_check.py` already translates graph labels to stable internal
  IDs, but compared them directly with numeric PGN comments. Translating the
  PGN label at that comparison is correct. Its final expected comment list
  is now `4.3, 4.2, 4.1, 5.2`, matching the existing example.

I ran the corrected terminal witnesses against the Linux release executable.
I replayed the four-move KQK quarter-board example against the current Rust
library with its remembered continuations, checked its moves and final mate
with python-chess, and passed those numeric annotations and corresponding
legacy-labelled edges through the corrected `inspect_example` function.
Restoring each pre-fix comparison from `03bb504` makes its focused check fail
on the same input. Both fixes therefore address reproduced mismatches.

This was a focused regression check, not a rerun of either checker's complete
multi-method graph audit. No production source changed in Claude's commit or
the merge; the runtime identity remains that measured for the explicit corner
task at `9f4d4c3`.

## Manuscript and companions

- **MF1:** Addressed. The abstract no longer says nobody checks the earlier
  descriptions, and the introduction acknowledges that implementations are
  derived from prose rather than following it without interpretation.
- **MF2:** Addressed in the integrated text. The comparison uses defined
  geometry, local attack/guard conditions and continuations, and attributes
  stalemate avoidance to these together with priorities and exclusions.
  It does not assert that this property is historically novel.
- The board-size statement now correctly concerns a generalised strategy
  with a move added for boards of sizes four and five. This matches the
  qualification established in the preceding literature review; no new
  literature search was performed in this follow-up.
- Figure 4 now identifies White moves 6, 7, 8 and 12 rather than calling them
  consecutive. The README explicitly leaves the wider novelty survey open.
- **IC1–IC3:** Addressed. The informal fence is explained, the opposition
  captions specify the rook's file/rank, and the overview caption recognises
  that Black has already replied. The four half-board continuations have
  been rejoined; whitespace-normalised instruction text is identical to
  `03bb504`.

Claude's commit predates the newly adopted explicit corner-mating routine.
During the merge I retained that routine and the numbered one-instruction
Otherwise branches, while incorporating his safety/novelty qualifications.
The merged manuscript does not restore the delegated mate search.

## Checks and limits

The integrated candidate passes document/link gates and all six rule-form
checks. All thirteen illustrated games (114 White choices) still match the
current stateful controllers; the deliberately false annotation is rejected.
The half-board and quarter-board companion PDFs were regenerated from the
merged sources and visually inspected. Layout bounds, smaller Black-reply
arrows and single full-title occurrences pass their focused checks. The
current manuscript source compiles successfully with the desktop compiler.

The paper PDF supplied by Claude predates our explicit corner task. It is
retained as an older reading copy, and `paper/README.md` explicitly warns that
it does not represent the current source. It was not regenerated or visually
reviewed in this follow-up. Use the current TeX source for the new task.

No further defect was found in the reviewed numbering repairs. The broader
publication issues remain: wider novelty assessment, exact final-candidate
evidence for all methods, qualifying independent reviews and the other open
mathematical/bibliographic questions. This review does not clear the
publication gate; the push is to the development branch.
