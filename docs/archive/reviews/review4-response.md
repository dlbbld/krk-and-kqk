# Response to Codex review 4

Date: 2026-08-17.  Reviewed commit: `991f1562`.  Twelve findings, all reproduced
here before anything was changed, **all real**, all fixed.  Neither executable
policy changed:

    --quarter   175168/175168 = 100.0000%   mean 21.185   worst 32   over fifty 0
    --daniel    175168/175168 = 100.0000%   mean 16.374   worst 33   over fifty 0

## P1 — the half-board method contradicted its own provenance.  FIXED

The rules section said Daniel's tie-break applied throughout and the choice
audit said the keys at all eight sites were Daniel's, while the provenance table
said what is true: at two sites — corner cage and corner to corner — applying
Daniel's keys was the audit's decision, worth 4,020 and 180 moves.  The qualification now
appears where a reader meets the rule, not only in the appendix.

## P1 — the squeeze drop mixed two configurations.  FIXED

Reproduced exactly.  The ablation row printed the new conversion beside the old
action difference, and the pair block printed commands that no longer produce
the results beside them.  Re-measured:

| comparison | different actions | conversion |
| --- | ---: | ---: |
| shipped vs bare `--no-tighten` | **52,540** | 16.7679%, mean 8.439, worst 14 |
| shipped vs `QSQUEEZE=1 --no-tighten` | 19,224 | 100%, mean 19.992, worst 47 |
| bare `--no-herd --no-tighten` | — | 16.7679%, mean 10.772, worst 18 |
| `QSQUEEZE=1 --no-herd --no-tighten` | — | 100%, 18,336 over fifty, worst 68 |

The pair block now carries `QSQUEEZE=1` on the commands that need it.  And the
source comment claiming restored squeeze decides 8,824 positions with tightening
off was wrong — that was a subset of a different comparison.  The exhaustive
`qrule` count is **42,140**, and the comment says so.

## P1 — `krk_pgn.py` had no record state machine.  FIXED

Both controlled forms reproduced: an unfinished record before a valid one, and
after it.  The parser now rejects a new `GAME` while a record is open, a stream
that ends with one open, moves or status markers outside any record, and two
contradictory markers in one record.  A complete mating line whose audit result
is negative is now a failure rather than a "DOES NOT MATE" PGN carrying a false
repetition comment.

## P1 — PGN request/output identity was placement-only.  FIXED

Reproduced: changing only the child's fullmove number, or only its halfmove
clock, was accepted and printed — including a mating line whose terminal clock
was 158.  Identity is now the **exact canonical FEN**, and a game claimed as a
mate must also end with the clock under 100.

## P1 — `krk_validate.py` counted distinct strings, not distinct positions.  FIXED

Reproduced: 400 copies of one position differing only in the fullmove field
passed as "400 distinct starts".  Distinctness is now measured on the board
position, and every start must be an in-scope canonical KRK root — White to
move, clock 0, fullmove 1, exactly king and rook against king.  The stub stream
now fails with 400 problems.

## P2 — two method flags silently ran the quarter method.  FIXED

`--daniel --quarter` was accepted by both wrappers and by the Rust CLI, which
gave the quarter method precedence — clean evidence attachable to the wrong
method's name.  All three now require exactly one.

## P2 — the quarter setup postcondition was false for the L route.  FIXED

Correct as stated: "setup leaves the rook unprotected 0 times" holds only for
the 81,384 direct decisions.  All **72,640** L-route decisions end with the rook
unprotected, because that move is the first leg of an L towards a protected
square.  The document now states the postcondition those decisions actually
have, which the exhaustive check confirms: the intermediate square is never
capturable.

## P2 — three source comments and one retracted figure.  FIXED

The frozen-copy header, "cage creation OFF by default" and "the default strict
cage gate" are corrected; the half-board source no longer carries the retracted
558-position Chebyshev figure (the current one is 334: 128 no-move and 206
loops).

## P2 — the half-board phase description, and a second dead subclause.  FIXED

Tightening works on a cage that already exists, so calling all 139,900
composed-layer decisions the entry phase was wrong: the genuine no-cage entry
decisions are 82,196 + 4,944 + 220 = **87,360 = 49.87%**.  The document now
says composition layer where that is what it means.

And the Pass rule's second subclause — "or when no king step comes closer" —
decides **0** positions.  It is flagged in the rule list as removable, like
squeeze, and awaits Daniel's ruling.

## P2 — two box/cage control counts do not reproduce.  RETRACTED

Confirmed: no command on this build produces the published 8 and 28 for
`QFORCEM=cage` and `QWTIE=cage`; they change 0 moves in every configuration
tried, including with `QBOX=1`, `QGATE=size`, `QCAGE=strict`, `QCREATE=0` and
`QSAMELINE=0`.  They are retracted rather than carried forward.  The one control
that can be shown live is published with its exact command: `QBOX=1
QSHRINK=cage` changes **720** moves against `QBOX=1`.

## P2 — the binding chess-writing rules were violated.  FIXED

This is the finding I should have caught myself, because CLAUDE.md calls it the
project's highest-priority rule.  The rewritten documents carried **108**
occurrences of "his" and "him" alternating between Daniel and the black king —
precisely the ambiguity the rule exists to prevent.  Every one is now either
**the black king** or **Daniel's**.

Also fixed: the ellipsized negative PGN is emitted whole (200 plies of the same
two moves, which is the answer); the two moves quoted as fragments in prose are
replaced by complete generated PGNs; and the shortened FENs carry their full
`w - - 0 1`.

## Lower-severity items

- 103,880 is labelled as the legal White-to-move population.  The two wider
  populations were measured and agree: 106,624 cages over distinct placements,
  109,760 over raw triples, **zero** disagreements in all three.
- The no-entry4 transposition note, promised as kept in place and then removed
  by the history cut, is not restored: the history cut was deliberate and the
  corrected figure now stands alone.  That promise should not have been made
  about a document that was about to be cut.
- The response's "nonzero fullmove number is refused" was loose: the contract
  rejects a fullmove number other than 1.

## What this review says about the work

Two of the twelve are the same species as before — evidence carried across a
configuration change without re-measuring, and a claim about a tool that its own
tests did not exercise.  The other new one is worse and simpler: **I broke the
project's binding writing rules while rewriting the documents to be cleaner.**
Shortening a document is not a licence to stop naming the pieces.
