# Grok review of all three article methods, 2026-11-30

Reviewed commits on `codex/post-0.8.0`: KRK half-board and KRK quarter-board at `4f65f0f41b960b83550ff379c89f27d232e39109`, KQK Knight Follow at `c976816b8bce702b234332226852a700ba48b98d`

Runtime source identity `893b5879864c4c90`

All three independent implementations mate from every legal start. For each method there were zero mismatches in starting moves, reached moves, per-start longest lengths or rule numbers. The maximum longest lines were 37 White moves for KRK half-board, 36 for KRK quarter-board and 31 for KQK Knight Follow. Grok reported that the definitions and playing instructions alone decided every move.

The [permanent review record](../../decisions/grok-high-level-three-methods-2026-11-30.md) includes the frozen reviews, SHA-256 lists, comparisons and concrete positions. GH1–GH6 cover two unstated cases in the half-board instructions that never occur, the second overview picture, two “choose” captions, a referral and the phase-zero titles. GQ1–GQ4 cover a repeated king-approach comment in four supporting games, two unstated cases that never occur and one sentence about shrink targets. GK1–GK3 cover a phase-three explanation whose board starts under 2.1, the corner case of 4.3 that cannot arise, and one comment that says “the” lock square. The record corrects one reviewer statement about the orange mating square.

The author decision concerns wording only. The record lists Grok's six proposals: two each for the half-board and quarter-board instructions, one for Knight Follow rule 4.3 and one for the Knight Follow explanation of phase three. None has been adopted.
