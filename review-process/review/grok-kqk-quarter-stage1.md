# Grok KQK quarter-board initial reading review

Frozen received snapshot commit:
`868ce227c4c69eb190d646cc2543ec906c96c3e8`.
Candidate instruction/author-source commit:
`a4d9267e114422410dbb41ad06fbcc210dde0ed3`.
Author runtime source identity: `cb118d80c3a47924`, unchanged.
Independent selector raw SHA-256:
`ce97ad5b379cf8304b9d819f7480d4a0fcae35be77f9ce3d0ef244b3c632ca50`.
Codex, 2026-10-21. Initial interpretation and scoped receiver checks;
no exhaustive method measurement or author-controller comparison.

## GQ1 — Initial files frozen; no demonstrated method failure

The source, reading, access record and input files are preserved byte-for-byte.
Current files at the reported input paths match the prepared packet. Output
workspace is `C:/temp/grok-kqk-quarter`, distinct from the prepared input
directory. Original-corner and continuation memory are retained; all
candidates of the first applicable rule are returned. Lexicographic selection
belongs only to the sample player. Z1 enumerates immediate mates; M2 uses
the prescribed mating square. No engine, tablebase or chess library is used.

The actual wording choices are:

- Proceeding to a phase resumes scanning there and skips failed entries.
  An entered phase with no move stops. This is a defensible reading of the
  common convention, not a demonstrated need for a fallback.
- Shrink-target distance is geometric outside the cage, with the target as
  endpoint; legal king moves remain separately required. Distance-one guarding
  supports this reading, including targets attacked by Black.
- Final confinement counts queen-unattacked interior squares and board edges,
  not additional squares removed by White's king. This follows the named
  confining pieces. Its corner-position checks match the eight table rows.

Keep these readings and any competing readings separately identified during
measurement. No instruction or implementation correction is adopted here.

## GQ2 — Sample and mechanics checks pass within their scope

Checker: `tools/checks/kqk_quarter_grok_initial_check.py`, exact source commit
`82864d1b842902ed59e7cb6c7fd38d2bcd4c1a3f`, LF SHA-256
`a966d6a354f36735f95ab76d011dfcad860cff65b817be724e0c2429adaaa1e3`.

The selfcheck reproduces with no failures, including 360 specified corner-
opposition pictures and 112 sample games. The receiver replays all samples
with python-chess: 922 White moves, all legal, all final positions mate,
maximum 21 White moves. The samples choose one White move, not every branch.

On 256 deterministic legal positions, all 7,090 legal White moves and their
27,709 Black replies match python-chess, including 446 queen captures.
Resulting piece placements, checks, mates and stalemates also match on those
samples. This does not prove the complete custom move generator or method.
The sample player checks only White-turn repetition; it is not a complete
draw audit and must not substitute for the stage-two harness.

## GQ3 — Access scope and proceed to measurement

The access record reports Grok 4.7/xAI, Python 3.12.10, empty memory indexes,
only the two supplied project inputs, no opened skill bodies and no author
source or prior results. The receiver retained relevant session/context files
and terminal logs as exact archive members. Model version, hidden host context
and prior freshness remain reported rather than independently certified.

The reading explicitly addresses player calculations, memory, target arrival,
initial occupancy, ties and goals reached on Black's reply. It does not claim
observed human usability.

Grok may now receive `02-measure.md` and the prepared neutral
`02-grok-mechanics.md`, recording both as inputs. Freeze the selector, retain
all choices/replies, independently validate custom mechanics over the graph,
test both-turn repetition and move limits, and retain exact harness identities
and original logs. Do not reveal author source or another reviewer's findings.
Gemini's initial reading is still pending.

Permanent interpretation findings, access limits, receipts and checks are in
`decisions/kqk-quarter-independent-2026-10-21.md`.
