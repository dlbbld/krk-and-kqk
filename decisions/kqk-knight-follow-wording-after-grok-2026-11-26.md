# Knight Follow: two wording changes after Grok's high-level review

Decided by Daniel on 2026-11-26. Development work; the independent AI review
of the changed instructions is still to come. No permitted move changes.

## 1. "Square attacked by Black's king" defined

The definitions gain one entry, placed after "Square guarded by our king"
and written in the same form:

- **Square attacked by Black's king.** A square next to Black's king,
  including diagonally.

Rules 1.1, 1.2, 1.3 and 2.2 use the words "attacked by Black's king". Until
now the document defined only the corresponding term for our king. The
glossary carries the same entry for KQK Knight Follow only. Other methods
that use similar words are unchanged.

## 2. Rule 4.1 without the general clause

Before:

- **4.1 Reach the support mating square.** * If our king is not on the
  support mating square, move it one square, staying outside the valid
  quarter cage.

Now:

- **4.1 Reach the support mating square.** * If our king is not on the
  support mating square, move it one square.

The two cases under the rule and its continuation are unchanged. Daniel's
reason: the clause put a general condition on the first case, the step along
the support mating square's rank or file, and repeated what the second case
already says for the straight step. It was redundant.

Checked on the author's graph, runtime source identity `c2ae5cb5aed561e8`:
4.1 is played in 2,112 states. In 480 our king shares the support mating
square's rank or file, and the step along that line stays outside the cage
in all of them. In 1,592 the diagonal step stays outside. In 40 the diagonal
step would enter the cage, and exactly one straight step towards the support
mating square stays outside. Read literally, the shorter rule gives the same
single move as the graph in every one of the 2,112 states.

## Origin

Grok's high-level review of 2026-11-25, a development check that is not one
of the two qualifying reviews of the publication gate. It reviewed the whole
method document and the illustrated companion at commit
`50e15d3b5c856102269f6ab6964eaf8acab80592`, without program, tests or
measured results other than the maximum shown in the companion's longest
defence.

- Grok's result files agree with the author's graph on every board: 144,508
  starts, all mating, maximum 31, mean 14.382788496, 461,728 board–move
  pairs, the same moves and the same rule number for every move.
- Grok stated that the definitions and playing instructions alone settled
  every move, and found no contradiction and no gap in a position the method
  reaches.
- It noted the undefined term, read it as a square next to Black's king,
  including diagonally, and proposed the definition.
- It noted that 4.1 did not say what to do if the step along the shared line
  would enter the cage, and proposed a further sentence for that case.

Daniel approved the definition before the instruction-first review, so that
a reviewer who receives only the definitions and playing instructions finds
the term defined. For 4.1 he removed the general clause instead of adding a
sentence: the step along the shared line now carries no condition that could
fail, so the case Grok named no longer exists in the text.

## What follows the text

- The document model `tools/checks/kqk_knight_document_model.py`, written
  from the document, no longer filters the 4.1 step by the cage, except for
  the straight step as the text says.
- The Lean rules in `proof/KnightFollow.lean` are aligned in the same way.
  All 83 Lean jobs build with Lean 4.36.0, and the comparison by play with
  the program's graph agrees in 288,744 pairs with no difference.
- The Rust controller is unchanged and keeps its own check that the king
  stays outside the cage. It plays the same moves, so the runtime source
  identity stays `c2ae5cb5aed561e8` and no example game is re-pinned.
- The instruction excerpt changes; its SHA-256 is now `0348b325…e77b`
  (before both changes: `14dca935…afc6`). The paper's appendix C was
  regenerated and the paper PDF rebuilt.

## Companion

Daniel asked on 2026-11-26 to update the illustrated companion for the
review's findings. Grok had replayed all 13 annotated games of the packet
without a wrong move or rule label and named two misleading items, two
captions and four gaps in coverage. Changed:

- The second overview caption began "No queen rule supplies a move", while
  the picture shows the position after 4. Ke1 Kd4, where the queen can
  follow. It now reads: "No queen rule supplied a move, so Ke1 waited outside
  the cage. Black has replied, and the queen can follow again."
- The legend promised rings once the queen is on its cage lock square, but
  the corner-mate diagram of phase zero has none. The diagram stays as it
  is; the legend now says that the diagram of a mating move has no target
  rings, whether it shows the position before or after the move.
- Game 1, move 7 adds: "An inversion may change the corner; a following move
  of 3.4 keeps it."
- The longest defence adds: "Where two choices both keep this length, the
  game plays one of them."
- Five short entry cases are added. Four use new annotated games; all moves
  and rule labels are replayed against the controller.

| Entry case | Start | Line |
| --- | --- | --- |
| 1.1: a building square next to both kings | White king c6, queen d2, Black king c8 | 1. Qd7+ Kb8 2. Qb7# |
| 1.2: Black's reply completes the cage (existing game) | White king b1, queen d7, Black king c3 | 1. Qh3+ Kb4, then 2.1 |
| 1.2: Black's reply leaves no cage | the same start | 1. Qh3+ Kd2 2. Qc8, 1.1; mate on move 10 |
| 3.1: the corner finish where knight distance would stalemate | White king e4, queen e3, Black king g2 | 1. Qf4 Kh1 2. Qg4, 3.1; mate on move 4 |
| 3.4: a following move can enlarge the cage | White king e8, queen c4, Black king b6 | 1. Qd5, from 15 to 16 squares; mate on move 5 |

The companion still shows a selection. Rule 3.2 is not illustrated in it,
and the remaining games of the checked collection are not shown.
The review packet contains every annotated Knight Follow game of the
collection, so the reviewer saw more games than the companion shows.

The guides check replays 62 illustrated games with 546 White choices against
the current controller.

The frozen outputs of the review are on the iMac in
`/Users/claudecode/review-high-level/kqk-knight-follow-2026-11-25/`.
