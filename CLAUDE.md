# Project instructions

Read and follow [AGENTS.md](AGENTS.md) and [PROJECT_DNA.md](PROJECT_DNA.md).

**KBBK phase one currently uses bishops only.** Follow the
[development constraint](AGENTS.md#kbbk-phase-one-must-use-bishops-only).
Phase zero remains a separate approved finish. Keep our king fixed until
the central pair is established. A premature king move invalidates the
line. At a gap report **METHOD INCOMPLETE** and investigate all legal
bishop moves. If none can force the pair, show Daniel the position and
explain why. Even clearing d4 needs his explicit approval first.

**Take initiative; get agreement before adopting additional method changes
(clarified 2026-10-15).**
Implement explicitly requested method changes with ordinary progress updates;
no loud warning is needed for those changes. Freely identify improvements,
recommend them and check them within the task's scope. Isolated experimental
variants do not need prior agreement; label them clearly as experiments.
If checking a proposal reveals
unresolved cases requiring an additional playing rule or correction, prominently
say **"Method correction proposed!"**, explain a concrete failure and the
proposed correction, and explicitly ask whether Daniel agrees to adopt it. Make
that request prominent enough that he notices the proposed change and decision.
Wait for his explicit agreement before changing the adopted instructions or
production controller. Announcing it is not approval. A request to implement or check a proposal
does not authorize repairing it. This includes added steps, exclusions,
priorities, entry/exit conditions and continuations, even inside code or checkers.
Do not adopt an unrequested method correction in an attempt to be helpful. Continue independent,
already authorized work where possible. Correcting code to match approved
instructions remains ordinary implementation work.

Daniel's chat instruction **"publish" means commit the completed, in-scope
changes and push them to the active development branch**, without another
confirmation (defined on 2026-10-14). A release, archival deposit, manuscript
submission or readiness announcement requires an explicit request for that action.

The publication gate in [publication-readiness.md](publication-readiness.md)
applies to manuscripts, archival deposits, readiness announcements and releases
presented as ready. Software and research releases that retain the
published `1.0.0` editions and clearly labelled development releases follow
[RELEASING.md](RELEASING.md#release-scope) without it.
Current status: **RELEASE 1.0.0 READY FOR PUBLICATION** (candidate `4bb074e3`, Daniel's
decision of 2026-12-08). Later versions are not certified.

On 2026-10-29 Daniel removed practical tests by chess players and mandatory
human practice as publication requirements. His final 2026-11-18 framing is:

Present the three article methods as explicit, step-by-step mating procedures
intended for human play, with computational verification of their mating
guarantees over the stated domain. Player-usability studies are outside the
publication scope, not an unfinished requirement. Do not require routine
"practical usability untested" disclaimers or substitute compulsory statements
about author testing or the absence of broader testing. Mention practical
experience only where relevant, describing what was actually done. Reader
feedback is welcome and may inform future revisions. Review concrete readability,
ambiguity, calculations, memory and other player obligations; support claims
with the appropriate evidence.

Keep both qualifying independent AI reviews and the remaining evidence gate.

The first independent AI review round is diagnostic, not confirmation of a
finished method. Review the revised instructions again. Daniel permits removing
superseded first-round results after replacement results have been received
and recorded; no permanent historical collection is required. Preserve current
decisions, unresolved work and necessary current evidence, and update affected
references. On 2026-12-04 he had the rounds older than the immediately
preceding one removed. Follow the iterative-review policy
in the [project decision log](decisions/development/project-decisions.md) and
[publication-readiness.md](publication-readiness.md).

For both independent AI reviews, first assess and derive the written method
without access to project code, tests, prior reviews or measurement results.
Follow the isolated-input and frozen-artifact procedure in
[publication-readiness.md](publication-readiness.md), including player burden
and boundary wording. Reveal project code only for the later comparison;
a claim of independent derivation alone is insufficient evidence.
