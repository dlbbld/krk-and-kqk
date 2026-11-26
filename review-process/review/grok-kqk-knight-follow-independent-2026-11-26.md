# Grok KQK Knight Follow independent review — 2026-11-26

Candidate commit: `dd962a8acfeb5b4cc488eedac5e514e602e5d304`.
Runtime source identity: `c2ae5cb5aed561e8`.

**Complete.** One instruction-first review, requested by Daniel as an
independent review of the publication gate. It is the first on the text
changed between 2026-11-23 and 2026-11-26. It does not by itself clear the
gate; publication status is unchanged.

Grok 4.7, effort high, received only the request and the instructions
(starting domain, definitions, how to follow the instructions, playing
instructions; `0348b325…e77b`). Three stages, each frozen before the next,
all ended normally without a resume message or clarification.

- **Measurement, without the author's results:** 144,508 legal starts, all
  mate under every permitted move and reply; maximum 31 White moves; mean
  14.382788496. No instruction gap, no continuation mismatch, no one-move
  rule with no move or several, no board twice on any line, no fifty-move
  claim. The author's graph gives the same figures.
- **Comparison with the author's program:** 288,656 paired states with
  White to move, 671,880 Black reply sets and 2,086,008 successor links, no
  mismatch in candidate sets, rules, replies, successors or longest lines.
- **Coordinator checks:** an own walk of all games with Grok's frozen
  selector, compared by board with the author's graph: moves, lengths and
  rule numbers agree on 144,508 boards and 461,728 board–move pairs. The
  exit-state sentence of every phase holds wherever play leaves the phase.
- **Findings:** no failure in play. Rules 3.1 and 3.2 can have two moves or
  none in positions the method never reaches. Three wording points on which
  Grok had to choose a reading: a true condition with no move (gap or
  fall-through), "a rank or file next to that of Black's king" in 2.2, and
  "a straight step" in 4.1. Grok's readings are the author's on every board;
  the narrow reading of 2.2 supplies no move in any of the 23,448 states
  where 2.2 decides. Undefined but clear to Grok: "build", "edge rank",
  "edge file". They are open for Daniel's decision. Nothing was changed.
- **Earlier contact:** Grok made a high-level review of this method on
  2026-11-25 with the whole method document and the companion. That session
  was archived and removed; this review ran in a new session without memory
  files. The record gives the details.

The [permanent record](../../decisions/grok-kqk-knight-follow-review-2026-11-26.md)
holds the inputs, the isolation account, the results, all findings with the
coordinator's checks, Grok's player-burden predictions and the evidence.

Earlier Grok reviews of this method: the
[instruction-first review of 2026-11-18](grok-kqk-knight-follow-independent-2026-11-18.md)
covered the text before these changes; the
[high-level review of 2026-11-25](grok-kqk-knight-follow-high-level-review-2026-11-25.md)
is a development check.
