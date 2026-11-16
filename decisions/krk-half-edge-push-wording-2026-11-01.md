# Proposed KRK half-board core wording and king-step recovery — 2026-11-01

**Development proposal only; not adopted.** The released method, production
controller and existing optional axis-switch version remain unchanged. This
continues the [edge-push experiment](krk-half-edge-push-2026-11-01.md), following
the 0.6.0 checkpoint on `codex/krk-half-magic`. No work from the separate
KQK half-board branch is included.

## Proposed instruction candidate

The [complete core draft](drafts/krk-half-edge-push-core.md) contains the existing
definitions, reading convention, phase one and phase-two direction selection,
followed by explicit rank and file instructions. It excludes the optional
axis-switch extension. The proposed additions are:

- Keep tightening, attacked tightening square, rook evasion and opposition check
  first, in their existing order, as 2.R1–2.R4 / 2.F1–2.F4.
- Insert **2.R5 / 2.F5 Edge-push check**, with priority over king approach and
  waiting. It applies only when the active cage has depth greater than one.
  In rank play the kings are two ranks apart and the rook's rank is between
  them; our king is on c with Black on a/b, or on f with Black on g/h. In file
  play exchange rank and file: our king is on rank 3 with Black on 1/2, or on
  rank 6 with Black on 7/8; their files are two apart with the rook between.
- Step 1 checks along the rook's file in rank play, or its rank in file play.
  After Black replies, a retreat across the checking line resumes 2.R1 / 2.F1
  in the same direction. Otherwise enter step 2 directly, without another
  phase-entry test, direction selection or ordinary rule scan.
- Step 2 keeps our king fixed and moves the rook along its checking line to
  the far edge measured from Black's transverse line. If already there, move
  one square inward. After Black replies, step 3 moves the rook along that
  same line onto Black's file/rank: mate. Each step has its own uniqueness
  marker. This is a remembered routine within phase two.
- Renumber the existing king approach and wait to 2.R6–2.R7 / 2.F6–2.F7,
  preserving their moves and restarts.

**Method correction proposed!!!!!!** The depth restriction, mandatory priority
and remembered refusal continuation remain proposals requiring Daniel's explicit
agreement before adoption under [AGENTS.md](../AGENTS.md). Checking a proposal
does not authorize these additions to the adopted method or controller.

The concrete boundary example is **Kc6/Rh7 against Ka8**. Existing play permits
**Kb6 Kb8 Rh8#** in two White moves. An unrestricted new check instead gives
**Rh8+ Ka7 Rg8 Ka6 Ra8#**, taking three. Keeping depth-one play avoids that
regression. The refusal example **Kf1/Ra2 against Kg3: Ra3+ Kh2 Rb3 Kh1 Rh3#**
also shows why an ordinary cage restart cannot replace the remembered finish:
after ...Kh2 both kings are on the same side of the rook's rank. In the other
supplied pattern, **Kc3/Rh4 against Ka5: Rh5+ Ka4 Rg5 Ka3 Ra5#**.

The existing complete measurements remain distinct: current core maximum 47,
unrestricted priority 38, refined priority 37, freely optional check 48.
The refined core improves 136,848 starting bounds, leaves 38,320 equal and
worsens none. Applying the refinement together with axis switching is a separate
experiment: its maximum stays 31, but 232 starting bounds increase by one.
Neither the core non-increase nor this draft changes the existing extension.

## Verification of the wording

The draft and [new checker](../tools/checks/krk_half_edge_push_wording.py) were
committed **before execution** in
`09cd16477e312b00af4dc8633deada9806758723`. The draft's SHA-256 after LF
normalization is `0c901b2d5dc81ba8091ff1ce61eae888a9f563ed910172863c8f50104d3d15c3`.
The checker's LF SHA-256 is
`9ebae058395248042a795fe65e206bfd721032eba10969f80ca90858bb8fcb7b`.
Preserve this commit and the earlier experimental source/checker commits.

The checker implements the draft's phase-two moves directly in Python board
coordinates, including the existing first four rules, all direction choices,
the depth condition, the checking branch and both refusal steps. It compares
complete move/rule sets and actual child memory with the retained experimental
graph. It does not use a mating solver, add a safety filter or introduce a
recovery fallback. Its negative controls cover the supplied check, depth-one
exclusion, rook-evasion priority and opposition-check priority.

All **155,376 phase-two graph states** and **635,352 nonterminal reply
transitions** agree. These states comprise 154,376 ordinary states, 920 pending
check replies and 80 pending mates. The old experimental graph labels remain:
its `2.R5/2.F5 King approach` means draft rule 6; its wait means draft rule 7;
`EX.*Check`, `EX.*Wait` and `EX.*Mate` mean draft rule 5 steps 1, 2 and 3.
Phase one is copied unchanged and is outside the new selector audit.

The graph includes all 175,168 legal starts. Its full chess replay, complete
reply sets, all-successor values and both-turn history audit are established
by the earlier retained experiment, not claimed as a fresh full replay here.
This run verified the graph's exact raw SHA-256
`9653592ea3100e145a19ef49cbe8d1d0ae7c6410fbd8892647a01c68f9fd0b46`,
reconstructed the experiment from base
`e17384b026dc40841afead8103995a4635c69dd0` and the committed refinement
generator, checked all 22 source files and checked the binary hash and actual
reported runtime source identity **`8a6b430200e3cfdc`**. That identity is a
runtime digest, not a Git commit. The prior collection's 95 retained evidence
files were also checked against its raw hashes and compressed-file contents.
The adopted half-board source and instruction document still match that base.

This is a **code-aware development audit**, not an independent instruction-first
derivation. It verifies a concrete reading of the draft; it does not establish
that an unassisted reader will choose that reading. Practical usability has
not been tested.

## Isolated recovery experiment

At every reached core state offering king approach, choose its direction and
replace that one prescribed move with **any other legal king step**. Include
every legal Black reply. After that, allow no further error and resume the
same held direction at rule 1. Do not restart the method, change direction,
restore the cage specially or search for a mating move.

| Count | Result |
| --- | ---: |
| Graph-state/direction entries offering king approach | 50,304 |
| Non-prescribed legal king-step choices | 263,448 |
| Wrong-step/Black-reply pairs | 964,208 |
| Reply pairs retaining the active cage | 875,280 |
| Distinct resulting board/direction pairs with a cage | 58,416 |
| Reply pairs without the active cage | 88,928 |

Counts retain distinct graph memory; they are not counts of unique physical
boards or probabilities of making or recovering from a mistake.

Every cage-retaining result has a finite mating suffix under every permitted
continuation. The maximum suffix after the error and reply is **37 White
moves**. Taking the longest compliant prefix from **any legal start**, adding
the wrong king move and the worst suffix, the maximum total is **40 White
moves**. The largest increase relative to the original graph node's remaining
bound is nine; if that node still offers both initial directions, its original
bound includes both choices. These are separate maxima, not additive terms.

The [40-move witness](evidence/krk-half-edge-push-wording-2026-11-01/worst-single-error.pgn)
has four compliant White moves, then wrong **5.Ka1** instead of the prescribed
approach from **Kb1/Ra2 against Kc3**. Black plays **...Kb4** and the same-axis
continuation takes 35 more White moves. Ordinary chess replay of the entire
witness passes; no same-turn board repeats, and its final half-move clock is
79. The witness is one complete history, not a history audit of every error.

The cage-loss example is **Ka1/Rb1 against Kc4**, in file play. The prescribed
move is **Ka2**. Wrong **Kb2 Kd5** leaves our king on the rook's file, so there
is no active file cage and the ordinary selected-direction rules supply no
move. This is a departure from the method, not a failure under permitted play
or a proof that the chess position cannot be won. No repair has been adopted
or tested here.

**Limits:** no all-prefix threefold-repetition audit has been run after the
errors. A finite mating suffix can revisit a board from its prefix. Therefore
the 40-move result is a move-budget and suffix-termination result, **not yet a
history-aware recovery guarantee**. From a zero starting half-move clock its
count alone is below the fifty-move threshold, but it does not promise ten
further mistakes, tolerance of repeated errors or recovery after losing the
cage. Nonzero starting clocks consume that budget; no clock is reset. Errors
at other rules and the optional axis-switch version are outside this experiment.

The [results](evidence/krk-half-edge-push-wording-2026-11-01/results.json) retain
the exact scope, checker/candidate hashes, source identity, counts and witnesses.
The [collection receipt](evidence/krk-half-edge-push-wording-2026-11-01/collection.json)
records byte-identical copies of the original outputs and observed exit zero.
Execution used Linux/WSL; no new native Windows executable validation is claimed.

Reproduce after recreating the retained interior experiment if needed:

```sh
python3 -u tools/checks/krk_half_edge_push_wording.py \
  --output target/krk-half-edge-wording-recovery-fresh
```

Use a fresh output directory. Run from a commit containing the exact frozen
draft/checker and unchanged dependency files; the checker verifies their Git
contents. Its graph and producer inputs are pinned to the earlier experiment.

## Decisions and independent review still pending

1. Daniel must explicitly agree to any adoption of the proposed priority,
   depth restriction and complete check/refusal/continuation wording. The draft
   proposes one new numbered rule per direction, with three remembered steps;
   no separate recovery instruction is proposed. Record any agreed changes
   before changing adopted instructions or the production controller.
2. Keep the core candidate separate from the existing optional extension.
   Extending this improvement to axis switching would require its own decision
   and wording, with the 232 individual regressions disclosed.
3. Plan a **fresh instruction-first review of this exact revised candidate**.
   Freeze its text and hashes at the cited commit (or a newly identified revision
   if wording changes). Supply only the complete core definitions and playing
   instructions to fresh, isolated reviewer workspaces. Do not supply this
   record, measurements, source, checkers, previous reviews or repository history.
   No review has been launched by this task.
4. Obtain at least two other independent AI reviewers under
   [publication readiness](../publication-readiness.md). Retain exact prompts,
   allowed inputs/tools and access records. Require restatement, independently
   derived choices and complete games, and an explicit player-obligation audit.
   Challenge both directions/reflections, already-at-the-far-edge waits,
   true conditions supplying no move, terminal wording and remembered step
   continuations without supplying intended answers. Require reports of gaps
   and continuation mismatches rather than inferred repairs.
5. Freeze initial findings, derivations and games before any code comparison.
   Then compare complete permitted choices, replies and memory, and run full
   verification of the exact revised candidate. Resolve findings and repeat
   instruction-first review where the candidate changes. Earlier reviews cover
   the 47-move text, not this change. Diagnostic review is not final clearance.
6. Keep the post-error repetition question separate from ordinary candidate
   verification. Investigating a cage-loss restart, a different king step or
   repeated-error policy would be another labelled experiment, never an implicit
   fallback in this candidate.

After review and Daniel's adoption decision, update the adopted core documents,
controller, document model, continuations, uniqueness markers, examples and
affected summaries together, and verify the exact committed implementation.
Preserve 0.6.0 as the reproducible released baseline rather than adding a seventh
maintained method. This work does not certify publication readiness.
