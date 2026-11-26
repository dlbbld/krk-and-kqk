# Grok high-level review of KQK Knight Follow, second run — 2026-11-25

This is a high-level review as described in
[docs/high-level-review.md](../../docs/high-level-review.md): a development
check. It is **not** one of the two qualifying reviews of the publication
gate. Coordinator: Claude Code. This file summarises the frozen outputs.

Daniel requested this run on 2026-11-25, before the instruction-first review
that is still to come. It follows the
[first run of 2026-11-17](grok-kqk-knight-follow-high-level-review.md) and
the changes adopted since: one support mating square per corner
(2026-11-23), the merge of the two following rules into 3.4 Follow
(2026-11-24), and the corner mate of phase zero, the changed valid quarter
cage and the new phase two (2026-11-25).

Source commit of method, companion, request and builder:
`50e15d3b5c856102269f6ab6964eaf8acab80592` (branch `codex/post-0.8.0`).
Author runtime source identity: `c2ae5cb5aed561e8`, the identity of
development release 0.8.0.
Packet: built with `tools/prepare_high_level_review.py --method
kqk-knight-follow --ref HEAD --date 2026-11-25` from that commit; 37 files,
zip `168f4c14…b422`. The copy in the reviewer's workspace was checked against
the manifest before the start, and all 37 inputs are unchanged in the frozen
workspace. Inputs: `prompt.md` (`e682e189…8982`), `method.md`
(`986b0fe6…a851`), `companion/companion.md` (`cdea395f…5f6f`), 21 diagrams
and 13 annotated games.

Scope: the whole method document and the illustrated companion. The builder
removed the measured number of starts covered by the opening corner mate and
confirmed that no hidden figure remained: the number of starts, the mean, the
phase-zero count, and the maximum and mean of the earlier version. By the
allowance of 2026-11-17 the companion's longest-defence section stays in the
packet, so the reviewer saw the maximum of 31 and one longest line before it
measured. The reviewer received no program, test or result.

Reviewer: Grok 4.7 (the run stream names the model `grok-4.7-build`), effort
high, web search off, sandbox `review` with the network restricted, run as
the separate macOS user `reviewer` on the iMac in a fresh workspace and
session. One launch, 22:50–23:54 UTC (64 minutes), ended normally. The only
input was "Read prompt.md in this folder and follow it."; no resume message
and no clarification was sent. The folder was frozen read-only at 23:53:54
UTC: 100 files, all verified against `SHA256SUMS` (`0d05f714…820f`).

## Isolation

Before the launch, `reviewer` could not list `/Users/claudecode`, Grok's
memory had nothing to clear, earlier review workspaces were empty and
`reviewer` had no file in `/tmp`. Grok's session folder held only an empty
search index, which was removed. A scan for method content matched no file.
A scan for project names matched ten cache files of other tools, the same as
in earlier checks; none holds method content.

During the run every path in the run stream is inside the workspace, except
one bundled Grok skill note (long-running background tasks), Grok's own
session files and three files of its own in `/tmp`: a measurement log and
two companion-check scripts. The scripts are no longer in `/tmp`; their text
is in the frozen run stream. The only web addresses in the stream are the
SVG namespaces of the diagrams and two examples inside the skill note.
Grok's session ran out of context once; Grok's own summary of its earlier
work was inserted by the session machinery, and `access.md` discloses it.
`access.md` lists no other input.

After the freeze the reviewer's workspace, session and `/tmp` files were
removed from the `reviewer` account, once the frozen copies had been
verified against them.

## Comparison with the author's graph

The author's graph was exported from the source commit for this run
(`kqk_daniel --knight-follow graph`, `a58110db…d761`).
`tools/high_level_review_compare.py` compared Grok's `per-start.tsv`
(`c5ad8add…1fd5`) and `reached.tsv` (`622d3000…a94f`) with it. Result:
**moves and lengths agree; rule numbers agree.** No difference of any kind.

| Indicator | Author | Grok |
| --- | --- | --- |
| Starting positions | 144,508 | 144,508 |
| Starts that mate under every choice and reply | 144,508 | 144,508 |
| Maximum longest line | 31 | 31 |
| Mean longest line | 14.382788496 | 14.382788496 |
| Boards with White to move | 144,508 | 144,508 |
| Board–move pairs | 461,728 | 461,728 |
| Boards where a move has another rule number | — | 0 |

The longest line of every start is the same, the permitted moves on every
board are the same, and every move has the same rule number. The count of
(move, rule) pairs is equal for each of the 13 rules; rule 0.1 has 192.

Grok reports 400,076 states, 288,744 of them with White to move; the
author's graph has 195,172 nodes. The two programs count remembered states
differently; the difference was not examined, since boards, moves and
lengths agree.

Grok's other indicators: no failure, no instruction-gap result, no one-move
rule with no move or several, no move that ends the game under a rule that
requires a continuation, no threefold repetition, run complete.

As the procedure states, this comparison is by board. It does not show that
the instructions stand alone. The agreement on the maximum is not blind.

## Where the instructions were not enough (`text-gaps.md`)

**Needed help: none.** Grok states that the definitions, "How to follow the
instructions" and the playing instructions settled every move, and that it
used the examples and the companion only to test its program. This is Grok's
own statement; a high-level review cannot prove it.

**Contradictions: none.** Grok notes one example that can look like one. The
explanations say: "White king a1, queen c4, Black king a7; White to move,
already in phase three. 3.4 permits Qb5 or Qc6." As a starting position the
same board is in phase two, and 2.1 permits the same two moves. The example
says "already in phase three", so it is right as written.

**Open gaps: none in positions the method reaches.** Grok names two places
where the text gives no replacement if the named step could not be played:

- 4.1, our king on the support mating square's rank or file: "step along
  that line towards it". The diagonal case says what to do if the step would
  enter the cage; this case does not. Rechecked on the author's graph: 4.1
  is played from 480 states with such a shared line, and the step along the
  line enters the cage in none.
- 2.2, 3.5, 4.1 and 4.2 name "the" valid quarter cage or the target cage.
  No such rule is reached without that cage.

**Terms: one undefined.** "Attacked by Black's king" is used in 1.1, 1.2,
1.3 and 2.2 and has no definition; "square guarded by our king" has one.
Grok read it as a square next to Black's king, including diagonally, which
is the ordinary meaning, and the examples agree.

**Grok's wording proposals**, both marked by Grok as not needed for the
positions the method reaches:

- Definitions: "A square attacked by Black's king is a square next to
  Black's king, including diagonally."
- 4.1: a sentence for the step along the shared line, parallel to the one
  for the diagonal step.

**Statements of the explanations checked by Grok over all play**, and
rechecked on the author's graph:

- Phase one takes at most three White moves: holds (the most is three).
- Phase two takes at most three White moves: holds (the most is three).
- "2.2 is played at most twice in a game": holds.
- "2.2 gives a choice of two to five moves": holds in every state.
- 3.1 offers exactly one move: holds in all 416 states.
- After a king waiting move (3.5) and any Black reply the queen can move
  again: holds; no permitted line has two 3.5 moves in a row.

## Companion (`companion-review.md`)

**Correctness.** Grok replayed all 13 games: each of the 128 White moves is
permitted with the remembered state reached, every printed rule and phase is
the selecting one, every Black reply is legal, every game ends in mate. The
headers for rules covered and number of White moves are right. The lists of
other permitted moves and the statements about cages, sizes and Black's
replies that it checked are right. It read all 21 diagrams as SVG markup and
found positions, arrows, shading and rings as described, except the two
items below. It did not judge the rendered pictures by eye.

**Two items that can mislead.** Both checked against the companion files:

| Place | Text | Finding |
| --- | --- | --- |
| Overview, second picture | "No queen rule supplies a move. Ke1 waits outside the cage; after Black replies, the queen can follow again." | The picture shows White king e1, queen c2, Black king d4: the position after 4.Ke1 Kd4, where 3.4 supplies a queen move. The first sentence describes the position of the first picture. The companion says that overview pictures are checkpoints after Black's reply; the caption's first sentence still reads as a description of the picture above it. |
| Phase zero, corner-mate diagram | Legend: "Once the queen reaches its cage lock square, soft red rings mark that square and the king support mating square." | The diagram has the queen on d7, a queen cage lock square of a8, and shades the cage, but has no rings. The later phase-four diagrams have them. |

Grok proposes for the second overview caption: "Ke1 has stepped outside the
cage. Black has replied, and the queen can follow again."

**Longest defence.** Grok's own measurement gives the companion's start
(White king a1, queen h3, Black king c2) as one of 64 starts with the
maximum of 31, and the game shown as a longest line. Rechecked on the
author's graph: 64 starts; on move 1 Qh8 keeps the length as well as Qh1; on
move 2 Qh2 as well as Qg2; after 21.Qd5 Black's Kc8 as well as Kb6; after
22.Qc4 Kb7 as well as Ka5.

**Coverage.** Shown: all five phases and all thirteen rules; both
continuations of 1.2; a tied 2.1; 2.2 twice, the second time with Black's
king in the corner; a 2.1 move that creates the target cage; both
inversions; the two 3.4 moves from one position, one of which creates the
target cage, each played to mate; king waiting moves with their squares; the
diagonal and straight king steps of 4.1 and the detour around the cage; the
same position under 0.1 at the start and 4.2 later; the longest defence.
Thin or missing, most important first:

1. The other reply to 1.2, played to mate. The edge-line game describes
   1... Kd2 and plays only 1... Kb4. From White king b1, queen d7, Black
   king c3: 1. Qh3+ (1.2) Kd2 2. Qc8 (1.1) Kd1 3. Qc3 (2.1) Ke2 and then
   seven 3.4 moves, four king steps and 15. Qg2# (4.2).
2. A following move that enlarges the cage. From White king a1, queen b2,
   Black king d1, already in phase three: 1. Qc3 (3.4) takes the cage from
   14 to 18 squares; the line mates on move 14.
3. The stalemate trap is one sentence in the annotated PGN of the interior
   game and is in no diagram and not in the companion text: before 8. Qg4
   (White king e4, queen f4, Black king h1), Qf2 and Qg3 would stalemate.
4. A building move to a square next to both kings: White king a1, queen b1,
   Black king a3, where 1.1 permits Qb2+.

Both lines were replayed on the author's graph, move by move with the rule
of each White move, and agree; the two cage sizes, the two stalemates and
the permitted moves of item 4 (Qb2+ and Qc2, both 1.1) were rechecked too.
One remark of the coordinator on item 3: as a starting position that board
is in phase two and 2.2 permits Qd2, Qg4 and Qg5. Rule 3.1 selects Qg4 only
inside the game, so an illustration has to show it there.

**Explanation.** Grok found no place where companion and method document
explain a rule differently. Besides the overview caption it names two
captions and marks its remarks as predictions about readers:

- Complete game, move 7: "The valid cage changes corner from h8 to a8." A
  reader may take a corner change as something any phase-three queen move
  can do. The inversions change the corner; 3.4 keeps it. Proposed addition:
  "Inversion may change the corner. A following move of 3.4 keeps it."
- Longest defence: "this game takes at every turn the permitted White move
  and the Black reply that make the game longest" can be read as saying that
  no other choice keeps the length. Proposed addition: "Where two choices
  both keep this length, the game plays one of them."

## Decisions after this review

The review itself changed nothing. No finding shows a wrong, missing or
undetermined move.

Daniel approved the definition on 2026-11-26, before the instruction-first
review, and it is made: "**Square attacked by Black's king.** A square next
to Black's king, including diagonally.", placed after "Square guarded by our
king" and written in the same form. The sentence for 4.1 is not adopted.
Instead Daniel removed the clause "staying outside the valid quarter cage"
from the first sentence of 4.1 on the same day, so the step along the shared
line carries no condition that could fail. No permitted move changes. See
the
[adoption record](../../decisions/kqk-knight-follow-wording-after-grok-2026-11-26.md).

Daniel asked on the same day to update the companion for the findings, and
it is done:

- The second overview caption now reads: "No queen rule supplied a move, so
  Ke1 waited outside the cage. Black has replied, and the queen can follow
  again."
- The corner-mate diagram stays without rings. The legend now says that the
  diagram of a mating move has no target rings, whether it shows the
  position before or after the move.
- Game 1, move 7 and the longest defence carry the two added sentences, in
  slightly shorter wording than Grok's.
- Five short entry cases are added. The first shows a building move to a square
  next to both kings (White king c6, queen d2, Black king c8: 1. Qd7+ Kb8 2. Qb7#).
  The next two show both cage outcomes after 1. Qh3+ from White king b1,
  queen d7, Black king c3. Kb4, Kc4 and Kd4 each complete the cage. Kd2 leaves none.
  The examples follow 1... Kb4 and 1... Kd2 to mate. The other cases show the
  corner finish 3.1 with the two stalemating squares (White king e4, queen
  e3, Black king g2: 1. Qf4 Kh1 2. Qg4) and a following move that enlarges
  the cage (White king e8, queen c4, Black king b6: 1. Qd5, 15 to 16
  squares). The lines differ from Grok's proposals where a shorter game
  shows the same point.

One thing the review made visible: the packet holds all 13 annotated games
of the collection, while the companion showed four of them. Grok's coverage
table therefore credited the companion with games a reader of the companion
did not see, for example 3.1 and 3.2.

## Frozen outputs

Outside the repository, in `/Users/claudecode/review-high-level/`:
`packets/kqk-knight-follow-2026-11-25/` (packet and manifest) and
`kqk-knight-follow-2026-11-25/` with `pre-run-check.txt`,
`after-run-check.txt`, `author-graph.tsv`, `grok/frozen/` (workspace with
Grok's program `kqk_knight_follow.py`, the two result files and four
reports, Grok's session, the run stream and `SHA256SUMS`),
`grok/comparison.json` (`4413350c…302e`),
`grok-after-run-archive/reviewer-tmp.tgz` and `coordinator-check/` (the
recheck on the author's graph and the audit of the run stream, each with its
output).
