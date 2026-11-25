# Grok independent review of KRK half-board — 2026-11-18

**Status: complete.** One instruction-first review by one independent AI,
requested by Daniel on 2026-11-18 as an independent review of the
[publication gate](../publication-readiness.md). It follows the
[instruction-only procedure](../docs/instruction-litmus-test.md). It is not
human practice, and it does not by itself clear the gate: the other gate
items and Daniel's readiness decision are open. Publication status is
unchanged.

Coordinator: Claude Code. No instruction and no program was changed by this
review.

## Candidate and inputs

Candidate commit: `737b6eb8e10c2f358a437cb3348fe48a6e82692c` on
`codex/post-0.7.0`. Runtime source identity: `f22ca3c8c77ccf8d`. The live
checks passed 34 of 34 on this commit; that run ended ten minutes after the
launch. A run on `f9bb617f`, which has the same source files, passed 34 of 34
before the launch.

Method text: `docs/methods/krk-half-board-method.md` (`505b8e7c…0bf0`). The
part given to the reviewer was last changed in `c9922e39` (2026-11-18, the
Exit state paragraph); the reviewer received that current wording. The
playing program `src/krk/half.rs` was last changed in `ef81c0c9`
(2026-11-17).

Packet: built with `tools/prepare_independent_review.py --method krk-half
--ref HEAD --date 2026-11-18`; its
[manifest](evidence/grok-krk-half-review-2026-11-18/packet/manifest.json)
was verified before use.

| Input | Given at | SHA-256 |
| --- | --- | --- |
| `prompt.md` | stage one | `bcd74f9c…84c7` |
| `instructions.md` | stage one | `ad243523…85b3` |
| `02-measure.md` | stage two | `58c8c97f…f1df` |
| `03-compare.md` | stage three | `9210929e…df1f` |
| `03-author-source.zip` | stage three | `1721bb31…6ca8` |

`instructions.md` is the method document from its title up to, and not
including, "Explanations": the starting domain, the definitions, "How to
follow the instructions" and the playing instructions. The explanations,
examples, companion, program, tests, history and earlier results were not in
the packet. The stated bound "within 50 White moves" is part of the
instructions; no measured figure is.

The packet was first built from `f9bb617f`. Two commits then arrived on the
branch (`839bd9e8`, `737b6eb8`), and the packet was rebuilt from `737b6eb8`.
`prompt.md` and `instructions.md` are byte-identical in both builds. The
first build was not given to the reviewer.

### Changes to the method document after the candidate

Commit `c15a5c23` (2026-11-18) changed two sentences of the method document
outside the reviewed part: one in the introduction and one in the
explanations. The part given to the reviewer, from "Definitions" up to
"Explanations", is byte-identical at `737b6eb8` and at `c15a5c23`. The
source files are unchanged.

## Reviewer and stages

Reviewer: Grok 4.7 (the session names the model `grok-4.7-build`), effort
high, web search off, sandbox `review`, the tool list of round three, run as
the separate macOS user `reviewer` on the iMac in a new workspace. One
session, three stages, each frozen read-only with SHA-256 sums before the
next began. All three stages ended normally. No retry, resume message or
clarification was sent; the three stage prompts are in the
[launch files](evidence/grok-krk-half-review-2026-11-18/stage1/stage1-launch.txt).

| Stage | Input added | Ran (UTC, 18 Nov) | Frozen files | `SHA256SUMS` |
| --- | --- | --- | --- | --- |
| 1 First reading and implementation | `prompt.md`, `instructions.md` | 18:43–20:16 | 65 | `a6d767d2…0cb5` |
| 2 Measurement | `02-measure.md` | 20:16–21:00 | 94 | `0c303edd…97cc` |
| 3 Author comparison | `03-compare.md`, `03-author-source.zip` | 21:00–21:46 | 174 | `e4f4c801…86d0` |

All three freezes verify against their sums.

## Isolation

The [pre-run check](evidence/grok-krk-half-review-2026-11-18/pre-run-check.txt)
records: `reviewer` could not list `/Users/claudecode`; Grok had no session
folder; `grok memory clear --all` found nothing; no file of `reviewer` was in
`/tmp` or `/var/tmp`; earlier review workspaces were empty; and a scan of the
files `reviewer` can read found no method text.

**Earlier Grok sessions on this method.** Grok has worked on this method
four times before:

- a first-stage submission of 2026-10-18, which Daniel supplied from another
  computer;
- the instruction-first review of 2026-11-11, on an earlier text;
- the high-level reviews of 2026-11-15 and 2026-11-17. In both Grok had the
  whole method document and the illustrated companion. Since the packet of
  2026-11-17 the reviewed part of the method document changed only in the
  Exit state paragraph; the playing rules and `src/krk/half.rs` are the same.

On the same day as this review Grok also reviewed KRK quarter-board and KQK
Knight Follow instruction-first. All these sessions on the iMac were archived
and removed from the reviewer account when they ended. This review ran in a
new session, and Grok keeps no memory file between sessions on this machine.
Grok's access records state that no saved memory of this method was
disclosed to it. Its program is not a copy of the earlier ones: of its 861
distinct lines of more than 25 characters it shares 3 with the program of
2026-11-17, 3 with the program of 2026-11-15 and 24 with the program of
2026-11-11.

**During the run.** The coordinator read every path and web address in the
three run streams
([program](evidence/grok-krk-half-review-2026-11-18/coordinator/stream_audit.py)).
Grok's tool calls named only its workspace, its own session folder (the
summaries of its own earlier work and terminal logs), one bundled Grok skill
note (long-running background tasks, stages two and three), the python-chess
source, and files of its own in `/tmp` (game logs, a self-test log, a probe
output, a pilot of its measuring program, a list of hashes and a sample
folder of its comparison). No web address was requested; the only addresses
in the streams are examples inside the bundled skill note. The start count
first appears in the output of Grok's own program, in stage two. Project
names appear only in stage three, in the supplied author source.

Grok's context was compacted once in each stage; Grok's own summary of its
earlier work was inserted by the session machinery. The access records
disclose it and list no other input.

**After the run.** Grok's remaining `/tmp` files and session state were
archived, its memory cleared and the workspace deleted; the
[final scan](evidence/grok-krk-half-review-2026-11-18/after-review-check.txt)
found no method text.

## Results

### Stage two: measurement

Grok's program (`krk_half.py`, Python, 2,461 lines, python-chess 1.11.1 for
legality and terminal detection only) is byte-identical in all three
freezes. Measured with every permitted White move and every legal Black
reply, halfmove clock zero at the start:

| Indicator | Grok | Author's audit at the candidate commit |
| --- | --- | --- |
| Legal starts | 175,168 | 175,168 |
| Starts that mate under every choice and reply | 175,168 | 175,168 |
| Maximum longest line | 37 White moves | 37 White moves |
| Sum of the longest lines | 3,178,180 | — |
| Mean longest line | 18.143610705 (794545/43792) | 18.143610705 |
| A longest start | White king a1, rook a3, Black king c2 | White king a1, rook c1, Black king b3 |

Both longest starts have 37 moves in the coordinator's table; 60 starts do.

Grok reports no instruction gap, no continuation mismatch (DEEP RED), no
false mate claim, no false check claim, no one-move rule with no move or
several, no stalemate, no lost rook, no threefold-repetition claim and no
fifty-move claim. Repetition was checked on both turns; no placement occurs
three times on any permitted line. Its selector was called on 313,336
states with White to move.

Grok ran nine controls of its measuring program before the full run, and
recorded the program's hash before the full run. A first draft of the
measuring program crashed in one control before any result existed; Grok
states this.

The coordinator ran `krk_daniel --half audit` at the candidate commit (right
column).

### Stage three: comparison with the author's program

Verdict in Grok's `comparison.md`: the two programs play the same moves on
every reached state.

| Compared | Count | Mismatches |
| --- | --- | --- |
| Legal starts paired | 175,168 | 0 |
| Paired states with White to move, candidate sets and rule numbers | 313,336 | 0 |
| Paired states with Black to move, reply sets | 70,832 | 0 |
| Successor memories compared | 642,936 | 0 |
| Longest line per start | 175,168 | 0 |

Grok wrote the full file of paired states (`comparison-states.jsonl`,
384,168 records, 287 MB). It stays outside the repository; its hash is in
the stage-three sums. Grok called the author's `Play` interface from a small
program of its own and ran `krk_daniel --half build-id` and `moves` on two
positions. It did not run the author's `audit` or `graph` commands.

The two programs remember differently. Grok stores the continuation ("resume
at 1.1", "enter phase two", the direction, the step of a manoeuvre); the
author's program stores a phase and a direction. Seventeen pairs of
remembered states occur, and the moves are the same in each.

**A comment in the author's source.** Grok found that a comment in
`src/krk/half.rs` names the two phase-zero rules the wrong way round. The
comment above `trap_moves` says "Kings sharing a rank … that case is rule
0.1, kings sharing a file is 0.2", and a comment inside says "it shares the
corner's file (0.2) or rank (0.1)". The instructions and the program's labels
say the opposite: sharing a file is 0.1, sharing a rank is 0.2. Checked: the
labels and the moves are right; only the two comments are wrong. The
comments date from 2026-11-14 (`dac56a25`); the two rules changed places
after that.

### Coordinator checks

- The coordinator walked every permitted game with Grok's frozen selector,
  using a [program of its own](evidence/grok-krk-half-review-2026-11-18/coordinator/coord_tables.py)
  and none of Grok's measuring or comparing programs: 175,168 starts, all
  mate, maximum 37, sum 3,178,180, no gap.
- `tools/high_level_review_compare.py` then compared those tables with the
  graph exported by the live checks (`8f99d046…b78d`) by board: moves and
  lengths agree on 175,168 boards and 216,224 board–move pairs, and every
  move has the same rule number
  ([result](evidence/grok-krk-half-review-2026-11-18/coordinator/comparison.json)).

## The three questions of the gate

**1. Understanding.** `reading.md` gives, for every phase and rule, the
condition, the candidates, ties, the memory read or set and the
continuation, each with the quoted text. It lists the terms, 17 inferences
and its findings without a limit. Grok read "first rule that supplies a
candidate", "phases go forward only", "resume without rechecking the entry
condition", the manoeuvres, the playing direction and the exit states as the
instructions state them. It read phase zero as coming first also when a half
cage exists.

**2. Independent play and derivation.** Grok derived a program from the text,
played five complete games with the rule and the remembered state at every
move, measured every permitted game, and then compared with the author's
program state by state. Result: the derived method is the author's method on
every reached state.

**3. Readability and player obligations.** `usability.md` gives predictions
for each phase; see below. They are predictions by an AI, not observations
of players.

## Findings

Grok found no failure in play from a legal start.

Its findings are sentences that are not true, or name no move, in positions
the method never reaches. Grok produced each by giving its program a
position together with a remembered state that play does not produce there.
The coordinator checked each on the author's graph
([program](evidence/grok-krk-half-review-2026-11-18/coordinator/gate_findings.py),
[output](evidence/grok-krk-half-review-2026-11-18/coordinator/gate_findings.txt)),
and replayed Grok's example positions with `krk_daniel --half moves`.

| Finding | Text | Checked on the author's graph |
| --- | --- | --- |
| 1 An outer-line check that is not mate | 2.R4: "A check on rank 1 or rank 8 is mate." 2.F4: "A check on the a-file or h-file is mate." With rank play forced on a position that has no rank cage, the check is not mate, or the move is not even a check. | Never the case in play. All 164 checks of 2.R4 on rank 1 or 8 are mate, and all 164 checks of 2.F4 on the a- or h-file. The 2,280 checks on another line in each direction are followed by play. |
| 2 2.R4 names an occupied square | "move the rook along its file onto Black's king's rank to check": with rank play forced, the square can be our king's. | Never the case. Each of the 1,004 states of 2.R4 and of 2.F4 has exactly one move. |
| 3 King approach square not defined | 2.R6/2.F6: "Determine the king approach square anew …" The definition gives a square only when Black's king is next to the rook's rank (file). Grok's program stops with a labelled gap there. The other reading passes on to 2.R7/2.F7. | Never the case. At all 25,152 states of 2.R6 and of 2.F6 the square is defined. At all 808 states of 2.R7 and of 2.F7 our king stands on it. |
| 4 1.3 with no safe corner | "If the rook is not in a corner, move it to a corner where Black's king does not attack it": if no such corner can be reached, the text does not say whether 1.4 follows. | Never the case. Each of the 1,712 states of 1.3 has a move. 1.4 is used in 332 states, always with the rook in a corner. |
| 5 1.1 with a half cage already on the board | "make the smallest rank cage or the smallest file cage such a move can make": after "continue with 1.1" a half cage could already exist, and then many squares keep or make that depth (Grok shows 7 and 11 moves). | Never the case. In none of the 82,404 states of 1.1 is a half cage on the board. 1.1 has one move in 61,144 states and two in 21,260. |
| 6 Phase-zero steps | Step 1 gives no alternative if the square is off the board. Step 2, "farther from Black's king's rank", names no side if the rook stands on that rank. | Never the case. Each of the 28 states of every step 1 and step 2 has one move; in 4 of 28 step 2 goes "the other way", as the text says. The rook never stands on Black's king's rank (0.1) or file (0.2) at step 2. |

Examples, each a position that Grok gave with rank play forced, and what
the method plays from it as a start:

- Finding 1: White king a3, rook b3, Black king a1. Forced 2.R4 plays Rb1+,
  and Black takes the rook. As a start this is phase zero: the kings share
  the a-file, and the method plays Rc3 under 0.1, step 1.
- Finding 1: White king c1, rook b3, Black king a1. Forced 2.R4 plays Rb1+,
  and Black answers Ka2. As a start there is only a file cage, so it is file
  play: the method plays Ra3 mate under 2.F4.
- Finding 2: White king d1, rook d2, Black king b1. Forced 2.R4 names d1,
  where our king stands. As a start there is no half cage: the method plays
  Rc2 under 1.1.
- Finding 3: White king b6, rook c7, Black king d3, forced rank play. Black's
  king is four ranks from the rook. As a start there is only a file cage:
  the method plays Kb5 under 2.F6.

After stage one Grok listed four questions it could not settle by reading:
whether play reaches an outer-line 2.R4/2.F4 move that is not mate, whether
it reaches 2.R6/2.F6 with the approach square undefined, whether Black can
destroy the new half cage in reply to 1.1, and whether a one-move rule ever
names two squares. Its measurement answers all four: none occurs. The
coordinator's check agrees: after every 1.1 move and every reply a half cage
exists, and no one-move rule has two moves.

Grok's three main wording points, which it had to settle to write its
program:

1. **How far a cage extends.** "the ranks on Black's king's side, including
   the rook's rank": Grok counted from the rook's rank to the board edge. It
   rejected a count that stops at Black's king, because 2.R5's "depth greater
   than two" could then never hold. This is the author's reading.
2. **2.R6/2.F6 when the approach square is not defined** (finding 3).
3. **Which moves "make the smallest" cage in 1.1** (finding 5).

Terms Grok lists as undefined or defined only in part: "neighbouring file"
and "neighbouring rank"; "further" and "farther"; "edge file farthest" and
"edge rank farthest"; "one square inward"; "make a half cage"; "we still
have a rank cage"; "our king guards"; and what the one-move mark means when
a rule names no move or several. In each case Grok's reading gives the
author's moves: the comparison found no difference. For "our king guards"
Grok read "our king attacks the square"; 2,808 moves of 1.1 go to a square
that Black's king attacks and our king guards.

Grok also notes an illegal position (Black in check with White to move) in
which its program's first phase-zero move is mate. It excludes it, because
the method is stated for legal positions.

## Player burden (`usability.md`)

All statements are Grok's predictions.

- **Across the method.** Four things must be remembered between moves: the
  step of a manoeuvre, the return to 1.1, the playing direction, and whether
  the mate-trap manoeuvre is on its second move. Grok predicts that a player
  who writes these down can follow a game, and that keeping them in mind
  while counting depths is where a player fails.
- **Phase zero.** Low difficulty once the pattern is recognised. A player may
  treat the position as an ordinary cage, because a half cage can exist
  too; may play the mating move at step 2; or may forget the sentence about
  leaving the board.
- **Phase one.** Moderate. Comparing depths in 1.1 is a real calculation. A
  player may drop the second direction because its cage is deeper, although
  the text allows either; or may use our king's guard in 1.2 or 1.3, where
  the text does not allow it.
- **Phase two.** High. The direction is remembered and not visible on the
  board. The approach square is built in two steps. A player may play file
  rules during rank play, may count the depth only as far as Black's king
  and so never play the mate-trap check, may treat a guarded rook as safe
  and skip 2.R3, may move the king onto the approach square in one jump, or
  may take the first check of 2.R5 for mate.

Grok's wording proposals: say in phase zero that it applies also when the
rook already cuts Black's king off; split 1.1 into the shallowest rank cage
and the shallowest file cage and say that every square of that depth is
allowed; say in 1.2 and 1.3 that our king's guard does not count; say what
to do when no corner can be reached; say in one sentence that the playing
direction is kept until mate; give the approach square a fixed phrase; say
in 2.R4/2.F4 under which condition the outer-line check is mate; and add one
line to 2.R6 for the case that the square is not defined.

## For Daniel's decision

The review changed nothing. No finding changes a move, and none is reached in
play.

- **2.R4 and 2.F4, "A check on rank 1 or rank 8 is mate."** Leave as it is,
  or limit it to positions reached by following the method.
- **2.R6 and 2.F6 when the approach square is not defined.** Leave as it is,
  or state that the square is always defined when the rule is reached.
- **1.1 with a half cage on the board, 1.3 with no safe corner, the
  phase-zero steps.** Leave as they are, or state that the case does not
  occur.
- **The undefined terms** ("neighbouring", "our king guards", "inward",
  "edge file farthest"). Leave as they are, or define them.
- **The two wrong comments in `src/krk/half.rs`.** Correcting them changes a
  source file, and with it the runtime source identity `f22ca3c8c77ccf8d`
  under which the reviews of 2026-11-18 ran. The moves would not change.

A wording change to the instructions would change the reviewed text again.

## Retained evidence

In the repository, under
`decisions/evidence/grok-krk-half-review-2026-11-18/`: the packet with its
manifest; the pre-run and after-review checks; for each stage `FREEZE.txt`,
`SHA256SUMS`, the launch file and Grok's reports, programs and logs; and the
coordinator's scripts, tables and results. Every copied workspace file
equals its entry in that stage's `SHA256SUMS`.

Outside the repository, in `/Users/claudecode/review-krk-half-2026-11-18/`
on the iMac (345 MB): the complete frozen folders with Grok's session and
the run streams, which contain the model's own notes, the file of paired
states, the author source that Grok unpacked, and the archives of Grok's
files and state after the run. The `SHA256SUMS` files in the repository
identify them.
