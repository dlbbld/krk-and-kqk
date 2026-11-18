# Grok KRK quarter-board independent review — 2026-11-18

Candidate commit: `f3520fc3521fa67ebad6c66a6dd41797a031ea4d`.
Runtime source identity: `f22ca3c8c77ccf8d`.

**Complete.** One instruction-first review, requested by Daniel as one of the
two independent reviews of the publication gate. It does not by itself clear
the gate; publication status is unchanged.

Grok 4.7, effort high, received only the request and the instructions
(starting domain, definitions, how to follow the instructions, playing
instructions). Three stages, each frozen before the next, all ended normally
without a resume message or clarification.

- **Measurement, without the author's results:** 175,168 legal starts, all
  mate under every permitted move and reply; maximum 36 White moves; mean
  24.908864633. No instruction gap, no continuation mismatch, no one-move
  rule with no move or several, no repetition or fifty-move claim. The
  author's audit gives the same figures.
- **Comparison with the author's program:** 408,308 paired states, no
  mismatch in candidate sets, rules, Black replies, successor memories or
  longest lines.
- **Coordinator checks:** an own walk of all games with Grok's frozen
  selector, compared by board with the author's graph: moves, lengths and
  rule numbers agree on 175,168 boards.
- **Findings:** no failure in play. Three main wording points, none reached
  in play: the king "onto" a line in 3.3, 3.4, 4.R4 and 4.F4; "Otherwise the
  rook is on our king's file" in 2.3; and the quarter cage's corner in 3.1,
  4.R1, 4.F1, 5.R1 and 5.F1 when no cage exists. Daniel decided on
  2026-11-18 that the three sentences stay as they are. Nothing was changed.

The [permanent record](../../decisions/grok-krk-quarter-review-2026-11-18.md)
holds the inputs, the isolation account, the results, all findings with the
coordinator's checks, Grok's player-burden predictions and the evidence.

The review of 2026-11-12, [grok-krk-quarter-board-review.md](grok-krk-quarter-board-review.md),
covered an earlier text.
