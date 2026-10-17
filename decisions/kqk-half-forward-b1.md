# KQK half-board: experimental forward-only B1

This is the pre-adoption investigation. Daniel subsequently approved the
all-neighbours variant; see the [adoption and verification](kqk-half-forward-b1-adopted.md).

Daniel proposed removing B1's return to phase zero, replacing it with a
second destination exclusion when Black is next to a corner along a rank
or file. Neither experiment below is adopted. The written instructions and
production B1 retain their existing continuation.

## Retained inputs

Base commit: `f7d6f3e` (the full identifier is in the
[results](evidence/kqk-half-forward-b1-results.json)). Both variants retain
all existing moves and priorities except the additional B1 exclusion before
depth minimisation and removal of the `AfterBuild` return to the corner
finish. Phase zero remains available at startup.

The [edge-neighbour patch](evidence/kqk-half-forward-b1-edge.patch) excludes
knight-distance queen destinations relative to a corner when Black is one
square from it along a rank or file. Runtime identity: `870082cf3939bb1c`.

The [all-neighbours patch](evidence/kqk-half-forward-b1-all.patch) also covers
Black one square diagonally from that corner. Runtime identity:
`ade2ed74b5c6713f`.

Before recording, each experiment was reconstructed from the retained base
and its LF patch using `git apply`. All 19 runtime source files matched the
measured experimental source, with CRLF normalised to LF, and the reconstructed
runtime identity matched the graph export. The results retain patch hashes
and the complete audit summaries.

## Findings

The edge-neighbour variant fails from 32 of the 144,508 legal starting
positions. For example, White Kd3/Qd1 against Kb2 permits B1 Qc2+ Ka1.
Both cages then exist. S3 permits rank play, where FR6 Kc3 stalemates.
Python-chess confirms the legal moves and terminal result. Black started on
b2, diagonally next to a1, so neither proposed edge-neighbour exclusion
applies. Restricting that exclusion to queen destinations diagonally from
Black also leaves this example unchanged.

The all-neighbours variant passes the Rust universal audit from all 144,508
legal starts, retaining every permitted White choice and Black reply.
Maximum: 47 White moves; mean per-start longest line: 19.258144878. There
are 202,836 reachable position-and-method states and zero failing starts.
This is an experimental controller audit under Ubuntu/WSL. A separate full
threefold-history audit and isolated publication review were not performed.

The proposed extra wording is: "If Black's king is one square from a corner,
along a rank, file or diagonal, exclude queen destinations at knight distance
from that corner before choosing the smallest cage." Keep the existing
corner exclusion. B1 would then always proceed to phase two after Black's
reply. Adoption requires Daniel's explicit agreement.

## Reproduction

Use separate checkouts of the exact base commit, apply one retained LF patch
to each, and build `kqk_daniel` in release mode under Ubuntu/WSL with a separate
`CARGO_TARGET_DIR`. Run `kqk_daniel --half audit` and `--half graph`.
Check the runtime identity against the value above. These patches are
experiments; do not apply them to the adopted controller without agreement.
