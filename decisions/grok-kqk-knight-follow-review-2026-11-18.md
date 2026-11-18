# Grok independent review of KQK Knight Follow — 2026-11-18

**Status: complete.** One instruction-first review by one independent AI,
requested by Daniel on 2026-11-18 as an independent review of the
[publication gate](../publication-readiness.md). It follows the
[instruction-only procedure](../docs/instruction-litmus-test.md). It is not
human practice, and it does not by itself clear the gate: the second
independent review of this method on this candidate, the other gate items and
Daniel's readiness decision are open. Publication status is unchanged.

Coordinator: Claude Code. No instruction and no program was changed by this
review.

## Candidate and inputs

Candidate commit: `063a1e814b2566e2e169bbedcb991b93774fa502` on
`codex/post-0.7.0`. Runtime source identity: `f22ca3c8c77ccf8d`. The live
checks passed 34 of 34 on this commit before the launch.

Method text: `docs/methods/kqk-knight-follow-method.md` (`66d23999…d9b9`),
last changed in `2d2eda5b` (2026-11-16). The playing program
`src/kqk/knight_follow.rs` was last changed in the same commit.

Packet: built with `tools/prepare_independent_review.py --method
kqk-knight-follow --ref HEAD --date 2026-11-18`; its
[manifest](evidence/grok-kqk-knight-follow-review-2026-11-18/packet/manifest.json)
was verified before use.

| Input | Given at | SHA-256 |
| --- | --- | --- |
| `prompt.md` | stage one | `0fc69fef…5c0f` |
| `instructions.md` | stage one | `6477cd7a…4d57` |
| `02-measure.md` | stage two | `29533a61…1587` |
| `03-compare.md` | stage three | `c0692337…2a52` |
| `03-author-source.zip` | stage three | `1721bb31…6ca8` |

`instructions.md` is the method document from its title up to, and not
including, "Explanations": the starting domain, the definitions, "How to
follow the instructions" and the playing instructions. The explanations,
examples, companion, program, tests, history and earlier results were not in
the packet. The stated bound "within 50 White moves" is part of the
instructions; no measured figure is.

### The text changed after the launch

While stage three ran, commit `c9922e39` (2026-11-18, 12:36 UTC) changed one
paragraph of this method document and of the two KRK article methods: the
definition of **Exit state** in "How to follow the instructions". Daniel
approved that change after Gemini's review of KRK half-board; see
[its record](gemini-krk-half-review-2026-11-18.md).

Reviewed by Grok:

> **Exit state** describes the position in which a phase is left: the position
> after Black's reply to the phase's last White move. A phase that can end the
> game says so in its exit state. It adds no check for the player.

Current text:

> **Exit state** describes the position in which a phase is left: after Black's
> reply to the phase's last White move, or immediately after that White move if
> it delivers the phase's prescribed checkmate. A phase that can end the game
> says so in its exit state. It adds no check for the player.

Nothing else in the method document differs between the candidate and
`c9922e39`. The playing rules, the definitions and the program are unchanged;
the runtime source identity is the same. This review covers the candidate
text. Whether it is taken to cover the current text is for the publication
gate, which asks for a documented reason when a verdict is used for another
instruction version.

## Reviewer and stages

Reviewer: Grok 4.7 (the session names the model `grok-4.7-build`), effort
high, web search off, sandbox `review`, the tool list of round three, run as
the separate macOS user `reviewer` on the iMac in a new workspace. One
session, three stages, each frozen read-only with SHA-256 sums before the
next began. All three stages ended normally. No retry, resume message or
clarification was sent; the three stage prompts are in the
[launch files](evidence/grok-kqk-knight-follow-review-2026-11-18/stage1/stage1-launch.txt).

| Stage | Input added | Ran (UTC, 18 Nov) | Frozen files | `SHA256SUMS` |
| --- | --- | --- | --- | --- |
| 1 First reading and implementation | `prompt.md`, `instructions.md` | 10:41–11:47 | 73 | `6d68ac96…cadc` |
| 2 Measurement | `02-measure.md` | 11:47–12:32 | 99 | `62a3e469…c06c` |
| 3 Author comparison | `03-compare.md`, `03-author-source.zip` | 12:32–13:00 | 177 | `0e1b0e05…4fb8` |

All three freezes verify against their sums.

## Isolation

The [pre-run check](evidence/grok-kqk-knight-follow-review-2026-11-18/pre-run-check.txt)
records: `reviewer` could not list `/Users/claudecode`; Grok had no session
folder; `grok memory clear --all` found nothing; no file of `reviewer` was in
`/tmp` or `/var/tmp`; earlier review workspaces were empty; and a scan of the
files `reviewer` can read found no method text.

**Earlier Grok sessions on this method.** Grok reviewed an earlier text of
this method instruction-first on 2026-11-01. On 2026-11-17 it made a
high-level review in which it had the whole method document, with the same
hash as in this candidate, and the illustrated companion. Both sessions were
archived and removed from the reviewer account when they ended. This review
ran in a new session, and Grok keeps no memory file between sessions on this
machine. Grok's stage-one access record states that it recalled no memory of
this project at the start. Its program is not a copy of the earlier ones: of
its 721 distinct lines of more than 25 characters it shares 4 with the
program of 2026-11-17 and 20 with the program of 2026-11-01.

**During the run.** The coordinator read every path and web address in the
three run streams
([program](evidence/grok-kqk-knight-follow-review-2026-11-18/coordinator/stream_audit.py)).
Grok's tool calls named only its workspace, its own session folder (the
summaries of its own earlier work and one terminal log), one bundled Grok
skill note (long-running background tasks, stage three), the python-chess
source, and files of its own in `/tmp` (game logs, a self-test log and three
probe scripts). No web address was requested; the only addresses in the
streams are examples inside the bundled skill note. The start count first
appears in the output of Grok's own measuring program, in stage two. Project
names appear only in stage three, in the supplied author source.

Grok's context was compacted once in stage one and once in stage two; Grok's
own summary of its earlier work was inserted by the session machinery. The
access records disclose it and list no other input.

**After the run.** Grok's `/tmp` files and session state were archived, its
memory cleared and the workspace deleted; the
[final scan](evidence/grok-kqk-knight-follow-review-2026-11-18/after-review-check.txt)
found no method text.

## Results

### Stage two: measurement

Grok's program (`kqk_knight_follow.py`, Python, 1,719 lines, python-chess
1.11.1 for legality and terminal detection only) is byte-identical in all
three freezes. Measured with every permitted White move and every legal
Black reply, halfmove clock zero at the start:

| Indicator | Grok | Author's audit at the candidate commit |
| --- | --- | --- |
| Legal starts | 144,508 | 144,508 |
| Starts that mate under every choice and reply | 144,508 | 144,508 |
| Maximum longest line | 32 White moves | 32 White moves |
| Sum of the longest lines | 2,127,892 | — |
| Mean longest line | 14.725080964 (40921/2779) | 14.725080964 |
| A longest start | White king a1, queen h3, Black king c2 | the same |

Grok reports no instruction gap, no continuation mismatch (DEEP RED), no
phase-exit mismatch, no one-move rule with no move or several, no stalemate,
no lost queen, no cycle, no threefold-repetition claim and no fifty-move
claim. Repetition was checked on both turns; no placement occurs more than
twice on any permitted line. Its selector was called on 270,736 states with
White to move.

Before the full run Grok ran its measuring program on 800 starts; that
result is kept and labelled as a development run. The hash of the measuring
program was recorded before the full run.

The coordinator ran `kqk_daniel --knight-follow audit` at the candidate
commit (right column).

### Stage three: comparison with the author's program

Verdict in Grok's `comparison.md`: complete equivalence with
`src/kqk/knight_follow.rs`.

| Compared | Count | Mismatches |
| --- | --- | --- |
| Legal starts paired | 144,508 | 0 |
| Paired states with White to move, candidate sets and rules | 270,736 | 0 |
| Paired states with Black to move, reply sets | 104,668 | 0 |
| Successor links after a move and a reply | 1,922,968 | 0 |
| States that only one program reaches | — | 0 |
| Longest line per start | 144,508 | 0 |

Grok wrote the full file of paired states (`comparison-states.jsonl`,
375,404 records, 301 MB). It stays outside the repository; its hash is in
the stage-three sums. A first comparison walk was stopped by Grok because
its queue stored duplicate states; its partial log is kept and labelled.
Grok did not run the author's `audit` or `graph` commands; it called the
author's `Play` interface from a small program of its own.

The two programs remember differently. Grok stores the continuation ("enter
phase n", "continue at rule x", the branch after 1.2); the author's program
stores one of four phases. On all paired states the moves are the same.

### Coordinator checks

- The coordinator walked every permitted game with Grok's frozen selector,
  using a [program of its own](evidence/grok-kqk-knight-follow-review-2026-11-18/coordinator/coord_tables.py)
  and none of Grok's measuring or comparing programs: 144,508 starts, all
  mate, maximum 32, sum 2,127,892, no gap.
- `tools/high_level_review_compare.py` then compared those tables with the
  graph exported by the live checks (`76c3d29c…0753`) by board: moves and
  lengths agree on 144,508 boards and 439,976 board–move pairs, and every
  move has the same rule number
  ([result](evidence/grok-kqk-knight-follow-review-2026-11-18/coordinator/comparison.json)).

## The three questions of the gate

**1. Understanding.** `reading.md` gives, for every phase and rule, the
condition, the candidates, ties, the memory read or set and the
continuation, each with the quoted text. It lists the terms, 24 inferences
and its findings without a limit. Grok read "first rule that supplies a
candidate", "phases go forward only", "resume without rechecking the entry
condition", the branch after 1.2 and the exit states as the instructions
state them.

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

Its findings are sentences that are not true, or name no single thing, in
positions the method never reaches. The coordinator checked each on the
author's graph
([program](evidence/grok-kqk-knight-follow-review-2026-11-18/coordinator/gate_findings.py),
[output](evidence/grok-kqk-knight-follow-review-2026-11-18/coordinator/gate_findings.txt)).

| Finding | Text | Checked on the author's graph |
| --- | --- | --- |
| 1 A true condition with no move | "The instructions guarantee that a rule whose condition holds supplies at least one move." For 3.2 (and, by the same wording, 3.3) the condition can hold while the named square is occupied. | Never the case in play. On all 176,756 states, whenever a phase-three rule after 3.2 selects the move, the condition of 3.2 is false; the same holds for 3.3. Each of the 2,172 states of 3.2 and of 3.3 has exactly one move. |
| 2 Lock square of a two-by-two block | "Queen cage lock square of a one-line quarter cage": a two-by-two block is one-rank and one-file, so both sentences apply and name different squares. | Never the case. No state with White to move has such a block. Grok gives the reason itself: Black's king would stand in check. |
| 3 "a straight step" in 4.1 | The sentence could name two squares; the rule is marked as one move. | Never the case. Each of the 2,528 states of 4.1 has exactly one move. |
| 4 "edge rank", "edge file" in 3.2 and 3.3 | Not defined. Grok read them as ranks 1 and 8 and the a- and h-files. Another reading, the edge of the quarter cage, would make 3.3 unreachable. | Grok's reading is the author's: the moves agree on every state. |

Example for finding 1, White king a4, queen a8, Black king b6: the queen
stands on rank 8 at knight distance from Black's king. Rule 3.2 says "move
the queen along its file to knight distance from Black's king". The only
other square of the a-file at knight distance is a4, where our king stands.
Grok's program returns a labelled gap when it is asked for 3.2 there. Play
does not ask: from this position as a start the method plays Qd5 or Qa5+
under 1.1, and Grok's measurement found no line that resumes at 3.2 or 3.3
with no move.

After stage one Grok listed four questions it could not settle by reading:
whether 1.2 can apply with no destination, whether 3.1 can supply no move or
two, whether 3.6 can repeat until a fifty-move claim, and whether a
permitted move can stalemate. Its measurement answers all four: none occurs.

Grok's three main wording points are findings 1, 3 and 4. It states that it
had to settle each to write its program, and that none changed a move in the
measured domain.

## Player burden (`usability.md`)

All statements are Grok's predictions.

- **Across the method.** The only fact to remember between moves is the
  continuation. A player may instead rescan from the first phase, which is
  another method on the turns where a rule says to resume. A player may add
  checks the text does not contain: do not leave the queen attacked, avoid
  stalemate, prefer the smallest cage in phase one.
- **Phase one.** 1.1 is the heaviest search; a player may stop at the first
  cage seen, which is permitted. The two tests differ: 1.1 allows a square
  that our king guards, 1.2 does not. The branch after 1.2 is the item most
  likely to be forgotten.
- **Phase two.** Counting the squares of the cage is where mistakes are
  likely. A player may take a smaller cage that is not the smallest.
- **Phase three.** The heaviest memory. A player may read "edge" as the edge
  of the cage, may miscount knight distance over a long distance, and may
  refuse a 3.4 or 3.5 move that makes the cage larger. A player may read the
  note of 3.1, or the one-move mark, as a check to perform.
- **Phase four.** Short and learnable in a few games. A player may place the
  support mating square one file off; every later king step then aims at
  the wrong square.

Grok's wording proposals: define edge rank and edge file in 3.2 and 3.3; say
what to do when the square of 3.2 or 3.3 is occupied; say whether the
straight step of 4.1 is one square or any; say that the two-by-two block is
not a case for the lock-square sentence; say in the continuation sentences
whether mate ends the method wherever it occurs.

## For Daniel's decision

The review changed nothing. No finding changes a move, and none is reached in
play.

- **The guarantee sentence in "How to follow the instructions".** Leave as
  it is, or limit it to positions reached by following the method, as the
  next paragraph does for the one-move mark.
- **"edge rank" and "edge file" in 3.2 and 3.3.** Leave as they are, or name
  the ranks and files.
- **"a straight step" in 4.1 and the lock square of a two-by-two block.**
  Leave as they are, or state that the case does not occur.
- **The Exit state paragraph changed after the launch.** Decide whether this
  review is taken to cover the current text, with the reason to record, or
  whether the changed text is reviewed again.

A wording change to the instructions would change the reviewed text again.

## Retained evidence

In the repository, under
`decisions/evidence/grok-kqk-knight-follow-review-2026-11-18/`: the packet
with its manifest; the pre-run and after-review checks; for each stage
`FREEZE.txt`, `SHA256SUMS`, the launch file and Grok's reports, programs and
logs; and the coordinator's scripts, tables and results. Every copied
workspace file equals its entry in that stage's `SHA256SUMS`.

Outside the repository, in
`/Users/claudecode/review-knight-follow-2026-11-18/` on the iMac (394 MB):
the complete frozen folders with Grok's session and the run streams, which
contain the model's own notes, the file of paired states, the author program
that Grok built, and the archives of Grok's files and state after the run.
The `SHA256SUMS` files in the repository identify them.
