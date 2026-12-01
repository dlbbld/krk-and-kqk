# Gemini instruction-first review of KRK half-board

Reviewed commit `3323d740f0835c6ad8e8fd0fa4632f35b09937cf`  
Runtime source identity `d3244f69d707d36c`  
**Verdict: approve KRK half-board.**

**H1 — Non-blocking comment correction.** The comments at lines 234 and 253 of `src/krk/half.rs` reverse the phase-zero labels for kings sharing a rank or file. The instructions and executable code use 0.1 for a shared file and 0.2 for a shared rank. With the kings on a8 and c8, the expected and observed result is `d7d6` under 0.2(1). Reproduce with `krk_daniel --half moves "k1K5/3R4/8/8/8/8/8/8 w - - 0 1"`.

Gemini 4 Carbon High independently derived the selector in an isolated workspace. Its five sample games replayed successfully. Under every permitted White choice and legal Black reply, all 175,168 starts mated within 37 White moves. After freezing the blind assessment, the paired comparison found zero differences in per-start lengths, candidate moves, canonical rule and step numbers, Black replies or successor behaviour across 384,936 paired states.

Daniel stopped the round after this method. The quarter-board retry was cancelled before implementation. Knight Follow did not start. The [permanent review](../../decisions/gemini-krk-half-instruction-first-2026-12-01.md) contains the findings, exact freezes, original evidence and reproduction commands.
