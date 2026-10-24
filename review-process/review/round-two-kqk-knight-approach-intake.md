# Round two intake: KQK knight approach

Packet commit: `9518a6d` (method text frozen at `5601f5c`). Author build checked:
`6eb2a791663519e1` (`kqk_daniel --knight-approach`). Coordinator: Claude Code (Opus 5.5).
Date: 2026-10-24. Raw evidence: coordinator folder
`/Users/claudecode/review-round2/3-kqk-knight-approach` on the iMac. The setup is as in
[the KRK half-board intake](round-two-krk-half-intake.md).

## Results

| | Gemini 3.8 Flash (AGY) | Grok 4.7 |
| --- | --- | --- |
| Frozen selector, all starts mate | 144,508 of 144,508 | 144,508 of 144,508 |
| Max / mean L(s) | 33 / 15.5166 | 33 / 80,081/5,161 = 15.516567 |
| DEEP RED, one-move violations, gaps | 0 from legal starts | 0 (Z2, K3, F1, F2, M2 checked) |
| Own comparison verdict | complete equivalence; 0 mismatches over 193,772 paired states | equivalent; 0 mismatches over 949,344 paired states |

Both verdicts rest on the machine-readable records the new comparison rule requires.
Gemini's `comparison-states.jsonl` is empty, because it has no mismatching records; it
gives the command that regenerates the full file. Grok's full file is 872 MB.

## Coordinator state-by-state check

| Selector | Paired states | Successors | Mismatches |
| --- | --- | --- | --- |
| Gemini, frozen | 288,832 | 2,075,312 | 0 |
| Grok, frozen | 288,832 | 2,075,312 | 0 |

This is the first method in round two where both independent readings match the author
controller exactly.

## Reading notes to carry into the usability review

- Gemini notes two places where a rule expects a Black reply after a White move that
  could be mate (DEEP RED candidates). Neither is reached from a legal start.
- Grok predicts that the main human difficulty is continuation memory. A player has to
  remember whether the instruction was to proceed to a phase or to continue with a named
  rule, especially after C1, F2 and F4. Grok also notes that "inward" in F2 could be read
  as one step. These are predictions, not observations.

## Incidents

- AGY's terminal sandbox again kept Gemini out of its workspace for unpacking; it worked
  in `/tmp` after Grok's blind stages were frozen.
- No xAI outage or sign-in failure during this method.
- Access audit: each reviewer touched only its own files; no shared `/tmp` paths.
