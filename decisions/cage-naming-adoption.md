# Shared cage names and glossary

Implemented 2026-10-26 following Daniel's explicit approval in chat.
Baseline: `039ff2b8a8674efb685decaf02cb4c097e648b29`, runtime source identity
`dbdbac687a2d3632`. This is development wording and naming work, not a release
or independent learner review.

## Adopted names and scope

| Term | Scope |
| --- | --- |
| Half cage | Rank or file separation, shared by rook and queen half-board methods |
| Rook quarter cage | The rook-to-corner block, with our king outside and Black off the rook's lines |
| Queen quarter cage | The queen-to-corner block with those occupancy conditions and the existing knight-square exclusion |
| One-line / one-rank / one-file cage | The corresponding quarter-type confinement; rank cage and file cage now name half cages only |
| Final cage | The queen quarter cage with our queen on a cage lock square of its corner |
| Target cage | KRK quarter-board's rook and king on their final targets |

Daniel approved the separate rook/queen quarter names after checking the
distinction: Kb6/Rc7 against Ka8 is the rook target picture, while replacing
the rook by a queen stalemates. The naming change preserves that distinction;
it does not apply the queen exclusion to the rook or restore forbidden-cage
filters in the queen rules. The names supersede "queen box cage" and the
proposal's single shared "quarter cage".

Other approved consistency changes: king approach square in both half-board
methods; rook shrink targets versus queen shrink targets; Black's starting
corner for the remembered half-board startup corner; square guarded by our
king; and explicit definitions of available square, free corner, bordering
edge and inward. The shared king-step procedure replaces the equivalent
three-case repetition in KRK half-board FR5/FF5. King distance explicitly
includes equal file/rank differences. No move, safety condition, priority,
continuation, remembered state or finishing coordinate changes.

## Glossary and isolated inputs

[The glossary](../docs/glossary.md) is the master text. All five method
documents retain complete definitions; the three queen finishing tables
match the master table. Metadata lives in
[`tools/glossary_inventory.json`](../tools/glossary_inventory.json), not in
comments in the reader documents. The exporter is unchanged and exports
plain, self-contained definitions without a glossary link or metadata.

Superseded on 2026-10-27: a method defines only the terms its playing rules
use ([PROJECT_DNA.md](development/project-decisions.md), shared method vocabulary).

The [glossary gate](../tools/glossary_gate.py), called by `tools/doc_gates.py`,
checks explicit defining headings and paragraph spans, equal canonical text
after rook/queen substitution and whitespace normalization, exact method
membership, distinct names, registered term use, absence of bare technical
"cage", dependencies, branch metadata, required target-lookup context and
shared table coordinates in the documents and actual instruction excerpts.
Link targets retain historical artifact filenames and are not technical prose.

The gate cannot discover arbitrary unregistered terminology, prove semantic
equivalence from text equality or prove that every playing rule uses a term
within its scope. Those remain review responsibilities. The corner-level lock
definitions and the pre-final support-square lookup were inspected explicitly.
Historical review packets, measurements, evidence and pinned research checkers
retain their original words and identities.

## Verification procedure

Use [`tools/checks/cage_naming_check.py`](../tools/checks/cage_naming_check.py)
with the retained [display-label map](evidence/cage-naming/label-map.json).
It reverses only the declared display strings and requires every runtime
source file to match the baseline. It separately compares the geometric
one-line and final-position definitions; these are geometric placements,
including positions inadmissible as White-to-move starts, not method-game
counts or new mating bounds. It also retains the six-square rook witness.

The focused checks cover all five continuation texts, rank/file symmetry,
the compulsory two-step rook manoeuvre text, actual instruction exports and
new negative controls for the glossary gate. Existing instruction tests are
run under Ubuntu/WSL. No full game-graph verification is required for the
declared label substitutions and equivalent definitions. Permanent receipts
are recorded only after committing the exact implementation and checker.

## Recorded results

Implementation commit: `c6b19662f147da54a9acc655473b891c6c7f445e`.
Measured runtime source identity: `228c59ff10688b16`.
Checker SHA-256, with LF line endings:
`978993d0d78b2a6367d4a53bb53b8da75493f5dd4976cc25127a8b036e7e8f36`.
The [receipt](evidence/cage-naming/results.json) records these identities and
the LF hashes of every measured dependency, verified against that commit.

The inverse-label comparison passed for every runtime source file. Across
223,944 geometric placements, the old and new final-cage descriptions each
selected 1,344 positions, with zero differences. The rook one-rank and
one-file descriptions each selected 5,824 positions, also with zero
differences. The existing rook/queen distinction remains: 87,808 rook quarter
placements versus 86,880 queen quarter placements. The six-square rook
witness is preserved. These counts have the geometric scope stated above.

Glossary consistency, table coordinates and instruction exports pass. The
focused existing Rust instruction suites pass all 90 tests under Ubuntu/WSL;
the document-gate, instruction-export and continuation-condition Python
suites pass all 33 tests. Native Windows execution was not used. No full
game graph or new mating bound was measured for this naming change.

## Wording follow-up, 2026-10-26

Six wording findings against the implementation were confirmed and corrected:

- The rook quarter-board restoration explanation now says "one-rank or
  one-file cage".
- Queen quarter-board uses "a square guarded by our king or a square not
  attacked by Black" throughout its equivalent destination-safety tests.
- Its phase-zero remembered corner is now the shared **Black's starting
  corner**, with the same definition as queen half-board. The glossary
  inventory includes both methods; no memory or move is added.
- Rank and file depth-one examples are restored in both half-board
  explanations, outside the canonical definitions.
- Rook quarter-board finishing definitions introduce the selection context,
  target corner and two knight-move squares in that order.
- Four wrapped rule titles now occupy single lines. The king-approach
  definition uses "It lies on" in the master and both method copies;
  the master file-play paragraph is wrapped normally.

These edits change no controller file, safety test, continuation or table
coordinate. The existing receipt above identifies the original naming
implementation; it is not a receipt for these later document revisions.
All 33 focused Python tests and the document gates pass after the follow-up.
The static continuation, symmetry and rook-manoeuvre text checks pass across
all five documents. No Rust tests or complete game graphs were rerun for
these document-only corrections.
