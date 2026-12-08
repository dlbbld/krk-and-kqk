# KQK F4 adoption: any king step outside the cage

Development decision and verification, 2026-10-10, on
`experiment/mandatory-one-strip-switch`.

Daniel adopted the simplified F4 rule after examining its exhaustive comparison:

> **F4 King march.** Move our king to any square outside the cage - Then
> after any Black move, continue with F1.

Ordinary chess legality applies, and the cage includes its walls. F1–F3 retain
their intended priority. F3 still permits every instructed Follow choice;
diagonal preference has not become a mandatory rule or an adopted explanation tip.

## Implementation and evidence

The [playing instructions](../docs/methods/kqk-knight-follow-method.md), explanations,
examples, [implementation guide](../docs/implementation.md), Rust move generator,
independent instruction model and [standing decision](development/project-decisions.md) now agree.
F4 retains all legal king steps outside the cage. The distance comparison and
its reduce-or-maintain branch have been removed.

The release build has runtime source identity **`296768064c0f1e99`**. The
independent instruction model, `review07_check.py`, has SHA256
`608a229d8f4cb35f33e6b675ef5ce493654483a70c9b57a1ecfd98e4a8b60608`.

The [current audit](evidence/kqk-f4-adoption-audit.log) reports:

| Quantity | Adopted F4 |
| --- | ---: |
| Legal White-to-move starts mating under every choice and reply | 144,508 / 144,508 |
| Reachable position-and-phase states | 171,108 |
| Overall longest mating line, in White moves | 32 |
| Mean longest line across all legal starts | 14.659506740 |
| Active phase-three states | 37,600 |
| Phase-three longest completion, in White moves | 23 |
| Reachable F4 states | 1,840 |
| Permitted F4 White choices across those states | 7,424 |

The [instruction check](evidence/kqk-f4-adoption-instructions.log) independently derives
the full instructed choices and next phase for all 171,108 states. It agrees
with all **474,760 White choices**. Every permitted F4 step preserves a valid
cage. Across all **18,944 Black replies** after F4, the next instruction is
F3 in 18,736 cases and F1 in 208 cases. None requires another king move.
These guarantees concern positions actually reached by the method.

The separate [graph replay check](evidence/kqk-f4-adoption-graph.log) uses python-chess
to check every White move, every complete set of legal Black replies and each
successor board. It independently recomputes the all-successor longest-line
values, including failures and cycles, and replays 400 complete longest lines
legally to mate. Both documented sequences and the new five-choice F4 example
also pass the instruction check.

Formatting, compilation and Clippy checks pass. The Rust library's three unit
tests passed during the full test attempt. Windows Application Control
prevented execution of a KRK test executable and the KQK integration-test
executable (error 4551), so the complete Rust test suite did **not** finish.
The production KQK executable ran normally; its full independent graph checks
provide the executed correctness evidence for this change.

## Cost and retained history

The [original comparison](kqk-f4-king-freedom.md) at source `c9bda8d47ee924c4`
found the same 23/32 bounds. The simplification increases the mean longest line
by 0.369502034 White moves; an individual starting position can require up to
six extra White moves. These are maximum-continuation statistics, not measured
human game lengths. Daniel chose the freedom to concentrate on queen play.

Research commit **`1931ae7`** preserves that comparison and the F3 diagonal
investigations with their original instruction model and checker hashes. Their
saved logs, JSON results and witness games are preserved. Reproduce those
historical comparisons on that commit; the F4 and F3 comparison scripts reject
a different runtime source rather than overwriting the evidence with a new
baseline. The earlier diagonal results use the distance-based F4 rule and must
not be presented as measurements of the combined alternatives.

## Reproduction of the adopted method

With Rust and python-chess installed, run:

```text
cargo fmt --all -- --check
cargo clippy --all-targets -- -D warnings
cargo test
cargo build --release --bin kqk_daniel
target/release/kqk_daniel audit
python ../tools/checks/review07_check.py
python tools/kqk_validate.py --graph
```

This is development software evidence from the same AI-assisted investigation,
not independent AI review or observed human practice. The separately tracked
first-applicable-rule wording issue remains open. The publication gate remains
unchanged; this adoption and development push are not a release or readiness
certification.
