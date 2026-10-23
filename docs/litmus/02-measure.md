# Measure the frozen implementation: {{METHOD_NAME}}

Use your saved first-stage interpretation and implementation. Record SHA-256
hashes of the instruction input, reading and method source before measuring.
You may add a generic measurement harness. Keep the method selector unchanged;
if it needs a correction, preserve the original result and report the problem.
Any revised interpretation or implementation is a separate run.

Enumerate every legal position with exactly White's king and {{PIECE}}, Black's
king, and White to move. Use half-move clock zero, no castling rights and no
en-passant square. Derive and report the number of starts independently. Run
only the supplied method; do not add an optional extension from elsewhere.

For every start, explore every permitted White candidate and every legal Black
reply, including all tied choices. Do not select convenient, shortest or random
White moves. The state must retain the method's required memory, not just piece
squares. Preserve distinct interpretations as separate results.

For the chess-outcome statistics, a start succeeds only if every permitted
continuation reaches checkmate.
Missing or illegal instructed moves, stalemate, loss of the {{PIECE}}, a possible
draw or non-terminating play are failures. Check repetition on actual board
history, on both turns, rather than just looking for cycles in method memory.
State explicitly if repetition or the fifty-move limit was not checked; the
test is incomplete if a required check could not be completed. A failure on
one branch cannot be hidden by a successful branch.

**DEEP RED — INSTRUCTION/CONTINUATION MISMATCH.** Also audit every stated
phase result and rule continuation on every permitted branch. If a rule
requires a Black reply and subsequent continuation but its White move ends
the game, flag it prominently even when that move is checkmate, unless the
instructions explicitly authorize termination there. Do not silently add a
terminal-position exception, filter out the prescribed move, or treat winning
as resolving the mismatch. Give the FEN, method memory, selecting rule,
exact instruction quotation and a concrete witness line. Count affected
starts separately from chess-outcome failures. Report all such findings;
do not call the instructions fully confirmed while any remain unresolved.
Successful mating figures do not clear these red findings.

**One-move claims.** If the instructions mark rules as allowing exactly one
move, check that claim at every reached position where such a rule supplies
the move. Report each position where it supplies no move or several moves,
with FEN, method memory, rule, exact quotation and a line reaching it.
Count affected starts separately. Explore every move found; do not reduce a
starred rule to one move. These findings do not change chess success, but
the instructions are not confirmed while any remain.

**Instruction gaps.** Count every labelled instruction-gap result from the
frozen selector as a missing-move failure, with its rule and a witness line.
Do not replace it with a default move to continue the search.

For each successful start s, let L(s) be its longest permitted mating line,
counted in White moves, including White's mating move. Report:

| Indicator | Result |
| --- | --- |
| Legal starting positions examined | |
| Starts that mate under every choice and reply | |
| Maximum L(s) across all starts | |
| Mean L(s), weighting each starting position once | |
| Failure types and number of affected starts | |
| DEEP RED instruction/continuation mismatches and affected starts | |
| One-move claim violations, rules and affected starts | |
| Instruction-gap results, rules and affected starts | |
| Exhaustive run and draw checks complete? | |

The mean is the average of per-start longest lines, not an average over games
or random choices. If any start fails or the run is incomplete, leave the
all-start maximum and mean undefined. You may separately report figures for
universally successful starts, naming that cohort and its denominator.
Failure categories may overlap; do not add them to obtain a total.

Retain reproducible measurement code and commands, the frozen source hashes,
and the full result in `measurement.md`. Include one longest-line FEN and PGN
with the selecting rule for each White move. If there is a failure, instead
prioritise a concrete FEN and complete line to it; for a loop show the repeated
board and method state. List any untested claim or interpretation needed.

Do not consult the author's results or code yet. Freeze these artifacts and
their hashes before any later comparison with the author's implementation.

Record the exact measurement harness's SHA-256 before running it and include
that identity in the result. Retain the original stdout/progress logs, command,
start/end dates, exit status and a machine-readable summary if produced. If a
log or graph was not saved, state that; do not recreate an original run log.
Any harness revision or graph reanalysis has a separate identity and must say
which version produced each result. Preserve previous versions and results.

Check the measurement harness with small controls for success, a failing choice,
cycles and repetitions on both turns across distinct method states. Distinguish
a second board occurrence from a claimable threefold repetition. These controls
test the harness, not the method. Do not let successful controls replace the
full-domain measurement or present an incomplete run as a complete result.

Keep the first-stage access record frozen. Supply a dated stage-two access
addendum listing model/provider/version if known, tools/libraries, all files
read, automatically loaded environment documents and every additional input.
Retain the original conversation/tool trace if available; otherwise state that
limitation explicitly.
