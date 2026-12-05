# Teaching references of the paper, checked against the sources

Reviewed commit `27de4bb4936d305d984796c1f2303f01883e6d11`. Chess runtime source identity `443117dacc17f82e`, read from the three release programs.

**Result: every statement the paper makes about a teaching source is supported by that source.** All five locators lead to the described material, the two Wikibooks links open the cited revisions, and the bibliography entries agree with the sources. Three small points follow; none is an error of fact.

## Findings

- **T1 [P3] Two places list the methods out of the title's order.** The sentence after the Wikibooks rook lesson names “KRK quarter-board, which shrinks a rectangle, and KRK half-board, which uses the line between the kings” ([source, lines 151–153](../../paper/paper.tex#L151)). It follows the order “rectangle and opposition” of the sentence before it. The paragraph as a whole also treats the queen mate, and with it KQK Knight Follow, before the two rook methods; that follows de la Villa, whose Ending 5 is the queen and Ending 6 the rook. Daniel's rule is half-board, quarter-board, Knight Follow. Turning the one sentence round costs nothing: “… in KRK half-board, which uses the line between the kings, and KRK quarter-board, which shrinks a rectangle.” Whether the two paragraphs should change places is a matter of taste. Nothing was changed.
- **T2 [P3] The earlier record of the book check describes references the paper no longer has.** `paper-book-references-2026-12-05.md` in this folder verifies Berger and Seirawan, which the paper no longer cites, and its links to manuscript lines 135 to 149 now point at other sentences. This file replaces it for the current text. It is Codex's file; I left it.
- **T3 [P3] One limit of the de la Villa check.** The wording of Endings 5 and 6 was read in the chapter-one copy among Daniel's books, a 15-page text conversion made on 29 November 2026, not in printed pages. The publisher's sample confirms the title page and the contents list but does not contain chapter 1. The paper cites by chapter and ending, not by page, so nothing depends on page numbers.

## Statement by statement

| Paper | Source | Verdict |
| --- | --- | --- |
| Introduction: de la Villa teaches both mates through worked positions, showing how to restrict the defending king and when to bring up the attacking king (ch. 1, Endings 5 and 6). | Both endings are worked positions with move-by-move comment. Summary of Ending 5: first only the queen moves, and once the lone king is on the edge only the king moves. Summary of Ending 6: confine to the smallest cell, drive to the edge, place your own king inside the cell. | Supported |
| Queen: keep the queen a knight's move from the lone king until she can confine it to an edge; then bring up the king; a variation shows stalemate from pursuing the king into a corner (Ending 5). | “always within a knight's jump”; summary points 3 to 5, including “We never drive him into the corner”; the variation 6.Qe7 Kb8 7.Qd7 Ka8 8.Qc7 is stalemate. | Supported |
| Wikibooks queen example: knight distance until 7.Qg4 confines Black to the h-file; the king comes up and the queen stays on g4 until mate; after 9…Kh8, 10.Qg6 would be stalemate. | Revision 2060348: Ka1, Qb1 against Kd6; 1.Qb5 Ke6 2.Qc5 Kf6 3.Qd5 Kg6 4.Qe5 Kf7 5.Qd6 Kg7 6.Qe6 Kh7 7.Qg4 Kh6 8.Kb2 Kh7 9.Kc3 Kh8 10.Kd4 Kh7 11.Ke5 Kh8 12.Kf6 Kh7 13.Qg7#. The page says the queen “always stays a knight's move away” and gives “10.Qg6?? stalemate”. | Supported. Replayed on a board: moves 1 to 6 each end at knight distance, after 7.Qg4 Black has only h6 and h8, the queen does not move again before 13.Qg7#, and 10.Qg6 is stalemate. “Confines Black to the h-file” is the paper's own, correct description; the page says the king “is stuck”. |
| Rook: de la Villa recommends king and rook together to reduce the defender's space, then revisits a position from that example for the traditional method of opposition before each rook check (Ending 6). | He recommends the “shrinking cell”, where “the task of shrinking the cell falls not only on the rook but also on the king”. The section “the traditional method” starts from Position 6.3, “the same as the last one in the previous section before the move 2.Re2”, and works by “successively placing the kings in opposition … and then checking with the rook”. | Supported |
| Müller and Lamprecht distinguish rectangle and opposition methods (pp. 16–17). | Printed pp. 16–17: “two completely different winning techniques”, the first by opposition; in the second the rook “confines the defending king to rectangles”. | Supported |
| Wikibooks rook lesson: both ideas from the same starting position, Kb1 and Ra1 against Ke4. | Revision 2469474: the box line 1.Kc2 Ke5 2.Kd3 Kd5 3.Ra4 … 16.Rh6#; then “The alternative method is based on the opposition of the kings”, “From the same starting position as before”, 1.Kc2 Ke5 2.Kd3 Kd5 3.Ra5+ … 19.Rh8#. | Supported. The opposition line replays legally from Kb1, Ra1 against Ke4 and ends in mate. |
| Silman uses the rectangle even when a faster mate exists, for its ease of learning (pp. 10–11, 17). | Printed p. 10: the Box “isn't always the fastest way to mate, merely the easiest to learn”; p. 17 says the same for the rook. | Supported |
| Section 4: Capablanca's second rook example ends 9.Ra4+ Kb1, a waiting move on the a-file, 10…Kc1, 11.Ra1# (ch. I, Example 2). | Project Gutenberg text of the book: “9 R - R 4 ch, K - Kt 8; 10 R - any square on the Rook's file, forcing the Black King in front of the White, K - B 8; 11 R - R 1 mate.” | Supported. Replayed from Ke1, Ra1 against Ke5: the position before move 10 is Kc3, Ra4 against Kb1; a rook move to a3, a5, a6, a7 or a8 forces 10…Kc1 and 11.Ra1 mates. |

## Bibliography

| Entry | Checked against | Verdict |
| --- | --- | --- |
| de la Villa, *100 Basic Endgames You Must Know: A Starter's Guide to Chess Endings*, New In Chess, 2026 | Title page and contents of the publisher's sample: author, title, subtitle, “New In Chess 2026”; chapter 1 “Mating the lone king”, “Ending 5 Mate with a queen – the shrinking prison cell”, “Ending 6 Mate with a rook”. | Agrees |
| Wikibooks, King and Queen vs. King, revision 2060348, 26 February 2011 | The revision page: last edited 26 February 2011 at 21:35. | Agrees |
| Wikibooks, King and Rook vs. King, revision 2469474, 28 December 2012 | The revision page: 28 December 2012 at 12:57. | Agrees |
| Müller and Lamprecht 2001; Silman 2007; Capablanca 1921 | Unchanged entries. Pages checked in Daniel's copies (Müller and Lamprecht: printed p. 16 is PDF page 18; Silman: printed page n is PDF page n + 14). | Agree |

No entry for Berger or Seirawan remains, and no citation points to a missing entry.

## Build

Both builds of the commit succeed with 29 pages and no warning, undefined citation or overfull box: Tectonic, and pdfLaTeX with BibTeX. BibTeX reports no warning. The reference list prints [5] de la Villa, [13] Müller and Lamprecht, [15] Silman, [18] and [19] Wikibooks with revision number and date; both Wikibooks links are present in both PDFs. Table 1 stays on page 8, Table 2 on page 9 and Figure 4 on page 11. The tracked `paper/paper.pdf` has the same text as the fresh Tectonic build.

## Not checked

- The printed pages of de la Villa's chapter 1 (see T3).
- The first printing of Capablanca; the moves were read in the Project Gutenberg text.
- The other bibliography entries, which this change did not touch.
