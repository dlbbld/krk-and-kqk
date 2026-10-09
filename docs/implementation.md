# Example implementation

The three method documents are authoritative. Source comments carry a rule
reference, a state contract or a technical invariant when that helps a reader.
They do not repeat whole instructions or describe how the method was developed.
Each rule's result contains all allowed moves; sorting only gives a stable
presentation order.

| Method | Entry point | Remembered state | Rule structure |
| --- | --- | --- | --- |
| [Half-board](krk-half-board-method.md) | [`half::Play`](../src/half.rs) | held axis; Q1 orientation and step | startup Q1, P1–P3, CR1–CR6 / CF1–CF6 |
| [Quarter-board](krk-quarter-board-method.md) | [`quarter::Play`](../src/quarter.rs) | complete Quick task; R2 rook follow-up | startup Q1–Q3, C1–C3, B1–B4, R1–R2, FR/FF, MR/MF |
| [KQK](kqk-cage-knight-method.md) | [`kqk::Play`](../src/kqk.rs) | current phase | startup Q1, C1–C3, L1–L2, H1–H4, F1–F3, M1 |

Squares are numbered a1 = 0 through h8 = 63. A move result is the new White
king square and new rook/queen square. Black's square is unchanged until the
reply. Input positions must be legal, White to move and have exactly the named
three pieces.

For half-board play, initialise `Play::new` once at the beginning of a game.
Obtain `play.moves(king, rook, black)`, choose an action, and call
`play.advance(action)` before applying Black's reply. The action carries the
axis to hold on the following turn. A P3 move leaves that choice open. If both
axes qualify on the following turn, both instructed continuations are offered.
Q1 executes its prescribed three rook moves as one remembered sequence.
`half-moves none|rank|file` inspects an ordinary turn with the axis supplied
explicitly; the regular `moves` command applies the startup check.

For quarter-board play, initialise `Play::new` once and call
`play.moves(king, rook, black)` once on each White turn. The call enters a remembered
Quick task when required. Q1–Q3 are checked at startup; only Q1 is checked in
C and B. Once Quick starts, the method continues it through mate, including
positions outside its entry geometry. The bounded mating search is confined
to this instruction. R2 remembers the cage size before our king reaches the
shrink target. On the following White turn it supplies the instructed rook
shrink, completing the manoeuvre within phase three. Ordinary phases never
consult an optimal-mate table.

One-square confinements with connected king and rook belong to Quick at startup
and cannot be created by ordinary shrinking. They therefore need no rank/file
choice in phase four.
The stateless `quarter::rule_moves` inspector omits Quick and can return
`FR2` with no move in four such positions; use `Play::new` for a complete game.
R2's state records target arrival when every offered king move steps onto a
rook boundary and removes the cage. Those are exactly its target-arrival moves.

For KQK, initialise `Play::new` once, obtain `play.moves(king, queen, black)`,
choose an action and call `play.advance(action)` before Black replies.
Each action carries its next phase. At startup only, Q1 recognises a black
king in a corner with our king on a bordering edge and one square between
the kings. It retains every mate in one. Ordinary phases do not check Q1.
A C1 move completes phase one and
records whether it also reaches queen knight distance or the final cage.
The playing definition recognises four invalid corner pictures, with the queen
at knight distance from the corner and Black either there or diagonally adjacent
on a neighbouring edge square. Queen safety belongs to the cage definition.
For cage-building moves, the implementation retains its numerical filter for
at least two squares unoccupied by White and not attacked by White's king or
queen; Black's square counts if not attacked. The caging phases do not gain
early mating choices from a change in terminology.
L1 completes phase two before Black's reply, so Black stepping out of knight
distance does not return play to that phase. A move reaching the final
cage completes phase three;
arrival on the target band completes phase four. The stateless
`rule_moves` function and `moves` command inspect a starting position.

M1 retains every mate in one only after the final cage is present and our
king has reached its target band. M1 and Q1 test checkmate directly, without
applying any cage condition to the resulting position. Earlier phases do not
search for mates or receive a general mate override.
C1 keeps every valid cage and L1 every permitted move to queen knight
distance. L2 retains every strict shrink tied for the smallest resulting
cage size.
Phase two contains only queen moves. In phase three, H1 Corner finish applies
when Black is in a corner and moves the queen one square straight towards
the nearest board edge, without a final-cage search or a line-crossing test.
The move establishes the final cage in every reachable phase-three corner
position. H2 applies when the queen is on an edge and
already at knight distance from Black. Invert makes the unique orthogonal inward
move to knight distance,
which may cross Black's rank or file. H3 Follow keeps every permitted move to
another queen square at knight distance without crossing Black's rank or file.
Follow may establish the final cage or, when two moves are available, permit
a continuing move as well. A Follow move establishing the final cage completes
phase three immediately.
All phase-two and phase-three moves must preserve a valid cage.
H4 first reduces king distance if possible;
otherwise it keeps king distance unchanged. All king steps stay outside the cage.

Phase four keeps the queen fixed. F1 retains every legal king step onto
the target band; otherwise F2 reduces king distance to the nearest band
square, or F3 keeps it unchanged. For White Ke8/Qd7, Black Ka8, the band is
a6/b6/c6 and Ke7 is the only unchanged-distance step. The phase stores
`Mate` as soon as a king step reaches the band; phase five retains all
available mates without a shape preference.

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
also depends on those fixtures and review of the three method modules.

All executables publish one complete-implementation source identity, covering
the twelve runtime files listed in `lib.rs`. Python recomputes it from source
before accepting a producer. Executable SHA-256 headers are observations, not
proofs of provenance. Theoretical method lengths ignore move-clock draw rules.

The KQK [king-distance verification](../review/review08-h4-response.md) confirms
144,508 / 144,508 legal starts mating under every permitted continuation,
with a maximum of 32 White moves. Independent instruction alignment covers
all 173,468 states and 474,768 White choices, including every next phase.
Phase two completes within two White moves under every tied L2 choice
and legal Black reply.
The graph is independently replayed and its longest-line values recomputed.
The mean longest line is 14.295983613 White moves. The KRK implementations
are unchanged.
