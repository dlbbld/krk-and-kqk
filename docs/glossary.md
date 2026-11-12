# Shared method glossary

This is the master copy of the definitions. Each method also includes its
own complete definitions and tables, so instruction-only review packets
remain self-contained. `{piece}` is replaced by rook or queen. Terms are
unique within each group: KRK methods and KQK methods. Where the two groups
use the same short name, such as quarter cage, the heading names the group. The separate
[definition inventory](../tools/glossary_inventory.json) identifies each
defining heading, paragraph span, method, dependency, scope and branch.
The method documents and their exported review inputs contain plain Markdown.

The inventory and dependency gate checks wording and declared scope. It
cannot discover an unregistered new technical concept or prove that a
playing rule uses a definition within its scope. Those remain review tasks.

## King distance (Chebyshev distance)

**King distance (Chebyshev distance).** Compare the file and rank differences.
Use the greater number; if they are equal, use that value.

## Opposition

**Opposition.** The kings share a rank or file with one square between them.

## Square guarded by our king

**Square guarded by our king.** A square next to our king, including diagonally.

## Available square

**Available square.** A square to which the named piece can legally move.

## Free corner

**Free corner.** An unoccupied board corner.

## Bordering edge

**Bordering edge.** An edge rank or file meeting at Black's corner.

## Inward

**Inward.** Away from the specified board edge or edges, towards the board's
interior.

## Knight distance

**Knight distance.** Our queen is two squares along a rank and one along a
file from the black king, or two along a file and one along a rank. We also say
the queen is at knight distance from Black.

## Rank cage (KRK)

**Rank cage.** When the black king is on one side of the rook's rank and our
king is on the other, the ranks on the black king's side form a rank cage.

## File cage (KRK)

**File cage.** When the black king is on one side of the rook's file and our
king is on the other, the files on the black king's side form a file cage.

## Half cage (KRK)

**Half cage.** A rank cage or a file cage.

## Rank cage (KQK)

**Rank cage.** When the black king is on one side of the queen's rank and
our king is on the other, the ranks on the black king's side form a rank cage.

## File cage (KQK)

**File cage.** When the black king is on one side of the queen's file and
our king is on the other, the files on the black king's side form a file cage.

## Half cage (KQK)

**Half cage.** A rank cage or a file cage.

## Depth

**Depth.** For a rank cage, the number of ranks on the black king's
side, not counting the {piece}'s rank. For a file cage, the number of
files on the black king's side, not counting the {piece}'s file. A smaller
half cage has a smaller depth.

## Tightening

**Tightening.** Reducing the depth of a half cage.

## Quarter cage (KRK)

**Quarter cage.** Consider the rectangular blocks of board squares whose
opposite corners are the rook's square and a board corner, including both.
We call such a block a quarter cage when Black's king occupies a square of
the block that is not on the rook's rank or file and our king is outside the
whole block. The block's board corner is the quarter cage's corner.

## Quarter cage (KQK)

**Quarter cage.** Consider the rectangular blocks of board squares whose
opposite corners are the queen's square and a board corner, including both.
We call such a block a quarter cage when Black's king occupies a square of
the block that is not on the queen's rank or file and our king is outside the
whole block. The block's board corner is the quarter cage's corner.

## Quarter cage size (KRK)

**Quarter cage size.** The number of squares in the quarter cage. A smaller quarter cage has fewer squares.

## One-rank quarter cage (KRK)

**One-rank quarter cage.** A valid quarter cage whose squares lie on exactly two ranks.

## One-file quarter cage (KRK)

**One-file quarter cage.** A valid quarter cage whose squares lie on exactly two files.

## One-line quarter cage (KRK)

**One-line quarter cage.** A one-rank quarter cage or a one-file quarter cage.

## Quarter cage size (KQK)

**Quarter cage size.** The number of squares in the quarter cage. A smaller quarter cage has fewer squares.

## Rank count

**Rank count.** The number of ranks from the queen's rank to the quarter
cage's corner rank, including both.

## File count

**File count.** The number of files from the queen's file to the quarter
cage's corner file, including both.

## One-rank quarter cage (KQK)

**One-rank quarter cage.** A valid quarter cage whose squares lie on exactly two ranks.

## One-file quarter cage (KQK)

**One-file quarter cage.** A valid quarter cage whose squares lie on exactly two files.

## One-line quarter cage (KQK)

**One-line quarter cage.** A one-rank quarter cage or a one-file quarter cage.

## Queen shrink targets

**Queen shrink targets.** They exist only when there is a valid quarter cage.
They are the square next to the queen on its rank, towards the quarter
cage's corner, when the quarter cage has more than two files, and
the square next to the queen on its file, towards the quarter cage's
corner, when the quarter cage has more than two ranks. There may
be one or two targets. Always determine them from the current position.

## King shrink targets

**King shrink targets.** They exist only when there is a valid quarter cage.
They are the two squares next to the rook towards the quarter cage's
corner: one on the rook's file and one on the rook's rank. Always determine
them from the current position.

## Connected

**Connected.** Our king and rook stand next to each other, including diagonally.

## Target corner

**Target corner.** The corner on Black's side of the rook along the confined
rank or file.

## Final rook target

**Final rook target.** For a one-rank quarter cage, the knight-move square inward from
the target corner on the rook's rank. For a one-file quarter cage, the knight-move
square inward from the target corner on the rook's file.

## Final king target

**Final king target.** The other knight-move square inward from the target
corner, outside the quarter cage.

## Target cage

**Target cage.** Our rook and king are on their final targets. Black's king is
confined to two neighbouring edge squares, one of them the target corner.

## Final cage

**Final cage.** A valid quarter cage with our queen on a cage lock square of its
corner.

## Waiting move target

**Waiting move target.** When there is a valid quarter cage and the queen is
on neither an edge rank nor an edge file, one of the four squares diagonally
next to the queen lies in the quarter cage. The waiting move target is
the diagonally opposite square. Always determine it from the current position.

Note: When the queen is on an edge rank or file, this term is not used in play.

## Cage lock squares

**Cage lock squares.** Each corner has two, listed in the table.

## Cage lock square of a one-line quarter cage

**Cage lock square of a one-line quarter cage.** For a one-rank quarter cage, the cage lock
square of its corner on the queen's rank. For a one-file quarter cage, the one on the
queen's file.

## Support mating square

**Support mating square.** The square in the table row of the one-line quarter cage's
cage lock square. It is a knight's move from the corner.

## Mating square

**Mating square.** The square diagonally next to the corner.

## Empty edge line

**Empty edge line.** One of the four outer lines - rank 1, rank 8, the a-file or
the h-file - with neither king standing on it.

## King approach square (KRK)

**King approach square.** For rank play: defined only when Black is on a rank
immediately next to the rook's rank. It lies on the rank immediately next to
the rook's rank on the other side, a knight's move from the black king,
towards file h if Black is on files a-d, or towards file a if Black is on
files e-h.

For file play: defined only when Black is on a file immediately next to the
rook's file. It lies on the file immediately next to the rook's file on the
other side, a knight's move from the black king, towards rank 8 if Black is
on ranks 1-4, or towards rank 1 if Black is on ranks 5-8.

## King approach square (KQK)

**King approach square.** For rank play: defined only when Black is on the rank
immediately next to the queen's rank. It lies on the rank immediately
next to the queen's rank on our king's side, a knight's move from the black
king, towards file h if Black is on files a-d, or towards file a if Black is on
files e-h.

For file play: defined only when Black is on the file immediately next to the
queen's file. It lies on the file immediately next to the queen's file on
our king's side, a knight's move from the black king, towards rank 8 if Black
is on ranks 1-4, or towards rank 1 if Black is on ranks 5-8.

## Moving our king towards a square

**Moving our king towards a square.** Step towards it along the shared rank or
file. If neither is shared, step diagonally, reducing both coordinate
differences.

## Black's starting corner

**Black's starting corner.** The corner occupied by Black's king when phase zero
B begins. Remember it throughout that phase.

## Shared queen finishing table

| Corner | Cage lock square | Support mating square | Mating square |
| --- | --- | --- | --- |
| a8 | d7 | b6 | b7 |
| a8 | b5 | c7 | b7 |
| h8 | e7 | g6 | g7 |
| h8 | g5 | f7 | g7 |
| a1 | d2 | b3 | b2 |
| a1 | b4 | c2 | b2 |
| h1 | e2 | g3 | g2 |
| h1 | g4 | f2 | g2 |
## Valid quarter cage (KRK)

**Valid quarter cage.** A quarter cage that does not consist of two times two squares.

## Invalid quarter cage (KRK)

**Invalid quarter cage.** A quarter cage consisting of two times two squares.

Note: With our king guarding the rook, Black's king in the corner of this
block has no legal move. The ordinary building and shrinking rules
therefore require a valid quarter cage.

## Valid quarter cage (KQK)

**Valid quarter cage.** A quarter cage in which the queen is not a knight's
move from its corner.

## Invalid quarter cage (KQK)

**Invalid quarter cage.** A quarter cage in which the queen is a knight's
move from its corner.

Note: This block consists of two times three or three times two squares.
With Black's king in its corner, Black has no legal move. The ordinary building and shrinking rules therefore require a valid quarter cage.

## Valid half cage (KQK)

**Valid half cage.** A half cage except when Black's king is in a corner and
the queen is at knight distance from Black.

## Invalid half cage (KQK)

**Invalid half cage.** A half cage in which Black's king is in a corner and
the queen is at knight distance from Black.

Note: Black has no legal move in this configuration. The same validity
condition applies to rank cages and file cages.
