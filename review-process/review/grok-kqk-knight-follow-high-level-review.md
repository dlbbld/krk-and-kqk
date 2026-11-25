# Grok high-level review of KQK Knight Follow — 2026-11-17

This is a high-level review as described in
[docs/high-level-review.md](../../docs/high-level-review.md): a development
check. It is **not** one of the two qualifying reviews of the publication
gate, and it is not human practice. Coordinator: Claude Code. This file
summarises the frozen outputs. The earlier instruction-first review of this
method by Grok is a separate record:
[grok-kqk-knight-follow-review.md](grok-kqk-knight-follow-review.md).

A second run on the revised text was made on 2026-11-25:
[second run](grok-kqk-knight-follow-high-level-review-2026-11-25.md).

Source commit of method, companion, request and builder:
`9810669e5e2cfe05d58391eda2122d176c8668cd`.
Author runtime source identity: `4d241a147da76bb8`.
Packet: built with `tools/prepare_high_level_review.py --method
kqk-knight-follow --ref HEAD --date 2026-11-17` from that commit; 39 files,
zip `e0b01df1…d3cb`. The copy in the reviewer's workspace was checked against
the manifest before the start. Inputs: `prompt.md` (`a60a0948…23ff`),
`method.md` (`66d23999…d9b9`), `companion/companion.md` (`262328eb…cc69`),
30 diagrams and 6 annotated games.

Scope: the whole method document and the illustrated companion. The Knight
Follow document has no section that reports measurements, so nothing was
removed. The builder confirmed that no measured figure was in the packet: the
number of starts, the maximum, the mean, and the maximum and mean of the
earlier version. The bounds in the explanations ("at most three White moves"
for phase one) and the bound of 50 White moves in the introduction are in the
packet. The reviewer received no program, test or result.

Reviewer: Grok 4.7 (the run stream names the model `grok-4.7-build`), effort
high, web search off, sandbox `review` with the network restricted, run as
the separate macOS user `reviewer` on the iMac in a fresh workspace and
session. One launch, 01:07–02:15 UTC (68 minutes), ended normally. The only
input was "Read prompt.md in this folder and follow it."; no resume message
and no clarification was sent. The folder was frozen read-only at 02:15:11
UTC: 104 files, all verified against `SHA256SUMS` (`f7463503…2ee3`).

## Isolation

Before the launch, `reviewer` could not list `/Users/claudecode`, Grok had no
session folders, its memory had nothing to clear, and earlier review
workspaces were empty. A scan for project terms matched ten files; none
holds method content. Nine are folder names of empty Gemini workspaces and
random letter runs in tool caches. The tenth is Grok's own operational log,
whose only match is the folder name of the earlier workspace in two "session
created" lines. An empty folder and a lock file of the earlier Grok session
in `/tmp` were removed before the launch.

During the run Grok's tool calls named only its workspace, one bundled Grok
skill note (long-running background tasks), two terminal logs of its own
session and four helper scripts of its own in `/tmp` (`audit_kqk.py`,
`lines_kqk.py`, `probe_kqk.py`, `tree_claims.py`). The helper scripts are no
longer in `/tmp`; their text is in the frozen run stream. The coordinator's
own temporary folder is closed to `reviewer`. Grok's session ran out of
context once; Grok's own summary of its earlier work was inserted by the
session machinery, and `access.md` discloses it. `access.md` lists no other
input.

## Comparison with the author's graph

`tools/high_level_review_compare.py` compared Grok's `per-start.tsv`
(`43d51774…44e4`) and `reached.tsv` (`e8be0ee7…b569`) with
`target/live/graphs/kqk-knight-follow.tsv`. Result: **moves and lengths
agree; rule numbers agree.** No difference of any kind.

| Indicator | Author | Grok |
| --- | --- | --- |
| Starting positions | 144,508 | 144,508 |
| Starts that mate under every choice and reply | 144,508 | 144,508 |
| Maximum longest line | 32 | 32 |
| Mean longest line | 14.725080964 | 14.725080964 |
| Boards with White to move | 144,508 | 144,508 |
| Board–move pairs | 439,976 | 439,976 |
| Boards where a move has another rule number | — | 0 |

The longest line of every start is the same, the permitted moves on every
board are the same, and every move has the same rule number. The count of
(move, rule) pairs is equal for each of the 12 rules.

Grok reports 270,736 states; the author's graph has 176,756 nodes. The two
programs count remembered states differently; the difference was not
examined, since boards, moves and lengths agree.

Grok's other indicators: no failure, no instruction-gap result, no one-move
rule with no move or several, no move that ends the game under a rule that
requires a continuation, no threefold repetition, run complete.

As the procedure states, this comparison is by board. It does not show that
the instructions stand alone.

## Where the instructions were not enough (`text-gaps.md`)

**Needed help: none.** Grok states that the definitions and playing
instructions settled every move, and that it used the explanations, examples
and companion only as checks. This is Grok's own statement; a high-level
review cannot prove it.

**Contradictions: none.** Grok notes one place that can look like one. The
method document's complete game and the companion's game 1 start from the
same position (White king f2, queen g2, Black king c4) and share four White
moves. Then the method document plays 4... Kf7 5. Qh6 (3.5) and the companion
4... Kd7 5. Qf6 (3.4). Both are permitted; they differ in Black's reply.

**Open gaps: none in positions the method reaches.** Grok's program has two
labelled gaps for referrals that the wording does not define and that never
occur: resuming at 4.1 without a target cage, and 3.6 without a valid quarter
cage.

**Terms: none that changes a move.**

**Explanations checked by Grok over all play**, and confirmed where the
coordinator rechecked:

- Phase one takes at most three White moves: holds.
- "Any valid quarter cage formed after 1.2 has at least 16 squares": holds,
  and the smallest that occurs has 24 (queen c8, White king d3, Black king
  b1). Rechecked on the author's graph: 24.
- After a king waiting move (3.6) the queen can always move again: no
  permitted line has two 3.6 moves in a row.

## Companion (`companion-review.md`)

**Correctness.** Grok replayed all six games: every White move is permitted
with the remembered state reached, every printed rule is the selecting rule,
every Black reply is legal, every game ends in mate. Every "also permitted"
and "only move" statement it checked is right. It read all 30 diagrams as
SVG markup and found positions, arrows and rings correct. It did not judge
the rendered pictures by eye.

**One diagram detail.** The introduction says "Pale shading marks the current
cage." In the mate diagram of game 1 (White king b6, queen b7, Black king a8)
the cage is a7, a8, b7 and b8, but a8 carries the colour of the mated king's
square, so three squares are pale. Checked: so it is. The companion does not
say what that colour means.

**Captions that can mislead.** All checked against the author's graph or the
definitions:

| Place | Caption | Finding |
| --- | --- | --- |
| Game 1, move 1 | "Our king stands on the queen's rank, so there is no quarter cage yet." | The reason is that our king f2 stands inside the block between the queen g2 and the corner a8. With our king on h2 instead, also on the queen's rank, there is a valid quarter cage (the method then plays 2.1). |
| Game 1, move 6 | "The valid quarter cage now has 15 squares." | The number is that of the position after Qe6; the diagram shows the position before the move, with 18 squares shaded. |
| Game 2, move 7 | "it is now three files wide" | Likewise: after Qf4 three files; the diagram before the move shades four. |
| Introduction | "has no rank play or file play to choose" | The instructions define no such choice; a reader may look for it. |

Grok proposes wording for the first caption and one sentence at game 1, move
4: "Kd7 is one legal reply. Kf7 is also legal; the method document's complete
game meets it with Qh6 under 3.5."

**Coverage.** Shown: all four phases and all twelve rules; three preparing
moves in phase one; phase two before an existing target cage; both
inversions 3.2 and 3.3; a 3.4 move that creates the target cage; diagonal and
straight king steps in 4.1 and the detour around the cage; the king waiting
move 3.6. Thin or missing, most important first, each with a line from Grok's
program; all lines were replayed on the author's graph, move by move with the
rule of each White move, and all agree:

1. The longest defence. The longest game shown has 12 moves; the maximum is
   32, for example from White king a1, queen h3, Black king c2. From the
   starts of games 1 and 2 the longest lines have 19 and 15 moves; the games
   shown have 12 and 11.
2. Two Black replies that change White's next rule, from one position: game
   1, move 4 (see above).
3. Black's reply to 1.2 creates the quarter cage: White king b1, queen d7,
   Black king c3, 1. Qh3+ (1.2) Kb4 2. Qd3 (2.1). The method document has
   this example; the companion shows only 1.2 followed by 1.3.
4. A tied shrink: White king a1, queen b1, Black king d4, Qb3 or Qc2, both
   2.1. Also an example of the method document only.
5. The other 3.4 move played through: from the edge-file case, 1. Qc4 (3.3)
   Ka7 2. Qc6 (3.4) Kb8 3. Qd7 (3.5).
6. The king waiting move in game 2, move 5: the caption says "any square";
   the squares are c4, c5, d5, e4 and e5.

**Explanation.** Beside the captions above, Grok found no place where
companion and instructions explain a rule differently.

## Decisions after this review

The review itself changed nothing. No finding concerns the playing
instructions. Daniel approved the companion corrections on 2026-11-17, and
they are made:

- Game 1, move 1 gives the real reason: our king f2 stands inside the block
  between the queen g2 and the corner a8.
- Game 1, move 6 and game 2, move 7 say "after this move" and give the size
  before and after.
- The scope sentence no longer mentions rank play or file play.
- The introduction says that the mated king's square is light orange in a
  mating diagram.
- Game 1, move 5 names Black's other reply 4... Kf7 and White's answer Qh6
  under 3.5.
- Game 2, move 5 names the five waiting squares.
- Three short entry cases are added: Black's reply to 1.2 leaves a valid
  quarter cage (White king b1, queen d7, Black king c3); two moves make the
  smallest quarter cage (White king a1, queen b1, Black king d4); and the
  other 3.4 move of the edge-file case, 2. Qc6, with its diagram.
- The longest defence of 32 White moves from White king a1, queen h3, Black
  king c2 is shown as one diagram and the complete line with the rule of each
  White move.

The four new games are replayed against the current controller by the
illustrated games check, move by move with the rule of each White move.

The companion now shows the maximum of 32, and the KRK quarter-board
companion its maximum of 36. Daniel decided on 2026-11-17 that the longest
defence stays in the review packet, as an allowance. The packet builder
permits it in that section and its game only; the number of starts and the
mean stay hidden. A later reviewer of either method sees the maximum before
it measures.

## Frozen outputs

Outside the repository, in `/Users/claudecode/review-high-level/`:
`packets/kqk-knight-follow/` (packet and manifest),
`kqk-knight-follow/pre-run-check.txt`, `kqk-knight-follow/grok/frozen/`
(workspace with Grok's program `kqk_knight_follow.py`, the two result files
and four reports, Grok's session, the run stream and `SHA256SUMS`) and
`kqk-knight-follow/grok/comparison.json` (`8fbe8036…d8a3`).
