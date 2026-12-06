# Project direction

The article covers KRK half-board, KRK quarter-board and KQK Knight Follow.
The [playing instructions](docs/README.md) define the methods. The programs,
proofs and publications are checked against those instructions.

## Primary editorial objective

Write for the reader who wants to understand, play or verify the three
published procedures. Present each procedure as a complete choice of rules.
Explain what a rule achieves on the board, where its guarantee applies and
what evidence supports it. Other choices of rules are possible.

Give a brief account of the extent of verification, including repeated review
rounds. Keep the project's development history in the decision log and review
records. Omit round-by-round narratives, superseded discrepancies, abandoned
variants and release chronology from the paper and method books. When
editing or reviewing a passage, ask what the reader learns about the
published procedure. If the passage only explains how the project arrived
at it, remove it. Preserve findings that qualify a current claim, relevant
chess literature, and the source identity needed to reproduce a result.
See the [editorial decision](decisions/development/project-decisions.md#reader-facing-methods-2026-12-05).

## Standing decisions

- Present the methods in the order **KRK half-board, KRK quarter-board, KQK Knight Follow**, including in Related work, tables, figures and appendices. The bibliography follows the selected citation style. [Method order](decisions/development/project-decisions.md#order-of-the-methods-in-the-paper-2026-12-06)
- Start the reader documentation at [docs/README.md](docs/README.md). Link the instructions, HTML and PDF method books, and replayable examples together there. Keep the [book maintenance guide, requirements and review notes](decisions/development/method-books/README.md) with the development records.
- After the release tag exists on GitHub, Codex and Claude Code each check the tagged commit and the completed draft release before its immutable publication. Follow the [release checklist](RELEASING.md#publish).
- Call the player-facing documents **method books** throughout the project. Keep them in [docs/methods/book](docs/methods/book/README.md). All three books follow the same [requirements for exact alignment](decisions/development/method-books/method-book-requirements.md#exact-alignment-with-the-method-instructions). Give the formal definitions together before the first illustrated phase, open each illustrated phase with its complete formal text including notes, and collect the exact procedure in the playing reference. The book may paraphrase the conventions for reading the instructions. Copy phase titles verbatim, organize practice by those phases, and give the exact number and name of each rule or step in lesson headings, practice answers and PGN move comments. See the [decision for all three books](decisions/development/project-decisions.md#exact-alignment-for-all-three-method-books-2026-12-04).
- Edit the standalone HTML method books and review them on a normal notebook screen. The other target is the PDF print layout. Both formats use the same internal table of contents and absolute release-tag links to external project documents. Generate method book PDFs only when preparing a release. See the [display decision](decisions/development/project-decisions.md#method-book-display-and-print-2026-12-03) and the [print-edition decision](decisions/development/project-decisions.md#companion-pdfs-at-release-only-2026-12-02).
- Caption White’s method moves with the linked number and exact name of the rule or manoeuvre step. In a phase lesson, link to the quoted instruction where the move is explained. In a complete game, link to the same instruction in the playing reference. Give descriptive captions to boards showing Black’s reply or the resulting position. See the [caption requirements](decisions/development/method-books/method-book-requirements.md#boards-games-and-exercises).
- In each method book, put **How this is organized** before the first illustrated phase. This book-only introduction explains how to follow the phases. After the contents, **How to read the explanations** introduces the diagram and annotation conventions. **Tip · If you spot a mate** follows the icon key. End the illustrated phase introduction with **Tip · If you miss a step**. Follow **Definitions** with **How it works · How do we know the method gives mate?** and introduce (*) immediately before the first illustrated phase heading. The playing reference opens directly with the first formal phase and gives the complete procedure in order. See the [decision on tips and the playing reference](decisions/development/project-decisions.md#tips-and-the-verification-box-in-the-method-books-2026-12-04). Organize the lessons under the formal phase numbers and titles. See the [phase naming decision](decisions/development/project-decisions.md#phase-names-in-the-method-books-2026-12-04).
- Write rules a player can follow on the board. Define the squares, rule order, allowed choices and continuations. In each method book, [keep the playing instructions self-contained and give every rule its continuation](decisions/development/project-decisions.md#rule-continuations-in-the-method-books-2026-12-03). Use the lessons to explain and illustrate those instructions.
- In each method document, use explanations for rule interpretation. Keep diagrams, practice and the argument for why the method works in its method book. See the [decision on explanations and method books](decisions/development/project-decisions.md#method-explanations-and-method-books-2026-11-30). Each method document also prints an example for every rule, whole manoeuvres, one game with most rules and the longest defence, with games of its own, separate from the method book; see the [decision of 2 December](decisions/development/project-decisions.md#names-and-half-board-explanations-2026-12-02).
- Check every permitted White choice and every legal Black reply from the declared starting domain. Preserve the exact source, checker and input identities for reproducible results.
- The author decides which changes to adopt. Follow the [project instructions](AGENTS.md) for proposed corrections, review delivery and the meaning of publishing to a development branch.
- The independent AI review checks the playing instructions: the reviewer derives a selector from the instructions alone, and the coordinator measures and compares it with the project's shared programs. The default review ends after the code comparison. Prepare a fourth stage on the explanations and method book only when Daniel explicitly requests it. See the [default scope decision](decisions/development/project-decisions.md#default-scope-of-independent-reviews-2026-12-02). Claude Code and Codex audit each other's review programs. See the [decision of 2026-12-01](decisions/development/project-decisions.md#one-independent-ai-review-with-a-shared-checker-2026-12-01).
- The [publication gate](publication-readiness.md) defines the independent-review and technical evidence required for the exact candidate. The [release procedure](RELEASING.md) distinguishes development releases from scientific publication. The [publication plan](docs/authorship-and-publication.md) records the author and archival requirements.
- In KQK Knight Follow, either permitted Follow move remains available. Requiring the player to look for a second destination adds work. From the same position either move can be the longer one, so the method book gives no preference between them.
- Keep the technical examples with the playing instructions and the illustrated lessons in the HTML method book. The technical examples give a rule-rich game, a rare corner start, a longest defence and a reference by rule. Keep the supplementary annotated PGNs indexed by method. See the [decision on examples](decisions/development/project-decisions.md#method-instructions-books-and-annotated-games-2026-12-03).
- In the half-board book, teach the direction choice after cage construction, then illustrate [rank play and file play in full](decisions/development/project-decisions.md#rank-and-file-play-in-the-half-board-book-2026-12-03).
- End each method book with an optional explanation of why the method works. Give the verified fifty-move bound separately from the chess argument. The rook books show the longest defence as the last game. Knight Follow links its annotated PGN beside the maximum. See the [book requirements](decisions/development/method-books/method-book-requirements.md).
- Experimental alternatives have separate scopes and results. The three queen methods frozen on 2026-11-15 were removed on 2026-11-30. Their last complete version is [release 0.8.0](https://github.com/dlbbld/krk-and-kqk/tree/0.8.0).

## Detailed decisions

The [full decision log](decisions/development/project-decisions.md) preserves the standing instructions and their dated amendments, including the method-specific presentation, book editions, review isolation, Gemini supervision and evidence policies. Consult the applicable entries before work in those areas. Later adopted decisions govern where a historical entry has been superseded. Record new standing decisions here and retain their detailed rationale with the [research records](decisions/README.md).
