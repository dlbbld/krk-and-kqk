# Gemini KRK half-board independent review

Candidate commit: `8cd7d8c8a512ec7efbe200151825634d2599ccd5`.
Runtime source identity: `f22ca3c8c77ccf8d`.

**Review complete; exhaustive checks, comparison and corrected PGN verified.**
Development review evidence, not publication certification. Practical usability
has not been tested. No adopted playing instruction or production code changed.

Gemini `gemini-3.8-flash-high`, with high effort through AGY 1.4.7, performed
the review. Argon High exhausted its quota before reading; the standing approved
Flash fallback was used. The initial prose reading, independent selectors,
games, measurement source, exhaustive results and independent assessment were
frozen before author source or results became available. The same isolated
context then completed the code-aware comparison. The coordinator executed
committed reviewer programs in separate network-disabled Ubuntu/WSL namespaces.

## Verified result

The corrected independent selector mates from **all 175,168 legal starting
positions**, under every permitted White choice and legal Black reply. The
maximum is **37 White moves**. The mean of each start's longest permitted line
is **3,178,180 / 175,168 = 18.143610705151627 White moves**; this is not an
average game length under random or human play. The domain starts White to
move with a zero halfmove clock and no castling/en-passant rights.

The independent graph reports no rook-loss, stalemate, cycle, threefold draw,
instruction-gap, one-move-claim or prescribed-mate failure. Twofold repetition
is reachable from 240 starts; it is not itself a draw. The 73-ply maximum is
below the zero-clock fifty-move boundary.

The full comparison traversed **313,336 paired states**, covering every one of
the author's **242,840 states**. It matched all **359,096 White candidate
variants**, **1,401,040 Black replies and successor memories**, **584 terminal
mates**, and every per-start longest-line value. No move, reply, destination
board or continuation-state discrepancy remains in that comparison.

## GKRK-C1 — reviewer rule-attribution defect

Complete selecting-rule agreement was **not** achieved. There are **23,056
normalized rule-label discrepancies** across 21,292 paired-state records:
11,528 rank cases and 11,528 file cases. Gemini's frozen selector sometimes
uses 2.R2/2.F2 where the author correctly selects 2.R3/2.F3; the prescribed
physical move and successor behavior agree.

Example: `8/8/8/8/8/8/2k5/KR6 w - - 0 1` (White Ka1/Rb1, Black Kc2).
Both select `Rb8`, but Gemini labels it 2.F2 and the author 2.F3. The
hypothetical step `Rb1-c1` would put the rook on Black's file, so it would
not tighten a file cage. Gemini omitted the written "would tighten" condition.
That condition is already explicit; this is a reviewer coding error, not a
missing playing instruction or a proposed production correction.

The first selector also omitted an allowed direction choice. The first two
selectors incorrectly counted the moving rook as its own guard, producing
20,452 rook-loss starts. Those versions and failures are preserved; their
all-start maximum and mean remain undefined. The separately frozen king-guard
correction produced the successful exhaustive result above. Initial stalemate
allegations were retracted as ordinary king-geometry errors.

## Review verdicts and remaining observations

| Review question | Outcome |
| --- | --- |
| Understanding | Qualified by the documented reading and coding corrections; the initial interpretation is preserved, not represented as flawless. |
| Independent play and derivation | Complete independent exhaustive measurement and complete subsequent move/state comparison, with the selecting-rule defect above retained. |
| Readability and player obligations | Explicitly reviewed; Daniel resolved the two editorial points below on 2026-11-18. Predictions about player difficulty are not usability observations. |

**GKRK-W1 — exit-state wording:** the general definition refers to a position
after Black's reply, while explicitly prescribed mating moves have no Black
reply. Consider making that descriptive distinction explicit. This is separate
from the zero unexpected-terminal-continuation count in the measured selector.

**GKRK-W2 — rule 0.2 presentation:** consider repeating the rank-sharing
condition in its body, rather than relying on the heading and phase-zero
priority. The reviewed procedure has no demonstrated move gap there.

Daniel subsequently approved GKRK-W1's descriptive clarification for all three
article methods and chose to leave rule 0.2 unchanged (GKRK-W2). Both points are
closed; the permanent record retains the decision. No playing rule changed.
The player must track
the active phase, chosen playing direction and manoeuvre step, apply the stated
priority and geometric definitions, and reassess the position after Black's
reply. Ease of learning, remembering or playing was not established.

## Evidence and report corrections

The [permanent record](../../decisions/gemini-krk-half-review-2026-11-18.md)
contains the input boundaries, source commits, manifests, exact commands,
exhaustive results and comparison records. The comparator was frozen before
execution; its ten fault-injection controls and a broader 500-root check passed
when rerun by the coordinator. Computation and executable replay were in WSL;
no native Windows execution is claimed.

Read Gemini's [final report](../../decisions/evidence/gemini-krk-half-review-2026-11-18/final-assessment/work/final-review.md)
together with its [final factual erratum](../../decisions/evidence/gemini-krk-half-review-2026-11-18/final-correction/work/final-erratum.md)
and the permanent record's coordinator qualifications. The original
report incorrectly used the longest game's `Ka1/Ra2 versus Kb4` position as a
rule discrepancy, confused cage depth with king-rook separation, and called an
explicit condition unwritten. Those statements do not override the retained
comparison data. The original reports and PGN remain frozen for provenance;
the corrected PGN preserves the moves and independent rule labels while
removing unsupported author-rule notes.
The [corrected longest-game PGN](../../decisions/evidence/gemini-krk-half-review-2026-11-18/final-correction/work/longest-game-corrected.pgn)
was regenerated and legally replayed from committed source: 73 plies, checkmate.
The erratum still misnames phase-zero step 2 in a parenthesis; it is the rook
waiting move, not a king approach. The measured selector follows the actual
rook manoeuvre, and this residual prose slip is explicitly excluded from the
coordinator's account.

Final checks passed: document/link/dependency gates, 24 gate tests, six
instruction-export tests, committed-source witness replay and byte-identical
PGN regeneration. Production source is unchanged; the later approved edit to
the exit-state definition is recorded above. The original review evidence
remains pinned to its original candidate.
