# Companion cage construction and visual emphasis - 2026-11-18

Daniel requested complete examples that show the preparatory work before the
first cage, with file play obtained by transposing the rank game. This replaces
the twelve-move half-board examples recorded earlier on the same date.
No playing instruction or production controller changes.

## Half-board

The [rank game](../docs/methods/examples/krk-half-illustrated-complete-rank.pgn)
starts with White Kc3/Rc2 and Black Kc5. The rook reaches a king-free edge line
with 1.Rc1, reaches the corner with 2.Ra1, and builds a depth-five cage with
3.Ra4. There is no half cage during the first two moves and replies.

The fourteen-move main line shows all seven rank-play rules. The opposition
check on move 5 shrinks the cage; the first two king approaches, on moves 6
and 9, are diagonal then straight. At 12.Rh7+, the refusal variation
12...Ka6 13.Rg7 Ka5 14.Ra7# is illustrated before the main line resumes with
12...Ka8 13.Kb6 Kb8 14.Rh8#. Both branches end in mate. The
[file game](../docs/methods/examples/krk-half-illustrated-complete-file.pgn)
transposes every position, move and rule, including the variation.

## Quarter-board

The [rank game](../docs/methods/examples/krk-quarter-illustrated-complete-rank.pgn)
starts with White Kd5/Rf6 and Black Ke3, unconnected and without a quarter cage.
1.Rd6 connects without forming a cage; 2.Rc6 steps the rook off the shared
file, still without a cage; 3.Rc4 builds a 24-square cage with corner h1.
Areas include the rook boundaries, as in the method's definition.

After 4.Kc5 Ke3, move 5.Rd4 directly shrinks the valid cage from 24 to 20
squares while our king stays on c5. This illustrates rule 3.1 after Black
moves away, without a king-to-shrink-target move. Moves 7-8 and 9-10 show
the two-move king-and-rook shrinking manoeuvre. All four phase-three rules
and all four rules for the selected phase-four direction occur. The rook
remains guarded after connection at every position before the final mate.
The game ends with 17.Rf3 Kh1 18.Rf1#. The
[file game](../docs/methods/examples/krk-quarter-illustrated-complete-file.pgn)
is its exact transpose, also eighteen White moves.

In the phase-four diagrams, both fixed cage lock squares have deep-red rings
(`#9b1c31`), distinct from the earlier green shrink-target ring. Phase five's
final two diagrams have no target rings, emphasizing the finishing manoeuvre.

## Player-facing presentation

Daniel requested removing the rule maps: these are coverage checklists for
verification, not teaching material for the player. The three current Markdown
companions and PDFs omit them; the checking tools retain coverage information.
The three frozen companions are unchanged. The explanation of parenthesized
manoeuvre steps and the artwork credits remain available in the reading copies.

The manuscript keeps its retained example and diagrams; its captions now call
it a retained rank-play example rather than an entry case in the current
companion. There is no method or evidence claim change.

## Verification and reproducibility

The exact examples, checkers and rendered documents are committed in
`2ee95d41527283698e93cbacbce84196ec79ee49`. The four PGNs identify production
source commit `d4e7626abde8d8d2a0d09d5213c85c7a88d1bc6d`, whose runtime source
identity remains `f22ca3c8c77ccf8d`. No production source was edited. The
[manifest](evidence/companion-cage-construction-2026-11-18/manifest.json)
records the committed checkers' hashes (Git blob bytes, LF) and evidence hashes.
The identities were checked before retaining these results. Execution used
Ubuntu through WSL; no native Windows Rust-executable validation is claimed.

- [Half-board feature check](evidence/companion-cage-construction-2026-11-18/half-features.json):
  four complete branches, 56 White choices and rule labels; cage construction,
  all seven rules, checking outcomes, approach-square captions, king routes,
  exact transposition, legal mates and no repetition or fifty-move draw.
- [Quarter-board feature check](evidence/companion-cage-construction-2026-11-18/quarter-features.json):
  two games, 36 White choices and rule labels; connection before construction,
  the 24-square cage, direct shrink without moving the king, reduction and
  preparation coverage, continued rook guard and exact transposition.
- [All retained examples](evidence/companion-cage-construction-2026-11-18/all-games.json):
  55 main lines, 504 White choices, all legal mates without draw-history
  termination; current stateful-controller replay and the false-label negative
  control pass. These checks concern selected examples, not new exhaustive
  measurements of the methods.

The final half-board, quarter-board and Knight Follow PDFs have 11, 14 and
12 pages respectively. All companion pages were rendered and visually checked;
the final footer and notation adjustments were checked again. Both quarter-board
orientations have two red rings in each phase-four diagram and no target rings
in the final two diagrams. No current companion contains a rule-map section.
The 25-page manuscript builds without TeX warnings; only pages 5, 9 and 10
change visually, and all three were inspected. The document dependency gate
and whitespace checks pass.
