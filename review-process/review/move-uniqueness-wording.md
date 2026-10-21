# Move uniqueness in the five method documents

Reviewed commit: `fd5c6fb` on `kqk-half-and-quarter`.
Runtime source identity: `cb118d80c3a47924`, recomputed from the checkout.
Codex, 2026-10-21. Editorial analysis requested by Daniel; no method or
controller changes and no new computational measurement.

## U1 — Separate choosing the move from counting the solutions

Recommend stating the conditions and action in the playing rule, and placing
the fact that exactly one move satisfies them in the corresponding explanation.
The uniqueness fact remains useful: it can reassure the reader and help diagnose
a misread position. It need not become another fact to establish before moving.
This recommendation is not a new adopted presentation policy.

The scan covered the vocabulary, playing rules and explanatory material of:

- `docs/methods/krk-quarter-board-method.md`;
- `docs/methods/krk-half-board-method.md`;
- `docs/methods/kqk-cage-knight-method.md`;
- `docs/methods/kqk-half-board-method.md`;
- `docs/methods/kqk-quarter-board-method.md`.

Explicit uniqueness language was searched alongside singular destinations,
nearest/farthest choices and forced-mate wording, then read in context. Most
current material already separates selection from explanatory cardinality.

## U2 — KRK quarter-board R3 is the remaining explicit White-move case

At line 159 the compulsory second step says:

> After Black's reply, play the only rook move to a guarded square that
> re-establishes the cage.

Recommended instruction:

> After Black's reply, move the rook to a guarded square that re-establishes
> the cage.

Keep its place inside the two-move manoeuvre and the existing continuation.
The compulsory second step, rather than uniqueness, is what the player must
remember. There is no need to make this manoeuvre an exception to the proposed
editorial separation.

The phase-three explanation already states that the restoring rook move is
unique and makes a smaller cage (lines 313–319). No second note is necessary.
The historical adoption record `decisions/krk-quarter-r3-maneuver.md` documents
the guarded restoration and uniqueness checks at its own retained source
identity. This analysis does not present those measurements as a new run of
the current checkout.

## U3 — R4 is already clean; a local explanatory fact could help

R4 already directs a king step that keeps the rook guarded and stays at king
distance one from the same shrink target, without asserting uniqueness.
The phase-three explanation later states that each White turn in phases three
to five offers exactly one move except R5's two choices (lines 326–327).
That existing statement includes R4.

If a more local explanation is wanted, recommend adding immediately beside the
R4 explanation:

> Whenever R4 is reached, exactly one king step meets these conditions.

Keep "whenever R4 is reached": earlier rule failures and the method's reached
positions are part of the scope. Do not generalize the fact to arbitrary
positions satisfying an isolated fragment of R4. The retained record
`decisions/krk-quarter-r5-adoption.md` describes the historical whole-graph
one-move/two-move verification. No new uniqueness proof is claimed here.

## U4 — The other methods largely provide the desired examples already

KQK cage-knight K3 simply instructs creating the final cage; its explanation
states that exactly one queen move does so whenever K3 is reached (lines
215–216). F2 instructs the inward knight-distance move; its unique destination
is stated in the explanation (line 232). Preserve that structure. F1's nearest
edge is a move-selection criterion, not an added uniqueness claim.

Neither half-board method nor KQK quarter-board has an analogous explicit
claim that a White playing rule has exactly one move. Existing facts about
forced Black replies occur in explanations or examples. They describe the
defender's reply tree rather than a requirement to select a unique White move.

KRK quarter-board FR4/FF4's "the square nearest" is an implicit singular
description of an optimization, covered by the general freedom among tied
candidates. It is not the same issue as explicitly asserting uniqueness and
does not need to be changed for this review.

## U5 — Do not remove operational meanings of "only" or "one"

Retain the half-board B1/S1/S2 distinction between only rank cages, only file
cages and both: it selects the branch. Retain the restricted domain of the
half-board king target/approach square. Retain the cardinalities defining a
one-line cage or the two-square final confinement. A named target's "the
square" identifies a defined location and is not an assertion worth moving to
a note. A "forced mate" requires success against every defence and does not
mean there is only one mating line.

Do not infer uniqueness from an instruction to minimize or maximize something;
the documents' general candidate-choice convention still applies. Removing
"only" must preserve every destination condition, rule priority, remembered
step and continuation.

Related but outside uniqueness, KRK half-board FF2's parenthetical "never
increases distance to mate" is also additional information inside a bare
rule. TASKS already records its undefined metric and missing verification;
do not simply promote it to a certified explanatory fact.

## Disposition

No playing documents, production sources, historical evidence or frozen
independent-review packets changed. The pending recommendations are stated in
full in TASKS so the correspondence can be removed without losing open work.
Adoption remains Daniel's decision.
