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

Phase results state the target position only. Keep the bare playing instructions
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
than repeating it in C1 and K2.

The valid-cage definition, revised on 2026-10-10, is a cage with cage size
greater than two. Cage size counts interior squares, including Black's square;
the queen's rank and file are walls and do not count. This replaces the
four-picture exception list. Do not mention checkmate in this definition.
The former K2 selected the smallest valid smaller cage, retaining tied minima.
On 2026-10-12, Daniel replaced that area comparison with the adjacency-based
preparation described below.

Once phase five is entered, M1 requires only a mate in one. No condition on
the cage after the mating move applies. Z1 in phase zero is the explicit startup
mating task.
The other phases follow their own instructions; do not add a general early-mate
override. A player may depart from the method to mate earlier, but those choices
are not part of the method or its measurements.

KQK move order, adopted on 2026-10-09: state explicitly that we play White's
king and queen and White has the move. Start with phase zero, then follow
the phases through mate in phase five. Use "Result" instead of "Goal" in
the KQK instructions. Each rule states which phase or rule to use next,
after Black's reply; proceeding never permits two consecutive White moves.
Check completed results before selecting another rule. A final cage reached
in an earlier phase advances directly to phase four, or phase five if our
king is already on the target band. Record completion before Black replies;
check the next phase's entry condition after Black replies, with White to
move, as clarified on 2026-10-10. Phase two's entry condition is "there is no
final cage and our queen is not at knight distance"; phase three's is "there
is no final cage". Do not repeat the valid-cage invariant in these entry
conditions. Do not require knight distance when entering phase three after
Black's reply: K1 has already completed phase two.

Attach post-move continuations to their move instruction with a hyphen and
"Then", as adopted on 2026-10-10. Use
"- Then after any Black move, proceed to phase [number]"
for phase advances and "- Then after any Black move, continue with [label]"
for restarts. The continuation applies only after that rule's move is played;
it is not an independent instruction. Keep any post-move branching, such as
F3's final-cage check, inside that attached continuation. In K2 and F3,
check for the final cage immediately after White's move, then wait for
Black's reply before advancing to phase four or restarting the phase.
Put the final-cage condition before "after any Black move" in the wording;
the player must not need to know that the final cage survives Black's reply.

Keep "How to perform the instructions" short, with the start/phase-entry
paragraph, explicit rule order and freedom of choice, and the one-pass note.
On 2026-10-10, Daniel accepted review10's correction: use the current phase's
rules in order and play any move allowed by the first rule that supplies one.
At that revision, K2 said "any move" creating the smallest cage size to include
tied minima; the 2026-10-12 adoption replaces that selection.
Put concrete continuations in the rules. K2's final-cage exit is explicit in
its continuation.

Daniel declined review10's proposed merger of phases two and three on
2026-10-10. Keep phase two as short preparation and phase three as the repeated
final-cage task. K1 and F3 share the same queen-move test, but their
continuations differ. Explain this shared move in phase three.
Reusing the label K1 for F3 is under consideration, not an adopted renaming.

On 2026-10-10, Daniel rejected the proposed K2 continuation that returns to
phase two and rechecks its entry condition: phase continuations should show
forward progress, and restarting the same phase at its entry is unnatural to
read. Investigate instead a phase two that makes one queen move to the smallest
reachable valid cage, then proceeds to phase three. Daniel explicitly chose
one shrink, not repeated shrinking. This is research, not an adopted change;
check the newly reachable phase-three positions and king-obstruction cases.

Daniel subsequently identified comparing cage areas as cumbersome for his
blitz play. On 2026-10-10 he requested research into C1 building a valid cage
whose queen rank or file is adjacent to Black's rank or file, followed directly
by the final-cage phase, deleting knight preparation and its two rules.
Prioritize visible geometry over requiring the smallest cage. The
[adjacent-wall investigation](review/kqk-adjacent-cage.md) measures this proposal
and its necessary F1 condition; it remains development research, not an adopted
change to the current playing instructions.

Daniel requested implementation of the adjacent-wall proposal on 2026-10-10,
then interrupted that work because he dislikes the explicit two-and-three
placement condition in F1. Check his revised idea of retaining phase two with
K1 alone before adopting a changed method. The
[K1-only investigation](review/kqk-adjacent-k1.md) finds one-move preparation
always available away from corners in the reachable variant, but 3,472
non-final corner positions have no valid K1 move. Keep the implementation
draft on hold while the corner treatment is resolved.

Daniel then proposed a new K1 creating the final cage when Black is in a
corner, followed by K2 using the former knight-distance move. The
[corner-preparation investigation](review/kqk-adjacent-corner-prep.md)
finds that 1,032 reachable corner positions cannot finish in one queen move.
A two-move corner task has complete local availability evidence, but its
full-method measurement was stopped at Daniel's explicit request on
2026-10-10. Do not continue checking until he resumes that work. Retain the
unverified checker as a draft and distinguish it from completed evidence.
The branch was renamed to `further-grinding` at Daniel's request.

On 2026-10-11, Daniel proposed leaving C1 open and using three preparation
rules: K1 creates the final cage if possible; K2 creates a valid cage with
a queen wall adjacent to Black, without crossing Black's rank or file;
K3 reaches knight distance without crossing either line. His K2 continuation
records knight distance immediately after White's move, then advances to
phase three after Black replies, or restarts K1 otherwise. The
[three-rule investigation](review/kqk-three-rule-preparation.md) verifies
the timing repair but finds a repetition even with the crossing restriction:
Ka1/Qc6 against Kg8 permits Qf3 Kh7 Qc6 Kg8. Keep the proposal unadopted;
82,008 starts lose the universal mating guarantee. This new investigation
does not resume the previously stopped two-move corner task.

On 2026-10-12, Daniel revised the preparation order: retain the current
open C1, then try K1 (the existing knight-distance move), K2 (establish
wall adjacency if neither wall is adjacent, without a minimum-area search),
and K3 (create the final cage). K2 continues directly at K1 after Black's
reply. He notes that K2 cannot itself reach knight distance, since K1 would
already have supplied that move; check this consequence of rule priority.
The investigation measured every permitted choice, the corner-finishing
guarantee and whether K2 can repeat before the adoption below. It did not
resume the stopped two-move corner task.

The [12 October investigation](review/kqk-knight-adjacent-finish.md) confirms
the new order: all 144,508 starts mate, overall maximum remains 32 White
moves, and the mean longest-line cost is 0.063 moves. No selected K2 move
reaches knight distance; K3 creates the final cage uniquely in all 2,848
states where it is selected. K2 can still repeat after Black removes the
new adjacency, so phase two takes at most three moves. Daniel adopted this
order on 2026-10-12 and requested implementation and publication. Its K2 is
an adjacency move, without a strict area-decrease test;
128 permitted choices preserve the area, while none enlarges it in the
checked reachable graph.

Current preparation instructions: use K1, then K2, then K3. C1 still permits
any valid cage. K2's non-final continuation retries K1 directly after Black's
reply, even if the queen is then at knight distance; it never rechecks phase
entry. A K1 move completes preparation before Black replies. Any final cage
created by K1 or K2 exits immediately after Black's reply, and K3 explicitly
advances to phase four. Keep the current F1–F4, T1–T3 and M1 unchanged.
Replace old minimum-area examples and the two-move preparation bound with
the measured three-move bound.

Publish this adoption as development work on `further-grinding`. The generic
request to publish does not revise the publication gate: independent AI
reviews and human practice for this exact version remain pending, so no
formal release, tag, archival deposit or readiness announcement is authorised
by that request alone.

Daniel also requests a later human-facing improvement to cage validity:
avoid asking players to think about tiny invalid cages everywhere on the
board. Investigate a corner-specific explanation of the size-one/size-two
exclusion, with visible pictures for Black in a corner or its neighbouring
edge square. Keep this as a development task until the exact wording and
scope are checked.

Phase-two rules are K1–K3. Keep their labels consistent in instructions,
examples and code. The adjacency-based K2 and final-cage K3 were adopted on
2026-10-12; avoid reintroducing the former L-shape association.

Phase three uses F1–F4 for the final cage; phase four uses T1–T3 for the
target band. Keep these labels consistent in rules, continuations, examples
and the implementation. These naming changes do not change the permitted moves.

T2 reduces target band distance, corrected on 2026-10-10: distance to Black
in the 2026-10-09 wording was a slip of the pen. Define target band distance
after target band as the king distance from our king to its nearest square.
T1 still takes priority when our king can reach the target band immediately.
T3 keeps target band distance unchanged. Use the same defined term in both
rules. Ordinary chess legality is assumed; omit "legal" when describing
king destinations in the playing instructions. Remove redundant
opening fallback phrases from K2, F4, T2 and T3: rule order supplies the priority.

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

Current KQK decision, 2026-10-09: F1 is "Corner finish". If Black is in a
corner, move the queen one square straight towards the nearest board edge.
This establishes the final cage: the queen's offsets from Black's corner are
two and three, so the nearer edge is unique. The guarantee applies to reachable
phase-three positions, not arbitrary corner positions. F3 can also establish the final
cage when Black is outside the corner; retain every permitted Follow choice,
including a non-final move when a final-cage move is also available. This
replaces the earlier priority for every available final-cage move. F2 is
"Invert": if the queen is on an edge and Black is already at knight
distance, move orthogonally inward to knight distance. This move is always
possible and unique under those conditions; do not ask the player to check
its availability. F3 "Follow" reaches another queen square at knight distance
without crossing Black's rank or file. Follow can enlarge the cage; do not
describe it as a shrinking rule.
F4 "King march", adopted on 2026-10-10, permits any king step outside the
cage, staying off its walls. No distance comparison to Black is required.
This supersedes the 2026-10-09 reduce-or-maintain king-distance rule, which
had already removed Manhattan distance from the KQK playing vocabulary.
The exhaustive comparison preserves the 23-move phase-three and 32-move
overall bounds, with up to six extra moves for individual starts. Daniel
chose the freedom to concentrate on the queen moves. F3 retains every
permitted Follow choice; diagonal preference remains an optimization idea.
F1 has no rank/file-crossing condition: such a final-cage move cannot cross
either line in reachable phase three, so that check is redundant there.

On 2026-10-12, Daniel began refining the KRK quarter-board instructions to
the same presentation standard as KQK. Group cage-related definitions under
"Cages" in "The words", and make "Once the cage is one line" a subsection
of "The words". This first structural edit does not change the playing rules.
Keep individual terms such as king distance and connection directly under
"The words"; do not create a subsection for a single term.

Quarter-board phase-zero and connection refinement, adopted on 2026-10-12:
call the startup section "Phase zero"; Q1–Q3 each give the position followed
by the mating task, and Q3 otherwise advances to phase one. Move the startup
introduction to Explanations. Split the former C2 into C2 building the
smallest guarded cage (then phase three) and C3 connecting on a guarded
square (then phase two). Rename the former preparation C3 to C4. Its first
move continues with C1 after Black replies: the
[complete check](review/krk-quarter-phase-zero-connection.md) confirms that
skipping C1 permits stalemate. After C3, phase two's B1 supplies the remaining
opposition check. All permitted controller moves and mating bounds are
preserved by this refinement.

Quarter-board instruction-reading guidance, refined on 2026-10-12: align
the short start, phase-entry, first-applicable-rule and one-pass wording with
KQK. Until every quarter-board rule has an explicit continuation, retain
one short default: after Black's reply, restart the current phase unless its
goal is reached, then advance. Complete specified manoeuvres as directed.

Quarter-board simplification adopted on 2026-10-12 after review12: C2
allows any guarded cage, removing the minimum-area comparison. Retain
R1's strictly-smaller comparison. Define the complete three-White-move
mating task once in phase zero; Q1–Q3 call it, while C1 and B1 refer
directly to Q1. Once a task starts, complete it through mate without
returning to another rule or phase. Permit every forced sequence within
the original allowance; the implementation must remember the remaining
White moves, never resetting the allowance after Black replies. Label
C1/B1 "Corner opposition" and give each ordinary phase a Result.
Phase Information belongs in the explanations; distinguish ordinary
connection/building bounds from C1/B1's separate mating task.

Quarter-board cage definition and continuations, refined on 2026-10-12:
a cage requires our rook to be guarded by our king, always. Do not use
KQK's alternative "not attacked or guarded" for this KRK method. This
absorbs the guarding requirement in C2, B2, B3 and R1; their shorter
wording permits no unguarded resulting cage. B2/B3 proceed to phase three,
and B4 restarts B1. R1 checks for a rank or file cage immediately after
White shrinks; if present, enter phase four after Black replies, otherwise
restart R1. R2 keeps its required rook follow-up before its continuation.
FR1/FR2 restart FR1 and FF1/FF2 restart FF1 while the final cage is absent.
Once the phase Result is reached, advance rather than playing another
restart move. MR2/MF2 wait for Black's reply and then play MR1/MF1.

Quarter-board phase-three rule split, adopted on 2026-10-12: keep R1 Shrink,
then R2 Restore the cage, R3 Reach a shrink target, R4 Move aside and
R5 Approach a shrink target. Define the two shrink targets once: the squares
next to the rook towards Black, one on its rank and one on its file. R3
continues directly with R2 after Black replies, even though the cage was
lost by placing our king on its wall. R2 has exactly one restoring rook move
in every reachable case; no previous cage size needs to be remembered.
Daniel explicitly approved giving R2 the same rank/file-cage phase-four
exit as R1. R4 and R5 restart R1. The split preserves every permitted move
and the 33-White-move maximum; retain the
[verification](review/krk-quarter-five-reduction-rules.md).

Quarter-board phase entries, shortened on 2026-10-12: use "Enter if:"
as in KQK. Phase one: our king and rook are not connected. Phase two:
there is no cage. Phase three: there is no one-line cage. Phase four:
there is no final cage. Phase five: there is the final cage. Earlier
phases and direct continuations supply the other prerequisites; do not
repeat them or add "use these rules" phrases. Keep move bounds and
explanatory guidance in the explanations.

On 2026-10-12, Daniel clarified his intended quarter-board R1: shrink
without crossing Black's rank or file, choosing the smallest cage available
under that restriction. He uses blitz play as a reference for judging rule
simplicity; comparing areas after crossing a line is too cumbersome for that
purpose. The [research](review/krk-quarter-noncrossing-shrink.md) preserves
mate from all 175,168 starts, with maximum 36 instead of 33. No position
offers both crossing and non-crossing shrinks; crossing is the sole rook
shrink in 480 positions. Optional crossing shortcuts also preserve mate and
the 36-move bound. This request was to measure the proposal; adoption and
wording remain pending. These checks do not establish observed blitz usability.

Daniel then requested measurement of R1 always choosing the smallest guarded
cage, with crossing permitted. The [comparison](review/krk-quarter-smallest-shrink.md)
preserves mate from all starts and the 33-move maximum; the mean longest line
falls from 24.262 to 24.074. This too is research, not an adopted change.

Daniel subsequently adopted the non-crossing R1 on 2026-10-12: choose the
smallest cage obtainable without crossing Black's rank or file. Do not
offer crossing as an optional tip; its measured benefit does not justify
the extra instruction. The cage-size definition stays. In the explanations,
describe the unique shrink axis and moving as far as possible while keeping
the cage. Update the quarter-board maximum to 36 and phase-three bound to 30;
keep the other rules and R2 restoration unchanged. Retain the
[adoption verification](review/krk-quarter-noncrossing-adoption.md).

The proposed KQK F2-to-F3 shortcut was checked on 2026-10-12 and not adopted.
Black can reach a corner after inversion: Ka1/Qe1 against Kg2 permits
Qe3 Kh1, requiring F1. In the adopted KQK graph, 512 of 11,032 F2 reply
edges reach a corner. Keep F2's continuation at F1.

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
