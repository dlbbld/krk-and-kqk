# Grok high-level review of KRK half-board, second run — 2026-11-17

This is a high-level review as described in
[docs/high-level-review.md](../../docs/high-level-review.md): a development
check. It is **not** one of the two qualifying reviews of the publication
gate, and it is not human practice. Coordinator: Claude Code. This file
summarises the frozen outputs.

Daniel requested this run on 2026-11-17, after the wording changes that
followed the [first run of 2026-11-15](grok-krk-half-board-high-level-review.md)
and Gemini's high-level review: phase zero renamed and reordered, cages that
include the rook's line, named manoeuvre steps, "Black's king attacks that
square" in 2.R2/2.F2, "playing direction" in the explanations, and one more
companion game.

Source commit of method, companion, request and builder:
`22efadfbb8b83db59eddf1c05d545ebf790d53b0`.
Author runtime source identity: `f22ca3c8c77ccf8d`.
Packet: built with `tools/prepare_high_level_review.py --method krk-half
--ref HEAD --date 2026-11-17` from that commit; 56 files, zip
`c3e0a98f…6e5a`. The copy in the reviewer's workspace was checked against the
manifest before the start, and all 56 inputs are unchanged in the frozen
workspace. Inputs: `prompt.md` (`3a61c488…72bf`), `method.md`
(`b072d407…612b`), `companion/companion.md` (`ea6819a2…3437`), 43 diagrams
and 10 annotated games.

Scope: the whole method document and the illustrated companion. Removed
before the reviewer saw them: the sections "Measurements and source status"
and "Implementation and verification", and the passage that reports the
measured core. The builder confirmed that no measured figure remained. This
companion has no longest-defence section, so the allowance of 2026-11-17
does not apply. The reviewer received no program, test or result.

Reviewer: Grok 4.7 (the run stream names the model `grok-4.7-build`), effort
high, web search off, sandbox `review` with the network restricted, run as
the separate macOS user `reviewer` on the iMac in a fresh workspace and
session. One launch, 13:05–14:17 UTC (72 minutes), ended normally. The only
input was "Read prompt.md in this folder and follow it."; no resume message
and no clarification was sent. The folder was frozen read-only at 14:17:28
UTC: 108 files, all verified against `SHA256SUMS` (`6ccb77f5…ba28`).

## Isolation

Before the launch, `reviewer` could not list `/Users/claudecode`, Grok had no
session folders, its memory had nothing to clear, earlier review workspaces
were empty and `reviewer` had no file in `/tmp`. A scan for project terms
matched eleven files; none holds method content. Nine are folder names of
empty Gemini workspaces and random letter runs in tool caches, one is a
hash in an npm cache file of October, and one is Grok's own operational log,
whose only matches are the folder names of the two earlier workspaces in
"session created" and "startup timing" lines.

During the run Grok's tool calls named only its workspace, one bundled Grok
skill note (long-running background tasks), terminal logs of its own session
and two files of its own in `/tmp` (`review_audit.py` and its output
`audit_report.txt`). Those two files are no longer in `/tmp`; the script's
text is in the frozen run stream. The coordinator's own temporary folder is
closed to `reviewer`. Grok's session ran out of context once; the session
machinery inserted Grok's own summary of its earlier work. `access.md` does
not mention that summary. `access.md` lists no other input.

Grok's program is not a copy of the first run's: `krk_half.py` has 2,345
lines against 1,899, and the two differ throughout.

## Comparison with the author's graph

`tools/high_level_review_compare.py` compared Grok's `per-start.tsv`
(`44381cb9…6c4e`) and `reached.tsv` (`5555dc84…d3bc`) with
`target/live/graphs/krk-half.tsv`. Result: **moves and lengths agree; rule
numbers agree.** No difference of any kind.

| Indicator | Author | Grok |
| --- | --- | --- |
| Starting positions | 175,168 | 175,168 |
| Starts that mate under every choice and reply | 175,168 | 175,168 |
| Maximum longest line | 37 | 37 |
| Mean longest line | 18.143610705 | 18.143610705 |
| Boards with White to move | 175,168 | 175,168 |
| Board–move pairs | 216,224 | 216,224 |
| Boards where a move has another rule number | — | 0 |

The longest line of every start is the same, the permitted moves on every
board are the same, and every move has the same rule number. The count of
(move, rule) pairs is equal for each of the 20 rules.

`per-start.tsv` has the same checksum as in the first run. Both programs
sort the starts and the moves, and the longest line and the first moves of
no start have changed since 2026-11-15, so equal content gives an equal
file. `reached.tsv` differs from the first run's, as expected: phase zero's
second rook move is one prescribed square since 2026-11-16, and 0.1 and 0.2
changed places.

Grok reports 188,136 states; the author's graph has 242,840 nodes. The two
programs count remembered states differently; the difference was not
examined, since boards, moves and lengths agree.

Grok's other indicators: no failure, no instruction-gap result, no one-move
rule with no move or several, no move that ends the game under a rule that
requires a continuation, no threefold repetition, run complete.

As the procedure states, this comparison is by board. It does not show that
the instructions stand alone.

## Where the instructions were not enough (`text-gaps.md`)

**Needed help: none.** Grok states that the definitions and playing
instructions settled every move, and that it used the explanations, examples
and companion only as checks. This is Grok's own statement; a high-level
review cannot prove it. Grok names four readings it took from the
instructions alone: depth counts the rook's line; the "edge file farthest
from Black's king's file" is always unique; phase zero is only an opening
phase; and a rule that names no square supplies no candidate, so an
undefined king approach square passes from 2.R6/2.F6 to 2.R7/2.F7.

**Contradictions: none.**

**Open gaps: none.** The gap of the first run (what 1.1 permits with a half
cage on the board) is not raised again. Grok notes one wording that could
name two squares and never does: step 2 of 0.1 and 0.2 moves the rook
"farther from Black's king's rank" (or file), which names two squares if the
rook stands level with Black's king. Checked on the author's graph: in all
56 positions of that step the rook is not level with Black's king. In 8 of
them the farther square is off the board and the rook moves the other way,
as the instruction says.

**Terms: none too vague to apply.** "Guards" in 1.1 is read in the ordinary
chess sense.

**Explanations checked by Grok over all play.** All hold in its run: phase
zero applies to 56 starts (28 with the kings sharing a file, 28 sharing a
rank; rechecked on the author's graph); a half cage exists after at most
four White moves; when 2.R7/2.F7 is reached our king is already on the king
approach square (404 positions in each direction); the half cage is kept
except during the refusal manoeuvre; Black has exactly one reply after each
of the first two moves of phase zero; and at most one move makes the
smallest half cage in each direction under 1.1.

**Wording proposals for the instructions: none.**

## Companion (`companion-review.md`)

**Correctness.** Grok replayed all ten games: every White move is permitted
with the remembered state reached, every printed rule and step label is the
selecting one, every Black reply is legal, every game ends in mate, and the
move counts are right. Every position claim in the captions that it checked
holds: blocked lines, approach squares, cage depths, the three replies to
each mate-trap check, the single replies in phase zero, and the interior
check. It read all 43 diagrams as SVG markup and found positions, arrows,
shading and rings in agreement with the games. It did not judge the rendered
pictures by eye.

**Legends and wording that can mislead.** All checked against the builder,
the games and the definitions:

| Place | Text | Finding |
| --- | --- | --- |
| Introduction | "Pale shading marks the current cage." | On the mate diagrams of games 1, 2, 3 and 5 and on the third overview picture, the pale squares are the rook's line, on which Black's king stands. By the definition there is no half cage then. Checked: after 12. Rg1# in game 1 the shaded squares are a1 to h1; games 4 and 6 (mate after a refusal) shade nothing. |
| Introduction | (no text) | The colour of the mated king's square is not explained. |
| Introduction | "A green ring marks the approach or waiting target only when that rule uses it." | The ring always marks the king approach square, also in 2.R7/2.F7 where the rook makes the waiting move to another square. The rook's waiting squares are never ringed. |
| Overview, picture 2 | "Black is down to one rank behind the rook." | The depth of that rank cage is 2, because depth counts the rook's rank. A reader may take "one rank" for the depth. |
| Subtitle | "Build a fence. Keep it." | The refusal manoeuvre gives the half cage up. The same page says so further down. |
| Game 1, move 1 | "the only rank fence between the kings" | "Fence" is used here for a rank the rook could move to, not for an existing fence. The statement about the position is true. |

Grok proposes wording for the first and the third row.

**Coverage.** Shown: every rule and every manoeuvre step; phase zero, also
ahead of an existing file cage; phase one with 1.4; all rank and file rules;
both results of the mate-trap check in both directions; the interior
opposition check. Missing or shown only as an unnamed alternative, most
important first; all positions and lines were replayed on the author's
graph, with the rule of each White move, and all agree:

1. The longest defence. A start with 37 moves is White king a1, rook a3,
   Black king c2; Grok gives the complete line.
2. A start where both playing directions exist: White king a1, rook b2,
   Black king c3 permits Rh2 (2.R3, rank play) or Rb8 (2.F3, file play).
3. Tied moves inside one rule. Game 1, move 1 also permits Ra5 and Rh5
   (1.2) and move 2 also Ra8 (1.3); game 2, move 1 also permits Re1 and Re8
   and move 2 also Rh1. The captions name only the move played. Two more
   positions: White king c4, rook d1, Black king a6 permits Rd5 and Rb1
   (1.1); White king c1, rook b3, Black king e2 permits Ra3, Rb8 and Rh3
   (1.2).
4. Phase zero, step 2, when the farther square is off the board: White king
   c1, rook h2, Black king a1, 1. Rh3 Ka2 2. Rg3 Ka1 3. Ra3#.
5. A square that 1.1 uses although Black attacks it, because our king
   guards it: White king b1, rook h1, Black king d2, Rc1.

Items 1, 3 and 5 repeat open coverage points of the first run. Its fourth
point, an opposition check that is not mate, is shown since 2026-11-17.

**Explanation.** Grok found no place where companion and instructions
explain a rule differently, and every illustrated move is one the
instructions permit.

## For Daniel's decision

The review itself changed nothing. No finding concerns the playing
instructions.

Already decided on 2026-11-17, after Gemini's review: the captions of the
corner moves in games 1 and 2 stay as they are. That covers the tied 1.3
moves of point 3.

Approved by Daniel on 2026-11-17 and made in the companion: the legend now
says "In a mating diagram Black's king stands on the rook's rank or file, so
there is no half cage; any pale squares are that rank or file." and "A green
ring marks the king approach square when the illustrated rule uses it."; the
second overview caption reads "The rank cage is down to depth two: the rook's
rank and rank 1." The paper draft's caption of the same picture (Figure 1)
says "the rank cage is down to depth two, the rook's rank and rank 1". The
pictures and games are unchanged.

Still open for the companion: the colour of the mated king's square, and
which of the five coverage points to draw.

## Frozen outputs

Outside the repository, in `/Users/claudecode/review-high-level/`:
`packets/krk-half-2026-11-17/` (packet and manifest),
`krk-half-2026-11-17/pre-run-check.txt`, `krk-half-2026-11-17/grok/frozen/`
(workspace with Grok's program `krk_half.py`, the two result files and four
reports, Grok's session, the run stream and `SHA256SUMS`) and
`krk-half-2026-11-17/grok/comparison.json` (`bdd9930a…1152`).
