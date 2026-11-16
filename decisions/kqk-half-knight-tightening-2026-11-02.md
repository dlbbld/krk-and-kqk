# KQK half-board: knight-distance tightening — 2026-11-02

**Adopted.** Step two of rebuilding the KQK half-board method around the check
push experiment, which Daniel approved on 2026-11-02 after
[step one](kqk-half-check-push-2026-11-01.md). The queen move to knight
distance (experiment switches W and G) was adopted as
[step three](kqk-half-knight-queen-move-2026-11-02.md) the same day.

## Rule

**2.R1/2.F1 Tighten the half cage** gains one sentence: if several squares
tighten the valid half cage equally far, use one at knight distance from Black
if there is one. Squares that would leave an invalid half cage (Black in a
corner, queen at knight distance) never tighten, so the preference cannot
choose them.

With Ka1/Qa5 against Kb8, Qa6 and Qb6+ both tighten to depth two; 2.R1 now
plays only **Qa6**. The method text's earlier example continued Qb6+ Ka8 with
"2.R2 supplies Qh6"; since the 2026-10-31 crossing change that move belongs
to the wait (now 2.R7), as the Rust test already stated. The example is
rewritten.

In the previous method, 22,904 of 83,104 tightening decisions (per rule and
state) offered both knight-distance and other squares; now none do.

## Results

| Variant | All starts mate | Maximum | Mean per-start longest | Shorter / same / longer |
| --- | --- | ---: | ---: | --- |
| Step one, check push (`49effc383565bc0f`) | yes | 31 | 13.937581310 | — |
| **With knight-distance tightening, adopted** | **yes** | **31** | **13.754671022** | **11,464 / 133,044 / 0** |

The [longest game](evidence/kqk-half-knight-tightening-2026-11-02/longest.pgn)
still starts from `8/8/8/8/8/7Q/2k5/K7 w - - 0 1`.

## Verification

Measured on commit `b21cce76fdca09299a5ce159fcff645f2c956b92` (runtime
identity `7706cccc20219c2b`) with `KQK_CHECK=PK kqk_daniel --half-check audit`.
The adopted controller (`778c452eb488f06d`) exports a graph equal line for
line to the measured graph after mapping the experiment labels to the current
rule numbers; only the source header differs
([results](evidence/kqk-half-knight-tightening-2026-11-02/results.json)).

Run on the adopted tree: `cargo test --release --all-targets`, `cargo clippy
--all-targets -- -D warnings`, `cargo fmt --check`, `rule_form_check.py`,
`glossary_gate.py`, `doc_gates.py` and all 33 checks of
`tools/live_checks.py`.

These are computational checks, not evidence of human usability or an
independent instruction-only review.
