# Assess the measured result: {{METHOD_NAME}}

Your first-stage artifacts are saved and frozen. The coordinator has run your
frozen `selector.py` with the checker that `selector-interface.md` describes.
You did not write that checker and you do not write a measuring program now.

The checker started from every legal position with exactly White's king and
{{PIECE}}, Black's king and White to move, with half-move clock zero, no
castling rights and no en-passant square. It followed every entry your
selector returned and every legal Black reply. It supplied no move and chose
none. All knowledge of the method in this result is yours.

## New inputs

The folder `blind-result/` holds:

- `summary.json`: the number of starts, the starts that mate under every
  option and reply, the maximum and mean of the longest lines, the states
  reached, the starts affected by each kind of failure and audit finding with
  up to five witnesses each, the board history, the SHA-256 of your selector
  and of the checker, and one longest line with the rule of each White move;
- `per-start.tsv`: for each start the longest line L(s), counted in White
  moves including the mating move, or `-` if the start fails, and the moves
  permitted at the start;
- `reached.tsv`: for each board reached with White to move, every permitted
  move with its rule number;
- `findings.jsonl`: every failure and audit finding, one record each, with
  the board, your memory, the detail and a line from a start. The summary
  keeps only up to five witnesses of each kind.

If you saved a second reading, its result is in `blind-result-<name>/`.

Do not consult the author's results or code. You have not been given them.

## What to do

Keep `selector.py` unchanged. Record the SHA-256 of `selector.py`,
`reading.md` and `instructions.md` in your report.

**1. Every failure and audit finding.** For each kind that `summary.json`
reports for at least one start, reproduce a witness with your selector and
classify it as one of:

- **Coding mistake:** the text is clear and your selector departs from it.
- **Your reading:** another reading of the same text avoids the result.
- **The text:** followed literally, the instructions give this result.

Give the FEN, the method memory, the selecting rule, the exact instruction
quotation and the witness line. A failure on one branch is not excused by a
successful branch.

**DEEP RED — INSTRUCTION/CONTINUATION MISMATCH.** The checker reports every
game that ends under an entry whose `expect` is `'reply'`. Treat each as a
mismatch between the instruction and the play, even when the move is
checkmate, unless the instructions explicitly authorize termination there.
Do not add a terminal-position exception and do not treat winning as
resolving the mismatch. Report all such findings; do not call the
instructions fully confirmed while any remain unresolved.

**One-move claims.** The checker reports every position where an instruction
with `one_move` returned several moves. It also flags conflicting marks for
the same rule and step in a single selector decision. It cannot see an instruction marked
as allowing one move that supplied none, unless your selector reported that
as a gap or a note. Say how your selector handles that case.

**Selector exceptions.** A callback that raises leaves a finding at that board.
The witness names the callback, the input memory or token when present, and
the exception. Every start that reaches the failure loses its mating length.
Other starts keep their results. Inspect the frozen selector at that witness
before attributing the failure to a playing instruction.

**Instruction gaps.** Every gap your selector returned counts as a missing
move. Do not replace it with a default move.

**2. A corrected selector, if needed.** If a finding is a coding mistake or
rests on your reading, you may save a corrected program as a new file,
`selector-corrected.py`, and say exactly what changed and why. The original
stays as it is. The coordinator runs the corrected file as a separate run;
the original result is kept.

**3. Board history.** `summary.json` gives the most occurrences of one board
on a single line, for each side to move, also across different memories.
Three or more is a possible draw by repetition. The checker counts it as a
failure of every start that can reach such a line, under "third occurrence
of a board". State the figures and, for two or more, the example.

**4. Report.** Write `measurement.md` with this table, copied from
`summary.json` and labelled as measured by the coordinator's checker on your
frozen selector:

| Indicator | Result |
| --- | --- |
| Legal starting positions examined | |
| Starts that mate under every choice and reply | |
| Maximum L(s) across all starts | |
| Mean L(s), weighting each starting position once | |
| Failure types and number of affected starts | |
| DEEP RED instruction/continuation mismatches and affected starts | |
| One-move claim violations, rules and affected starts | |
| Instruction-gap results, rules and affected starts | |
| Most occurrences of one board on a line, White to move and Black to move | |

If any start fails, leave the all-start maximum and mean undefined. Add your
classification of every finding, the longest line from `summary.json`, and a
list of what this result does not show: readings you did not implement,
claims of the text that neither your selector nor the checker tests, and
anything you could not reproduce.

**5. Access.** Keep the first-stage access record frozen. Supply a dated
stage-two access addendum listing model, provider and version if known, the
tools and libraries used, every file read, automatically loaded environment
documents and every additional input.

Stop here. These artifacts are frozen before any comparison with the author's
implementation.
