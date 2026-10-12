# KQK preparation order: fresh verification

Development verification, 2026-10-12, at Daniel's request after clarifying
that K1 is knight distance and K3 is the final cage.

The order was already implemented in `b7c7c66` and published on
`further-grinding`. This recheck uses an isolated snapshot of that exact
commit, with runtime source identity **`4551d43e2955e6a7`**. Unrelated
quarter-board changes in progress were not included. Later review-only
commits `2609c4d` and `2870b18` preserve the same playing instructions and
KQK implementation.

## Confirmed behaviour

K1 takes priority whenever a queen move can reach knight distance without
crossing Black's rank or file and while keeping a valid cage. Only when
K1 has no move can K2 establish wall adjacency. K3 supplies the final cage
when neither earlier rule supplies a move. C1 remains open to every valid cage.

In White Ka1/Qc6 versus Black Kg8, **Qf6 is the unique K1 move** and builds
a valid cage of size four. K2 is not selected. The earlier report tested
final-cage K1 before knight-distance K3; its repetition is historical evidence
for that different order, not a defect in the adopted method.

Fresh native Windows compilation and complete Rust-graph comparison with
the instruction model reproduce all adopted figures:

| Measurement | Result |
| --- | ---: |
| Guaranteed mating starts | 144,508 / 144,508 |
| Reachable position-and-memory states | 193,772 |
| Permitted White choices | 520,928 |
| Complete reply edges | 1,765,008 |
| Overall maximum, White moves | 32 |
| Phase-two maximum, White moves | 3 |
| Phase-three maximum, White moves | 23 |
| K2 moves reaching knight distance before Black replies | 0 |
| K3 states, each with exactly one move | 2,848 |

Every choice, Black reply and remembered continuation agrees with the model.
All graph states resolve to finite mating bounds: no missing move, capture,
stalemate or cycle. All **32 KQK instruction tests** also passed in Ubuntu/WSL
with a separate `target/wsl-tests` directory. Windows security settings were
preserved. Native Windows execution was exercised by the exhaustive alignment
check; Rust test execution was validated in WSL.

The [retained machine-readable result](kqk-order-recheck-results.json) records
the source, instruction, checker and freshly rebuilt executable identities.

Two presentation corrections accompany this recheck: phase two's Result now
includes the final cage, because K3 and some K1/K2 moves finish it; K2 says
"a wall" rather than "one wall". These edits change no move or continuation.
The full alignment recheck used the preceding instruction text, identified
by its retained hash; these two prose edits were checked against the same rules.

This verification and the clarification are published as development work.
The existing publication gate remains pending: this developing assistant's
recheck does not replace the independent AI reviews, human practice and
authorship/manuscript preparation required for formal publication.
