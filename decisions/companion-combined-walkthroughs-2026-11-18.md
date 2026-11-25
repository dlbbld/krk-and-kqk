# Combined companion walkthroughs — 2026-11-18

Daniel requested complete examples that show related techniques in the same
game, rather than only in separate short cases. Both additions are the first
game in their respective companion, with every White move illustrated and
labelled by its selecting rule. No playing instruction or controller changed.

## KRK half-board

The [new game](../docs/methods/examples/krk-half-illustrated-both-checks.pgn)
starts with White Ka2/Rd5 against Black Kb6. A rank cage already exists.

`1.Kb3 Ka6 2.Kb4 Kb6 3.Rd6+ Kb7 4.Kc5 Ka7 5.Rd7+ Ka6 6.Rh7 Ka5 7.Ra7#`

- Moves 1–2 show diagonal, then straight king approach. The approach square
  is recomputed each turn: c4 before 1.Kb3, then b4 before 2.Kb4.
- Move 3 is the opposition check. Every legal Black reply goes from rank 6
  to rank 7; the selected reply reduces the rank cage from depth four to three.
- Move 5 is the mate-trap check. The main line shows Black refusing the
  retreat, followed by the prescribed rook waiting move and file mate.
- At the same position, the PGN contains the complete retreat variation
  `5...Ka8 6.Kb6 Kb8 7.Rd8#`. The move-5 caption explains that 5...Ka8 or
  5...Kb8 keeps a smaller, depth-two rank cage. Thus both responses to this
  checking technique are explained within the one game.

## KQK Knight Follow

The [new game](../docs/methods/examples/kqk-knight-follow-illustrated-diagonal-straight.pgn)
starts with White Kc3/Qf3 against Black Kb8.

`1.Qe4 Ka7 2.Qc6 Kb8 3.Qd7 Ka8 4.Kb4 Kb8 5.Kb5 Ka8 6.Kb6 Kb8 7.Qb7#`

The game builds a cage, shrinks once and follows to the queen cage lock square.
Its final king route is **c3–b4–b5–b6**: one diagonal step, then two straight
steps on the b-file. The queen remains on d7 and the support mating square
remains b6, shown by the green ring throughout the approach.

## Sources and verification

The examples were selected from the retained production graphs associated
with the completed Gemini reviews, then replayed against current production
controllers and python-chess. Their PGNs pin committed production source
`839bd9e890904df82950846ddcc687893f60fdd5`, runtime identity
`f22ca3c8c77ccf8d`. These are selected illustrative replies, not new longest-line
measurements or claims of optimal defence.

The [focused feature checker](../tools/checks/companion_walkthrough_features.py)
checks both complete KRK branches and the Knight Follow line: 21 White moves
and their rule labels agree with the current stateful controllers. It checks
the required directional changes, every legal retreat after the opposition
check, the two mate-trap continuations, legal moves, mate and draw history.
Its [result](evidence/companion-combined-walkthroughs-2026-11-18/features.json)
records the PGN hashes and source identity.

The existing illustrated-game checker also passed for all 51 main lines:
440 White moves, complete rule/step coverage and rejection of an intentionally
false rule label. Its [result](evidence/companion-combined-walkthroughs-2026-11-18/all-games.json)
is retained. Execution used Ubuntu/WSL with the current library; no native
Windows executable validation is claimed.

Both companion PDFs and Markdown copies were rebuilt and their new pages
visually inspected. Existing overview diagrams remain from the former first
games, now Game 2; the companions and paper captions identify that numbering.
The paper reading copy was rebuilt. Earlier examples remain available.

## Update, 2026-11-23

Knight Follow's support mating square changed on 2026-11-23; see the
[adoption record](kqk-knight-follow-support-square-2026-11-23.md). To keep
one diagonal step followed by two straight steps, the Knight Follow game now
starts with White Kd3/Qf3 against Black Kb8:

`1.Qe4 Ka7 2.Qc6 Kb8 3.Qd7 Ka8 4.Kc4 Kb8 5.Kc5 Ka8 6.Kc6 Kb8 7.Qb7#`

Its king route is d3-c4-c5-c6 and the support mating square is c6. The KRK
half-board game is unchanged apart from its source pin. The text and
evidence above describe the games as they were on the date of this record.
