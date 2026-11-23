# Grok independent review of KRK half-board — 2026-11-11

A later review of the revised text exists:
[grok-krk-half-independent-2026-11-18.md](grok-krk-half-independent-2026-11-18.md).

Candidate instruction/author-source commit:
`0498b2a9596271c0e366bfe9ec96ed7ffc217f12`.
Author runtime source identity: `7c1dd36aae7de39c`.
Packet: built with `tools/prepare_independent_review.py --method krk-half
--ref HEAD --date 2026-11-11` from that commit; its manifest hashes were
verified before use. Initial inputs: `instructions.md` (`d3da5f0a…16cf`) and
`prompt.md` (`bcd74f9c…84c7`). The method text
(`docs/methods/krk-half-board-method.md`, `cb3c0754…5dd7`) is unchanged since
`e37aa56` and `src/krk/half.rs` since `41eaee7`. The later commit `7cba5bc`
changes KQK Knight Follow only, so both are unchanged at the current branch
tip.

Scope: the core method, from "Plan of play" up to, and not including,
"Optional Optimization". The optional axis switch (2.R0/2.F0) was not in the
packet and is not reviewed here. This is the first independent review of the
core since the mate trap rules (2.R4/2.F4 Check in king opposition, 2.R5/2.F5
Mate trap check) were integrated; `gemini-krk-half-board.md` covers the
earlier 47-move candidate.

Reviewer: Grok 4.7, effort high, web search off, sandbox `review`, the
round-three tool list, run as the separate macOS user `reviewer` on the iMac
in a fresh workspace. One session, three stages, each frozen read-only with
SHA-256 sums before the next began. All three stages ended normally; no
retry or resume message was needed. Coordinator: Claude Code. This file
summarises the frozen outputs; it is one independent AI review, not the
publication gate's second review and not human practice.

| Stage | Input added | Ran (UTC, 11 Nov) | Frozen files |
| --- | --- | --- | --- |
| 1 First reading and implementation | `prompt.md`, `instructions.md` | 21:23–22:26 | 59 |
| 2 Measurement | `02-measure.md` | 22:26–23:14 | 93 |
| 3 Author comparison | `03-compare.md`, `03-author-source.zip` | 23:14–23:51 | 177 |

## Isolation

Before launch, `reviewer` could not list `/Users/claudecode` or the
repository, Grok had no sessions, `grok memory clear --all` found nothing to
clear, no `reviewer` files were in `/tmp` or `/var/tmp`, earlier review
workspaces were empty, and a scan of everything `reviewer` can read found no
project text. Grok's stored sign-in had expired; Daniel signed in again as
`reviewer` before launch.

During the run Grok read only its workspace, its own session folder and one
bundled Grok skill note (long-running background tasks). Its `/tmp` files
(game traces, claim-check output, graph and repetition scratch,
`cmp-summary.json`, `cmp-states.jsonl`) were all written by Grok itself; they
are archived with the run. Grok's session ran out of context during stage
one and again later; each time Grok's own summary of its earlier work was
inserted by the session machinery. Its access records disclose this, state
that it re-ran its probes, games and claim check before writing counts down,
and list no other input or clarification.

After stage three, Grok's session state was archived, its memory cleared, its
`/tmp` files removed and the workspace deleted; the leftover-text scan was
clean. The frozen outputs (about 264 MB, mostly the 220 MB
`comparison-states.jsonl`) stay outside the repository in
`/Users/claudecode/review-krk-half/`.

Note of 2026-11-23: this folder was deleted on Daniel's request to free disk
space, after the review of 2026-11-18 replaced this one. See the
[record](../../decisions/superseded-review-runs-removed-2026-11-23.md).

## Results

**Measurement (stage two).** Grok's own implementation, written from the
instructions alone, mates from all 175,168 legal starts under every allowed
choice and Black reply: maximum 37 White moves, sum 3,178,612, mean
18.146077 (794653/43792). 313,240 White-to-move states, no cycle. No
stalemate, rook loss, instruction gap, method stop without mate,
continuation mismatch or (*) violation; no threefold claim (240 second
occurrences, no third) and no fifty-move claim. These figures equal the
author's. Longest line: White Ka1, Rc1 v Black Kb3, White to move
(`8/8/8/8/8/1k6/8/K1R5 w - - 0 1`), 37 moves. Its harness wrote the summary
and then stopped in its final print on a renamed variable (exit 1); Grok
recorded this and did not edit or rerun the hashed harness. The comparison
recomputed the same lengths.

**Comparison (stage three).** Verdict: complete equivalence with the
controller's core method (`krk_daniel --half`, optional switch off). 383,768
paired states (313,240 White, 70,528 Black), 642,752 successor memories, and
per-start lengths for all 175,168 starts: zero mismatches in candidate sets,
rule labels, Black replies, successor memories and L(s). Memory differs in
form only: at the 536 mating moves Grok stores "done" where the controller
keeps its rank or file state. Every core rule occurred in the walk; 2.R0 and
2.F0 occurred 0 times.

## Findings and main wording points

Grok found no failure in play from a legal start. Its points are wording it
had to resolve, none of which changed a move in the measured domain:

1. **1.0 "straight away … to the opposite empty edge line".** Grok read
   "straight away" as a direction: one rook move, perpendicular to the
   shared edge, onto the opposite edge (one square, as the (*) claims). Read
   as "immediately", every square of that edge would qualify. The controller
   agrees with the directional reading in all 48 positions where 1.0
   applies.
2. **2.R6/2.F6 King approach square "on our king's side".** The definition
   names Black's line but not where our king stands. Grok left the square
   undefined when our king is on the rook's line or on Black's side of it,
   so the rule does not apply there. The other reading (the side opposite
   Black, wherever our king is) was not implemented. Reached play showed no
   difference from the controller.
3. **Exit state "or at mate" v "then after any Black move".** Grok read "or
   at mate" as saying when the exit position is observed, not as permission
   for any rule to end the game: only 2.R4/2.F4 on the edge and step 3 of
   the mate trap state mate. No other rule mated in the measured domain.
4. **2.R0 and 2.F0 are named but not defined.** The numbering sentence in
   "How to play" names them; their definitions are in "Optional
   Optimization", which the packet leaves out. The same holds for a reader
   who stops at the core.
5. **"Proceed to phase two" with no half cage.** The general phase sentence
   sends the player to "the next phase", and there is none. Grok invented
   no move for it; the full measurement never reached it.
6. **(*) rule with a true condition and no move.** The review prompt calls
   this an instruction gap; the instructions say to use the first rule that
   supplies a candidate. No reached position put a (*) rule in that state.

Grok also noted that rule order makes rook evasion (2.R3/2.F3) apply before
the mate trap in 80 of 480 trap shapes it probed, e.g. White Kc1, Rb2 v
Black Ka3, White to move (`8/8/8/8/8/k7/1R6/2K5 w - - 0 1`). That is the
written order and the controller's.

Its usability predictions single out the King approach square (hardest
single calculation, to be recomputed every turn), the mate trap's remembered
branch and steps, 1.1's two cage depths, and swapping rank and file
(opposition on a file in rank play, on a rank in file play; c/f-files v
ranks 3/6) as the heaviest parts. It predicts that a player copies 1.1's
"or our king guards" into phase two, where it does not apply. They are
predictions, not human trial results.

## Follow-up for Daniel to decide

Nothing has been changed in the instructions or the controller. All points
are wording; none changes a move.

- **1.0.** Leave as is, or say the rook moves along its line, away from the
  shared edge, onto the opposite edge.
- **King approach square.** Leave as is, or state where our king must stand
  for the square to be defined.
- **Exit state.** Leave as is, or say that "or at mate" adds no permission
  to stop beyond the rules that state mate.
- **2.R0/2.F0.** Leave as is, or say in the numbering sentence that they
  belong to the optional optimization.
- **Phase two entry.** Leave as is, or note that a half cage always exists
  when phase one is left.
