# Instruction-aware exhaustive verification

This document explains a proposed research contribution for the publication:
the project's layered verification architecture. It describes the current
tools, not a new verification run or a new playing instruction. A manuscript
must identify the exact committed candidate, the methods covered and the
retained results supporting each claim.

## Proposed manuscript description

We developed a layered, instruction-aware verification framework for the
mating procedures. For each verified candidate, a finite graph represents
the legal starting positions, the method's remembered state, every permitted
White choice and every legal Black reply. Exhaustive graph analysis checks
termination in checkmate and the maximum game length. Complementary checks
test whether play follows the specified rules: their priorities, permitted
choices, continuations, phase exits and explicit conditions for ending the
game. Thus a successful mating result alone does not establish instruction
compliance. The framework also checks repeated board positions on both turns,
retains source identities and uses rejection controls to test the checkers.

This verification framework is part of the work to describe and evaluate,
alongside the mating procedures themselves. Its precise novelty relative to
earlier chess-strategy verification requires a literature comparison. Do not
claim that exhaustive endgame verification, or instruction-aware verification
in general, was first invented here.

## What "every game" means

For a specified method and candidate, the graph includes every legal
White-to-move starting board in the documented domain. Both KRK procedures
start without castling rights, with the halfmove clock at zero. A node records both
the board and the method memory: for example a held playing direction,
a pending second manoeuvre step, a mating-task step or a continuation that
must resume at a named rule. Identical boards with different method memory
can require different moves and are not automatically merged.

Every permitted White choice is retained, including tied choices; each is
followed by every legal Black reply. This represents every play-through
allowed by the method. Shared continuations can be checked once in the graph,
so exhaustive coverage does not require listing every complete game
separately. Sample PGNs are illustrations and additional replay checks;
they are not the basis of the full-domain claim.

The success condition is universal over White's permitted choices as well as
Black's replies. It is stronger than showing that White can choose one winning
move, or that an engine can rescue a position. A missing instruction,
stalemate, capture of the mating piece or nonterminating continuation prevents
that starting position from being certified as universally mating. The bound
uses the longest permitted continuation, not optimal play.

## The verification layers

| Layer | What it checks | Main implementation |
| --- | --- | --- |
| Source and domain identity | The graph and executable correspond to the source being checked; roots are valid, distinct starting boards in the declared material/turn domain. | [Source identity](../tools/method_tools.py), [graph replay](../tools/method_graph.py) |
| Independent chess replay | White moves are legal, every legal Black reply is present, successor boards agree, and a reported terminal result is checkmate. | [Graph verifier](../tools/method_graph.py), using python-chess |
| Universal termination and bounds | A position succeeds only when all its permitted successors succeed; unresolved cycles or other failures cannot acquire a finite mating bound. | [Graph verifier](../tools/method_graph.py), [production graph analysis](../src/bin/support/measurement.rs) |
| Instruction interpretation | For each method a retained document model exists. Its complete candidate sets, rule labels, ties and successor continuations are paired with the controller throughout reached play. | [KRK half-board pairing](../tools/checks/krk_half_pairing_check.py), [KRK quarter-board pairing](../tools/checks/krk_quarter_continuation_check.py), [Knight Follow model](../tools/checks/kqk_knight_document_model.py) |
| Rule priority and availability | Earlier written factual conditions are not silently passed over for lack of a move; the rule forms distinguish a fact from a move-availability condition. | [Skipped conditions](../tools/checks/skipped_condition_check.py), [rule forms](../tools/checks/rule_form_check.py) |
| Written continuations | Proceeding to a phase and resuming at a named rule are distinguished; conditional continuations are evaluated at the stated time, before or after Black's reply. | [Explicit continuations](../tools/checks/explicit_continuations_check.py) |
| Phase exits | Leaving a phase, including ending in mate, satisfies the exit state stated in the instructions. | [Exit-state checker](../tools/checks/exit_state_check.py) |
| Terminal permissions and uniqueness claims | Mating moves agree with the instructions' explicit endings; marked one-move rules have the stated candidate count on reached play. | [mating rules of all three methods](../tools/checks/mating_rules_check.py), [queen terminal choices](../tools/checks/kqk_terminal_choices_check.py), [move-choice counts](../tools/checks/move_choice_counts.py) |
| Board history | Acyclic method-state play does not conceal a third occurrence of the same board with different memory; repetition is checked on White's and Black's turns. | [History library](../tools/checks/acyclic_board_history.py), [live runner](../tools/live_checks.py) |
| Claims in the Notes | Every fact that a Note of a method document states holds on the complete graph or on every placement it speaks of; a Note the check does not know is refused. | [Note claims](../tools/checks/note_claims_check.py) |
| Geometry and finishing data | Definition/table coordinates and direction-specific geometry agree with the implemented moves. | [Finishing table check](../tools/checks/kqk_final_cage_table_check.py) |
| Published examples | Complete PGNs, including the three games of the paper's Appendix D with their side line and move tables, use the permitted moves and remembered continuations, their rule annotations agree with selection, and their lines end legally in mate. | [Example replay](../tools/checks/example_games_check.py), [illustrated-guide check](../tools/checks/illustrated_guides_check.py) |
| Rejection controls | Deliberately malformed evidence, false claims or known counterexamples are rejected, testing the checker as well as the method. | [Tool controls](../tests/test_method_tools.py), [checker-library controls](../tests/test_check_libraries.py), [documentation controls](../tests/test_doc_gates.py) |

The table describes complementary scopes, not one identical proof mechanism
for every method. In particular, independent chess replay validates chess
mechanics and reported graph outcomes; by itself it cannot determine that
the prose permits exactly the White moves exported by the controller.
Document models, focused rule tests and the independent instruction-first AI
reviews address that separate question. The paper must report the coverage
and limitations for each included method.

## Coverage of the two KRK methods

### KRK half-board

The half-board checks retain the chosen rank/file direction and the current
step of phase zero. Phase zero (Z1, public 0.1) is entered only from a
starting position and its three steps end in mate; B2–B4 resume at B1. The
core method and the experimental rank/file switching variant are checked
separately; their maxima must not be combined into a claim about one method.
The variant has not been part of the instructions since 2026-11-12.

The [B0 adoption record](../decisions/krk-half-b0-adopted-2026-10-28.md)
documents complete pairing with a retained, independently replayed experiment:
candidate sets, all Black replies, successor states and mating values match,
despite different continuation memory. This preserves the earlier chess and
board-history verification through explicit equivalence, rather than treating
an old result as automatically applicable to changed source.
Phase zero (2026-11-12) changes play from the 56 trap starts, which that
pairing no longer covers; the
[phase zero decision](../decisions/krk-half-phase-zero-2026-11-12.md) records
the complete re-measurement and the focused checks for those starts.

For half-board, the current coverage combines that play pairing with focused
rule tests, full chess replay, continuation and exit checks, factual-condition
checks and move-count markers. Since 2026-12-05 it also has a standalone
document model, as the other two methods have: the
[half-board instruction model](../tools/checks/krk_half_instruction_model.py)
and its [pairing checker](../tools/checks/krk_half_pairing_check.py) compare
rule numbers, candidate sets, Black replies, announced mates and longest lines
throughout reached play. The
[record](../decisions/krk-half-instruction-model-pairing-2026-12-05.md) has
the result. The half-board example validator
also carries the held axis; it cannot reselect an axis freely on every turn.

### KRK quarter-board

The [retained instruction model](../tools/checks/krk_quarter_instruction_model.py)
and [complete pairing checker](../tools/checks/krk_quarter_continuation_check.py)
compare the production choices and continuations against a separately
expressed interpretation of the written rules throughout reached play.
That retained development model is not itself a fresh blinded AI review.

Its state distinguishes rules 1.1/2.1's explicit mating task, the next prescribed
rook step, 3.2's pending restoring rook step and the pending second step
of 5.R2/5.F2. Since 2026-11-13 it reads the final targets and the target
cage from the current position. A winning move can fail the task if it differs
from the prescribed rook move, even when it would also force mate quickly. Rebuilding a quarter cage after the prescribed
waiting move can likewise depart from the manoeuvre's mating step even
when the resulting chess position remains winning.

The [phase-zero removal record](../decisions/krk-quarter-no-phase-zero-2026-10-27.md)
documents the adopted exclusion of a block of two times two squares. The
current checks must preserve that definition: allowing such a block silently
changes which phases are entered. Full chess replay and both-turn history
checks complement the instruction-model pairing.

Both KRK methods therefore belong in the verification discussion. They share
the universal graph and chess-mechanics checks, and have method-specific
state and instruction audits. Their published conclusions must name the
recorded source versions and the checks actually used for each method.

## Why checking checkmate alone is insufficient

A move can win the chess position while failing to follow the written method.
For example, an instruction may require resuming at a named rule without
rechecking phase entry, may test a condition only after Black's reply, or may
require a reply although the selected White move already mates. The harnesses
therefore examine the rule and continuation attached to a move, not only its
result on the board. Rook quarter-board R2's pending rook step and its
mating task's remembered sequence step are further examples of state
that a plain board-only replay would miss.

## Development through review

The architecture developed through repeated implementation-and-review
iterations involving Codex and Claude Code. Review findings led to stronger
tests for instruction compliance, continuation memory, terminal behaviour,
repetition, source identity and the checkers' own rejection behaviour. Report
the relevant roles in the AI-assistance disclosure. In the paper, explain
which checks exercise the published rules, what those checks found and what
limits apply. A brief statement that review was repeated communicates the
extent of the work. Keep the sequence of individual reviews in the dated records.

These development exchanges are not the publication gate's independent AI
reviews. The distinction between code-aware development review and a fresh
instruction-first derivation must remain explicit.

## Reproducibility and limits

The [evidence harness](../tests/evidence_harness.py) and
[live-check runner](../tools/live_checks.py) coordinate the checks. Their
runtime reflects the graph coverage and the separate audits; elapsed time
alone is not evidence of completeness. Report covered starts, states, choices,
replies, properties, negative controls and exact source identities.

For the paper, retain the instruction versions, committed production source,
checker versions, commands, relevant outputs and scoped verification records.
Distinguish a Git commit, runtime source identity and raw artifact hash. The
existing measurement policy requires reproducible source identities and
preservation of cited commits; see the
[project decision log](../decisions/development/project-decisions.md).

The graph checks are finite-domain computational verification. A separate
[Lean formalisation](../proof/README.md) proves mating bounds of 37, 36
and 31 White moves for KRK half-board, KRK quarter-board and KQK Knight
Follow, respectively. For each method it excludes three occurrences of
the same position on one permitted game. The exhaustive certificates trust
compiled evaluation. The reading of the natural-language instructions remains
part of the justification for each model.
