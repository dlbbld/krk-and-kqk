# Project DNA

Standing direction from Daniel, recorded on 2026-10-07.

## Purpose

Develop basic KRK and KQK mating techniques that a person can understand, remember
and execute from the written instructions. The intended result is suitable for
teaching and eventual inclusion in introductory chess books. Daniel's work and
contribution should be clearly attributable in a lasting, citable document.

The playing instructions define the methods. Code implements and measures them;
it must not silently supply judgment or safeguards absent from the instructions.
Mathematical correctness, faithful implementation and human usability are
separate claims, each needing its own evidence.

## Publication is premature

**Current status: NOT READY FOR FURTHER PUBLICATION.**

The repository and release 0.2.0 already exist publicly. Preserve that history.
This decision governs further releases and publication of the methods as ready
for readers to learn, including papers, preprints, archival deposits and public
teaching announcements. Ordinary development and review can continue.

Do not assume that publication will attract contributors who will correct the
instructions. Readers may learn the method once and memorize it. The project
must take responsibility for clarity and correctness before asking them to do so.
Later corrections remain possible and must be made honestly, but are not a
substitute for preparation.

Before publication, the exact candidate must pass the evidence gate in
[publication readiness](review/publication-readiness.md):

1. At least two other independent AIs must understand the instructions as intended.
2. Each must independently derive and play the technique from those instructions,
   documenting ambiguities and failures rather than repairing them silently.
3. Each must assess human playability; actual human practice must also be recorded,
   with AI predictions clearly distinguished from human observations.
4. Further simplification must be investigated and the remaining issues resolved
   or explicitly justified. The manuscript and attribution package must be ready.

Passing software checks alone does not pass this gate. Historical reviews are
valuable evidence, but do not automatically satisfy this new review requirement.
Use [RELEASING.md](RELEASING.md) to check the gate whenever publication is proposed.

## Simplicity is part of the method

Aim for instructions that can be read, understood and then remembered. Minimize
the number of checks, exceptions, phase decisions and facts a player must retain.
A shorter mating line is useful, especially because a long line leaves little
reserve for mistakes, but an extra rule also has a cost in concentration.

Phase goals state the target position only. Keep the bare playing instructions
together in one uninterrupted section, so readers can see what to memorize.
Put explanations in a separate section, repeating the corresponding phase titles
in order. Put phase information, such as move bounds and which piece moves, there
too. Keep examples in their own section, also arranged in phase order.

For worked games, explain the decisions phase by phase: why a phase is entered,
which rule supplies each move, and exactly when its goal is reached and the next
phase begins. Present the complete game after that explanation.

Minimize vocabulary as well as rules. Integrate the knight-move geometry into
"queen knight distance" rather than defining another term. Assume ordinary chess
knowledge, such as a guarded square. Explain the queen's rectangle first, then
call it a cage when Black's king is inside and our king is outside.
The cage definition also requires that the queen is not attacked by the black
king or guarded by our king. State this condition in the definition, rather
than repeating it in C1 and L2.

The valid-cage definition, adopted on 2026-10-09, uses four corner pictures
instead of counting unattacked squares. A cage is invalid
when the queen is at knight distance from a board corner and Black is either
in that corner or on a neighbouring edge square diagonally adjacent to the
queen. For a8: Ka8/Qb6, Ka8/Qc7, Ka7/Qb6 and Kb8/Qc7. Apply rotations and
reflections at the other corners. Do not mention checkmate in this definition.

Once phase five is entered, M1 requires only a mate in one. No condition on
the cage after the mating move applies. Q1 is the explicit startup mating task.
The other phases follow their own instructions; do not add a general early-mate
override. A player may depart from the method to mate earlier, but those choices
are not part of the method or its measurements.

Plan an illustrated complete game through all five phases as the reader's first
introduction, before the formal instructions. It should anchor the method in a
concrete example. Track this work and further readability checks in the
[development task list](TASKS.md).

For every proposed simplification:

- Look for geometry that makes a move forced. If exactly one queen move meets a
  rule, state that directly within its proven scope instead of asking the player
  to search among candidates.
- Check whether a condition is redundant, or can be replaced by an easier visible
  condition. Verify edge cases, stalemate, capture and remembered method state.
- Separate a statement about a particular phase or an existing cage from a claim
  about every legal position. Do not generalize a corner observation unchecked.
- Compare the worst-case line, ordinary effort, memory burden and margin for
  mistakes. Do not optimize move count at the expense of an unexamined rule.
- Reconcile the final prose, examples and implementation, including every move
  allowed by a rule and every legal reply by the defending king.

Current decision: the KRK rank/file cage switch remains optional. The proposed
selective mandatory switch is an experiment, not an adopted instruction. Any
change to this decision needs an explicit method decision from Daniel.

Retained research idea: [KQK corner finishing within two queen moves](review/kqk-corner-final-cage-research.md).
Its specified plans were checked computationally, but are not adopted instructions.
For now, C1 still requires a valid cage.

Use "valid cage" and "queen knight distance" as separate concepts in the current
KQK instructions; drop "L cage" and "L-distance". Every move in phases two and
three must keep the cage valid. Put phase facts, such as a move bound and which
piece moves, under Information in the explanations rather than in the instructions.

Current KQK decision, 2026-10-09: H1 is "Corner finish". If Black is in a
corner, move the queen one square straight towards the nearest board edge.
This establishes the final cage: the queen's offsets from Black's corner are
two and three, so the nearer edge is unique. The guarantee applies to reachable
phase-three positions, not arbitrary corner positions. H3 can also establish the final
cage when Black is outside the corner; retain every permitted Follow choice,
including a non-final move when a final-cage move is also available. This
replaces the earlier priority for every available final-cage move. H2 is
"Invert": if the queen is on an edge and Black is already at knight
distance, move orthogonally inward to knight distance. This move is always
possible and unique under those conditions; do not ask the player to check
its availability. H3 "Follow" reaches another queen square at knight distance
without crossing Black's rank or file. Follow can enlarge the cage; do not
describe it as a shrinking rule. H4 combines the king
steps: reduce king distance if possible, otherwise keep it unchanged. This
2026-10-09 decision removes Manhattan distance from the KQK playing vocabulary.
H1 has no rank/file-crossing condition: such a final-cage move cannot cross
either line in reachable phase three, so that check is redundant there.

## Authorship and the eventual paper

Preserve Daniel's authorship and the development history. The aim is a stable
paper explaining the methods, their reasoning, their limits and the verification
evidence, with a clear author name and a permanent citation.

Research and cite relevant earlier teaching methods. State precisely what Daniel
developed or refined; do not claim worldwide originality without supporting
research. Disclose significant AI assistance and distinguish the author's
contribution, implementation assistance and independent review.

Keep dated drafts, source history, review reports, counterexamples and the final
artifact identities. An eventual public archive provides a dated, attributable
record; a DOI or timestamp alone does not establish who first invented an idea.

The [authorship and publication plan](docs/authorship-and-publication.md) records
the initial arXiv/Zenodo research. Do not upload or submit the paper merely to
obtain a date before the publication gate is satisfied.
