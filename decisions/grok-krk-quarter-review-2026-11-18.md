# Grok independent review of KRK quarter-board — 2026-11-18

**Status: complete.** One instruction-first review by one independent AI,
requested by Daniel on 2026-11-18 as one of the two independent reviews of the
[publication gate](../publication-readiness.md). It follows the
[instruction-only procedure](../docs/instruction-litmus-test.md). It is not
human practice, and it does not by itself clear the gate: the second
independent review of this method on this candidate, the other gate items and
Daniel's readiness decision are open. Publication status is unchanged.

Coordinator: Claude Code. No instruction and no program was changed.

## Candidate and inputs

Candidate commit: `f3520fc3521fa67ebad6c66a6dd41797a031ea4d` on
`codex/post-0.7.0`. Runtime source identity: `f22ca3c8c77ccf8d`. The live
checks passed 34 of 34 on this commit before the launch.

Method text: `docs/methods/krk-quarter-board-method.md` (`0e5b535e…f4aa5`),
last changed in `ef799e1` (2026-11-17). The playing program was last changed
in `ef81c0c` (labels only).

Packet: built with `tools/prepare_independent_review.py --method krk-quarter
--ref HEAD --date 2026-11-18`; its
[manifest](evidence/grok-krk-quarter-review-2026-11-18/packet/manifest.json)
was verified before use.

| Input | Given at | SHA-256 |
| --- | --- | --- |
| `prompt.md` | stage one | `6922b10c…661e` |
| `instructions.md` | stage one | `ed640189…455a` |
| `02-measure.md` | stage two | `c4fd389b…5ba5` |
| `03-compare.md` | stage three | `bc34be4f…165e` |
| `03-author-source.zip` | stage three | `1721bb31…6ca8` |

`instructions.md` is the method document from its title up to, and not
including, "Explanations": the starting domain, the definitions, "How to
follow the instructions" and the playing instructions. The plan of play,
explanations, examples, companion, program, tests, history and earlier
results were not in the packet. The stated bound "within 50 White moves" is
part of the instructions; no measured figure is.

## Reviewer and stages

Reviewer: Grok 4.7 (the session names the model `grok-4.7-build`), effort
high, web search off, sandbox `review`, the tool list of round three, run as
the separate macOS user `reviewer` on the iMac in a new workspace. One
session, three stages, each frozen read-only with SHA-256 sums before the
next began. All three stages ended normally. No retry, resume message or
clarification was sent; the three stage prompts are in the
[launch files](evidence/grok-krk-quarter-review-2026-11-18/stage1/stage1-launch.txt).

| Stage | Input added | Ran (UTC) | Frozen files | `SHA256SUMS` |
| --- | --- | --- | --- | --- |
| 1 First reading and implementation | `prompt.md`, `instructions.md` | 17 Nov 23:56 – 18 Nov 00:49 | 68 | `3def2ac8…27dc` |
| 2 Measurement | `02-measure.md` | 18 Nov 00:49–01:51 | 114 | `658b8f92…5780` |
| 3 Author comparison | `03-compare.md`, `03-author-source.zip` | 18 Nov 01:51–02:17 | 211 | `9d01d635…3995` |

All three freezes verify against their sums.

## Isolation

The [pre-run check](evidence/grok-krk-quarter-review-2026-11-18/pre-run-check.txt)
records: `reviewer` could not list `/Users/claudecode`; Grok had no session
folder; `grok memory clear --all` found nothing; no file of `reviewer` was in
`/tmp` or `/var/tmp`; earlier review workspaces were empty; and a scan of the
files `reviewer` can read found no method text. Grok's own log, which named
the folders of three earlier workspaces, was archived and emptied before the
check.

**A run started by mistake.** At 23:25 UTC the coordinator started a
high-level review of this method, which Daniel had not asked for. It was
stopped after 100 seconds, before any output. That session had been given the
method document and the companion. Its workspace and session were archived
and removed before the pre-run check. The gate review ran in a new session,
and Grok keeps no memory file between sessions on this machine. Grok's stage
one access record states that it had no memory of the method from before the
session.

**During the run.** Grok's tool calls named only its workspace, its own
session folder, the list of bundled Grok skills and one bundled skill note
(long-running background tasks), the python-chess source, and files of its
own in `/tmp` (game logs, a self-test log, two probe scripts, a controls
log). No web address was requested. In stage three an attempt to create a
folder beside the workspace was refused by the sandbox, and Grok unpacked the
author source inside its workspace. The start count first appears in the
output of Grok's own measuring program. The only foreign-looking term in
stages one and two, a GitHub address, is an example inside the bundled skill
note.

Grok's context was compacted once in each stage; Grok's own summary of its
earlier work was inserted by the session machinery. All three access records
disclose it and list no other input.

**After the run.** Grok's `/tmp` files and session state were archived, its
memory cleared and the workspace deleted; the
[final scan](evidence/grok-krk-quarter-review-2026-11-18/after-review-check.txt)
found no method text.

## Results

### Stage two: measurement

Grok's program (`krk_quarter.py`, Python, 2,922 lines, python-chess 1.11.1
for legality and terminal detection only) is byte-identical in all three
freezes. Measured with every permitted White move and every legal Black
reply, halfmove clock zero at the start:

| Indicator | Grok | Author's audit at the candidate commit |
| --- | --- | --- |
| Legal starts | 175,168 | 175,168 |
| Starts that mate under every choice and reply | 175,168 | 175,168 |
| Maximum longest line | 36 White moves | 36 White moves |
| Sum of the longest lines | 4,363,236 | — |
| Mean longest line | 24.908864633 | 24.908864633 |
| A longest start | White king b1, rook d3, Black king e1 | the same |

Grok reports no instruction gap, no continuation mismatch (DEEP RED), no
phase-exit mismatch, no one-move rule with no move or several, no stalemate,
no lost rook, no illegal instructed move, no failed mate claim, no cycle, no
threefold-repetition claim and no fifty-move claim. Repetition was checked on
both turns. The graph it searched has 408,308 nodes, 293,456 of them White
decisions.

Its first measuring program was killed by the operating system (exit 137)
during the repetition pass; its log is kept. The table comes from a second
version with another repetition algorithm, whose hash was recorded before it
ran.

The coordinator ran `krk_daniel --quarter audit` at the candidate commit
(right column).

### Stage three: comparison with the author's program

Verdict in Grok's `comparison.md`: complete equivalence with
`krk_daniel --quarter`.

| Compared | Count | Mismatches |
| --- | --- | --- |
| Legal starts paired | 175,168 | 0 |
| Paired states | 408,308 | 0 |
| White candidate sets | 293,456 | 0 |
| Rules on shared moves | 677,472 | 0 |
| Black reply sets | 115,412 | 0 |
| Successor memories after a Black reply | 587,572 | 0 |
| Longest line per start | 175,168 | 0 |

All 176,672 nodes of the author's graph were paired. Grok did not write the
full file of paired states; as its request allows, `comparison-states.jsonl`
holds the mismatching records, and it is empty. The command that writes the
full file is in `comparison.md`.

The two programs remember differently. Grok stores the continuation and, in
phase four, the two lock squares; the author's program recomputes the phase
and the squares from the board unless a manoeuvre is pending. On all paired
states the moves are the same.

### Coordinator checks

- The author graph that Grok built from the supplied source is byte-identical
  to the graph exported by the live checks (`0f44f678…d523`).
- The coordinator walked every permitted game with Grok's frozen selector,
  using a [program of its own](evidence/grok-krk-quarter-review-2026-11-18/coordinator/coord_tables.py)
  and none of Grok's measuring or comparing programs: 175,168 starts, all
  mate, maximum 36, sum 4,363,236, no gap.
- `tools/high_level_review_compare.py` then compared those tables with the
  author's graph by board: moves and lengths agree on 175,168 boards and
  508,056 board–move pairs, and every move has the same rule number
  ([result](evidence/grok-krk-quarter-review-2026-11-18/coordinator/comparison.json)).

## The three questions of the gate

**1. Understanding.** `reading.md` gives, for every phase and rule, the
condition, the candidates, ties, the memory read or set and the
continuation, each with the quoted text. It lists the terms, its inferences
and its findings without a limit. Grok read "first matching rule", "phases
go forward only", the fixed lock squares of phase four and the exit states
as the instructions state them.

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

Its findings are sentences that name no move in positions the method never
reaches. For each, Grok's program returns a labelled gap instead of choosing
a move, and no gap occurred in any permitted game. The coordinator checked
each on the author's graph
([program](evidence/grok-krk-quarter-review-2026-11-18/coordinator/gate_findings.py)).

| Finding | Text | Checked on the author's graph |
| --- | --- | --- |
| 1 King "onto" a line | 3.3: "move our king along its rank onto Black's king's file"; the same form in the other parts of 3.3, in 3.4 and in the last part of 4.R4 and 4.F4. The text does not say what to do if the named square is more than one king step away. | Never the case. In all 480 moves of 3.3 the named square is one step away and is the move played. On all 1,600 boards of 3.4 both named squares are one step away, and both are played. |
| 2 Rule 2.3, rook diagonal | "Otherwise the rook is on our king's file" is not true when the rook is diagonally next to our king. | Never the case. On every board where 2.3 selects a move (2,392 moves) the rook is on our king's rank or file. |
| 3 Corner of a cage that does not exist | 3.1, 4.R1, 4.F1: "the same quarter cage corner"; 5.R1, 5.F1: "the quarter cage's corner". | Never the case. Every board where rules of phase three (10,240), phase four (896) or the first step of phase five (16) are checked has exactly one valid quarter cage. |
| 4 King already on the king cage lock square | 4.R4, 4.F4: "towards the king cage lock square" has no direction then. | Never the case on a phase-four board. |
| 5 Continuation decided after White's move | 3.1 and 3.2 choose "proceed to phase four" from the position after White's move; an exit state is the position after Black's reply. | Black cannot undo it. After all 808 replies to a move that leaves phase three there is a one-line quarter cage, and after all 16 replies to 4.R2 or 4.F2 there is the target cage. |

Example for finding 1, White king a1, rook b1, Black king c2: our king is on
the rook's rank, so 3.3 says "move our king along its file onto Black's
king's rank". That is Ka2, one step.

Grok's example for findings 2 and 3 is White king e4, rook f5, Black king a1
with a memory that play does not produce ("resume at 2.3", "resume at 3.1").
From that position as a start the method plays Rd5 or Rf3 under 2.2.

Grok's three main wording points are findings 1, 2 and 3. It states that it
had to settle each to write its program, and that none changed a move in the
measured domain.

## Player burden (`usability.md`)

All statements are Grok's predictions.

- **Phase one.** The checks are easy to see. In the corner mating task a
  player may mate at once when the text says to wait, or the reverse. 1.4
  permits many squares; a player may hesitate or miss "not attacked by
  Black's king".
- **Phase two.** The invalid cage is easy once "two times two" is the test.
  Seeing which square next to our king builds a valid quarter cage is the
  hard part of 2.2.
- **Phase three.** The heaviest calculation: the corner, the two king shrink
  targets and the size of the cage for each guarded rook move. In 3.2 the
  rook step is towards Black's king and may be played the wrong way. 3.3's
  four cases are the hardest text of the method; a player may read "onto" as
  "towards".
- **Phase four.** Two squares to remember; a player may recalculate them
  after the cage shrinks. The heading of 4.R3 says "backward", and a player
  may step away from the rook.
- **Phase five.** The easiest phase. After the rook waiting move there is no
  target cage any more, and a player may think the method has broken.

Grok's wording proposals: say in 2.3 what happens when the rook is diagonal,
or that 2.2 then always has a move; keep "onto" for a square the king must
reach and write "one square towards" otherwise; say what a player does if a
move that requires a Black reply ends the game. The last case did not occur.

## Daniel's decision

The review changed nothing. No finding changes a move, and none is reached in
play.

Daniel decided on 2026-11-18 that the three sentences stay as they are:

- **"Onto" in 3.3, 3.4, 4.R4 and 4.F4.** Unchanged. On the author's graph the
  named square is always one step away.
- **2.3.** "Otherwise the rook is on our king's file" is unchanged. When 2.3
  selects a move, the rook is always on our king's rank or file.
- **The quarter cage's corner in 3.1, 4.R1, 4.F1, 5.R1 and 5.F1.** Unchanged.
  A valid quarter cage always exists where these rules are checked.

The playing instructions are therefore still the reviewed text.

**Later change to the method document.** Commit `c9922e39` (2026-11-18)
changed one paragraph outside the playing rules, the definition of **Exit
state** in "How to follow the instructions", in all three article methods.
Daniel approved it after Gemini's review of KRK half-board; see
[its record](gemini-krk-half-review-2026-11-18.md). It now adds "or
immediately after that White move if it delivers the phase's prescribed
checkmate". Grok reviewed the earlier wording. The rules, the definitions and
the program are unchanged. Whether this review is taken to cover the current
text is for the publication gate, which asks for a documented reason when a
verdict is used for another instruction version.

## Retained evidence

In the repository, under
`decisions/evidence/grok-krk-quarter-review-2026-11-18/`: the packet with its
manifest; the pre-run and after-review checks; for each stage `FREEZE.txt`,
`SHA256SUMS`, the launch file and Grok's reports, programs and logs; and the
coordinator's scripts, tables and comparison result. Every copied workspace
file equals its entry in that stage's `SHA256SUMS`.

Outside the repository, in `/Users/claudecode/review-krk-quarter-2026-11-18/`
on the iMac (243 MB): the complete frozen folders with Grok's session and the
run streams, which contain the model's own notes, the author graph that Grok
built, and the archives of Grok's state before and after the run. The
`SHA256SUMS` files in the repository identify them.
