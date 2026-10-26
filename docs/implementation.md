# Example implementation

The five method documents are authoritative. Their shared definitions are
maintained in the [glossary](glossary.md), with complete copies in each method
for self-contained reading and review. The obsolete connected-piece queen
quarter-board controller has been removed. Source comments carry a rule
reference, a state contract or a technical invariant when that helps a reader.
They do not repeat whole instructions or describe how the method was developed.
Each rule's result contains all allowed moves; sorting only gives a stable
presentation order.

| Method | Entry point | Remembered state | Rule structure |
| --- | --- | --- | --- |
| [Half-board](methods/krk-half-board-method.md) | [`krk::half::Play`](../src/krk/half.rs) | phase-one or phase-two continuation; held axis; Z1/Z2 orientation and step | phase-zero Z1–Z2, phase-one B1–B4, phase-two direction selection and FR1–FR6 / FF1–FF6; optional FR0/FF0 |
| [Quarter-board](methods/krk-quarter-board-method.md) | [`krk::quarter::Play`](../src/krk/quarter.rs) | mating allowance; pending rook step of R2; mate after MR2/MF2 wait | phase-zero Z1, C1–C4, B1–B4, R1–R4, FR/FF, MR/MF |
| [KQK](methods/kqk-knight-approach-method.md) | [`kqk::knight_approach::Play`](../src/kqk/knight_approach.rs) | phase entry, including after K2 | phase-zero ZA1 and ZB1, C1–C3, K1–K3, F1–F4, M1–M2 |
| [KQK half-board](methods/kqk-half-board-method.md) | [`kqk::half::Play`](../src/kqk/half.rs) | held axis; B1 continuation; corner finish corner and orientation | zero A ZA1; zero B ZB1–ZB7; phase-one B1–B4, phase-two direction selection and FR1–FR6 / FF1–FF6 |
| [KQK quarter-board](methods/kqk-quarter-board-method.md) | [`kqk::quarter::Play`](../src/kqk/quarter.rs), all phases | Each rule's written continuation, including local startup finish | zero A ZA1; zero B ZB1–ZB5; B1–B4, A1, R1–R4, L1–L3, M1–M2 |

Squares are numbered a1 = 0 through h8 = 63. A move result is the new White
king square and new rook/queen square. Black's square is unchanged until the
reply. Input positions must be legal, White to move and have exactly the named
three pieces.

For half-board play, initialise `Play::new` once at the beginning of a game.
Obtain `play.moves(king, rook, black)`, choose an action, and call
`play.advance(action)` before applying Black's reply. The action carries the
axis to hold on the following turn. A B1 move leaves that choice open. If both
axes qualify on the following turn, both instructed continuations are offered.
Phase two starts with a direction-selection subsection, followed by the
rank and file playing rules. The first move in that phase selects the axis
and plays on the same White turn: a sole half cage fixes its axis, while both
half cages with no held axis retain moves from either direction. Selection has
no separate move action or rule label. It also applies when a half cage already
exists at startup, so phase one is skipped.
The controller remembers whether the last instruction said to continue with
B1 or proceed to phase two. B2–B4 return directly to B1 without rechecking
phase one's entry condition. B1 advances to phase two after Black's reply,
and phase two never falls back to phase one. These continuations remain
distinct even on hand-set board-and-memory states that cannot arise in play.
Core rank and file play have six rules each and keep their chosen axis.
`Play::optimized` includes FR0/FF0 first on each turn; when a switch qualifies,
only switching moves are offered for that chosen direction. The initial choice
remains free when both half cages exist. `--half-optimized` selects this extension in the CLI.
The historical one-strip experiment retains its earlier freely declined
ordinary switches through `allowed_moves_with_switches`.
FR6/FF6 wait by moving to the far edge, or one square inward when already there.
See the [optimization verification](../decisions/krk-half-optional-optimization.md).
Z1 (kings sharing a rank) and Z2 (kings sharing a file) each execute their
prescribed three rook moves as one remembered sequence. The starting orientation
determines the rule label throughout; Black's replies do not restart the check.
`half-moves none|rank|file` resumes at B1, FR1 or FF1 respectively, without
rechecking phase entry. The regular `moves` command uses `Play::new` for
initial phase entry and direction selection.

The queen half-board controller has its own `Play`, `Action` and rule
selection. It uses KQK legality from `kqk::position`. Geometric axis, separating
line depth, edge-line tests and rank/file frames live in `board` and are shared
with the rook controller; neither controller calls the other. The knight approach
controller also uses the shared corner and empty-edge tests.

Initial axis selection and B1's deferred choice follow the same API pattern as
the rook half-board. B1, FR1 and FF1 exclude knight-distance destinations
when Black is in a corner, before minimizing depth. FR3/FF3 supply a
diagonal check only in opposition with Black next to a corner on the board
edge and the queen two squares diagonally inward from that corner. The
existing half cage and opposition geometry already forces that distance.
FR4/FF4 supply the straight check; FR5/FF5 approach the king square and
FR6/FF6 wait. No general stalemate or king-move
exclusion is used. Phase zero A supplies a corner-opposition mate; phase
zero B contains the complete corner finish. ZB1 creates the final cage immediately
when possible. Otherwise ZB2 prepares the queen two diagonal steps inward
from the remembered corner. ZB3 creates the final cage; if it cannot, ZB4
moves our king orthogonally towards the queen's rank or file, and after
Black's reply ZB5 creates the final cage without a condition. The controller
remembers this step as `AfterKingStep`. Every ZB1/ZB3/ZB5 queen move
establishes the final cage before Black replies. ZB6 approaches the support
mating square outside the final cage; ZB7 moves the queen to the mating square. B1 also excludes knight-distance destinations relative
to any corner one square from Black, including diagonal neighbours, before
minimising depth. B1 explicitly ends a mating move; otherwise it proceeds to phase two after Black's reply;
both phase-zero parts are used only at startup. `Play::ordinary` and
`allowed_moves` inspect ordinary rules directly and therefore assume an
ordinary continuation; use `Play::new` for legal starts and preserve its state.

Knight-distance and corner-opposition geometry live in `board`; immediate
mate enumeration lives in `kqk::position`. Both queen controllers use these
mechanics directly and keep their own priorities and continuations.
The former evade rules are removed. Rank and file rules are numbered
consecutively from 1 to 6. The CLI selector is
`kqk_daniel --half`; the knight approach default is preserved. `kqk_validate.py --half`
and `kqk_pgn.py --half` select the same new method in the Python tools.

The queen quarter-board controller, `kqk::quarter::Play`, implements
every phase since 2026-10-17 and is selected by `kqk_daniel --quarter`. It
remembers each rule's written continuation: proceed to a phase with entry
checks, B2's conditional queen quarter cage exit, continue with B1, R1, L1 or M1,
ZB2's pending ZB3, the local ZB4/ZB5 startup finish, and R1's final-cage
exit after Black's reply. Where the text supplies no move it supplies none.
Startup checks zero A before zero B. ZB1 and ZB3 continue directly with ZB4
after Black replies, without a phase-five entry check. The local finish
uses the same moves as ordinary M1/M2 and keeps its own labels through mate.
`tools/checks/kqk_quarter_document_model.py` models the text independently
and compares every state; see the [complete verification](../decisions/kqk-quarter-complete.md).
The earlier [full written-method test](../decisions/kqk-quarter-full-method.md)
checks the complete sequence independently, including threefold repetition
on either turn. Its scoped Rust comparison preceded the complete controller.
The module's phase functions implement A1's maximum queen shrink and
merged phase three's R1–R4. R1 creates the smallest one-line cage available
with one queen step along its rank, file or diagonal;
R2–R4 return to R1 after Black's reply. Queen shrink targets include dimensions
of two, and R4 keeps support for the same target. R3 uses ordinary king
distance to the nearest target, with legal outside king moves checked
separately. Phase three has both shrink targets, so this gives the same
nearest distance as the former calculation of a route outside the queen quarter cage. The exporter in
`examples/kqk_quarter_reduction.rs` and independent checker
`tools/checks/kqk_quarter_merged_check.py` compare every permitted choice and
Black reply, including all tied diagonal A1 moves. They check termination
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
The scope is every legal one-line cage, including all eight finishing rows
and all tied king destinations. Blocks with the queen a knight's move from
their corner are not queen quarter cages; at startup, phase zero handles them. L1/L2
retain the one-line cage with the same corner. The controller's coordinate
boundary checks express this condition on reached play. L3
uses the closest available outside destination and retains its step-away
case when our king already occupies the support mating square.
The instructions remove the king-queen connection requirement. The obsolete
connected-piece controller, its
method-specific checkers and tests have been removed. Queen `--quarter` selects the complete unconnected method.

`kqk::geometry` contains shared inclusive-rectangle mechanics, safe queen quarter cage
geometry, outside king steps and final-cage detection. The finishing
coordinates shared by the half-board and knight approach controllers are the cage
lock square, support mating square and mating square. The quarter-board draft
uses the same coordinates in its instructions. Each controller keeps
its own rule priorities and continuations. No controller calls another controller.

For quarter-board play, initialise `Play::new` once and call
`play.moves(king, rook, black)` once on each White turn. The call enters a remembered
Quick task when required. Phase zero's whole entry (Z1) is checked at
startup; in C1 and B1 only corner opposition starts the task. Once Quick starts, the method continues it through mate, including
positions outside its entry geometry. It retains every move forcing mate within
the remaining allowance, which decreases after each White move; the three-move
limit is never restarted after Black replies. The bounded mating search is confined
to this instruction. R2 records that our king has reached a rook shrink target.
On the following White turn, R2's second step supplies the unique rook move restoring the
rook quarter cage, completing the manoeuvre within phase three. It identifies
the corner from Black's side of both current rook lines and explicitly keeps
that corner in the restored cage. Neither the corner nor the previous rook
quarter cage size needs to be remembered across Black's reply. Ordinary phases never
consult an optimal-mate table.

The quarter method remembers when MR2/MF2 has played its waiting move.
Only that continuation authorizes the post-wait mate from a position without
a rook quarter cage. The same board reached through C3 must build a rook quarter cage under phase two;
it cannot enter the mating phase from geometry alone.

The quarter method's startup checks are phase zero. In connection,
C2 creates any guarded rook quarter cage and advances directly to phase three;
C3 connects without a rook quarter cage and advances to phase two. C4 moves the rook to
our king's file or an adjacent file, or our king's rank or an adjacent rank,
on a square not attacked by Black, then retries C1. It stores no guarded
target. Black's reply can create corner opposition,
and omitting that check admits stalemate. The 2026-10-12
[connection refinement](../decisions/krk-quarter-phase-zero-connection.md)
preserved every move, reply, remembered state and mating bound at that revision;
only the connection rule labels were split or renamed. The later
open-C2 and complete-mating-task adoption removes area minimisation and widens
the mating task to every sequence within its original three-White-move limit.

The rook quarter cage is geometric, counted with its rook walls. Guarding is
explicit in C2/B2/B3/R1 and in the rook step of R2.
R1 retains only strictly smaller rook quarter cages on the same side of Black's rank
and file, then selects the smallest resulting rook quarter cage. Its non-crossing
shrink uses only one axis; crossing is not an optional instruction.
R1 and R2's rook step queue phase four when their rook move produces a one-rank
or one-file cage; otherwise they restart R1. R2's king step commits to its rook
step after Black replies, without another condition or phase-entry check.
The CLI labels that second step R2.2; it is not a separately selectable rule.
R3 moves aside from an attacked rook shrink target, and R4 keeps every orthogonal
king step guarding the rook; both restart R1. R4 compares no target distances.
The two targets are the squares next to the rook
towards Black, one on its rank and one on its file.
Reached phase exit states take priority over restarts. MR2/MF2 continue
directly to their mating instructions after Black's reply.

One-square confinements with connected king and rook belong to Quick at startup
and cannot be created by ordinary shrinking. They therefore need no rank/file
choice in phase four.
The stateless `quarter::rule_moves` inspector omits Quick and can return
`FR4` with no move in four such positions; use `Play::new` for a complete game.
R2's state records target arrival when every offered king move steps onto a
rook boundary and removes the rook quarter cage. R2's rook step restores the rook quarter cage after every
Black reply, without rechecking phase-three entry.

For KQK, initialise `Play::new` once, obtain `play.moves(king, queen, black)`,
choose an action and call `play.advance(action)` before Black replies.
Each action carries its next phase. At startup only, phase zero A (ZA1)
recognises a black king in a corner with our king on a bordering edge and one
square between the kings. It retains every mate in one. Phase zero B (ZB1)
follows it. Ordinary phases do not check either.
A C1 move completes phase one and queues phase two. On the next White turn,
after Black's reply, phase two is skipped if the queen is at knight distance.
Phase three then requires only that the final cage is absent. Reaching a final
cage queues phase four directly.
The queen quarter cage definition is geometric. queen quarter cage size counts the whole inclusive
block, and our king must remain outside it. Queen safety is stated locally
in C1 and K2; knight-distance moves keep the queen unattacked. A block with
the queen a knight's move from its corner, exactly the six-square blocks, is
not a queen quarter cage. Four-square queen quarter cages are allowed;
the guarded startup mates are selected by ZB1 before queen quarter cage building. The historical
unattacked-square filter and its correction are recorded in
`decisions/kqk-cage-size.md`. K2 establishes wall adjacency without comparing
queen quarter cage areas.
K1 completes phase two before Black's reply, so Black stepping out of knight
distance does not return play to that phase. Any move reaching the final
cage records phase four before Black replies, including K2 and K3;
arrival on the support mating square makes M2 applicable. After a non-final K2,
the controller remembers `ReachKnightDistance`, as after C1: if Black's reply
put the queen at knight distance, play proceeds to phase three; otherwise K1
is tried. The former separate `ContinuePreparation` state, which always tried
K1, was removed on 2026-10-27
([record](../decisions/kqk-k2-knight-distance-2026-10-27.md)). The stateless
`rule_moves` function and `moves` command inspect a starting position.

M2 moves the queen to the fixed mating square after the final cage is present
and our king has reached the support mating square. It does not search for a
mating move. ZA1 separately retains every immediate mate at corner opposition.
ZB1 handles queen knight distance from a corner when our king guards its
inward diagonal square, moving the queen there to mate. These startup
rules are not checked again later. Preparatory phases do not search for
mates or receive a general mate override.
C1 keeps every queen quarter cage and K1 every
permitted move to queen knight distance. If K1 has no move and neither queen
wall is adjacent to Black, K2 retains every move establishing that adjacency,
preserving the queen quarter cage with the same corner.
It has no area preference or separate
strict-shrink test. K1's priority excludes knight-distance moves from K2.
K3 creates the final cage; its queen move is unique whenever selected.
Phase two contains only queen moves and completes within three White moves.
In phase three, F1 Corner finish applies
when Black is in a corner and moves the queen to a cage lock square of that
corner, without a final-cage search or a line-crossing test.
The move establishes the final cage in every reachable phase-three corner
position. F2 applies when the queen is on an edge and
already at knight distance from Black. Invert makes the unique orthogonal inward
move to knight distance,
which may cross Black's rank or file. F3 Follow keeps every permitted move to
another queen square at knight distance without crossing Black's rank or file.
Follow may establish the final cage or, when two moves are available, permit
a continuing move as well. A Follow move establishing the final cage completes
phase three immediately.
All phase-two and phase-three moves must preserve a queen quarter cage.
F4 retains every legal king step outside the queen quarter cage, including steps increasing
the distance to Black. The queen quarter cage's walls remain excluded.

Phase four keeps the queen on the cage lock square. M1 retains every legal
king destination outside the queen quarter cage with minimum king distance to the support
mating square. Its continuation records `Mate` when that square is reached.
M2 then moves the queen to the mating square. For White Ke8/Qd7 against Ka8,
the support mating square is b6 and Ke7 is the only allowed step.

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
also depends on those fixtures and review of the four method modules.

All executables publish one complete-implementation source identity, covering
the runtime files listed in `lib.rs`. Python recomputes it from source
before accepting a producer. Executable SHA-256 headers are observations, not
proofs of provenance. Theoretical method lengths ignore move-clock draw rules.

The [fixed-square finish verification](../decisions/kqk-fixed-finish.md) checks
all 193,772 knight approach states against the Python instruction model and replays
every graph edge independently. All 144,508 legal starts mate under every
permitted choice and reply, with maximum 33 White moves. The half-board move
graph is unchanged apart from Z5's descriptive label; the rook methods and
unfinished queen quarter-board graph are unchanged.

## Verification history

The following results describe their named earlier revisions. The fixed-square
finish above supersedes the target-band finish in those knight approach records.

The KQK [king-distance verification](../decisions/kqk-h4-king-distance-adoption.md) recorded
144,508 / 144,508 legal starts mating under every permitted continuation,
with a maximum of 32 White moves. Its independent instruction alignment covered
all 173,468 states and 474,768 White choices, including every next phase.
Phase two completes within two White moves under every tied K2 choice
and legal Black reply.
The graph is independently replayed and its longest-line values recomputed.
The mean longest line is 14.295983613 White moves. The KRK implementations
are unchanged.

The explicit move-order update, source `0c7796e35a1a488f`, retains all 144,508
mating starts, the maximum of 32 and the same mean. Recording final-cage
completion before Black replies merges method states: that graph has
172,612 states and 472,680 White choices.
The version of `review07_check.py` current at that update verified every choice
and next phase against its independent
counting-based cage model; this does not resolve the geometric definition
discrepancy above. That model describes the rules as they stood then, not
today's. The retained checker now models the later F4 adoption at `3660e4f`,
source `296768064c0f1e99`; it is not the tag's release 0.2.0 checker. The current
method is verified by `tests/evidence_harness.py` and
`tools/checks/kqk_knight_document_model.py`, which reads the current text;
`kqk_current_rule_check.py` is the historical band-era comparison.
At that update, all 28 KQK instruction tests, formatting and clippy passed. The full test suite
stopped when Windows Application Control blocked the unrelated
`half_instructions` executable (error 4551).

The later T2 change uses distance to Black rather than to the target band,
source `4d9db532e3f2933b`. The exhaustive runtime audit still mates from all
144,508 starts, with maximum 32 and 172,612 reachable states. The mean longest
line rises to 15.154122955 White moves. An independent enumeration of all 848
legal active final-cage positions confirms every phase-four choice preserves
the band and reaches it; phase four now takes at most nine White moves,
compared with six before. T2's choices differ in 128 final-cage positions.
For Ke4/Qb4 against Ka2, it now permits Kd3, Kd4 and Kd5; the former rule
permitted only Kd3 and Kd4. The Kd5 move reduces distance to Black but keeps
distance to the band unchanged.
Formatting and release compilation pass. Windows Application Control blocked
execution of the updated KQK instruction tests and the full independent graph
checker (error 4551); these runs are not recorded as passing.

The 2026-10-10 entry-condition clarification, source `2b376efdf088c825`, checks
phase-two entry after Black's reply to C1. Phase three requires only no final
cage. The audit retains 144,508 mating starts, maximum 32 and mean 15.154122955.
The current graph has 171,108 states and 470,400 White choices; the independent
checker agrees on every move and next phase. Comparing all 94,880 C1 successor
states in the earlier graph confirms the same permitted next moves and later
phases: 15,968 cases now use K1 instead of F3, and 392 use K2 instead of F1.
All 28 KQK instruction tests pass at this source. The valid-cage definition
discrepancy remains a separate open issue.

The 2026-10-10 interior-size update, source `3edcd7af1b1d79d8`, resolves that
validity discrepancy: all 80,980 safe cage placements agree with the former
runtime filter. K2's area measure changes choices in 1,168 reachable instruction
states. All 144,508 legal starts still mate under every choice and reply;
the maximum remains 32 and the mean longest line becomes 15.147977967.
The independent geometric instruction checker agrees on all 171,108 states
and 470,352 White choices, including their next phases. Phase two still takes
at most two White moves. See the [cage-size verification](../decisions/kqk-cage-size.md).
K2 and F3 now explicitly check for the final cage after White's move, then
advance to phase four after Black's reply or restart K1/F1 otherwise. This
matches the runtime's recorded final-cage completion. The separate rule-priority
gap left by shortening "How to perform the instructions" remains open.

The 2026-10-10 T2 correction restores distance to the target band; distance
to Black was a slip of the pen. Source `c9bda8d47ee924c4` retains all 144,508
legal starts mating under every choice and reply, maximum 32 White moves,
and mean longest line 14.290004706. The independent instruction checker agrees
on all 171,108 states and 470,360 White choices, including every next phase.
An independent enumeration of all 848 active final-cage positions confirms
that phase four preserves the final cage and completes within six White moves.
The Ke4/Qb4 versus Ka2 regression now allows Kd3/Kd4 and excludes Kd5.
Formatting, release compilation and clippy pass. Windows Application Control
blocked the library and KQK instruction test executables (error 4551), so those
tests are not recorded as passing at this source.

The 2026-10-12 adjacency-preparation adoption, source `4551d43e2955e6a7`,
uses K1 knight distance, K2 wall adjacency, K3 final cage, with no cage-area
comparison. Its direct K1 restart after K2 is stored separately from phase
entry. The full proposal/controller comparison agrees on all 193,772 states,
520,928 White choices and 1,765,008 Black-reply edges. All 144,508 starts
mate, with maximum 32 and mean longest line 14.722672793; phase two takes
at most three White moves. All 58 Rust tests pass under WSL, while the
native Windows production binary passes the full alignment and 400 complete
game replays. See [adoption verification](../decisions/kqk-knight-adjacent-finish-adoption.md).
