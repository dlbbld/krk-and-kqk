# Checkmating a lone king

This repository gives three step-by-step methods for two familiar chess endgames. Two use a king and rook against a lone king (KRK), and one uses a king and queen (KQK). Exhaustive computer checks and [formal proofs in Lean](proof/README.md) establish that, from the stated starting positions, every choice the instructions allow leads to mate against every legal defence.

Gemini and Grok independently reviewed the written instructions for playability and consistency. Each derived all three methods from the instructions alone. In every position the methods could reach, both reviewers' implementations agreed with the reference on which moves were allowed and how to continue after Black's reply.

| Method | Playing instructions | Illustrated method book |
| --- | --- | --- |
| KRK half-board | [Instructions](docs/methods/krk-half-board-method.md) | [Book](docs/methods/book/krk-half-board-method-book.html) |
| KRK quarter-board | [Instructions](docs/methods/krk-quarter-board-method.md) | [Book](docs/methods/book/krk-quarter-board-method-book.html) |
| KQK Knight Follow | [Instructions](docs/methods/kqk-knight-follow-method.md) | [Book](docs/methods/book/kqk-knight-follow-method-book.html) |

Download a book and open the HTML file in a browser to work through its diagrams, games and exercises. The [paper](paper/paper.pdf) describes all three methods and how they were verified.

The software is licensed under GPL-3.0-only and the written material under CC BY 4.0. See the [licence notice](LICENSE).
