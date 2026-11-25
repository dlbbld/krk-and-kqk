# Grok independent review of KRK quarter-board — 2026-11-12

A later review of the revised text exists:
[grok-krk-quarter-independent-2026-11-18.md](grok-krk-quarter-independent-2026-11-18.md).

Candidate instruction/author-source commit:
`bed7fb26f9edfd3ac9c4d9cfdd4bf9893a359b14`.
Author runtime source identity: `f6a62cf03f7761a9`.
Packet: built with `tools/prepare_independent_review.py --method krk-quarter
--ref HEAD --date 2026-11-12` from that commit; its manifest hashes were
verified before use. Initial inputs: `instructions.md` (`c5fbff0d…3565`) and
`prompt.md` (`6922b10c…661e`). The method text is
`docs/methods/krk-quarter-board-method.md` (`ce10d9f7…931c`), last changed in
`f956521`.

Scope: the method from "Plan of play" up to, and not including,
"Explanations". Explanations, example games, author code, tests, history and
earlier measurements were not in the packet.

Reviewer: Grok 4.7, effort high, web search off, sandbox `review`, the
round-three tool list, run as the separate macOS user `reviewer` on the iMac
in a fresh workspace. One session, three stages, each frozen read-only with
SHA-256 sums before the next began. All three stages ended normally; no
retry or resume message was sent. Coordinator: Claude Code. This file
summarises the frozen outputs; it is one independent AI review, not the
publication gate's second review and not human practice.

| Stage | Input added | Ran (UTC) | Frozen files |
| --- | --- | --- | --- |
| 1 First reading and implementation | `prompt.md`, `instructions.md` | 12 Nov 21:15–22:36 | 68 |
| 2 Measurement | `02-measure.md` | 12 Nov 22:36 – 13 Nov 00:10 | 108 |
| 3 Author comparison | `03-compare.md`, `03-author-source.zip` | 13 Nov 00:10–00:37 | 187 |

## Isolation

Before launch, `reviewer` could not list `/Users/claudecode` or the
repository, Grok had no session folders, `grok memory clear --all` found
nothing to clear, no `reviewer` files were in `/tmp` or `/var/tmp`, earlier
review workspaces were empty, and a scan of everything `reviewer` can read
found no project text. Grok's stored sign-in was refreshed by the pre-run
check; no new sign-in was needed.

During the run Grok's tool calls named only its workspace, its own session
folder, one bundled Grok skill note (long-running background tasks) and its
own `/tmp` files: pilot scripts, the compiled repetition scanner, the
measurement graph, and in stage three the author graph it dumped from the
built author binary. An attempt to list the parent folder
`/Users/reviewer/krk-quarter` was refused. Grok's session ran out of context
during every stage; each time Grok's own summary of its earlier work was
inserted by the session machinery. Its access records disclose this, state
that it re-read both inputs and re-ran its checks before writing stage one's
files, and list no other input or clarification. One model response broke
off with a network error in stage one (21:42 UTC) and was retried
automatically by the CLI.

After stage three, Grok's `/tmp` files and session state were archived, its
memory cleared, its `/tmp` files removed and the workspace deleted; the
leftover-text scan was clean. All three freezes verify against their
SHA-256 sums. The frozen outputs (about 1.8 GB, mostly the 1.87 GB
`comparison-states.jsonl`) stay outside the repository in
`/Users/claudecode/review-krk-quarter/`.

Note of 2026-11-23: this folder was deleted on Daniel's request to free disk
space, after the review of 2026-11-18 replaced this one. See the
[record](../../decisions/superseded-review-runs-removed-2026-11-23.md).

## Results

**Measurement (stage two).** Grok's own implementation (Python, 2,193 lines,
written from the instructions alone, python-chess for legality only) mates
from all 175,168 legal starts under every allowed choice and Black reply:
maximum 36 White moves, sum 4,385,816, mean 25.037769 (548227/21896).
452,988 states including the half-move clock, 288,380 distinct selector
calls. No stalemate, rook loss, instruction gap, illegal instructed move,
false mate claim, continuation mismatch or (*) violation; no fifty-move
claim and no threefold claim (no position occurs more than twice on any
line). These figures equal the author's; the coordinator re-ran
`krk_daniel --quarter audit` at the candidate commit and got the same
count, maximum, mean and longest start. Longest line: White Kb1, Rd3 v
Black Ke1, White to move (`8/8/8/8/8/3R4/8/1K2k3 w - - 0 1`), 36 moves.

Grok measured the one reading it had implemented. It did not build a second
selector for its alternative readings; they are listed below.

**Comparison (stage three).** Verdict: complete equivalence with the
controller (`krk_daniel --quarter`). 288,380 paired White states, 670,712
Black reply sets, 3,398,568 successor memories, and per-start lengths for
all 175,168 starts: zero mismatches in candidate sets, rule labels, Black
replies, successor control state and L(s). All 176,672 author nodes were
visited. Memory differs in form only: Grok stores the continuation and the
fixed finishing targets, the controller recomputes the phase and the targets
on an ordinary turn. Every rule occurred in the walk, from 1.2 (120,536
states) down to 5.R1, 5.R2, 5.F1 and 5.F2 (16 each).

Grok also names three branches in `src/krk/quarter.rs` that the reached
positions never enter, where its selector and the controller would differ:
a 3.3 whose condition holds but no king step qualifies (controller returns
no move, Grok goes on to 3.4), a 5.R1/5.F1 after the wait that cannot mate
(controller tries only the mate, Grok would try the wait again), and a
4.R5/4.F5 with the king already on the final king target (both return no
move). None was reached from a legal start.

## Findings and main wording points

Grok found no failure in play from a legal start. Its one deep-red item is
on an illegal input: White Ka3, Rb1 v Black Ka1 with White to move
(`8/8/8/8/8/K7/8/kR6 w - - 0 1`), where Black is already in check. There
1.1's three-move sequence mates on its first move (Rc1) although the text
says to wait for Black's reply. The position is outside the 175,168 legal
starts.

Its wording points are readings it had to settle; none changed a move in
the measured domain:

1. **2.4 "one square perpendicular".** The sentence allows two rook moves,
   one to each side, and does not say so. Example: White Kd2, Rd1 v Black
   Kd7 (`8/3k4/8/8/8/8/3K4/3R4 w - - 0 1`), file play: Rc1 or Re1. Grok
   returned both, relying on "If it supplies several candidates, any may be
   chosen"; the controller returns both as well. The other reading it
   records is that the missing choice word leaves the move undetermined.
2. **Target cage.** The definition has two sentences: the pieces stand on
   their final targets, and Black's king is confined to two edge squares.
   Grok tested both to decide between phase four and phase five. Reading
   the second sentence as a description only would enter phase five on the
   pieces alone. In reached play the two always held together.
3. **(*) rule with a true condition and no move.** For 3.3, 4.R4/4.F4 and
   5.R1/5.F1 Grok went on to the next rule; the other reading stops with an
   instruction gap. No reached position put a (*) rule in that state.
4. **3.3 "keeping the rook guarded".** Grok required the king to guard the
   rook before and after the step; the other reading tests the destination
   only. Not separated in play.
5. **3.4 "orthogonally".** Grok read it as the direction of the king's
   step; the other reading asks for a square orthogonally next to the rook.
   Not separated in the positions it checked.
6. **4.R2/4.F2 "towards the black king".** Read as a direction; Grok argues
   that on a one-line cage the squares before the final rook target are all
   towards Black, so the second test filters nothing.
7. **Finishing targets in phase five.** "While building the target cage"
   could be read as phase four only, but 5.R1/5.F1 need the target corner.
   Grok kept the targets through phase five.
8. **1.2 with a valid cage already present.** Grok read "creates a valid
   quarter cage" as "a valid cage exists after the move", so 1.2 applies
   even when one exists before it.

Its usability predictions single out phase three as the heaviest
bookkeeping (count the cage, compare it after each guarded rook move, hold
the two-move 3.2 across Black's reply), the four fixed finishing facts in
phase four, and remembering which rule is live after many replies. It
predicts that two careful players choose different 1.4 moves, that a player
re-enters phase five from scratch after the 5.R2/5.F2 wait instead of
playing the named mate, and that the b/g-file v c/f-file count in the
stalemate trap is the step most often miscounted. They are predictions, not
human trial results.

## Follow-up for Daniel to decide

Nothing has been changed in the instructions or the controller. All points
are wording; none changes a move.

- **2.4.** Leave as is, or say that either side is allowed.
- **Target cage.** Leave as is, or say whether the confinement sentence is
  part of the test for entering phase five.
- **(*) rules.** Leave as is, or say what a player does when a starred
  rule's condition holds and its move cannot be played.
- **3.3 and 3.4.** Leave as is, or say when the rook must be guarded in 3.3
  and what "orthogonally" refers to in 3.4.
- **Phase five targets.** Leave as is, or say the finishing targets stay
  fixed until mate.
