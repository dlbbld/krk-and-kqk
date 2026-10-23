# Grok KQK quarter-board author comparison review

Frozen comparison snapshot commit:
`2f758e78eda2986454eff549c3433fb2407f31d0`.
Candidate instruction/author-source commit:
`a4d9267e114422410dbb41ad06fbcc210dde0ed3`.
Author runtime source identity: `cb118d80c3a47924`, unchanged.
Independent selector raw SHA-256:
`ce97ad5b379cf8304b9d819f7480d4a0fcae35be77f9ce3d0ef244b3c632ca50`.
Author graph raw SHA-256:
`cff7e66ce588ece31f2e3f3f4bc91167fee648659dfcc09ec80dac991409ccf1`.
Codex, 2026-10-21. Code-aware comparison, not another blind review or human
practice. No adopted instructions or production controller changed.

## GQ7 — Full reachable comparison and per-start lengths confirmed

The receiver traverses 294,072 independent states paired with all 293,128
author states and checks 2,120,312 reply/terminal edges. White candidates,
base rules, legal Black replies, concrete successor boards and normalized
memories all agree. Grok's own comparison checks child memories but not each
child board explicitly; the receiver closes that gap and retains four
negative target controls. Fresh native author graph generation reproduces
the retained raw hash.

All graph length values satisfy the longest-line recurrence with strictly
decreasing child values. Complete rooted pairing therefore establishes the
same L(s) separately for every start, beyond matching histograms. All 144,508
starts mate, maximum 37, sum 2,244,404, mean 561,101/36,127. Different printed
longest FENs reflect the tie break among 144 equally long starts.

The raw excess of 944 records comes entirely from an unused remembered
corner. It adds 2,040 M1 and 16 M2 edges: 640,656 raw candidates become
638,600 normalized candidates; 1,128 mates become 1,112. Other rule tallies
match directly. Original-corner state is retained during the paired selection,
so this conclusion does not assume normalization before testing.

## GQ8 — Reported helper differences are outside reached play

Direct calls into the actual archived Rust library reproduce both injected
examples. Continuing at L1 on an already-final cage gives two alternative
L3 king moves in the independent selector and no move in the author. The
FEN `8/8/8/8/8/8/4Q3/K5k1 w - - 0 1` places Black on g1, despite the report's
h1 prose label. This is not a two-move maneuver. Neither reached graph has
that FEN/L1 pair.

A phase-three scan in the no-cage blocked-line example enters then stops in
the independent selector, while the author skips the phase. Both candidate
sets are empty. That injected pair is also absent from reached play. No
additional playing correction is proposed or adopted for these unused states.

The actual author final-squares function matches the independent function on
all 144,508 legal placements: the same 896 cages and finishing squares. The
two target-distance filters match on all 61,824 legal two-target positions.
The receiver's retained Rust probe makes that latter check reproducible;
Grok's original supplemental scan was a separate unretained command.

## GQ9 — Evidence retained; Grok's computational cycle complete

Receiver checker and direct-library probe source commit:
`21f0d9cbd4214c37c266d565d786008c2c388fe6`.
Raw UTF-8 LF SHA-256 identities:

- Python checker: `c41b0bcf9ce4d446d7677f2fd69cabf0ef89855a85264e7485b4b3df1c1b684b`.
- Rust probe: `91a0972f387c6e155b80e5c13475e45ae69d7fe3ec218c534f074582af23e78e`.

The original comparison, harness/report/access files, raw graph and 68 updated
session/context/log/compaction members are retained. All earlier frozen files
are unchanged, and extracted author source matches the committed archive.
Both author and receiver execution succeeded natively on Windows; no security
settings changed or WSL fallback was needed. An initial probe link against the
release rlib failed with a file-format error; rebuilding the unchanged library
with native rustc succeeded. Separate original comparison stdout was not
available and is not recreated as an original log. The receiver probe retains
an output digest rather than the full stdout artifact.

The stage-two draw audit remains the draw evidence; this comparison preserves
its concrete paths and does not redo histories. The earlier no-threefold
versus at-most-once qualification remains. This completes Grok's computational
review of the packet, not a human-usability certification. Gemini's separate
revision-02 measurement remains pending and must not receive these findings
before being frozen. Durable evidence, commands, receipts and limits are in
`decisions/kqk-quarter-independent-2026-10-21.md`.
