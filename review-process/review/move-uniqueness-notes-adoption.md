# Uniform move-uniqueness notes: adoption review

Reviewed instruction/evidence commit: `7457b44` on `kqk-half-and-quarter`.
Runtime source identity: `cb118d80c3a47924`, unchanged.
Checker/source snapshot: `832fa3b`. Codex, 2026-10-21.

## U1 — Requested presentation adopted

Daniel requested removing KRK half-board FF2's parenthetical about distance
to mate and adding the same note wherever a selected rule always gives one
move. FF2's parenthetical is removed. Each eligible written rule now says:

> **Note:** This rule allows exactly one move per White turn.

The wording also describes successive steps of KRK half-board Q1/Q2 and
KRK quarter-board R3. R3's second step no longer asserts uniqueness in its
move-selection sentence; its note records that fact instead. Timing,
destination conditions and the compulsory second step are unchanged.

## U2 — Complete scope check

The committed checker counts distinct White moves per selecting rule at every
reachable position-and-method state in all five production graphs and the
optional KRK half-board graph. Its results support 56 notes: 16 in KRK
half-board including the optional switches, 15 in KRK quarter-board, four
in cage-knight, 14 in KQK half-board and seven in KQK quarter-board.
Rules with any tied choices get no uniqueness note. Nonmoving phase/axis
choices get no note. R3's king and rook steps are checked separately and
share the written manoeuvre's note.

The documents explicitly scope the notes to positions reached by following
the method when the named rule is used. No additional player test is imposed.
The source/checker identities were reconstructed from the retained committed
bytes and matched the recorded identities. Native Windows builds and graph
execution succeeded with security settings unchanged.

## U3 — Validation and disposition

All note placements match the graph counts. A text comparison confirms that,
after removing the new informational paragraphs, the only instruction edits
are the requested FF2 deletion and R3's removal of "the only". All other
nonblank instruction lines are preserved. Three continuation-condition
controls, six instruction-litmus checks, the document/dependency gate and
the whitespace check pass. Production code is unchanged.

Standing presentation guidance is recorded in PROJECT_DNA. Completed pending
tasks are removed. Full distributions, examples, identities and reproduction
instructions are permanent in `decisions/move-uniqueness-notes-2026-10-21.md`
and its evidence/checker; nothing lasting depends on this review.
Historical independent inputs remain frozen. This is a cardinality and
presentation check, not new independent derivation or human practice evidence.
