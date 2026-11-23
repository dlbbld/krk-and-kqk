# Grok independent review of KQK Knight Follow — 2026-11-01

A later review of the revised text exists:
[grok-kqk-knight-follow-independent-2026-11-18.md](grok-kqk-knight-follow-independent-2026-11-18.md).

Candidate instruction/author-source commit:
`abb98bab61f2f0719cc9711bca6a7e9a40153d52`.
Author runtime source identity: `c3c95484962c1848`.
Packet: built with `tools/prepare_independent_review.py --method
kqk-knight-follow --date 2026-11-01` from that commit; its manifest hashes
were verified before use. Initial inputs: `instructions.md`
(`c2837ab6…6da0`) and `prompt.md` (`0fc69fef…5c0f`). Later commits up to
`6255fe1` change only `README.md`, so the reviewed method text and source are
unchanged at the current branch tip.

Reviewer: Grok 4.7, effort high, web search off, sandbox `review`, the
round-three tool list, run as the separate macOS user `reviewer` on the iMac
in a fresh workspace. One session, three stages, each frozen read-only with
SHA-256 sums before the next began. All three stages ended normally; no
retry or resume message was needed. Coordinator: Claude Code. This file
summarises the frozen outputs; it is one independent AI review, not the
publication gate's second review and not human practice.

| Stage | Input added | Ran (UTC) | Frozen files |
| --- | --- | --- | --- |
| 1 First reading and implementation | `prompt.md`, `instructions.md` | 00:27–01:15 | 65 |
| 2 Measurement | `02-measure.md` | 01:15–01:59 | 97 |
| 3 Author comparison | `03-compare.md`, `03-author-source.zip` | 01:59–02:32 | 172 |

## Isolation

Before launch, `reviewer` could not list `/Users/claudecode` or the
repository, Grok had no sessions, `grok memory clear --all` found nothing to
clear, no `reviewer` files were in `/tmp` or `/var/tmp`, and a scan of
everything `reviewer` can read found no project text. During the run Grok
read only its workspace, its own session folder, one bundled Grok skill note
(long-running background tasks) and the installed python-chess source. Its
`/tmp` files (`game_A.md`–`game_E.md`, `cmp.md`, `cmp-summary.json`,
`cmp-states.jsonl`) were all written by Grok itself; they are archived with
the run. Its access records list no other input or clarification.

After stage three, Grok's session state was archived, its memory cleared, its
`/tmp` files removed and the workspace deleted; the leftover-text scan was
clean. The frozen outputs (about 690 MB, mostly the 648 MB
`comparison-states.jsonl`) stay outside the repository in
`/Users/claudecode/review-knight-follow/`.

Note of 2026-11-23: this folder was deleted on Daniel's request to free disk
space, after the review of 2026-11-18 replaced this one. See the
[record](../../decisions/superseded-review-runs-removed-2026-11-23.md).

## Results

**Measurement (stage two).** Grok's own implementation, written from the
instructions alone, mates from all 144,508 legal starts under every allowed
choice and Black reply: maximum 33 White moves, sum 2,189,940, mean
15.154455. No stalemate, queen loss, instruction gap, cycle, fifty-move or
threefold claim, continuation mismatch, exit-state failure or (*) violation.
These figures equal the author's. Its first harness stopped on a missing
import before writing results; the figures come from the rerun, and both
harnesses are retained with hashes.

**Comparison (stage three).** Verdict: complete equivalence. 536,356 paired
states (367,336 White, 169,020 Black), 511,688 Black replies and successor
memories, per-start lengths for all 144,508 starts: zero mismatches in
candidate sets, rule priority, terminal class, replies, effective phase and
L(s). Every state of both graphs lies in the paired walk. Memory strings
differ in form only (Grok keeps an entry cursor and the phases passed; the
controller keeps the phase name). The two reports name different 33-move
starts because 64 starts tie and each breaks the tie differently.

## Findings and main wording points

Grok found no failure in play from a legal start. Its findings concern
positions it reached by forcing phase-three memory, or wording it had to
resolve:

1. **3.4 "another square at knight distance".** Grok read it widely: the
   queen need not already stand at knight distance. A narrow reading
   ("only if already at knight distance") would fall through to 3.5 in
   reached positions, e.g. `8/8/6K1/1k6/4Q3/8/8/8 w - - 4 3` (wide: `Qd4`).
   The controller uses the wide reading; the comparison confirms the moves
   agree. Grok proposes stating "the queen need not already be at knight
   distance."
2. **3.1 lock move without a final cage.** With phase-three memory forced
   at `8/8/8/8/8/8/8/3QK2k w - - 0 1`, both locks `Qe2` and `Qg4` are legal;
   `Qe2` leaves no final cage (the white king is inside the block), so 4.1's
   support square is undefined after `Kg1`. Same shape at
   `k7/8/8/K7/8/8/8/1Q6 w - - 0 1`. From a fresh start both FENs are rule
   1.1, and the full measurement found zero star-claim states and zero
   exit-state failures, so reached play never meets this. The note already
   limits its claim to "positions reached here".
3. **(*) on 3.1, 3.2, 3.3 with no move.** Forced positions such as
   `k7/8/8/8/8/8/K7/Q7 w - - 0 1` (3.1), `8/8/8/8/8/8/K1k5/Q7 w - - 0 1`
   (3.2) and `8/8/8/8/8/8/2k5/Q3K3 w - - 0 1` (3.3) satisfy the condition
   with no legal target. None is reached from a legal start; the (*) note
   covers positions reached by following the method.

Grok also noted that a valid 2×2 cage is both one-rank and one-file, so the
"cage lock square of a one-line quarter cage" names two squares (for a8 with
the queen on b7: d7 and b5). No playing rule asks for that lock, and a final
cage is never 2×2, so it has no effect on moves.

Found clear on a first reading: king distance, never returning to a phase,
"even if it is not closer than now" in 4.1, and the "guarded or not
attacked" test. Its usability predictions single out phase three (three
geometries at once: queen lines, the knight shape and the rectangle) and
1.2's edge-line sentence as the heaviest steps. They are predictions, not
human trial results.

## Follow-up for Daniel to decide

Nothing has been changed in the instructions or the controller.

- **3.4 wording (no move change).** Leave as is, or add that the queen need
  not already stand at knight distance, matching the controller.
- **3.1 and the (*) claims.** Leave as is, since reached play never meets
  them and the notes already restrict their claims to reached positions, or
  sharpen the 3.1 note to say the white king is always outside the new
  block there.
