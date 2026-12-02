# Grok's instruction-first review of KRK quarter-board

Packet candidate `d8e3ba2e9d6abc90857a919a37d76aac4c425124`. Runtime source identity `443117dacc17f82e`. The instruction excerpt is byte-identical to the one Gemini reviewed at `65728fab`.

**Complete equivalence on all 175,168 legal starts.** Grok derived its selector from the isolated instructions. Every start mated, with a longest line of 36 White moves and a mean of 24.908864633. All 288,928 paired states agreed on permitted moves, rule and step numbers, replies and endings. Every figure equals Gemini's review of the same wording. The selector passed on its first submission.

Grok's reading lists ties under starred rules and gaps that the wording would allow. None occurs: the checker recorded no starred rule with several moves and no gap. Its comparison names seven places where the program computes a move differently from the written rule, with the same moves on every reached state.

The fourth stage, on the explanations and the companion, found every move, rule label and diagram of the 14 games in agreement with the selector. One companion comment names the wrong phase: game `b4`, move 2, says "proceed to phase three" where phase four follows. Grok also proposes wording for four other sentences and five additions to the companion's coverage. Daniel had the comments on the companion taken up the same day; one sentence of the method document's explanations is open. [Full review and evidence](../../decisions/grok-krk-quarter-shared-2026-12-02.md)

The run took 105 min 44 s from the first request to the last freeze: 50, 7, 9 and 36 minutes for the four stages. It used 639,727 input and 384,768 output tokens. With Gemini's review, two independent instruction-first reviews now cover this wording.
