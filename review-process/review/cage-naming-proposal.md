# Cage naming and a shared glossary — proposal

Reviewed commit: `55bb4d399742de0bed5ff32257c0fbb024c3ca5e`.
Runtime source identity: `041c1462a97adcf7`.
Claude Code, 2026-10-25, at Daniel's request, for Codex's assessment.

This is a proposal, not an adopted change. No method document, controller or
checker was changed. It does not satisfy the publication gate's
two-independent-AI requirement. All five "The words" sections are unchanged
by `55bb4d3`; the findings below were rechecked on that commit.

## CN0 — Principle (Daniel)

Put every term of the five methods in one bucket. A name has one definition,
up to "rook"/"queen". There is no exception for a term because it is used often
or only inside one method family. A concept that appears in several methods has
one name. The rule also applies to the planned KQK Knight Push.

## CN1 — Collisions on the current branch

| Term | Meanings today |
| --- | --- |
| cage | half-board methods: our piece's line separates the kings. Quarter-board methods: a block from our piece to a corner, our king outside |
| rank cage / file cage | half-board: bounded by the piece's rank or file, any depth. KRK quarter: one-line cage along rank 1/8 (file a/h), rook on the neighbouring line. KQK quarter, knight approach: one-line cage with exactly one interior rank (file) |
| final cage | KQK half: corner rectangle with the queen on a cage lock square. KQK quarter, knight approach: one-line cage with the queen on its cage lock square. KRK quarter: rook *and* king on their final targets |
| target corner | KRK quarter: the corner on Black's side of the rook along the confined line. KQK half phase zero B: Black's starting corner, remembered |
| smaller | half-board: smaller depth. Quarter-board: fewer squares |
| one-line cage | defined in KRK quarter, KQK quarter and knight approach in two wordings; used undefined in KRK half's explanation (line 296) |
| corner cage | KQK quarter ZB3 "Complete the corner cage": not defined anywhere |
| king target square / king approach square | KRK half / KQK half: the same definition under two names |

Wording-only differences of one concept: opposition (half-board methods add
"In rank play they share a file; in file play they share a rank"), guarded
square, king distance (KQK half lacks "(Chebyshev distance)"), queen knight
distance, the KRK quarter cage's "In a legal position", the KQK half
support-mating-square sentence, and "a–d" against "a--d" in the
king-approach definitions.

## CN2 — Base terms: half cage and quarter cage

- **Half cage.** Our piece's rank or file separates the kings. Its two kinds
  keep their present names and definitions: **rank cage** (the rank) and
  **file cage** (the file), with **depth**. "Rank cage" and "file cage" then
  mean half cages only.
- **Quarter cage.** The present quarter-board "Cage" definition, with "the
  cage's corner" defined there. Drop KRK quarter's "In a legal position" or
  add it to all three; positions are always legal.
- **Smaller** is no separate entry. The depth entry says "a smaller half cage
  has a smaller depth"; the size entry says "a smaller quarter cage has fewer
  squares". "Tightening a half cage" means reducing its depth.

The two shapes already meet in one method. KQK half-board's corner finish
uses a quarter cage under the name "corner rectangle". E4 confirms that
"corner rectangle" with its "outside" wording defines exactly the quarter
cage (87,808 placements either way). Both of those terms then go.

**Decision for Daniel (D1).** On 2026-10-24 he named the quarter-type
rectangle the **queen box cage**. "Quarter cage" covers rook and queen and
pairs with the method names and "half cage". Adopting it supersedes "queen
box cage".

## CN3 — Bare "cage"

Recommended: no bare "cage" or "cages" anywhere in the method documents,
including rule titles and explanations. Every use names its kind. The current
bare counts are 70 in KRK half, 46 in KRK quarter, 38 in KQK half, 38 in KQK
quarter and 58 in knight approach. Most become "the half cage" or "the
quarter cage". Compound terms built on the word stay as they are: cage lock
square, one-line cage, final cage, forbidden cage.

The alternative is one line per method, "In this method, cage means quarter
cage", followed by bare uses. It is shorter, but it gives "cage" a
method-dependent meaning, which CN0 rules out. **Decision for Daniel (D2).**

## CN4 — One-line quarter cages

- **One-line cage.** A quarter cage with exactly one interior rank or exactly
  one interior file; the piece's rank and file are not counted. This is the
  KQK wording; KRK quarter's "confining the black king to a single rank or
  file" goes.
- **One-rank cage / one-file cage.** A one-line cage with exactly one
  interior rank / file. These replace the quarter-board "rank cage" and "file
  cage" in KRK quarter (about 15 uses, including R1, R3 and two example
  headings), KQK quarter and knight approach (definitions and the two table
  captions).

E1 confirms that KRK quarter's present rank/file cage (edge line, piece on
the neighbouring line) is the same set as "exactly one interior rank/file":
5,824 placements each, no difference. The 2×2 corner case is both one-rank
and one-file, as it is today.

An earlier note in TASKS.md suggested "edge-rank cage / edge-file cage".
"One-rank" is preferred because it matches "one-line" and says what the cage
does.

KRK half's explanation (line 296) says "an exception forbidding a one-line
cage", where it means a half cage of depth one. It becomes "a half cage of
depth one".

## CN5 — Final cage (KQK) and target cage (KRK)

**Update 2026-10-25:** the cage lock squares are now defined at corner level in
all three queen methods, with one shared table
([record](../../decisions/kqk-corner-lock-squares.md)). The final-cage part of
CN5 and Codex's CN5 finding are settled by that change.

- **Final cage**, one shared wording in the three KQK methods: "A one-line
  cage with our queen on its cage lock square." KQK half-board then takes the
  same "Finishing squares for one-line cages" section as KQK quarter and
  knight approach. That section has the two tables and the support-mating
  and mating-square definitions; KQK half's single table goes. E5 confirms
  that the knight approach tables equal KQK quarter's and that KQK half's
  eight rows are exactly their union. E2 confirms that KQK half's present
  final cage and the quarter wording are the same 1,344 placements.
  A corner-based alternative, "a quarter cage with our queen on a cage lock
  square of its corner", is also equal (E2), but it would need a second
  cage-lock-square definition per corner.
- **Target cage** for KRK quarter-board's present final cage: "Our rook and
  king are on their final targets. Black's king is confined to two
  neighbouring edge squares, one of them the target corner." The name comes
  from the final targets that define it. One shared definition is not
  possible without changing play. E3 finds the KRK final cage (16
  placements) and the KQK picture with a rook (1,344) disjoint: the rook
  stands on the knight square (c2 for a1), not the lock square (d2), and our
  king's square is fixed. About 18 uses change, including the phase four
  title and FR3/FF3 "Build the final cage". **Decision for Daniel (D3)**: the
  name. The alternative is to keep "final cage" for KRK and rename the KQK
  term (about 51 uses).
- KQK quarter ZB3 "Complete the corner cage" becomes "Create the final
  cage", as KQK half ZB1/ZB3 already say. Its move does create it.

## CN6 — Other single-meaning fixes

- **Target corner** stays KRK quarter's. KQK half phase zero B says "Black's
  starting corner" instead: "Remember Black's starting corner throughout this
  phase"; "use the cage lock squares for Black's starting corner"; 5 uses.
  KQK quarter ZB2 already says "Remember Black's corner".
- **King approach square** in both half-board methods: KRK half's "king
  target square" (5 uses) is renamed. This avoids a near-collision with KRK
  quarter's "final king target". Unify the dash typography.
- **Shrink targets.** KRK quarter's "shrink targets" and KQK quarter's
  "queen shrink targets" have different definitions. Renaming the KRK term to
  **rook shrink targets** makes the pair visibly distinct (optional).
- **Forbidden cage**: removed on 2026-10-25. The cage definition now says
  the queen is not a knight's move from the block's corner
  ([record](../../decisions/kqk-knight-corner-block.md)). D4 is settled.
- **Opposition** is a common chess term, so it must agree with its standard
  meaning (CN6a). The half-board sentence "In rank play they share a file;
  in file play they share a rank" becomes a separate note after the
  definition.
- **Guarded square, king distance, queen knight distance.** Use the KQK
  quarter wording in every method that defines them.

## CN6a — Common chess terms keep their chess meaning (Daniel)

A term that chess players already know must not get a project meaning that
differs from it. Where the methods use a narrower sense, they use the
narrower standard name.

Opposition is the case in point. According to
[Wikipedia](https://en.wikipedia.org/wiki/Opposition_(chess)), opposition in
general means the kings on one rank or file with an odd number of squares
between them. It also has distant and diagonal forms, and it is a relation
one side "has": the side not to move. **Direct opposition** is the kings on
one rank or file with exactly one square between them. KRK half, KQK half
and KQK quarter define "opposition" as exactly that picture, with no regard
to who is to move: "The kings share a rank or file with one square between
them." That is direct opposition, used as a geometric picture. KRK quarter
(16 uses) and knight approach (3 uses) use the word without defining it;
G6 would catch this, and both methods then take the shared entry.

Wikipedia also notes that "opposition" used alone normally refers to
direct opposition. The methods' definition therefore already agrees with
standard usage, and **the word stays "opposition"** (Daniel, 2026-10-25).
Phrases such as "the kings stand in opposition" describe the position, as in
ordinary chess language; which side "has" the opposition plays no part in
the methods, so no extra sentence is needed. The only changes are the shared
entry in KRK quarter and knight approach, which use the word without
defining it, and moving the half-board rank/file-play sentence into a
separate note.

The glossary marks such entries as chess terms with their source (CN7, G7).
Other chess terms in the methods to check against standard usage: king
distance (Chebyshev distance), stalemate, and "guard" for a square next to
our king.

## CN6b — Undefined words the round-two reviewers named

Include in the glossary work: "available square" (KQK half ZB5, KQK quarter
ZB4/L3/M1, knight M1), "free corner" (knight C3), "bordering edge" (KRK half
phase zero, KRK quarter C1/B1), "inward" (KRK half FR6/FF6). Also KQK quarter's
two phrasings of one test, "a guarded square or a square not attacked by
Black" and "unattacked or guarded by our king". And the plan-of-play words
"half-board cage" and "quarter-board cage", which become "half cage" and
"quarter cage". See [the coverage review](round-two-wording-coverage.md), O8.

## CN7 — Glossary and document gate

A new governing file, `docs/glossary.md`, holds every defined term once. Each
entry has the term, its definition with `{piece}` for rook/queen, and the
methods that define it. Each method document keeps its own "The words"
section. The glossary is the master copy, not a replacement, so the method
packets handed to isolated reviewers stay self-contained as the
frozen-artifact procedure requires.

A gate, run from `tools/doc_gates.py`, checks:

- G1: every bold-defined term in a method's "The words" has exactly one
  glossary entry;
- G2: the method's definition text equals the glossary text after
  substituting the piece and normalising line breaks;
- G3: an entry's method list is exactly the set of methods that define it;
- G4: no two entries share a name, ignoring case and plural;
- G5: no bare "cage" or "cages" in any method document, if D2 is adopted;
- G6: a method uses a glossary term only if it defines it. Today this would
  catch "one-line cage" in KRK half and "corner cage" in KQK quarter;
- G7: an entry marked as a chess term names its source, and its text says
  how it relates to the standard meaning. This is a reviewed field, not an
  automatic semantic check.

Negative controls go in `tests/test_doc_gates.py`: a changed definition, an
undeclared second meaning, a bare "cage", and an undefined glossary term.

## CN8 — Verification plan

This is a wording-only change; no move, priority or continuation changes.

- Rule titles that change carry into the controllers' label strings, for
  example "B1 Cage now", "FR1 Tighten cage", "C1 Build a cage", "FR3 Build
  the final cage" and "ZB3 Complete the corner cage". Export all five graphs
  before and after, and require `tools/checks/graph_relabel_check.py` to
  find every position, move, reply and successor identical, with only the
  declared title changes.
- Update the checkers that quote current method text:
  `explicit_continuations_check.py` (TEXT tables),
  `kqk_final_cage_table_check.py` (table captions),
  `kqk_quarter_document_model.py`, `krk_quarter_instruction_model.py` and
  `exit_state_check.py`. Pinned historical checkers and
  `decisions/evidence/` keep the old names.
- Run the document gates with the new glossary gate, the Python and Rust
  tests, the continuation checker, the choice-count checker and the exit-state
  check.
- [`cage_naming_check.py`](cage_naming_check.py), in this folder, rebuilds
  E1–E5 from the documents by enumerating all 223,944 placements with the
  kings not adjacent. It exits 0 on `55bb4d3`.

## Requests to Codex

1. Check CN1 for completeness. Name any further term with two meanings, or
   any concept with two names, in the five methods on `55bb4d3`, including
   terms defined inside rules rather than in "The words".
2. Assess the proposed names (half cage, quarter cage, one-rank and one-file
   cage, target cage, Black's starting corner, king approach square, rook
   shrink targets). Give a better name wherever one reads unnaturally to a
   chess player.
3. Assess CN3 (no bare "cage") against the per-method alias, including the
   effect on player burden.
4. Check CN7 against the isolated-input and frozen-artifact procedure in
   `publication-readiness.md`, and say whether G1–G6 are sufficient.
5. Rerun `cage_naming_check.py` and confirm or refute E1–E5.
6. Do not implement. Daniel decides D1–D4 and adoption.
