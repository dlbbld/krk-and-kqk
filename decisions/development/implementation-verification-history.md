# Implementation verification history

These records describe the named revisions. For the current controllers, see the [implementation guide](../../docs/implementation.md).

The 2026-11-01 split of Follow made 3.4 Restore knight distance (F4) and
3.5 Follow (F5), and renumbered the waiting move from 3.5 (F5) to 3.6 (F6).
On 2026-11-24 the two were merged again into 3.4 Follow (F4), and the waiting
move is 3.5 (F5) again. The moves are unchanged both times.
The 2026-10-27 inversion split renumbered former F3/F4 as F4/F5 under the earlier labels. Historical
records and pinned experiments below retain the labels of their measured source.

The [maximum-shrink adoption](../kqk-knight-max-shrink-adopted-2026-10-27.md)
checked the Knight Follow controller of that revision, replaced on 2026-11-25: 176,756 reached states,
270,736 instruction-model pairs, all 144,508 starts mating and maximum 33
White moves. Both-turn board-history checks find no third occurrence on a path.

The earlier [fixed-square finish verification](../kqk-fixed-finish.md) checked
all 193,772 knight follow states against the Python instruction model and replays
every graph edge independently. All 144,508 legal starts mate under every
permitted choice and reply, with maximum 33 White moves. The half-board move
graph is unchanged apart from Z5's descriptive label; the rook methods and
unfinished queen quarter-board graph are unchanged.

The KQK [king-distance verification](../kqk-h4-king-distance-adoption.md) recorded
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
at most two White moves. See the [cage-size verification](../kqk-cage-size.md).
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
game replays. See [adoption verification](../kqk-knight-adjacent-finish-adoption.md).
