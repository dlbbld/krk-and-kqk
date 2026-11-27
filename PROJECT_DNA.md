# Project direction

The article covers KRK half-board, KRK quarter-board and KQK Knight Follow.
The [playing instructions](README.md) define the methods. The programs,
proofs and publications are checked against those instructions.

## Standing decisions

- Write rules a player can follow on the board. Define the squares, rule order, allowed choices and continuations. Preserve the difference between a playing instruction and its explanation.
- Check every permitted White choice and every legal Black reply from the declared starting domain. Preserve the exact source, checker and input identities for reproducible results.
- The author decides which changes to adopt. Follow the [project instructions](AGENTS.md) for proposed corrections, review delivery and the meaning of publishing to a development branch.
- The [publication gate](publication-readiness.md) defines the independent-review and technical evidence required for the exact candidate. The [release procedure](RELEASING.md) distinguishes development releases from scientific publication. The [publication plan](docs/authorship-and-publication.md) records the author and archival requirements.
- In KQK Knight Follow, either permitted Follow move remains available. Requiring the player to look for a second destination adds work. The diagonal move can take longer than the straight move from the same position, so the island book gives no preference between them.
- End each island book with an optional explanation of why the method works. Keep the longest defence as the last game and give the verified fifty-move bound separately from the chess argument. See the [book requirements](docs/methods/illustrated/island-book-requirements.md).
- The three [frozen methods](FROZEN.md) and experimental alternatives have separate scopes and results.

## Detailed decisions

The [full decision log](decisions/development/project-decisions.md) preserves the standing instructions and their dated amendments, including the method-specific presentation, book editions, review isolation, Gemini supervision and evidence policies. Consult the applicable entries before work in those areas. Later adopted decisions govern where a historical entry has been superseded. Record new standing decisions here and retain their detailed rationale with the [research records](decisions/README.md).
