# Grok KRK half-board independent review — 2026-11-18

Candidate commit: `737b6eb8e10c2f358a437cb3348fe48a6e82692c`.
Runtime source identity: `f22ca3c8c77ccf8d`.

**Complete.** One instruction-first review, requested by Daniel as an
independent review of the publication gate. It does not by itself clear the
gate; publication status is unchanged.

Grok 4.7, effort high, received only the request and the instructions
(starting domain, definitions, how to follow the instructions, playing
instructions), with the current Exit state wording. Three stages, each
frozen before the next, all ended normally without a resume message or
clarification.

- **Measurement, without the author's results:** 175,168 legal starts, all
  mate under every permitted move and reply; maximum 37 White moves; mean
  18.143610705. No instruction gap, no continuation mismatch, no false mate
  claim, no one-move rule with no move or several, no repetition or
  fifty-move claim. The author's audit gives the same figures.
- **Comparison with the author's program:** 313,336 paired states with White
  to move and 70,832 with Black to move, no mismatch in candidate sets, rule
  numbers, Black replies, successors or longest lines.
- **Coordinator checks:** an own walk of all games with Grok's frozen
  selector, compared by board with the author's graph: moves, lengths and
  rule numbers agree on 175,168 boards.
- **Findings:** no failure in play. Six wording points, none reached in
  play: an outer-line check of 2.R4/2.F4 that is not mate when a direction
  is forced on a position without its cage; 2.R4 naming an occupied square;
  2.R6/2.F6 when the king approach square is not defined; 1.3 with no safe
  corner; 1.1 with a half cage already on the board; and two phase-zero
  step wordings. Several terms are undefined ("neighbouring", "our king
  guards"); Grok's readings give the author's moves. They are open for
  Daniel's decision. Nothing was changed.
- **A comment in the author's source:** two comments in `src/krk/half.rs`
  name rules 0.1 and 0.2 the wrong way round. Labels and moves are right.
- **Earlier contact:** Grok had this method's whole document and companion
  in the high-level reviews of 2026-11-15 and 2026-11-17. This review used a
  new session without memory; Grok's program is not a copy of the earlier
  ones. The record states this.

The [permanent record](../../decisions/grok-krk-half-review-2026-11-18.md)
holds the inputs, the isolation account, the results, all findings with the
coordinator's checks, Grok's player-burden predictions and the evidence.

Earlier Grok reviews of this method: the instruction-first review of
2026-11-11, [grok-krk-half-board-review.md](grok-krk-half-board-review.md),
covered an earlier text; the high-level reviews of
[2026-11-15](grok-krk-half-board-high-level-review.md) and
[2026-11-17](grok-krk-half-board-high-level-review-2026-11-17.md) are
development checks.
