# Example implementation

The three method documents are authoritative. Source comments carry a rule
reference, a state contract or a technical invariant when that helps a reader.
They do not repeat whole instructions or describe how the method was developed.
Each rule's result contains all allowed moves; sorting only gives a stable
presentation order.

| Method | Entry point | Remembered state | Rule structure |
| --- | --- | --- | --- |
| [Half-board](krk-half-board-method.md) | [`half::Play`](../src/half.rs) | held axis; Q1 orientation and step | startup Q1, P1–P3, CR1–CR6 / CF1–CF6 |
| [Quarter-board](krk-quarter-board-method.md) | [`quarter::Play`](../src/quarter.rs) | complete Quick task once entered | startup Q1–Q3, C, B, R, PR/PF, FR/FF |
| [KQK](kqk-cage-knight-method.md) | [`kqk::rule_moves`](../src/kqk.rs) | none | M1, F1, C1–C4, K1–K2 |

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
`play.moves(king, rook, black)` on each White turn. The call enters a remembered
Quick task when required. Q1–Q3 are checked at startup; only Q1 is checked in
C and B. Once Quick starts, the method continues it through mate, including
positions outside its entry geometry. The bounded mating search is confined
to this instruction. Ordinary phases never consult an optimal-mate table.

For KQK, call `rule_moves` on each White turn. All mating moves satisfying the
stated deadly-embrace preference are retained. C1, C2, C3 and C4 retain every
permitted queen destination. K1 keeps all distance-reducing legal steps outside
the cage; K2 keeps all qualifying knight posts. There is no arbitrary preference
for a square index or a smaller cage where the instructions leave a choice.

**F1 interpretation awaiting confirmation:** the implementation chooses every
legal king step outside the cage nearest the target band by Chebyshev distance.
This includes non-reducing steps when the direct approach is blocked. For White
Ke8/Qd7, Black Ka8, the band is a6/b6/c6 and the legal detour is Ke7. The written
instruction names Chebyshev distance but does not explicitly define blocked
approaches. This interpretation has been flagged to Daniel; it has not been
confirmed. Exhaustive measurement finds that all 848 starts selecting F1
reach mate under every allowed choice, with a maximum of seven White moves.
No shortest-path search is used in the method.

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

The current source passes all 30 Rust tests and the Python checks. Independent
complete-graph replay and maximum-value recomputation verify all 175,168 legal
starts for each KRK method. KQK has 14,576 starts leading to permitted cycles;
the full harness correctly fails that guarantee. See [the verification
report](../review/current-verification.md). Historical examples retain their
original source headers; new evidence identifies the current runtime source.
