# The KRK Half-Board Method Book: high-level review

Reviewed commit: `1405aa5fc47dee85442525d17ec416ad271f2b08`
("Clarify check coverage in the KRK method book and add review notes").
Book: `output/pdf/krk-half-board-method-book.pdf`, 23 pages.
Runtime source identity: `f22ca3c8c77ccf8d` (`krk_daniel --half build-id`, macOS).
Reviewer: Claude, 2026-11-19; code-aware high-level review.
This is not an independent instruction-first review and does not count
towards the two independent AI reviews of the publication gate.

## The question

Daniel's goal: a player takes this book to an island, is all alone, and learns
the method without any help from outside. The playing instructions are the
basis and are known to work; the book is built on them. This review stays on
the high level: is something important overlooked, is something really not
good, are essential cases missing, is something weird?

## Verdict

**The content is complete and correct. The book is not yet an island book.**

- Every rule of the method is taught: phase zero, all four building rules, the
  choice of direction, all seven rank rules, and file play with its own
  instructions and a complete game. No essential case is missing.
- Every position, move and reply claim I checked agrees with the program.
- A reader learns *what* to play in each situation. Four things a lone reader
  needs are missing: the reason for the knight's-move square, a way to check
  and recover on their own, one case where the order of the actions matters,
  and one ordinary check inside a game. Several places also need a computer,
  the repository or the formal instructions to be understood.

## What I checked

- I read the PDF page by page as a player, before comparing anything.
- 40 taught White decisions against the program, each with the complete set of
  permitted moves: all agree, including every "also permitted" move.
- 12 claims about Black's replies ("only reply", "every legal reply"): all true.
- Both complete games (pages 8–10 and 21–23) are the program's longest line
  from their starting positions; the variations are correct.
- "Four White moves, including the build, is the maximum" (page 13): true over
  all 175,168 starts.
- The checker is `krk_half_method_book_positions.py` beside this review. Its
  positions were read off the PDF pages by hand.

No automated project check reads the book or its two PGN files. The companion
check looks only for files named `*-illustrated-*.pgn`. The book is correct
today because it was written carefully, not because something guards it.

## Where each rule is taught

| Rule | Page | Shown in the main game |
| --- | --- | --- |
| Phase zero, 0.1 and 0.2 | 14, exercise F | no (separate lesson) |
| 1.1 build, also on a guarded square | 11, 12, 13 | no (separate chapter) |
| 1.2 king-free edge line | 12, exercise C | no |
| 1.3 corner, 1.4 other corner | 12, 13 | no |
| Choice of direction | 11 | no |
| 2.R1 tighten | 4, exercise A | move 6 |
| 2.R2 tightening square attacked | 4 | move 3 |
| 2.R3 evade | 4 | move 9 |
| 2.R4 check in opposition | 2, 3, exercise D | move 13, as mate only |
| 2.R5 check with mate trap | 6, 7, exercise E | move 1 |
| 2.R6 king approach | 5 | moves 2, 5, 7, 8, 10, 12 |
| 2.R7 rook waiting move | 5 | moves 4, 11 |
| File play | 15, 20–23, exercise B | appendix game |

## Findings on the high level

### H1. The book never says why the king goes to the knight's-move square

Page 5 teaches how to find the square and how to step towards it. It does not
say what the square is for. This is the idea that drives the whole method,
and it is the first thing a lone reader will ask.

The reason fits on one page. Rank play, White king d4, rook h5, Black king c6,
Black to move (page 5, after Kd4). Black has five replies:

| Black plays | What it is | White answers |
| --- | --- | --- |
| ...Kd6 | steps in front of our king: opposition | Rh6+, the check of page 2 |
| ...Kc7, ...Kb7 or ...Kd7 | gives up a rank | Rh6, tightening |
| ...Kb6 | runs along the fence towards the a-file | Kc4, the new target |

After ...Kb6 Kc4 Black is again to move: ...Kc6 is opposition (Rh6+), ...Ka6
meets the mate-trap check (Rh6+), and every other move gives up a rank (Rh6).
So from the target square Black can only step into the check, give up a rank,
or run towards the nearer side edge, where the board ends. The short leg
points towards the centre so that our king stands on the centre side.

The same page should say why the rook waits when our king already stands on
the target (page 5, fourth diagram): it is our move, the king stands
perfectly, so the rook passes the move and Black must choose one of the
replies above. The book explains waiting only for the mate-trap finish
(page 7). The method document does not give this reason either.

### H2. Alone, the reader cannot check a game and has no way back after a mistake

Three things are missing here.

- **"Lost the thread? Start again."** The guarantee covers every legal
  position with White to move. So a reader who has made a wrong move, or has
  forgotten the chosen direction or is unsure in the middle of a three-move
  finish, can treat the position as a new game and begin at the top of the
  playing guide. The book says "from any legal starting position" (pages 1 and
  16) but never draws this conclusion. One honest limit belongs with it: a
  restart late in a long game can run into the fifty-move rule.
- **How to practise alone.** The book does not tell the reader to play both
  sides, with the playing guide open, and to try Black's most stubborn
  replies. Page 17 has six exercises, each a single decision. None asks the
  reader to play a game to mate.
- **A number to check against.** The program knows the longest game from
  every start. An exercise can say: "Play this out against yourself. If you
  followed the guide, mate comes on move 25 at the latest." That works on an
  island. Examples: page 12 start (White king c3, rook b3, Black king e2) 25
  moves; exercise C (White king f3, rook g3, Black king d2) 25; page 11, first
  diagram (White king c4, rook d1, Black king a6) 15; the main game 13.

### H3. The order of the seven actions is stated but never shown to matter

Page 16 says "Use the first action that applies." No example shows a position
where two actions seem to apply and the order decides. A player who knows the
opposition check will give it at sight.

Example from the main game, rank play: after 2. Ke5, suppose Black plays
2...Ke7. White king e5, rook d6, Black king e7. The kings are in opposition,
but Rd7+ loses the rook to ...Kxd7. Action 3 comes first: the rook is
attacked, so Ra6. In rank play the method reaches 668 positions with the kings
in opposition; in 164 of them the check would lose the rook and the rook
evades first. One diagram with this position would show why the list is a
list. It also gives the reader a way to remember it: rook first (actions
1–3), then the checks (4–5), then the king (6–7).

### H4. The ordinary opposition check never appears inside a game

The main game opens with the mate-trap check, and Black, defending as long as
possible, never steps into opposition. The check that wins a rank is taught
on page 2 as a single picture and then appears in the games only as mate. In
the positions the method reaches, the opposition check that is not mate is
five times as frequent as the mating one (1,680 against 328 decisions, rank
and file play together), and the mate-trap check is the rarest action (880
decisions).

A one-move variation repairs this without a new game. Rank play, after
5. Kd5: White king d5, rook h6, Black king c7. If Black plays 5...Kd7, the
kings are in opposition, 6. Rh7+ wins the seventh rank, and after 6...Ke8
7. Kd6 the main line is reached again at move 7.

### H5. Several places need a computer, the repository or the formal instructions

- **Rule tags.** Captions carry small tags such as 2.R6, 1.3 and 2.F2, and
  page 19 says "The braces identify White's rules." The book never explains
  these numbers. The playing guide on page 16 numbers its actions 1–7 and
  gives the building steps no numbers. Either explain the tags once in the
  legend on page 2 ("2.R6 is action 6 in rank play") or number the guide the
  same way.
- **Page 19.** The longest defence is printed as a PGN file with header tags,
  a FEN line and "copy the PGN starting at the Event line". On paper the
  reader needs the starting position in words and a clean move list.
- **"A fresh fifty-move count" (page 2), "a zero starting halfmove clock"
  (page 19).** Say it plainly: the longest game takes 37 of our moves, so the
  fifty-move rule cannot save Black when we follow the method from the start.
- **The title.** "KRK" and "half-board" are never explained.
- **Stalemate** is named on pages 13, 14 and 18 but never said to be a draw
  with no legal move for Black.

### H6. One thing has several names, and "check" has two meanings

A reader with nobody to ask needs one word per thing.

| Thing | Words used |
| --- | --- |
| The rook's line and Black's side of it | fence, cage, rank cage, file cage |
| The king's goal | king approach square, approach square, target |
| Reducing the cage | tighten, take room, bring the fence forward, shrink |
| Rook attacked | evade, escape, "the escape rule" (page 15) |
| Where the rook slides | far edge, far end, edge farthest from Black |

"Fence" for the rook's line and "cage" for Black's side are both useful, but
the book should say once that these are two words for two things and then
keep them. "After the corner check" (page 11) and "After the opening check"
(page 16) mean looking for the corner pattern; in a chess book they read as a
checking move.

### H7. There is no page that tells the reader how to use the book

The book starts with the idea at once, which is good. It does not say who it
is for, what the reader must already know (how king and rook move, check,
mate, stalemate, the names of the squares), whether a board is needed, and in
which order to work: lessons, main game, building, playing guide, exercises.
Daniel's island goal belongs on such a page; it tells the reader what the
book promises.

## Smaller points found on the way

These are details, listed so they are not lost.

- **Page 14, first diagram, and answer F on page 18.** "Rb2 would take Black's
  last square without checking" is not what happens. With White king a3, rook
  b6 and Black king a1, Black already has no move: the rook covers b1. It is
  our turn, and every quiet move that leaves b1 covered is stalemate. The
  first rook move opens b1.
- **Page 4.** The rook does not always reach the rank next to Black. In 6,384
  of 41,364 tightening decisions it stops earlier because the next square is
  attacked. The guide's wording covers this; no picture shows it.
- **Page 16, action 5.** "Look for c against a/b" does not say which king is
  ours. Page 6 says it correctly.
- **Page 3.** The box sends the reader to three later chapters before any of
  them is explained.

## What is good and should stay

- The opening: one check explained square by square, then the same check as
  mate.
- Yellow coverage with outlined escape squares; Black's replies on their own
  board.
- The building chapter with one starting position and three different
  continuations.
- The direction choice shown twice from the same position (page 11).
- File play written out with its own instructions and game.
- The playing guide on one page.

## For Daniel's decision

Nothing in the book was changed by this review. H1 to H4 add content; H5 to
H7 are wording and structure. None of them changes the method.
