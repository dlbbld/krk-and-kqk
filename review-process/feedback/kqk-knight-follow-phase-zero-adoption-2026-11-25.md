# Reply to the Knight Follow phase-zero review

Fixed edition `6a5c90eebcee880b77aa6dcae0b5469557f689d5`. Runtime source identity `c2ae5cb5aed561e8`. Reviewed edition `9b0217ba`.

| Finding | Change and verification |
| --- | --- |
| KF-1 | The lesson and playing guide now give the continuation for each kind of queen move. The lesson follows 1.Qf5 Kh8 with the required corner finish 2.Qg5. |
| KF-2 | The method examples include a ten-move game with edge-file preparation, 2.2, a king wait and the d7/c6/b7 finish. The existing fifteen-move teaching game still illustrates the a-file inversion. The stateful controller and document model replay both games. |
| KF-3 | The inversion lesson now reports 53,252 starts losing the guarantee when the two inversions are omitted. The adoption record retains the experimental patch and its base. Applying the patch to a fresh copy reproduced runtime identity `5f492582106dee6b` and the reported count. |
| KF-4 | The paper identifies the phase-one build reviewed by Gemini and Grok and the changes still awaiting review. The paper PDF was rebuilt with pdfLaTeX and BibTeX. The publication gate also names the revised build and its exit. |
| KF-5 | The Knight Follow exit predicates exclude both four- and six-square blocks. The regression test exercises the four-square mating position and the other queen methods' different definition. All five phase exits pass on the adopted graph. |
| KF-6 | The book-review request pins this fixed edition and its matching instructions, identifies the 31-move longest defence, and gives the reviewer the current knight-distance lesson and teaching game. |
| KF-7 | The README dates the earlier opening and shrink. The method explanation identifies both 0.1 and 4.2 as moves to the diagonal mating square. |
| KF-8 | The teaching-game checker now derives the number of follows from the verified moves. It reports four for the fifteen-move game. |
| KF-9 | The high-level packet removes the phase-zero count, checks for it even in the longest defence, and includes the diagrams linked by the companion. The packet built from the fixed edition contains all 21 referenced images and neither obsolete shrink diagram. The regression tests cover a reintroduced count and an unreferenced image. |

The separate three-method printing PDF still requires the Aptos rebuild recorded in the task list. Its download link now identifies the older edition and directs readers to the updated paper's appendices for printing.

The rerun of the document model agreed in 288,744 pairs, with zero gaps or mismatches. All 58 illustrated games and 525 White choices replayed. The 37 focused Rust tests, 26 focused Python tests, six-method surface check and document gates passed. The formal playing excerpt retains its previous digest. The isolated instruction-first review remains open.
