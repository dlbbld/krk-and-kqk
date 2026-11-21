# KRK half-board book follow-up, 2026-11-21

Rechecked Claude Code’s HTML at `ad4884ae1525d0362f000aea907c8edf35077812`. The adopted half-board runtime identity is `f22ca3c8c77ccf8d`. The earlier method used for the 47-move comparison is `584796f78a4b951f`. This is an editorial follow-up to the [evening review](../review/krk-half-board-method-book-evening-revision-review.md).

Claude had applied G1–G8 in `90f532d9` and G9–G10 in `ad4884ae`. The recheck found several places where a reader following the book alone still had to supply a connection.

| Finding | Follow-up |
| --- | --- |
| G1 | Confirmed the distinction between the two rows. In the position with Kc4 and Rh5 against Ka6, Rh6+ gives a 10-move bound. After Kb4, Black can leave 13 more White moves against the current method, for a total of 14. |
| G2, G4, G5, G6, G9 | Checked the unsafe-square crosses, first-page key, two direction choices, rook-capture example and phone layout. Updated the editorial notes to describe the cross on the destination. All 27 approach rings match the knight’s-move target for their positions. |
| G3 | The corner comparison now illustrates the familiar far-edge wait. After Rb8+ Kh7, the far edge is the a-file. Ra8 forces Kh6 and then Rh8 is mate. The review’s Rc8 also works. The adopted finish remains Kg6 Kg8 Rb8#. Both lines were replayed, including the uniqueness of every Black reply. |
| G7 | The quick guide gives the first-applicable-action instruction before the list. Its mate-trap entry spells out the check, waiting move and mating line separately for each direction. The rank and file lessons use the same moves as before. |
| G8 | Page 2 now agrees with page 17. In all 56 special corner starts every escape is initially covered. It is White’s turn, and White opens one square. The four Black-choice captions in the two teaching games now put the main reply in bold in the notation line and explicitly label the variation. |
| G10 | The file-play exercise now has its own unmarked board and a separately expandable answer. Of Black’s five first moves, only 4…Ke2 can stretch the game to 18 more White moves. It attacks d1 and the unique method reply is 5.Rd8. |

The review’s guide walk again reported zero discrepancies from the 175,168 starts. Its board and score checker, using both method graphs, also reported zero discrepancies. It checked 62 White-arrow boards, 24 Black-reply claims, the four main game scores and the exercise results. The repository’s book tests checked the PGNs and their transposed variations. Windows Chrome rendered all 104 diagrams at viewport widths of 320, 390 and 1060 pixels with the scores and the exercise answer expanded. The content fit horizontally and cleared every footer.

The release-stage work identified by the reviewer is still to lay out the expanded scores and check the A4 pages when preparing the next PDF. This follow-up covers the HTML edition.
