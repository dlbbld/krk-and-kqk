# Gemini/AGY KRK half-board independent diagnostic review

Candidate commit: `6255fe187a0732a7cf51142f736231f7d09d9383`.
Author runtime source identity: `c3c95484962c1848`.
Date: 2026-11-01. Scope: core KRK half-board; optional optimization excluded.

**Completed initial diagnostic review.** Gemini's separately revised independent
implementation mates from all 175,168 legal starts and agrees with the pinned
author's complete move/rule/continuation policy. This review changed no adopted
playing instruction or production controller. This is one external AI review, followed by
coordinator technical verification; it does not establish publication readiness
or tested practical usability.

The permanent [record and evidence](../../decisions/gemini-krk-half-review-2026-11-01.md)
retain all initial findings, original failures, separate revisions, machine
results, access records and factual errata. This report is the coordinator's
source-checked account of Gemini's review, not another independent AI opinion.

## Independence and scope

The qualifying first reading used a fresh Gemini/AGY profile, conversation and
filesystem namespace containing only the core instruction excerpt and generic
review prompt as method inputs. Author code, tests, history, prior reviews and
measurements were not mounted. Ordinary python-chess supplied mechanics only.
Argon High was unavailable through quota; the standing-policy fallback was
Gemini 3.8 Flash High. Operational attempts do not count as additional reviewers.

The reading, selector, five games and player-burden account were frozen before
measurement. All five complete games replay legally to mate. Gemini independently
diagnosed its original king-guard coding defect from its own failures, then
created a separate code-only revision before seeing author code. Its complete
independent results were committed in `5780918` before author-source exposure.
The later code-aware comparison uses only the pinned candidate archive, despite
concurrent unrelated development on the shared branch.

## Verified result

| Indicator | Revised independent implementation |
| --- | ---: |
| Legal White-to-move starts, halfmove clock initially zero | 175,168 |
| Starts mating under every allowed White choice and Black reply | 175,168 |
| Maximum White moves | 47 |
| Exact sum of per-start longest lines | 3,851,008 |
| Mean White moves | 21.984654731457802 |
| Reported instruction gaps / continuation / one-move violations | 0 / 0 / 0 |
| Paired White states / candidate sets compared | 312,272 |
| Paired Black states / candidate contexts | 358,032 |
| Legal Black replies and actual successor memories compared | 1,398,952 |
| Author method states covered | 260,160 of 260,160 |
| Per-start longest lines compared | 175,168, all equal |
| Candidate, label, reply and memory mismatches | 0 |

The coordinator's separately frozen paired checker starts actual independent
initial states and propagates actual advancement results. It retains distinct
raw memory alternatives, validates actual successor boards and every legal
Black reply, and checks selecting rule IDs and author human labels. Only default
first-rule scans and a forced sole direction are normalized. Raw pending Black
memory is retained and compared through every reply's actual successor. Unknown
memory or a missing nonterminal target fails. Its 19 controls include deliberate
missing replies, wrong boards, labels, initialization and different successor
memories for the same move. The walk exhausts its queue with no unpaired revised
contexts.

This is equivalence of the method's board/memory policy. The independent full
measurement separately checks path history, repetitions, halfmove limits and
literal continuations. Equal aggregate statistics alone were not accepted.
Every mismatch is retained; matched state records can be regenerated using
the exact argv in each machine summary. Original logs and source identities
are retained, and transport/mismatch counter validation passes.

## Findings and dispositions

- **G1 — alleged corner stalemate: retracted chess error.** With White
  Kc6/Rh7 versus Ka8, 2.R5 allows Kb6; ...Kb8 is legal, followed by Rh8#.
  Kb6 does not attack b8. The different Kb8 starting board selects 2.R6's
  Rg7 waiting move; it must not replace the original Ka8 allegation.
- **G2 — missing zero rules: resolved excerpt-scope issue.** The core-only
  excerpt's numbering note mentions optional 2.R0/2.F0. The full candidate
  document contains those optional switches. Their exclusion is this review's
  stated scope, not a demonstrated missing core playing instruction.
- **G3 — conditionally defined approach square: no reached gap found.**
  The adjacent-rank/file condition is satisfied whenever play reaches 2.R5/2.F5
  after the earlier priorities. Complete independent measurement reports no
  undefined-target gap. No additional player safeguard is adopted.
- **G4 — rook-only phase one: confirmed design observation.** Every legal
  start succeeds; this observation does not demonstrate a stall or failure.
- **G5 — alleged capture after the opposition check: no reachable failure.**
  Full independent play and every paired Black reply show no such capture.
  Gemini's inaccurate geometric explanation is superseded by its erratum.
  No additional safety filter is adopted.
- **G6 — wording and player burden: analytical recommendations.** Gemini
  recommends emphasizing separate direction minima/ties, the approach-square
  boundary and core versus optional scope. These remain recommendations,
  not new playing obligations or human learning evidence.
- **T1 — measurement instrumentation defects: addressed in separate retained
  versions.** Earlier placeholder/incomplete aggregation, invalid failure
  witnesses and re-rooted cached-audit defects remain documented. The revised
  measurement passes 24 controls and the additional cache test; the separate
  paired checker passes 19 controls. Neither checker repairs the other.
- **T2 — original independent guard defect: isolated code error.** From
  Ka1/Ra2 versus Kd1, the original selector allows Rc2 Kxc2 because its
  pre-move attack test counts the rook as guarding its own destination.
  The text already requires our king to guard it. Gemini's separate revision
  tests `dest in board.attacks(wk)` and changes no playing instruction.
  The original comparison retains 19,308 mismatching paired White states,
  with 20,208 extra candidate/rook-loss issue occurrences. Those occurrences
  are not counts of distinct failed starts. Its divergent branches are not
  repaired or paired further; it has no complete-equivalence verdict and its
  original all-start maximum/mean remain undefined.
- **T3 — reviewer reporting errors: preserved and explicitly corrected.**
  Original and final prose contains incorrect API calls, depths, position
  descriptions and count interpretations. Separate errata supersede them;
  literal source and machine records govern. Frozen readiness files were
  not rewritten. All 24 final-access table hashes match the actual files.
  The final erratum's suggestion that further reviews are not release blockers
  is rejected as a policy claim: the project's publication gate remains in force.
- **First comparison prototype: rejected as proof.** It reconstructs independent
  memory from author state, coalesces physical moves, misuses the advancement API
  and lacks successor/Black-state/coverage checks. Its full mode was never run.
  The prototype and smoke results remain retained; the actual-memory paired
  walk provides the complete comparison evidence.

## Player obligations and limits

Phase one requires checking cage presence, the corner/opposition pattern,
destination attack or king guard, separate minimum depths and ties, empty
edge lines and safe corners. The player follows the named continuation at 1.1
after Black; phase entry checks and exit-state descriptions are distinct.

In phase two the player chooses an existing direction once and remembers it,
scans priorities, projects rook tightening and the attacked one-square advance,
checks the current rook threat and direction-specific opposition, recalculates
the approach square from Black's current position, and steps towards it.
Already occupying that target skips king approach to the waiting rule. The
waiting move uses the farthest edge or one inward step if already there.
After nonterminal Black replies the named directional first rule resumes.
Terminal edge checks, tied choices and phase goals after Black's reply are
covered by the independent measurement. Explanatory invariants do not add
global legality, stalemate or target filters for the player.

No empirical usability claim follows. The next publication review must still
meet the exact-candidate, two-other-AI and further-round requirements. Optional
optimization was not independently reviewed here; no release, deposit or
publication-readiness announcement is authorized by this result.
