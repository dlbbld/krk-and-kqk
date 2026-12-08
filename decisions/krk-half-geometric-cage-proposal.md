# KRK half-board: geometric cage and explicit local B1 safety

**Current status:** geometric cage and local B1 safety adopted in `1f13a15`;
entry convention and explicit king steps also adopted. The tightening-word
definition remains pending. The original proposal investigation follows.

2026-10-18. **Proposal under discussion**, following Daniel's latest assessment
of the diagnostic reviews. This record checks his final formulation before
editing the adopted playing text. No method document or production controller
was changed. Scope: KRK half-board.

Repository base: `61c8a53a3c7d520a6eaa2b0949fcd57b666ef8d0`, runtime source
identity `85c2b8f9c8206ca2`. This is a local rule/geometry check, not a fresh
measurement of the complete method's mating lengths.

## Daniel's final proposal, distinguished from interim alternatives

- Remove the turn-dependent capture condition from the cage definition.
  Rank and file cages are geometric on either turn, including when Black
  can capture the rook.
- State safety inside B1: consider rook moves to squares Black's king does
  not attack, or attacked squares guarded by our king. Among those moves,
  retain each available axis's minimum-depth cage, freely choosing either
  axis when both can be made.
- Retain the natural verb "tighten" in FR1/FR2 and FF1/FF2. Define tightening
  as making a cage smaller, using the existing depth definition of smaller.
  The interim suggestions to replace the verbs in each rule are not the
  final proposal.
- Check a phase's entry condition when the phase is addressed, including
  startup. A reference to a named rule, in the same or another phase,
  resumes at that rule without rechecking its phase entry condition.

The point of local B1 safety is to avoid making the player recall a global
capture condition every time the text mentions a cage. No new safety filter
or continuation is proposed beyond those explicitly described by Daniel.

## Requested examples

With White Kb3/Ra3 against Kb5, White to move, **Ra4 is B1**. It makes a rank
cage of depth four; Black attacks a4, and Kb3 guards it. The current literal
selector supplies exactly Ra4 and then proceeds to phase two after Black's
reply. The proposal retains this choice.

With White Ka1/Ra4 against Kb5, Black to move, the proposed definition gives
a geometric rank cage of depth four. Black can legally play Kxa4, after
which only the kings remain and the position has insufficient mating
material. The rook's absence also removes the rook-cage geometry. Thus a
geometric cage does not itself assert rook safety; the playing rules carry
their own safety conditions.

## Exhaustive B1 comparison and tightening check

The committed checker derives all legal White-to-move KRK placements with
python-chess 1.11.2 and inspects the proposed B1 candidates independently.
It applies local safety **before** finding each axis's minimum, then compares
the resulting set with the frozen Gemini selector's literal `legal_capture`
B1. The comparison is of the B1 rule on every uncaged legal board, including
positions where phase zero might take priority at startup; it is not a claim
that B1 is selected at startup on all of them.

| Check | Result |
| --- | ---: |
| Legal White-to-move boards | 175,168 |
| Uncaged boards checked for B1 | 87,360 |
| Uncaged boards where B1 supplies a move | 82,452 |
| B1 move choices | 103,712 |
| Attacked-and-guarded B1 move choices retained | 2,856 |
| B1 candidate-set differences | 0 |
| Geometric rank-tightening rook moves | 62,720 |
| Geometric file-tightening rook moves | 62,720 |
| Guarded rank-tightening destinations | 0 |
| Guarded file-tightening destinations | 0 |

The tightening check includes every legal rook move that reduces an existing
same-axis cage's geometric depth, before filtering out Black-attacked
destinations. It is broader than just the selected FR1/FF1 moves.

The reason no tightening destination is guarded is geometric. Orient rank
play with Black above the rook. If the rook is on rank r, our king is at
most on r−1. A smaller rank cage requires the rook's new rank to be at least
r+1. The rank gap from our king is therefore at least two, beyond a king's
guard. Reflections cover downward play, and exchanging the axes covers file
play. This relies on an existing cage and same-axis tightening; it does not
exclude guarded cage creation by B1 or optional switching to the other axis.

FR1/FF1 should retain their explicit unattacked-destination requirement.
There is no need to introduce a guarded-destination alternative there.

## Fit with the current controller and wording points to preserve

The production `cage` helper already uses purely geometric separation, with
no turn argument. B1 separately filters using `rook_safe` before minimizing
each axis; FR1/FF1 require an unattacked destination. The proposal therefore
matches the current controller's decomposition. No behavior change is needed
to make these rules explicit in the text. The optional switch rules already
state their own capture-safety condition.

In the rewritten B1, "only rank", "only file" and "both" must refer to
**what the eligible rook moves can create**, not cages already present: phase
one starts without a cage. Use an introduction such as "Among these moves"
to keep the safety qualification attached to every branch and its minimum.
Keep all ties and the existing continuation to phase two. B1 chooses the
cage to build; phase two still chooses playing direction after Black replies.

A compact draft of the entry convention is:

> Check a phase's entry condition when starting the method or when told to
> proceed to that phase. When an instruction names a rule, continue at that
> rule, in the same or another phase, without rechecking the phase's entry
> condition.

This governs phase entry only; it does not cancel conditions within individual
rules or restart a prescribed multi-move task. Together with the existing
startup and phase-skipping paragraph, it explains control flow without adding
an entry check after every Black reply.

An earlier diagnostic point remains outside this latest proposal: the king
movement definition should identify the rook's rank in rank play and its file
in file play, so the unused cage is not read as a second boundary. The
joint wording assessment (`krk-half-wording-review-2026-10-18.md`, removed on 2026-12-04) retains that
candidate and the reviewer feedback.

## Entry convention adopted on 2026-10-18

Daniel explicitly accepted the entry convention quoted above. It is now in
the KRK half-board document's "How to perform the instructions" section.
This adoption covers phase entry versus direct named-rule continuation only.
The geometric cage, local B1 safety and tightening wording remain proposals;
the king-boundary clarification is also still under discussion.

The production controller and runtime source identity `85c2b8f9c8206ca2`
are unchanged. No new measurement is claimed, and the original independent
review inputs and results remain frozen. A fresh instruction-only review
would need a newly identified input packet containing the revised text.

## King-step relocation request and missing case, 2026-10-18

Daniel requested removing "Moving our king towards a square" from the
glossary and stating the movement in FR5/FF5. He proposed a step along the
rank beside the rook when our king is on that rank, otherwise a diagonal
step reducing both differences, and asked whether the outside-cage condition
could be omitted.

The boundary condition is redundant for steps towards this target. Orient
rank play with Black above the rook on rank r. Our king's rank k is at most
r−1, and the target rank is r−1. A step towards the target either keeps k
unchanged or increases it by one without exceeding r−1. Thus the king never
reaches or crosses rank r. Reflection and transposition cover the other
orientations and file play. This concerns the active cage only.

The two-case movement proposal misses an already-shared target file. The
existing legal FR5 example Kd3/Ra6 against Kc7 has target d5 and requires
Kd4; a diagonal step cannot reduce a zero file difference. The reflected
FF5 example Kc4/Rf1 against Kg3 has target e4 and requires Kd4. Both examples
are already in the method's explanation. A read-only check with python-chess
and the unchanged frozen Gemini selector (`330e202`, legal-capture reading,
phase-three rank/file state) confirmed legal boards and precisely those
FR5/FF5 moves. No graph measurement or changed controller was involved.

Codex proposed retaining all three movement cases explicitly in FR5/FF5:
shared target rank, shared target file, otherwise diagonal reduction of both
differences. Agreement to add the missing case to Daniel's proposal is
pending under the repository's method-correction policy. The playing text
and production controller remain unchanged by this follow-up.

## Explicit king steps adopted and checked, 2026-10-18

Daniel accepted all three cases explicitly, with rank then file in FR5 and
file then rank in FF5. He reports that king movement is the hardest part
of the method for a human to play and wants the instructions at the point
of use. Commit `94d00ebbabf7ee74f9c85790c7cfbdb17d184132` removes the glossary
movement paragraph, writes the three cases in FR5/FF5 and omits the redundant
outside-cage restriction. Target definitions and continuations are unchanged.
This acceptance resolves the pending king-step question in the preceding
section; it does not adopt the cage, B1 or tightening proposals.

The controller already matches the accepted steps. Its runtime source
identity remains `85c2b8f9c8206ca2`; no production source changed. All runtime
files, the instructions and the test were compared with the retained commit
at recording time and matched after CRLF-to-LF normalization.

The new exhaustive test in `tests/half_instructions.rs` enumerates legal
placements with each existing cage axis selected, checks every selected
FR5/FF5 action against the explicit cases and checks that the target is a
knight's move from Black and the move remains strictly on our king's side
of the active rook line. All three branches occur on both axes. Each axis
has 3,024 parallel steps, 1,260 perpendicular steps and 8,820 diagonal steps:
13,104 positions per axis, 26,208 in total. The test passes with the other
four KRK instruction tests in Ubuntu through WSL. No native Windows Rust
execution is claimed. The test's SHA-256 after LF normalization is
`1ae299c5f44f1fa25c51a674c06f66a756f7627f6fd302d4ed40b3cdc220dd96`.

The six instruction-litmus tests and documentation dependency/link gate
also pass. The [check receipt](evidence/krk-half-explicit-king-steps/results.json)
records the scope and counts. This is a local instruction/controller check,
not a new full-game bound or human-usability measurement. Original independent
review packets and measurements remain frozen.

Reproduce the Rust checks from the committed source using Ubuntu/WSL:

```text
CARGO_TARGET_DIR=target/wsl-tests cargo test --release --test half_instructions -- --nocapture
```

## Geometric cage and local B1 safety applied, 2026-10-18

Daniel confirmed that his earlier instruction already included the B1
condition: the rook can make a cage by moving to a non-attacked or guarded
square. Codex had incorrectly treated that condition as still needing
authorization. Commit `1f13a156cc8fdf1f37bd9e82de4d1a5e952a6840` applies it
explicitly in B1 and removes the White-to-move/Black-to-move paragraph from
the glossary. Rank/file cage definitions are now geometric on both turns.
The safety filter precedes each axis's minimum; either available type and
all ties remain allowed. B1 still proceeds to phase two after Black replies.
This resolves those parts of the original proposal; it does not adopt the
remaining tightening definition or alter KRK quarter-board.

The controller already uses a geometric cage helper and applies `rook_safe`
before minimizing the two axes independently. No production source changed;
runtime identity remains `85c2b8f9c8206ca2`.

The unchanged checker from `51eaf9b` was rerun against the frozen literal
selector from `330e202`. Both artifacts were compared with those retained
commits at recording time. The complete result matched the retained result
JSON: zero B1 candidate differences on 87,360 uncaged legal boards,
103,712 B1 choices including 2,856 attacked-and-guarded choices, and no
guarded same-axis tightening destinations. The guarded Ra4 example remains
included. The rerun output's raw UTF-8 LF SHA-256 is
`bcb00c76a93d3d752718c8015c551824ddb078df1fd84bdd349edaadb26104b2`.
No new full-game bound is claimed. The documentation gate, all six
instruction-litmus tests and `git diff --check` pass. Frozen independent
inputs and measurements remain unchanged.

## B1's three cases written out, 2026-10-18

Daniel pointed back to his precise rank/file case distinction and the fact
that both cages can coexist. B1 now states his three cases explicitly among
the safety-eligible moves: only rank cages available, only file cages
available, or both types available. In the last case, choose either axis's
own minimum; do not compare the two minima to select a global minimum.
No candidate, tie or continuation changed.

The explanation distinguishes move availability from existing cage geometry.
Two cages can coexist in a position. However, B1 starts without either cage,
and one rook move changes only one coordinate, so its available rank and
file builds are different moves. The condition for a cage on the unchanged
axis is unchanged by that rook move. Black's subsequent reply can leave
both cages present, and phase two chooses from the resulting cages. Codex's
initial suggestion that one B1 move could itself create both was corrected
during this check, before editing the document.

The production controller is unchanged and still unions the independent
axis minima after filtering for safety. This is the same selection checked
exhaustively above, with a more explicit presentation. The documentation
gate, six instruction-litmus tests and whitespace check pass. No new full
measurement is claimed.

## Reproduction

The [results](evidence/krk-half-geometric-cage-proposal/results.json) and
[receipt](evidence/krk-half-geometric-cage-proposal/receipt.json) retain exact
identities. The literal independent source is frozen in `330e202`, raw
SHA-256 `95da72f8a3c725738c9e581d0db88df9f24eeb5b9cffb1c86dc7d8c99a94d263`.
The proposal candidate generator and checks are committed in `51eaf9b`.
Both snapshots were reconstructed and checked against the measured files at
recording time. No experimental patch or changed production build is involved.

```text
python -B tools/checks/krk_half_geometric_cage_check.py --source decisions/evidence/instruction-litmus/2026-10-18-gemini-agy-krk-half/stage-one/krk_half.py --output target/krk-half-geometric-cage-check.json
```
