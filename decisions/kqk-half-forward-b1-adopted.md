# KQK half-board: adopted forward-only B1

2026-10-18. Daniel approved the broader exclusion from the
[isolated investigation](kqk-half-forward-b1.md). Keep B1's existing corner
exclusion, and also exclude queen destinations at knight distance from a
corner when Black is one square from it along a rank, file or diagonal.
Apply both exclusions before choosing the smallest cage on either axis.
B1 always proceeds to phase two after Black replies. Phase zero is used
only at startup.

Exact adopted instructions, controller, model and checks:
`9d5f00f9edb0d3041d0c99c73304d4fc64475e72`.
Runtime source identity: `85c2b8f9c8206ca2`.

The [verification results](evidence/kqk-half-forward-b1-adopted.json) retain
the audit, complete graph payload identity, phase-one model comparison,
continuation checks and LF-normalised input hashes. Every measured input
was checked against its exact committed snapshot before recording.

All 144,508 legal starts mate under every allowed candidate and Black reply.
The maximum is 47 White moves; the mean per-start longest line is
19.258144878 White moves. There are 202,836 reachable position-and-method
states. The complete graph payload is identical to the approved experimental
variant. The runtime identities differ because production comments and
formatting differ from the retained experimental patch.

Every phase-one state agrees with the independent Python candidate model,
including ties and the B3/B4 split. The written continuation checks report
no gaps, and no B1 edge returns to phase zero. The new regression excludes
Qc2+ from Kd3/Qd1 against Kb2 in all eight orientations; with no eligible
B1 move, the existing B3 supplies Qh1 instead. All 13 half-board tests and
Clippy pass under Ubuntu/WSL. No native Windows Rust execution is claimed.
A separate threefold-history audit was not repeated. This is implementation
verification, not an isolated publication review or human-usability evidence.

## Reproduction

Check out the exact retained commit, build `kqk_daniel` in release mode under
Ubuntu/WSL with a separate `CARGO_TARGET_DIR`, and run `--half audit` and
`--half graph`. Check the graph source identity and payload hash against
the retained result. For each phase-one node, use
`kqk_half_corner_model.choices(k, q, b, (None, 'Ordinary'))` to compare its
complete move-and-rule set. Use `explicit_continuations_check.read_graph`,
`gaps` with `QUEEN_HALF`, and `text_problems` with the retained document to
check the continuations. The named modules are under `tools/checks/` and
their measured hashes are retained in the result.
