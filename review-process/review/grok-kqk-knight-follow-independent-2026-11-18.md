# Grok KQK Knight Follow independent review — 2026-11-18

Candidate commit: `063a1e814b2566e2e169bbedcb991b93774fa502`.
Runtime source identity: `f22ca3c8c77ccf8d`.

**Complete.** One instruction-first review, requested by Daniel as an
independent review of the publication gate. It does not by itself clear the
gate; publication status is unchanged.

Grok 4.7, effort high, received only the request and the instructions
(starting domain, definitions, how to follow the instructions, playing
instructions). Three stages, each frozen before the next, all ended normally
without a resume message or clarification.

- **Measurement, without the author's results:** 144,508 legal starts, all
  mate under every permitted move and reply; maximum 32 White moves; mean
  14.725080964. No instruction gap, no continuation mismatch, no one-move
  rule with no move or several, no repetition or fifty-move claim. The
  author's audit gives the same figures.
- **Comparison with the author's program:** 270,736 paired states with White
  to move and 104,668 with Black to move, no mismatch in candidate sets,
  rules, Black replies, successors or longest lines.
- **Coordinator checks:** an own walk of all games with Grok's frozen
  selector, compared by board with the author's graph: moves, lengths and
  rule numbers agree on 144,508 boards.
- **Findings:** no failure in play. Four wording points, none reached in
  play: the guarantee that a rule whose condition holds supplies a move
  (3.2 and 3.3 with the named square occupied); the lock square of a
  two-by-two block; "a straight step" in 4.1; and the undefined "edge rank"
  and "edge file" in 3.2 and 3.3. They are open for Daniel's decision.
  Nothing was changed.
- **Text changed after the launch:** commit `c9922e39` changed the
  definition of Exit state in "How to follow the instructions" while stage
  three ran. Grok reviewed the earlier wording. Rules, definitions and
  program are unchanged.

The [permanent record](../../decisions/grok-kqk-knight-follow-review-2026-11-18.md)
holds the inputs, the isolation account, the results, all findings with the
coordinator's checks, Grok's player-burden predictions and the evidence.

Earlier Grok reviews of this method: the instruction-first review of
2026-11-01, [grok-kqk-knight-follow-review.md](grok-kqk-knight-follow-review.md),
covered an earlier text; the
[high-level review of 2026-11-17](grok-kqk-knight-follow-high-level-review.md)
is a development check.
