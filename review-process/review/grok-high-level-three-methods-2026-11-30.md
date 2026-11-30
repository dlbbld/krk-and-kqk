# Grok review of all three article methods, 2026-11-30

Reviewed commits on `codex/post-0.8.0`: KRK half-board and KRK quarter-board at `4f65f0f41b960b83550ff379c89f27d232e39109`, KQK Knight Follow at `c976816b8bce702b234332226852a700ba48b98d`

Runtime source identity `893b5879864c4c90`

All three independent implementations mate from every legal start. For each method there were zero mismatches in starting moves, reached moves, per-start longest lengths or rule numbers. The maximum longest lines were 37 White moves for KRK half-board, 36 for KRK quarter-board and 31 for KQK Knight Follow. Grok reported that the definitions and playing instructions alone decided every move.

The [permanent review record](../../decisions/grok-high-level-three-methods-2026-11-30.md) includes the frozen reviews, SHA-256 lists, comparisons and concrete positions. GH1–GH6 cover two unstated cases in the half-board instructions that never occur, the second overview picture, two “choose” captions, a referral and the phase-zero titles. GQ1–GQ4 cover a repeated king-approach comment in four supporting games, two unstated cases that never occur and one sentence about shrink targets. GK1–GK3 cover a phase-three explanation whose board starts under 2.1, the corner case of 4.3 that cannot arise, and one comment that says “the” lock square. The record corrects one reviewer statement about the orange mating square.

The author decision concerns wording only. The record lists Grok's six proposals: two each for the half-board and quarter-board instructions, one for Knight Follow rule 4.3 and one for the Knight Follow explanation of phase three. None has been adopted.

## Local verification of the submitted review

Codex checked the evidence submitted at `b68d9d8d`. All 71 entries in the
repository evidence checksum list matched. Combining the packet contents
with Grok's saved outputs and decompressing the two result tables reproduced
every workspace entry in each freeze list (71 half-board, 72 quarter-board
and 59 Knight Follow). The method, companion and prompt hashes match the
checkout for all three. The Knight Follow packet contains both approved
phrases in 3.1 and 4.3.

A fresh release build exported three graphs with the recorded SHA-256
hashes. Running the comparison again against the six frozen tables reproduced
each committed comparison in full, including the per-rule counts. This check
used the repository evidence. The full CLI session streams are on the review
host; the recorded isolation checks describe those sessions.

For the author's decision, the first editorial priority is GQ1. Nine
quarter-board game comments should explain the branch that selects the
king move. Next is GK1. Giving the preceding moves `1.Qc4 Ka7` from
Kd3, Qa4 against Kb6 explains why the displayed position continues under
3.4. For the half-board captions, GH4 and GH5 would help readers distinguish
a forced direction from a choice and a restart at 2.R1 from a move under
2.R1. The five proposed additions to the playing rules describe cases
outside their reached positions. I recommend retaining the playing rules.
