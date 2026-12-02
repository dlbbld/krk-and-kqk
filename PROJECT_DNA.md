# Project direction

The article covers KRK half-board, KRK quarter-board and KQK Knight Follow.
The [playing instructions](README.md) define the methods. The programs,
proofs and publications are checked against those instructions.

## Standing decisions

- Edit the standalone HTML method books and review them on a normal notebook screen. The other target is the PDF print layout. Both formats use the same internal table of contents and absolute release-tag links to external project documents. Generate companion PDFs only when preparing a release. See the [display decision](decisions/development/project-decisions.md#method-book-display-and-print-2026-12-03) and the [print-edition decision](decisions/development/project-decisions.md#companion-pdfs-at-release-only-2026-12-02).
- Write rules a player can follow on the board. Define the squares, rule order, allowed choices and continuations. Preserve the difference between a playing instruction and its explanation.
- In each method document, use explanations for rule interpretation. Keep diagrams, practice and the argument for why the method works in its method book. See the [decision on explanations and island books](decisions/development/project-decisions.md#method-explanations-and-island-books-2026-11-30). Each method document also prints an example for every rule, whole manoeuvres, one game with most rules and the longest defence, with games of its own, separate from the method book; see the [decision of 2 December](decisions/development/project-decisions.md#names-and-half-board-explanations-2026-12-02).
- Check every permitted White choice and every legal Black reply from the declared starting domain. Preserve the exact source, checker and input identities for reproducible results.
- The author decides which changes to adopt. Follow the [project instructions](AGENTS.md) for proposed corrections, review delivery and the meaning of publishing to a development branch.
- The independent AI review checks the playing instructions: the reviewer derives a selector from the instructions alone, and the coordinator measures and compares it with the project's shared programs. The default review ends after the code comparison. Prepare a fourth stage on the explanations and companion only when Daniel explicitly requests it. See the [default scope decision](decisions/development/project-decisions.md#default-scope-of-independent-reviews-2026-12-02). Claude Code and Codex audit each other's review programs. See the [decision of 2026-12-01](decisions/development/project-decisions.md#one-independent-ai-review-with-a-shared-checker-2026-12-01).
- The [publication gate](publication-readiness.md) defines the independent-review and technical evidence required for the exact candidate. The [release procedure](RELEASING.md) distinguishes development releases from scientific publication. The [publication plan](docs/authorship-and-publication.md) records the author and archival requirements.
- In KQK Knight Follow, either permitted Follow move remains available. Requiring the player to look for a second destination adds work. From the same position either move can be the longer one, so the island book gives no preference between them.
- End each method book with an optional explanation of why the method works. Give the verified fifty-move bound separately from the chess argument. The rook books show the longest defence as the last game. Knight Follow links its annotated PGN beside the maximum. See the [book requirements](docs/methods/illustrated/island-book-requirements.md).
- Experimental alternatives have separate scopes and results. The three queen methods frozen on 2026-11-15 were removed on 2026-11-30; the [README](README.md#development-records) names their last complete version.

## Detailed decisions

The [full decision log](decisions/development/project-decisions.md) preserves the standing instructions and their dated amendments, including the method-specific presentation, book editions, review isolation, Gemini supervision and evidence policies. Consult the applicable entries before work in those areas. Later adopted decisions govern where a historical entry has been superseded. Record new standing decisions here and retain their detailed rationale with the [research records](decisions/README.md).
