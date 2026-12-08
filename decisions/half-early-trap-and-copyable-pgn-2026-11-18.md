# Earlier half-board mate trap and copyable PGNs - 2026-11-18

Daniel requested moving the mate-trap check earlier in the complete half-board
game. The previous example gave mate two White moves later whether Black
refused or retreated, obscuring the trap's value. He also requested complete,
copyable PGNs for every longest-defence section, with starting positions and
rule identifiers in curly-brace comments.

## Revised half-board examples

The [rank game](../docs/methods/examples/krk-half-illustrated-complete-rank.pgn)
keeps the start White Kc3/Rc2 against Black Kc5 and the three-move construction:
1.Rc1, 2.Ra1, 3.Ra4. The early trap is now 5.Rh5+ from a depth-five cage.

- Refusal: `5...Ka4 6.Rg5 Ka3 7.Ra5#`.
- Retreat: `5...Kc6 6.Kd4 Kd6 7.Rh6+ Ke7 8.Kd5 Kf8 9.Rh7 Ke8
  10.Kd6 Kf8 11.Ke6 Kg8 12.Ra7 Kh8 13.Kf6 Kg8 14.Rb7 Kf8 15.Rb8#`.

Retreat leaves a depth-four cage. The non-mating opposition check follows on
move 7, and the illustrated line needs ten White moves after the trap check;
the refusal needs only two. This compares these selected continuations, not
optimal defence or every possible retreat. The refusal variation is shown
first, followed by the retreating main line. Both games still demonstrate all
seven phase-two rules and diagonal-then-straight first king approaches.
The [file game](../docs/methods/examples/krk-half-illustrated-complete-file.pgn)
is the exact transpose, including the variation and all positions.

This supersedes the fourteen-move examples in the earlier
[construction record](companion-cage-construction-2026-11-18.md), whose cited
snapshot and results remain unchanged. The phase-zero presentation remains.
No playing instruction or production source changed.

## Importable longest-defence games

All three existing longest-defence sections now contain complete PGNs in both
Markdown and PDF: the 37-move half-board game, the 36-move quarter-board game,
and the 32-move Knight Follow game. Each includes the standard game headers,
SetUp/FEN starting position, result, and every White rule identifier as a
comment, such as `{ 2.R4 }`. The linked fully annotated original PGNs remain.

The [export checker](https://github.com/dlbbld/krk-and-kqk/blob/420d115cd15bc86bf91ab47723e9a23007d76489/tools/checks/longest_pgn_exports.py) parses the actual
Markdown code blocks and text extracted from the PDFs. It requires the same
starting FEN, complete move sequence, White rule comments, result and final
checkmate as the original PGN. This verifies importable syntax and preserved
content; no particular chess application's clipboard interface was tested.

## Source identity and checks

The exact revised examples, builder and checkers are committed in
`420d115cd15bc86bf91ab47723e9a23007d76489`. The new half-board PGNs pin production
source `cb4acc70db926de1c42f19362f6a551535bcc013`, runtime identity
`f22ca3c8c77ccf8d`. Source identity was checked at recording time. The
[manifest](evidence/half-early-trap-and-copyable-pgn-2026-11-18/manifest.json)
records checker Git-blob hashes (LF) and result hashes.

- [Half-board feature check](evidence/half-early-trap-and-copyable-pgn-2026-11-18/half-features.json):
  all four complete branches, 44 White choices and their rule labels, early
  trap depth, the two-versus-ten continuation lengths, later opposition check,
  all seven rules, approach-square captions and exact rank/file transposition.
- [All retained games](evidence/half-early-trap-and-copyable-pgn-2026-11-18/all-games.json):
  57 main lines and 525 White choices pass stateful-controller replay, independent
  chess legality, final mate and draw-history checks. The false-label control
  is rejected. Controller execution used Ubuntu/WSL.
- [PGN copy check](evidence/half-early-trap-and-copyable-pgn-2026-11-18/pgn-roundtrip.json):
  both Markdown and PDF copy text pass for all three longest games.

The half-board companion is fourteen pages, with the earlier trap variation
and its return to the main line visually checked. The quarter-board and Knight
Follow companions retain fourteen and eight pages; only their longest-defence
pages change visually. All three final PGN pages were rendered and inspected.
The document dependency gate and whitespace checks pass.
