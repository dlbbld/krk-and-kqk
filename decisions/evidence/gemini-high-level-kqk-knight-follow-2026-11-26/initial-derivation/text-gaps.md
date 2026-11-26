# Text Gaps and Instruction Audit (Incremental Draft)

This document records findings under Task 4 as the implementation and companion audit proceed.

## 1. Needed Help
*(Incremental audit in progress: checking whether any passage in "Definitions", "How to follow the instructions", and "Playing instructions" required disambiguation from "Explanations", "Details and examples", or `companion/`.)*

- **Preliminary review of rule text:**
  - The definitions of *Square guarded by our king*, *Square attacked by Black's king*, *Free corner*, *Knight distance*, *Quarter cage*, *Valid quarter cage*, *Queen cage lock squares*, *Support mating square*, *Mating square*, *Target cage*, and *King-free edge line* are self-contained and mathematical in the authoritative text.
  - Phase entry conditions, `proceed to phase X` (rechecking phase entry conditions forward), and `continue with X.Y` (resuming at rule `X.Y` without rechecking phase entry conditions) are explicitly specified under *How to follow the instructions*.
  - Exhaustive enumeration and boundary checks will confirm whether any reachable state exposes a rule or continuation ambiguity.

## 2. Contradictions
*(Incremental audit in progress: comparing authoritative instructions against explanations, worked examples, and companion captions/PGNs/SVGs.)*

## 3. Open Gaps
*(Incremental audit in progress: will record any instruction-gap results, one-move rule (`*`) violations, or continuation/exit-state mismatches discovered during full state-space exploration and companion checks.)*

## 4. Undefined or Inconsistent Terms
*(Incremental audit in progress: tracking terminology differences between `method.md` and `companion/companion.md`, e.g., shorthand "valid cage" / "cage" in companion vs. "valid quarter cage" / "quarter cage" in method.md.)*
