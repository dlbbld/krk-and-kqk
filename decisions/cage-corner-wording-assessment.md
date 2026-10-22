# Assessment: describe the retained cage instead of crossing Black's lines

2026-10-22. Initial assessment followed by Daniel's wording decisions and
the quarter-board adoption below. The production controllers are unchanged.

Assessed source: commit `4027fdb5fa10ca9b61504b8ca500e839a9ab49ac`, runtime
source identity `56830c5f8fb69c2e`.

## Geometric equivalence

For an existing quarter-board cage, Black is strictly on one side of the
rook's or queen's rank and strictly on one side of its file. Those two sides
determine the cage's board corner. For a move producing another cage,
retaining that corner is equivalent to retaining both sides: reaching
Black's rank or file leaves no cage, and crossing either changes its corner.
This is a condition on the position immediately after White's piece move,
compared with the cage immediately before it. It adds no remembered corner
across turns and changes no continuation or final-cage test timing.

The current controllers express these conditions through coordinate signs:
`rook_shrinks` and `push_moves` in `src/krk/quarter.rs`, `same_side` and
`cage_moves` in `src/kqk/cage_knight.rs`, and `same_side` in
`src/kqk/quarter.rs`. The equivalence follows from the cage definitions;
this assessment is not a new exhaustive play measurement.

## Recommended scope

| Method and instruction | Suitable cage wording |
| --- | --- |
| KRK quarter-board FR1 and FF1 | Retaining the one-line cage with the same corner. |
| KRK quarter-board R1 | Making a smaller cage with the same corner. |
| KQK knight approach K1, K2 and F3 | Keeping a valid cage with the same corner; subsequently adopted below. |
| KQK quarter-board phase-two entry and A1 | Making a smaller cage with the same corner. |
| KQK quarter-board R2 | Retaining the cage with the same corner. |

KRK FR1/FF1 already operate on a one-line cage and keep the rook on its
current rank/file. Keep their guarded destination, direction towards Black,
smaller-cage requirement, farthest choice and final-rook-target limit. The
last limit is independent of Black's line and must not be removed.

For example, with Kc3/Rb2 against Kc1, Rd2 would create a smaller cage but
switch its corner from h1 to a1. Both the current crossing restriction and
the proposed same-corner condition exclude it.

The other listed phases need not yet have a one-line cage. Adding that
qualifier there would change play. In cage-knight K1/K2/F3, preserve the
word **valid**, all existing destination-safety conditions, and the knight
distance or adjacency requirement. In particular, F3 may enlarge the cage;
same corner does not mean smaller cage.

For KQK quarter R2, the queen moves one orthogonal square towards Black.
With the same corner the new rectangle is a subset of the old rectangle,
so our king remains outside it. Requiring a retained cage also excludes
reaching Black's line, as the existing instruction explicitly does. Retain
the destination-safety and forbidden-cage exclusions.

Apply any eligibility restrictions before choosing a smallest cage or
farthest move. These recommendations do not alter the selection priorities.

## Occurrence audit

The instruction-level occurrences of Black-line crossing are exactly the
rules listed above. Related explanations occur in each of those three
method documents and should be aligned if the wording is adopted. They
can still explain why crossing changes the cage's corner.

KQK quarter L1/L2 already use the approved same-corner one-line wording.
Neither half-board method has an instruction prohibiting crossing Black's
rank or file. KRK half-board explanatory references to crossing our king's
line, or our king crossing the rook's line, describe different geometry.

## Daniel's decision: keep knight-approach crossing wording

Later on 2026-10-22 Daniel chose to leave the Black-rank/file crossing
wording in the KQK cage-knight method. The queen's knight approach is the
focus here, so do not replace K1/K2/F3's crossing phrases with same-corner
cage wording. Their existing valid-cage conditions remain. This declines
the earlier cage-based wording recommendation for those rules without
changing their moves or adopting a method rename.

## Quarter-board wording adopted; knight approach discussion reopened

Later on 2026-10-22 Daniel accepted the quarter-board recommendations.
The instruction documents now use the smaller-cage same-corner condition
in KRK quarter R1 and KQK quarter phase-two entry/A1; KRK FR1/FF1 retain
the one-line cage with the same corner; KQK quarter R2 retains the cage
with the same corner. Related explanations are aligned. All safety,
forbidden-cage, direction, minimum/farthest selection, final-target and
continuation conditions remain. The geometric equivalence above explains
why the production controllers need no change; no new exhaustive play
measurement is claimed.

Daniel also reopened whether to align KQK knight approach K1/K2/F3.
The recommendation is again "keeping a valid cage with the same corner":
the existing rules already ask the player to check a valid cage, and this
would replace the crossing test within that check while keeping knight
distance or adjacency as the main task. These rules do not require a
one-line cage, and F3 need not shrink. Their current text is unchanged
pending Daniel's decision.

A1's proposed four-square mating ending remains a separate pending change.

## Knight approach alignment and natural filenames adopted

Daniel then explicitly approved the alignment for K1/K2/F3 on 2026-10-22.
The instructions now say to keep a valid cage with the same corner, preserving
knight distance or adjacency as the main task and preserving safety, choice
sets and continuation timing. No one-line or shrinking condition is added.
This supersedes the earlier decision to keep the crossing wording.

He also requested natural filenames. The method document is now
`docs/methods/kqk-knight-approach-method.md`, and its Rust controller is
`src/kqk/knight_approach.rs`, exported as `kqk::knight_approach`. Current
links, source inventories, imports, test imports and future review packet
builders follow these names. The canonical CLI selector is
`--knight-approach`; the old `--cage-knight` still selects the same method.
The controller body is unchanged apart from its opening documentation comment.

Frozen review packets, independent selectors, measurements and input lists
retain their original names and hashes. Historical source references and
pinned checker versions are not rewritten to pretend they used the new names.
The renamed source and updated display/selector necessarily have a new runtime
identity; the earlier recorded identities continue to describe their exact
historical trees.

## Rename regression validation

The pre-change snapshot uses exact committed source
`2001a34bc2a7949f85f1dc01cf495394ecf8d57d`, runtime `56830c5f8fb69c2e`.
The adopted source is `5941a976c883d1eea688d9a1bc47a498d6872f3b`, runtime
`a84dfd04a7870274`. Both source inventories and binaries were checked against
their checkout identities at capture time. Both commits remain reachable.

The reusable checker is [method_graph_fingerprint.py](../tools/checks/method_graph_fingerprint.py),
committed at `2001a34` and unchanged in `5941a97`. Its UTF-8 LF SHA-256 is
`52b891809896bc5d28622cde0b3ecd9515cc37c23f928e987ee9f6fc819abd04`.
It checks each graph's source and displayed-name headers, then hashes every
remaining node/edge row, including every move, reply, memory and stored value.
Only those two verified headers are excluded from comparison.

All six full payloads agree exactly: KRK half-board, optional half-board,
KRK quarter-board, KQK knight approach, KQK half-board and KQK quarter-board.
Their node, root and reply-edge counts also agree. This is a complete
regression comparison with the pre-rename controller, not a new independent
derivation from the revised instructions or a human usability review.

The retained [before snapshot](evidence/kqk-knight-approach-alignment/before.json)
and [after snapshot](evidence/kqk-knight-approach-alignment/after.json) include
all payload hashes, source/dependency identities, binary hashes and commits.
Their exact raw CRLF SHA-256 hashes are respectively
`e6f7ed2a7d29ef7fa76958e107c1920882d60eae07f9ad18f80f24c03bc37060`
and `0c77d3fd90e6716297725315ac6058ebb5d9c9230720251f2ac6723c57ee6f7a`.
The local attributes file preserves those bytes in Git. Each source/checker
hash inside the snapshots explicitly uses LF-normalized content.

Reproduce with a native release build at each of those commits and run the
checker with `--output` to new snapshot paths; use `--compare` with the
before snapshot for the adopted run. No experiment patch is involved.

Validation also passed: 98 native Windows Rust tests, 57 Python tests,
formatting, document links/dependency gates, all continuation texts, and a
fresh packet-builder smoke test using `kqk-knight-approach`. Default selection,
the new selector and its old alias return the same identity, labels and moves
on legal sample positions. One initially chosen smoke-test FEN had Black
already in check and was correctly rejected; the replacement samples were
validated with python-chess. No method or legality correction resulted.

## Unrequested compatibility alias removed

Daniel explicitly rejected the assistant's unrequested compatibility alias.
Commit `062e2045ef0eca78448760e811e420bfa2c56842`, runtime identity
`3ec6f006d06486a0`, removes `--cage-knight` from the selector and help;
current documentation and live checkers use `--knight-approach` only.
Do not add compatibility aliases for development renames unless requested.
This supersedes the earlier alias choice, not the rename or playing wording.

Native release builds, formatting, nine checker-library tests and document
gates pass. CLI checks confirm the new selector matches default identity,
labels and a legal move sample, the removed selector is rejected, and help
does not advertise it. There is no playing-controller change or new full
graph measurement. The retained graph snapshots above still describe their
exact committed sources, including the earlier source's now-removed alias.
