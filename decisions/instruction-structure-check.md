# Instruction structure check

Checked on 2026-10-25 against the current working documents on
`further-ai-review`, including Daniel's requested continuation changes.
KQK half-board references below use Daniel's subsequent consecutive numbering
(FR4–FR7 became FR3–FR6, with the same change for FF).
KRK quarter-board references use the subsequently approved R1–R4 numbering;
its former R3 manoeuvre is now R2.
This is an editorial and structural check, not a new runtime measurement
or exhaustive proof of play.

The governing scheme is [instruction-structure.md](../instruction-structure.md).

## Checks completed

All 104 labelled rules across the five methods were checked against the
continuation references in
[`explicit_continuations_check.py`](../tools/checks/explicit_continuations_check.py).
Every named rule destination exists. Named-rule references remain within
their phase or go forward; numbered phase advances go forward. The shared
reading guidance is identical, and rank/file rule bodies and continuations
mirror correctly.

The symmetry helper needed to recognise MR/MF as reflected labels as well
as FR/FF after the approved FR3-to-MR1 and FF3-to-MF1 change. That checker
correction is included. Wrong-orientation references are rejected, and the
three existing continuation-condition tests pass.

## Per-method assessment

| Method | Assessment |
| --- | --- |
| KRK half-board | FR/FF moves restart at FR1/FF1; the optional switch starts the selected direction's optional rule. Corner sequences keep their numbered steps. Phase-two entry retains the initial direction choice under the approved exception below. |
| KRK quarter-board | Phase references can skip phases: C3 may skip phase two; C2/B2/B3/B4 may skip phase three; R1/R2 may skip phase four if the final cage is already present. FR3/FF3 name MR1/MF1. R2's two-move manoeuvre, MR2/MF2's prescribed mate and the shared mating task retain their memory. |
| KQK half-board | FR3/FR4 now restart with FR1, FF3/FF4 with FF1, matching the other ordinary moves. Startup preparation and finishing steps retain their specific continuations. Phase-two entry retains the initial direction choice under the approved exception below. |
| KQK quarter-board | B1/B2 and A1 retain phases that may be skipped. R1 names M1 if there is a final cage, otherwise L1. L1 names M1. Startup preparation stays within phase zero B. |
| KQK knight approach | K2/K3/F1/F3 now name M1 when the final cage is established. C1/C2 may skip phase two; K1 may skip phase three. Other moves restart their current phase. |

The [existing exit-state evidence](exit-state.md) supports the established
final-cage entries after Black's reply and the phase skips above. It is
existing evidence, not a fresh run of the edited documents. Conditional
timing is preserved: knight K2/F3 test after White's move; quarter-board
R1 tests after Black's reply. A named M1 starts the rule scan and permits
M2 to supply the move when the king already occupies its support square.

## Findings resolved with Daniel's agreement

Daniel approved both adjustments on 2026-10-25. They are implemented in
the instructions and structure scheme.

1. **KQK quarter-board R1, non-final-cage branch.** Its move establishes a
   one-line cage. After Black's reply, the stated branch says there is no
   final cage. These are exactly phase four's entry conditions, so
   the former “otherwise proceed to phase four” asked for a redundant
   entry check. It now reads “otherwise continue with L1.” This resolves
   a wording mismatch with the scheme, not a demonstrated failure to mate.

2. **Both half-board methods, entering phase two.** This phase begins with
   an unlabelled instruction to select rank or file before using FR1/FF1.
   B1 guarantees a cage, as does KQK B2's successful cage branch, but a
   direct FR1/FF1 reference would bypass that selection. For example,
   our king a1 and rook/queen d5 against Black f6 admits both cage
   directions; the player still needs the choice. The structure scheme
   now explicitly retains a phase reference when a required, unlabelled
   direction-selection step precedes the first labelled rule.

With these adjustments, the checked continuations conform to the agreed
scheme. The completed work is also recorded in [TASKS.md](../TASKS.md).
