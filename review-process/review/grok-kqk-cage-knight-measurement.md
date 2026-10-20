# Grok KQK cage-knight completed measurement

Received artifact/compaction snapshot commit:
`05307849d3ba1cfd76260e26f0efe8fd3f404073`.
Receiver checker commit: `8d441fa58a6f38e09a01176131a878159191a7c1`.
Candidate instruction/source commit: `269baeaec63e8bda4b00f47995ec394b0c8ea486`.
Runtime source identity: `01a53fb57392c40c`, unchanged during this review.
Codex, 2026-10-20. Frozen independent selector, not a patched production build.

## GK4 — Confirming full-domain report

All 144,508 legal starts are reported universally mating, maximum 33 White
moves, sum 2,242,308 and mean 560,577/36,127. All failure/draw counts are zero,
with repetition and fifty-move checks complete. The full histogram matches
Gemini's reported histogram exactly, including 64 starts at length 33.
Both bounds and longest starting FEN agree with the author's previous result.
This corroborates the chosen readings, not full per-start/candidate equivalence.

Selector raw SHA-256 remains
`9fd13a5a4dea8d81d0a52d3d52149dbfdd61a48107654a4a3f4c64e181c85fc6`.
Measured v4 harness raw SHA-256:
`4e27dc145bb577690f63d2926c1a113503ff0348556ebc8039b35326efe7c3ac`.
The recorded pre-run hash, exact source, result and log agree. All first-stage
files remain unchanged.

## GK5 — Earlier attempts preserved

v1 examined no positions after an expected-hash typo. v2 stopped repetition
analysis at a memory guard and correctly left all-start statistics undefined.
v3 completed and produced the same histogram/bounds but printed a 20-move
example from a smaller placement. v4 fixes longest-root selection and adds a
control. The graph builder, expanders, evaluator and aggregate main AST match
v3. No earlier report or failed/incomplete attempt was silently replaced.

## GK6 — Receiving verification

The measured analyzer's controls pass. Complete-history enumeration agrees with
evaluate_graph on 128 additional small DAGs covering failures, branch joins and
distinct-state repeats. Every move and rule of v4's 33-move line replays under
the frozen selector and ends in mate, with no repeated board. The old v3 line
legally mates in 20 moves. Histogram arithmetic and v3/v4/Gemini equality pass.

These are scoped receiving checks; the full domain was not rerun. The graph
and per-start rows were not saved by Grok. Its stage-two access addendum and
disclosed compaction segments are retained, but do not recover a certified
complete original tool trace or prove host isolation. Repetition-key multiplicity
in the graph is not itself repetition along a line; the pass tests paths.

Permanent artifacts, identities, scope and reproduction are in
`decisions/kqk-cage-knight-independent-2026-10-20.md`. Both measurement stages
are now frozen and primary results are confirming; later code/wording comparison
remains in TASKS.md. No method instruction or controller changed, and these
results do not establish human usability or publication readiness.
