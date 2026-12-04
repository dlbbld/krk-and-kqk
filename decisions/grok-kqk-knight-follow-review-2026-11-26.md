# Grok independent review of KQK Knight Follow — 2026-11-26

**Status: complete.** One instruction-first review by one independent AI,
requested by Daniel on 2026-11-26 as an independent review of the
[publication gate](../publication-readiness.md). It follows the
[instruction-only procedure](../docs/instruction-litmus-test.md). It is not
human practice, and it does not by itself clear the gate: the second
independent review of this method on this text, the other gate items and
Daniel's readiness decision are open. Publication status is unchanged.

Coordinator: Claude Code. No instruction and no program was changed by this
review.

This is the first instruction-first review of Knight Follow since the method
changed on 2026-11-23, 2026-11-24, 2026-11-25 and 2026-11-26: one support
mating square per corner, one rule 3.4 Follow, the corner mate of phase zero,
the changed valid quarter cage, the phase two that establishes knight
distance, the definition of a square attacked by Black's king and the
shorter first sentence of 4.1. The
review of 2026-11-18 (`grok-kqk-knight-follow-review-2026-11-18.md`, removed on 2026-12-04) covers
the text before these changes.

## Candidate and inputs

Candidate commit: `dd962a8acfeb5b4cc488eedac5e514e602e5d304` on
`codex/post-0.8.0`. Runtime source identity: `c2ae5cb5aed561e8`. The live
checks passed 34 of 34 on `24f50131` before the launch; `dd962a8a` differs
from it in four documentation files only. A run on `dd962a8a` ended while
stage one ran and also passed 34 of 34.

Method text: `docs/methods/kqk-knight-follow-method.md` (`88ec2303…8aa0`),
last changed in `9e9b89c4` (2026-11-26). The playing program
`src/kqk/knight_follow.rs` (`aef41e38…8a94`) was last changed in `b18c7811`.
The method document did not change while the review ran.

Packet: built with `tools/prepare_independent_review.py --method
kqk-knight-follow --ref HEAD --date 2026-11-26`; its
[manifest](evidence/grok-kqk-knight-follow-review-2026-11-26/packet/manifest.json)
was verified before use.

| Input | Given at | SHA-256 |
| --- | --- | --- |
| `prompt.md` | stage one | `0fc69fef…5c0f` |
| `instructions.md` | stage one | `0348b325…e77b` |
| `02-measure.md` | stage two | `29533a61…1587` |
| `03-compare.md` | stage three | `c0692337…2a52` |
| `03-author-source.zip` | stage three | `547ccc5c…9d5e` |

`instructions.md` is the method document from its title up to, and not
including, "Explanations": the starting domain, the definitions, "How to
follow the instructions" and the playing instructions. It has the same hash
as the excerpt in the paper's appendix. The explanations, examples,
companion, program, tests, history and earlier results were not in the
packet. The stated bound "within 50 White moves" is part of the
instructions; no measured figure is.

## Reviewer and stages

Reviewer: Grok 4.7 (the session names the model `grok-4.7-build`; CLI
1.0.67), effort high, web search off, sandbox `review`, the tool list of
the earlier gate reviews, run as the separate macOS user `reviewer` on the
iMac in a new workspace. One session, three stages, each frozen read-only
with SHA-256 sums before the next began. All three stages ended normally. No
retry, resume message or clarification was sent; the three stage prompts are
in the
[launch files](evidence/grok-kqk-knight-follow-review-2026-11-26/stage1/stage1-launch.txt).

| Stage | Input added | Ran (UTC, 26 Nov) | Frozen files | `SHA256SUMS` |
| --- | --- | --- | --- | --- |
| 1 First reading and implementation | `prompt.md`, `instructions.md` | 09:12–10:09 | 58 | `440bd42b…ca3b` |
| 2 Measurement | `02-measure.md` | 10:09–13:29 | 123 | `ead3e70e…080e` |
| 3 Author comparison | `03-compare.md`, `03-author-source.zip` | 13:29–13:52 | 215 | `439443ec…b294` |

All three freezes verify against their sums.

## Isolation

The [pre-run check](evidence/grok-kqk-knight-follow-review-2026-11-26/pre-run-check.txt)
records: `reviewer` could not list `/Users/claudecode`; Grok had no session
folder; `grok memory clear --all` found nothing; no file of `reviewer` was
in `/tmp` or `/var/tmp`; earlier review workspaces were empty; and a scan of
the files `reviewer` can read found no method text.

The first check found two leftovers of Grok's high-level review of
2026-11-25: a trace of the Grok process's memory usage (128 lines of
figures, no text) and Grok's operational log, in which two lines name the
folder of that run's workspace. Neither holds method text. Both were
archived, the trace was removed and the log emptied before the launch; the
second check is clean.

**Earlier Grok sessions on this method.** Grok reviewed earlier texts of
this method instruction-first on 2026-11-01 and 2026-11-18. It made
high-level reviews on 2026-11-17 and on 2026-11-25, in which it had the
whole method document and the illustrated companion. The run of 2026-11-25,
the day before this review, read the text of this candidate except for the
definition of a square attacked by Black's king and the first sentence of
4.1. All these sessions were archived and removed from the reviewer account
when they ended. This review ran in a new session, and Grok keeps no memory
file between sessions on this machine. Grok's stage-one access record states
that it recalled or retrieved no memory of this project. Its program is not
a copy of the earlier ones: of its 799 distinct lines of more than 25
characters it shares 5 with the program of 2026-11-25, 7 with that of
2026-11-17 and 33 with that of 2026-11-18.

**During the run.** The coordinator read every path and web address in the
three run streams
([program](evidence/grok-kqk-knight-follow-review-2026-11-26/coordinator/stream_audit.py),
[output](evidence/grok-kqk-knight-follow-review-2026-11-26/coordinator/stream_audit.txt)).
Grok's tool calls named only its workspace, its own session folder (the
summaries of its own earlier work and terminal logs), one bundled Grok skill
note (long-running background tasks, stages two and three), the Python
standard library and the python-chess source, the Rust toolchain folder
(stage three), and files of its own in `/tmp`: two drafts of its games file,
a benchmark script, a copy of its measuring program, a list of hashes, and
logs and results of short trial runs. No web address was requested; the
only addresses in the streams are examples inside the bundled skill note.
The start count first appears in the output of Grok's own program, in stage
two. Project names appear only in stage three, in the supplied author
source.

Grok's context was compacted once in stage one, twice in stage two and once
in stage three; Grok's own summary of its earlier work was inserted by the
session machinery. The access records disclose it and list no other input.

**After the run.** Grok's `/tmp` files and session state were archived, its
memory cleared and the workspace deleted; the
[final scan](evidence/grok-kqk-knight-follow-review-2026-11-26/after-review-check.txt)
found no method text.

## Results

### Stage two: measurement

Grok's program (`kqk_knight_follow.py`, Python, 1,989 lines, python-chess
1.11.1 for legality and terminal detection only) is byte-identical in all
three freezes. Measured with every permitted White move and every legal
Black reply, halfmove clock zero at the start:

| Indicator | Grok | Author's graph at the candidate commit |
| --- | --- | --- |
| Legal starts | 144,508 | 144,508 |
| Starts that mate under every choice and reply | 144,508 | 144,508 |
| Maximum longest line | 31 White moves | 31 White moves |
| Sum of the longest lines | 2,078,428 | 2,078,428 |
| Mean longest line | 14.382788496 (519607/36127) | 14.382788496 |
| A longest start | White king a1, queen h3, Black king c2 | the same |

Grok reports no instruction gap, no continuation mismatch (DEEP RED), no
one-move rule with no move or several, no stalemate, no lost queen and no
illegal instructed move. Repetition and the fifty-move limit were checked on
both turns on every line: no board occurs twice on any permitted line, and
no fifty-move claim arises. The search followed every line separately
(10,851,771,540 nodes, 8,774 seconds, eight processes).

Grok states what this run did not do: it did not measure the competing
readings of its first stage, and it did not test the exit-state sentences
of the phases on the full tree. The coordinator checked both; see below.

An earlier version of the measuring program, which counted Black-to-move
positions per reply, is kept and labelled; it produced no full result.

### Stage three: comparison with the author's program

Verdict in Grok's `comparison.md`: complete equivalence with
`src/kqk/knight_follow.rs` on every legal start and every state reached
from it.

| Compared | Count | Mismatches |
| --- | --- | --- |
| Legal starts paired | 144,508 | 0 |
| Paired states with White to move, candidate sets and rules | 288,656 | 0 |
| Black reply sets on reached moves | 671,880 | 0 |
| Successor links after a move and a reply | 2,086,008 | 0 |
| Mate under a rule whose continuation requires a reply | — | 0 |
| Longest line per start | 144,508 | 0 |

Grok wrote the full file of paired states (`comparison-states.jsonl`,
960,536 records, 897 MB). It stays outside the repository; its hash is in
the stage-three sums. Grok built the author's source, ran its `audit`
command (144,508 of 144,508, mean 14.382788496, longest line 31, 195,172
states) and called the author's `Play` interface from a small program of its
own. The author's states number 195,172, Grok's 285,848: the two programs
remember differently. Grok stores the continuation ("enter phase n",
"resume at rule x"); the author's program stores one of six phases. On all
paired states the moves and their rule numbers are the same.

Grok lists four differences between the two sources that change no reached
move. One concerns the text of this candidate: in 4.1 the author's program
rejects any king step that lands inside the cage, also the step along the
support mating square's rank or file, while the instructions state that
condition for the straight step only. This is the clause Daniel removed on
2026-11-26 as redundant
([record](kqk-knight-follow-wording-after-grok-2026-11-26.md)); the program
kept its own test. No reached 4.1 move differs.

### Coordinator checks

- The coordinator walked every permitted game with Grok's frozen selector,
  using a
  [program of its own](evidence/grok-kqk-knight-follow-review-2026-11-26/coordinator/coord_tables.py)
  and none of Grok's measuring or comparing programs: 144,508 starts, all
  mate, maximum 31, sum 2,078,428, 64 starts with the maximum, 285,848
  states, no gap, and mate only under 0.1 and 4.2
  ([output](evidence/grok-kqk-knight-follow-review-2026-11-26/coordinator/coord_tables.txt)).
- `tools/high_level_review_compare.py` then compared those tables with the
  graph exported by the live checks at the candidate commit
  (`a58110db…d761`) by board: moves and lengths agree on 144,508 boards and
  461,728 board–move pairs, and every move has the same rule number, for
  each of the 13 rules
  ([result](evidence/grok-kqk-knight-follow-review-2026-11-26/coordinator/comparison.json)).
- A second
  [program](evidence/grok-kqk-knight-follow-review-2026-11-26/coordinator/gate_findings.py)
  counted, on every state Grok's selector reaches, the cases Grok left open
  ([output](evidence/grok-kqk-knight-follow-review-2026-11-26/coordinator/gate_findings.txt)).
  The findings table and the exit-state paragraph below use it.

**Exit states.** Wherever play leaves a phase, the phase's exit-state
sentence holds: a valid quarter cage after Black's reply when phase one is
left (after 1.1 and after 1.2); a valid quarter cage with the queen at
knight distance after Black's move, or with the queen's last move to knight
distance, when phase two is left (after 2.1 and after 2.2); the target cage
when phase three is left (after 3.1 and after a 3.4 move that creates it);
checkmate for phases zero and four (192 and 56 states). No exception. The
author's live check `exit-state-kqk-knight-follow` passed on the candidate
as well.

## The three questions of the gate

**1. Understanding.** `reading.md` gives, for every phase and rule, the
condition, the candidates, ties, the memory read or set and the
continuation, each with the quoted text. It lists the terms, its inferences
and its findings without a limit. Grok read the entry cascade ("if it does
not hold, proceed to the next phase"), "resume without rechecking the entry
condition", the branch after 1.2, the branch after 2.2, the two
continuations of 3.4 and the exit states as the instructions state them. It
read "attacked by Black's king" from the new definition and made no remark
on it.

**2. Independent play and derivation.** Grok derived a program from the
text, played five complete games with the rule and the remembered state at
every move, measured every permitted game, and then compared with the
author's program state by state. Result: the derived method is the author's
method on every reached state.

**3. Readability and player obligations.** `usability.md` gives predictions
for each phase; see below. They are predictions by an AI, not observations
of players.

## Findings

Grok found no failure in play from a legal start.

Its findings are sentences that are not true, or that leave a reading open,
in positions the method never reaches, and three wording points on which it
had to choose a reading before it could write its program.

| Finding | Text | Checked on every reached state |
| --- | --- | --- |
| 1 Rule 3.1 with two moves or none | "If Black's king is in a corner, move the queen to a queen cage lock square of that corner"; the rule is marked as one move, and its note says the queen can reach exactly one. Applied to any legal position with Black's king in a corner and a forced "resume at 3.1", the wording gives two moves in 444 positions and none in 3,744. | Never the case in play. In all 832 states where 3.1 decides it supplies exactly one move, and the selector reports no gap. The one-move sentence and the note both speak of positions reached by following the method. Grok states that it did not filter its count by reachability. |
| 2 Rule 3.2 with no move | "move the queen along its file to knight distance from Black's king": the one square can be occupied by our king. Example: White king a4, queen a8, Black king b6, with a forced "resume at 3.2". | Never the case in play. In all 3,408 states of 3.2 and all 3,408 of 3.3 the rule supplies exactly one move. From that position as a start the method plays Qa5+ or Qd5 under 1.1. The same finding was made on 2026-11-18. |
| 3 A true condition with no move (wording point) | "use the first one that supplies a candidate" and "The instructions guarantee that a rule whose condition holds supplies at least one move." Grok stops with a labelled gap when a condition holds and no move fits; the other reading falls through to the next rule. | The two readings never differ in play: Grok's selector returns no gap on any of its 285,848 states. |
| 4 "a rank or file next to that of Black's king" in 2.2 (wording point) | Grok read it as any square of the whole neighbouring rank or file, the pattern of 1.2. The other reading is only the squares next to Black's king. | Grok's reading is the author's: the moves agree on every board. The narrow reading supplies no move in any of the 23,448 states where 2.2 decides, so it cannot be the method. |
| 5 "a straight step" in 4.1 (wording point) | "take a straight step towards the support mating square along a rank or file, staying outside the valid quarter cage": if both straight steps stayed outside, the text names no choice. Grok returns both. | Never the case. Of the 3,408 states of 4.1, 744 step along a shared rank or file, 2,600 step diagonally, and in 64 the diagonal step would enter the cage; in each of the 64 exactly one straight step stays outside. Every 4.1 state has one move. |
| 6 "If you can … keeping a valid quarter cage with the same quarter cage corner" with no cage | In 2.1 and 3.4 Grok skips the rule when there is no cage; the other reading is a gap. | Never the case. Whenever a rule of phases two, three or four decides, there is exactly one valid quarter cage. |
| 7 Exit state of phase two | "a valid quarter cage in which the queen is at knight distance after Black's move, or in which the queen's last move went to knight distance": the second "in which" can be read with or without the cage. | Both readings hold wherever phase two is left: there is always a valid quarter cage. The sentence adds no check for the player. |
| 8 Undefined terms | "build" (1.1), "edge rank" and "edge file" (3.2, 3.3), "keeping a valid quarter cage with the same quarter cage corner". Grok states that each was clear from the text and is not one of its wording points. | Grok's readings are the author's: the moves agree on every board. |

Grok also notes that 3.2 and 3.3 do not say to keep the corner, and that an
inversion can change it (its game 5: Qa6–e6 changes the corner from h8 to
a8). That is the method as written and as the program plays it.

The same-line step of 4.1 has no "staying outside" condition in the text
since 2026-11-26. Grok implemented it without that condition and checked
that the step never lands inside the cage; the coordinator's count agrees
(744 states).

## Player burden (`usability.md`)

All statements are Grok's predictions.

- **Across the method.** The only fact to remember between moves is one
  pointer: enter a phase, or resume at a rule. The cage corner is worked out
  again from the position. A player who forgets the pointer and starts again
  at phase zero will sometimes play another rule.
- **Phase zero.** Low difficulty: one square, and the move is mate. A player
  may skip it because a cage already exists, or miss that our king blocks
  the queen's path.
- **Phase one.** High difficulty. The cage test has to be made for many
  queen moves, and the safety condition differs: 1.1 allows a square that
  our king guards or one that Black's king does not attack, 1.2 and 1.3
  only the latter. A player may call an edge line king-free when a king
  stands on it, or play 1.3 while 1.2 still applies.
- **Phase two.** Medium to high. The squares at knight distance are few; the
  neighbouring ranks and files are long, and keeping the corner has to be
  tested on each square. A player may read 2.2 as only the squares touching
  Black's king and then find no move.
- **Phase three.** The order of the rules is the hard part. After a 3.4 move
  the player must know, before Black replies, whether the queen now stands
  on a lock square; Grok predicts this is the fact most likely to be
  dropped. A player may pass because the queen is already at knight
  distance, play the king waiting move while a following move exists, or add
  a check for stalemate that the text does not give.
- **Phase four.** The table is small. The step most likely to be miscounted
  is the straight step when the diagonal step would enter the cage.

Grok's wording proposals: name the squares in phase zero (b7 for a8, and so
on); state the king-free edge line as "only if neither king stands on it";
for 2.2, "any square on the rank immediately beside Black's king, or on the
file immediately beside Black's king"; say that edge rank means rank 1 or 8
and edge file the a-file or h-file; a memory line for 3.4 ("if the queen is
now on a lock square of this corner, next go to the king march"); and, for
4.1, leave the straight step as a real choice and say so.

## For Daniel's decision

The review changed nothing. No finding changes a move, and none is reached
in play.

- **"a rank or file next to that of Black's king" in 2.2.** Leave as it is,
  or say "any square on" the neighbouring rank or file, as 1.2 does for the
  edge line. Grok chose the intended reading; it predicts that a player may
  choose the narrow one.
- **The guarantee sentence in "How to follow the instructions".** Leave as
  it is, or limit it to positions reached by following the method, as the
  next paragraph does for the one-move mark. Open since the review of
  2026-11-18.
- **"a straight step" in 4.1.** Leave as it is, or state that exactly one
  straight step stays outside.
- **"edge rank" and "edge file" in 3.2 and 3.3, and "build" in 1.1.** Leave
  as they are, or name the ranks and files. Open since the review of
  2026-11-18.
- **The second "in which" of phase two's exit state.** Leave as it is, or
  repeat "a valid quarter cage".

A wording change to the instructions would change the reviewed text again.

## Retained evidence

In the repository, under
`decisions/evidence/grok-kqk-knight-follow-review-2026-11-26/`: the packet
with its manifest; the pre-run and after-review checks; for each stage
`FREEZE.txt`, `SHA256SUMS`, the launch file and Grok's reports, programs and
logs; and the coordinator's scripts, tables and results. Every copied
workspace file equals its entry in that stage's `SHA256SUMS`.

Outside the repository, in
`/Users/claudecode/review-knight-follow-2026-11-26/` on the iMac (1.2 GB):
the complete frozen folders with Grok's session and the run streams, which
contain the model's own notes, the file of paired states, the author program
that Grok built, and the archives of Grok's files and state before and after
the run. The `SHA256SUMS` files in the repository identify them.
