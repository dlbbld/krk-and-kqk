# Article-method rule headings

Reviewed commit: `43f909e81db4182b93874a54517e590dcad3d672`.
Runtime source identity: `37070183f472de43` (unchanged).
Reviewer: Codex; focused text review requested by Daniel.

Read all 55 rule headings and complete bodies: 20 KRK half-board rules,
23 KRK quarter-board rules and 12 KQK Knight Follow rules. Checked actions,
conditions, destination restrictions, numbered manoeuvres and continuations
against the shared definitions, phase-entry conditions and rule-order procedure.
The quarter-board corner mating task was also checked.

No required action or restriction depends on a rule's descriptive heading.
For example, the half-board's 0.2 file case follows from phase entry and the
preceding rank case; its body supplies all three moves. Quarter-board 3.4's
"Approach" heading introduces no extra distance minimization: its body says
to move our king to another square guarding the rook. In 4.R3/4.F3 the body
specifies the king destination and guarding condition, without requiring the
player to infer a backward direction or perform a separate shrinking task.
Knight Follow's waiting move explicitly names the king and its destination
restriction. Mating headings likewise have explicit moves in their bodies.

Added the approved clarification beside the rule-number explanation in all
three How to play sections: "Each rule begins with a bold heading that
describes its purpose. The heading adds no instruction." Rule numbers retain
their reference function. This statement concerns rule headings, not shared
phase instructions or rank/file branch selection.

Verified that removing the new paragraph reproduces each previous method
document exactly. Regenerated all three paper appendices, the instruction-only
PDF and paper PDF. Each PDF contains the clarification three times; the six
pages containing it were rendered and visually checked. All six instruction
litmus tests, all sixteen high-level review-packet tests and document gates
pass. No runtime or playing-body changes and no new full-domain measurement.
