# Check the explanations and the companion: {{METHOD_NAME}}

Your reading, your selector, your assessment of the blind result and your
comparison report are frozen. They stay as they are. This stage is an
additional check of the author's other written material. It does not change
your findings about the playing instructions.

## New inputs

The archive `04-written-material.zip` holds:

- `method.md`: the method document. "Definitions", "How to follow the
  instructions" and "Playing instructions" are the text you already
  implemented. "Explanations" is new to you: the author's explanations and
  worked examples.
- `companion/companion.md`: the illustrated companion, with its diagrams in
  `companion/images/` and its annotated games in `companion/games/`.

The sections of the method document that report the author's measurements
and implementation were removed. References to them, and to other project
records, therefore lead nowhere; that is expected and is not a finding.

## Which text decides

The definitions and playing instructions decide what the method is. The
explanations, the examples and the companion add no rule. Where they
contradict the instructions, the instructions stand and the contradiction is
a finding.

Use your frozen `selector.py` as your reading of the instructions. If the
coordinator ran a corrected selector in stage two, use that file instead and
say so. Do not change either file. You may write a small program that
replays the given games with your selector. Do not enumerate all starting
positions again and do not write a measuring or comparing program.

## Task 1: the explanations against your reading

Write `explanations-review.md` with four parts.

1. **Your recorded uncertainties.** Go through the terms, inferences,
   findings and main wording points of your frozen `reading.md`. For each,
   say whether the explanations or the companion settle it, with the
   quotation and a position, and whether they settle it the way you read the
   instructions. Where they settle something the instructions leave open,
   say so: the instructions must stand without them.
2. **Added rules.** Every statement in the explanations, the examples or the
   companion that states a condition, a restriction, a priority or a
   permitted move which the playing instructions do not contain. Quote both
   texts and give a position where the two differ, or say that no reachable
   position shows a difference.
3. **Contradictions** between the instructions, the explanations, the
   examples and the companion, with quotations and a position.
4. **Undefined or inconsistent terms** in the explanations and the
   companion, and terms they use differently from the definitions.

If a part has no entry, say so; do not invent entries.

## Task 2: the companion

Write `companion-review.md` with three parts.

**Correctness.** Replay every game in `companion/games/` with your selector.
For every White move check that the selector permits it at that point with
the memory the game has reached, and that the rule printed for the move is
the rule that selects it. Check that every Black reply is legal and that
each game ends as stated. Check every statement the captions and the
companion text make about a position or about the method: squares, attacked
squares, cages and their sizes, targets, claims that a move is the only one,
and what a rule does. Check the diagrams as far as you can read the image
files: position, arrows, shading and marked squares. List every wrong or
misleading item with the game, the move, the quotation and the correction.
Verify every position you cite with your selector before you report it.
State what you checked completely, what you checked in part and what you
could not check.

**Coverage.** State which phases, rules, remembered facts, continuations and
special situations the companion shows. Then assess whether it covers the
main aspects of the method. List what is missing or shown too briefly, most
important first. Consider tied choices, both outcomes of a move that Black
can answer in different ways, stalemate traps, edge and corner cases, phase
changes, and the longest defence. For each main gap, propose a starting
position or a complete game from your selector that would show it, with the
rule of each White move.

**Explanation.** Name every caption whose reason would lead a reader to a
wrong general conclusion about the method, and every place where the
companion and the method document explain the same thing differently.
Propose wording where you can. Mark statements about human readers as
predictions; your play does not show how a person would manage.

## Record of the stage

Supply a dated stage-four access addendum: model, provider and version if
known, the tools and libraries used, every file read, automatically loaded
environment documents and every additional input. Keep any program you wrote
for this stage, with a short command for running it.

Keep wording proposals short and separate from the findings. Save files as
you go, and save partial results before stopping at a blocker.
