# Knight Follow: "square attacked by Black's king" defined

Decided by Daniel on 2026-11-26. Development work; the independent AI review
of the changed instructions is still to come.

## Decision

The definitions of KQK Knight Follow gain one entry, placed after "Square
guarded by our king" and written in the same form:

- **Square attacked by Black's king.** A square next to Black's king,
  including diagonally.

Rules 1.1, 1.2, 1.3 and 2.2 use the words "attacked by Black's king". Until
now the document defined only the corresponding term for our king. No rule
changes and no permitted move changes. The instruction excerpt changes; its
SHA-256 is now `f3eef083…1daa` (before: `14dca935…afc6`).

The glossary carries the same entry for KQK Knight Follow only. Other
methods that use similar words are unchanged.

## Origin

Grok's high-level review of 2026-11-25, a development check that is not one
of the two qualifying reviews of the publication gate. It reviewed the whole
method document and the illustrated companion at commit
`50e15d3b5c856102269f6ab6964eaf8acab80592`, runtime source identity
`c2ae5cb5aed561e8`, without program, tests or measured results other than
the maximum shown in the companion's longest defence.

- Grok's result files agree with the author's graph on every board: 144,508
  starts, all mating, maximum 31, mean 14.382788496, 461,728 board–move
  pairs, the same moves and the same rule number for every move.
- Grok stated that the definitions and playing instructions alone settled
  every move, and found no contradiction and no gap in a position the method
  reaches.
- It noted the undefined term and read it as a square next to Black's king,
  including diagonally, the ordinary meaning. It proposed the definition and
  marked it as not needed for the moves.

Daniel approved the definition before the instruction-first review, so that
the reviewer who receives only the definitions and playing instructions
finds the term defined.

## Not adopted

Grok also proposed a sentence for 4.1 for the case that our king shares the
support mating square's rank or file and the step along that line would
enter the cage. The author's graph has 480 states in which 4.1 is played
with such a shared line; the step enters the cage in none. The instructions
stay as they are.

## Checks

The glossary gate, the document gates and all Python tests pass with the
change. The paper's appendix C was regenerated from the instructions and the
paper PDF rebuilt. The runtime source identity is unchanged, so no example
game is re-pinned. The frozen outputs of the review are on the iMac in
`/Users/claudecode/review-high-level/kqk-knight-follow-2026-11-25/`.
