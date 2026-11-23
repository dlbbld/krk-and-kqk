# Shared method glossary

This is the master copy of the definitions. Each method also includes its
own complete definitions and tables, so instruction-only review packets
remain self-contained. `{piece}` is replaced by rook or queen. Terms shared across methods have explicit method-specific definitions where
needed. KRK and KQK cage lock squares name the participating pieces. Where the two groups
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

## Inward

**Inward.** Away from the specified board edge or edges, towards the board's
interior.

## Knight distance

**Knight distance.** Our queen is two squares along a rank and one along a
file from the black king, or two along a file and one along a rank. We also say
the queen is at knight distance from Black.

## Rank cage (KRK)

**Rank cage.** When Black's king and our king are on opposite sides of the
rook's rank, we call the ranks on Black's king's side, including the rook's
rank, the rank cage.

## File cage (KRK)

**File cage.** When Black's king and our king are on opposite sides of the
rook's file, we call the files on Black's king's side, including the rook's
file, the file cage.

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

**One-rank quarter cage.** A valid quarter cage whose squares are contained on exactly two ranks.

## One-file quarter cage (KRK)

**One-file quarter cage.** A valid quarter cage whose squares are contained on exactly two files.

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
be one or two targets.

## King shrink targets

**King shrink targets.** They exist only when there is a valid quarter cage.
They are the two squares next to the rook towards the quarter cage's
corner: one on the rook's file and one on the rook's rank.

## Connected

**Connected.** Our rook is on a square guarded by our king.

## Rook cage lock square

**Rook cage lock square.** For a one-line quarter cage, the square of the quarter
cage a knight's move from the quarter cage's corner.

## King cage lock square

**King cage lock square.** For a one-line quarter cage, the square outside the
quarter cage a knight's move from the quarter cage's corner.

## Target cage (KRK)

**Target cage.** A one-line quarter cage with our rook on the rook cage lock square
and our king on the king cage lock square.

**Note:** In the target cage, only two squares of the quarter cage are not on the
rook's rank or file: the quarter cage's corner and one square next to it.
Black's king is confined to these two squares.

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

## King approach square

**King approach square.** For rank play: defined only when Black is on a rank
immediately next to the {piece}'s rank. It lies on the rank immediately next to
the {piece}'s rank on the other side, a knight's move from the black king,
towards file h if Black is on files a-d, or towards file a if Black is on
files e-h.

For file play: defined only when Black is on a file immediately next to the
{piece}'s file. It lies on the file immediately next to the {piece}'s file on the
other side, a knight's move from the black king, towards rank 8 if Black is
on ranks 1-4, or towards rank 1 if Black is on ranks 5-8.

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

**Note:** With our king guarding the rook, Black's king in the corner of an
invalid quarter cage and Black to move, Black has no legal move. The ordinary building and shrinking rules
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

## King-free edge line

**King-free edge line.** One of the four outer lines - rank 1, rank 8, the
a-file or the h-file - with neither king standing on it. Each line includes
its two corner squares.

**Note:** A king elsewhere on the other edge line through a corner does not
affect whether the chosen line is king-free.

## Knight distance (kqk-knight-follow)

**Knight distance.** Our queen is at knight distance from Black's king when
a knight on our queen's square would attack Black's king.

## Depth (krk-half)

**Depth.** The number of ranks in a rank cage or files in a file cage.
A smaller half cage has a smaller depth.

## Support mating square (kqk-knight-follow)

**Support mating square.** The square in the table row of the one-line quarter cage's
queen cage lock square.

**Note:** It is two diagonal steps from the quarter cage corner, and the same
square for both queen cage lock squares of that corner.

## Mating square (kqk-knight-follow)

**Mating square.** The square diagonally next to the quarter cage corner.

## Queen finishing table (kqk-knight-follow)

| Quarter cage corner | Queen cage lock square | Support mating square | Mating square |
| --- | --- | --- | --- |
| a8 | d7 | c6 | b7 |
| a8 | b5 | c6 | b7 |
| h8 | e7 | f6 | g7 |
| h8 | g5 | f6 | g7 |
| a1 | d2 | c3 | b2 |
| a1 | b4 | c3 | b2 |
| h1 | e2 | f3 | g2 |
| h1 | g4 | f3 | g2 |

## King approach square (krk-half)

**King approach square.** For rank play, this square is defined only when
Black's king is on a rank immediately next to the rook's rank. Locate it in
two steps.

1. Find the square on Black's king's file, on the rank immediately next to
   the rook's rank on the opposite side from Black's king.
2. The king approach square is the neighbouring square on that rank towards
   file h if Black's king is on files a-d, or towards file a if Black's king
   is on files e-h.

For file play, this square is defined only when Black's king is on a file
immediately next to the rook's file. Locate it in two steps.

1. Find the square on Black's king's rank, on the file immediately next to
   the rook's file on the opposite side from Black's king.
2. The king approach square is the neighbouring square on that file towards
   rank 8 if Black's king is on ranks 1-4, or towards rank 1 if Black's king
   is on ranks 5-8.

**Note:** The king approach square is a knight's move from Black's king.

## Invalid quarter cage (KQK) (kqk-knight-follow)

**Invalid quarter cage.** A quarter cage in which the queen is a knight's
move from its corner.

**Note:** An invalid quarter cage consists of two times three or three times
two squares. With Black's king in its corner and Black to move, Black has no
legal move. The ordinary building and
shrinking rules therefore require a valid quarter cage.

## One-rank quarter cage (KQK) (kqk-knight-follow)

**One-rank quarter cage.** A valid quarter cage whose squares are contained on exactly two ranks.

## One-file quarter cage (KQK) (kqk-knight-follow)

**One-file quarter cage.** A valid quarter cage whose squares are contained on exactly two files.

## Queen cage lock squares

**Queen cage lock squares.** Each corner has two, listed in the table.

## Queen cage lock square of a one-line quarter cage

**Queen cage lock square of a one-line quarter cage.** For a one-rank quarter cage,
the queen cage lock square of its quarter cage corner on the queen's rank. For a
one-file quarter cage, the queen cage lock square of its quarter cage corner on
the queen's file.

## Target cage (KQK)

**Target cage.** A valid quarter cage with our queen on a queen cage lock square of
its quarter cage corner.
