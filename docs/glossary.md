# Shared method glossary

This is the master copy of the definitions. Each method also includes its
own complete definitions and tables, so instruction-only review packets
remain self-contained. `{piece}` is replaced by rook or queen. The separate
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

## Queen knight distance

**Queen knight distance.** Our queen is two squares along a rank and one along a
file from the black king, or two along a file and one along a rank. We also say
the queen is at knight distance from Black.

## Rook rank cage

**Rook rank cage.** When the black king is on one side of the rook's rank and our
king is on the other, the ranks on the black king's side form a rook rank cage.

## Rook file cage

**Rook file cage.** When the black king is on one side of the rook's file and our
king is on the other, the files on the black king's side form a rook file cage.

## Rook half cage

**Rook half cage.** A rook rank cage or a rook file cage.

## Queen rank cage

**Queen rank cage.** When the black king is on one side of the queen's rank and
our king is on the other, the ranks on the black king's side form a queen rank
cage, unless Black's king is in a corner and the queen is at knight distance
from Black.

Note: This exclusion avoids stalemate, an immediate draw. With the queen at
knight distance from Black's king in a corner, Black has no legal move.

## Queen file cage

**Queen file cage.** When the black king is on one side of the queen's file and
our king is on the other, the files on the black king's side form a queen file
cage, unless Black's king is in a corner and the queen is at knight distance
from Black.

Note: This exclusion avoids stalemate, an immediate draw. With the queen at
knight distance from Black's king in a corner, Black has no legal move.

## Queen half cage

**Queen half cage.** A queen rank cage or a queen file cage.

## Depth

**Depth.** For a {piece} rank cage, the number of ranks on the black king's
side, not counting the {piece}'s rank. For a {piece} file cage, the number of
files on the black king's side, not counting the {piece}'s file. A smaller
{piece} half cage has a smaller depth.

## Tightening

**Tightening.** Reducing the depth of a {piece} half cage.

## Rook quarter cage

**Rook quarter cage.** Consider the rectangular blocks of board squares whose
opposite corners are the rook's square and a board corner, including both. We
call such a block a rook quarter cage when Black's king occupies a square of the
block that is not on the rook's rank or file, our king is outside the whole
block, and the block does not consist of two times two squares. The block's
board corner is the rook quarter cage's corner.

Note: Excluding a block of two times two squares is essential to avoid
stalemate, an immediate draw. With our king guarding the rook, Black's king
in the corner of this block has no legal move.

## Queen quarter cage

**Queen quarter cage.** Consider the rectangular blocks of board squares whose
opposite corners are the queen's square and a board corner, including both. We
call such a block a queen quarter cage when Black's king occupies a square of
the block that is not on the queen's rank or file, our king is outside the whole
block, and the queen is not a knight's move from the block's corner. The block's
board corner is the queen quarter cage's corner.

Note: This exclusion avoids stalemate, an immediate draw. With the queen a
knight's move from the block's corner, Black's king in that corner has no legal
move.

## Rook quarter cage size

**Rook quarter cage size.** The number of squares in the rook quarter cage. A smaller rook quarter cage has fewer squares.

## Rook one-rank quarter cage

**Rook one-rank quarter cage.** A rook quarter cage whose squares lie on exactly two ranks.

## Rook one-file quarter cage

**Rook one-file quarter cage.** A rook quarter cage whose squares lie on exactly two files.

## Rook one-line quarter cage

**Rook one-line quarter cage.** A rook one-rank quarter cage or a rook one-file quarter cage.

## Queen quarter cage size

**Queen quarter cage size.** The number of squares in the queen quarter cage. A smaller queen quarter cage has fewer squares.

## Rank count

**Rank count.** The number of ranks from the queen's rank to the queen quarter
cage's corner rank, including both.

## File count

**File count.** The number of files from the queen's file to the queen quarter
cage's corner file, including both.

## Queen one-rank quarter cage

**Queen one-rank quarter cage.** A queen quarter cage whose squares lie on exactly two ranks.

## Queen one-file quarter cage

**Queen one-file quarter cage.** A queen quarter cage whose squares lie on exactly two files.

## Queen one-line quarter cage

**Queen one-line quarter cage.** A queen one-rank quarter cage or a queen one-file quarter cage.

## Queen shrink targets

**Queen shrink targets.** They exist only when there is a queen quarter cage.
They are the square next to the queen on its rank, towards the queen quarter
cage's corner, when the queen quarter cage has more than two files, and
the square next to the queen on its file, towards the queen quarter cage's
corner, when the queen quarter cage has more than two ranks. There may
be one or two targets. Always determine them from the current position.

## Rook shrink targets

**Rook shrink targets.** They exist only when there is a rook quarter cage.
They are the two squares next to the rook towards the rook quarter cage's
corner: one on the rook's file and one on the rook's rank. Always determine
them from the current position.

## Connected

**Connected.** Our king and rook stand next to each other, including diagonally.

## Target corner

**Target corner.** The corner on Black's side of the rook along the confined
rank or file.

## Final rook target

**Final rook target.** For a rook one-rank quarter cage, the knight-move square inward from
the target corner on the rook's rank. For a rook one-file quarter cage, the knight-move
square inward from the target corner on the rook's file.

## Final king target

**Final king target.** The other knight-move square inward from the target
corner, outside the rook quarter cage.

## Target cage

**Target cage.** Our rook and king are on their final targets. Black's king is
confined to two neighbouring edge squares, one of them the target corner.

## Final cage

**Final cage.** A queen quarter cage with our queen on a cage lock square of its
corner.

## Waiting move target

**Waiting move target.** When there is a queen quarter cage and the queen is
on neither an edge rank nor an edge file, one of the four squares diagonally
next to the queen lies in the queen quarter cage. The waiting move target is
the diagonally opposite square. Always determine it from the current position.

Note: When the queen is on an edge rank or file, this term is not used in play.

## Cage lock squares

**Cage lock squares.** Each corner has two, listed in the table.

## Cage lock square of a queen one-line quarter cage

**Cage lock square of a queen one-line quarter cage.** For a queen one-rank quarter cage, the cage lock
square of its corner on the queen's rank. For a queen one-file quarter cage, the one on the
queen's file.

## Support mating square

**Support mating square.** The square in the table row of the queen one-line quarter cage's
cage lock square. It is a knight's move from the corner.

## Mating square

**Mating square.** The square diagonally next to the corner.

## Empty edge line

**Empty edge line.** One of the four outer lines - rank 1, rank 8, the a-file or
the h-file - with neither king standing on it.

## King approach square

**King approach square.** For rank play: defined only when Black is on the rank
immediately next to the {piece}'s rank. It lies on the rank immediately
next to the {piece}'s rank on our king's side, a knight's move from the black
king, towards file h if Black is on files a-d, or towards file a if Black is on
files e-h.

For file play: defined only when Black is on the file immediately next to the
{piece}'s file. It lies on the file immediately next to the {piece}'s file on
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
