# Round two intake: KQK half-board

Packet commit: `9518a6d` (method text frozen at `5601f5c`; includes the ZA/ZB startup
phases and the corner finish procedure). Author build checked: `6eb2a791663519e1`
(`kqk_daniel --half`). Coordinator: Claude Code (Opus 5.5). Date: 2026-10-24. Raw evidence:
coordinator folder `/Users/claudecode/review-round2/4-kqk-half` on the iMac. The setup is
as in [the KRK half-board intake](round-two-krk-half-intake.md).

## Results

| | Gemini 3.8 Flash (AGY) | Grok 4.7 |
| --- | --- | --- |
| Frozen selector, all starts mate | 144,508 of 144,508 | 144,508 of 144,508 |
| Max / mean L(s) | 47 / 19.2581 | 47 / 99,391/5,161 = 19.258089 |
| DEEP RED, gaps | 0 | 0 |
| One-move violations | "18,352 starts", but this is a harness artifact: it merged the two direction choices when both cages exist; each starred rule gives one move | 0 |
| Own comparison verdict | complete equivalence; 0 mismatches over 202,852 paired states | complete equivalence; 249,552 White states paired, 0 unpaired |

## Coordinator state-by-state check

| Selector | Paired states | Successors | Mismatches |
| --- | --- | --- | --- |
| Gemini, frozen | 249,552 | 1,370,712 | 0 |
| Grok, frozen | 249,552 | 1,370,712 | 0 |

Both independent readings, including the new corner finish, match the author controller
exactly on everything reachable from legal starts.

## Reading findings under imposed memories (not reached in play)

Grok reports these with a continuation memory that no legal start produces. They matter
only if the procedure is ever entered other than at ZB1, or for a player who loses track:

- **ZB4.** At `8/k7/8/8/4K3/2Q5/8/8 w`, continued at ZB4 with target corner a8, the wording
  allows both Ke3 and Kd4, despite the one-move mark.
- **ZB6.** At `8/3Q4/1K6/8/8/8/8/k7 w`, continued at ZB6 with target a8, Qb7 is not mate,
  and no continuation is written.
- **ZB5.** With the queen off the lock squares (`k7/8/1K6/4Q3/8/8/8/8 w`) there is no table
  row. With the king inside the rectangle (`k1K5/3Q4/8/8/8/8/8/8 w`) no king move leaves it.
  Both are instruction gaps.
- **B1.** The corner exclusion changes the move at Ka1, Qc1, ka8: the deepest cage, Qc7,
  would be stalemate and is excluded, so B1 plays Qh6 or Qc6+.

Grok's main wording points: when a rule "supplies a candidate", how long "that corner's
diagonal" is, and how wide the B1 exclusion is. Gemini's possible DEEP RED case
(`1k6/Q7/1K6/8/8/8/8/8 w`, FR5) is an illegal position, since Black is in check, and is
not reachable.

## Incidents

- Gemini left scratch files in `/tmp` during its blind stages. The coordinator saved and
  removed them after each Gemini stage. Grok's audit shows it never listed `/tmp` or read
  a file it didn't write.
- Grok tried to unpack the author source next to its workspace; the sandbox blocked it.
- No outage or sign-in failure during this method.
