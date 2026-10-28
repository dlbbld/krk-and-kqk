# Assessment of Grok's Knight Push findings — 2026-10-28

Reviewed controller commit: `3c01db4e9295c8ef0a435205588c15b580d65c07`.
Current runtime source identity: `019db31c7673860c`.
Grok's original candidate: `852249f4d8c554235ba9792696364fbcff8d6587`,
runtime source identity `1785c5ee1ee72bd7`.

Daniel requested an assessment of the findings and Claude Code's handling of
them. This is a code-aware follow-up, not another independent derivation.
The current instruction document is byte-identical after LF normalization
to Grok's candidate. No playing instruction is changed by this assessment.

## Disposition

- **C3 continuation: agree; addressed.** The written instruction names C1,
  so the phase-one entry condition must not be rechecked. `ContinueC1`
  executes the build rules directly, whereas `BuildCage` still implements
  initial entry and C2's cage-dependent continuation. The added test also
  distinguishes these states on a deliberately constructed board with an
  existing cage. That test board is not claimed to be a reached C3 reply.
- **FR1/FF1 timing: agree; addressed.** The text tests the final cage after
  Black's reply. `AfterOneLine(direction)` now defers that decision until
  the following White turn and retains the selected direction. The mirrored
  tests cover both final-cage and non-final-cage continuations. FR2/FF2
  correctly retain their separate test immediately after White's move.
- **Mate-phase direction memory: no correction needed.** The final cage
  supplies its lock, support and mating squares. Retaining the earlier
  direction is unnecessary for those choices; different state representations
  are not themselves an instruction discrepancy.
- **Waiting target off the board: real geometric boundary, not a reached
  failure of the waiting rules.** A queen on an edge can have no opposite
  diagonal board square. The target is only needed when FR4/FR5 or FF4/FF5
  is selected. The previous retained graph and geometric audit check its
  existence at those selected rules. Do not add the suggested blanket note
  that the target exists whenever phase-three rules are used: legal start
  Ka1/Qb1 against Kd2 enters file play and uses FF3, with no waiting target
  on the board before that inversion. If an explanatory note is wanted,
  scope the guarantee to reaching the waiting rules. Leaving the instructions
  unchanged is my recommendation; this does not add a player check.
- **FR3/FF3 (*) outside reached play: no correction needed.** The existing
  marker convention expressly limits the uniqueness assertion to positions
  reached by following the method. Artificially forcing a board into a
  held phase does not establish a counterexample to that assertion.
- **Same corner without a cage: no correction needed.** Phase three's entry
  requires a cage, and the reached continuations retain one. A board forced
  into phase three without that prerequisite is outside the instruction's
  domain. No extra cage-existence check should be added to each rule merely
  to accommodate such an artificial entry.

The two implementation alignments are appropriate fixes to match approved
text. They do not require adopting a new playing rule. I agree with leaving
the three boundary-wording points unchanged. Grok's predictions about cage
recognition and C1's burden are useful subjects for human practice, not
observed usability results.

## Verification and limits

I inspected the actual two-commit change, the current controller, the written
continuations, the updated checker assertion and the added tests. On Ubuntu
through WSL, using `target/wsl-tests`, all 26 Knight Push instruction tests
and both CLI tests pass. Native Windows execution is not claimed.

The reported 144,508 starts, maximum 30 and mean 12.989869072992498 agree
with the earlier retained audit. The mean is the equally weighted average
of each start's longest permitted continuation, not a random-play average.
The reported increase to 216,992 remembered states is consistent with storing
the two continuations separately. I have not repeated the full-domain run or
the 33-check suite for this focused follow-up; their latest results are
Claude Code's reported validation, not a new measurement by me.

The staged isolation and freezing procedure described in the Grok summary
fits the required instruction-first approach. Its raw output and access
records are on the other machine, outside this checkout. I have not audited
those files or their checksums and cannot independently certify isolation,
artifact retention or the raw comparison counts from the summary alone.
This qualification does not prevent checking the concrete code findings.
