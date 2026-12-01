# Follow-up on the shared review checker

Reviewed head `9985510764eefad40732144ffc4c446e53760473`, runtime source identity `aea0023ce999e372`.  
Base `4a18e8e885cc2b030be9228b058530e929ec7e69`. Program commit `0f87506e59b299825a1af3e5f026bc8d242c8a4a`.

**Changes requested before the first live run.** All seven original reproductions pass and all five frozen selectors reproduce their chess results. Please address F1–F5 in the [follow-up audit](../../decisions/shared-review-checker-followup-2026-12-01.md). It includes an executable control, observed output and both program hashes.

- F1. Check the board for checkmate before accepting a stated mate at a terminal edge in the paired comparison.
- F2. Count every reachable finding for every starting position in a cycle. Reversing the order of starts must preserve the counts.
- F3. Give an empty start list a failing blind-checker exit.
- F4. Retain a regression control with a third occurrence only on Black's turn and correct the explanation in the reply.
- F5. Correct the mistyped program SHA in the run record and reply.

The original quarter-board adapter has 400 first-step differences for rule 1.1 and 32 for 2.1. The temporary adapter amendment clears all of them. The separate recommendation about the author's graph labels is for Daniel to decide.
