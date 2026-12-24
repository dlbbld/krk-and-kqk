# Publication gate

This document is part of the project instructions.
[AGENTS.md](../AGENTS.md#publication-gate) says when it must be read.

The status is **RELEASE 1.0.0 READY FOR PUBLICATION**: Daniel's readiness decision of 2026-12-08
covers candidate `4bb074e3` only, and later versions are not certified. Before preparing or carrying
out a release presented as ready, public manuscript submission, archival deposit
or publication-readiness announcement, read:

- [Publication readiness](../publication-readiness.md), including the evidence
  required from at least two other independent AIs and technical verification;
- [Release procedure](../RELEASING.md);
- [Authorship and publication plan](authorship-and-publication.md).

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

Keep both qualifying independent AI reviews, the other gate requirements and the
exact-candidate decision; this framing does not itself certify publication readiness.

Check the gate against the exact methods and documents being published. Existing
code audits, an old release, a passing test suite or a generic request to publish
do not fill missing review evidence. If a requirement is unmet, explain the gap
and continue useful preparation without publishing. Daniel can explicitly revise
this policy; record such a decision rather than silently bypassing it.

Both independent AI reviews must first assess and derive the method from the
written instructions without access to project code, tests, prior reviews or
measurement results. Follow the isolated-input and frozen-artifact procedure in
[Publication readiness](../publication-readiness.md), including an explicit audit
of player burden and boundary wording. Reveal project code only for the later
comparison. A claim of independent derivation alone does not satisfy this gate.

The initial AI review round is diagnostic, not final confirmation. Review the
revised instructions in a further round. After replacement results are received
and recorded, Daniel permits removing superseded first-round results rather
than keeping a historical collection. Preserve information still needed for
the current candidate and update affected references. On 2026-12-04 he had the
rounds older than the immediately preceding one removed. See the iterative-review policy in the
[project decision log](../decisions/development/project-decisions.md) and
[Publication readiness](../publication-readiness.md).

Development branches, development pull requests, reviews and draft documents may
continue. This gate does
not require deleting or rewriting existing public releases.

Since 2026-10-14 Daniel permits clearly labelled **development releases**: a
version tag and GitHub release, not yet cleared for scientific publication.
Describe the methods and the scope of their computational verification. Prepare
one only when Daniel asks for it. They follow [RELEASING.md](../RELEASING.md) and need its
technical verification, not the readiness evidence. They must not create an
archival deposit, and they do not pass the gate. The
[project decision log](../decisions/development/project-decisions.md) records the
decision and what follows from it.

