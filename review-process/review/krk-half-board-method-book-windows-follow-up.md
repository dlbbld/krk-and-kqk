# KRK half-board book · Windows edition follow-up

Reviewed editions: Claude Code’s HTML at `7b5a4314` and the matching HTML and
PDF at `f754b180`. Current controller runtime source identity:
`f22ca3c8c77ccf8d`. The archived comparison controller identified itself as
`584796f78a4b951f`. Both controllers ran under Ubuntu/WSL.

The revision supplies optional explanations of the opposition check, cage,
approach square, mate trap and quiet rook move. The six original practice
positions remain on pages 18–19. The additional test and its worked answers
appear on pages 25–26. The controller returned 25 White moves from the
play-it-out position with White Kc3 and Rb3 against Ke2.

For the earlier high-level findings, page 6 explains why White seeks the
knight’s-move square and when to wait. Page 17 gives a restart instruction
and preserves the fifty-move-clock qualification. Exercise B tests rule
priority. The move-five variations in the two games now show the ordinary
opposition check before mate. The corresponding PGN branches rejoin the
main games. The book also explains its rule tags and the stalemate on page 15.

Pages 7 and 20 use move 32 of the historical game to compare the earlier
king approach with the immediate check. The archived controller reproduced
the 47-move main line. From the same start the current controller gave a
37-move longest line. Both printed scores replayed to checkmate. Legal-move
checks confirmed two retreat files from a6 and three from b5, as illustrated.

The earlier review’s 40 White decisions, 12 reply claims and both main games
still passed. Two repository tests now read the HTML boards and the paired
PGNs, checking diagram moves, escape arrows, check markers, and rank/file
transposition through the variations.

The Windows PDF contains 26 pages and 92 boards. The rendered pages were
inspected, including the approach lesson, trap, historical comparison and
final test. A page-by-page text check found the HTML words in the PDF on
their intended pages. The smallest gap between body text and footer text was
9.8 points. The historical score and the annotated current score were
extracted from page 20 for the replay.
