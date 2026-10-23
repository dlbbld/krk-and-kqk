# Claude wording review: adopted corrections and verification

Daniel accepted the review's findings on 2026-10-23 and asked Codex to check
and implement them if it agreed. All D1–D3 and W1–W15 findings were confirmed.

Reviewer snapshot: `b0d05ec36f2d7fdc37f7118188d7a4249afe273c`, reviewing
`6d888838ac2ec691c4abac2478c80a1c005458f8`, runtime `834c26417cb870e3`.
Adopted instruction/controller/test commit:
`3a12430c9b64befb7f8108cb9a81bca04e4aa7e8`.
Retained-module formatting commit: `87b02016196fb914e3595c85521df315d5ebb3d5`.
Final paired-comparison/history checker commit:
`95c426f0900938e79ce0fffcd58ea18740601211`.
All adopted/verification commits have runtime source identity `8acdea0178497b33`.
The exact measured source and checkers were committed before recording results.

## D1 — Correct the rook quarter-board controller's remembered continuation

From Kf7/Ra1 against Kh6, the written line permits:

1. Rf1 {C4} Kh7 2. Rf6 {C3} Kh8 3. Rg6 {B2} Kh7
4. Rf6 {MF2} Kh8 5. Rh6# {MF1}.

After 2...Kh8, our king is inside the f6–h8 block, so there is no cage.
C3's instruction therefore leads to phase two and B2 Rg6. The former
controller instead treated that board as the position after MF2's waiting
move and played Rh6# immediately. That mating move is authorized only
with the waiting continuation, not from C3. The error occurs in eight
reflected positions, one at each corner and on each axis.

`krk::quarter::Play` now remembers whether MR2/MF2 has played its waiting
move. Only that memory enables the mate from the non-cage post-wait board.
An ordinary scan no longer infers the continuation from geometry alone.
The public stateless scan likewise supplies B2 there; callers needing the
post-wait mate must retain `Play`. The regression test follows both visits
to the same board through the complete five-move witness, in all eight
symmetries. Existing mating tasks and the pending rook step of R3 remain.

This fixes the controller against the approved instructions; it changes
no written playing rule. The corrected graph has 180056 states rather than
180048, separating the eight histories previously merged incorrectly.

## D2 — Authorize the queen half-board B1 mates explicitly

Kc1/Qc3 against Ka2 permits Qb2# under B1: the guarded queen creates a
minimum-depth file cage, and the corner-knight exclusion does not apply.
The former after-Black continuation did not authorize this ending.

B1 now ends: "Then if this move produces mate, we are finished. Otherwise,
after any Black move, proceed to phase two." Phase one's result is "a cage,
or checkmate". All existing B1 candidates remain. There is no mating-move
filter and no global permission to end other rules prematurely.
The full controller audit finds 336 mating B1 choices; Claude's model
counted 376 because it preserves additional continuation contexts.

## D3 — Say how a named-rule continuation scans forward

All five common sections now say:

> When an instruction names a rule, continue at that rule, in the same or
> another phase, without rechecking the phase's entry condition. From there,
> check the rules in order and use the first one that supplies a candidate.

The shared phase-entry paragraph remains. No named-rule priority, phase-entry
check or candidate set changes; the added sentence explicitly covers the
frequent case where the named rule itself supplies no move.

## Editorial findings

| Finding | Adopted clarification |
| --- | --- |
| W1 | Remove "again" from rook FR2/FF2. |
| W2 | Say "move it to any such square" in rook B2 and the two aligned queen B2 instructions, preserving their existing continuations. |
| W3 | Name e4 as the nearer shrink target in the R4 example; d3 is the other target. |
| W4 | Specify rank play for Ka1/Qc7 against Ke8 and the adjacent rank-tightening example. |
| W5 | Write Qh3+ in the half-board B2 example. |
| W6 | Replace undefined "forbidden corner pattern" shorthand with the explicit knight-distance exclusion. |
| W7 | Use "farthest" for queen half-board FR2/FF2/FR7/FF7 destinations. Remove the already tracked redundant queen-boundary sentence from the king-step definition. |
| W8 | Define guarded square, rank cage and file cage in queen quarter-board. |
| W9 | Say "a nearest queen shrink target" and refer to that selected target in R3. Tied targets remain available. |
| W10 | Remove the unused interior-size definition. |
| W11 | Keep L3's continuation in its paragraph, avoiding a nested Markdown bullet. |
| W12 | Use "play any mate in one" in all three queen Z1 rules. |
| W13 | Use the same empty-edge-line definition as the other methods. |
| W14 | Give knight approach the same three definitions as W8. |
| W15 | Write Qh3+ in the knight approach C2 example. |

Completed vocabulary/approach-definition tasks were removed from TASKS.md;
the separately deferred phase-zero alignment remains open.

## Checks and their limits

The retained [rule model](../tools/checks/krk_quarter_instruction_model.py)
and [chess mechanics](../tools/checks/krk_instruction_chess.py) extract
Claude's functions from the reviewer snapshot without changing their
geometry or playing rules. Packaging/imports and the surrounding checker
are new versions, not byte-identical copies of the original files. Their
exact source and hashes are retained in Git and the comparison receipt.
The original review is retained as evidence, not as a live dependency on
the disposable correspondence folder.

The [paired checker](../tools/checks/krk_quarter_continuation_check.py)
matches every legal root and every reachable move/reply using each side's
own memory. All 180056 controller states are covered by 290824 paired
states and 3434968 transition checks, with zero differences. It normalizes
only startup labels Q1/Q2/Q3 versus the controller's Quick label, on the
1824 phase-zero roots. No later labels or move differences are normalized.

An independent python-chess replay verifies the complete corrected rook
quarter-board graph, its move sets, legal replies and every longest-line
value: all 175168 roots mate, maximum 36 White moves, sum 4371656.
The history checker ignores method memory when identifying a board and
checks both turns. It finds no third visit on one line. Among board groups
with at least three graph occurrences, the longest actual chain is two;
groups with fewer occurrences cannot produce three visits in the DAG.
Its 250 toy-graph controls also pass. The 36-move maximum stays below the
fifty-move boundary. Twofold occurrences are permitted, not reported as failures.

The other five complete graph payloads (including the optional rook
half-board variant) are byte-identical to the retained baseline in
[the direction-selection verification](half-board-selection-subsection.md),
excluding source/method headers. The only changed production logic is D1.

Further validation passed:

- Full continuation checks on all five methods: 8721320 nonterminal edges,
  no current gaps, text errors, ending errors or manoeuvre errors; negative
  controls detected the intentionally defective cases.
- Terminal-choice audit on all three queen controllers: no mates outside
  explicit mating instructions. Half-board B1's 336 mates are now authorized.
- All uniqueness markers, on six complete graphs: unchanged counts
  20/16/5/14/7 for rook half, rook quarter, knight, queen half, queen quarter.
- Both finishing tables: 144508 legal placements, the same 896 final cages,
  no definition or finishing-square differences.
- All 103 Rust tests passed natively on Windows; all 59 Python tests passed.
  Smart App Control remained enabled. Formatting, document links, exchange
  dependency gates and all five instruction-only review exports passed.

Claude disclosed prior project-code exposure. This follow-up is code-aware
regression validation, not another blinded review or evidence of human
usability. The publication gate remains unchanged.

## Retained evidence and reproduction

The [evidence directory](evidence/claude-wording-review-followup/) contains
the original reviewer findings, paired comparison and history, continuation
results, queen terminal choices, move counts, graph fingerprints, table
checks and a [manifest](evidence/claude-wording-review-followup/manifest.json)
recording raw hashes, byte forms, source commits and
verification commands. Local Git attributes preserve the mixed LF/CRLF
receipt bytes; LF-normalized checker hashes remain distinct from raw hashes.
The manifest's raw UTF-8 LF SHA-256 is
`4caadbdbdac4e88cdcffab6423c5f7df27513aea38e4fdde992caeeb7bac526e`.

For the paired/history check and table check, use the exact checker/source
commit `95c426f0900938e79ce0fffcd58ea18740601211`. The terminal, graph and
move-count receipts were run at `87b02016196fb914e3595c85521df315d5ebb3d5`;
the runtime sources and those checkers are identical at the later commit.
The continuation result also uses that earlier committed checker. Rebuild
the release binaries, check the recorded runtime identity, and run the
manifest's commands with new output paths. Do not relax older checker pins
or rewrite commits/results from preceding variants.
