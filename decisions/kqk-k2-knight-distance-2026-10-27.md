# Knight approach K2: proceed to phase three at knight distance

Development change, 2026-10-27, on `further-ai-review`, requested by Daniel
for consistency with K1. Runtime source before: `37807224292c45f6`; after:
`177628bd06cf38da`.

## Change

K2's continuation previously read:

> Then if after White's move there is a final cage, after any Black move,
> continue with M1. Otherwise, after any Black move, continue with K1.

It now reads:

> Then if after White's move there is a final cage, after any Black move,
> continue with M1. Otherwise, after Black's move, if the queen is at knight
> distance, proceed to phase three. Otherwise, continue with K1.

The wording of the new branch follows C2's continuation. Phase two's exit state
adds "or in which Black's reply to K2 put the queen at knight distance". The
explanation of phase two and a new example (Ka1/Qb1 against Kg4,
**1. Qf1 Kg3 2. Qf5**) are updated. This resolves review finding R-13
([original finding](evidence/claude-review-2026-10-26/kqk-knight-approach/cloud-reading/work/reading.md)) by changing
the instruction instead of only clarifying it.

This continuation only moves forward. It is not the phase-two re-entry that
Daniel rejected on 2026-10-10 ([record](kqk-k2-phase-entry.md)).

## Controller

`Phase::ContinuePreparation` is removed. After a non-final K2 the
controller remembers `Phase::ReachKnightDistance`, the same state it uses
after C1. With the queen at knight distance that state selects phase three;
otherwise it applies K1 to K3. A final cage present after Black's reply
selects M1/M2, as before. The two K2 tests in `tests/kqk_instructions.rs`
now expect that state, and after **1. Qd3 Kf4** the next move **2. Qe2** is
labelled F3 instead of K1.

## Effect

| Measurement | Before | After |
| --- | ---: | ---: |
| Mating / legal starts | 144,508 / 144,508 | 144,508 / 144,508 |
| Position-and-memory states | 193,772 | 171,108 |
| Longest line, White moves | 33 | 33 |
| Mean longest line per start | 15.516566557 | 15.509591165 |
| Starts whose longest line changes | — | 1,008 shorter by one move, none longer |

Among Black's replies to a non-final K2, 7,064 reply edges leave the queen at
knight distance. Previously all 7,064 continued with K1. Now 6,808 continue
with F3, which uses the same queen-move test as K1, so the permitted moves
are unchanged. The other 256 continue with F2. For example, after
**1. Qf1 Kg3** F2 permits only **2. Qf5**, where K1 permitted **2. Qe2**.
No position is left without an instructed move. Phase two can only
become shorter, so its bound of three White moves still holds.

## Checks

- `cargo test --release`: all tests pass.
- `kqk_daniel audit`: see [audit.log](evidence/kqk-k2-knight-distance-2026-10-27/audit.log).
- `tools/checks/kqk_knight_document_model.py`, updated so that its K2
  continuation follows the new text: 144,508 starts, 288,176 paired states,
  0 mismatches, 0 gaps ([results](evidence/kqk-k2-knight-distance-2026-10-27/document-model.json)).
- `tools/checks/explicit_continuations_check.py` now evaluates a nested
  condition: K2's knight-distance test after Black's reply sits inside its
  final-cage test after White's move. Current wording: 0 gaps. The previous
  K2 wording is kept as a negative control and shows exactly the expected
  K2 → F3 (6,808) and K2 → F2 (256) gaps. Inverting the conditions flags all
  144,624 conditional edges.
- `tools/checks/exit_state_check.py`: phase two's new exit state holds. The
  old text failed in exactly the 7,064 new exits. The checker's predicate
  cannot see the rule, so it accepts knight distance after any reply in the
  phase-two exit.

These are implementation checks, not independent reviews or human practice.
