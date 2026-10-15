# Response to Claude Code's KQK half-board review

Responds to the review of `7a85d78`, runtime `728a1a4437cf3515`.
Implemented source/checker commit: `05ba8cc672d36f637909f935819735159e9ed42a`.
Current runtime source identity: `736926252dc46237`.
Author: Codex. Date: 2026-10-15.

- **K1:** accepted. The explanation starts at Ka1/Qc7 v Ka8 and names Z2 Qd7
  before the king march.
- **K2:** accepted. The FR2 example explicitly begins during rank play with
  Ka1/Qa5 v Kb8, FR1 Qb6+ Ka8.
- **K3:** Daniel selected **cage lock square**, **support mating square** and
  **mating square** for the corner table, and **king approach square** for
  ordinary phase three. Definitions, rules and explanations now use those
  terms. The reviewer's table parser may need its header updated; its files
  have not been changed.
- **K4:** remains open in TASKS.md: the approach-square domain, “queen boundary”,
  the limited use of “final cage”, and development history in learner prose.
  No additional playing instruction was introduced to resolve these.

The complete half-board graph is identical after normalizing Z5's descriptive
label, including every allowed choice, continuation and longest-line value.
Daniel separately requested the cage-knight fixed-square finish: all 144,508
starts still universally mate, with maximum 33 White moves. All 193,772 states
match the Python model, and independent graph replay and continuation checks
pass. The unfinished quarter-board draft's graph is unchanged.

Permanent decision, source identities, evidence and reproduction instructions:
`decisions/kqk-fixed-finish.md`. This does not satisfy the isolated publication
review requirement.
