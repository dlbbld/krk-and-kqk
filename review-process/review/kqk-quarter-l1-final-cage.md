# KQK quarter-board: L1 reaches the final cage before M2

Reviewed commit: `e2dc75fbc4f6e7a0d9ad5cab13cb1779a4493f28`.
Runtime source identity: `56830c5f8fb69c2e`.
Codex, 2026-10-22. Daniel approved the example and intended route.

## LF1 — Adopted playing change

L1 now excludes reaching or crossing Black's rank or file. This deliberately
changes the old literal reading, which prescribed Qd7# from Kc6/Qf7 against
Kd8. That old mate was not a code invention, but failed phase four's stated
final-cage result. The example now follows Kb6/Kc8, Qe7/Kb8, Qd7/Ka8 and
Qb7#, labelled L3, L2, L1 and M2. L2 and the other playing rules are unchanged.

## LF2 — Full validation

Independent document-model comparison: 293,144 reached states, zero move or
rule differences, zero missing instructions or recorded failures. Independent
graph replay verifies every move/reply and successor, all longest-line values
and no threefold path on either turn. All 144,508 starts mate, maximum 37
White moves, sum 2,245,292. All 3,608 reached L1 choices are nonterminal;
each Black reply produces the final cage. The saved PGN matches the graph.
All 98 native Rust tests pass; the example works in all eight orientations.
Packet/repetition controls, text checks, document gates and formatting pass.
Complete fresh move counts preserve the existing uniqueness markers.

## LF3 — Checker corrections and retained identities

The first document comparison exposed stale M1/M2 labels in that checker,
not different moves. Its failed output is retained. The new graph check's
initial pre-Black final-cage assertion was too strong: a checking L1 move
can force Black into confinement. The corrected check uses the written timing
and still rejects terminal L1 moves. Its historical repetition helper also
needs an explicit B4/B3 and M1/M2 context-label adaptation. No playing fix is
hidden in these checker corrections. Original and final checker commits,
LF hashes, exact runtime reconstruction and measured evidence are permanent
in `decisions/kqk-quarter-l1-final-cage.md` and its evidence directory.

## LF4 — A1 terminal choices remain a separate question

The graph contains 200 terminal A1 choices. Fresh Kb6/Qd7 against Ka8 plays
A1 Qb7#, creating a smaller four-square cage. This is outside the approved
L1 change; no global ban on early mates or new A1 exclusion is adopted.
TASKS retains the broader phase-result audit. The review prompt now requests
that unexpected terminal outcomes be reported distinctly from chess success.
The older independent Gemini/Grok evidence remains frozen and does not claim
an independent derivation of the changed method.

## LF5 — Explicit red-flag requirement for future reviewers

Follow-up to `beb3fd4`, unchanged runtime `56830c5f8fb69c2e`.
Daniel requested prominent reporting when the actual continuation differs
from the instructions, including a mate before a required Black reply.
Both first-reading and measurement templates now require the exact heading
"DEEP RED — INSTRUCTION/CONTINUATION MISMATCH", a concrete position,
remembered state, selecting rule, quotation and witness line. Such findings
cannot be omitted under the three-wording-point limit, dismissed because a
move wins, or silently repaired. Chess success and instruction compliance
are reported separately; unresolved red findings preclude claiming full
instruction compliance. Explicitly authorized terminal tasks are distinguished
from these mismatches. PROJECT_DNA and publication-readiness retain the
standing requirement; frozen review packets and playing rules are unchanged.

## LF6 — Daniel's Qb2 witness confirms the open A1 red finding

Reviewed follow-up `0851f70`, runtime `56830c5f8fb69c2e`.
Fresh Kc6/Qb2 against Ka8 already has the 14-square a8-b2 cage, with our
king outside. Phase one is skipped and the controller selects A1 Qb7#.
The four-square cage is permitted. Independent python-chess confirms both
the legality and mate, with no Black reply. **DEEP RED — INSTRUCTION/
CONTINUATION MISMATCH:** A1's "Then after any Black move, proceed to phase
three" cannot occur. The FEN, rule, fresh-start memory and one-move witness
are extracted into the permanent L1/A1 record and TASKS. No playing change
has been adopted. This example concerns A1; the retained full graph has no
terminal B1 choice.

## LF7 — Cage-based L1/L2 wording proposed for discussion

Reviewed follow-up `3c9ec27`, runtime `56830c5f8fb69c2e`.
"Retaining a one-line cage with the same corner" expresses the current
boundary restriction on reached play. Reaching a Black line loses the cage;
crossing changes its corner. The qualification is necessary: Ka1/Qg8 against
Kh6, Qg4 retains a one-line cage but changes h1 to h8. L2's current cage
condition already excludes reaching, so its existing wording does not permit
the L1 early-mate case. The current full-graph L1 result check and geometric
side argument establish the proposed wording's intended scope; arbitrary
forced phase-zero continuations are not included in that claim.
Keep both safety conditions and all other L2 filters/minimization. Recommend
shared L1/L2 rather than duplicate rank/file versions. The proof, witness and
open recommendation are extracted into the permanent record and TASKS.
No playing document, controller or frozen review input was changed.

## LF8 — A1 terminal branch recommended; B1 has no terminal choices

Reviewed follow-up `66c96dc`, runtime `56830c5f8fb69c2e`.
Daniel prefers keeping A1's mating moves and proposes an explicit mate-or-
Black-reply continuation. This is recommended: it authorizes the terminal
outcome without changing candidate selection. This turn assesses the proposed
wording; playing documents and controller remain unchanged.

B1 does not mate when reached by the current instructions. The retained
complete graph has 78,096 B1 states, 360,968 B1 White choices and zero
terminal B1 choices. The raw graph hash was checked against the retained
full-graph receipt before this direct count; its counts agree with the
retained move-choice snapshot and terminal-rule inventory. This includes
all legal starts and all reached continuations, not arbitrary forced B1
calls. The recommendation, scope and evidence are extracted into the
permanent L1/A1 record and TASKS.

## LF9 — Approved cage-based wording implemented and compared

Reviewed commit `3c79d61c1ee6bf204f7368293ae802f463655f25`, unchanged runtime
`56830c5f8fb69c2e`. Daniel approved "retaining the one-line cage with the
same corner" in L1 and L2. Both availability conditions now use it; safety,
L2 minimization, forbidden cages and continuations are unchanged. The example
explanation and implementation guide align with that wording. No production
controller change is required.

The literal model uses cage/corner retention rather than the old boundary
formula. A committed comparison checks all 13,072 reached phase-four states
against the exact previously verified full graph: zero candidate or rule
differences. Graph identity and expected subset size are checked. The retained
result, LF checker/model identities, reproduction and adopted wording are
extracted into the permanent L1/A1 record; TASKS marks this item complete.
Six packet controls, continuation wording, document gates and whitespace checks
pass. This follow-up does not adopt the separately discussed A1 exception.

## LF10 — First-round evidence is diagnostic and replaceable

Follow-up to `622689c`, unchanged runtime `56830c5f8fb69c2e`.
Daniel clarified that the methods are not finished and this first independent
round is for finding and correcting problems, not final confirmation.
A further round must review the revised instructions. After replacement
results have been received and recorded, superseded first-round results and
redundant artifacts may be removed; Daniel does not require a permanent
historical collection. No deletion is requested now. Current decisions,
unresolved work and necessary current evidence must survive later cleanup,
with affected references updated. The standing plan is extracted into
PROJECT_DNA, publication-readiness, AGENTS, CLAUDE and TASKS. Active-round
isolation/freezing still applies; no source history or review artifacts were
deleted in this follow-up.

## LF11 — Four-square A1 ending checked in both directions

Method snapshot `fa3888d`; checker snapshot
`4bdff9c7d654fdf548f807b9f4fdb1c1a27ec024`.
Runtime remains `56830c5f8fb69c2e`.
Daniel proposes explicitly finishing if A1 makes a four-square cage,
otherwise continuing after Black's reply. The check confirms that this is
an exact distinction on reached play: all 131,720 A1 choices were classified,
with 200 four-square results, exactly the 200 mating choices, and no mismatch.
Independent chess mechanics also confirm mate for all 20 guarded four-square
placements with our king outside the cage. A1's safety condition forces that
guard because Black is adjacent to the queen. The bare geometric definition
alone would not establish mate for an unguarded queen.
The proof, proposed wording, checker identity and reproducible result are
extracted into the permanent L1/A1 record and TASKS. No playing instruction,
controller or frozen initial-review input has been changed. The proposal is
recommended for adoption; this is local checking, not a final-method verdict.
