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
