# KRK half-board: phase zero split into zero A and zero B

Development change, 2026-10-27, on `further-ai-review`, requested by Daniel.
Wording and labels only; play is unchanged.

## Change

Phase zero ("check for an early finish") with its two rules Z1 (kings
sharing a rank) and Z2 (kings sharing a file) suggested two cases of one
rule, like a rank-or-file selector. It is now two phases, each with one rule:

- **Phase zero A: king corner opposition on a rank.** Enter if Black's king
  is in a corner, the kings are in opposition along a bordering edge rank, and
  our rook stands on the neighbouring rank. Rule **ZA1** (formerly Z1).
- **Phase zero B: king corner opposition on a file.** The same with file for
  rank. Rule **ZB1** (formerly Z2).

Each entry now states the rank or file case, so the rules no longer begin
"If the kings share a rank/file"; they read "Play the following sequence."
The explanations and the two example games use the new names.

## Checks

`krk::half` labels the sequences ZA1/ZB1. KRK half-board audit unchanged:
241,840 states, mean 21.982188528, longest line 47, all legal starts
mate. Exit-state, continuation and choice-count checkers use the new labels.

These are implementation checks, not independent reviews or human practice.
