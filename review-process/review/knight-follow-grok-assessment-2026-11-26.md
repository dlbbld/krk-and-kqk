# Assessment of Grok's Knight Follow review

Candidate `dd962a8a`, runtime source identity `c2ae5cb5aed561e8`.
Review and evidence commit `781f949f`, assessed on 2026-11-26.

Count Grok as the first instruction-first reviewer of this candidate. Give
Gemini the same instruction excerpt in a fresh workspace. Its SHA-256 is
`0348b3252e395c003f20e20c2711f47d8d7652415f76bcec24d640c10a79e77b`.
Keep the observations below out of Gemini's independent reading.

## Checks supporting the recommendation

I regenerated the excerpt digest from the current method, matched it to
the frozen manifests and verified that all three manifests identify the
same stage-one selector. The access and freeze records document a fresh
Grok session and put disclosure of the author's source after measurement.
Grok's earlier high-level review took place in a separate session.

I exported a fresh graph using the project's release build under Ubuntu/WSL
and compared it with the coordinator's retained tables from Grok's selector.
The comparison reproduced the recorded JSON exactly, including agreement on
the longest line at each of 144,508 starts and on 461,728 board–move pairs
with their selecting rules. All starts mate and the maximum is 31 White
moves. Separately, Grok's frozen comparison reports agreement on Black's
replies and successors across 288,656 paired White-to-move states. The
full-tree phase-exit checks were performed by the coordinator.

## Wording

Rule 2.2 is the point most worth testing with a fresh reader. From Kh8 and
Qg8 against Kb5, Grok's frozen selector permits Qc8, Qe6 and Qg6. All
reach a neighbouring rank or file. A reader looking only at squares touching
b5 would miss all three. The coordinator found that the narrow reading gives
no move at any of the 23,448 decisions under 2.2. The rule names the line,
and Grok applied it correctly without clarification.

The forced continuations cited against 3.1 and 3.2 cannot arise by following
the rules. For 4.1, when the diagonal is blocked by the cage, two straight
directions can lead towards the target geometrically. Exactly one stays
outside in each of the 64 reached cases. The stronger reading of the phase-two
exit sentence holds at every exit. The edge terms and “build” produced no
move disagreement. These findings justify retaining the text for Gemini.
