# Assessment of the cage-naming proposal

Reviewed proposal commit: `1b3b2781b701c3efc72faa33f02928ac26249d7e`.
Reviewed method commit: `55bb4d399742de0bed5ff32257c0fbb024c3ca5e`.
Runtime source identity: `041c1462a97adcf7`.
Codex, 2026-10-25, at Daniel's request. All five method documents are
LF-normalized byte-identical between these commits. No method or controller
is changed by this assessment.

The proposal identifies the main naming collisions correctly, and E1–E5
reproduce. I support the common glossary and self-contained method documents.
I would revise CN5 before adoption: equal final-position sets do not establish
that its proposed definitions are available during corner preparation.

## CN5 — Important: preserve the preparation lookup before a one-line cage exists

**Method correction proposed!!!!!!** This finding concerns the proposed
rewrite; the adopted half-board instructions already provide the lookup.

CN5 would replace the half-board finishing section with the quarter-board
section. That section begins, "For a one-line cage, we define the following
terms", and chooses the cage lock square using that cage's orientation.
Half-board preparation needs both starting-corner destinations even when
there is no one-line cage.

Concrete legal example, already used by the half-board instructions:

```text
Initial: k2K4/2Q5/8/8/8/8/8/8 w - - 0 1
White Kd8/Qc7, Black Ka8.
1. Qc6+ (ZB2) Kb8
Now: 1k1K4/8/2Q5/8/8/8/8/8 w - - 2 2
```

The queen-to-a8 rectangle now has two interior files and two interior ranks.
It is not a one-line cage. Nevertheless, ZB3 must consider the starting
corner's two listed queen destinations, d7 and b5, to decide whether either
creates the final cage. Neither does here: Qd7 would include our king inside
the rectangle; Qb5+ would put Black on the queen's file. ZB4 therefore plays
Kd7, followed by ...Ka7 and ZB3 Qb5. Python-chess confirms this legal sequence.

The proposed table scope supplies no current one-line orientation for ZB3's
lookup at the intermediate position. Inferring a hypothetical destination
orientation would add an unstated lookup procedure. E2 checks final states,
so it cannot detect this missing instruction.

A possible revision, requiring Daniel's agreement, is to keep preparation
independent of that definition: "Use the two queen destinations listed for
Black's starting corner in the finishing tables." ZB1/ZB3 would then refer to
those listed destinations; the shared final-cage definition could remain
scoped to a one-line cage. Alternatively, retain the current preparation
definitions until a common formulation is agreed. Do not silently broaden
the cage-lock-square definition; Daniel previously rejected doing that in
knight approach.

**Decision requested before adopting CN5:** does Daniel agree to make that
two-row preparation lookup explicit in the proposal? No correction is
implemented here. This approval boundary follows [AGENTS.md](../../AGENTS.md): a check does
not authorize adding a playing instruction or a target-lookup procedure.

## CN1 / CN6 — Completeness and remaining distinctions

The main list is sound. Add or make explicit these points:

- **Cage lock square has a scope difference**, not just different wording:
  half-board preparation permits both remembered-corner rows before a
  one-line cage exists. This is the CN5 finding above.
- **Rook shrink targets should not be optional under CN0.** KRK quarter's
  definition always lists both neighbours towards Black. Queen quarter's
  definition includes a neighbour only when its interior dimension exceeds
  one. For a piece on c7 with corner a8, these are c8/b7 for the rook but
  only b7 for the queen. These are different predicates even though the
  rook's reduction phase uses them before reaching one line. Use the
  proposed explicit rook/queen names consistently, unless their definitions
  are separately agreed to be unified.
- **Moving our king towards a square** is a defined instruction in KQK
  half-board and the same three-case procedure in KRK half FR5/FF5. Include
  this in the glossary inventory if procedures count as terms, or explicitly
  place it outside the term gate's scope. It is not another distance metric.
- **Connected / rook guarded by our king** describe the same adjacency fact
  in this material. This is an additional wording relationship to record,
  not evidence that the connection phase is wrong. Decide whether CN0
  permits ordinary explanatory paraphrases of a canonical term; do not
  treat every grammatical paraphrase as a second technical definition.
- Include inline definitions such as half-board's **target corner**, and
  the rank/file branches of **final rook target / final king target**.
  Restricting the inventory to standalone bold paragraphs would miss them.

CN6a's decision to retain **opposition** is reasonable. Chess.com's own
[opposition entry](https://www.chess.com/terms/opposition-chess) uses the same
rank/file, one-intervening-square picture and distinguishes it from which
side has the opposition. Add the definition where the methods use the term
without defining it; retain Daniel's decision about the name.

For **guarded square**, distinguish the project subset "guarded by our king"
from defence by any friendly piece. For example, with Ka1/Ra3 against Kh8,
a6 is defended by the rook but is not next to our king. If treating the
phrase as standard chess vocabulary, prefer "square guarded by our king"
or "king-guarded square" for this specific predicate. The
[FIDE Laws, Article 3](https://handbook.fide.com/chapter/e012023) describe
attacks by the relevant piece; the king-only restriction is our method's
qualification. This is a wording recommendation, not an adopted restriction.

## CN2–CN6 — Assessment of the proposed names

| Proposed name | Assessment |
| --- | --- |
| Half cage / quarter cage | Usable and consistent with the method names. They describe construction, not literal area limits: Qa2 against Kh8 can leave a half cage six ranks deep; a b2-to-h8 quarter rectangle has 49 inclusive squares. A piece-neutral **box cage** is another option for D1, closer to Daniel's already chosen "queen box cage". Keep the existing decision until Daniel explicitly supersedes it. |
| Rank cage / file cage for half cages | Clear. Keep the shared definitions up to rook/queen. |
| One-rank cage / one-file cage | Good counterparts of one-line cage. Keep the explicit exclusion of the piece's boundary rank/file; a two-by-two block qualifies in both orientations. |
| Target cage for KRK | Understandable, but vague about its purpose. I prefer **rook mating position**: both pieces have reached their prescribed finishing squares. "Reach the rook mating position" reads naturally as the phase goal. This is a name suggestion for D3. |
| Black's starting corner | Clear and accurate for remembered startup state. |
| King approach square | Clear; unifying the two half-board names is useful. |
| Rook shrink targets / queen shrink targets | Clear enough, and the distinction is needed under CN0 because their definitions differ. |

The E3 result supports keeping the current rook and queen finishing predicates
distinct. It does not prove the broader claim "one shared definition is not
possible without changing play": disjoint sets for these two tested formulas
do not rule out every alternative formula. Say that direct substitution of
rook/queen in the present formulas fails. Renaming avoids needing such a proof.

E4 likewise compares "corner rectangle + Black inside off the queen lines +
our king outside" with the quarter-cage predicate. A corner rectangle alone
does not impose those occupancy conditions. Remove the geometric helper only
where the replacement retains all the conditions and its lookup remains defined.

## CN3 — Explicit names and player burden

The per-method alias would reintroduce the meaning-by-method that CN0 rejects.
I support explicit kind names in definitions, phase entry tests, comparisons
and rules where the distinction determines play. Longer text is the cost;
it is not a new player calculation. Use ordinary pronouns such as "it" when
the already named object is clear, rather than repeating the full term in
every clause. This preserves one technical name without an alias.

The player-burden benefit is a prediction, not evidence from learners. Keep
the formal distinction and then assess the resulting prose with the open-book
test. D2 remains Daniel's decision.

## CN7 — Good structure; G1–G6 need more than text equality

Keeping a master glossary while retaining complete definitions in each method
is compatible with `publication-readiness.md`. Review packets must still
contain the definitions and tables directly, from the frozen candidate.
Do not make reviewers follow a glossary link or supply the review, checker,
measurement or implementation alongside it. Existing review inputs remain
frozen; revised wording needs a new identified packet.

G1–G6 are useful consistency checks, but are not sufficient for the full
one-meaning claim or for instruction completeness:

1. **Definition inventory and scope:** explicitly identify defining spans,
   including inline and rule-level definitions. Bold text also marks
   emphasis and orientation headings; it is not a reliable definition schema.
   Store scope and branch structure, not just a normalized sentence. The CN5
   witness is a negative control for a scope lost during normalization.
2. **Table data:** equal "square specified in the table" definitions can
   accompany different coordinates. Validate the shared rows, orientation,
   corner selection and lookup rules across all three queen methods.
   Add a negative control that changes one support-mating coordinate.
3. **Undefined terms:** G6 can find an unintroduced occurrence of a registered
   term. It cannot discover an arbitrary new, unregistered phrase and prove
   it is a technical term. "Corner cage" must be explicitly inventoried or
   replaced; G6 does not acquire semantic understanding by scanning text.
4. **Dependencies:** require every definition used by another definition to
   be present in that method's exported instructions. Check the actual
   exporter output, not only the complete Markdown file. Scope guards and
   finishing tables must survive export too.

G7's sources and relation-to-standard fields should be glossary metadata,
separate from the canonical playing-definition text. The present instruction
exporter rejects external links. Do not introduce source links into "The words"
without an explicit decision about the allowed reviewer input. A source field
cannot itself certify that the definition agrees with its source.

## E1–E5 — Reproduced, with the stated geometric scope

Ran the retained `cage_naming_check.py` unchanged. It exits 0. The script
reads the tables and explicitly models the prose geometry; it does not parse
the natural-language definitions or validate their availability in a phase.

| Check | Reproduced result |
| --- | --- |
| Domain | 223,944 distinct-square placements with nonadjacent kings |
| E1 | 5,824 rank placements and 5,824 file placements in each formulation; zero differences |
| E2 | 1,344 final-cage placements in each tested formulation; zero differences |
| E3 | 16 KRK target positions; 1,344 queen-style lock positions with a rook; zero intersection |
| E4 | 87,808 matching occupancy-qualified corner rectangles; zero differences |
| E5 | Queen quarter and knight tables identical; half-board rows equal their union |

These are geometric placements, not counts of legal White-to-move starts:
the checker does not exclude positions where Black is already in check.
That broader domain is fine for the geometric equalities. It proves neither
complete move equivalence after a prose rewrite nor the CN5 lookup scope.
The raw output and identities are in `cage-naming-check-results.json` here.

## CN8 — Scale verification to the actual edits

Do not routinely rebuild all five complete game graphs for mechanical name
and title substitutions. For those edits, compare source after reversing
only the declared label substitutions, check glossary/definition/table text,
references and exported packets, and use the affected existing focused tests.
Retain pinned historical checkers and evidence unchanged.

Definition domains and preparation lookups are a different question. Resolve
the CN5 wording before declaring the whole package wording-only. Check those
specific cases and any affected candidates. A controller graph can remain
identical while the instructions acquire an undefined term, so even a full
graph comparison does not replace the instruction-scope check.

For D4, I recommend completing the naming/definition consistency work first
and treating the six-square reclassification as a separate adoption. Calling
a formerly forbidden block "not a cage" changes entry and branch predicates
and needs the separately planned check. It is not merely renaming a noun.

No proposal decision D1–D4, terminology change or method correction is
adopted by this assessment. No new full-play verification was run.
