# Review: explicit exits and the half-board stalemate replacement

Reviewed commit: **92f54fe75fb5ed69f64147d1c5a66f1a4ef3ca66**.
Runtime source identity: **0fa00e1aa6006342**.
Reviewer: Codex. Date: 2026-10-15.

This reviews the committed implementation and instruction changes, particularly
`0c41f5b` and their recorded measurements. No runtime or playing instruction is
changed by this review. The unfinished queen quarter-board proposal is outside
the verdict. This follows up H1 and H4 in `review.md`; it does not close that
review's H2 or H3. These are development findings, not learner-readiness evidence.

## Verdict

No blocking defect found in the committed explicit exits. The revised
continuations agree with the complete graphs of all four implemented methods.
The relevant conditional exits also pass independent position-based checks,
rather than merely allowing the union of their possible next-rule labels.

The proposed queen-destination prohibition alone does **not** replace the KQK
half-board global stalemate exclusion: king approaches also need a concrete
restriction. The two restrictions below preserve the entire current half-board
move set and its continuations. This is a checked replacement proposal, not an
adopted change to the instructions or controller.

## E1: the explicit exits pass, including the F1 question

- KRK quarter-board B4: 320 continuing edges reach a cage and leave cage
  preparation; 3,080 continue preparation. Both branches agree with geometry.
- KRK quarter-board FR2 and FF2: each has eight continuing edges completing
  the final arrangement and 400 that do not. Their explicit exit conditions
  choose the right branch.
- KRK quarter-board FR1 and FF1: each has 224 continuing edges; **none**
  completes the final arrangement, either immediately after White's move or
  after Black's reply. These rules do not need the additional conditional exit
  that FR2/FF2 need. The final arrangement includes the king's target square,
  not just the rook's target square.
- KQK cage-knight C2: 256 continuing edges reach a valid cage; 3,632 do not.
  Its new continuation distinguishes them correctly.
- KQK cage-knight **F1 already explicitly proceeds to phase four**. All 416
  continuing F1 edges produce the required confinement; the subsequent target
  band or mating phase agrees with the written instructions.
- KQK half-board B2: 256 continuing edges reach a cage and 3,656 do not.
  The independent document model agrees with the revised continuation.

Thus the earlier H1 divergence is resolved. The generic phase-Result check is
unnecessary for these exits. The actual locally specified R3--R2 sequence in
the rook quarter-board instructions remains; removing the obsolete general
two-move reminder does not remove that explicit sequence.

The repository continuation checker passes 2,559,304 KRK quarter-board,
1,097,328 KRK half-board, 1,764,080 KQK cage-knight and 1,084,544 KQK half-board
continuing edges. Its negative comparison catches the old wording's 336, zero,
256 and 256 gaps respectively.

## E2: queen destinations alone leave 376 stalemating king choices

Without the global filter, exclude queen destinations at knight distance from
a cornered Black king. That still leaves 188 FR5 and 188 FF5 king choices that
stalemate. Example: White Ka1/Qc7, Black Ka8, rank play. **Kb2 stalemates**,
although the queen has not moved onto a forbidden square on this turn.

For the **current KQK half-board method**, the following local replacements
together reproduce every permitted choice and continuation:

1. In B1, FR1 and FF1, exclude queen destinations at knight distance from a
   cornered Black king **before** choosing the smallest cage.
2. In FR5 and FF5, skip the king approach when Black is in a corner and the
   queen is already at knight distance from it. Continue to the existing
   FR6/FF6 waiting rule; retain the earlier rules' priority.

Across all **194,492 states** and **144,508 legal starts**, this replacement
has zero move/rule differences, zero continuation differences and zero gaps
relative to the committed filtered implementation. Consequently its graph and
per-start bounds remain identical: every permitted continuation mates, maximum
47 White moves. This is exact move-set equivalence, not a newly patched Rust
build. B2/B3, checking and waiting need no additional exclusion in this method.

The scope matters: this is not a claim that every chess stalemate requires a
cornered king, or that the same restriction suffices for quarter-board R3.

## E3: Daniel's edge example is correct; quarter-board adoption is deferred

White **Ke5/Qd6**, Black **Ke8**, White to move:
`4k3/8/3Q4/4K3/8/8/8/8 w - - 0 1`.
**Ke6 is legal and stalemates**. Black need not be in a corner for that move
to stalemate. The half-board rank instructions instead prescribe **FR1 Qc7**;
Ke6 is not their king approach. No conclusion about the unfinished queen
quarter-board instructions follows from the half-board equivalence check.

The broader edge restriction was already measured before Daniel redirected
work to completing this review. It is retained here as an experimental annex,
without extending this review to the queen quarter-board proposal or adopting
a new half-board rule:

- Keep the corner restriction for queen destinations, but skip half-board king
  approaches whenever Black is on any edge and the queen is knight-distant.
- An independent document-model exploration gives 144,508/144,508 mating starts,
  193,732 states, no gaps, no stalemating choices, no queen captures, maximum
  **48** White moves. This is an experimental model, not production runtime.
- This broader rule also excludes 2,296 currently safe FR5 choices and 2,296
  safe FF5 choices. For example White Ka1/Qc7, Black Ke8: **Kb2 is safe** and
  Black has Kf8. It is therefore a different method, rather than the identical
  move-set replacement established in E2. Whether its wording is preferable
  remains Daniel's decision; no adoption is requested in this review.

## V1: validation limitation, not a current method defect

`tools/checks/explicit_continuations_check.py` represents a conditional exit as
the union of both possible destination-rule sets. It verifies allowed next-rule
labels, but does not independently establish that the written **condition**
chooses the right branch. The current review fills that gap with geometric
predicates. Inverting those predicates is detected on all 3,400 B4, 408 FR2,
408 FF2 and 3,888 C2 continuing edges. A future maintenance improvement would
bring condition-aware checks into the standing checker; the current instruction
changes pass those stronger checks already.

## Reproduction and limits

The runtime sources were compared with reviewed commit `92f54fe`, normalizing
CRLF to LF, and the existing Linux executables' build identities were verified.
Execution used Ubuntu/WSL binaries and Windows Python. Runtime sources are
unchanged by the reviewed update; no new native Windows execution or fresh
Rust test run is claimed. All **60 Python tests** and the document dependency
gate passed during this review.

The independent half-board model is `kqk_half_document_check.py` retained in
this folder from the preceding review. The original model's geometric entry
interpretation is used for B2, with the revised explicit B2 continuation checked
separately against every current edge.

Checkers and retained outputs:

- `check_exits_and_corner_rule.py`, committed in `880a3f6` before measurement;
  normalized-LF SHA-256
  `d45165cb3fd4d77877f9e85d6760b60674f011769b286dbf489560a69b8f4d40`;
  output `exits-and-corner-results.json`.
- `check_edge_approach_review.py`, committed in `7f97bd4` before measurement;
  normalized-LF SHA-256
  `10fd9123e86546a36a122c203a9979b9f00f0153acf4f9a22dec3cc15d387939`;
  output `edge-approach-results.json`.
- `tools/checks/explicit_continuations_check.py` was also rerun against all four
  methods. Its results agree with the committed explicit-continuations record.

Run the first review checker before the second: it exports the source-verified
half-board graph under ignored `target/review-latest/`, which the second reads.
The result files retain full graph hashes and runtime identity where applicable.
No permanent document or tool depends on this exchange folder. Extract any
adopted rules or lasting evidence before closing the review round.
