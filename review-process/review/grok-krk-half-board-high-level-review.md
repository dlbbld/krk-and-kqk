# Grok high-level review of KRK half-board — 2026-11-15

This is a high-level review as described in
[docs/high-level-review.md](../../docs/high-level-review.md): a development
check. It is **not** one of the two qualifying reviews of the publication
gate, and it is not human practice. Coordinator: Claude Code. This file
summarises the frozen outputs.

A second run on the revised text was made on 2026-11-17:
[second run](grok-krk-half-board-high-level-review-2026-11-17.md).

Source commit of method, companion, request and builder:
`12846b62205e4d3d508824143375617c8eeaa010`.
Author runtime source identity: `ec2f249b4d53e004`.
Packet: built with `tools/prepare_high_level_review.py --method krk-half
--ref HEAD --date 2026-11-15` from that commit; 54 files, zip
`5dee23c3…7697`. The copy in the reviewer's workspace was checked against the
manifest before the start. Inputs: `prompt.md` (`4acd27d9…a60e`),
`method.md` (`0576e4d6…c856`), `companion/companion.md` (`8b0b498d…84fe`),
42 diagrams and 9 annotated games.

Scope: the whole method document and the illustrated companion. Removed
before the reviewer saw them: the sections "Measurements and source status"
and "Implementation and verification", and the passage that reports the
measured core. The builder confirmed that no measured figure remained. The
reviewer received no program, test or result.

Reviewer: Grok 4.7, effort high, web search off, sandbox `review` with the
network restricted, run as the separate macOS user `reviewer` on the iMac in
a fresh workspace and session. One launch, 16:10–17:24 UTC (74 minutes),
ended normally. The only input was "Read prompt.md in this folder and follow
it."; no resume message and no clarification was sent. The folder was frozen
read-only at 17:24:42 UTC: 114 files, all verified against `SHA256SUMS`
(`054af3ed…9a42`).

## Isolation

Before the launch, `reviewer` could not list `/Users/claudecode`, Grok had no
session folders, its memory had nothing to clear, `reviewer` had no temporary
files, earlier review workspaces were empty, and a scan for project terms was
empty.

During the run Grok's tool calls named only its workspace, one bundled Grok
skill note (long-running background tasks) and four helper scripts of its own
in `/tmp` (`probe_graph.py`, `probe_reach.py`, `audit_claims.py`,
`audit_more.py`). The helper scripts are no longer in `/tmp`; their full text
is in the frozen run stream. The coordinator's own temporary folder is closed
to `reviewer`. Grok's session ran out of context once; Grok's own summary of
its earlier work was inserted by the session machinery, and `access.md`
discloses it. `access.md` lists no other input.

## Comparison with the author's graph

`tools/high_level_review_compare.py` compared Grok's `per-start.tsv`
(`44381cb9…6c4e`) and `reached.tsv` (`c9e0ea0a…9223`) with
`target/live/graphs/krk-half.tsv`. Result: **moves and lengths agree; rule
numbers agree.** No difference of any kind.

| Indicator | Author | Grok |
| --- | --- | --- |
| Starting positions | 175,168 | 175,168 |
| Starts that mate under every choice and reply | 175,168 | 175,168 |
| Maximum longest line | 37 | 37 |
| Mean longest line | 18.143610705 | 18.143610705 |
| Boards with White to move | 175,168 | 175,168 |
| Board–move pairs | 216,424 | 216,424 |
| Boards where a move has another rule number | — | 0 |

The longest line of every start is the same, the permitted moves on every
board are the same, and every move has the same rule number. The count of
(move, rule) pairs is equal for each of the 20 rules.

Grok reports 313,336 states, the author's graph has 242,840 nodes. This is a
difference of counting, not of play: Grok counts every start once more in a
separate opening state. The author's graph has 138,168 nodes reached by a
move; 138,168 + 175,168 = 313,336.

Grok's other indicators: no failure, no instruction-gap result, no one-move
rule with no move or several, no move that ends the game under a rule that
requires a continuation, no threefold repetition, run complete.

As the procedure states, this comparison is by board. It does not show that
the instructions stand alone.

## Where the instructions were not enough (`text-gaps.md`)

Grok states that the definitions and playing instructions settled every
position, and that it used the explanations, examples and companion only as
checks. This is Grok's own statement; a high-level review cannot prove it.

**Contradictions:** none that would change a move.

**Open gap (never reached in play).** 1.1 says "make the smallest rank cage
or the smallest file cage". The text does not say which moves 1.1 permits if
it were resumed with a half cage already on the board: only moves that
create a cage, or also moves that slide along the existing one. Grok's
example: White king a1, rook b1, Black king c3. Grok's program returns a
labelled gap there and never met it. Checked against the author's graph: of
the 87,312 phase-one states, none has a half cage. The explanations say
"1.1 starts without a half cage"; the instructions do not. Grok proposes one
added sentence in 1.1. This is a wording question for Daniel; no instruction
was changed.

**Term.** "Guards" (1.1, 2.R3, 2.F3) is not defined in "The words"; Grok read
it in the ordinary chess sense. The explanations say "protects" for the same
thing in two places. Checked: both are so.

**Two errors in Grok's report**, found by the coordinator:

- Grok writes that the longest preparation in phase one takes two White
  moves. The author's graph has runs of four, from 424 starts, for example
  Ke6, Rf6 against Ka7: 1. Rh6 (1.2) Kb6 2. Rh8 (1.3) Kc7 3. Ra8 (1.4) Kb6
  4. Rc8 (1.1). The method document's bound of four is right; Grok's own
  result files agree with the graph here.
- Grok writes "43 SVG files"; there are 42.

## Companion (`companion-review.md`)

**Correctness.** Grok replayed all nine games: every White move is permitted
with the remembered state reached, every printed rule is the selecting rule,
every Black reply is legal, every game ends in mate, and the move counts in
the text are right. It read every diagram as SVG markup and found position,
arrows, shading and rings correct. It did not judge the rendered pictures by
eye. It found no false statement about a square, cage, target or only move.

**Misleading captions.** The first caption of games 3, 4, 5 and 6 (the mate
trap check) describes the reply the game plays as if it were the only one.
Each check has three legal replies. Checked against the author's graph:

| Game | Check | Reply shown | Other replies and the next move |
| --- | --- | --- | --- |
| 3 | Rh7+ | Ka8 → Kb6 (2.R6) | Kb8 → Kc6 (2.R6); Ka6 → Rg7 (2.R5, manoeuvre) |
| 4 | Rh5+ | Ka4 → Rg5 (2.R5, manoeuvre) | Ka6 → Kb4 (2.R6); Kb6 → Kc4 (2.R6) |
| 5 | Rg8+ | Kh1 → Kf2 (2.F6) | Kh2 → Kf3 (2.F6); Kf1 → Rg7 (2.F5, manoeuvre) |
| 6 | Re8+ | Kd1 → Re7 (2.F5, manoeuvre) | Kf1 → Kd2 (2.F6); Kf2 → Kd3 (2.F6) |

The companion's introduction says the Black replies are selected
illustrations. Grok proposes wording such as "In this line Black plays Ka8
…; Ka6 is also legal and is the refusal branch."

**Coverage.** Shown: phase zero (both shapes), phase one including 1.4, the
choice of direction, every rank rule and every file rule, both answers to
the mate trap check (on different starts), and the edge mate. Thin or
missing, most important first, each with a position from Grok's program; all
positions and moves were checked against the author's graph:

1. The longest defence. The games take 12, 12, 3, 3, 3, 3, 6, 3 and 3 moves.
   A longest line starts from White king h8, rook f8, Black king g6.
2. Both answers to one and the same check. Game 3's start already has both
   (see the table above).
3. Tied White moves, and a start with both cages:
   - `8/8/8/2R5/2K5/8/1k6/8`: Ra5, Rc8, Rh5, all 1.2 (game 1 plays Rc8);
   - `8/8/8/8/8/3KR3/1k6/8`: Re1, Re8, Rh3, all 1.2 (game 2 plays Rh3);
   - `8/8/k7/8/2K5/8/8/3R4`: Rb1 and Rd5, both 1.1;
   - `8/8/8/8/8/4k3/1R6/K7`: Kb1 (2.R6) or Rc2 (2.F1).
4. An opposition check that is not mate: `8/8/8/8/8/2k5/R7/2K5`, Ra3+
   (2.R4); then Kb4 Rh3 (2.R3), or Kc4/Kd4 Kd2 (2.R6).
5. An attacked square that 1.1 allows because our king guards it:
   `8/8/8/8/8/8/3k4/1K5R`, Rc1 (1.1).

**Explanation.** The companion labels manoeuvre steps `2.R5(1)`, `2.R5(2)`,
`0.1(1)` and so on; the instructions print only the rule number and number
the steps inside the rule. The moves match. Grok found no other place where
companion and instructions explain a rule differently.

## Decisions after this review

The review itself changed nothing. Daniel decided:

- Companion captions (2026-11-15): reworded; each of the four mate-trap
  captions now names all three replies.
- Rule 1.1 (2026-11-16): no added sentence. Phase one's entry condition
  already says that there is no half cage, and 1.1 is never reached with one.
- "Protects" (2026-11-16): always "guards". The explanations and three
  example titles were changed.

Open: which of the five coverage additions to draw in the companion.

On 2026-11-16 the method text changed after this review: phase zero is named
Stalemate prevention and its second rook move is one prescribed square, with
other wording refinements
([adoption record](../../decisions/approved-method-refinements-2026-11-16.md)).
This review covers the text of commit `12846b6`. Compared with the program of
2026-11-16, Grok's result files differ on exactly the 56 boards of that
second rook move and nowhere else.

## Frozen outputs

Outside the repository, in `/Users/claudecode/review-high-level/`:
`packets/krk-half/` (packet and manifest), `pre-run-check.txt`,
`krk-half/grok/frozen/` (workspace with Grok's program `krk_half.py`, the two
result files and four reports, Grok's session, the run stream and
`SHA256SUMS`) and `krk-half/grok/comparison.json` (`779b31d6…a3d6`).
