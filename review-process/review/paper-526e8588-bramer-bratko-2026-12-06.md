# Check of the two purchased references, 6 December 2026

Reviewed commit `526e8588eb8a478b6d0f09e25b1958840c7c0d7c` on `codex/post-0.8.0`.
Chess runtime source identity `443117dacc17f82e` (unchanged; this check concerns
only the paper's references). Paper files as in that commit: `paper/paper.tex`,
`paper/references.bib`, `paper/paper.pdf`.

Reviewer: Claude Code in the Claude desktop app 7.37095.0, Claude Opus 5.5
(`claude-opus-5-5`) at the session's effort. Two agents, one per article, and a
verifier who rechecked every finding against the originals. The coordinator
then rechecked the decisive passages in both originals.

**Status.** Claude Code co-developed the paper. This is a diagnostic cross-check,
not an independent AI review.

**Sources.** Daniel bought both works. They were read only in place, on his
computer, and are neither copied nor quoted beyond a few words here.

- [3] Bramer 1982, chapter in *Advances in Computer Chess 3* (whole volume).
- [6] Bratko 1978, *Information Processing Letters* 7(5) (scan; garbled pages read as images).

## Verdict

**Both bibliography entries are correct as printed; two citing sentences need a
small wording correction.** Both bibliography entries, [3] Bramer 1982 and [6] Bratko 1978, match their originals in every element, and both DOIs resolve to the right records. No bibliographic correction is needed. Two citing sentences need small wording corrections. 'Winning algorithms' says less than Bramer 1982 establishes: his win-tree check showed that the rook and queen algorithms win from every winnable position. 'Advice rules' misnames the parts of Bratko's table, which has a single rule with five pieces of advice. Neither original weakens the paper's statements about its own contribution, which are limited to the Janicic-Maric-Malikovic formalisation and make no priority claim.

With these two checks, every one of the paper's 24 references has been compared
with its original or, for the record-only items noted in the pre-release review,
with the publisher's record.

## Corrections

### C1 'Winning algorithms' says less than Bramer's check established

- **Where:** paper PDF page 3; `paper.tex lines 193-194`
- **Origin:** Agent A (bramer1982), finding 1. **Verification:** confirmed-with-correction.
- **Evidence:** Bramer calls all three algorithms correct (abstract, p. 93): they win whenever a win is possible against any defence, though not necessarily in the fewest moves (pp. 93-94). He refined them with the backward win-tree check (p. 96; refinement pp. 97-98) until they were fully correct within his one-ply model (pp. 99-100). The final KRK algorithm plays correctly in all positions, with a longest win of 60 ply (p. 102), against 32 ply for optimal play (p. 108). The KQK algorithm is derived from it; its longest win is 36 ply against 20 (Appendix III, p. 111). The chapter's central point is that winning test games proves nothing: the original KRK algorithm had won a substantial series of test games, yet it failed to win from 12,374 of 27,352 White-to-move positions (p. 100). 'Winning algorithms' is therefore true but says less than the source supports. The reader cannot tell that a KQK rule set had already been checked over all positions in 1982. That matters for the fourth respect (lines 237-238) and the KQK paragraph (lines 242-248), although both remain true as worded. Bramer 1979 [4] treats KRK only (p. 92), so [3] is the right source for the queen algorithm.
- **Smallest fix:** Replace "He reported winning algorithms for both rook and queen against a lone king~\cite{bramer1982}." with "He reported algorithms for both rook and queen against a lone king and used this check to show that they win from every winnable position~\cite{bramer1982}."
- **Verifier's note:** Every page and line cited in Agent A's evidence checks out against the original and the paper: pp. 93-94, 96, 99-100, 100, 102, 108, 111; paper.tex lines 193-194, which appear on paper PDF p. 3. The correction concerns the wording only. In Agent A's first wording ('... against a lone king that this check showed to win ...'), the relative clause can be read as attaching to 'king'; the replacement above avoids this. Agent A's alternative is equally accurate: 'Using this check, he refined algorithms for both rook and queen against a lone king until they won from every winnable position'. The group is right: the sentence understates the work but does not misstate it.

### C2 'Advice rules' misnames the parts of Bratko's strategy

- **Where:** paper PDF page 3; `paper.tex lines 198-199`
- **Origin:** Agent B (bratko1978), finding 1. **Verification:** confirmed.
- **Evidence:** In AL1, an advice table consists of rules, which are classes of positions matched by pattern, and each rule carries a list of pieces of advice (p. 223). Bratko's KRK table has a single rule, applicable to all KRK positions, with five pieces of advice tried in order: MATE, SQUEEZE, APPROACH, KEEPROOM, DIVIDE (p. 223; Fig. 1, p. 224). His conclusion repeats that the table has one rule only (p. 227). 'Built from advice rules' therefore implies several rules where the original has one. LMCS calls the strategy advice-based (p. 34:4) and never uses the phrase 'advice rules'. The rest of the sentence holds: it is a KRK strategy, proved correct by hand (theorem p. 226; lemmas p. 225; proofs in Appendix B, pp. 227-229), and LMCS p. 34:33 also calls that proof informal and pen-and-paper.
- **Smallest fix:** Replace "built from advice rules" (lines 198-199) with "built from five pieces of advice", giving: "Bratko gave a KRK strategy built from five pieces of advice, with a pen-and-paper correctness proof~\cite{bratko1978}."
- **Verifier's note:** Rechecked on rendered images of p. 223 (structure of advice tables; one rule with five pieces of advice), p. 224 (Fig. 1: the five pieces of advice in order) and p. 227 (conclusion: one rule). The LMCS pages 34:4 and 34:33 are confirmed in the helper PDF. The paper's wording is confirmed on PDF p. 3. The group is right: a component of the work is misnamed, but the result is stated correctly.

## What each original establishes

### [3] Bramer 1982

I read the volume's front matter (PDF pp. 5-8) and the whole chapter, printed pp. 93-112 (PDF pp. 101-120), in place from its clean text layer.

Bibliography: every element matches the original.
- Author M. A. Bramer.
- Title with the hyphen in Machine-Aided, as on the chapter title page (p. 93) and the running heads. Only the contents page (p. vii) omits the hyphen.
- Editor M. R. B. Clarke, Advances in Computer Chess 3, Pergamon Press, copyright and first edition 1982, ISBN 0-08-026898-6.
- Pages 93-112; the next chapter starts on p. 113.
- Crossref gives the DOI for this chapter, pp. 93-112, 1982, with the ISBN-13 form 9780080268989.
- Entry [3] on paper PDF p. 13 and references.bib lines 64-74 are correct as printed.

What the chapter establishes:
- A correct strategy wins whenever a win is possible against any defence, though not necessarily in the fewest moves (pp. 93-94).
- Correctness is tested with a win tree built backwards from mate. For White it keeps only the move the program would select; for each Black-to-move position it counts down every legal reply (p. 96).
- Algorithms are refined from the resulting error sets (pp. 97-98).
- The program searches one ply and ranks positions by ordered classes; remaining ties are resolved arbitrarily (p. 99).
- Fully correct algorithms for KPK, KRK and KQK are printed as formal predicates (pp. 99-100, 105-112). The KRK algorithm plays correctly in all positions, with a longest win of 60 ply against 32 for optimal play (pp. 102, 108). The KQK algorithm is derived from it; its longest win is 36 ply against 20 (p. 111).

Whether the paper's sentences hold:
- The sentence on the check (cited to [4]) agrees with p. 96.
- [3] is the right source for the queen algorithm; Bramer 1979 covers KRK only.
- 'He reported winning algorithms for both rook and queen' is true but says less than the source. It leaves out that the check showed both algorithms to win from every winnable position, which is the chapter's main result (C1).
- The four respects stay true because they are stated against the Janicic-Maric-Malikovic formalisation. Bramer's rules are formal predicates for a one-ply program, his KQK classes test for checkmate and stalemate (p. 111), and his check follows one selected move. For the same reason the closing sentence of the KQK paragraph also stays true.
- His principle of sufficiency (pp. 94-95, 104) anticipates the paper's design objective. The paper claims no novelty for that objective, so no change is required.

### [6] Bratko 1978

I read all eight pages in place (printed pp. 223-230). Pp. 223, 224, 226 and 227 I viewed as 90 dpi images; the others I read from the OCR text layer. The images are deleted.

Bibliography: every element matches the original.
- Author Ivan Bratko, J. Stefan Institute and Faculty of Electrical Engineering, University of Ljubljana.
- Title with AL1 written with the digit one; the body expands it as Advice Language 1.
- Information Processing Letters, volume 7, number 5, August 1978, pp. 223-230.
- Crossref confirms DOI 10.1016/0020-0190(78)90004-2.
- Entry [6] on paper PDF p. 13 and references.bib lines 76-86 are correct as printed.

What the article establishes:
- In AL1, an advice table consists of pattern-matched rules. Each rule carries a list of pieces of advice, which a problem solver tries in order while searching for a forcing tree (p. 223).
- The KRK mating procedure is a single rule with five pieces of advice: MATE, SQUEEZE, APPROACH, KEEPROOM, DIVIDE.
- It is stated first in prose, on condition that no stalemate is created and the rook is not left exposed (pp. 223-224).
- It is then stated formally in Fig. 1 (p. 224). There, NOT STALEMATE is a holding goal in every row, and the search depths are 3, 1, 1, 1 and 5 ply.
- The theorem (p. 226): from any legal KRK position with the stronger side to move, the table always mates. It is proved by hand through five lemmas (p. 225; proofs in Appendix B, pp. 227-229, Lemma 1 only sketched).
- Appendix A (p. 227): the table is not optimal, and a rough upper bound is 39 moves, within the 50-move rule. Bramer 1982 (p. 95) likewise lists it as the only other known correct algorithm, for KRK.

Whether the paper's sentences hold:
- The introduction's sentences (paper.tex lines 86-93) hold. The variant was proved most completely by [14, 15]. Bratko's own article pairs a short prose statement with a proof about the formal table.
- In the related-work sentence (lines 198-199), 'KRK strategy' and 'pen-and-paper correctness proof' hold; LMCS p. 34:33 uses the same description of the proof. 'Built from advice rules', however, misnames the parts of a one-rule table of five pieces of advice (C2).
- Bratko's pieces of advice depend on bounded forcing-tree search, including a mate-in-two search, and on a stalemate holding goal. Nothing in the original weakens the paper's statements about its own contribution.

## Dropped suggestions

- **The KQK paragraph names Zuidema and Hurd but not Bramer's checked queen algorithm** (Agent A (bramer1982), optional finding 2): The KQK paragraph (lines 242-248) does not claim to list all earlier KQK work, and no sentence in it is untrue. Its closing sentence about a written policy and its slowest permitted choice stays true against Bramer: his formal rule set resolves remaining ties arbitrarily (p. 99), and his check follows the one move the program selects (p. 96). Once C1 is adopted, the reader already learns, two paragraphs earlier, that the check showed Bramer's queen algorithm to win from every winnable position. Agent A concedes the addition would only make the paragraph complete on its own. It therefore makes no sentence true, fair or complete.
- **Bramer's case for correct rather than optimal rule sets for players is not mentioned** (Agent A (bramer1982), optional finding 3): Bramer's principle of sufficiency (pp. 94-95, 104) and his view of rule sets as a memorised replacement for the textbook (pp. 104-105) do resemble the paper's design objective. However, the paper states that objective (lines 101-109) without claiming it is new, and it credits Silman only for a specific teaching reason to use the rectangle. No sentence is untrue or unfair without the addition, as Agent A itself concedes, so under the task rules it is merely interesting.

## Coordinator's spot check

Rechecked in the originals after the verifier: Bramer p. 100 (12,374 White-to-move
positions from which the earlier KRK algorithm failed to win), p. 102 (the final
algorithm plays correctly in all positions, longest 60 ply), p. 111 (the KQK
algorithm's longest win of 36 ply against 20 for optimal play); Bratko p. 223 (an
advice table of only one rule, applicable to all KRK positions, with five pieces
of advice) and p. 227 (the table proved consisted of one rule only). All agree
with the findings.

## Not read

- Bramer 1982: series pages (PDF pp. 1-4), the other chapters and the index of the volume. Parts of the class definitions in Appendices II-III (pp. 109-112) have a damaged text layer and were not rendered; none bears on the findings.
- Bramer and Clarke (1979), Int. J. Man-Machine Studies 11(5), cited by Bramer for the original 14-class KRK algorithm: not available, and not needed.
- Bratko 1978: pp. 225, 228, 229 and 230 (lemma statements, proofs of Lemmas 2-5, reference list) were read only through the OCR text layer, not as images. Fig. 1 was read at 90 dpi; its NOT STALEMATE column, search depths and move constraints are clearly legible.
- Bramer's 1977 thesis [5] was not opened; this check did not need it.
- LMCS 2019 was checked only at pp. 34:4, 34:7 and 34:33 by keyword search, not read in full.

## Bibliographic facts as found

**Bramer 1982 (agent A):**

- Author and affiliation: M. A. Bramer, Mathematics Faculty, The Open University, Milton Keynes, UK (chapter title page, p. 93).
- Title: 'Machine-Aided Refinement of Correct Strategies for the Endgame in Chess', printed in capitals with the hyphen on the chapter title page (p. 93). The odd-page running heads from p. 95 also have 'Machine-Aided'; the head on p. 97 misprints 'Engdame'. The contents page (p. vii, PDF p. 7) prints 'Machine Aided' without the hyphen.
- Book: Advances in Computer Chess 3, edited by M. R. B. Clarke, in the Pergamon Chess Series (title page, PDF p. 5; series pages, PDF pp. 2 and 4).
- Publisher and place: Pergamon Press. Oxford is the first of six places on the title page (Oxford, New York, Toronto, Sydney, Paris, Frankfurt; PDF p. 5). The imprint reads Copyright 1982 Pergamon Press Ltd., first edition 1982, ISBN 0-08-026898-6 (PDF p. 6).
- Pages 93-112: the chapter opens on p. 93 and Appendix III ends on p. 112; the next chapter (Nitsche) begins on p. 113 according to the contents (p. vii).
- DOI: not printed in the 1982 volume. 10.1016/B978-0-08-026898-9.50011-5 resolves at doi.org to Elsevier PII B9780080268989500115. Crossref lists this title, M.A. Bramer, pp. 93-112, 1982 and ISBN 9780080268989, which is the ISBN-13 form of the printed 0-08-026898-6.

**Bratko 1978 (agent B):**

- Author: Ivan Bratko (printed in capitals), J. Stefan Institute and Faculty of Electrical Engineering, University of Ljubljana, Yugoslavia (p. 223).
- Title as printed, in capitals: Proving correctness of strategies in the AL1 assertional language. AL1 has the digit one; the body expands it as Advice Language 1 (p. 223).
- Journal: Information Processing Letters (running head, pp. 223-230).
- Volume 7, number 5, August 1978 (running heads, pp. 223-230).
- Pages 223-230: the first folio is 223 (PDF p. 1) and the last is 230 (PDF p. 8, which holds references [2]-[7]).
- Received 12 January 1978; revised version received 21 February 1978 (p. 223). Keywords: combinatorial programming, program correctness, computer chess (p. 223).
