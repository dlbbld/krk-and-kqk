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

The focused wording checker `tools/checks/article_wording_check.py` was
removed on 2026-12-04. It last passed at commit `df98729e` of 28 November;
later adopted wording changed the phrases it looked for. It
compared the revised document model with the previous guarded-square and
minimum-distance definitions over every legal connected position in the
relevant phases. It checked the depth translation, phase-zero order, rule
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

## Review and verification results

Claude Code reviewed the implementing commit
`2d2eda5bfe7d4e30fc17b9e6464ec2e61da2383e` on 2026-11-16, on macOS. Its
runtime source identity is `e5b9fdf83240b99e`. The runtime differs from
identity `37070183f472de43` only in rule labels, the order of the label
listing and comments.

- The exported graphs of all seven variants were compared line by line with
  those of `37070183f472de43`: every node, move, reply and longest-line value
  is identical. The only differences are the relabelled edges: the swapped
  phase-zero numbers in KRK half-board, and **3.3 King waiting move** and the
  cage-lock-square names in KRK quarter-board. The measured figures are
  therefore unchanged: 37 / 18.143610705, 36 / 24.908864633 and
  32 / 14.725080964.
- Quarter-board 3.4 and 4.R4/4.F4 were derived again from the written text
  alone and compared with the graph. 3.4 gives exactly the two permitted king
  moves on all 1,600 reached positions; 4.R4 and 4.F4 give the one permitted
  move on all 260 reached positions each, which always guards the rook and
  stays outside the quarter cage.
- On the committed tree these pass: formatting, lint, 141 Rust tests, the
  evidence harness (131 Python tests, complete replay of all seven variants
  and 400 longest-line games each), the seven audits, 34 of 34 live checks,
  the wording checker, the surface check, the illustrated-game replay
  (41 games, 286 White choices) and the document gates.
- Rebuilding the three active companions and compiling the paper reproduced
  the committed text. The printing PDF was not rebuilt on this machine, which
  lacks the Aptos fonts; its text carries the new wording and none of the old.

The review found no difference in play. It found leftovers of earlier
wording, corrected in the following commit: the paper's phase-zero rule
numbers and half-board figure caption, the Knight Follow terms in the
implementation notes, the depth wording in the README, two 3.4 captions of
the quarter-board companion, and "its rook cage lock square". The illustrated
games keep their source pins; only captions changed.
