# Quarter method: phase zero and the connection-rule split

Development instruction refinement, 2026-10-12, on `further-grinding`.
Baseline source `4551d43e2955e6a7`; updated source `b7a958e86f1a9c91`.

## Instruction changes

The startup section is now **Phase zero**. Q1, Q2 and Q3 each state their
position followed by "find and play the mate in at most three moves".
Q3 ends with "Otherwise proceed to phase one". The introductory rationale
is under Explanations rather than in the playing rules.

Phase one's former C2 is split, preserving its priority and choices:

- **C2 Build the cage:** move the rook to a guarded square creating the
  smallest available cage; after Black replies, proceed to phase three.
- **C3 Connect:** move the rook to a guarded square; after Black replies,
  proceed to phase two. This is selected only when C2 supplies no move.
- **C4 Prepare the connection:** the former C3's two-move connection plan,
  playing only its first move; after Black replies, continue with C1.

C1 retains its Q1 opposition check. The implementation's rule names,
fixtures and implementation guide follow this split. The earlier words
section reorganisation is retained, with no separate headings for the
single distance and connection terms.

"How to perform the instructions" now uses KQK's short phase-zero start,
phase-entry, first-applicable-rule and freedom-of-choice wording, followed
by the one-pass note. One short default continuation remains for rules
without an explicit direction: after Black replies, restart the current
phase unless its goal is reached, then advance. Specified manoeuvres and
finishing sequences are completed as directed. This presentation edit
does not change the controller's permitted moves or remembered state.

## Why C4 must return to C1

White Kc1/Re3, Black Ka2:

`8/8/8/8/8/4R3/k7/2K5 w - - 0 1`

**1. Re2+ Ka1** is a permitted C4 preparation and Black reply. The pieces
remain unconnected, but the kings are now in Q1 opposition. C1 supplies
the mating task. If it is skipped, C2 permits **2. Rb2**, making the
smallest guarded cage but stalemating Black. Python-chess verifies the
legal prefix and that exact stalemate.

Across the full reachable graph, **928 C4 reply edges** lead to C1,
covering **200 distinct successor positions**. In **168** of those
positions, omitting C1 admits a stalemating cage-building move. Therefore
the conditional shortcut to C2 is not adopted: C4 continues with C1.

After C3, the pieces are connected, so play leaves phase one. **176 reply
edges** produce Q1 opposition and correctly select **B1** in phase two.
C1 itself need not be repeated after C3; the opposition check still occurs
through B1. Black can also create a cage in its reply, in which case the
existing completed-goal convention skips phase two.

After every C2 and Black reply, the pieces remain connected and a cage
remains present. Proceeding directly to phase three is sound; completed
later goals can still skip phases in the usual way.

## Verification

The [checker](../tools/checks/krk_quarter_phase_zero_connection_check.py) exports complete
before/after graphs. Every position, root flag, failure flag, remembered
state, White move, Black reply, successor and longest-line value is
identical. Only the intended connection-rule labels change: former C2
becomes C2 for cage moves or C3 for other connection moves; former C3
becomes C4.

All **175,168 legal starts** still guarantee mate under the controller's
every permitted choice and reply. The graph has **178,044 states** and
**472,288 White choices**; the maximum remains **33 White moves**. No
move selection or mating-length optimisation was introduced.

The native Windows release build, formatting and Clippy with warnings
denied pass. All **58 Rust tests** pass in Ubuntu/WSL using the separate
`target/wsl-tests` directory. Updated fixtures cover C2/C3/C4, all board
symmetries and C4's indispensable Q1 check. This is Linux Rust-test
validation; the native Windows production binary supplies both complete
graph exports. Windows security settings were preserved.

[Machine-readable results](evidence/krk-quarter-phase-zero-connection-results.json)
record source identities, the exact graph comparison, opposition counts
and the legal counterexample. These are technical development results,
not completed publication-readiness reviews.

## Reproduction

Historical reproduction uses updated source `b7a958e86f1a9c91` and the
original checker at `de8e0d6` (also retained at `8deea43` and `8e6d1f7`).
First export baseline source `4551d43e2955e6a7` to
`target/quarter-phase-zero-connection/baseline.tsv`. Then build the updated
checkout and run its original checker; the relocated driver refuses today's
source before accessing either graph:

```text
python review/krk_quarter_phase_zero_connection_check.py
cargo fmt --all --check
cargo clippy --all-targets -- -D warnings
```

Run `cargo test --all-targets --offline --target-dir target/wsl-tests`
under Ubuntu/WSL when native Windows trust checks block local Rust tests.
