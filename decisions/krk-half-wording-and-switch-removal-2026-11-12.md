# KRK half-board: wording changes and removal of the rank/file switch — 2026-11-12

Daniel decided these points on 2026-11-12, in reply to the wording points of
Grok's independent review. His answer to the proposed wordings: "adopt all as
such". He then extended the exit-state and approach-square wording to the
other methods ("Yes, adopt all"). No move of any method changes.

## King approach square

Finding: "on our king's side" did not say where our king must stand for the
square to be defined. New wording, rank play first:

> **King approach square.** For rank play: defined only when Black is on a
> rank immediately next to the rook's rank. It lies on the rank immediately
> next to the rook's rank on the other side, a knight's move from the black
> king, towards file h if Black is on files a-d, or towards file a if Black
> is on files e-h.
>
> For file play: defined only when Black is on a file immediately next to the
> rook's file. It lies on the file immediately next to the rook's file on the
> other side, a knight's move from the black king, towards rank 8 if Black is
> on ranks 1-4, or towards rank 1 if Black is on ranks 5-8.

Example: rook a6 and Black's king c7 give d5. Whenever a rank cage exists,
our king's side of the rook's rank is the side Black is not on, so the square
is the same as before.

Daniel then adopted the same wording for the KQK half-board, with "queen"
in place of "rook"; the glossary keeps one shared entry. On the full graphs,
in every king-approach move Black is next to the piece's line and our king is
on the other side: 50,304 moves of KRK half-board 2.R6/2.F6 and 43,856 moves
of KQK half-board 2.R7/2.F7. The square is therefore the same as before.

## Exit state

Finding: "or at mate" could be read as permission for any rule to end the
game. New wording:

> **Exit state** describes the position in which a phase is left: the
> position after Black's reply to the phase's last White move. A phase that
> can end the game says so in its exit state. It adds no check for the
> player.

Daniel adopted this sentence for all six methods. It replaces a first
version for the KRK half-board alone ("Where a phase ends the game, its exit
state is mate"), adopted earlier the same day.

He also decided: use **checkmate** for every phase exit state, because it
names the exact outcome and gives all methods the same wording. "Mate" stays
in established chess phrases such as "mate in two" and in rule names such as
Check with mate trap.

Exit-state lines that changed:

| Method | Phase | Before | Now |
| --- | --- | --- | --- |
| KRK half-board | 0 | mate | checkmate |
| KRK half-board | 2 | mate | checkmate |
| KQK half-board | 2 | mate | checkmate |
| KQK quarter-board | 1 | a valid quarter cage | a valid quarter cage, or checkmate |
| KQK quarter-board | 2 | a smaller valid quarter cage | a smaller valid quarter cage, or checkmate |
| KQK Knight Follow | 1 | a valid quarter cage | a valid quarter cage, or checkmate |
| KQK Knight Follow | 2 | a smaller valid quarter cage | a smaller valid quarter cage, or checkmate |
| KQK Knight Push | 1 | a valid quarter cage | a valid quarter cage, or checkmate |
| KQK Knight Push | 2 | a smaller valid quarter cage | a smaller valid quarter cage, or checkmate |

The six additions follow from the new sentence: on the full graphs, phase one
of each of the three KQK methods has 72 exits at mate and phase two has 120.
KRK half-board phase one has none (408,424 exits after Black's reply).

[`tools/checks/exit_state_check.py`](../tools/checks/exit_state_check.py)
now fails a mate in a phase whose exit state does not name checkmate. As a
control, without the six additions it fails all three KQK methods with
exactly these 72 and 120 exits, and still passes the KRK half-board.

## Rule 1.1

Finding: the sentence "Then after any Black move, proceed to phase two" stood
apart from the condition it belongs to. New wording, in the form of the other
rules:

> **1.1 Half cage now.** If the rook can make a half cage by moving to a
> square that the black king does not attack or that our king guards, make
> the smallest rank cage or the smallest file cage such a move can make. If
> both can be made, either may be chosen, even when their depths differ -
> Then after any Black move, proceed to phase two.

A rook move changes only the rook's rank or its file. At most one move makes
the smallest rank cage and at most one makes the smallest file cage, so the
three cases and the sentence about ties are not needed.

## 2.R5/2.F5 renamed

**Mate trap check** becomes **Check with mate trap**. Daniel: the name says
what we do and begins like 2.R4/2.F4 Check in king opposition. Controller
labels: `2.R5(1) Check with mate trap`, `2.F5(1) Check with mate trap`.
Earlier records keep the old name.

## Rank/file switch dropped

The optional optimization, rules 2.R0 Switch to file play and 2.F0 Switch to
rank play, is no longer part of the instructions. Daniel: with the improved
method it is too much to include, and no longer such a clear improvement.

| Version | Longest line, White moves | Mean longest line |
| --- | ---: | ---: |
| Core | 37 | 18.143610705 |
| With the switch, without 2.R5/2.F5 | 31 | 16.770574534 |

Both figures are from the
[phase-zero measurement](krk-half-phase-zero-2026-11-12.md).

- The method document loses its Optional Optimization section, the six switch
  examples and the two examples titled "an equally small other half cage is
  not a switch". It mentions the variant under "Understanding the method".
  The example set has 32 games instead of 40.
- The controller keeps the switch as an experiment: `Play::optimized`,
  `--half-optimized`, labels 2.R0/2.F0. Retained evidence and its checkers
  depend on it.
- This settles Grok's point that the core text named 2.R0/2.F0.

## Not changed

- The illustrated companion and its build script still say that the optional
  switching rules are outside the guide.
- `paper/` is pinned to the 0.6.0 core.
- Grok's review of the candidate predates these changes.
