# KQK half-board: global exclusion of stalemate candidates

Development experiment, 2026-10-14. The final human-facing treatment of
stalemate remains for later discussion; this is not publication readiness or
adoption of a complete instruction document.

Daniel explicitly requested testing a global condition: moves producing
stalemate are not candidates. His requested first check was whether the existing
rules still provide a move everywhere. This supersedes the earlier experiment's
B1-only exclusion for this new experimental model, without changing the retained
[earlier measurements](kqk-half-no-quick.md).

## Exact selection semantics

Start with the queen half-board draft used in the phase-zero investigation:
B1--B3, free initial choice of an existing cage axis, then the core
FR1--FR6/FF1--FF6. There is no phase zero or optional axis-switch extension.
Tightening may use any legal queen move meeting its geometric conditions;
the other queen actions retain their specified straight-line directions.

For this experiment:

1. Discard a rule's stalemate-producing candidates before applying its
   smallest-depth selection. Checkmate remains allowed.
2. Use the first existing rule with remaining candidates. If a rule has no
   candidates, continue to the next existing rule.
3. Add no new fallback instruction, mate-in-one override or preferred move
   among tied candidates. Keep all permitted choices and every legal Black reply.

Thus filtering can change which rule supplies a move. In particular, the
existing waiting rule is reached when the instructed king approach would
stalemate, even if the king is not on its target yet. The experimental reading
is not to select a rule first, delete its moves and stop without trying the
remaining rules. These semantics must be explicit when the draft is written.

The existing guarding/unattacked conditions remain as before. No extra capture
filter has been silently added to ordinary play.

## Availability result

All **144,508 legal White-to-move KQK positions** are covered, with every
permitted initial axis represented: **153,804 position-and-axis states**.
Every state has at least one instructed, nonstalemating move.

| Check | Result |
| --- | ---: |
| Legal starts | 144,508 |
| Position-and-axis states | 153,804 |
| States without an instructed move | **0** |
| Starts with a gap on any permitted axis | **0** |
| Selected moves permitting stalemate or queen capture | **0** |
| Selected replies losing the held cage | **0** |

The all-state enumeration includes every successor of every selected move and
Black reply, so it also covers all reachable states of the experiment.

Compared with the earlier B1-only exclusion, the affected ordinary selections
are:

| Change | States |
| --- | ---: |
| FR1 remains FR1, with stalemate choices removed | 800 |
| FF1 remains FF1, with stalemate choices removed | 800 |
| FR1 supplies nothing; FR2 supplies a move | 160 |
| FF1 supplies nothing; FF2 supplies a move | 160 |
| FR5 supplies nothing; FR6 supplies a move | 184 |
| FF5 supplies nothing; FF6 supplies a move | 184 |

This removes 960 previously selected stalemate choices on each tightening axis
and 184 on each king-approach axis. No B1--B3 choice changes. FR3/FF3 are never
selected in this experimental graph; this observation is not an adopted removal
of those rules from a future written method.

## Examples

**White Ka1/Qc5, Black Ka8:** Qc7 is excluded. FR1 still supplies **Qe7**,
which builds a depth-one rank cage and leaves Black a reply.

**White Ka1/Qb6, Black Ka8:** the only unattacked tightening, Qc7, would
stalemate. FR1 therefore supplies nothing. FR2 supplies **Qh6**, preparing
another tightening attempt.

**White Ka1/Qc7, Black Ka8:** Kb2 would stalemate and is excluded from FR5.
The existing FR6 supplies **Qh7**. This is a waiting move with our king still
off its target, made possible by testing candidates before choosing a rule.

## Separate progress diagnostic

Complete move coverage alone does not establish termination. The full graph
was also solved with universal choice: a state succeeds only when all its
selected White moves and all legal Black replies are known to mate.

All **144,508 starts mate**, with **zero failed or unresolved starts**, and
the maximum is **47 White moves**. No cycle remains. The longest line is
retained, with every position, rule label, White move and Black reply, in the
result JSON. The bound is for this exact experimental selection policy, without
phase zero or optional switches. It counts White moves and assumes a fresh
move counter; it is not a guarantee from an arbitrary existing fifty-move clock.

This is evidence that the temporary global condition works in the model.
It does not settle whether a person should check stalemate on every move,
whether simpler geometric restrictions can replace that burden, or how the
final instructions should present those cases. Those questions remain open.

## Reproduction and validation

Checker, imported helpers and unchanged runtime source are retained at commit
`1fa69e836157bf9a014c8d7b0e9926357e8379e8`.
The contextual runtime source identity is `4034ef255d2957b4`.
This experiment runs a Python model and changes no Rust controller or existing
method instruction document.

Run `python tools/checks/kqk_half_no_stalemate_check.py` with python-chess
`1.11.2`. Its default output is ignored `target/kqk-half-no-stalemate.json`.
The retained output is
[kqk-half-no-stalemate-results.json](evidence/kqk-half-no-stalemate-results.json).
Before recording, the checker verifies itself, its four imported local helpers
and the runtime source files against the exact retained Git snapshot.

Checker SHA-256, UTF-8 bytes with LF line endings:
`c746fab105b6b5d68b3274d83db6017e78ef1256c60fd6ea5e0195671f8dbe94`.
The JSON contains the LF hashes of the helper files as well. Raw file hashes,
Git commit identifiers and the contextual runtime digest are distinct identities.

With the new filter disabled, the refactored candidate enumeration matches the
earlier model's selected rule and complete move set in **all 153,804 states**.
This guards against an accidental unrelated policy change in the experiment.

All five controls in `tests/test_kqk_half_no_stalemate.py` pass: tightening
filtering, continuation from rejected king approach to the existing waiting
rule, retention of checkmate in both axes, phase-one filtering before depth
minimization and restoration of a known bad baseline choice when the new filter
is disabled. The retained 47-move example and all six selection-change examples
were replayed with python-chess; moves are legal and no selected move stalemates.
The longest example ends in checkmate.
