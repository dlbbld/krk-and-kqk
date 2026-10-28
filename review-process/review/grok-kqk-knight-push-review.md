# Grok independent review of KQK Knight Push — 2026-10-28

Candidate instruction/author-source commit:
`852249f4d8c554235ba9792696364fbcff8d6587`.
Author runtime source identity: `1785c5ee1ee72bd7`.
Packet: the frozen standalone packet in
`decisions/evidence/knight-push-overall-review-2026-10-28/review-packet/`;
its manifest hashes were verified before use.

Reviewer: Grok 4.7, effort high, web search off, sandbox `review`, the
round-three tool list, run as the separate macOS user `reviewer` on the iMac
in a fresh workspace. One session, three stages, each frozen read-only with
SHA-256 sums before the next began. All three stages ended normally; no
retry or resume message was needed. Coordinator: Claude Code. This file
summarises the frozen outputs; it is one independent AI review, not the
publication gate's second review and not human practice.

| Stage | Input added | Ran (UTC) | Frozen files |
| --- | --- | --- | --- |
| 1 First reading and implementation | `prompt.md`, `instructions.md` | 11:07–12:07 | 73 |
| 2 Measurement | `02-measure.md` | 12:07–12:58 | — |
| 3 Author comparison | `03-compare.md`, `03-author-source.zip` | 12:58–13:27 | 184 |

## Isolation

Before launch, `reviewer` could not list `/Users/claudecode` or the
repository, Grok's sessions and memory traces were empty, memory was cleared
again, no `reviewer` files were in `/tmp`, and no project text was found in
anything `reviewer` can read. During the run Grok read only its workspace,
its own session folder, Grok's bundled skill notes and the installed
python-chess source. Its `/tmp` files (`games_intro.md`, `games_body.md`,
`measure_tail.py`) were created and deleted by Grok itself. Three older
coordinator files in `/tmp` with commit and source-file hashes were never
accessed; they have been moved out of the shared `/tmp`. Grok disclosed one
context compaction in stage one and continued from its own condensed notes.

After stage three, Grok's session state was archived, its memory cleared and
the workspace removed. The frozen outputs (about 800 MB, mostly the 724 MB
`comparison-states.jsonl`) stay outside the repository in
`/Users/claudecode/review-knight-push/`.

## Results

**Measurement (stage two).** Grok's own implementation, written from the
instructions alone, mates from all 144,508 legal starts under every allowed
choice and Black reply: maximum 30 White moves, sum 1,877,140, mean
12.989869072992498. No failures, instruction gaps, continuation mismatches
or (*) violations on FR1, FF1, FR3, FF3 or M2. These figures equal the
author's.

**Comparison (stage three).** 411,924 paired states (287,616 White), 629,256
Black reply sets and 2,013,328 successor memories. Candidate moves, rule
names, Black replies, next move sets and per-start lengths agree everywhere
(`behavior_mismatch_counts` empty). Grok refuses "complete equivalence"
because remembered continuations differ in form on 8,808 White states, and
direction memory on 1,656:

- **C3** — text: "continue with C1". The controller stores `BuildCage`,
  which rechecks phase one's entry. No reached reply after C3 creates a
  cage, so the moves never differ.
- **FR1/FF1** — text: after Black's move, M1 if there is a final cage,
  otherwise FR1/FF1. The controller decides before Black's reply. No reached
  reply changes the answer.
- **Mate phase** — the controller keeps no rank/file direction in phase
  four; Grok's memory does. Representation only.
- C2's two branches both occur (3,656 resume C1, 256 enter phase two) and
  match the controller's recheck.

## Main wording points

All three arise only in positions Grok forced into phase three; none is
reached when the method is followed from a legal start.

1. **Waiting move target off the board.** "The waiting move target is the
   opposite one" has no square when the queen stands on the edge on that
   side. Grok treats FR4/FF4 as an instruction gap there (1,824 each in a
   forced phase-three census). Codex's overall review raised the same
   boundary.
2. **(*) on FR3/FF3 with no legal move.** The condition can hold when no
   inversion square exists. Grok records a failed claim and continues. The
   existing (*) note already limits the claim to positions reached by
   following the method.
3. **"Keeping a queen quarter cage with the same corner" without a cage.**
   Grok reads FR2/FF2's condition as false and continues; another reader
   might stop there. In reached play phase three always has a cage.

Grok found clear on a first reading: FR1/FF1 test the final cage after
Black and FR2/FF2 after White; equal spans permit either direction; C1
keeps every safe cage-building move and A1 every smallest same-corner cage;
only C1, A1 and M2 may deliver mate.

Its usability predictions single out C1 (many safe cage-building queen
moves to list) and recognising the cage among four corner rectangles as the
heaviest steps. They are predictions, not human trial results.

## Follow-up

Updated after Daniel's decisions on 2026-10-28.

- **Controller alignment (no rule change), done in `3c01db4`.** C3 now
  continues with C1 without rechecking phase one, and FR1/FF1 decide M1
  versus FR1/FF1 after Black's reply, matching the text literally. No
  reached move changed: 144,508 of 144,508 starts mate, maximum 30, mean
  12.99; all 33 live checks pass.
- **Wording point 1, resolved in `59c8de9`.** This review first suggested a
  note that the waiting move target always exists when phase three's rules
  are used. That was wrong: as the
  [follow-up assessment](grok-knight-push-follow-up-assessment.md) shows,
  Ka1/Qb1 against Kd2 enters file play and uses FF3 while the queen is still
  on an edge. The adopted definition instead covers only a queen on neither
  an edge rank nor an edge file, with the note "When the queen is on an edge
  rank or file, this term is not used in play." Checked on the full graph:
  FR4, FR5, FF4 and FF5 are used in 18,280 decisions, never with the queen
  on an edge.
- **Wording points 2 and 3, unchanged.** The (*) note already limits FR3/FF3's
  one-move claim to positions reached by following the method, and phase
  three's entry requires a queen quarter cage, which reached play keeps.
