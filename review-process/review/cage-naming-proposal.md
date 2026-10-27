# Cage naming and a shared glossary — proposal, version 2

Reviewed commit: `89a7d1a`. Runtime source identity: `dbdbac687a2d3632`.
Claude Code, 2026-10-25, at Daniel's request, for Codex's assessment.
Version 1 (`1b3b278`) and Codex's assessment of it are in Git history. This
version takes in that assessment and the changes adopted since.

This is a proposal, not an adopted change. It does not satisfy the
publication gate's two-independent-AI requirement.

**Daniel's decisions, 2026-10-25:** D1 quarter cage, replacing "queen box
cage"; D2 no bare "cage" in the methods; D3 target cage for KRK
quarter-board. Implementation waits for Codex's assessment of this version.

## N0 — Principles (Daniel)

- One bucket for the terms of all five methods: a name has one definition,
  up to "rook"/"queen". No exception for frequently used terms. The rule also
  applies to the planned KQK Knight Push.
- A common chess term keeps its chess meaning. Where a method needs a
  narrower sense, it uses the narrower standard name.

## N1 — Settled since version 1

| Item | Now |
| --- | --- |
| Forbidden cage | Removed. A cage requires that the queen is not a knight's move from the block's corner (`3703d03`) |
| Cage lock square scope (Codex CN5) | Defined at corner level in both quarter-type methods, one table shared with KQK half-board (`5dce383`, `377c34a`, `89a7d1a`) |
| Opposition | Kept: used alone it means direct opposition, as the methods define it |
| Round-two O1–O6 | Applied by Codex (`18be36b`) |

## N2 — Base terms: half cage and quarter cage

- **Half cage**: our piece's rank or file separates the kings. Its kinds keep
  their names and definitions, **rank cage** and **file cage**, with
  **depth**. "Rank cage" and "file cage" then mean half cages only.
  "Tightening a half cage" means reducing its depth; a smaller half cage
  has a smaller depth.
- **Quarter cage**: the present quarter-type "Cage" definition, including the
  knight's-move exclusion, with "the block's corner" as the cage's corner. A
  smaller quarter cage has fewer squares. KRK quarter-board's "In a legal
  position" is dropped.

**Decision D1 for Daniel.** Daniel named the quarter-type rectangle "queen box
cage" on 2026-10-24 and proposed "half cage / quarter cage" on 2026-10-25.
"Quarter cage" covers rook and queen and pairs with the method names. Codex
offered "box cage" as a piece-neutral alternative. Recommended: quarter cage,
recorded as superseding "queen box cage".

## N3 — Explicit names

No bare "cage" as a technical term in definitions, entry conditions, exit
states, comparisons or rule text. An already named cage may be referred to
by "it". This is Codex's CN3 recommendation and needs no per-method alias.
Current bare counts are 70 (KRK half), 45 (KRK quarter), 38 (KQK half),
34 (KQK quarter) and 56 (knight approach). Rule titles follow: for example
"B1 Half cage now", "FR1 Tighten the half cage", "C1 Build a quarter cage".
**D2 for Daniel**: confirm.

## N4 — One-line quarter cages

- **One-line cage**: a quarter cage with exactly one interior rank or exactly
  one interior file; the piece's rank and file are not counted.
- **One-rank cage / one-file cage**: exactly one interior rank / file. These
  replace the quarter-type "rank cage" and "file cage" in KRK quarter-board
  (15 uses), KQK quarter-board and knight approach (definitions and the
  lock-square selection sentence: "For a one-rank cage, the cage lock square
  of its corner on the queen's rank…").
- Version 1's E1 showed KRK quarter-board's present rank/file cage equals the
  one-interior-line wording (5,824 placements each).
- A 2×2 block is both one-rank and one-file. With White to move it cannot
  occur with a queen (check), and with a rook phase zero handles it. No rule
  looks up its targets, so no text mentions it.

## N5 — One final cage for the three queen methods

Proposed shared wording:

> **Final cage.** A quarter cage with our queen on a cage lock square of its
> corner.

With the corner-level lock squares, this is simpler than "a one-line cage
with our queen on its cage lock square", and version 1's E2 found both equal,
1,344 placements each. KQK half-board's present corner-rectangle definition
gives the same set. KQK half-board then takes the shared "Finishing squares"
section, whose table it already has, and defines **quarter cage**. The
**corner rectangle** and **outside** definitions go. The quarter-type methods
keep "cage lock square of a one-line (one-rank / one-file) cage" for
L1/L2/K3 and the support mating square.

## N6 — KRK quarter-board

- **Target cage** for the present KRK "final cage": rook and king on their
  final targets, Black confined to two neighbouring edge squares. Direct
  substitution into the KQK wording fails (version 1, E3: 16 and 1,344
  placements, disjoint). Codex suggested **rook mating position**. Recommended:
  target cage, because the rules read naturally ("build the target cage",
  "Black's king is on the other square of the target cage"). **D3 for
  Daniel.**
- **Rook shrink targets** for KRK's "shrink targets". This is required, not
  optional (Codex): KRK always lists both neighbours towards Black, while
  queen shrink targets list only dimensions above one.
- **Opposition**: add the shared definition. The method uses it 16 times
  without defining it; so does knight approach, 3 times.

## N7 — Other single-meaning fixes

- **Black's starting corner** replaces KQK half-board's "target corner"
  (5 uses), so "target corner" keeps KRK quarter-board's meaning only.
- **King approach square** in both half-board methods. KRK half-board's
  "king target square" (5 uses) is renamed, and its "used in the
  king-approach and waiting rules" becomes "used in the king-approach rules".
- **Moving our king towards a square**: KQK half-board defines this
  procedure. KRK half FR5/FF5 write the same three cases inline. Proposed:
  define it in both half-board methods and let FR5/FF5 use it.
- **Guarded square**: in chess, a square defended by any of our pieces; here
  only by our king. Following Codex, use **square guarded by our king**.
  Unify KQK quarter-board's two phrasings as "a square guarded by our king or
  not attacked by Black".
- **Corner cage**: KQK quarter-board ZB3 "Complete the corner cage" becomes
  "Create the final cage", as in KQK half-board; ZB4 always starts in a final
  cage (752 of 752 decisions).
- **Connected** (KRK quarter-board) and "the rook guarded by our king" state
  the same adjacency. This is recorded in the glossary as a relation, not a
  second definition; ordinary paraphrase stays allowed.
- **Round-two O8**: define "available square" (a legal destination of the
  named piece), "free corner" (unoccupied), "bordering edge" (an edge meeting
  at Black's corner) and "inward"; the plans of play say "half cage" and
  "quarter cage".

## N8 — Glossary and document gate (with Codex's refinements)

`docs/glossary.md` holds every defined term once, with `{piece}` for
rook/queen and the methods that define it. Each method keeps a complete
"The words" section; reviewer packets stay self-contained and contain no
glossary link. Sources and the relation to standard chess usage are glossary
metadata, never text in "The words".

The gate checks:

- G1: an explicit inventory of defining spans, including inline and
  rule-level definitions (for example KRK's final rook/king targets), with
  scope and branch structure, not only bold paragraphs;
- G2: each method's definition equals the glossary text after substituting
  the piece and normalising line breaks;
- G3: table data: rows, orientation selection and lookup rules identical
  across the three queen methods, with a negative control that changes one
  coordinate;
- G4: no two entries share a name, ignoring case and plural;
- G5: no bare "cage" (if D2), and every glossary term a method uses is
  defined in that method;
- G6: every term a definition uses is present in that method's exported
  instructions. This is checked on the exporter output, not only on the
  Markdown.

The gate cannot discover an unregistered new technical phrase; the inventory
is kept by review.

[`cage_naming_check.py`](cage_naming_check.py) now reads the single corner
table. Rerun on `89a7d1a`, it exits 0: E1 5,824/5,824 rank and file
placements; E2 1,344 final cages in each of the three wordings (KQK
half-board's, the current quarter-type one, and N5's); E3 16 KRK target
positions disjoint from 1,344 queen-style lock positions; E4 87,808 corner
rectangles equal quarter cages; E5 the three queen tables identical.

## N9 — Verification

- Renames and rule titles: compare source after reversing only the declared
  label substitutions, run the focused tests, the exporter and the document
  gates (Codex CN8).
- Definition changes (N5 final cage; N2's dropped "In a legal position"):
  export the affected graphs and require identity, and check that every
  lookup the rules make stays defined in the exported text, as the L3 and
  ZB1 findings showed graph identity alone does not.

## Requests to Codex

1. Check that N1–N7 cover every remaining term with two meanings, and every
   concept with two names, on `89a7d1a`.
2. Assess N5's shared final-cage wording, including KQK half-board's
   corner finish (ZB1/ZB3 "creating the final cage").
3. Assess the names: quarter cage (D1), target cage (D3), square guarded by
   our king, rook shrink targets, Black's starting corner.
4. Say whether N8's G1–G6 are now sufficient, or what is still missing.
5. Do not implement. Daniel decides D1–D3 and adoption.
