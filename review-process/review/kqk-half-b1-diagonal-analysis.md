# KQK half-board B1: diagonal exclusion and empty candidate sets

Reviewed production snapshot: `6ec38c8`, runtime `4dcfaaa6a4cb8464`.
Rust diagnostic: `f2ec2db`; independent oracle: `361e024`.
Codex, 2026-10-22. Requested analysis; no playing change adopted.

## BD1 — The diagonal exclusion removes real half-board cage moves

With Kd6/Qc7 against Kb7 after White's move, the c-file separates the kings:
a file cage exists. Sharing the queen's rank excludes a rank cage, not that
file cage. Similarly, Kd5/Qb6 against Kb8 has a rank cage. Quarter-board cages
require Black off both queen lines, so these checking moves do not build
quarter-board cages. The B1 filtering difference reflects different geometry.

Kd6/Qc2 against Kb7 already has a file cage, so it does not enter B1.
Kd6/Qd8 against Kb7 supplies a proper B1 counterexample to removing the
diagonal condition: Qc7+ Ka8 creates both cages; S3 permits rank play, whose
FR6 Kc6 stalemates. The current exclusion filters Qc7 and B3 selects Qh8.
This is a reflection of the historical edge-only variant's documented trap.

## BD2 — The method handles empty sets; the local wording can be clearer

The general first-candidate convention already makes an empty B1 candidate
set fall through to B2. There is no automatic phase transition without a
played move. Recommend describing the fully filtered eligible set first,
then explicitly testing whether any moves remain before the minimum choices.
This editorial proposal is pending; no exclusion, move or continuation changes.

## BD3 — Checks and permanent extraction

The native Rust diagnostic pins the exact production runtime, confirms the
current B3 choice and injects only the counterfactual excluded move. It
verifies the downstream permitted king step and stalemate in all eight
orientations. A separately committed python-chess oracle checks raw and
filtered candidate sets and the legal stalemate line in all eight symmetries.
Both checker identities match their retained committed bytes. Production
source and playing documents remain byte-identical to the reviewed snapshot.
Formatting, document/dependency and whitespace checks pass.

Full findings, original versus corrected initial examples, retained results,
historical experiment scope and reproduction are permanent in
`decisions/kqk-half-b1-diagonal-analysis.md`. The wording recommendation is
stated in full in TASKS. This is a scoped counterexample audit, not a new
all-start experiment, blind review or usability claim.
