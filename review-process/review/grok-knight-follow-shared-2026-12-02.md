# Grok's instruction-first review of KQK Knight Follow

Packet candidate `a79a3c6f4a09e0883f2a7cef611b4bff56defc60`. Runtime source identity `443117dacc17f82e`. The instruction excerpt is byte-identical to the one Gemini reviewed at `f82b7022`.

**Complete equivalence on all 144,508 legal starts.** Grok derived its selector from the isolated instructions. Every start mated, with a longest line of 31 White moves and a mean of 14.381792012. All 288,280 paired states agreed on permitted moves, rule numbers, replies and endings. Every figure equals Gemini's review of the same wording. The selector passed on its first submission.

Grok's reading records one stalemating move: with Kc1, Qb4 against Ka1, a player told to resume at 3.1 would play `Qd2`. Grok could not show that play reaches this. The coordinator checked all paired states: none of the 22,528 states that resume at 3.1 has a target cage, and no permitted move stalemates. Grok's comparison names five places where the program computes differently from the written rule, above all that it enters phase four on Black's confinement to a corner and its neighbour. That test and the target cage agree on all 144,508 legal positions.

The fourth stage, on the explanations and the companion, found every move, rule label and diagram of the 21 games in agreement with the selector. Grok reports two contradictions in the explanations. The coordinator's checks confirm neither as stated: Grok's two positions for the plan's sentence are not confinements to two squares, and the explanation of 3.5 holds on all 920 boards where 3.5 is played. One wording question remains, whether "two neighbouring edge squares" can be read to include a diagonal pair. Daniel decided the same day to keep the wording against Grok's two proposals; nothing is changed. [Full review and evidence](../../decisions/grok-knight-follow-shared-2026-12-02.md)

The run took 126 min 21 s from the first request to the last freeze: 66, 3, 7 and 49 minutes for the four stages. It used 769,405 input and 450,218 output tokens. With Gemini's review, two independent instruction-first reviews now cover this wording.
