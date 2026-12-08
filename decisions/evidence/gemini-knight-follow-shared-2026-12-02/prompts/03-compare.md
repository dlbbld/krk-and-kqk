# Assess the comparison with the author's program: KQK knight follow

Your reading, your selector and your assessment of the blind result are
frozen. The coordinator has now compared your frozen `selector.py` with the
author's program, state by state, using a program you did not write. You do
not write a comparing program.

Both sides were followed from every legal start. From a paired state, the same
White move followed by the same Black reply leads to the next paired state on
both sides, whatever each side remembers. At every paired state the permitted
White moves, the rule number of each shared move, the manoeuvre step, the
legal Black replies and the ending of the game were compared. The longest
line L(s) of every start was compared as well.

## New inputs

- `comparison/paired.json`: the number of starts and states paired, the
  number of compared move sets, rule numbers, steps, reply sets and
  successors, the number of differences of each kind with up to five
  examples, and under `established` what the comparison covered: whether
  the graph's starts are every legal start, whether at least one start and
  every node of the author's graph were paired, and whether any paired state
  differs. A step number that only one side gives is a difference. Where a
  move has several continuations under one rule, they were paired by the
  play that follows from them, whatever each side remembers.
- `comparison/differences.jsonl`: every difference, one record each, with the
  board, both memories and both answers.
- `comparison/by-board.json`: starts, per-start longest lines and permitted
  moves compared by board.
- `03-author-source.zip`: the committed production source. The controller to
  read is src/kqk/knight_follow.rs; the command line is kqk_daniel.

## What to do

1. **Every difference.** For each kind of difference, reproduce an example
   with your selector, read the controller at the rule concerned, and say
   which of these it is: an ambiguity of the prose, a coding mistake of
   yours, an error of the author's program, or a difference of representation
   that changes no move. Give the FEN, both memories, the rule and the exact
   instruction quotation. Keep your selector unchanged.
2. **The controller against your reading.** Read src/kqk/knight_follow.rs once against
   your `reading.md`. List every condition, filter, priority or safeguard in
   it that your reading of the text does not contain, and every one your
   reading contains that it lacks, also where no reached move differs. Quote
   the code and the text. Do not build the source unless a difference cannot
   be explained without running it.
3. **Verdict.** Write `comparison.md`. A complete-equivalence verdict
   requires zero differences of every kind in `comparison/paired.json`, every
   entry under `established` true, and equal per-start longest lines in
   `comparison/by-board.json`. Name the counts that support the verdict.
   Equal aggregate figures do not establish equivalence.
4. **Access.** Supply a dated access addendum listing every new input, tool,
   explanation and source identity.

Preserve your original reading and results; do not silently repair either
implementation. This is a code-aware stage, not another blind reading or
evidence of human learners.
