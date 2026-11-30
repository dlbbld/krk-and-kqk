# Example implementation

Public rule references use [phase-based numbers](rule-numbering.md). Rust enum
variants and independent model identifiers retain their former names internally;
the lookup table connects them. Historical verification records retain their
original labels and source identities.

For the publication-facing explanation of exhaustive game coverage and the
checks of instruction compliance, see
[instruction-aware exhaustive verification](verification-methodology.md).
The graph includes method memory as well as board positions; the verification
distinguishes a legal mating result from following the stated rules and
continuations.

The written terms distinguish geometric cages from valid and invalid cages.
The existing controller and model helpers named `cage`, `cage_size` or their
half-cage equivalents retain their original meaning: they test valid cages.
A geometric cage alone does not authorize an ordinary building or shrinking
move. This terminology refinement changes no controller predicate, move or
continuation; the rook's temporary cage loss during its two-move manoeuvre
and waiting-and-mating continuation remains intentional.

The three article methods are KRK half-board, KRK quarter-board and KQK
Knight Follow. The same library retains the [frozen methods](../FROZEN.md)
for replay and comparison. The [glossary](glossary.md) records shared terms.
Each rule's result contains all allowed moves; sorting only gives a stable
presentation order.

| Method | Entry point | Remembered state | Rule structure |
| --- | --- | --- | --- |
| [Half-board](methods/krk-half-board-method.md) | [`krk::half::Play`](../src/krk/half.rs) | phase-zero step; phase-one or phase-two continuation; held axis; pending edge-check reply and refusal mate | phase-zero 0.1 and 0.2 with moves 0.1(1)–0.1(3) / 0.2(1)–0.2(3); phase-one 1.1–1.4; phase-two 2.R1–2.R7 / 2.F1–2.F7 (the two moves of the trap mate after 2.R5/2.F5 are labelled 2.R5(1), 2.R5(2) / 2.F5(1), 2.F5(2)) |
| [Quarter-board](methods/krk-quarter-board-method.md) | [`krk::quarter::Play`](../src/krk/quarter.rs) | mating-task step; pending rook step of 3.2; pending second step of 5.R2/5.F2 | 1.1–1.4, 2.1–2.3, 3.1–3.4 (including step 3.2(2)), 4.R1–4.R4 / 4.F1–4.F4, 5.R1–5.R2 / 5.F1–5.F2 (including steps 5.R2(2) / 5.F2(2)) |
| [KQK Knight Follow](methods/kqk-knight-follow-method.md) | [`kqk::knight_follow::Play`](../src/kqk/knight_follow.rs) | phase entry; corner mate at the start; knight distance before phase three | 0.1, 1.1–1.4, 2.1–2.2, 3.1–3.5, 4.1–4.4 |
| [KQK Knight Push (frozen)](methods/kqk-knight-push-method.md) | [`kqk::knight_push::Play`](../src/kqk/knight_push.rs) | phase entry; one-shot shrink; kept rank or file play; 1.1 and 3.R1/3.F1 branches resolved after Black's reply | 1.1–1.3, 2.1, 3.R1–3.R5 / 3.F1–3.F5, 4.1–4.4, 5.1–5.2 |
| [KQK half-board (frozen)](methods/kqk-half-board-method.md) | [`kqk::half::Play`](../src/kqk/half.rs) | held axis; 1.1 continuation; phase one entered for the knight-square trap | 1.1–1.4, 2.R1–2.R6 / 2.F1–2.F6 |
| [KQK quarter-board (frozen)](methods/kqk-quarter-board-method.md) | [`kqk::quarter::Play`](../src/kqk/quarter.rs), all phases | Each rule's written continuation; pending queen step of 3.3 | 1.1–1.4, 2.1, 3.1–3.5 (including step 3.3(2)), 4.1–4.4, 5.1–5.2 |

Squares are numbered a1 = 0 through h8 = 63. A move result is the new White
king square and new rook/queen square. Black's square is unchanged until the
reply. Input positions must be legal, White to move and have exactly the named
three pieces.

## KRK half-board

The written KRK half-board depth includes the rook's boundary line. The
shared `half::cage` API retains its open-side count for existing callers,
including experiments: written depth equals the returned count plus one.
The edge-push boundary therefore represents written depth greater than two.
Public phase-zero labels put the file case first; stable enum and model
identifiers retain their original rank/file meanings.

For half-board play, initialise `Play::new` once at the beginning of a game.
Obtain `play.moves(king, rook, black)`, choose an action, and call
`play.advance(action)` before applying Black's reply. The action carries the
axis to hold on the following turn. A 1.1 move leaves that choice open. If both
axes qualify on the following turn, both instructed continuations are offered.
Phase two starts with a direction-selection subsection, followed by the
rank and file playing rules. The first move in that phase selects the axis
and plays on the same White turn: a sole half cage fixes its axis, while both
half cages with no held axis retain moves from either direction. Selection has
no separate move action or rule label. It also applies when a half cage already
exists at startup, so phase one is skipped.
The controller remembers whether the last instruction said to continue with
1.1 or proceed to phase two. 1.2–1.4 return directly to 1.1 without rechecking
phase one's entry condition. 1.1 advances to phase two after Black's reply,
and phase two never falls back to phase one. These continuations remain
distinct even on hand-set board-and-memory states that cannot arise in play.
Core rank and file play have seven rules each and keep their chosen axis.
2.R5/2.F5 remember the checking reply and, on refusal, the two moves of the
manoeuvre, wait and mate. A retreat resumes ordinary rules in the same held direction.
`Play::optimized` is an experiment and not part of the written instructions:
the rank/file switch that was an optional optimization until it was dropped
from the instructions on 2026-11-12. It keeps the earlier axis-switch policy,
skipping 2.R5/2.F5. Its switch rules, labelled 2.R0/2.F0, are checked first on
each turn; when a switch qualifies, only switching moves are offered for that
chosen direction. The initial choice remains free when both half cages exist.
`--half-optimized` selects this experiment in the CLI.
The historical one-strip experiment retains its earlier freely declined
ordinary switches through `allowed_moves_with_switches`.
2.R7/2.F7 wait by moving to the far edge, or one square inward when already there.
See the [verification of that experiment](../decisions/krk-half-optional-optimization.md).
Phase zero is entered only at the start of a game, by `Play::new`: 0.1
(Kings sharing a file) or 0.2 (Kings sharing a rank) of the rare corner start plays its
three remembered rook moves and mates. 1.2–1.4
restart at 1.1. `half-moves none|rank|file` resumes at 1.1, 2.R1 or 2.F1
respectively; `rank-step2`, `file-step2`, `rank-step3` and `file-step3` resume
the trap mate after 2.R5/2.F5 Check with mate trap at its first or second move
(the names keep the earlier step numbers). A move followed by `:2` or `:3` leads
to that move after Black's reply. The game driver retains the current move
of 0.1 or 0.2.

## KRK quarter-board

For quarter-board play, initialise `Play::new` once and call
`play.moves(king, rook, black)` once on each White turn. The call enters a remembered
Quick task when required. 1.1 and 2.1, both named Rare corner start, start
the task, the rare corner start mate, when corner opposition applies. `play.labelled_moves` returns the
same moves with their public label: a task move is labelled by the rule that
started the task and its step, for example `1.1(2) Rook waiting move`. Once Quick starts, the method continues it through mate, including
positions outside its entry geometry. It supplies the prescribed rook move:
mate immediately from a sufficiently distant file/rank, or place the rook two
files/ranks inward, make its one-square waiting move, and mate. Our king stays
fixed. The retained counter identifies the next step of this sequence; it is not
a search depth or a choice among forced mates. 3.2 records that our king has reached a king shrink target.
On the following White turn, 3.2's second step supplies the unique rook move restoring the
quarter cage, completing the manoeuvre within phase three. The instruction
words this step as one square across the line our king shares with the rook,
towards Black's king (2026-11-14); the controller identifies
the corner from Black's side of both current rook lines and explicitly keeps
that corner in the restored cage, which is the same move. Neither the corner nor the previous quarter cage size needs to be remembered across Black's reply. Ordinary phases never
consult an optimal-mate table.

The quarter method remembers when 5.R2/5.F2 has played its waiting move.
Only that pending second step, labelled 5.R2(2)/5.F2(2), authorizes the mate
from a position without a quarter cage. The same board reached through 1.3 must build a quarter cage under phase two;
it cannot enter the mating phase from geometry alone.

The quarter method starts with its first applicable phase. In connection,
1.2 creates any guarded quarter cage and advances directly to phase three;
1.3 connects without a quarter cage and advances to phase two. 1.4 moves the rook to
our king's file or an adjacent file, or our king's rank or an adjacent rank,
on a square not attacked by Black, then retries 1.1. It stores no guarded
target. Black's reply can create corner opposition,
and omitting that check admits stalemate. The 2026-10-12
[connection refinement](../decisions/krk-quarter-phase-zero-connection.md)
preserved every move, reply, remembered state and mating bound at that revision;
only the connection rule labels were split or renamed. The later
open-1.2 adoption removed area minimisation. The historical complete-mating-task
adoption allowed every forced mate within three White moves. On 2026-10-30 that
search was replaced by the explicit rook sequence in the current mating task;
the calls in 1.1 and 2.1 and ordinary phase progression remain in place.

The quarter cage is geometric, counted with its rook walls. Guarding is
explicit in 1.2/2.2/2.3/3.1 and in the rook step of 3.2.
3.1 retains only strictly smaller quarter cages on the same side of Black's rank
and file, then selects the smallest resulting quarter cage. Its non-crossing
shrink uses only one axis; crossing is not an optional instruction.
3.1 and 3.2's rook step queue phase four when their rook move produces a one-rank quarter cage or one-file quarter cage; otherwise they restart 3.1. 3.2's king step commits to its rook
step after Black replies, without another condition or phase-entry check.
The CLI labels that second step 3.2(2) (rule 3.2, step 2); it is not a separately selectable rule.
3.3 Approach applies when our king is at king distance two from both king
shrink targets and keeps both steps, along its rank onto the rook's file and
along its file onto the rook's rank. 3.4 King waiting move then selects the only king move
that breaks opposition and keeps the rook guarded if the kings are in
opposition. Otherwise it moves our king into opposition. Both restart 3.1. The controller keeps the identifiers `R4` for
3.3 and `R3` for 3.4.
The two targets are the squares next to the rook
towards Black, one on its rank and one on its file.
Reached phase exit states take priority over restarts. 5.R2/5.F2 continue
directly with their second step, the mating move, after Black's reply.

One-square confinements with connected king and rook belong to Quick at startup
and cannot be created by ordinary shrinking. They therefore need no rank/file
choice in phase four.
The stateless `quarter::rule_moves` inspector omits Quick and can return
`4.R3` with no move in four such positions; use `Play::new` for a complete game.
3.2's state records target arrival when every offered king move steps onto a
rook boundary and removes the quarter cage. 3.2's rook step restores the quarter cage after every
Black reply, without rechecking phase-three entry.

## KQK Knight Follow

The queen controllers share rectangle geometry in `kqk::geometry`. Knight Follow uses its own support mating square, two diagonal steps from the corner. The frozen queen methods retain their own finishing tables.

For Knight Follow, initialise `Play::new` once, obtain `play.moves(king, queen, black)`,
choose an action and call `play.advance(action)` before Black replies.
Each action carries its next phase. Phase zero is the corner
mate ([record](../decisions/kqk-knight-follow-establish-knight-distance-2026-11-25.md)):
`Play::new` selects it when Black's king is in a corner, our king guards the
square diagonally next to that corner and the queen can move there. It is
checked at the start only; phases go forward.
When 1.1 builds no cage, 1.2 moves a queen that is off the edge to any edge
square Black's king does not attack; such a move can be checkmate. 1.3 moves a
queen on the edge to a free corner Black's king does not attack, and 1.4 moves
a queen in a corner to another such corner. After each of them the phase is
read again from the position after Black's reply.
A 1.1 move completes phase one and queues phase two. After Black's reply,
phase two is entered only if there is no target cage and the queen is not at
knight distance. 2.1 moves the queen to knight distance, keeping a valid
quarter cage with the same corner, and proceeds to phase three. Otherwise 2.2
moves the queen to a rank or file next to that of Black's king, to a guarded or
unattacked square; after Black's reply play proceeds to phase three if the
queen is at knight distance and otherwise continues with 2.1 without
rechecking the phase's entry condition.

The quarter cage definition is geometric, and our king stays outside the whole
block. 1.1 and 2.2 supply their own safety conditions; knight-distance moves
are unattacked by Black. The six-square corner-knight blocks and the
four-square block with the queen diagonally next to the corner are excluded, so
only 0.1 and 4.1 move the queen to that square. A target cage skips phases two
and three and enters phase four.

The stateless `rule_moves` function and `moves` command inspect a starting
position. Stateful play must call `advance` after each selected action so
that phase zero and the entry to phase two are not rechecked. The replaced
one-shot shrink, the K1–K3 preparation and their measurements remain in the
historical records.

4.1 moves the queen to the fixed mating square once our king stands on
the support mating square. There is no global mate search or override.
In phase three, 3.1 Corner finish applies
when Black is in a corner and moves the queen to the reachable queen cage lock square of that
corner, without a target-cage search or a line-crossing test.
The move establishes the target cage in every reachable phase-three corner
position. 3.2 applies on an edge rank and moves the queen along its file;
3.3 applies on an edge file and moves it along its rank. Both require knight
distance from Black and restore it on the unique inversion destination,
which may cross Black's rank or file. 3.4 Follow keeps every permitted queen
move to a square at knight distance without crossing Black's rank or file,
whether or not the queen already stands at knight distance. It may establish
the target cage; when two moves are available, it may permit a continuing
move as well. A 3.4 move establishing the target cage completes phase three
immediately.
All phase-two and phase-three moves must preserve a quarter cage.
3.5 retains every legal king step outside the quarter cage, including steps increasing
the distance to Black. The quarter cage's walls remain excluded.
Phase four keeps the queen on the cage lock square. With our king on the
support mating square, 4.1 mates. Otherwise 4.2 steps along a rank or file
shared with the support mating square; 4.3 applies when our king is on the
edge and diagonally next to the queen, and steps orthogonally off that edge; 4.4
steps diagonally towards the square. For White Ke8/Qd7 against Ka8, the
target is c6 and 4.3 supplies Ke7. The controller keeps `Mate` throughout the
approach. It keeps the identifiers `M2` for 4.1 and `M1`, `M3`, `M4` for 4.2
to 4.4.

## Measuring all permitted play

The method functions return an empty set when an instruction supplies no legal
move. They do not silently fill that gap with a different controller, a general
mate search or an additional stalemate rule. Measurement reports that state as
a failure.

The shared measurement program builds a graph of **position plus method state**.
An edge contains one permitted White action and one legal Black reply. A mating
move has a terminal edge. The graph is solved only when every successor of a
state is known to mate; its value is one plus the maximum successor value.
Terminal mates cost one White move. Cycles and failed states remain unresolved.
No choice is pruned because another line is shorter.

The `graph` command exports nodes, distinct White choices, every Black reply,
rule labels, state memory and measured values as tab-separated records.
[`method_graph.py`](../tools/method_graph.py) independently replays all edges,
checks the legal starting population and reply completeness, then recomputes
the maximum fixpoint. Rule fixtures separately check instructed move sets and
memory. The graph checker verifies the exported choices; instruction alignment
also depends on those fixtures and review of the six method modules.

All executables publish one complete-implementation source identity, covering
the runtime files listed in `lib.rs`. Python recomputes it from source
before accepting a producer. Executable SHA-256 headers are observations, not
proofs of provenance. Theoretical method lengths ignore move-clock draw rules.

## Frozen queen controllers

The queen half-board controller has its own `Play`, `Action` and rule
selection. It uses KQK legality from `kqk::position`. Geometric axis, separating
line depth, edge-line tests and rank/file frames live in `board` and are shared
with the rook controller; neither controller calls the other. The knight follow
controller also uses the shared corner and empty-edge tests.

Initial axis selection and 1.1's deferred choice follow the same API pattern as
the rook half-board. 1.1, 2.R1 and 2.F1 exclude knight-distance destinations
when Black is in a corner, before minimizing depth. 2.R3/2.F3 supply a
diagonal check only in opposition with Black next to a corner on the board
edge and the queen two squares diagonally inward from that corner. The
existing half cage and opposition geometry already forces that distance.
2.R4/2.F4 supply the straight check; 2.R5/2.F5 approach the king square and
2.R6/2.F6 wait. No general stalemate or king-move
exclusion is used. Phase zero was removed on 2026-10-27
([record](../decisions/kqk-no-phase-zero-2026-10-27.md)); when the queen is a knight's move from a corner with Black's
king in or next to it, `Play::new` starts in phase one (`Phase::Build`) even
if a half cage exists. 1.1 also excludes knight-distance destinations relative
to any corner one square from Black, including diagonal neighbours, before
minimising depth. 1.1 explicitly ends a mating move; otherwise it proceeds to phase two after Black's reply.
`Play::ordinary` and
`allowed_moves` inspect ordinary rules directly and therefore assume an
ordinary continuation; use `Play::new` for legal starts and preserve its state.

Knight-distance and corner-opposition geometry live in `board`; immediate
mate enumeration lives in `kqk::position`. Both queen controllers use these
mechanics directly and keep their own priorities and continuations.
The former evade rules are removed. Rank and file rules are numbered
consecutively from 1 to 6. The CLI selector is
`kqk_daniel --half`; the knight follow default is preserved. `kqk_validate.py --half`
and `kqk_pgn.py --half` select the same new method in the Python tools.

The queen quarter-board controller, `kqk::quarter::Play`, implements
every phase since 2026-10-17 and is selected by `kqk_daniel --quarter`;
`kqk_validate.py --quarter` and `kqk_pgn.py --quarter` select it in the
Python tools. It
remembers each rule's written continuation: proceed to a phase with entry
checks, 1.2's conditional quarter cage exit, continue with 1.1, 3.1, 4.1 or 5.1,
and 3.1's final-cage exit after Black's reply. Where the text supplies no move
it supplies none. Phase zero B was removed on 2026-10-27; with the queen a
knight's move from Black's corner and no corner opposition, phase one builds
the quarter cage.
`tools/checks/kqk_quarter_document_model.py` models the text independently
and compares every state; see the [complete verification](../decisions/kqk-quarter-complete.md).
The earlier [full written-method test](../decisions/kqk-quarter-full-method.md)
checks the complete sequence independently, including threefold repetition
on either turn. Its scoped Rust comparison preceded the complete controller.
The module's phase functions implement 2.1's maximum queen shrink and
merged phase three's 3.1–3.5. 3.1 creates the smallest one-line quarter cage available
with one queen step along its rank, file or diagonal;
3.2, 3.4 and 3.5 return to 3.1 after Black's reply. Rule 3.3 first moves
our king onto a queen shrink target, except into opposition with Black on an
edge, and remembers the compulsory guarded rank/file queen restoration. Its
second step is labelled 3.3(2). The restoring queen move determines whether
to proceed to phase four or restart 3.1 after Black replies; there is no
intervening cage or phase-entry check. Queen shrink targets include dimensions
of two, and 3.5 keeps support for the same target when the manoeuvre is
unavailable. 3.4 uses ordinary king distance to the nearest target, with legal
outside king moves checked separately. Phase three has both queen shrink targets, so this gives the same
nearest distance as the former calculation of a route outside the quarter cage. The exporter in
`examples/kqk_quarter_reduction.rs` and independent checker
`tools/checks/kqk_quarter_merged_check.py` compare every permitted choice and
Black reply, including all tied diagonal 2.1 moves. They check termination
separately from move availability. The reduction-check entry point delegates
to this current checker; its older selector remains a historical research model.
Output under `target/` is provisional working-tree data, not permanent evidence
for a committed adopted build. The old F-phase checker and removal experiment
retain the superseded model for research; they do not validate the current rules.
Phases four and five are implemented and exported by
`examples/kqk_quarter_finish.rs`. The current instruction comparison uses
`tools/checks/kqk_quarter_document_model.py`; the older
`tools/checks/kqk_quarter_finish_check.py` retains historical boundary wording
and mating labels and does not validate the current instructions.
The scope is every legal one-line quarter cage, including all eight finishing rows
and all tied king destinations. Blocks with the queen a knight's move from
their corner are not quarter cages; at startup, phase one handles them. 4.1/4.2
retain the one-line quarter cage with the same corner. The controller's coordinate
boundary checks express this condition on reached play. 4.3
uses the closest available outside destination and retains its step-away
case when our king already occupies the support mating square.
The instructions remove the king-queen connection requirement. The obsolete
connected-piece controller, its
method-specific checkers and tests have been removed. Queen `--quarter` selects the complete unconnected method.

## Verification history

Earlier measurements, controller revisions and their source identities are in the
[implementation verification history](../decisions/development/implementation-verification-history.md).
