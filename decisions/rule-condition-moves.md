# A true rule condition must supply a move

Focused check requested by Daniel on 2026-10-25 after Grok suggested
explaining what to do when a rule's condition holds but it supplies no
legal move. Daniel's requirement is that this must not happen. A condition
that includes move availability is false when no permitted move exists.
Do not introduce a convention allowing a true applicable condition to be
passed over silently. The initial check proposed three wording changes;
Daniel subsequently approved them, as recorded below.

## Result

Across all five core methods, the existing controller supplies a legal
choice at every reached state. The complete reachable-state audits still
mate from all legal starts, so there is no empty selected rule, illegal
selected move or bad game ending in that implementation.

The source was also inspected for branches that could skip a rule when
its condition holds but its move list is empty. Diagnostic observers
check those paths in KQK half-board, KRK quarter-board FR4/FF4 and KQK
quarter-board ZA1. No such failure was found for those explicit conditions.
Both half-board king approach targets are defined whenever their rules
are reached. Other nonexistential condition branches return their selected
rule directly; an empty result there would fail the reachable-state audit.
Existential conditions ("if you can move ...") already include legality
and the stated restrictions in their applicability test.

**Three instructions lacked an explicit availability condition at the time
of the audit; the adopted wording below now resolves these findings:**

| Method and rule | Wording at the time of the audit | What the implementation does |
| --- | --- | --- |
| KRK quarter-board C3 | “Move the rook to a guarded square” | If no such legal move exists, uses C4. |
| KQK half-board FR1 | “Move the queen to an unattacked square to tighten the rank cage” | If no permitted tightening move exists, scans later rank rules. |
| KQK half-board FF1 | The file counterpart of FR1 | If no permitted tightening move exists, scans later file rules. |

Thus Grok has identified a real dependency on the shared phrase "first
one that supplies a candidate". The implemented methods work, but the
three original sentences did not express the condition Daniel wants explicitly.
These are missing written availability guards, not observed explicit
conditions that are true yet force an illegal move.

## Concrete examples

**KRK quarter-board C3:** White Ka1/Rc3 against Black Kd1.

```text
8/8/8/8/8/2R5/8/K2k4 w - - 0 1
```

C1 does not apply. There is no legal rook move to a square guarded by
Ka1, so neither C2 nor the unguarded wording of C3 can supply a move.
The controller instead uses C4, allowing Ra3 or Rb3. The absence of a
guarded rook move was independently checked with Python-chess.

**KQK half-board FR1:** White Ka1/Qa2 against Black Kc3, rank play.

```text
8/8/8/8/8/2k5/Q7/K7 w - - 0 1
```

The rank cage has depth six. Tightening would require the queen's rank
to be strictly between ranks 2 and 3, so no tightening move exists.
The original FR1 had no explicit "if you can" condition. The controller reaches the king
approach (FR6 at the time of the audit, now FR5) and plays Kb1. Legal queen
moves were independently enumerated to confirm
that no permitted rank tightening exists. Transposition gives the FF1 case.

## Adopted wording

Daniel approved these three conditions on 2026-10-25. They are implemented
in the current method documents, making move availability explicit,
including the existing exclusions, without changing any move or priority:

- **C3 Connect.** If the rook can move to a guarded square, do so - Then
  after any Black move, proceed to phase two.
- **FR1 Tighten cage.** If the queen can tighten the rank cage by moving
  to an unattacked square, without moving to knight distance from Black
  when Black is in a corner, do so as far as possible. Diagonal queen
  moves are allowed - Then after any Black move, continue with FR1.
- **FF1 Tighten cage.** If the queen can tighten the file cage by moving
  to an unattacked square, without moving to knight distance from Black
  when Black is in a corner, do so as far as possible. Diagonal queen
  moves are allowed - Then after any Black move, continue with FF1.

The adopted conditions include the complete permitted move set, so an
empty set makes the condition false. Do not replace this with a general
instruction to skip a rule whose condition is true. This approval is not
permission to change the half-board method's moves or revive its closed
close-wait experiments.

## Scope and reproducibility

This checks the core methods from all legal starts through their reached
method states. It is not a claim about invoking a later rule in an
arbitrary position, or a machine proof of arbitrary natural-language text.
The optional rook switch rules have existential availability conditions;
their optional policy was not newly measured as a sixth method here.

Diagnostic source is retained base commit
`111d58c152d99e340395f57b1ce57f264dde217f` plus
[guard-trace.patch](evidence/rule-condition-moves/guard-trace.patch).
The patch adds observations and an audit command; it changes no playing
branch or move. At the time of the original audit, production source was
checked against that base: its only pending runtime differences were the
four approved display label replacements for the queen half-board checks.

The patched source was independently reconstructed from the base and
patch. Runtime identity `6fd0a9605a10931e` matches both measured binaries.
Native Windows executables were used. These figures are from a diagnostic
build, not an uncommitted production build. The
[raw result](evidence/rule-condition-moves/results.json) records source,
binary, patch, checker and current instruction-document identities.

The three implicit-availability observers recorded 72,704 evaluations
without a C3 move and 30,740 each without FR1/FF1 moves. These are observer
evaluations, not three separate counts of failing starts. No explicitly
tested guard had an empty move result. The source inspection distinguishes
existential tests from geometric conditions; this classification is not
inferred from a passing mating audit alone.

Reproduce with
[`rule_condition_move_check.py`](../tools/checks/rule_condition_move_check.py):

```text
python tools/checks/rule_condition_move_check.py --reconstruct target/rule-condition-rerun
cargo build --release --manifest-path target/rule-condition-rerun/Cargo.toml --target-dir target/rule-condition-rerun-build --bin krk_daniel --bin kqk_daniel
python tools/checks/rule_condition_move_check.py --source-dir target/rule-condition-rerun --binary-dir target/rule-condition-rerun-build/release --output target/rule-condition-rerun.json
```

Use a new reconstruction directory. The checker refuses a current runtime
source different from the pinned playing logic (apart from the four
specified display labels); do not relax that check to obtain a pass.

## Follow-up after the wording and numbering edits

Daniel requested the check again after the shared forward-only sentence,
the relocation of quarter-board corner examples, and the queen half-board
renumbering. At that follow-up, the same three missing availability
conditions remained in the instructions; no correction had yet been
adopted. Daniel subsequently approved the wording recorded above.

All 19 runtime source files were compared with the retained audit base.
For `src/kqk/half.rs`, reversing the approved FR3–FR6 / FF3–FF6 labels and
their internal rule-number tags to FR4–FR7 / FF4–FF7, then restoring the
former Special/Standard display titles, produces the exact base source.
Every other runtime source file is byte-identical after LF normalization.
The current working-source identity is `041c1462a97adcf7`; this is a source
comparison identity, not a newly measured production build.

The retained checker and diagnostic patch still match their recorded LF
SHA-256 hashes, and independently reconstructed diagnostic source still
has runtime identity `6fd0a9605a10931e`. The retained five-method results
contain no explicitly tested true condition without a move. Legal-move
enumeration independently reconfirmed all three witnesses: KRK C3 with
Ka1/Rc3 against Kd1; queen FR1 with Ka1/Qa2 against Kc3; and queen FF1 with
Ka1/Qb1 against Kc3.

No new full-play measurement was needed or run. The original checker keeps
its source pin and intentionally rejects the subsequent renumbered source;
it must be used against the earlier source form it describes. Historical
result hashes and diagnostic files are unchanged. The current conclusion
uses the exact source comparison above together with inspection of the
current instructions, not a claim that a fresh audit measured this checkout.

## Implementation of the approved conditions

Only the three rule paragraphs changed: KRK quarter-board C3 and queen
half-board FR1/FF1. No runtime source or playing choice changed for this
adoption. The approved queen condition contains the corner-knight exclusion
as well as destination safety, so the existence test considers only eligible
moves before maximum tightening is chosen. Diagonal moves remain allowed.
The rank/file paragraphs mirror, and all three continuations are unchanged.

An empty eligible move set now makes each rule's written condition false.
This resolves the three witnesses above without introducing a convention
that a true applicable condition may be skipped. The earlier diagnostic
results retain their original source and document hashes; they describe
the pre-adoption wording, not a new measurement of the revised documents.
