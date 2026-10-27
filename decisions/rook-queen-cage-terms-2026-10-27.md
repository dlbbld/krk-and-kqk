# Rook and queen half cage terms

Development change, 2026-10-27, on `further-ai-review`, requested by Daniel
for consistency with the rook and queen quarter cages.

## Change

The shared "rank cage", "file cage" and "half cage" are replaced by
piece-specific terms:

- KRK half-board: **rook rank cage**, **rook file cage**, **rook half cage**.
- KQK half-board: **queen rank cage**, **queen file cage**, **queen half
  cage**. The queen rank cage and queen file cage exclude Black's king in a
  corner with the queen at knight distance from Black.

"Depth" refers to the piece's rank and file cages; "Tightening a half cage"
becomes **Tightening**, "Reducing the depth of a rook (queen) half cage".
At Daniel's request, the queen rank cage, queen file cage and queen quarter
cage (also used by the knight approach and KQK quarter-board) carry a note:
"This exclusion avoids stalemate, an immediate draw." With the queen at
knight distance from Black's king in a corner, Black has no legal move.

Because the exclusion now lies in the definitions, KQK half-board loses two
clauses:

- Phase one's entry keeps only Black next to the corner: "there is no queen
  half cage, or the queen is a knight's move from a corner and Black's king is
  at king distance one from it."
- B1's exclusion keeps only Black next to the corner; FR1/FF1 lose "without
  moving to knight distance from Black when Black is in a corner".

Rule titles: B1 "Rook/Queen half cage now", FR1/FF1 "Tighten the rook/queen
half cage", FR2/FF2 "Tightening square attacked". The KRK example games and
their generator use the new terms.

## Controllers

`kqk::half::cage` excludes Black in a corner with the queen at knight
distance. Phase two can still reach such a position after Black's reply
(for example rank play, Ka1/Qb6 against Ka8). There is then no queen rank or
file cage to tighten, so FR1/FR2 do not apply; FR3–FR6 are checked as
written. FR5 now applies the king approach square's definition (Black on the
rank next to the queen's rank), so FR6 waits with Qh6, the move FR2 played
before. `krk::half` changes only labels.

## Effect

KQK half-board: all 144,508 starts mate, 202,356 states, mean
19.298059623, longest line 47, as before. Every position, move and reply is
identical; 768 moves (384 rank, 384 file) are now labelled FR6/FF6 instead of
FR2/FF2. KRK half-board: unchanged (241,840 states, mean 21.982188528,
longest 47).

These are implementation checks, not independent reviews or human practice.
