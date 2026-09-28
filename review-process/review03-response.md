# Response to review03 — my own review of the branch at e12aaa2

Written 28 September 2026, beside [review03](../review/review03.md).  Two of its
four items were fixed while writing it; one is recorded for later by Daniel's own
ruling; one is Daniel's to judge.

## R3-1 — the state excess asserted as a count of positions — FIXED

The historical sentence claimed 15,468 *positions* were reachable under two
histories.  Fixed in place, with the number the document never had, from a new
`krk_multi hold-census`:

    positions the ordinary rules own: 175,120; states the audit counts: 190,520
    histories a game can reach per position: {1: 164912, 2: 5016, 3: 5192}
    positions reachable under MORE THAN ONE history: 10,208

5,016 + 2 × 5,192 = 15,400, the current excess, and the mode's state total matches
the audit's — which is how I know it counts the same states rather than a plausible
neighbour of them.  The current note at the end of the document now carries the
same figure instead of only denying the wrong one.

## R3-2 — the detail section has no Q1 — RECORDED, NOT WRITTEN

Daniel has ruled that the detail section waits for the video.  Left alone; the
finding exists so that Q1 is not forgotten when that work starts.

## R3-3 — `prose-cmp` silently ignored `AXIS` — FIXED, and the gap behind it closed

`AXIS=narrow krk_multi prose-cmp` printed zero differences and looked like a check
of the hint.  The mode passes `THE_METHOD` explicitly, so `AXIS` never reached it.
It now says so when `AXIS` is set, and points at the mode that answers the question.

That mode is new: `krk_multi hint-subset` checks from this repository's own binary
what review02 established with an external script needing `rustc`.

    AXIS=narrow   restricts 6,592 states; ADDS 0 moves; 0 states left without a move
    AXIS=fast     restricts 18,456 states; ADDS 0 moves; 0 states left without a move

The restriction counts are not comparable with review02's 9,984 and 27,744 — the
domains differ, 200,208 position-plus-consistent-hold states here against its
275,472-state comparison domain — and the property both check is the same one, and
both find it holds.

## R3-4 — Q1 has no FEN — DANIEL'S CALL

Left as it is, because he asked for the example's removal.  Stated in the review
because Q1 is the part of the method a human meets cold, at move one, and it is now
the only rule group with no position a reader can set up.

## The gate review02 left unrun

Review02 did not run `tests/evidence_harness.py`, so the branch's widest gate was
unverified by that round.  Run here, on `e12aaa2` plus these fixes:

    98/98 harness cases behaved as required

## Checked after editing

| Check | Result |
| --- | --- |
| `audit-stateful` | 190,520 / 190,520; mean 21.817; worst 47 |
| `prose-cmp` | 0 differences over 275,472 states |
| `corner-series` | 48 / 48 mate in exactly three |
| `hold-census` | state total 190,520, matching the audit |
| `hint-subset` | both hints add 0 moves |
| `krk_daniel selftest` | passes |
| `tests/evidence_harness.py` | 98 / 98 |
