# High-level review: {{METHOD_NAME}}

You review a written chess mating method. Your inputs are the files in this
folder:

- `prompt.md`: this request.
- `method.md`: the method document. "Definitions", "How to follow the instructions" and "Playing instructions" are the
  definitions and playing instructions. "Explanations" holds the
  author's explanations and worked examples.
- `companion/companion.md`: the illustrated companion, with its diagrams in
  `companion/images/` and its annotated games in `companion/games/`.

You do not receive the author's program, tests or measured results, and you
must not look for them. The sections of the method document that report the
author's measurements and implementation were removed. References to them,
and to other project records, therefore lead nowhere; that is expected and
is not a finding. One exception: if the companion shows the longest defence,
it states the author's maximum. Check that figure with your own measurement,
and do not fit your implementation to it.

Start from zero knowledge of this project. Do not use earlier chats, saved
memories, previous implementations, earlier versions of the method or earlier
review results. Do not browse. Ordinary chess knowledge and general
programming skills are allowed. If you already remember this project's rules
or implementation, say so in `access.md` before proceeding.

## Which text decides

The definitions and playing instructions decide what the method is. The
explanations, examples and the companion add no rule. Use them freely to
understand the instructions. Whenever you needed them to decide what a rule
means or which moves it permits, record that in `text-gaps.md` (task 4).
Where they contradict the instructions, follow the instructions and record
the contradiction.

## Task 1: implement the method

Write your own program for the method. A general chess library may supply
legal moves and detect checkmate and stalemate. It must not choose moves for
the method or add safety conditions. Do not use an engine or a tablebase.

At every turn return every move the method permits, including all tied
choices, each with the number of the rule that selects it. Keep every fact
the method requires the player to remember. Where the instructions mark a
rule as allowing exactly one move, implement the wording and return every
move the wording allows.

Do not repair a gap silently. If the complete material still leaves the
permitted moves undetermined in some position, make the program return a
labelled instruction-gap result naming the rule. Do not fall through to a
default or a convenient move.

## Task 2: measure every game the method permits

Enumerate every legal position with exactly White's king and {{PIECE}} and
Black's king, with White to move. Use half-move clock zero. Derive the number
of starting positions yourself.

From every start, explore every permitted White move and every legal Black
reply, with the method's remembered state. Do not sample and do not select
convenient, shortest or random moves. A start succeeds only if every
permitted continuation ends in checkmate. A missing or illegal instructed
move, stalemate, loss of the {{PIECE}}, an instruction-gap result or play
that does not end is a failure. Also check, on the actual board history and
on both sides' turns, whether any permitted game can repeat a board a third
time.

For each successful start s, let L(s) be its longest permitted mating line,
counted in White moves and including the mating move. Report in
`measurement.md`:

| Indicator | Result |
| --- | --- |
| Legal starting positions examined | |
| Starts that mate under every choice and reply | |
| Maximum L(s) | |
| Mean L(s), each start weighted once, to nine decimals | |
| States reached (board together with remembered state) | |
| Failure types and number of affected starts | |
| Instruction-gap results, rules and affected starts | |
| Rules marked as one-move rules that gave no move or several | |
| Moves that end the game under a rule whose text requires a Black reply and a continuation | |
| Threefold repetition possible? | |
| Exhaustive run complete? | |

Give one witness for every non-zero failure, gap, one-move or continuation
entry: the FEN, the remembered state, the rule, the quoted instruction and
the line. Include one longest line with the rule of each White move, and the
commands that reproduce the run. If the run is incomplete, say so and leave
the maximum and mean empty.

Then write two files. A program of the author compares them with the
author's results; you will not see those results.

`per-start.tsv`: one line per starting position, three fields separated by
tabs:

```text
FEN<TAB>L<TAB>moves
```

`FEN` is the starting position. `L` is L(s), or `-` if the start fails.
`moves` are the White moves the method permits in the starting position, in
UCI notation (for example `c5c8`), separated by single spaces.

`reached.tsv`: one line per board that occurs with White to move in any
permitted game from any start, the starting positions included, two fields
separated by a tab:

```text
FEN<TAB>move:rule move:rule ...
```

List every White move permitted on that board under any remembered state
with which the board occurs. After each move write a colon and the number of
the rule that selects it, exactly as the instructions print the number,
without the rule's name (for example `c5c8:1.2`). When a rule consists of
several consecutive moves, use the rule's number for each of them. If two
rules can select the same move on the same board, list both.

## Task 3: check the companion

Write `companion-review.md` with three parts.

**Correctness.** Replay every game in `companion/games/` with your
implementation. For every White move check that the method permits it at
that point with the remembered state the game has reached, and that the rule
printed for the move is the rule that selects it. Check that every Black
reply is legal and that each game ends as stated. Check every statement the
captions and the companion text make about a position or about the method:
squares, attacked squares, cages and their sizes, targets, claims that a
move is the only one, and what a rule does. Check the diagrams as far as you
can read the image files: position, arrows, shading and marked squares. List
every wrong or misleading item with the game, the move, the quotation and
the correction. State what you checked completely, what you checked in part
and what you could not check.

**Coverage.** State which phases, rules, remembered facts, continuations and
special situations the companion shows. Then assess whether it covers the
main aspects of the method. List what is missing or shown too briefly, most
important first. Consider tied choices, both outcomes of a move that Black
can answer in different ways, stalemate traps, edge and corner cases, phase
changes, and the longest defence. For each main gap, propose a starting
position or a complete game from your implementation that would show it,
with the rule of each White move.

**Explanation.** Name every caption whose reason would lead a reader to a
wrong general conclusion about the method, and every place where the
companion and the method document explain the same thing differently.
Propose wording where you can. Mark statements about human readers as
predictions; your play does not show how a person would manage.

## Task 4: report where the instructions were not enough

Write `text-gaps.md`:

1. **Needed help.** Every point where the definitions and playing
   instructions alone did not settle your implementation, and what in the
   explanations, examples or companion settled it. Quote both passages and
   give a position. If the instructions alone were enough everywhere, say
   so; do not invent entries.
2. **Contradictions** between the instructions, the explanations, the
   examples and the companion, with quotations and a position.
3. **Open gaps**: anything the complete material still leaves undetermined.
4. **Undefined or inconsistent terms.**

Keep wording proposals for the instructions short and separate from the
findings.

## Record of the run

Write `access.md`: model, provider and version if known, the date, the tools
and libraries used, every file read, and every additional input received.
Include automatically loaded context, memories or environment documents if
any. Say when something is unknown.

Keep your source code in this folder with a short command for running it.
Save files as you go, and save partial results before stopping at a blocker.
Do not stop before the measurement, both result files and the three reports
are written.
