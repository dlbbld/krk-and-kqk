# Reply to the structural audit of the method books

The audit reviewed commit `718be43c` and runtime source `443117dacc17f82e`. The half-board chapter reorganisation is in `49c55003`. The changes below concern the three HTML books and their checks. The formal playing rules remain the reference for the moves.

## Half-board

- **H2, H4, H5 and S3.** Starting play now leads through the rare corner start, the direct build and the multi-step build. Choosing the playing direction has its own chapter. Choosing uses no move. A starting cage allows White to choose and play on the same turn. A newly built cage calls for the choice after Black replies. The rank and file lessons now correspond diagram for diagram, including a separate rook-wait lesson in each. The contents links directly to both.
- **H3, H6, H8, H9 and H10.** The build lesson explains depth. The king-approach marking is introduced with its construction. The rook-chase example follows the king approach and wait. Added the guarded-rook escape, the approach on the other side of the board, the second mate-trap pattern, a trap wait to the far edge and the corner wait back from an edge. Removed the incorrect claim about the cost of a trap check on the edge. The direction comparison identifies the switch as a departure from the method. The playing instructions specify both edge mates and the diagonal step that gets closer in both coordinates.
- **H1, H7, H11 and S4.** The rank and file lessons link to the complete playing instructions and their respective quick references. Historical king moves are identified in their captions. Links to the optional reply diagrams use their heading. The key distinguishes the selected move, alternatives, fences and closed escapes. The orange cross is explained beside the diagram where it occurs.

## Quarter-board

- **Q1–Q5.** The rare corner start mate is taught before the connection and cage-building examples. The chapter identifies when it is compulsory, and the practice answer names the move that begins it. Three boards illustrate the valid cage, our king inside the rectangle, and the two-by-two rectangle. The shrink-target approach precedes the king wait. The lessons introduce opposition, the lock squares and the target cage where the player needs them.
- **Q6–Q8 and S4.** Added the other orientation of the two-move shrink and the missing file-play king approaches. Both mating captions identify the rook’s destination. The move out of opposition, the forced reply in practice and the count from the corner now say what happens on the board. A dashed outline identifies a candidate rectangle in the two examples of invalid cages. The four overview diagrams have their own heading.

## Knight Follow

- **K1–K6 and K8.** The lessons introduce the finishing squares at their first use, specify the valid cage and its corner during the approach, and explain the queen move blocked by our king. The d1/g7 example distinguishes reaching knight distance from reaching it while keeping h8. The inversion exercise identifies all four reachable knight-distance squares. The restart tip explains why the phase matters and gives the checked cost of restarting once.
- **K7, K9, K10 and S4.** The lessons explain the difference between the checking order and the order of events in the teaching game. The target-cage check follows the queen move. New diagrams illustrate preparation from a corner, the four-square inversion and the king’s route around a file lock. Checkmate during an edge preparation remains an outcome in the written rule. A separate lesson on seeking an incidental mate would give the player a second task during construction. The diagram key and outlines distinguish lesson boards from unmarked practice questions.

## Decisions following the review

- **S1 and S2.** Daniel chose the rule names in the formal playing instructions as the names to use throughout the method books. The playing steps, illustrated examples, game annotations and practice answers now use those names. For example, **Evade rook** identifies the same rule in both half-board orientations. The quarter-board answer A2.3 now names **Rare corner start** when it explains the continuation. The books use local phase and step numbers and pair questions with answers by topic and number. See the [decision on method book names and rule numbers](../../decisions/development/project-decisions.md#method-book-names-and-rule-numbers-2026-12-03).
- **S5 and K10.** Half-board A1.8 describes Black attacking h8, and quarter-board A4.3 describes Black’s king attacking d4. The replacement Knight Follow Q3.1 starts with White Ka2 and Qd5 against Black Kf6. Its answer explains why **Follow** gives Qe4 and ends there, so the next topic’s exercises can introduce inversion.
- **H7.** The two 47-move historical scores use the names in that edition’s instructions. Their annotations distinguish the older rule **Enter an empty edge line** from **Reach the edge** in the current method.
- **Knight Follow F22.** Daniel’s naming decision also applies to files. The [Knight Follow method book game](../../docs/methods/examples/kqk-knight-follow-method-book.pgn) now carries the same name as the book.

## Points for editorial discussion

- **H1, H7 and H11.** Both single-direction references are easy to reach from the playing instructions. Moving them elsewhere, collecting both historical scores in an appendix, or adding page-number references for paper readers are separate layout choices. Internal links work in the HTML and the PDF.
- **S3, S5 and K7.** The order in which the rules must be checked is binding. A teaching example can introduce them in the order they occur in a game if the book tells the player which to check first. A full change of terminology, title spelling or PGN player tags across editions would be an editorial convention.

## Checks

All three book checkers reported zero differences against the saved method graphs. The historical half-board diagrams and scores were checked against their own earlier graph. The half-board regression compares all 38 pairs of rank and file lesson diagrams, including their marked squares, arrows and printed moves. The four new corner and trap continuations were also replayed through checkmate. The quarter-board checker distinguished both causes of an invalid rectangle and rejected a deliberately mislabelled example. The Knight Follow checker verified the knight-distance markings and the effect of a single restart across the saved graph.

The three books were rendered on a 1366 × 768 notebook and as A4 PDFs. The half-board contents and direction links worked in both forms. The opening plan diagrams in the other two books stayed with their headings. Their 38 question and answer pairs linked in both directions.
