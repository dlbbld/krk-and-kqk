# Article presentation and cage lock squares

Daniel approved these changes individually after development release 0.7.0,
then requested implementation on `codex/post-0.7.0` on 2026-11-16.

## Adopted scope

The three article methods share an introduction giving the pieces, legal
White-to-move starting domain, zero halfmove clock and guarantee of checkmate
within 50 White moves for every permitted choice and Black reply. Retain the
paragraph about detailed wording and practical usability. The document order
is introduction, plan, definitions, how to follow the instructions, playing
instructions, then explanations, examples and verification. The two
move-availability guarantees appear as ordinary reading-guidance text.
Within each rule, only its number and name are bold.

KRK half-board includes the rook's line in the half cage and counts it in
depth. Every depth increases by one. The edge cage is depth two, and the
2.R5/2.F5 threshold is greater than two. Phase zero lists kings sharing a
file as 0.1 and kings sharing a rank as 0.2. Direction selection says to keep
the direction for the rest of the game and continue immediately with its rules.

KRK quarter-board determines the king shrink targets at phase level before
checking 3.2-3.4. Rule 3.3 is King waiting move. Rule 3.4 explicitly moves our
king along its rank onto the rook's file or along its file onto the rook's
rank, with either permitted. Rules 4.R4/4.F4 explicitly distinguish the line
through the king cage lock square, the line through the rook and the remaining
case. The diagonal destination must guard the rook and be outside the valid
quarter cage. The remaining case moves onto the rook's rank/file. The phrase
one square is omitted for these ordinary king moves.

Final rook target and final king target become rook cage lock square and king
cage lock square. Knight Follow uses queen cage lock square and target cage.
The shared concept permits method-specific definitions. The KRK target cage
requires both pieces on their lock squares; Knight Follow's target cage
requires the queen on its lock square before the king approaches for mate.

Both quarter-cage methods say contained on exactly two ranks/files. KRK's
invalid-cage note explicitly includes Black to move. The cage-building entry
conditions retain no quarter cage or an invalid quarter cage.

## Implementation and verification

The existing production move selection implements the approved move sets.
Runtime edits update public rule labels and listing order. The shared internal
half-cage API retains its open-side count for existing callers and experiments;
the written depth is that value plus one. The independent KRK quarter-board
document model now derives the explicit movement cases.

The focused [wording checker](../tools/checks/article_wording_check.py)
compares the revised document model with the previous guarded-square and
minimum-distance definitions over every legal connected position in the
relevant phases. It checks the depth translation, phase-zero order, rule
emphasis and inclusion of the starting domain in instruction-only exports.
It is a local equivalence check. Complete-game measurement figures retain
their exact source identities in the earlier adoption records.

The glossary inventory, export readers, generated paper appendix, annotated
examples and three active illustrated companions follow the new terminology.
Illustrated-game provenance retains the original source commits. Its checker
normalizes only the exact approved label, listing-order and explanatory-comment
edits before applying the existing source comparisons and replaying the games.

Run the focused checker and document gate with Python. Run Rust tests and the
example replay with Ubuntu/WSL binaries under `target/wsl-tests`, as documented
in the project instructions. Rebuild the printing PDF, three active companions
and paper appendix, then compile and visually inspect the PDFs.

This is development adoption. Practical usability remains untested. Renewed
independent instruction-first review and the publication gate remain pending.
