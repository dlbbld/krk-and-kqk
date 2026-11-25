# Grok high-level review of KRK quarter-board — 2026-11-16

This is a high-level review as described in
[docs/high-level-review.md](../../docs/high-level-review.md): a development
check. It is **not** one of the two qualifying reviews of the publication
gate, and it is not human practice. Coordinator: Claude Code. This file
summarises the frozen outputs. The earlier instruction-first review of this
method by Grok is a separate record:
[grok-krk-quarter-board-review.md](grok-krk-quarter-board-review.md).

Source commit of method, companion, request and builder:
`2c262584c267137d523861a049274e1db27f4564`.
Author runtime source identity: `e5b9fdf83240b99e`.
Packet: built with `tools/prepare_high_level_review.py --method krk-quarter
--ref HEAD --date 2026-11-16` from that commit; 56 files, zip
`f6b1516a…92d3`. The copy in the reviewer's workspace was checked against the
manifest before the start. Inputs: `prompt.md` (`bf4f2deb…38c2`),
`method.md` (`39d418fd…8e9f`), `companion/companion.md` (`a9f39b72…8780`),
45 diagrams and 8 annotated games.

Scope: the whole method document and the illustrated companion. Removed
before the reviewer saw it: the section "Verification and scope". The builder
confirmed that no measured figure remained: the number of starts, the
maximum, the mean, and the figures of earlier variants. The bounds per phase
in the explanations ("at most 30 White moves" and the like) and the bound of
50 White moves in the introduction stayed in the packet, as the corresponding
lines did for KRK half-board. The reviewer received no program, test or
result.

Reviewer: Grok 4.7 (the run stream names the model `grok-4.7-build`), effort
high, web search off, sandbox `review` with the network restricted, run as
the separate macOS user `reviewer` on the iMac in a fresh workspace and
session. One launch, 21:59–23:31 UTC (91 minutes), ended normally. The only
input was "Read prompt.md in this folder and follow it."; no resume message
and no clarification was sent. The folder was frozen read-only at 23:31:14
UTC: 137 files, all verified against `SHA256SUMS` (`39056046…a33e`).

## Isolation

Before the launch, `reviewer` could not list `/Users/claudecode`, Grok had no
session folders, its memory had nothing to clear, and earlier review
workspaces were empty. A scan for project terms matched nine files; none
holds method content (folder names of empty Gemini workspaces, and random
letter runs in tool caches). The four temporary files of `reviewer` were
system files.

During the run Grok's tool calls named only its workspace, one bundled Grok
skill note (long-running background tasks) and helper files of its own in
`/tmp` (`krk_section.py`, `check_companion.py`, `krk_threefold.c` with its
binary, `krk-measure.log`, a folder `krk-smoke` and three small test files).
The coordinator's own temporary folder is closed to `reviewer`. Grok's
session ran out of context twice; Grok's own summary of its earlier work was
inserted by the session machinery, and `access.md` discloses it. `access.md`
lists no other input.

## Comparison with the author's graph

Grok's `per-start.tsv` (`af2a1dd2…e4ac`) and `reached.tsv` (`6d3bc7e0…dd61`)
were compared with `target/live/graphs/krk-quarter.tsv`.

**Result: on every legal starting position, moves and lengths agree.** Grok
also examined 48,776 positions that are not legal, and all its failures are
there.

| Indicator | Author | Grok, legal starts | Grok, as reported |
| --- | --- | --- | --- |
| Starting positions | 175,168 | 175,168 | 223,944 |
| Starts that mate under every choice and reply | 175,168 | 175,168 | 222,848 |
| Maximum longest line | 36 | 36 | 36 |
| Mean longest line | 24.908864633 | 24.908864633 | 25.124299971 |
| Boards with White to move | 175,168 | 175,168 | 223,944 |
| Board–move pairs | 508,056 | 508,056 | 641,440 |

**The extra starts.** Grok counted as legal every placement with the kings
not adjacent. In 48,776 of them the rook gives check to Black's king although
White is to move; such a position cannot occur. Example: White king b8, rook
d8, Black king f8. The request says "every legal position"; the error is
Grok's. All 175,168 legal starts are in Grok's files, and no legal start is
missing.

On the 175,168 legal starts, checked by the coordinator from Grok's files:
the longest line of every start is the same as the author's, the moves
permitted at every start are the same, and the set of permitted moves on
every board is the same. No legal start fails in Grok's files.

**What the comparison program printed.** `tools/high_level_review_compare.py`
ended with "MOVES OR LENGTHS DIFFER" and three kinds of difference:

- 48,776 starts and 48,776 boards only in the review: the illegal positions
  above.
- "Permitted moves differ" on 24 boards. This is an error of the comparison
  program, not a difference of play. On these boards the author's graph has
  one and the same move under two labels (`1.1` and `Quick`), and the program
  compares lists, so it counts that move twice: for White king a3, rook c8,
  Black king a1 it prints `c8c1 c8c1` against `c8c1`. Compared as sets, the
  moves are equal on all 175,168 boards. The program was not changed.

**Rule numbers.** They agree for every rule of phases one to five except one
label. The author's program labels the second and third move of the corner
mating task `Quick mating task`; Grok numbers them `1.1` or `2.1`, after the
rule that started the task, as the request asks for the moves of one rule.
This concerns 104 (move, rule) pairs on 104 boards, and nothing else differs.
For every other rule the count of pairs on the legal boards is equal.

Grok reports 344,928 states; the author's graph has 176,672 nodes. The
numbers are not comparable: Grok's count includes the illegal starts and
counts the positions with Black to move.

As the procedure states, this comparison is by board. It does not show that
the instructions stand alone.

## Where the instructions were not enough (`text-gaps.md`)

**Needed help: one point.** 4.R4 and 4.F4 do not name the piece that moves
and do not say "one square": "If our king is on the king cage lock square's
rank, move along that rank towards the king cage lock square." Grok concluded
from the second item (a diagonal step, which a rook cannot make) that our
king moves, and found this confirmed in the explanations: "4.R4 plays Ka2"
(White king a1, rook b2, Black king c1). Grok proposes to name the king and
to say one square. This is a wording question for Daniel; no instruction was
changed.

Grok states that no passage of the companion was needed to choose a move.
This is Grok's own statement; a high-level review cannot prove it.

**Contradictions and gaps reported by Grok that concern only illegal
positions.** Checked by the coordinator: every witness below has Black's king
in check with White to move, and none of these cases occurs from a legal
start.

| Grok's finding | Grok's witness | Affected starts, all illegal |
| --- | --- | --- |
| 2.3 names no move when king and rook share neither rank nor file | White king b1, rook a2, Black king d2 | 840 |
| The corner mating task's single mating move names the rook's own square | White king c1, rook a3, Black king a1 | 48 |
| 1.4 has no destination | White king a1, rook h1, Black king g1 | 200 |
| 1.3's only move stalemates | White king c2, rook a2, Black king a1 | 8 |
| The first move of the three-move manoeuvre already mates, against the note "exactly one legal reply" | White king c1, rook a2, Black king a1 | 8 |
| A 1.4 move mates | White king c2, rook a4, Black king a1 | 40 |

In the author's graph the only mating moves are those of 1.1, of the corner
mating task's last step and of 5.R1, 5.F1, 5.R2 and 5.F2. The statement in
the introduction, mate from any legal position, is therefore not contradicted.

**Open gaps never reached in play.** Grok lists sentences that would name no
square in positions that never occur: 4.R4 and 4.F4 with our king already on
the king cage lock square, or without a valid quarter cage; step 2 of 3.2 and
step 2 of the corner mating task when "towards" or "farther" has no
direction. Grok's program returns a labelled gap there and never met one.

**Terms.**

- "Quick": the companion's games label the second and third move of the
  corner mating task `Quick`. The method document has no such name. See the
  companion section.
- "Attacks" in 3.3 is not defined; Grok read it in the ordinary chess sense.
- The step labels `3.2(2)`, `5.R2(2)` and `5.F2(2)` are consistent once read
  as steps.

**Errors in Grok's report**, found by the coordinator:

- The count of legal starts, and with it every count in `measurement.md`,
  the mean, and the statement that the instructions do not mate from every
  legal start.
- The longest line that Grok prints starts from an illegal position (White
  king b8, rook d6, Black king d8: the rook gives check). The maximum of 36
  is nevertheless right on the legal starts.
- The numbers of starts with several permitted moves include illegal starts.
  On the legal starts, from the author's graph: 1.4 at 73,240 starts, 1.2 at
  22,640, 1.3 at 6,792, 3.4 at 1,600, 2.3 at 1,080, 2.2 at 904.

## Companion (`companion-review.md`)

The short entry cases are named here by the last part of their game file's
name: c1 (the entry case for 1.1), b1 (2.1), b3 and b4 (2.3).

**Correctness.** Grok replayed all eight games: every White move is permitted
with the remembered state reached, every Black reply is legal, every game
ends in mate, and the move counts are right. Every printed rule is the
selecting rule, except the label `Quick` on four moves (game c1, moves 2 and
3, started by 1.1; game b1, moves 2 and 3, started by 2.1). Grok read all 45
diagrams as SVG markup and found positions, arrows and rings correct. It did
not judge the rendered pictures by eye.

**Captions that show one of several permitted moves as if it were the rule.**
Checked against the author's graph:

| Game | Move | Caption says | Permitted moves |
| --- | --- | --- | --- |
| 1 (rank) | 1. Rb5+ (1.4) | "Rb5+ reaches the adjacent b-file." | Ra5, Rb5, Rc4, Rc3 |
| 1 (rank) | 2. Rb4 (1.2) | restates 1.2, one arrow | Rb4, Rb3 |
| 2 (file) | 1. Rd1 (1.3) | "Rd1 connects the pieces." | Rd1, Rd2, Rd3 |

The companion already names the other move for 2.3 (game b3) and for 3.4.
Grok proposes the same short addition for these three captions.

**Diagram.** The introduction says "Pale shading marks the current cage."
The diagram of game b1 (White king a3, rook b2, Black king a1) has no
shading, although its caption speaks of the quarter cage of two times two
squares. Checked: the file has no shading. Grok proposes to shade the four
squares or to say that only valid quarter cages are shaded.

**Not confirmed.** Grok calls the caption of 3.3 (game 1, move 7; game 2,
move 5) misleading: "Black attacks the king shrink target next to our king",
while both king shrink targets are attacked. Checked: only one of the two is
next to our king (d3 with our king on c3 in game 1; c4 in game 2), and the
caption speaks of that one. The caption is correct.

**Coverage.** Shown: all five phases and every rule from 1.1 to 5.F2, rank
and file play in phases four and five, the pending rook step of 3.2, the
fixed lock squares of phase four, skipping phase three, both directions of
2.3, both moves of 3.4, the three-move corner mating task on a rank and on a
file, and the mates of 5.R1, 5.F1, 5.R2 and 5.F2. Thin or missing, most
important first; the positions were checked against the author's graph:

1. The longest defence. The longest game shown has 19 moves; the maximum is
   36. From the starts of games 1 and 2 the longest lines have 24 and 20
   moves; the games shown have 19 and 17.
2. Tied White moves in the three captions of the table above.
3. The other direction of 2.3 from the start of game b3 (White king c2, rook
   d2, Black king a1): 1. Rd3 (2.3) Ka2 2. Rb3 (2.2) Ka1 3. Ra3# (5.F1).
4. The corner mating task's single mating move: White king a3, rook d5,
   Black king a1, 1. Rd1# (1.1). The method document has this example; the
   companion shows only the three-move manoeuvre.

Grok's first coverage point (starts that fail) and its last (a 1.4 move that
mates) concern only illegal positions.

**Explanation.** Beside the points above: the rule map gives `3.2(2)`,
`5.R2(2)` and `5.F2(2)` rows of their own, which can be read as further rule
numbers; Grok proposes "step 2 of 3.2". "Black's only reply is into the
corner" is true where it is printed; Grok proposes "In this position …".
Grok found no place where companion and instructions describe the ordinary
course of play differently.

## Decisions after this review

The review itself changed nothing. On 2026-11-17 Daniel decided, and commit
`f3d1549` with its follow-up carries it out
([adoption record](../../decisions/manoeuvre-step-names-2026-11-17.md)):

- 4.R4 and 4.F4 name our king and say one square.
- Every manoeuvre step has a name, in KRK quarter-board and in KRK
  half-board. The steps of the corner manoeuvre are Prepare corner push,
  Corner push and Rank mate or File mate. The program prints them as
  1.1(1)-1.1(3) and 2.1(1)-2.1(3); the label `Quick` is gone.
- The three captions name the other permitted moves, the diagram of the entry
  case for 2.1 shades the invalid quarter cage, and the companion adds the
  single mating move and the longest defence.
- The comparison program compares moves as sets.
- The games of the three article methods are pinned to the commit that holds
  the changed program.

No permitted move changed. This review covers the text of commit `2c26258`.
Compared with the program after these changes, Grok's result files,
restricted to the 175,168 legal starts, agree in moves and lengths, and every
rule number agrees (`comparison-after-changes.json`).

At the time of the review the companion and its games named source commit
`93b68a6` and runtime source identity `37070183f472de43`, while the program's
identity at the packet's commit was `e5b9fdf83240b99e`. Grok saw that line
and did not follow it.

## Frozen outputs

Outside the repository, in `/Users/claudecode/review-high-level/`:
`packets/krk-quarter/` (packet and manifest), `krk-quarter/pre-run-check.txt`,
`krk-quarter/grok/frozen/` (workspace with Grok's program `krk_method.py`,
the two result files and four reports, Grok's session, the run stream and
`SHA256SUMS`), `krk-quarter/grok/comparison.json` (`7e795920…d1ac`) and
`krk-quarter/grok/comparison-after-changes.json`.
