# The claims in the Notes are checked, 2026-12-05

Measured commit: **`eb81400e3b934d213effae75eee36d1f73e865f8`** on `codex/post-0.8.0`. Runtime source
identity: **`443117dacc17f82e`**. Git commits, runtime digests and raw file
hashes are distinct identities.

## Decision

A Note in a method document is explanation, not playing instruction. On
2026-12-05 Daniel decided that the facts the Notes state are checked all the
same, because the Notes are printed in a scientific paper.

## The check

[note_claims_check.py](../tools/checks/note_claims_check.py) reads the Notes
from the instruction part of each method document. It refuses a Note it does
not know and reports a known Note that the document no longer has, so a new
or reworded Note cannot stay unchecked. A claim about play is tested on every
choice and reply of the program's exported graph. A claim about geometry is
tested on every placement it speaks of, with python-chess for the legal
moves. The live-check runner runs it for each method, and
[test_note_claims.py](../tests/test_note_claims.py) holds six rejection
controls.

## Result

All 13 Notes hold.

| Method | Claim | Cases |
| --- | --- | ---: |
| KRK half-board | The king approach square is a knight's move from Black's king | 1,536 placements |
| KRK half-board | Phases go forward only | 1,099,864 transitions |
| KRK quarter-board | A quarter cage of two times two squares with the rook guarded and Black's king in the corner is stalemate | 20 positions |
| KRK quarter-board | The target cage leaves the corner and one square next to it, and Black's king is confined to them | 16 positions |
| KRK quarter-board | Phases go forward only | 2,611,264 transitions |
| KRK quarter-board | 2.3 is played at most once | 2,392 choices |
| KRK quarter-board | After the reply to 2.3 there is a valid quarter cage, or 2.1 or 2.2 supplies the move | 10,920 replies |
| KRK quarter-board | When 3.1 applies, the rook moves at most two squares | 6,720 choices |
| KRK quarter-board | The lock squares do not change while the one-line quarter cage keeps its corner | 1,264 transitions |
| KRK quarter-board | In the rare corner start mate Black has exactly one legal reply after the first and after the second move | 152 choices |
| KQK Knight Follow | With the queen a knight's move from its corner the cage has two times three squares and Black's king in the corner has no legal move; diagonally next to it the cage has two times two squares and the king is in check | 704 positions |
| KQK Knight Follow | Phases go forward only | 1,774,624 transitions |
| KQK Knight Follow | Rules 1.3 and 1.4 are played at most once in total | 672 choices |
| KQK Knight Follow | After 1.3 or 1.4, 1.1 builds a valid quarter cage on our next move | 6,424 next moves |
| KQK Knight Follow | At 3.1 the queen reaches exactly one of the two queen cage lock squares, and the move creates the target cage | 416 choices |

With this check 27 of 27 live checks and all 186 Python tests pass on a clean
checkout of the measured commit. The receipts are in
[the evidence folder](evidence/note-claims-2026-12-05/).

Some of these claims had been checked before, inside other checks: the
quarter-board pairing bounds phase two, which covers 2.3, and compares the
lock squares through phase four. This check tests every Note in one place and
for all three methods.

Claude Code wrote this code-aware check. The 5 December Codex audit found
that it accepted a changed claim with the same opening words. Claude
switched it to full normalized Note text and added a regression test in
`1c5fc313`. See the [audit and candidate recheck](codex-verification-checker-audit-2026-12-06.md).
