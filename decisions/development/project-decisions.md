# Project decision log

Standing direction from Daniel, recorded on 2026-10-07. Until 2026-11-26 this
log was the file `PROJECT_DNA.md`; records that name `PROJECT_DNA.md` for a
detailed decision mean this log. The short [project direction](../../PROJECT_DNA.md)
now carries the standing summary.

KQK half-board, KQK quarter-board and KQK Knight Push were removed from the
repository on 2026-11-30. Their decisions stay in this log as history. The
records those entries cite were removed with the methods and are named here
without a link; they are kept in
[release 0.8.0](https://github.com/dlbbld/krk-and-kqk/tree/0.8.0).

Review reports older than the round before the current independent AI reviews
were removed on 2026-12-04. Entries that cite them name the file without a
link; the [removal record](../superseded-review-rounds-removed-2026-12-04.md)
says where each one can still be read.

## KBBK direct six and turning the pair, 2026-12-22

Daniel pointed out that **1.Be4 Kh5 2.Be5 Kh6** already holds Black
in six squares. Playing Bd4 and Bd5 would give Black twelve. He approved
[the direct six](../kbbk-six-square-entry-2026-12-22.md) in all views.
Recognize the pair after Black replies, even with our king in the cage.
Prefer completing the six with one bishop move, then preparing it if
every reply stays in those six and allows completion next move. After
the king approach in 2.1 go straight to phase three.

Daniel then approved turning two central bishops to hold twelve with
one safe move before clearing a diagonal with the king. With Kb2,
Be4 and Be5 against a king leaving e7, play Bd5 against Kd7 and Bd4
against Ke6 or Kf7. Both priorities precede 1.2. The 768 corner entries
now take up to eight bishop moves to form the pair and still mate by
move thirty. The bishop-only requirement remains open outside corners.

## KBBK bishop-only setup, 2026-12-22

Daniel clarified the objective after seeing the 32-move game beginning
1.Kb1. Phase zero is a separate short finish to avoid stalemate and mate.
During phase one White must use the bishops alone to establish the
central pair. Our king stays where it started until the pair is in place.
Black is free to make any legal reply.

Daniel clarified that this constraint applies to the current stage of
development. First establish how far the bishops can get alone. A line
that uses a phase-one king move is invalid even if the controller offers
it and the line ends in mate. When the rules cannot continue with bishops
alone, stop the line and report **METHOD INCOMPLETE**. This also applies
when selecting a longest game. If a bishop-only solution is impossible,
show Daniel the position and explain why. He may approve a king move
later for specific circumstances. Even a king on d4 blocking a central
square gives no automatic permission to move it.

Test the method first. If it fails, determine whether *any* bishop-only
strategy works and tell Daniel. Show the position, the conflict and the
best available evidence. Distinguish inability to find a practical rule
from proof that White cannot force the pair. Record early bishop mates
separately. Never introduce a king move to close a gap without his explicit
agreement.

Daniel approved [1.Bc5 before 1.8](../kbbk-bishop-only-2026-12-22.md)
with Ka1, Bb3, Bg1 against Ke4, including rotations and reflections.
He then extended [rule 1.7a to Bc5 or Bd6](../kbbk-corner-entry-2026-12-22.md).
If no earlier rule applies, our king is in a corner and Black is in
the centre, turn the board to put Black on e4. Only one bishop move
to c5 or d6 is available. In that version the bishops formed the pair
within seven moves in all 768 such starts and White mated within thirty.

Whenever our king starts in a corner, it stays there until the pair
is ready or a bishop gives mate. Elsewhere the draft still permits
king moves under 1.2, 1.8 and 1.9, and a king can deliver mate under
1.1. The 32-move result leaves this [work open](../../TASKS.md#kbbk-bishop-only-setup).

## KBBK entry squares, 2026-12-22

Daniel proposed securing a long diagonal before trying to occupy
the centre. He approved the [change to rule 1.6](../kbbk-entry-squares-2026-12-22.md)
after testing 1.Ba6 in the previous longest game. If neither bishop
occupies a central square, prefer an entry at least three king steps
from Black, favouring a central entry within that group. With a bishop
already central or no such entry available, keep the earlier priorities.
Rule 1.4 still takes a safe immediate entry before 1.6. The rest of
phase one, phase zero and phases two to four stay as approved.

## KBBK phase zero, 2026-12-22

Daniel supplied a five-move finish starting with Ba3 and approved
[phase zero](../kbbk-phase-zero-2026-12-22.md) for the 96 starts in
which every winning first move takes a bishop off its long diagonal.
Check the picture at the start. Insert Be4 when the second bishop is
on c2, leaving b3 for the king. Then step towards a8, play Kb3 and give
the two checks in the order Black allows. The positions with our king
on c3 remain in phase one. Keep the other four phases and leave KBBK
method book work on hold.

## KBBK long diagonals, 2026-12-22

Daniel adopted the [32-move opening](../kbbk-long-diagonals-2026-12-22.md)
after examining the earlier longest game. Use the long diagonals to
reach the centre. A king in a corner may stay there. Allow either safe
entry or target placement, prefer a retreat on the same diagonal, and
aim at a central entry before looking farther out. When both bishops are
on the long diagonals and their targets are unavailable, try the bishop
rescue before the central check. Retain phases two to four and Jerry's
three demonstrations unchanged. KBBK remains in development. Daniel
reaffirmed that method book work must wait for his explicit approval.

## KBBK Central Pair with cages, 2026-12-22

Daniel requested the plan in Jerry's [Checkmate with Two Bishops](https://youtu.be/uimbIq9h_7A)
and supplied a transcript and game tree. He approved the [33-move version](../kbbk-cages-2026-12-22.md)
after an isolated experiment. Occupy the centre, bring the king up and
reduce the cage from twelve squares to six. If Black escapes on the second
shift, follow towards the corner. Otherwise walk the king around the pair
while Black alternates between two squares.

Approval includes the priorities for blocked starts, the crossing to d5
and e5 against an early escape, the king waits, the bishop order and the
finish from b6. Retain all three demonstrated mating lines. The development
scope and the instruction to leave method book work alone remain in force.

## Two bishops against a lone king, 2026-12-21

Daniel requested standalone development of KBBK, a king and two bishops on
opposite colours against a lone king. Aim for a procedure that a player can
follow on the board and that mates within 50 White moves. Give it its own
code, controller and instructions. He expects the method to change and
forbids work on a KBBK method book until he explicitly gives the go-ahead.

Daniel adopted the simplified [Central Pair procedure](../../docs/methods/kbbk-central-pair-method.md)
after checking a separate experiment. The king changes sides once for either
corner start. Both bishops use one direction rule on the advance. This first
simplification changed the maximum from [47](../kbbk-central-pair-2026-12-21.md)
to [50 White moves](../kbbk-single-step-2026-12-21.md).

Daniel then found 28.Bd7 in the 50-move game, forcing mate on move 31.
He approved replacing phase five with the [direct corner finish](../kbbk-direct-finish-2026-12-21.md)
and retaining phases one to four. Play towards the nearer corner, choosing
the king's side for a central pair. That version had a maximum of 38 White moves.
KBBK remains separate from the three article methods. The release scope
is unchanged.

## Remove the unadopted experiments from the controller, 2026-12-07

Daniel decided to remove the unadopted experiments from the controller
instead of describing in the paper which source files the runtime source
identity covers. The six quarter-board experiments (final-rank pattern,
last-rank chase, half-board finish, fixed rank or file play,
forced-opposition mate, edge-opposition finish) were compiled in but lay
outside the identity; the half-board one-strip experiment lay inside it.
All seven were removed with their command-line selectors and the one-strip
executable and measuring tool. Every compiled Rust source file now belongs
to the runtime source identity, `dfb8de021c2f3b69`. The three method files are
unchanged. The experiment records stay in `decisions/`; the removed code is
byte-identical in [release 0.8.0](https://github.com/dlbbld/krk-and-kqk/tree/0.8.0).

## Share review handoffs on GitHub, 2026-12-07

Daniel asked that review briefs and other materials prepared for Claude Code
be committed and pushed to the active development branch. The shared branch
makes the handoff available from the iMac. Current review briefs belong in
`review-process/review/`.

## Order of the methods in the paper, 2026-12-06

Daniel confirmed the order KRK half-board, KRK quarter-board, KQK Knight
Follow. Use it wherever the paper presents the methods together, including
across paragraphs in Related work. The bibliography follows the selected
citation style. With BibTeX `plain`, the 2011 Wikibooks king-and-queen lesson
comes before the 2012 king-and-rook lesson because both have the same author.

## Starting-phase wording and method-book copyright placement, 2026-12-06

Daniel approved “Start with phase zero” for KRK half-board and KQK Knight
Follow. The first phase listed in each method is phase zero, and both
independent reviewers checked it first. Naming it removes the reading in
which a player starts at Phase one. Daniel also approved “Start with phase
one” for KRK quarter-board, whose reviewers both started there. The
[candidate record](../readiness-1.0.0-2026-12-06.md#reviewed-playing-instructions)
records the exact text change and its relation to the frozen reviews.

Daniel approved placing the copyright notice at the bottom of the first
printed page of each method book and after the table of contents in the HTML
editions. The full CC BY 4.0 licence and the artwork notices remain at the
back of each book.

## Reader-facing methods, 2026-12-05

Daniel made presentation of the finished methods the primary editorial
objective for the paper and method books. Readers need the actual rules,
examples, rationale on the board, scope, limitations and supporting
verification. The choice of rules does not imply that another procedure
could not work. Keep the development path, including discarded alternatives,
old releases and findings on superseded texts, in the repository records.
For example, say briefly that the instructions underwent repeated review,
and publish the independent comparisons against the instructions in the
appendices. Readers may benefit from knowing the extent of the effort.
Specific review dates and intermediate findings belong in the project
records. The November rule-attribution discrepancy belongs in
the review record for the text to which it applied.

Apply this distinction both while drafting and during manuscript review.
Describe any limitation that affects a published claim directly where that
claim is made. Give readers the source and evidence needed to check it.

## Final check of the tagged GitHub release, 2026-12-05

Daniel enabled GitHub release immutability and asked for a final check by
both Codex and Claude Code. Once the tag exists, the two reviewers can test
the published tag links and compare the actual draft attachments with the
verified files. Both give their verdicts before the draft is published and
its tag and assets are locked. The [release procedure](../../RELEASING.md#publish)
sets out the order.

## Licences, 2026-12-05

Daniel chose two licences for the repository before release 1.0.0, on
Codex's recommendation for the split.

- **Software: GPL-3.0-only.** The Rust programs, the Python tools and
  checkers, the tests and the Lean proofs.
- **Written material: CC BY 4.0.** The paper, the method instructions, the
  method books, the example games, the diagrams and the other documents. A
  chess teacher may share or translate a chapter, also commercially, with
  credit, a link to the licence and a note of any changes.
- **Material by others keeps its own terms.** The chess pieces in the
  diagrams are by Colin M. L. Burnett, from python-chess, under the GFDL,
  BSD and GPL licences.

The [licence notice](../../LICENSE) states the split, and the package
declares `GPL-3.0-only`. The source files carry no licence header: a header
would change the runtime source identity that the reviews and the pinned
games cite. For a Zenodo deposit of the repository list both licences; for
the paper alone, CC BY 4.0.

## Tips and the verification box in the method books, 2026-12-04

Daniel decided that **The playing instructions** in each method book are the
playing instructions and nothing else: a reference without tips or
explanation boxes. Advice and explanation belong where the book explains.

In all three books **Tip · If you spot a mate** follows the opening key’s
explanation of the Tip icon in **How to read the explanations**, the first
section after the contents. Readers then see the four example positions and
**How this is organized**. End that explanation of the phases with
**Tip · If you miss a step**. After the formal **Definitions**, place
**How it works · How do we know the method gives mate?** before the first illustrated chapter. Put the formal explanation of (*) immediately before its phase heading. Each
stands once. In **The playing instructions**, the first phase immediately
follows the chapter title. Half-board and Knight Follow start with phase zero.
Quarter-board starts with phase one.

Daniel chose a short answer for the verification box in all three books. Give
the scope of the exhaustive check and its result: every line ended in mate
within 50 White moves with a fresh fifty-move count. Link directly to the paper
for the verification details.

This replaces two earlier placements: the mate tip at the end of both copies
of the introduction, and the tip on a missed step and the verification box at
the end of the playing instructions.

## Exact alignment for all three method books, 2026-12-04

Daniel extended the quarter-board book’s structure to KRK half-board and KQK Knight Follow. For all three books, use the respective method’s complete definitions, its formal phase and rule identifiers, and its exact instructions in both the phase openings and the playing reference. The complete phase block, including its notes, precedes the first example. Explanations teach how to recognize and play the position. This supersedes the earlier book-only numbering and plain-language reference conventions.

In the illustrated lessons, give each rule its own explanation or worked example before introducing the next rule. If the reader has already seen the manoeuvre, a brief explanation can point directly to the relevant boards. In quarter-board, rule 2.1 refers back to the two b2 examples with the rook already connected.

Daniel adopted linked rule captions for the phase lessons and complete games in all three books. In each caption the number and exact name of White’s rule or manoeuvre step form one link. Daniel chose the destination according to how the reader uses the diagram. In a phase lesson the rule has already been quoted beside its explanation, so the caption links to that passage. A complete-game caption links to the corresponding rule or step in the playing reference. In the quarter-board preparation lesson, the first diagram links to **1.4 Prepare the connection** and the next links to the lesson for **1.3 Connect**. Boards that show Black’s reply or the position it leaves keep descriptive captions. See the [shared requirements](method-books/method-book-requirements.md#boards-games-and-exercises) and the [adaptation brief](method-books/README.md#adapting-half-board-and-knight-follow).

### Daniel’s decisions on reading conventions, headings and practice

1. The books may paraphrase **How to follow the instructions**. Its formal wording provides detail for independent review. Readers can learn the conventions in brief explanations where they need them. The definitions and playing procedure retain their exact wording.
2. Daniel chose the indefinite article because several games attain the maximum length. The heading **A longest defence** follows the British spelling already used in the book. Use that spelling throughout the books.
3. Reproduce phase titles literally, including the spelled-out phase number, punctuation and capitalization.
4. Give each rule lesson its number and exact name. Orientation headings may group several rules. Give distinct cases short headings and teach them in formal order. For quarter-board 3.4, break opposition first, then move into opposition. For 4.R4, the king moves along the rank, diagonally, or onto the rook’s rank. Use the corresponding file wording for 4.F4.
5. Give the rule or manoeuvre step number and its exact name in practice answers and the book’s PGN comments. This identifies moves such as **Rank mate** even when several rules use the same name.
6. Practice follows the formal phases. Use the phase number followed by the exercise number in question and answer labels. In quarter-board the rare corner start taught under 1.1 belongs to phase one practice.
7. Put “Check the rules in order. Play the first rule that gives a move, then follow its continuation.” in the illustrated **How this is organized** section so the reader encounters it before any phase can be skipped.

## Formal wording throughout the KRK quarter-board book, 2026-12-04

After reading the phase 3 pilot, Daniel approved the use of the reviewed wording throughout the KRK quarter-board book. Put the complete formal definitions, including their headings and notes, together at the beginning. Later rules and diagrams can link to individual terms. Readers can start with the diagrams and return to a definition when needed.

Give each rule and manoeuvre verbatim in its illustrated lesson, with its original identifiers, conditions, permitted choices and continuation. The diagrams and captions explain how to apply it in a position. Collect the exact instructions again, in formal order, in the playing reference. Generate the passages from the [quarter-board method document](../../docs/methods/krk-quarter-board-method.md) so an edit to the source can update the whole book.

Daniel extended the phase 1 overview to all five illustrated phases. Immediately after the phase heading, give the entire formal phase in source order, including its preliminary directions, entry and exit states, both orientations where applicable, manoeuvre steps, continuations and notes. Under 1.1, give the entire shared rare corner start mate, including the note about Black’s forced replies, before its diagrams. Readers can then work through the examples one rule at a time. Whether to repeat individual rules beside their examples is a separate editorial decision.

## Formal wording in quarter-board phase 3, 2026-12-04

Daniel chose **Reduce the quarter cage to one line** in the KRK quarter-board book as a pilot. Use the reviewed definitions, rules and manoeuvre steps in their original wording. Introduce definitions where the player needs them, then use the diagrams and captions to explain what the words mean on the board. Bring the instructions together again in the playing chapter so it can be used on its own.

Keep the rule identifiers and continuations inside the quotations so the reader can follow references such as “continue with 3.1”. Use the rule names in the surrounding lessons, games and exercises. The [formal instructions](../../docs/methods/krk-quarter-board-method.md) supply the quotations. The [book maintenance instructions](method-books/README.md#keep-the-quarter-board-quotations-in-sync) explain how to update and check them.

## Method book names and rule numbers, 2026-12-03

Daniel chose **method book** as the name for the player’s book throughout the project, including internal notes, filenames and review materials. The [three books](../../docs/methods/book/README.md) live in `docs/methods/book/`. The [editorial requirements](method-books/method-book-requirements.md) are in the method-book maintenance folder. This decision supersedes the internal naming exception of 2 December.

The formal playing instructions supply the rule names for each method book. For example, the half-board rule for moving an attacked rook is called **Evade rook** in both rank play and file play. Use that name wherever the book identifies the rule, including in lesson headings, diagram captions, game annotations and practice answers. The accompanying explanation can describe what happens in that particular position. Formal rule identifiers such as 2.R3 belong in the technical method instructions. The books retain their own phase and step numbers for directing play and paired question and answer numbers for practice.

## Phase names in the method books, 2026-12-04

Daniel chose the formal phase titles as the names a player learns and recalls at the board. Use the same wording whenever a book names a phase, including in the contents, illustrated lessons and playing instructions. This applies equally to the short **Mate** title and the longer Knight Follow phase 3 title. Give the details in the lesson beneath the title.

During the quarter-board read-through, Daniel asked for a short **How this is organized** in all three method books. He clarified on 4 December that he always intended this introduction and its mate tip for the books alone. Daniel later kept this introduction only before the illustrated phases. The playing reference begins with its first phase. The formal instructions open with the first phase under **Playing instructions**, as in the excerpts reviewed by Gemini and Grok.

The opening **Plan overview** still describes the plan on the board. Readers can concentrate on the current phase for as many turns as needed. Steps can repeat, and a phase left or skipped can be set aside. Quarter-board starts with phase 1. Half-board and Knight Follow start with phase 0. In half-board the choice of direction and its two mirrored sets of lessons belong to phase 2.

The mate tip originally closed the illustrated phase introduction. The [decision on tips](#tips-and-the-verification-box-in-the-method-books-2026-12-04) places it directly after the icon key. Daniel wanted players to know they may take a mate in one or a forced mate in two they recognize. On 4 December he widened it to a mate in one or another forced mate: the player is always free to leave the method, which is there to help. Following the method still guarantees mate and lets players concentrate on the current phase without searching for a quicker finish.

Daniel chose the complete illustrated game as the recommended first reading. Open the book’s illustrated **How this is organized** section with a link to that game, then explain how the phases work. The game links back so the player can learn the detailed instructions after seeing how the method reaches mate.

In the KRK quarter-board book, the five phases organize the illustrated lessons. Daniel asked for the complete rules 1.1–1.4 together at the start of phase 1, after its entry and exit state, so the player sees the order of play before looking at an example. The lessons then explain each rule in order, starting with 1.1 Rare corner start. Daniel recommends skipping the entire 1.1 lesson on a first reading because this corner start is rare. Put the link to 1.2 before the detailed lesson. At the board the player checks 1.1 first in this phase. Rule 2.1 points back to the same manoeuvre. The end of phase 3 shows the one-rank and one-file cages side by side. Finding the lock squares opens phase 4.

## Rank and file play in the half-board book, 2026-12-03

Daniel placed the direction choice after both ways to build the cage. If the starting position already has a cage and the rare corner start does not apply, White chooses immediately. After a rook move builds a cage, White chooses after Black’s reply. The choice uses no move. Rank play and file play each get a complete illustrated chapter, with corresponding rules, positions and replies reflected across the a1–h8 diagonal. A player learning file play can stay in that chapter through the mating and waiting moves.

On 4 December Daniel clarified that the wording mirrors the positions, too. When a rank-play example changes, update the corresponding file-play example at the same time. Use the rank-play explanation as written, adapting the squares, moves and directional language to the reflected board.

In both illustrated chapters, group the lessons by the piece that moves. Place **Rook waiting move** last under **Rook moves** and link to it from **King moves**. At the board, **King approach** is still the sixth check and **Rook waiting move** the seventh. The two waiting examples are separate positions with the kings on the same squares so the player can see how the rook’s starting square determines its move. On 4 December Daniel removed the grouping by piece: the lessons now follow the formal order, 2.R1 to 2.R7 and 2.F1 to 2.F7.

## Rule continuations in the method books, 2026-12-03

Daniel chose an explicit continuation for every rule in all three method books, including the separate rank-play and file-play instructions. A player looking up a single rule should be able to play the move and see where to continue. A short bold green label gives the action. The rule then names the next phase, numbered step or prescribed move for each outcome, or says that the move gives checkmate. Sending the player to a phase calls for its entry check. Sending the player to a step starts there directly.

The playing instructions in each book are a self-contained excerpt for use at the board. They give the moves, conditions and order for each procedure, including the direct and multi-step cage builds. Other chapters explain these instructions and illustrate them. A reader can use the excerpt on its own.

## Method instructions, books and annotated games, 2026-12-03

Daniel retired the separate illustrated Markdown companions and their PDF editions for all three methods. Each method has two reader documents. Its playing instructions define the procedure. Their explanations give a short phase overview, an annotated game chosen for rule coverage, a rare corner start, a longest defence and a reference example for each rule. The method book teaches the player with diagrams and links to the technical instructions. The explanations point directly to the illustrated game in the book.

On 4 December Daniel specified a one-sentence lead for each book. The introduction names the formal method instructions as its basis, briefly gives the computer-checked mating result and tells the player how the book teaches the steps. A separate **Plan overview** gives the plan on the board. The first optional timing box gives the number of starting positions, the maximum and the average.

Keep the annotated PGNs and index the supplementary games by method and playing situation. A reader can ask an AI with access to the version 1.0.0 repository to generate a further example and check its moves and rule labels. The paper keeps the sources of the diagrams it uses. An optional fourth-stage review reads the method book alongside the explanations.

## Method book display and print, 2026-12-03

Daniel set the current display targets for all three method books to a normal
notebook screen and the PDF print layout. He dropped the phone-layout
requirement from development and author read-throughs. Review the standalone
HTML during development and generate the PDFs during release preparation.

Daniel requested a conventional vertical table of contents at the beginning
of each book. Its chapter links and all other cross-references within a book
stay internal in HTML and PDF. Links to external project documents and game
files use the same absolute GitHub URLs in both formats. The books for
1.0.0 use the named tag in the HTML so the PDFs inherit those destinations.
The tag links become live when the release tag is published.

## Practice in the quarter-board and Knight Follow method books, 2026-12-02

Daniel asked for exercises grouped by the decisions the player learns, with
worked answers after each group. The KRK quarter-board exercises give extra
space to the king shrink targets and opposition. The KQK Knight Follow
exercises include inversions from both kinds of edge. Its method book linked
the annotated 31-move defence where it states the maximum. Since 2026-12-08
the book prints that game as **A longest defence**, and Daniel decided that
all three books link the maximum to that chapter in the book instead of a
file in the repository. Daniel selected the 12-move teaching game
with the queen inversion on 5.Qe3 and the king step on 6.Kf2.

## Names and half-board explanations, 2026-12-02

Daniel decided in the evening of 2 December:

1. **Names.** The HTML book of a method, and its PDF at release, is the
   *method book*. The pages of annotated games with a diagram and the rule
   of every White move, and their PDF, were called *method examples*.
   At the time, internal notes and filenames kept their earlier names. The
   [naming decision of 3 December](#method-book-names-and-rule-numbers-2026-12-03)
   extends *method book* to internal use. The paper and the `Site` headers
   in the game files used the name "illustrated companion" at the time.
2. **The explanations stay** in the method documents, as the short outline
   of the phases and the rules in detail.
3. **Half-board explanations.** An example of a rule that is a manoeuvre
   prints every move of the manoeuvre: 0.1, 0.2, 2.R5 and 2.F5. A section
   *Complete games* prints three games as tables with the rule of every
   White move: one of rank play and one of file play that start without a
   half cage and use every rule of phase one and of that direction, without
   the trap mate, and the longest defence. The measurements section states
   the figures of the published method and names no earlier version and no
   record.

Point 3 changes the [decision of 30 November](#method-explanations-and-method-books-2026-11-30)
for the half-board document: complete games now also stand in its
explanations, and its measurements carry no link to their evidence. The two
new games have 19 White moves each and mirror each other. On Daniel's word
the check in king opposition occurs in them twice, once Black retreats and
the half cage shrinks and once it is mate, and from move 9 on Black defends
as long as possible; among such games with the same first eight moves they
are the shortest of the method's graph. `tools/krk_half_explanation_games.py` compares the tables with the
game files, and the example-games check replays the files.

4. **The same structure in the other two method documents.** Later the same
   evening Daniel asked for it in KRK quarter-board and KQK Knight Follow,
   naming the change for the frozen Knight Follow document: an example for
   every rule, every move of a manoeuvre where the rule is one, one game
   that uses most of the rules, and the longest defence. The examples are
   legal starting positions chosen from the methods' graphs; file-play
   examples mirror the rank-play ones. The quarter-board game has 18 White
   moves with Black's longest defence from the first move and uses every
   rule except the rare corner start, 1.2 and 5.R1. The Knight Follow game
   has 11 White moves and leaves out 1.2, 1.4, 2.2, 3.3 and 4.3; no game of
   either method contains more rules. `tools/method_explanation_examples.py`
   checks the examples against the programs and the documents against the
   game files.
5. **Separate games for document and book.** The games in the explanations
   are chosen for the method documents. Each method book keeps its own
   demonstration game.

## Companion PDFs at release only, 2026-12-02

Daniel confirmed that companion revisions and author read-throughs use the
standalone HTML. Generate a companion PDF only during release preparation,
from the release-candidate HTML. This applies to all three method books.

## One name for the review and no high-level procedure, 2026-12-02

After Grok's reviews of the three methods with the shared checker, Daniel
decided:

1. The separate high-level review procedure is removed: its description
   `docs/high-level-review.md`, its request `docs/litmus/high-level.md` and
   the packet command of `tools/prepare_high_level_review.py` with its check
   for hidden figures. The last versions are at commit `b10efc2d`:
   [procedure](https://github.com/dlbbld/krk-and-kqk/blob/b10efc2d/docs/high-level-review.md),
   [request](https://github.com/dlbbld/krk-and-kqk/blob/b10efc2d/docs/litmus/high-level.md) and
   [builder](https://github.com/dlbbld/krk-and-kqk/blob/b10efc2d/tools/prepare_high_level_review.py).
2. There is again only one review, and it is called the independent AI
   review. The words "high-level" and "low-level" are no longer used for
   reviews. Dated records of earlier high-level reviews keep their names.
3. The scripts that run a reviewer on the iMac move from the coordinator's
   own folders into `tools/review_coordinator/`, with one settings file per
   review.

4. The two tools that carried the old name are renamed.
   `tools/prepare_high_level_review.py` is now
   `tools/review_written_material.py` and keeps what the optional fourth
   stage needs, the written material of a method.
   `tools/high_level_review_compare.py` is now
   `tools/review_board_compare.py`, the comparison by board of every review;
   only its description changed. Dated records name both files as they were
   called at the time.

The written material of the three methods is the same, byte for byte, before
and after the change.

## Default scope of independent reviews, 2026-12-02

Daniel confirmed that an independent review defaults to the reading, blind
assessment and source comparison. The default packet and reviewer prompts
end there. Include the explanations and illustrated companion only on an
explicit request for the fourth stage.

## Quarter-board manoeuvre labels, 2026-12-01

Daniel asked for explicit step 1 on the moves that begin the numbered
manoeuvres in 3.2, 5.R2 and 5.F2. The quarter-board export and illustrated
game annotations use the numbers printed in the playing instructions.

## One independent AI review with a shared checker, 2026-12-01

Codex proposed that the reviewer should not build the measuring and
comparing machinery. Claude Code piloted a shared checker, and Daniel decided
on the same day:

1. In an instruction-first review the reviewer writes its reading and one
   selector in a method-neutral form. The coordinator measures the frozen
   selector with the project's checker and compares it with the author's
   graph on every paired state. The reviewer assesses its own blind result
   before any author material and writes no measuring or comparing program.
2. The reviewer still reads the author's controller against its reading in
   stage three. The principle stays maximum review strength and
   independence.
3. Claude Code and Codex audit each other: whoever writes or changes a
   review program, the other checks it before a live run.
4. There is one review instead of two levels. The independent AI review
   checks the playing instructions, and only that counts for the publication
   gate. The check of the explanations and the companion is valuable but
   optional; it is a fourth stage after the three stages are frozen and uses
   the reviewer's frozen selector. The separate high-level review is no
   longer run as a routine second review; its procedure stays until the
   first live run with the shared checker has been timed.

The [adoption record](../shared-review-checker-2026-12-01.md) holds the
pilot, and the [review procedure](../../docs/instruction-litmus-test.md) the
adopted wording.

## Knight Follow corner finish and edge step, 2026-11-30

Daniel adopted both Knight Follow wording suggestions from the
[Gemini review](../gemini-high-level-three-methods-2026-11-30.md).
Rule 3.1 names “the reachable queen cage lock square of that corner”.
On reaching this rule the queen can move to exactly one of the two lock
squares. Rule 4.3 directs our king to move “one square orthogonally off
that edge”. Both edits describe the moves already permitted.

## KRK half-board trap mate by playing direction, 2026-11-30

Keep the trap-mate manoeuvres after phase two. Players return to the phase-two
rules during play, while the trap-mate manoeuvre ends the game. Daniel
approved linking each checking rule directly to the manoeuvre for its playing
direction. The rank heading carries 2.R5 and the file heading carries 2.F5,
so the heading identifies the parent rule for both numbered steps.
Daniel also chose “three consecutive ranks” and “three consecutive files”
to describe the trap position, with the rook on the middle line.

## KRK quarter-board rule 3.2 refers back to its target, 2026-11-30

Daniel adopted “Move our king to that king shrink target” for step 1.
“That” refers to the target our king can reach in the rule's opening condition.
Daniel asked for the same precision in the three method documents where a
square has already been identified. In the half-board definition, count from
the square found in step 1 to locate the king approach square. Rules 2.R6
and 2.F6 refer back to that approach square. In Knight Follow 0.1, the
queen goes to the guarded square identified by the phase-zero entry condition.

## KRK quarter-board king waiting move and companion examples, 2026-11-30

Daniel approved “If the kings are in opposition, make the only king move
that breaks opposition and keeps the rook guarded.” The other branch still
moves our king into opposition. With Ke5/Rd4 against Ke3, Kd5 is the only
move that both breaks opposition and keeps d4 guarded.

Daniel also approved the companion feedback from the three-method Gemini
review. The walkthroughs give the reason for the move on the displayed
board, show alternative continuations and link the corresponding games.

## KRK quarter-board glossary, 2026-11-30

The playing rules use “valid quarter cage”. Its definition excludes the
two-by-two rectangle. Daniel removed the separate term “invalid quarter cage”
from the rook method and kept the stalemate note with the valid definition.

## Method explanations and method books, 2026-11-30

The playing instructions define every permitted move and continuation. Use
the explanations below them as a reference for questions about a particular
rule. A short position earns its place when it distinguishes two choices,
shows when a condition is tested or illustrates a pending manoeuvre. Keep
the checked half-board FEN examples available by rule and link measurements
to their evidence.

The method books teach the methods through diagrams, complete games and
practice, and close with the optional argument for why each method works.
A position can serve both documents when the method text resolves a specific
rule question and the book uses it to teach the play.

## KRK quarter-board rule 1.2 connects, 2026-11-28

Daniel gave rule 1.2 the heading “Connect with a valid quarter cage”. The
earlier heading, “Build the quarter cage”, described one move in five. Of the
93,144 moves of the rule, 20,320 start without a valid quarter cage. In
72,824 a valid cage already exists while the rook is still unguarded: the
move makes it smaller in 18,528, larger in 30,608 and changes its corner in
23,688. With White Ka3/Rb5 against Kc2 the cage has 35 squares before
**Rb4** and 28 after it. The rule text and the moves are unchanged. The
heading is also the program's label, so the runtime source identity is now
`188249e2f85ea5e6`. The 25 example games of the two previous identities are
pinned to this source, and the quarter-board companion, whose printable
edition lists the heading, is rebuilt. See the
[checker](../../tools/checks/krk_quarter_valid_cage_wording.py) and its
[result](../evidence/krk-quarter-rule-1-2-heading-2026-11-28/summary.json).

Daniel also adopted “build a valid quarter cage” for the phase-two heading
and the 2.2 heading. The entry reads “there is no valid quarter cage”. The
linked check found zero entry differences over 175,168 legal placements.
All 8,072 moves under 2.2 build a valid quarter cage. The 1.2 explanation
and its Rb4 example now distinguish connecting from building.

## KRK quarter-board step off the shared line, 2026-11-28

Daniel adopted the open wording of 2.3: “Move the rook to a square
diagonally next to our king”. It replaces the two sentences that asked
whether the rook is on our king's rank or on our king's file. At all 1,312
positions where 2.3 is played the wording permits exactly the earlier moves,
2,392 in all, each one square long. A note under the rule says that 2.3 is
played at most once: after Black's reply there is a valid quarter cage in
1,920 continuations, 2.2 supplies the move in 8,992 and 2.1 in 8. The
program did not change. See the
[checker](../../tools/checks/krk_quarter_step_off_shared_line.py) and its
[result](../evidence/krk-quarter-step-wording-2026-11-28/summary.json).

Rule 1.2 and the continuation of 2.3 stay. Daniel's experiment of the same
day, a phase one that only connects and 2.3 as a two-move manoeuvre, was
measured and not adopted; see the
[record](../experiments-not-adopted-2026-11-23-to-25.md#krk-quarter-board--phase-one-without-12-and-23-as-a-two-move-manoeuvre).

## KRK half-board tightening square, 2026-11-28

Daniel approved describing 2.R2 and 2.F2 by the position of Black's king.
It is a knight's move from the rook, with one rank between them in rank
play or one file between them in file play. The rule headings retain the
reason for the slide. The rook move and its continuation are the same as
in the earlier instructions.

## Method books close with "Why the method works", 2026-11-27

Daniel reversed the rule of 2026-11-24 below. Each method book now ends with
a separate optional chapter **Why the method works**, on a pale yellow
background, placed after "The longest defence". The two rook books give a
short chess overview. The Knight Follow book gives the cage-total argument:
count the files plus the ranks of the cage; no permitted move raises that
total, Black can keep it only by running on along one diagonal, our king can
turn such a run around once, and at the smallest total the queen locks the
cage within two White moves. The chapter is a chess explanation for a
player, not a mathematical proof, and it ends by separating the argument
from the exhaustive check that gives the fifty-move bound. The
[editorial requirements](method-books/method-book-requirements.md)
carry the rule. Every chess statement of the three chapters was compared
with the program's graph on 2026-11-28; see the
[check and its corrections](../method-books-why-the-method-works-check-2026-11-28.md).

## Knight Follow: "attacked by Black's king" defined, 4.1 shortened, 2026-11-26

Grok's high-level review of 2026-11-25 noted that Knight Follow's rules use
"attacked by Black's king" without a definition, while "square guarded by
our king" has one. Daniel approved adding the definition before the
instruction-first review: a square next to Black's king, including
diagonally. Grok also proposed a sentence for the 4.1 step along the support
mating square's rank or file, in case that step would enter the cage. Daniel
instead removed "staying outside the valid quarter cage" from the first
sentence of 4.1: a general condition on the first case that only repeats
what the second case states for its straight step. A rule should not carry a
redundant general condition. No permitted move changes. See the
[adoption record](../kqk-knight-follow-wording-after-grok-2026-11-26.md).

## Castling rights and Lean verification for the rook methods, 2026-11-25

Daniel requested that both article KRK methods state their existing starting
assumption explicitly. White has no castling rights, including when the king
is on e1 and the rook on a1 or h1. Each legal placement is counted once.
Daniel also requested a Lean check of threefold repetition for half-board,
its inclusion in the draft paper, and the start of a quarter-board proof
along the same lines. Report the scope and trust assumptions of each theorem.

## Knight Follow: corner mate first, knight distance instead of the shrink, 2026-11-25

Daniel replaced Knight Follow's phase two. The one largest shrink asked the
player to compare cage sizes, which in fast play is an estimate that can be
wrong; its purpose was only to let the queen reach knight distance. Phase two
now establishes knight distance: 2.1 moves the queen to knight distance when
it can, and 2.2 otherwise moves it to a rank or file next to that of Black's
king and is repeated until knight distance is reached. A mate is not to
appear as an accident inside a building rule: the block with the queen
diagonally next to its corner is no longer a valid quarter cage, and that
mate is phase zero, 0.1 Corner mate, as Codex proposed, checked once at the
start. Daniel also named 1.1 "Build a valid quarter cage" and phase three
"follow at knight distance until the target cage is reached". He decided
against remarks on how rare a case is: playing instructions carry no playing
tips. The rule names 0.1 Corner mate, 2.1 Move to knight distance and 2.2
Move to an adjacent rank or file were proposed by Claude and approved by
Daniel. The independent AI review of the changed instructions is still to
come. See the [adoption record](../kqk-knight-follow-establish-knight-distance-2026-11-25.md).

## Knight Follow: one rule for following, 2026-11-24

Daniel merged Knight Follow's 3.4 Restore knight distance and 3.5 Follow
into one rule, 3.4 Follow: "If you can move the queen to a square at knight
distance, keeping a valid quarter cage with the same quarter cage corner,
play it (also if the queen is already at knight distance)". The king waiting
move is 3.5. The two rules had been split on 2026-11-01 for clarity after
Grok's review; they always played the same moves. No permitted move changes.
The independent AI review of the changed instructions is still to come. See
the [adoption record](../kqk-knight-follow-follow-merge-2026-11-24.md).

## Knight Follow support mating square, 2026-11-23

Daniel adopted one support mating square per corner for KQK Knight Follow:
the square two diagonal steps from the corner, c6 for corner a8, f6 for h8,
c3 for a1 and f3 for h1. It serves both queen cage lock squares of that
corner and replaces the knight's-move squares (b6 and c7 for a8) fixed on
2026-10-15. Rule 4.1's stepping instruction is unchanged. The frozen KQK
quarter-board and Knight Push methods keep the earlier squares. The method
book follows the change. The independent AI review of the changed
instructions is still to come. See the
[adoption record](../kqk-knight-follow-support-square-2026-11-23.md).

## Knight Follow: no explanation requirement for publication, 2026-11-23

Earlier on 2026-11-23 Daniel had made a constructive explanation of why every
permitted Knight Follow game reaches mate, which he understands and accepts,
an open condition for scientific publication. Later the same day he removed
that condition. The exhaustive computer check is the evidence that the method
mates; a mathematical proof is his personal ambition and not a publication
requirement. The method books do not carry such a proof.

## Method books explain single instructions, not the whole method, 2026-11-24

Daniel's rule for the three method books: an explanation may be added to a
single instruction, for example why a step is there or what goes wrong
without it. No book is obliged to explain how its method works as a whole,
that is, to give a proof of the whole method. Such a proof is not part of the
method books.

Superseded on 2026-11-27: each book now closes with an optional chapter on
why its method works. See
[Method books close with "Why the method works"](#method-books-close-with-why-the-method-works-2026-11-27).

## The goal of the method books, 2026-12-04

Daniel's goal for the method books, stated on 2026-12-04: write them so that
anyone who wants to learn these mating methods can try to do so. The books
are for players of every chess level, mainly beginners. This replaces the
goal recorded on 2026-11-19.

The playing instructions are the basis on which the book is built. They are
known to work; the book is written from them, not the other way round. Review
the book against this goal: can a reader learn the method from it?

## Book editions, 2026-11-20

Develop, review and publish branch updates from the standalone HTML master.
Daniel froze the current PDF on 2026-11-20. Before the next release, generate
the PDF from the release-candidate HTML on Windows and check the diagrams,
captions, complete game scores and page fit.

The book's own playing reference is *From any legal starting position*.
Use plain-language actions in captions and annotated games. Omit the formal
rule identifiers in the book. Link to the detailed method instructions from
the playing guide for readers who want the exact wording.

On 2026-11-21 Daniel moved the illustrated starting decisions before the
complete half-board game. Show the corner start and cage construction there,
then identify the existing fence when the game begins. At depth two, teach
the ordinary king approach followed by the opposition check. The corner
example illustrates those existing rules. Keep the historical comparison
of checking advances in one optional lesson.

Daniel approved a single chapter heading for the complete game, with smaller
subheadings that give the move range and playing idea. Use the same hierarchy
in the file-play appendix so the reader can follow one game across its stages.

On 2026-12-03 Daniel confirmed the current convention for the three books.
Use the playing goal as each game stage's title. Give move numbers in the
diagrams and score. This supersedes the earlier move ranges in subheadings.

Use the same name for a procedure in the book’s headings and in the text
that points readers to it. In *Before the first move*, the names are
*Rare corner start*, *Direct cage build* and *Multi-step cage build*.
Open with the goal of mating a lone king with king and rook. After the four
opening diagrams, give the verified start count, maximum and mean in an
optional explanation. Explain that the mean counts each start’s longest
permitted game once.

The two counts boxes link to the corresponding sections of the formal
instructions on GitHub. Pin the draft links to a published commit. When
preparing the 1.0.0 edition, point them to the instructions at tag
`1.0.0` and verify both links after the tag is pushed.

For the method books, Daniel chose the familiar Lichess blue for Black’s
arrows, green for the moving targets and translucent amber for highlighted
squares. Use muted plum for the fixed finishing squares in KRK quarter-board
and KQK Knight Follow. The [method book editorial requirements](method-books/method-book-requirements.md)
give the colours, opacity and ring conventions.

## A player-facing KRK half-board book, 2026-11-19

Daniel wants players to be able to learn and play from a self-contained
method book. Start with KRK half-board. Teach the concepts before the
complete game. The formal instructions supply the precise procedure and
its explanations. The method book is the home for worked games.

For rank play, illustrate king approach along the rank, along the file and
diagonally, and distinguish the rook wait when the king is already on target.
Give cage construction its own lessons, including a king-free edge file
followed by a direct build, preparation through a corner, and a line that
attains the four-White-move maximum. Daniel wants the uncommon opening
positions taught to a player who might otherwise get stuck there.
The [draft book](../../docs/methods/book/krk-half-board-method-book.html)
uses *The KRK Half-Board Method Book* as its working title.

Open with a visual overview from the first fence to mate. In the first
checking lessons, show the checked position, which piece takes each escape
square, and where Black can still go. Use a longest defence against the
method in the main game. Show shorter replies as variations when they teach
a different decision. In positions offering a choice, show the move played
and the other moves the method permits. Connect the complete game to the
construction chapter by asking how to obtain its starting fence.

Write for a reader following the diagrams on paper or on screen. Use plain
chess language and let the diagram supply the position. For checks, shade
the rook's checking line and the white king's coverage in translucent amber
so the underlying light and dark squares remain visible. Use thin
dark gray outlines on the closed escape squares. When Black is in check,
shade and outline the black king's own square as well. Apply the same treatment
before and after the mate-trap waiting move to show the forced reply.
Lead each diagram
caption with the playing idea and put the moves underneath in smaller type.
When Black's reply matters, show its blue arrows on a separate board after
White has moved. Give routine replies in the caption. Show the approach square as a shaded knight's-move L across the
rook's fence with a ring on its target. Follow the mate trap through the
rook waiting move and forced reply to a diagram of the actual mate. Give
the complete file-play counterpart and its playing instructions in an
appendix. Include a short self-test with unmarked diagrams and separate
worked answers so readers can check their own decisions.

## Completed review milestone and focused companion, 2026-11-19

Daniel accepts the completed Gemini and Grok instruction-first reviews for
each of the three article methods, with the descriptive exit-state change
documented against the actual reviewed versions. Do not imply that every
reviewer read the later wording or that every review was discrepancy-free.
The [six-review reconciliation](../two-independent-reviews-2026-11-19.md)
retains the versions, results and review-specific qualifications. This closes
the two-reviews-per-method milestone, not the remaining publication gate.

For Knight Follow, Daniel accepts the existing phase-two Qb7# from an initial
target cage as a minor presentation awkwardness, not a reason to change the
method or restart the two independent reviews. No target-cage exclusion is
adopted for phase two and no general tactical-mate override is added. Record
the case honestly; this decision does not prejudge future substantive defects.

Remove all short entry examples from the Knight Follow companion. Its complete
game must include the king waiting move when no queen rule supplies a move,
with edge-file preparation, following and inversion, and a final king approach
that moves diagonally before straight. One illustrated inversion is enough;
this supersedes the earlier two-inversion and separate-entry-example preference.
Keep the source PGNs for verification. The
[companion record](../knight-follow-waiting-demonstration-2026-11-19.md)
documents the revised game and the accepted phase-two case.

## Softer lock-square rings and the locked cage, 2026-11-19

Daniel requested the same softer red for lock-square rings across the current
companions, so the markers do not dominate the pieces. In KRK quarter-board,
retain both rings in the second-last diagram, before the rook waiting move:
the king and rook both occupy their cage lock squares. Keep mating diagrams
free of rings. This supersedes the earlier deep-red colour and the instruction
to remove the rings throughout the final mating manoeuvre. Knight Follow uses
the same softer red, retaining its existing marker placement. No playing rules
or example moves change.

## Early mate trap and importable longest-defence games, 2026-11-18

Daniel requested an earlier mate-trap check in the complete KRK half-board
game, before the opposition check, so refusal leads to a visibly quicker
mate than retreat. The revised example checks with the trap on move 5:
refusal mates on move 7; retreat leaves a depth-four cage and the main line
continues to move 15. Keep the exact transposed file game and the other
requested teaching features.

For every method's longest-defence section, present the complete line as
copyable PGN with the starting position in SetUp/FEN headers and each White
move's rule in a curly-brace comment. This applies to the repository guide
and PDF. These are example and presentation changes, not playing-rule changes.
See the [early-trap and PGN record](../half-early-trap-and-copyable-pgn-2026-11-18.md).

## Complete Knight Follow demonstration and lock markers, 2026-11-18

Daniel requested one main demonstration game that teaches the method's cases,
starting where no queen move builds a cage and an edge-file preparation move
is needed. Include repeated following and two inversions, with the final king
approach diagonal before straight. The selected game shows inversions from
the a-file and h-file. A complete-path check finds that edge-rank and edge-file
inversions cannot coexist in one permitted game; the rank counterpart remains
a separate example. Keep waiting and restoration examples available as well.

Once the queen occupies its cage lock square, mark that square and the king
support mating square with deep-red rings. Omit both rings in mating diagrams.
No playing instruction changes. The [demonstration record](../knight-follow-complete-demonstration-2026-11-18.md)
retains the selected game, inversion-path check and verification.

## Readable phase-zero examples, 2026-11-18

Daniel requested a dedicated Phase zero examples section in the KRK half-board
companion, with 0.1 (sharing a file) first, followed by its exact rank/file
transpose for 0.2 (sharing a rank). Show all three moves of each manoeuvre,
including the final mating position. Use natural numbered step headings:
Prepare rook waiting move, Rook waiting move, and Rank mate or File mate;
do not repeat compressed rule-and-step codes in these diagrams.

Remove the separate 1.4 corner illustration from the companion. Retain its
checked PGN and clarify the final position: White Kc2, Black Ka2, so Ra8#
is the opposition check of 2.F4. Coverage across the retained PGNs does not
require a companion diagram for every rule. No playing instruction changes.
See the [phase-zero presentation record](../half-companion-phase-zero-2026-11-18.md).

## Companion construction and lock-square emphasis, 2026-11-18

Daniel requested that the half-board main game first send the rook to a
king-free edge line, then a corner, building the cage on move three. The
quarter-board main game must start unconnected and without a cage, connect
without already creating a cage, and build later. Use a larger first cage and
show the direct rook shrink after Black moves away, with our king staying put,
as well as the two-move shrinking manoeuvre. For each method, the file game
must be the exact rank/file transpose of the rank game.

In the KRK quarter-board companion, show both fixed cage lock squares in deep
red throughout one-line cage preparation, distinct from earlier green target
rings. Remove target rings in the final mating manoeuvre so its moves are the
focus. These are example and presentation changes, with no playing-rule change.
Daniel also requested removing the rule maps from the current companions:
they are verification checklists, not teaching material for the player.
Keep rule coverage in the checking tools. Preserve the frozen companions.
The [construction record](../companion-cage-construction-2026-11-18.md)
records the revised games and verification.

## Complete companion games and guarded-rook plan, 2026-11-18

Daniel requested simplifying the KRK half-board companion to one complete
rank-play game and one file-play game. Each starts without a cage, builds a
large cage and shows all seven ordinary rules. At the mate-trap check, show
the refusal-and-mate variation first, then resume the main line with Black
retreating. This supersedes the earlier seven-main-game arrangement described
below. Keep the diagonal-then-straight king approach within the walkthrough.
He also requested that the quarter-board opening first explain connection
and emphasize the king's guard of the rook throughout cage play and preparation
for mate. The [companion record](../half-companion-complete-games-2026-11-18.md)
describes the examples and checks. No playing instruction changes.

## Publication framing for human-play procedures, 2026-11-18

Daniel approved the following framing after reconsidering the earlier same-day
author-play-testing wording. This supersedes presentation requirements in that
section and all earlier requirements to disclose untested practical usability
or the absence of broader player testing in current publication material.

Present the three article methods as explicit, step-by-step mating procedures
intended for human play, with computational verification of their mating
guarantees over the stated domain. Player-usability studies are outside the
publication scope, not an unfinished requirement. Do not require routine
"practical usability untested" disclaimers or substitute compulsory statements
about author testing or the absence of broader testing. Mention practical
experience only where relevant, describing what was actually done. Reader
feedback is welcome and may inform future revisions. Review concrete readability,
ambiguity, calculations, memory and other player obligations; support claims
with the appropriate evidence.

The other publication gates and the pending Grok KRK half-board review remain
unchanged. Preserve historical reviews and evidence, and the three frozen
methods. See the [adoption record](../publication-framing-2026-11-18.md).
That Grok review was completed later on 2026-11-18; see its
[record](../grok-krk-half-review-2026-11-18.md).

## Combined companion walkthroughs, 2026-11-18

Daniel requested one KRK half-board companion game showing an opposition-check
shrink and the mate-trap checking technique with its refusal-and-mate finish,
plus a king approach that moves diagonally before moving straight. He also
requested a Knight Follow game whose final king approach goes diagonally,
then one or two straight steps to the support mating square. The new first
games demonstrate these features using the existing rules. The
[walkthrough record](../companion-combined-walkthroughs-2026-11-18.md)
retains their verification; no playing instruction changed.

## Author play-testing and review status, 2026-11-18

The presentation requirements in the next two paragraphs are superseded by
the later publication-framing decision above. The review-status facts remain.

Daniel clarified that he has personally played through the three article
methods and tested their usability. Describe this as author play-testing,
with broader testing by other players not yet conducted. The blanket statement
"practical usability has not been tested" omits that experience and is no
longer the prescribed wording. This supersedes the earlier wording requirements
below and in the 2026-10-29 publication policy. No participant count beyond
the author, test protocol, position coverage or measured human results is supplied.

Present the methods as proposals for human play, supported by computational
verification and the author's own practice. Broader feedback is welcome;
Daniel may invite other players to try them and use their feedback in a
later version. Do not turn that intention into a completed external trial,
or claim demonstrated ease, learnability or suitability for a wider audience.
State the scope once in an appropriate overview or limitations section;
do not repeat a negative usability disclaimer on every companion page.
Keep historical reviews, evidence and release records unchanged.

Daniel accepts the later descriptive exit-state clarification as preserving
the completed reviews: it adds no playing action or player check. Record
review dates and actual input versions transparently; do not imply a reviewer
saw later wording. After checking the inventory, Daniel confirmed that the
new Grok KRK half-board instruction-first review is still in progress.
Leave the overall two-independent-AI-review milestone pending until it is
completed. This discussion does not request a release, submission or
publication-readiness certification. See the
[status and presentation record](../author-play-testing-and-review-status-2026-11-18.md).

Grok's review was completed later on 2026-11-18
([record](../grok-krk-half-review-2026-11-18.md)). Gemini and Grok
have now each completed an instruction-first review of all three article
methods. This does not certify publication readiness: reconciling the
reviewed versions with the final candidate, the other gate items and
Daniel's readiness decision remain open.

## Exit-state clarification for the three article methods, 2026-11-18

Daniel approved clarifying the shared exit-state definition in KRK half-board,
KRK quarter-board and KQK Knight Follow: it describes the position after
Black's reply to the phase's last White move, or immediately after that White
move if it delivers the phase's prescribed checkmate. Retain the statement
that the exit state adds no check for the player. This is a descriptive
clarification; it adds no move, condition, priority or continuation.

Leave KRK half-board rule 0.2 unchanged. The phase-zero entry condition and
the preceding rule 0.1 already establish that the kings share a rank when
0.2 is reached; no instruction is supplied by its heading. This resolves
both editorial points from the [Gemini review](../gemini-krk-half-review-2026-11-18.md).
The new definition supersedes the 2026-11-12 wording for these three methods
only. The other three methods remain frozen.

## Continuously supervise Gemini reviews, 2026-11-18

Daniel requires the coordinating assistant to keep Gemini moving through an
independent review until the requested exhaustive checks, final comparison,
assessment, commit and push are complete. Launching a detached process is not
completion: do not end the turn at a checkpoint and leave the remaining stages
waiting for Daniel to ask again. Actively monitor execution, advance completed
stages promptly and follow up when Gemini stalls. Inspect tool/process progress
and saved files to distinguish a long computation from a hang. If stalled,
preserve partial artifacts and logs, then nudge or resume the same isolated
review context with a focused next action. Record interruptions and retries.
Maintain input isolation, source freezes and honest verification; urgency does
not waive those requirements. Report an actual external blocker promptly.
See the [review procedure](../../docs/instruction-litmus-test.md).

## Gemini quarter-board and Knight Follow follow-up, 2026-11-17

Daniel approved the supported editorial improvements from both high-level
reviews: correct the two quarter-board alternative-move check signs, name
the fixed cage lock squares at phase-four entry in both main games, and make
the Knight Follow green-ring legend specific to the support mating square.
Keep all discussion points as they are and add no examples. No playing-rule
change is adopted. The quarter-board record (`gemini-high-level-krk-quarter-2026-11-17.md`, removed on 2026-12-04)
and Knight Follow record (`gemini-high-level-kqk-knight-follow-2026-11-17.md`, removed on 2026-12-04)
record implementation and verification.

## Manoeuvre step naming alignment, 2026-11-17

Daniel approved consistent names across the two KRK methods. Three-move
corner manoeuvres use **Prepare rook waiting move**, **Rook waiting move**,
then **Rank mate** or **File mate**. Half-board 2.R5's refusal continuation
uses **Rook waiting move**, **File mate**; 2.F5 uses **Rook waiting move**,
**Rank mate**. Quarter-board 3.2 uses **King to shrink target**, **Shrink with
rook**. Quarter-board 5.R2 uses **Rook waiting move**, **Rank mate**; 5.F2 uses
**Rook waiting move**, **File mate**. Rank/file names identify the line on
which the rook gives mate, not its direction of travel or the selected play.
This supersedes the earlier step names without changing the moves, rule
headings or numbering. The [alignment record](../manoeuvre-step-name-alignment-2026-11-17.md)
records implementation and verification.

## Gemini high-level review follow-up, 2026-11-17

Daniel approved three KRK half-board editorial improvements: explicitly describe
the first selection of file play in the corner example, explain parenthesized
manoeuvre-step numbers in the companion, and name Black's king as the attacker
in 2.R2/2.F2. He also approved one short interior opposition-check example.
Keep the existing corner-move captions and opposition overview. Daniel also
approved replacing "axis" with "playing direction" in the half-board
explanations, keeping rook fence and cage distinct, and publishing all approved
changes. No playing-rule change is adopted.
The review record (`gemini-high-level-krk-half-2026-11-16.md`, removed on 2026-12-04)
records the findings and their disposition.

## Article feedback after development release 0.7.0, 2026-11-16

Daniel approved the item-by-item discussion and then explicitly requested
implementation on `codex/post-0.7.0`. The three article methods use a common
introduction stating the starting domain, zero halfmove clock and mating
guarantee. Retain the existing paragraph about detailed wording, informal
judgment and untested practical usability. Follow it with the Note convention,
plan, definitions, common reading guidance, playing instructions and explanations.
Move-availability guarantees are ordinary reading-guidance text. Within a rule,
only its number and name are bold.

KRK half-board cages include the rook's boundary line. Depth counts every
included rank or file, so the edge cage has depth two and 2.R5/2.F5 require
depth greater than two. Phase zero puts kings sharing a file first (0.1), then
sharing a rank (0.2). The stable internal identifiers retain their meanings.
Direction selection continues immediately with the chosen instructions.

KRK quarter-board determines king shrink targets at phase level before
3.2-3.4. Rule 3.3 is King waiting move. Rule 3.4 names the rank/file steps
onto the rook's file/rank. Rules 4.R4/4.F4 use the agreed three geometric
cases, retaining the outside-cage condition in the diagonal case. This
supersedes the earlier distance-selection wording below. The rule bodies
omit the redundant phrase one square for these king moves.

Use rook cage lock square and king cage lock square in KRK quarter-board,
and queen cage lock square and target cage in Knight Follow. Daniel approves
this shared conceptual terminology with precise method-specific definitions.
Both quarter-cage methods use contained on exactly two ranks/files. KRK's
invalid-cage note explicitly assumes Black to move. Keep the explicit entry
condition no quarter cage or an invalid quarter cage.

The [adoption record](../article-presentation-cage-lock-2026-11-16.md)
records the scope and verification procedure. These development edits leave
renewed independent review and the existing publication gate pending.

## Approved article-method refinements, 2026-11-16

Daniel completed the wording discussion and explicitly requested implementing
all agreed changes, including removal of KRK quarter-board's **Build with
the king** rule. Its remaining **Step the rook off the shared line** rule is
now 2.3; its internal identifier remains B4. No replacement king rule or
additional safeguard is adopted.

For the three article methods, use **Definitions**, define explanatory
**Note:** text separately from instructions, and distinguish Black the player
from Black's king in geometric statements. Adopt **king-free edge line** in
KRK half-board and Knight Follow, **Stalemate prevention** for the exceptional
KRK rules, and **corner mating task** in KRK quarter-board. Half-board phase
zero uses the task's prescribed one-square waiting move, with the board-edge
fallback. The axis-switch experiment keeps its previous playing choices.

Quarter-board 3.3 uses the approved four geometric cases in playing order.
4.R4/4.F4 retain guarded-square selection by king distance; the rejected
rank/file-only approach is not adopted. Phase-four targets are determined
on entry and retained. 4.R3/4.F3 are **King backward step to force shrinking**.
Knight Follow keeps its table and defines the final cage after its finishing
squares. The [adoption record](../approved-method-refinements-2026-11-16.md)
contains the full scope and fresh verification. These are development changes;
renewed isolated instruction-first reviews and practical-usability limitations
remain as stated in the publication policy.

Daniel also approved clarifying the role of rule headings after checking that
the bodies contain every required action. All 55 article-method rules passed
that check. Under How to play, state: "Each rule begins with a bold heading
that describes its purpose. The heading adds no instruction." Rule numbers
continue to identify rules for continuations; no playing rule changes.

On 2026-11-17 Daniel extended this to manoeuvre steps in KRK quarter-board
and KRK half-board: "Each rule and each manoeuvre step begins with a bold
heading that describes its purpose. The headings add no instruction." Every
manoeuvre step has a name. The names in force are those of the section
"Manoeuvre step naming alignment, 2026-11-17" above, which replaced the first
names of the same day. Quarter-board
4.R4/4.F4 name our king and say one square. See the
[adoption record](../manoeuvre-step-names-2026-11-17.md).

For the three-method instruction-only printing PDF, Daniel chose Aptos body
text with Aptos Display headings. List numbers use the same Aptos face and
size as the body, rather than the PDF library's default bullet typography.
Embed font subsets in the PDF; keep locally installed font files outside the
repository. This choice concerns the printing copy, not the paper's typography.

On 2026-11-25 Daniel retired the standalone three-method PDF. It was a
one-time printout. For printing, use appendices A-C of the paper.

## Preparation before the next independent AI review

On 2026-10-31 Daniel requested three stages of technical verification across
all six methods: first high-level consistency checks, then deeper bounded
spot checks, then the full technical and exhaustive checks. Begin with the
first stage only. This is preparation; do not start an independent AI review
as part of it. His stated later review focus is the two KRK methods and KQK
Knight Follow. Further improvement of KQK half-board is outside this preparation.
This does not change the existing manuscript scope or pass the publication gate.
The pending checks and cleanup findings belong in [TASKS.md](../../TASKS.md).

Daniel subsequently authorized stage two on 2026-10-31, then completion of
H1–H5 and the full stage-three checks on 2026-11-01. The cleanup is complete.
The [full-run record](../method-stage-three-preparation-2026-11-01.md)
distinguishes the successful exhaustive playing checks from the explicit
mate-ending finding for KQK half-board 2.R6/2.F6. Daniel subsequently gave
explicit agreement on 2026-11-01: if the waiting move produces mate, we are
finished; otherwise continue with 2.R1 (2.F1 in file play) after Black replies.
This adopts the written ending and changes no permitted move or controller.
The adoption follow-up
records the successful terminal and continuation reruns and closes C1. All three
technical preparation stages are complete. The independent AI review remains
a later step.

Later on 2026-11-01 Daniel explicitly requested the independent KRK half-board
review through Gemini using the existing AGY setup, confirming the transcribed
method/tool names. This is a separate task from the completed technical
preparation. The review record (`gemini-krk-half-review-2026-11-01.md`, removed on 2026-12-04)
pins the core instruction candidate, isolated reading, retained revisions and
later comparison. It does not authorize a new playing instruction or certify
publication readiness.

On 2026-11-01 Daniel requested a development-release checkpoint for the
accumulated branch before proceeding with the KRK half-board edge-push change.
Release 0.6.0 keeps the adopted 47-move core half-board method and the six
current methods. The measured 37-move refinement remains an isolated experiment
in that release. Resume its instruction/recovery work after the release;
this checkpoint does not pass the scientific publication gate.

## KRK half-board: edge-push core in development

On 2026-11-01 Daniel explicitly requested integrating the already measured
edge-push refinement into the existing KRK half-board method now, so he can
read and improve its instructions without waiting for another full measurement.
He then explicitly confirmed excluding depth-one cages and retaining their
existing edge-rank/file mating finish. This adopts the measured core change
for development before renewed independent review; it supersedes the earlier
plan to wait for that review before integration, not the publication gate.

Use the retained 37-move policy: the new checking rule follows tightening,
rook evasion and opposition check, precedes king approach/wait, and retains
the explicit refusal wait and mate. Daniel named 2.R4/2.F4 **Check in king
opposition** and 2.R5/2.F5 **Mate trap check** in the same work. Keep the current axis-switch variant's
playing choices unchanged by skipping the new rule in that extension. The
separate b/g-file edge knight-distance check investigated later is not part
of this integration. Reuse the retained exhaustive evidence with focused
source-equivalence, continuation and Rust checks; do not silently describe
this as a fresh exhaustive measurement. Readability work and renewed
instruction-first review remain pending. Practical usability is untested.

On 2026-11-12, after Grok's wording points, Daniel dropped the optional
rank/file switching rules 2.R0/2.F0 from the KRK half-board instructions:
with the improved core they are too much to include and no longer a clear
improvement (37 against 31 White moves). The controller keeps the switch as
an experiment, outside the written method. He renamed 2.R5/2.F5 **Check with
mate trap**, so that the name says what we do and begins like 2.R4/2.F4, and
approved new wording for the king approach square, the exit state and rule
1.1. No move changes. See the
[decision record](../krk-half-wording-and-switch-removal-2026-11-12.md).

On the same day Daniel adopted one exit-state sentence for all six methods:
"**Exit state** describes the position in which a phase is left: the position
after Black's reply to the phase's last White move. A phase that can end the
game says so in its exit state. It adds no check for the player." Use
**checkmate** for every phase exit state: it names the exact outcome and
gives all methods the same wording. Keep "mate" in established chess phrases
such as "mate in two" and in rule names such as Check with mate trap. Phases
one and two of the KQK quarter-board, Knight Follow and Knight Push can end
in mate, so their exit states gained ", or checkmate". The KQK half-board
takes the KRK half-board's king approach square wording. This supersedes the
sentence recorded under "Phase exit states" below.

## Knight Follow king walk

On 2026-11-05 Daniel approved the direct king walk for Knight Follow 4.1.
Step towards the support mating square along a shared rank or file. Otherwise
step diagonally towards it. If the diagonal enters the valid quarter cage,
take the straight step towards the target outside the valid quarter cage.
Repeat 4.1 after Black replies. The rule uses the same geometry for all eight
final cage orientations. This decision applies to Knight Follow 4.1. The
[adoption verification](../kqk-knight-follow-king-walk-2026-11-05.md)
records the shortest walk check and the updated whole-method bound.

## Knight Follow four-square edge finish (withdrawn from the core)

On 2026-11-11 Daniel restored the fixed two-square final cage, queen cage-lock
square, king support mating square and fixed mating square. He prefers the
consistent target-position pattern shared with KRK quarter-board. This is a
presentation preference, not evidence of tested memorability. Keep the improved
king walk adopted on 2026-11-05. The four-square finish below remains a retained
experimental variation in Git history and its evidence, not a current playing
instruction. See the [restoration record](../kqk-knight-follow-fixed-finish-2026-11-11.md).

On 2026-11-05 Daniel requested starting the finish when the queen holds Black
on four neighbouring edge squares. With Qc7 against Black on e8 through h8,
the king walks to f6. Rule 4.2 mates with Qe7, Qf7 or Qg7 according to Black's
square. Use the reflected positions on the other edges. Phase three accepts
this finish alongside the existing two-square final cage. Phase two still
performs its one maximum shrink when its entry condition holds. The
[adoption verification](../kqk-knight-follow-four-edge-2026-11-05.md)
records the full playing check and the comparison with the earlier finish.

## Article scope confirmed on 2026-11-11

Prepare one article for eventual arXiv submission, combining KRK quarter-board
unchanged, the improved KRK half-board core, KQK Knight Follow with the restored
fixed finish and improved king walk, and the verification framework. This
supersedes the earlier manuscript selection of Knight Push. Submission remains
subject to the publication gate and a separate explicit submission request.

## Concrete move instructions as the article's central distinction

On 2026-11-15 Daniel requested that the paper make this central to its
presentation of the three article methods. The player follows concrete move
instructions, including explicit mating manoeuvres. Stalemate avoidance
follows from their geometric conditions, priorities and continuations,
without a separate general stalemate test or a task of finding an available
mate. A continuation can intentionally take longer when an available mate
falls outside the applicable rule. The current methods also have prescribed
early endings, so describe this as the absence of a general immediate-mate
override. Waiting moves remain part of the written procedures.

Compare the player's obligations specifically with the verified Bratko-style
strategy, whose first rules seek immediate and next-move mate and whose
nonmating rule groups explicitly exclude stalemate. Treat this as a central
design distinction. Historical uniqueness still requires the wider
literature comparison. This is presentation guidance for the adopted methods.

## Three methods frozen on 2026-11-15

On 2026-11-15 Daniel froze KQK half-board, KQK quarter-board and KQK Knight
Push, the three methods outside the article scope, so that his time goes to
the three article methods. He first had each brought to a complete state:
a companion for every method, and anything else that was missing, such as
tests. The freeze record holds that state, the meaning of
frozen and the parked tasks.

Until the article is submitted, start no new task, review or wording work
for a frozen method unless Daniel names it. Keep its automated checks while
they pass without work; if a change for an article method breaks one, drop
the frozen method from that check and record it, without repairing the
method.

## Two levels of independent AI review

On 2026-11-15 Daniel added the high-level review beside the instruction-first
review, because the latter takes long and does not suit many consecutive
runs. The high-level reviewer gets everything written about a method,
explanations and illustrated companion included, but no program and no
measured figure. It implements the method, plays every permitted game with
every permitted move, and its figures and result files must match the
author's. It also checks the companion for correctness and for coverage of
the method's main aspects, and reports where the instructions alone were not
enough. It was a
development check; the publication gate's two qualifying reviews stayed
instruction-first. Daniel
[removed the procedure on 2026-12-02](#one-name-for-the-review-and-no-high-level-procedure-2026-12-02).

## Numeric rule numbering

On 2026-10-30 Daniel adopted numeric phase/rule identifiers for **all six**
methods: 1.1, 1.2, 2.1, with R/F retained in direction branches (3.R1,
3.F1). Existing zero rules retain zero. The rook quarter-board second step
is written as rule 3.2, step 2 (compact identifier 3.2(2)). This is a label
change only; preserve every move, priority, continuation and phase.

Use the new numbers in current instructions, examples and public CLI labels.
Keep stable internal enum/model identifiers and historical evidence unchanged;
the [numbering convention and lookup](../../docs/rule-numbering.md) translates them.
Earlier dated entries below use their contemporary labels. Verify this migration
with source-equivalence and focused label/example checks; no fresh full-domain
search is required for numbering alone.

## Scientific publication scope and human testing

On 2026-10-29 Daniel removed practical testing by chess players as a publication
requirement because he cannot organise it. This supersedes the earlier mandatory
human-practice and learner-readiness requirements below. Daniel's own practice
and expert conversations may be recorded as optional, limited observations;
neither these nor new practical trials are a publication gate.

Present complete mating procedures expressed in human-readable,
human-understandable instructions, with computational verification for every
legal White-to-move starting position in the stated domain and under the stated
assumptions. Readability and interpretation still require review; they do not
establish practical usability. Do not advertise easy learning, remembering or
playing, suitability for beginners, or demonstrated usability by chess players.
State explicitly that practical usability has not been tested.

Keep two qualifying independent AI reviews, instruction clarity and boundary
review, technical verification, resolved or justified simplification questions,
an authorship/manuscript package and Daniel's decision for the exact candidate.
This change does not certify a candidate, alter playing rules or authorise
submission or deposit. The current checklist is
[publication readiness](../../publication-readiness.md).

On 2026-10-30 Daniel rejected reliance on a delegated mate-within-three
solving task for the intended basic-method presentation. A generic
mate-in-two task would retain the tactical-solving burden he objects to.
On the same day Daniel adopted an explicit replacement: keep the mating task
called by rules 1.1 and 2.1, without introducing phase zero or a startup check.
Phases still go forwards only. Divide the task into kings sharing a file and
kings sharing a rank. Keep our king fixed; prescribe the rook's setup, waiting
move (including the opposite-edge fallback) and mate, or mate immediately when
the rook is already sufficiently far from the kings' line. This replaces the
generic mate search, not the existing entry checks or ordinary phase rules.
The task is a terminating routine rather than an additional phase. Verify the
changed choices before recording a new whole-method bound. This decision does
not reinstate human-practice testing or authorize an ease-of-play claim.

## Verification framework as a contribution

On 2026-10-29 Daniel also requested that the publication describe the layered,
instruction-aware verification harnesses as part of the work's contribution.
Explain exhaustive graph coverage of permitted games and checks of rule
application, priority, continuation memory, phase exits, termination and board
history. Credit the repeated Codex and Claude Code development-review exchanges
that strengthened these checks, without conflating them with independent
publication reviews. Assess novelty against prior verification literature;
do not invent an exact review-round count or claim proof-assistant certification.
The publication note is [verification methodology](../../docs/verification-methodology.md).

## PGN delivery

On 2026-11-01 Daniel requested separate PGN files by default when providing
multiple games. Do not also create a combined all-games PGN unless he asks
for it or gives a different instruction for that task.

## Parallel work on different methods

On 2026-11-02 Daniel confirmed that parallel KRK and KQK development can
share the active development branch, and explicitly authorized merging the
remote KQK work with this chat's KRK work and publishing both. Preserve the
separate methods, decisions and measured source identities, and retain the
commits cited by their evidence.

## Illustrated companion scope

On 2026-10-29 Daniel requested separate illustrated companions for KRK
half-board, KRK quarter-board and KQK Knight Push. Introduce the visual plan
before the detailed rule-by-rule walkthrough, so readers have a concrete model
when they turn to the exact instructions. Use selected complete games with
Python-chess diagrams, phase/rule labels and explanations of the moves.
Short separate entry cases may supplement the main games. These explanations
illustrate the adopted methods and must not add playing rules.

On 2026-11-14 Daniel requested a fourth illustrated companion, for KQK Knight
Follow (formerly Knight Approach), built in the same way. This replaces the
2026-10-29 exclusion of that method.

Do not prepare companions for KQK half-board or KQK quarter-board in this
work. Leave experimental Knight Push variations unchanged.
On 2026-11-15 Daniel replaced this exclusion: before the three non-article
methods are frozen, each gets a companion, so that none is frozen in an
incomplete state. He left the wording of these companions to the assistant,
for these unpublished methods only.
The [companion index in release 0.8.0](https://github.com/dlbbld/krk-and-kqk/blob/0.8.0/docs/methods/illustrated/README.md) lists the six
repository guides, printable PDFs, PGNs and reproduction instructions.
The half-board companion uses the core method, without optional axis switching.
These companions are not evidence of tested practical usability.

Daniel clarified that rule coverage alone is not a sufficient presentation.
Select examples to expose the obstacles the method solves: why a direct
construction is unavailable, what a preparation move changes, and how the
next rule uses that change. Include an interior-queen preparation example
for Knight Push. Explain the rook preparation obstacles as well. Distinguish
the necessity of a move in the illustrated branch from a claim that every
permitted game must follow that branch.

On 2026-10-30 Daniel requested that the illustrated companions introduce each
game with its full title only once. Continuation pages retain a small game and
move-range header. Keep the orange White-move arrow and add a smaller, thinner
contrasting blue arrow for the selected following Black reply. Explain that
both arrows depict successive moves on the position before White's decision;
checkpoints and mating-result diagrams do not show a following reply arrow.

## Meaning of "publish" in chat

On 2026-10-14 Daniel defined "publish" in project chats as committing completed,
in-scope changes and pushing them to the active development branch, without
another confirmation. Record this meaning in both `AGENTS.md` and `CLAUDE.md`.
Releases, archival deposits, manuscript submissions and readiness announcements
require explicit requests for those actions and follow their existing policies.

## KRK half-board: B0 Stalemate trap

On 2026-10-28 Daniel adopted the phase-one preparation tested in
[the startup comparison](../krk-half-phase-one-options-2026-10-28.md).
Remove phase zero A/B and their three-move sequences. Phase one begins with
**B0 Stalemate trap**: for the former corner-opposition shape, move the rook
straight away from the kings' shared edge to the opposite empty edge line.
Ka3/Rb5 against Ka1 plays Rh5, then after Black's reply continues directly
with B1. Keep the existing no-half-cage phase-one entry and B1–B4 numbering.
Daniel explicitly specified that B2–B4 continue with **B1**, not B0.
No local stalemate exclusions are added. The later request to implement this
supersedes the brief deferral earlier that day.

On 2026-11-12 Daniel replaced B0 (public 1.0) with a **phase zero** for the
same corner shape, entered from the shape alone, including the starts that
already have a rook half cage: **0.1 Stalemate trap** mates with three rook
moves, one rule with a rank case and a file case, rank first. Phase one is
1.1–1.4 again. See
[the decision](../krk-half-phase-zero-2026-11-12.md).

On 2026-11-14 Daniel split that rule: **0.1 Stalemate trap - sharing a rank**
(with the condition "If the kings share a rank") and **0.2 Stalemate trap -
sharing a file** (no condition), each a three-move manoeuvre. 2.R5/2.F5 make
the check the rule's own move, followed on refusal by a two-move manoeuvre.
Instructions give moves; a statement such as "keep our king where it is"
belongs in a note or is left out. Play is unchanged. See
[the decision](../krk-half-wording-2026-11-14.md).

Daniel also named KRK quarter-board C1 and B1 **Stalemate trap**. Its rook
quarter cage definition and accompanying note both use **two times two
squares** for the existing excluded block. This wording preserves the
exclusion and does not adopt the unsuccessful quarter-board simplification.

## Knight Push development baseline

On 2026-10-27, after development release 0.5.0 reached main, Daniel authorized
a one-to-one duplicate of Knight Approach named **KQK Knight Push** on
`codex/knight-push`. Keep its controller, method-specific helpers, tests,
instruction document and document model separate, so future Knight Push edits
do not alter Knight Approach. The initial copy retains every playing rule,
priority, continuation and permitted choice. This authorizes preparation of
the independent baseline, not additional pushing rules or removal of existing
methods. Release 0.5.0 remains the preserved checkpoint.

On 2026-10-27 Daniel requested copying KQK quarter-board's phase two into
Knight Push immediately after phase one, temporarily numbered **phase 1.5**
so the existing later phases keep their numbers. Keep A1's entry condition,
minimum cage-size choice, safety, same-corner requirement and mate ending;
its nonmating continuation proceeds to Knight Push's phase two. Phase one's
successful cage-building continuations proceed to phase 1.5. Daniel specified
written instructions only for now; the controller, verification model and
updated measurements remain pending.

Daniel next requested **phase 1.6** after phase 1.5, selecting rank or file
play from the queen quarter cage's dimensions: fewer ranks than files means
rank play; fewer files than ranks means file play; equal dimensions permit
either. Keep the chosen direction. A1 now proceeds to phase 1.6, superseding
its direct phase-two continuation above. Selection plays no move and then
proceeds to the existing phase two. Later phase numbers stay unchanged;
the written-instructions-only scope continues.

Daniel then sketched Knight Push's first rank instruction, FR1, within phase
1.6: move the queen to knight distance from Black's king while reducing or
preserving the number of ranks spanned by the queen quarter cage. Daniel
explicitly added that the move must keep a queen quarter cage with the same
corner. If White's move creates the final cage, continue with M1 after Black's
reply. Defer a rank-count definition. Selection now leads into the chosen direction's
instructions, superseding the provisional immediate phase-two continuation.
This is a partial written phase: remaining rank and file rules and the other
continuations have not yet been specified. Do not supply them unasked.

Daniel next requested that a queen one-rank quarter cage created by FR1
continue into KQK quarter-board's phase-four finishing instructions. Retain
the existing final-cage continuation to M1; otherwise the one-rank result
continues with L1 after Black's reply. The quarter-board L1–L4 phase is copied
into Knight Push as temporary phase 3.5, preserving phase four for mate.
This remains written development work only.

Daniel also sketched rank instruction FR2 for a queen on an edge file with
Black's king at knight distance. He explicitly approved correcting the move
direction from file to rank: move along the queen's rank to another square
at knight distance. Keep a short note that the queen quarter cage's corner
changes to its horizontally opposite corner. Qa5/Kb7 → Qc5 belongs only in
the explanation, not the playing instruction. Daniel wants selective notes
for crucial or special cases, rather than explanations of every rule.
FR2's continuation and the rest of the partial phase remain unspecified.

Daniel next requested FR3: if our king is not at king distance one from the
queen, move it to a square outside the queen quarter cage that reduces its
king distance to the queen. Daniel explicitly approved FR4 as the final,
unconditional rank rule: "Our king is at king distance one from the queen.
Move our king to another square outside the queen quarter cage that is also
at king distance one from the queen." This corrects the dictated references
to the black king and knight distance. FR4's opening describes the guaranteed
position rather than adding a condition. No continuation has yet been
specified for FR3 or FR4.

Daniel requested a separate measurement of inserting a single maximum-shrink
step after Knight Approach phase one. The
[entry experiment](../kqk-max-shrink-entry-2026-10-27.md) covers every
legal start, tied shrink and Black reply. Of 29,848 distinct resulting
White-to-move boards, 704 fall outside already having a final/one-line cage,
already being at knight distance or immediately reaching knight distance.
All 704 have Black in a corner and can create the final cage directly.
This is research only: no Knight Approach rule, controller or continuation
has been changed, and no replacement method's complete bound is claimed.

Daniel then explicitly requested replacing Knight Approach phase two with
the quarter-board maximum-shrink phase. The literal replacement passes and
is adopted: A1 makes one maximum shrink with the same corner, keeping all
tied minimum-area moves and the existing local safety condition. If it does
not mate, proceed to phase three after Black's reply; skip phase two if no
smaller cage is available. K1–K3 are removed. The existing F1–F5 and M1/M2
rules are unchanged; no extra corner or one-line finishing instruction was
needed. All 144,508 starts mate under every choice and reply, maximum 33
White moves, with document alignment and both-turn repetition checks passing.
The [adoption record](../kqk-knight-max-shrink-adopted-2026-10-27.md)
retains the exact trial and adopted source identities. Knight Push remains
separate: this does not change its controller or copied tests.

Daniel's final Knight Push handoff request on 2026-10-27 replaces the
intermediate layout above with an instruction skeleton of four phases:
phase one builds the queen quarter cage; phase two is former phase 1.5's
maximum shrink; phase three is former phase 1.6's rank/file selection and
pushing instructions; phase four remains mate. Remove the copied K1–K3
preparation, the old F1–F5 phase and temporary phase 3.5's L1–L4 finish.
FR1 now tests only for the final cage and keeps its M1 continuation; remove
its one-rank-cage branch. Add FF1–FF4 by rank/file reflection, including the
vertical corner-change note for FF2. Do not add the unfinished continuations
or rank/file-count definitions. Remove superseded baseline explanations and
example games from the skeleton, retaining the requested special-case note
and its explanation. The controller and model remain the separate release-
0.5.0 baseline. Daniel requested publishing this completed written skeleton
by commit and push to `codex/knight-push` for Claude Code to take over.

Later on 2026-10-27 Daniel adopted three Knight Push corrections. Phase
three's entry also requires no final cage, so a final cage from C1 or A1
continues in phase four. FR1's non-final branch and FR2–FR4 continue with FR1
after any Black move; FF1–FF4 continue with FF1. FR3/FR4 and FF3/FF4 never
move our king to a cage lock square of the queen quarter cage's corner: with
Qc6 against Ka7, Kd7 would block Qd7 after ...Kb8 and repeat the position.
The controller now implements the four phases; the document model does not.

Daniel then added FR3 after FR2 for Black shuttling between a corner and its
diagonal neighbour, where FR1 cannot reach the final cage: "If a queen move
can create the final cage, play it - Then after any Black move, continue with
M1." FF3 mirrors it. The former FR3/FR4 and FF3/FF4 are now FR4/FR5 and
FF4/FF5, keeping their cage-lock exclusion and FR1/FF1 continuations.

Daniel next replaced that FR3/FF3 with KQK quarter-board R1 as the first rank
and file rule, FR1/FF1, continuing with FR1/FF1 instead of L1; quarter-board
phase four is not copied. He adopted the added condition that there is no
queen one-line quarter cage: without it, R1 moves the queen back and forth
along an existing one-line cage (Qd7 against Kf8 plays Qc7). Knight distance
and the edge inversion are now FR2/FF2 and FR3/FF3. FR1 includes R1's safety
condition, so the queen is no longer left unguarded next to Black's king.

Daniel then replaced FR4/FR5 and FF4/FF5 and removed their cage-lock
exclusion. The waiting move target is the square diagonally next to the
queen opposite the one in the queen quarter cage, always determined from the
current position. FR4 brings our king closer to it; FR5, with our king on it,
moves our king one square while staying next to the queen. With Qb4 against
Kd3/Kc2 the target is a5, so our king no longer blocks Qa3. The complete
check now mates from all 144,508 legal starts, at most 30 White moves.
Daniel approved the (*) one-move marker on FR3/FF3, which always allow
exactly one move.

On 2026-10-28 Daniel named Knight Push phase three **create the final cage**
and explicitly requested the direction-specific terms in its instructions:
FR1 makes a **queen one-rank quarter cage**, and FF1 makes a **queen one-file
quarter cage**. Use that same specific cage in each rule's condition and
destination, not just its title. The controller and document model now
restrict the first rule to the held playing direction's cage orientation.
Other rules, priorities and continuations are unchanged. The former generic
one-line rule sometimes chose the opposite orientation, so this is a requested
restriction of permitted moves, rather than a vocabulary-only equivalence.
The verification record
confirms all 144,508 starts still mate, maximum 30 White moves, with mean
longest game 12.989869073, document alignment and no third board visit.

## Daniel decides additional method corrections

On 2026-10-25 Daniel closed the KQK half-board close-wait and higher-priority
sideways-shrink investigations and explicitly retained the adopted method
as it stands. Do not adopt the experimental 40- or 45-move variants,
their fallbacks or the early sideways rule. Preserve the already approved
wording and continuation changes; the experiments never replaced the
adopted playing logic. Retain the research evidence as unadopted history,
with no pending adoption decision or further investigation requested.

On 2026-10-25 Daniel set the sequence for a proposed **KQK Knight Push**
method: finish the current review findings and the upcoming release under
the existing release policy, then begin the new method for a later release.
Its goal is queen-led pushing along a rank/file cage to the final cage,
followed by the king-supported mate. If successful, it is intended to
replace the three KQK methods, not the KRK methods. This records future
direction, not an adopted algorithm or permission to start implementation,
remove current methods or bypass publication readiness. The deferred tasks
and Daniel's example game are retained in [TASKS.md](../../TASKS.md).

On 2026-10-15 Daniel clarified the earlier loud-notice requirement for both
Codex and Claude Code. Explicitly requested method changes need ordinary
progress updates, not a loud warning. The warning concerns additional
corrections an assistant discovers while checking or implementing his proposal.

Daniel further clarified that this must not discourage initiative. Both
assistants are free to make recommendations, check them and test isolated
experimental variants within the task's scope, without prior agreement.
Keep recommendations and experiments distinct from the adopted method. The
approval boundary is adoption, not investigation.

If a proposal leaves cases unresolved, say **"Method correction proposed!"**
prominently, describe a concrete failure, the proposed correction and affected
rules, and explicitly ask whether Daniel agrees to adopt it. Make that decision
request prominent enough that he notices and understands the proposed change.
Wait for his explicit agreement before changing the adopted instructions or
production controller. Merely
announcing a correction does not authorize it. A request to implement or check
his proposal is not permission to repair it, even when the assistant believes
the correction would help. Continue independent, already authorized work where
possible. Added steps, exclusions, priorities, phase entry/exit conditions and
continuations all count, including safeguards inside code or checkers.

Do not fix Daniel's method unasked or disclose such a fix only afterwards.
Correcting implementation code to match already approved written instructions
is ordinary implementation work. Record this distinction in both `AGENTS.md`
and `CLAUDE.md`; it supersedes the earlier warning for every method change.

On 2026-10-17 Daniel explicitly discarded the earlier KQK quarter-board
method that copied the rook method and required king-queen connection.
Remove its controller, CLI access, dedicated checkers/tests, records and
obsolete tasks. Its history remains in Git; do not restore it as a fallback
or confuse its measurements with the new draft. The current quarter-board
instructions are the separate unconnected method under development.
Test the written assembly without adopting unrequested repairs.

On 2026-10-17 Daniel asked for the controller to cover every phase and for
any other missing code. `kqk::quarter::Play` now implements phases zero to
five with each rule's written continuation; where the text supplies no move it
supplies none. The complete method mates from every legal start within 36
White moves; see the complete verification.
Simplifications measured there (dropping Z2 or phase two, an explicit B2
exit, the forbidden-cage wording) are proposals for Daniel's decision.

## Knight Approach renamed Knight Follow

On 2026-10-31 Daniel renamed the KQK Knight Approach method to **Knight
Follow**: its central rule follows Black's king at knight distance, and
"approach" is used for king moves elsewhere. The rename covers the current
branch throughout (method document, controller module, `--knight-follow`
option, method keys, checks and documents). Release 0.5.0 and earlier records
keep the old name; no move changed.

## KQK quarter-board: king-target manoeuvre with edge opposition excluded

On 2026-10-31 Daniel adopted the measured king-target manoeuvre and his
edge-opposition condition, replacing the proposed corner-pattern exception.
After the two queen rules, 3.3 tries a legal king step onto a queen shrink
target, except when Black is on an edge and that destination puts the kings
in opposition. Complete the remembered guarded rank/file queen restoration
after Black replies, using the corner on Black's side of the queen's current
lines. After the queen move, a one-line cage continues to phase four after
Black's reply; otherwise restart 3.1. The former approach and same-target
support rules are now 3.4 and 3.5 and remain the fallbacks. Keep queen shrink
target as the adopted term. Do not add a separate corner-pattern or general
stalemate check. All permitted choices and replies were measured in the
research and adoption record.
The tested maximum is 30 White moves; record the adopted build's verification
against its exact committed source before treating that bound as new evidence.

## King and queen shrink targets

On 2026-10-31 Daniel renamed the KRK quarter-board's **shrink targets** to
**king shrink targets** and the KQK quarter-board's to **queen shrink targets**.
The names distinguish their roles: the KRK manoeuvre moves our king onto a
target before the rook restores the smaller cage; in KQK our king supports a
target from beside it so the queen can shrink onto it. This is a terminology
change only: preserve the target squares, move choices, priorities and
continuations. Use the names in current instructions, explanations, examples
and public rule titles; retain stable internal identifiers and historical
review inputs and evidence. This specific distinction supersedes the short
"shrink targets" names in the group-vocabulary decision below; the general
permission for shared names across KRK and KQK remains.

## Terms unique within KRK and within KQK

On 2026-10-31 Daniel relaxed term uniqueness from all methods to each group:
the KRK methods and the KQK methods. The queen/rook prefixes are dropped
(quarter cage, one-rank/one-file/one-line quarter cage, quarter cage size,
rank/file/half cage, shrink targets) and queen knight distance becomes knight
distance. "Final rook target" and "final king target" keep their piece words,
which distinguish two targets. The glossary uses group-qualified headings
where both groups share a short name; the paper's comparative prose may still
say rook or queen quarter cage.

## Valid and invalid cages

On 2026-10-31 Daniel adopted explicit valid/invalid cage terminology wherever
an exclusion was previously part of the cage definition. Quarter cage now
names the broad geometry. A valid KRK quarter cage excludes two times two
squares; an invalid one is exactly that block. A valid KQK quarter cage
excludes the queen's knight-move corner blocks; those blocks are invalid.
KQK half cages are invalid when Black is in a corner and the queen is at
knight distance from Black; its stronger phase-one safeguard is retained.
KRK half cages have no corresponding exclusion and are unchanged.

Building, shrinking, retaining and phase-exit tests explicitly require valid
cages. The one-rank/one-file/one-line quarter types and final cage remain
valid-only types, preserving their former scope. King/rook connection checks,
trap priorities, temporary cage loss during the rook manoeuvre and its final
waiting continuation are unchanged. This is a presentation refinement, not a
new player safeguard or a change in permitted play. Existing controller/model
cage predicates continue to test valid cages. See the
[adoption record](../cage-validity-terminology-2026-10-31.md).

## KQK phase four: shorter 4.1 and 4.2 wording

On 2026-10-30 and 2026-10-31 Daniel approved shorter wording for rules 4.1 and
4.2 in Knight Push and KQK quarter-board, with the same permitted moves. 4.1
moves the queen to the cage lock square if the square is guarded by our king
or not attacked by Black and the move makes the final cage. 4.2 first names
the line from the cage type: "With a queen one-rank quarter cage, the line is
the queen's rank; otherwise, with a queen one-file quarter cage, it is the
queen's file." Its "If" condition follows. Daniel chose this case-first form
over starting the rule with "If"; the rule-form check accepts it as an
approved preparatory step. The same-corner conditions remain: without them,
moves to a safe lock square or along the line could pass Black's rank or file
and change the cage's corner.

## KQK Knight Push: one-line cages continue in a new phase four

On 2026-10-30 Daniel adopted the Knight Push change in
the specification:
1.1 proceeds to phase four with a queen one-line quarter cage, otherwise to
phase two; phase three ("create the queen one-line quarter cage") is entered
only without one; 3.R1/3.F1 reach knight distance and, when not final, send a
one-line cage to 4.1; 3.R2/3.F2 make the one-rank/one-file cage by one queen
step, without the former condition about an existing one, and continue with
5.1 or 4.1; phase four is KQK quarter-board's phase four; mate is phase five.
Rule 1.2 and phase two's start behaviour are unchanged. Measured in two steps:
all 144,508 starts mate within 30 White moves (mean 12.918 after the phase-four
step, 13.022 after the rule swap; 293,968 states), and no phase-three rule is
applied to a one-line cage. The companion gained two phase-four walkthroughs
and a 4.4 entry case.

On 2026-10-30 Daniel approved explicit rank-count and file-count definitions
for Knight Push: count from the queen's rank/file to the queen quarter cage's
corner rank/file, including both boundary lines. Use those counts for the
existing direction comparison. This makes the current inclusive geometry
explicit and changes no playing move or continuation. A queen one-rank quarter
cage therefore has rank count two; a queen one-file quarter cage has file
count two.

## KQK quarter-board: a one-line cage after 1.1 goes to phase four

On 2026-10-30 Daniel changed rule 1.1's continuation: after Black's reply,
proceed to phase four if there is a queen one-line quarter cage; otherwise
proceed to phase two as before. The one-line cage is the goal, so reaching it
switches directly to the one-line instructions. All starts still mate within
37 White moves; see
the decision record.
The same idea for KQK Knight Push (a new phase four, mate becoming phase
five) is a separate, not yet adopted step.

## KQK quarter-board: keep the same shrink target supported

On 2026-10-17 Daniel approved the unconnected quarter-board R3 restriction:
when our king is already supporting a queen shrink target, its waiting move
must continue guarding that same target. Merely remaining at distance one
from either target permits switching support indefinitely. Kb1/Qa2 against
Kc3 allows A1 Qb2+ Kc4; the former R3 allowed Ka2 Kd3 Kb1 Kc4, repeating.
The approved restriction excludes those target-switching king moves. A1
still allows diagonal maximum shrinks; phase three R1 remains a one-square
orthogonal shrink. This does not approve any further rule correction.

Daniel subsequently approved F6 in phase four: when no earlier F rule supplies
a move, use the first applicable R1 or R2 instruction, then return to F1 after
Black's reply. A two-line cage can still have Black away from a board edge,
as in Ka1/Qc2 against Kb4; no queen move can immediately create a one-line
cage in that position. F6 continues the one-square shrink or king support
approach within phase four. It does not re-enter phase three, use that phase's
exit condition, or add R3 as another fallback.

Daniel then explicitly corrected F6 to use R1, R2 and R3, in that order.
This supersedes the earlier R1/R2-only restriction; retain the return to F1
after Black's reply. Checking whether this makes F2–F5 redundant is a
separate removal experiment, not permission to delete those instructions.

Daniel explicitly added the forbidden-cage exclusion to R1 on 2026-10-17.
Kb5/Qc6 against Ka7 otherwise permits Qb6+ Ka8, a forbidden two-square
cage. R1 retains the cage requirement but no longer asks the player to
compare cage sizes: a one-square orthogonal move towards Black already
reduces one interior dimension by one. This exclusion also applies when
F6 invokes R1; it does not change the shrink-target definition or remove
any of the special F rules.

On 2026-10-31 Daniel replaced the orthogonal-only one-square shrink, now
rule **3.2**: if a one-square **diagonal** queen move towards Black satisfies
3.2's conditions (a square guarded by our king or not attacked by Black,
retaining the valid quarter cage with the same corner), play it; otherwise move
one square along the queen's rank or file. A diagonal step shrinks both
dimensions, so this gives the largest one-square shrink without asking the
player to compare cage sizes. He explicitly declined wording it as "make the
smallest valid quarter cage". This supersedes, for 3.2 only, the
orthogonal-shrink statements above; 2.1 and 3.1 already allowed diagonals.
See the adoption record.

Daniel also approved two phase-five corrections on 2026-10-17. L1 and L2
must not move the queen past Black's rank or file. Landing on that line
is still allowed; it can be mate. A safe move alone need not establish the
final cage: Ka1/Qg8 against Kh6 permits Qg4 Kh7 and leaves a larger cage
at the opposite corner. L3 chooses the available outside king destination
with the smallest king distance to the support mating square, rather than
requiring immediate distance reduction. For Ka1/Qb2 against Kd1, Ka2 is
needed even though its distance to g3 is unchanged. Retain L3's explicit
step to distance one if our king already occupies the support mating square.
Phase six's M1/M2 instructions are unchanged.

On 2026-10-17 Daniel replaced the separate reduction and one-line phases
with a merged phase three, entered when there is no one-line cage. R0 is
the former F1: create the smallest available one-line cage, excluding the
forbidden cages. R1, R2 and R3 each return to R0 after Black replies.
The old F2–F6 instructions are removed. Daniel explicitly approved extending
queen shrink targets to dimensions of two as well: a target exists whenever
that interior dimension is greater than one. This supersedes the earlier
F-phase structure and target restriction. The line-following phase is now
phase four, and the fixed-square mating phase is phase five. This approval
does not authorize any further method correction.

Daniel then renumbered the merged phase without changing its order or behavior:
R0 becomes R1, R1 becomes R2, R2 becomes R3, and R3 becomes R4.
Current instructions and code use R1–R4; the preceding historical decisions
and superseded research models retain the numbering used at the time.

On 2026-10-17, after the complete-controller review, Daniel kept Z2 so
phase zero remains a comprehensive corner finish, and kept phase two A1
for its faster play. He approved B2's explicit conditional exit: after any
Black move, proceed to phase two if there is a cage; otherwise continue
with B1. This check belongs only to B2's continuation. B3 still returns
to B1. Daniel requested testing R1 with only one-square queen moves,
orthogonal or diagonal. That restriction remains an isolated experiment
until adopted; the current R1 controller and instructions are unchanged.
Forbidden-cage and cage-definition wording are deferred for discussion.

Daniel subsequently adopted the one-square R1 proposal: the queen moves one
square along its rank, file or diagonal to create the smallest eligible
one-line cage, excluding forbidden cages. All tied candidates and the existing
continuation remain. No separate no-crossing condition is needed: a one-square
move cannot cross Black's rank or file without landing on it, which would not
create a cage. The earlier experiment remains a historical measurement of
the proposal before adoption.
The adopted-version verification
passes all 144,508 legal starts, maximum 37 White moves, including a separate
threefold-history check. This supersedes the earlier 36-move bound for the
unrestricted R1 version.

Daniel subsequently adopted "a cage of six squares" as the quarter-board
forbidden-cage definition, using the existing inclusive cage-size count.
The words give Ka8/Qc7 as one example; the assessment of the six-square
positions belongs in the explanation, rather than an example-and-reflection
instruction in the definition. The finishing-squares table also belongs in
the explanation. This is equivalent to the former two-interior-square
exclusion and does not change the permitted moves.

## KQK finishing terms and fixed mating square

On 2026-10-25 Daniel requested that the KQK quarter-board corner-preparation
examples belong in the explanation if the instructions are precise without
them. ZB1–ZB3 use the shared finishing tables: ZB2 identifies the blocked
cage lock line, and ZB3 uses the other cage lock square for the remembered
corner. The coordinate examples now appear only in the explanation.
A focused geometry check covered all 16 blocked-line placements at the four
corners and their 32 Black replies; no move or continuation changed.

On 2026-10-23 Daniel adopted the same two direct definitions in KQK
quarter-board and knight approach: "Final cage. A one-line cage with our
queen on its cage lock square" and "Cage lock square. The square specified
in the table for the cage's corner and rank or file orientation." Give both
methods the same one-line-cage definition and rank/file finishing tables.
The table supplies the lock square independently of final confinement;
recognizing the final cage no longer asks the player to count squares
controlled by the queen or king. Preserve the existing playing rules and
continuation timing. This is separate from the unadopted proposal for a
common phase-zero presentation.

On 2026-10-15 Daniel accepted the half-board review's K1 and K2 example
corrections and specified consistent terms: **cage lock square** for the
queen's corner-finishing square, **support mating square** for our king's
finishing square, and **mating square** for the queen's final destination.
The ordinary half-board king target is now the **king approach square**.
These names replace the competing post/target terms in that document.

Daniel also requested replacing the cage-knight target band and band distance
with the same single support mating square. Keep the queen on the cage lock
square, take our king to the support mating square using closest available
king destinations outside the cage, then move the queen to the mating square.
For the a8 corner with Qd7, the support mating square is b6 and the mating
square is b7. The latter is always the diagonal neighbour of the corner.
This supersedes the older T1–T3 band finish and M1's choice of any mate.
The separate phase-zero Z1 mating shortcut is unchanged. Daniel accepts a
longer line in exchange for simpler instructions. This change concerns the
cage-knight method; do not silently adapt the unfinished quarter-board draft.

Daniel subsequently explicitly requested the same fixed-square finish for the
KQK quarter-board development method: remove the target band and band distance,
take our king to the support mating square, then move the queen to the mating
square. Use the existing shared finishing coordinates and keep this method's
controller independent. Publish this requested change by commit and push.
This supersedes the earlier scope exclusion for the quarter-board finish; it
does not authorize correcting the draft's unrelated known failures.

## KQK half-board: rebuilt around the check push

On 2026-11-01 Daniel decided to build the half-board check push experiment
into the KQK half-board method itself, replacing the earlier method instead of
keeping both, step by step. Step one adopts **2.R5/2.F5 Check push** with the
1.1 corner exclusion; king approach and wait become 2.R6/2.F6 and 2.R7/2.F7.
All starts mate, maximum 31 White moves. See the
record. On 2026-11-02 Daniel
approved step two: 2.R1/2.F1 prefer knight distance from Black among squares
that tighten equally far (maximum 31, mean 13.755;
record). The same day
he approved step three: new 2.R6/2.F6 move the queen along its line to knight
distance from Black under the board pattern, before king approach (now
2.R7/2.F7) and the wait (now 2.R8/2.F8); maximum 26, mean 11.771
(record). The experiment
file `src/kqk/half_check.rs` remains for comparison.

## KQK half-board: crossing tightening and close wait

On 2026-10-31 Daniel adopted, for now, two queen-move changes: 2.R2/2.F2
cross Black's line to the square at knight distance from Black instead of
running to the far edge, and 2.R6/2.F6 move the queen next to Black's line
on our king's side when one king's line lies between the queen and the other
king. He approved the corner exclusion from 1.1 for the new wait after the
measurement showed stalemates without it. He intends to change the method
further, because he does not want the queen to run away in the remaining
ordinary waits. See the record.
The same day he replaced the edge wait after the corner exclusion with a move
one file (rank) further, when the queen is not already there (Kc6/Qe7 against
Kb8: Qd7, not Qh7).

## KQK half-board: separate special and standard checks

On 2026-10-25 Daniel approved separating B1's exclusion from its move
condition. First exclude queen destinations a knight's move from a corner
if Black's king is in that corner or at king distance one from it. Then
test whether the queen can make a cage on a remaining square that Black's
king does not attack or that our king guards. Keep the three existing
minimum-cage choices and the mate-or-phase-two continuation. This removes
the ambiguous combination of "or" and "and" without changing the excluded
destinations, permitted moves or controller.

On 2026-10-25 Daniel approved closing the gap left by the removed evade
rules. The current KQK half-board rules are FR1–FR6 and FF1–FF6:
former FR4/FF4 become FR3/FF3 (diagonal check), FR5/FF5 become FR4/FF4
(straight check), FR6/FF6 become FR5/FF5 (king approach), and FR7/FF7
become FR6/FF6 (wait). Update current instructions, displayed controller
labels and current checker references. Moves, priorities and continuations
remain unchanged. Earlier decisions, measured evidence and experimental
checkers retain the numbering of the versions they describe; the FR3/FF3
evade rules mentioned in those records remain removed.

On 2026-10-25 Daniel explicitly requested the distance in FR4/FF4: the
queen is "two squares diagonally inward from that corner". The existing
cage and edge-opposition conditions force that distance: rank play has
Ka5/Qc6 against Ka7 and its three corner reflections; file play has the
four transposed positions. This clarifies the written condition without
changing the controller, moves, priority or FR1/FF1 continuation.

On 2026-10-25 Daniel renamed FR4/FF4 **Diagonal check** and FR5/FF5
**Straight check**, describing the queen's movement directly. Use these
titles in the instructions and displayed controller labels. Conditions,
moves, priorities and continuations are unchanged; earlier records retain
their historical special/standard names.

Daniel also clarified the diagonal-check conditions on 2026-10-25: FR4
begins with the kings in opposition on an edge file; FF4 uses an edge rank.
Black is one square from a corner and the queen is on that corner's diagonal.
Keep the existing diagonal move, direction away from Black's file/rank and
FR6/FF6 continuation. This makes the rank/file scope explicit.

On 2026-10-15 Daniel approved replacing the overbroad "knight distance from
any board corner" exception with a separate visible rule. FR4 Special check
requires opposition, Black next to a corner on the board edge, and the queen
on that corner's diagonal. Move the queen one square diagonally onto Black's
rank, away from Black's file. FR5 Standard check moves the queen one square
along its file onto Black's rank. Both continue with FR6 after Black replies;
FR5 states the edge-rank mate first and continues only on another rank.

Apply the reflected rule to file play as FF4/FF5, exchanging rank and file.
The king approach and waiting rules become FR6/FR7 and FF6/FF7. Keep the
removed FR3/FF3 numbers unused. Ke4/Qg5 against Ke6 must now use FR5 Qg6+;
Kb6/Qd7 against Kb8 uses the standard Qd8 mate. This narrows the diagonal
rule as well as splitting its presentation. Verify every permitted choice
and reply before recording the changed method's bounds. Other method
controllers and their rule numbers are unchanged.

Daniel then explicitly set both check continuations to the king approach:
FR4/FR5 continue with FR6, and FF4/FF5 continue with FF6 after a nonmating
check. The complete graph confirms that every nonterminal reply already
selects that king approach; the skipped tightening and checking rules supply
no move. This changes the written continuation without changing permitted play.

On 2026-10-25 Daniel superseded those direct king-approach continuations:
FR4 and FR5 now restart with FR1 after Black's reply, and FF4 and FF5
restart with FF1. Keep FR5/FF5's immediate mate endings. This aligns the
instructions with the common restart scheme and the controller's existing
scan from the first rule of the held direction; no controller change is
needed. Do not recheck phase entry or repeat direction selection.

## Common instruction-reading guidance

On 2026-10-27 Daniel chose explicit piece qualifiers instead of a terminology
exception. Use "rook one-rank quarter cage", "rook one-file quarter cage"
and "rook one-line quarter cage", with the corresponding queen names in
both queen quarter-cage methods. Use "rook quarter cage size" and "queen
quarter cage size" where each method uses size. These are distinct named
terms in the glossary, with identical definitions wherever the same qualified
name is used. Preserve their inclusive dimensions and all playing rules;
this is a vocabulary change, not a method change. Historical review inputs
and measurement records retain their original vocabulary.

On 2026-10-27 Daniel requested removing completed findings from the current
review compilation, including the handled section-six Codex/Grok table.
Retain original reports and permanent adoption records. FR2/FF2's unnamed
attacker in KRK half-board is accepted from context; no added Black-king
wording is requested. Teaching and explanation suggestions stay deferred.

Daniel also requested removing the defined term "Inward" from knight
approach after splitting inversion by edge rank/file. The shared mating
square definition is now "The square diagonally next to the corner".
Consequently neither queen quarter-board nor knight approach needs an
Inward definition. Keep that term in methods that still use it. The remaining
ordinary explanatory uses in knight approach are rephrased without adding
teaching material. Mating squares and all playing moves are unchanged.

On 2026-10-27 Daniel split knight approach F2 into two explicit rules:
F2 "Invert from edge rank" moves the queen along its file to knight distance
when it stands on an edge rank and Black is at knight distance; F3 "Invert
from edge file" uses the reflected rank move from an edge file. Both continue
with F1 after Black replies. Former F3 Follow becomes F4; former F4 King march
becomes F5. Keep F1's priority, both inversion uniqueness markers and all
existing continuations. Update current controller, document-model and checker
references; historical records and pinned experimental checkers keep their
original numbering. Check this split specifically, without running the full
method-check suite for the wording and label changes.

On 2026-10-27 Daniel explicitly set KQK quarter-board R3's wording: if our
king is at king distance greater than one from both queen shrink targets,
choose the nearer one by king distance, or either target if tied. Move our
king outside the queen quarter cage, reducing its king distance to the chosen
target, then after any Black move continue with R1. Retain R3 as the approach
rule and R4 as the final supporting rule; no reordering is adopted. This
closes the review's R3 nearest-target wording finding without new move checks.

On 2026-10-27 Daniel clarified the final-rule form: the last rule of a phase
or selected direction does not start with "If". Knight approach K3 states
"There is a one-line cage", then gives the queen move. KQK quarter-board R4
states "Our king is at king distance one from a queen shrink target", then
gives the supporting king move. These state the reached position rather
than adding a player check. KRK quarter-board MR2/MF2 give only the rook move,
with no statement about Black standing on the other target-cage square.
Keep rule order, moves, priorities and continuations. This supersedes the
earlier permission for a final rule to start with "If" and the blanket ban
on declarative openings for these approved final-rule statements. Daniel
explicitly requested no new move verification for these wording changes.

On 2026-10-27 Daniel adopted inclusive dimensions for the shared quarter-cage
line definitions. Define one-rank cage first as a rook or queen quarter cage
whose squares lie on exactly two ranks, then one-file cage with exactly two
files, then one-line cage as either of those. Use the same definitions in
KRK quarter-board, KQK quarter-board and knight approach, through the glossary.
Queen shrink targets likewise use total cage dimensions greater than two
files or ranks instead of more than one interior file or rank. These are
equivalent counts including the piece's boundary line; cage recognition,
permitted moves and controller logic are unchanged. No explanation section
is changed by this clarification.

On 2026-10-26 Daniel approved the KRK half-board review's B1 clarification:
compare depths separately for rank cages and file cages, keeping all moves
tied for the minimum in each direction. When both types can be made, either
direction's minimum remains eligible even when their depths differ. This
clarifies the existing choices; no controller change is required for B1.

Daniel subsequently decided to retain the existing KRK half-board attack
conditions in FR1/FF1 and B2–B4, for ease of play and memorization. Revert
the proposed guarded-destination changes to the controller and wording.
Keep B1's separately approved per-direction minimum clarification. The
guarded-destination proposal is closed; no further work is requested.

Daniel clarified on 2026-10-26 that equivalence in reached play does not
excuse code that follows different continuations from the instructions.
The example implementation must obey the written control flow, including
direct named-rule continuations and the prohibition on returning to an
earlier phase. Correct the implementation, even if all reached games remain
unchanged; do not dismiss such discrepancies as harmless or merely wording
questions. KRK half-board now remembers B2–B4's direct B1 continuation
separately from B1's phase-two continuation and the held phase-two direction.
This corrects code to the approved instructions, without changing the method.

Daniel also approved making KRK half-board FR5/FF5 explicit: determine the
king approach square anew from Black's current position each time the rule
is considered. The controller already recalculates it. He deferred work on
the methods' explanations and diagrams until the methods work; this pass
concerns the playing instructions and their faithful implementation.

For KRK quarter-board's delegated mating task, Daniel kept the task on
2026-10-26 and approved explicit wording that any forced mating sequence
finishing within the whole task's three-White-move budget is permitted,
even if a shorter mate is available. The existing decreasing allowance
and controller choices are unchanged. Fuller teaching of the short mates
is deferred; it must not distract from completing the main method.

Daniel approved the memory-free corner lookup for KRK quarter-board R2 on
2026-10-26. After Black's reply to the king step, identify the corner on
Black's side of both the rook's rank and file, then move the rook to a square
guarded by our king that restores the rook quarter cage at that corner.
Do not require corner memory across Black's reply. Retain the pending second
step, the two-move manoeuvre and the existing after-rook continuation.
The controller explicitly applies that current-board corner condition.

Daniel closed the KRK quarter-board review's B4 shared-line finding on
2026-10-26 without requesting a change. B4's continuation returns to B1
or proceeds to phase three, rather than repeating B4 unconditionally.
The completed checks found no missing next move, and the reviewed code
likewise supplies no B4 candidate when no line is shared. Retain this as
a resolved completeness question, not an open wording or implementation
defect. No explanation work is requested for this finding.

Daniel closed the KRK quarter-board 2×2 overlap finding on 2026-10-26:
use the one-rank instructions when there is a one-rank cage, otherwise
the one-file instructions. Make "otherwise" explicit in the written file
branches. The controller already chooses rank play when both dimensions
are one, so no playing logic changes. He also renamed FR4/FF4 to
"Temporary backward step for king opposition" in the instructions and
displayed controller labels. Preserve both rules' conditions, moves,
priority, unique-move markers and continuations. Explanations remain deferred.

On 2026-10-27 Daniel added a template rule for conditions, recorded in
[instruction-structure.md](../../instruction-structure.md): a rule with a
condition states it with "If"; a rule without one starts with its move and
must be the last rule reached by reading in order. Never state a condition
as a fact before a colon, as in the former "The queen is not in a corner:
move it to a corner". This supersedes the colon forms previously adopted
for KRK half-board B3 and knight approach K3. All five methods were rewritten
to match: B3 in both half-boards and KQK quarter-board, KQK half-board
FR2/FF2, KRK half-board FR3/FF3, knight approach K3, KQK quarter-board ZB2
and KRK quarter-board MR1/MR2/MF1/MF2. Approved preparatory steps before the
"If", in KQK half-board B1 and KRK half-board FR5/FF5, remain; KRK
quarter-board 3.2 and KQK quarter-board 3.3 gained one on 2026-11-14. Play is
unchanged. `tools/checks/rule_form_check.py` checks both forms.

Also on 2026-10-27 Daniel clarified that a corner lies on two edge lines:
moving to an empty edge line includes its corner squares, whether the other
edge line through that corner is empty or occupied by either king. This is
stated in KQK half-board B2 and, with identical wording, in KRK half-board
B2, KQK quarter-board B2 and knight approach C2, which use the same edge
test. The controllers already allow these moves; play is unchanged.

### Shared method vocabulary

Implemented on 2026-10-26 following Daniel's explicit approval: use **half
cage**, **rook quarter cage** and **queen quarter cage** as the base names.
The latter two supersede the proposed shared "quarter cage" and earlier
"queen box cage". The queen definition excludes the knight-square corner
blocks; the rook definition does not. Kb6/Rc7 against Ka8 remains a rook
quarter cage and the rook method's target cage. Preserve both methods' moves.

Rank cage and file cage name half cages only. One-line cage, one-rank cage
and one-file cage describe the corresponding rook or queen quarter cages.
Final cage is shared by the three queen methods: a queen quarter cage with
our queen on a cage lock square of its corner. Target cage names the rook
quarter-board finish with rook and king on their final targets.

Use king approach square in both half-board methods; distinguish rook shrink
targets from queen shrink targets and Black's starting corner from the rook
method's target corner. Use square guarded by our king for the king-only
meaning. Preserve ordinary explanatory paraphrases rather than treating them
as additional technical definitions.

[The glossary](../../docs/glossary.md) is the master copy. On 2026-10-27 Daniel
clarified that a method takes a definition from the glossary only when its
playing rules use the term, so that the method stays as lean as possible and a
shared term has the same definition everywhere. Copying the complete
vocabulary into every method was never agreed. Each method keeps its
definitions unchanged from the glossary, and the queen methods keep the
finishing table. `tools/checks/unused_definition_check.py` (live check
"unused-definitions") fails when a method defines a term that neither its
playing rules nor another used definition use.
Keep the explicit defining-span inventory, scopes, branches and dependencies
in a separate file. Daniel asked to remove the temporary term comments from
the method Markdown; neither the documents nor review inputs contain them.
The document gate checks declared consistency, not unregistered concepts or
semantic correctness of every lookup. See [the adoption record](../cage-naming-adoption.md).

Daniel also required the equal-difference case to be explicit in king distance:
"Compare the file and rank differences. Use the greater number; if they are
equal, use that value." This clarifies the existing distance, including ties.

### Earlier instruction-reading decisions

On 2026-10-25 Daniel approved coverage findings O1, O2, O4, O5 and O6.
KRK quarter-board reduction rules now run R1–R4: former R3/R3.2 become
R2/R2.2, former R4 becomes R3, and former R5 becomes R4. Its compulsory
rook restoration explicitly retains the same corner. Update current rule
labels, references and checker consumers; keep historical evidence numbered
as originally recorded. KQK half-board FR2/FR6 use the edge file farthest
from the black king's file; FF2/FF6 use the corresponding rank distance.
Knight approach C2 explicitly tests for a cage after Black's move. F2 uses
"Black's king" in its condition and explanation, and says to move the queen
"orthogonally inward to knight distance from Black's king". Its explanation
shows Qa4–c4 against Kb6 to make the possible multi-square move clear.
These clarify the existing moves, priorities and continuations. Daniel
explicitly deferred O8's glossary work; O3, O7 and O9 were not adopted in
this request. Do not change those separately without agreement.

On 2026-10-25 Daniel approved the following sentence in the shared reading
guidance of all five methods: "Phases go forward only. Once you leave or
skip a phase, never return to it." Keep it in the playing instructions
supplied to independent reviewers and in the instruction-structure scheme.
It makes the existing forward routing explicit; restarts within the current
phase and remembered manoeuvre steps remain unchanged.

On 2026-10-25 Daniel required an applicable rule condition to supply a
legal move. Do not explain away a true condition with no move by telling
the player to continue scanning. The focused five-method
[condition/move check](../rule-condition-moves.md) found three
missing explicit availability guards: KRK quarter-board C3 and KQK
half-board FR1/FF1. Their proposed wording required Daniel's agreement;
the initial check did not authorize changing their playing instructions.

Daniel subsequently approved all three explicit availability conditions
on 2026-10-25. C3 now begins "If the rook can move to a guarded square".
FR1/FF1 now begin "If the queen can tighten" and include the existing
unattacked-destination and corner-knight restrictions inside that condition.
Retain maximum tightening, diagonal queen moves, all tied choices and the
existing continuations. This makes the controllers' existing applicability
explicit; it adds no general permission to skip a rule whose condition is
true and adopts none of the closed half-board experiments.

On 2026-10-25 Daniel defined the cage lock squares at corner level in KQK
quarter-board and knight approach: each corner has two, in one table shared
with KQK half-board. A rank cage's cage lock square is the one of its corner
on the queen's rank, a file cage's the one on the queen's file. Knight
approach F1 now reads "If Black is in a corner, move the queen to a cage lock
square of that corner", then continue with M1 after Black's reply. The
standalone note after F1 reads "Note: In positions reached here, the queen
can reach exactly one of the two cage lock squares, and this move creates
the final cage." It states a guarantee, not an additional player check.
KQK quarter-board ZB1/ZB2 name "the cage lock square of Black's corner on the
queen's rank or file", so the lookup is defined before a cage exists. No
playing move changes. See [the record](../kqk-corner-lock-squares.md).

Daniel subsequently approved tying the support mating square to the one-line
cage's selected cage lock square, without requiring the queen to occupy it.
Use the same definition in KQK quarter-board and knight approach. This makes
the target available to quarter-board L3 before the final cage exists; the
table coordinates, playing moves and controllers remain unchanged.

On 2026-10-25 Daniel approved the two remaining findings from the
[structure check](../instruction-structure-check.md). KQK
quarter-board R1's non-final-cage branch now continues with L1, replacing
its phase-four reference; its final-cage branch still continues with M1.
The structure scheme explicitly permits a phase reference when a required,
unlabelled direction-selection step precedes the first playing rule.
Both half-board methods therefore retain phase-two references from B1
(also KQK B2's cage branch), preserving the initial rank/file choice.
Restarts within the selected direction do not repeat that choice.

On 2026-10-25 Daniel adopted direct M1 references for all knight-approach
continuations formerly naming phase four: K2's final-cage branch, K3, F1
and F3's final-cage branch. Preserve K2/F3's test after White's move and
the continuation after Black's reply. This supersedes the earlier note
that direct M1 entry was still under discussion. K1 still proceeds to
phase three, which may be skipped if the final cage is already present.

On 2026-10-27 Daniel changed knight-approach K2's non-final continuation
for consistency: after Black's move, if the queen is at knight distance,
proceed to phase three; otherwise continue with K1. Keep the final-cage
test after White's move and its direct M1 continuation. Phase two's exit
state includes a queen quarter cage in which Black's reply to K2 put the
queen at knight distance. This moves forward only; it does not restore the
re-entry of phase two rejected on 2026-10-10. The controller remembers
phase-two entry after K2, as after C1. See
[the change record](../kqk-k2-knight-distance-2026-10-27.md).

On 2026-10-25 Daniel also adopted direct M1 continuations in KQK
quarter-board: R1 continues with M1 if there is a final cage after Black's
reply, otherwise still proceeds to phase four; L1 continues with M1 after
Black's reply. These replace phase-five references without changing moves
or the timing of R1's conditional test.

On 2026-10-25 Daniel adopted the common continuation scheme in
[instruction-structure.md](../../instruction-structure.md): name a phase when
it may apply or may need to be skipped; when entry is guaranteed, name
its first appropriate playing rule, without another entry check. KRK
quarter-board FR3/FF3 now continue directly with MR1/MF1. Preserve the
timing of conditional tests and remembered manoeuvre steps. The remaining
continuations will be discussed method by method, then checked together.

On 2026-10-25 Daniel adopted KRK half-board FR4/FF4 continuing with FR1/FF1
after a nonmating check, replacing FR3/FF3. Round-two finding K1 had already
established unchanged play on the 2280 relevant reply positions; the controller
already restarts there. This changes the written continuation only.
The intended general distinction is a restart at the first playing rule of
the current phase or selected direction, without rechecking phase entry or
repeating direction selection. A rule explicitly says when to proceed to
another phase. Do not introduce a check after every move or Black reply to
decide whether the current phase still applies. Other continuations,
especially remembered manoeuvre steps, remain for separate assessment.

On 2026-10-23 Daniel approved phase-based startup labels in KQK half-board
and quarter-board: ZA1 in phase zero A, ZB1–ZB6 in half-board phase zero B,
and ZB1–ZB5 in quarter-board phase zero B. Half-board's former P1–P4 and
M1/M2 become ZB1–ZB6; quarter-board's original Z2–Z6 become ZB1–ZB5.
Ordinary quarter-board phase five retains M1/M2. This replaces the interim
P-label scheme: Z identifies startup, A/B its phase, and the number its rule.
Each startup phase still completes a mate; individual rules may prepare it.
All moves, priorities and continuations are unchanged. Check identifier and
reference consistency proportionately, without rerunning exhaustive play
verification for the rename. Historical evidence retains its original labels.

On 2026-10-27 Daniel rewrote KQK half-board phase zero B so that every
continuation names a later rule: ZB1 "Create the final cage at once",
ZB2 "Prepare the queen", ZB3 "Create the final cage after the queen step",
ZB4 "Prepare with the king", which now continues with the new unconditional
ZB5 "Create the final cage after the king step", then ZB6 "Reach the
support mating square" and ZB7 "Mate". ZB1, ZB3 and ZB5 continue with ZB6.
This removes the backward ZB4 → ZB3 continuation. Play is unchanged: the
graph is identical apart from labels. See
the change record.

On 2026-10-27 Daniel split KQK quarter-board L3 into L3 (king not on the
support mating square) and L4 (king on it), and added "even if it is not
closer than now" to L3 and to M1 in KQK quarter-board and the knight
approach. Knight approach phase four and quarter-board phase five are now
identical apart from the phase number. Moves are unchanged. See
[the record](../kqk-l3-split-m1-wording-2026-10-27.md).

On 2026-10-27 Daniel removed phase zero from KRK quarter-board and excluded
the two-by-two block (rook diagonally next to the corner) from the rook
quarter cage, with a note that this is essential to avoid stalemate. All
175,168 starts mate, longest line 36, mean 24.957 → 25.042. Without the
exclusion, about 400 starts would fail. See
[the change record](../krk-quarter-no-phase-zero-2026-10-27.md).

On 2026-10-27 Daniel split KRK half-board phase zero into phase zero A, "king
corner opposition on a rank" (ZA1, formerly Z1), and phase zero B, "king
corner opposition on a file" (ZB1, formerly Z2), each with its own entry.
Play is unchanged. See
[the change record](../krk-half-phase-zero-ab-2026-10-27.md).

On 2026-10-27 Daniel replaced the shared rank, file and half cage by rook
rank/file/half cage (KRK half-board) and queen rank/file/half cage (KQK
half-board). The queen rank and file cage exclude Black's king in a corner
with the queen at knight distance; they and the queen quarter cage carry a
note that this exclusion avoids stalemate. KQK half-board's phase-one entry,
B1 and FR1/FF1 lose their separate corner clauses. Play is identical; 768
KQK moves are labelled FR6/FF6 instead of FR2/FF2. See
[the change record](../rook-queen-cage-terms-2026-10-27.md).

On 2026-10-27 Daniel removed phase zero (Z1, corner opposition) from all
three KQK methods, after seeing example games without it. Every start still
mates and the longest lines stay 33 (knight approach), 47 (half-board) and 37
(quarter-board); the corner-opposition starts take at most 6, 9 and 6 White
moves instead of one. The methods now start with phase one and no longer
define bordering edge, and the knight approach and quarter-board no longer
define opposition. See
[the change record](../kqk-no-phase-zero-2026-10-27.md).

On 2026-10-27 Daniel renamed the knight approach's phase zero A to "Phase
zero" and ZA1 to Z1, and made KQK half-board and quarter-board phase zero
identical to it word for word, entry included ("our king stands on a
bordering edge with one square between the kings"). Play is unchanged.
Measured without phase zero, all three methods still mate every start; see
[the record](../kqk-phase-zero-2026-10-27.md).

On 2026-10-27 Daniel removed phase zero B (ZB1, guarded corner mate) from
the knight approach, and C1 now ends: "Then if this move produces mate, we are
finished. Otherwise, after any Black move, proceed to phase two." All 144,508
starts mate; the longest line stays 33. The 16 former ZB1 starts take 3 or 4
White moves instead of 1. See
[the change record](../kqk-knight-no-zero-b-2026-10-27.md).

On 2026-10-27 Daniel also removed phase zero B from the KQK half-board
method. Phase one's entry becomes: "there is no half cage, or the queen is a
knight's move from a corner and Black's king is in that corner or at king
distance one from it." All 144,508 starts mate; the longest line stays 47.
448 starts take 1 to 13 more White moves (at most 19). Without the new entry,
368 starts would not mate. The method no longer uses queen quarter cages or
the finishing table. See
the change record.

On 2026-10-27 Daniel removed phase zero B from the KQK quarter-board method.
Phase zero A (corner opposition) remains. With the queen a knight's move from
Black's corner, there is no queen quarter cage, so phase one builds one. All
144,508 starts still mate; the longest line stays 37 White moves. The 456
former phase-zero-B starts take 1 to 5 more White moves (at most 12). B1 can
now mate (for example Kc2/Qb3 against Ka1, Qb2#); on Daniel's agreement it
ends with "Then if this move produces mate, we are finished." See
the change record.

On 2026-10-23 Daniel approved splitting KQK half-board and quarter-board
startup into phase zero A, "corner opposition", followed by phase zero B,
"corner finish". Both phases have mate as their result. Check A first;
when neither entry holds, continue with ordinary phase one. This preserves
the original startup set and opposition priority, with no later rescan.

Half-board's P1–P4 and M1–M2 now belong inside phase zero B rather than an
external procedure. Preserve the target corner, the return to P3 after
P4 and all existing moves. Remove the delegating Z2 instruction.
Quarter-board retains its own Z2–Z4 preparation; after Black's reply,
continue directly with local Z5/Z6, the same finishing moves as ordinary
M1/M2. Do not enter phase five from this startup finish. Ordinary M1/M2
remain in phase five. The two methods' preparation remains different.

All five methods' shared reading guidance now starts "Start with the first
phase", so the normal entry/skip and first-applicable-rule convention also
covers zero A followed by zero B. The other three methods keep their
startup rules. This supersedes the external-procedure presentation below
and the earlier quarter-board startup result mentioning phase five.
The adoption and verification are recorded in
[the split startup-phase record](../kqk-startup-phases.md).

On 2026-10-23 Daniel adopted a separate KQK half-board corner-finish
procedure. Phase zero now has Z1 (any mate in one in corner opposition)
and Z2 (perform the complete procedure). The procedure remains a special
startup finish, not another ordinary phase or a later phase-zero rescan.

The procedure remembers Black's starting corner. A final cage is the
corresponding corner rectangle with the queen on a cage lock square,
Black inside but off the queen's rank/file, and our king outside. This is
separate from the ordinary half-board rank/file cage definitions.

P1 moves the queen to a cage lock square only if the move immediately
creates the final cage. Otherwise P2 puts the queen two diagonal steps
inward from the target corner. After Black replies, P3 tries the same
final-cage move. If unavailable, P4 moves our king one square along its
file towards the queen's rank, or along its rank towards the queen's file,
then retries P3 after Black replies. Daniel specifically chose Kd7-d6 and
Kd8-d7 after Qc6+ Kb8, superseding the proposed diagonal king step.
No cage-lock move may rely on Black's reply to establish the final cage.

P1/P3 proceed after Black's reply to M1/M2, whose wording matches knight
approach: approach the support mating square outside the final cage, then
move the queen to the mating square. Keep the eight existing finishing
rows. Examples and rotations belong in the explanations; retain both of
Daniel's games with their variations there. P2 is never repeated after
the king preparation: the explicit continuation returns to P3.

On 2026-10-23 Daniel clarified where the corner-finish table is used:
remember Black's starting corner throughout the half-board procedure, and
use that target corner's cage lock squares during preparation. Once the
final cage is established, use the support mating square and mating square
from the row matching the cage lock square our queen occupies. State this
same row-selection instruction in the knight approach mating phase and,
as Daniel subsequently requested, the quarter-board mating phase.
This clarifies the existing table lookup without changing play.

The shared instruction-reading paragraph is location-neutral so named
rules can also belong to a procedure: continue at the named rule without
rechecking a phase entry, and scan forward as before. Keep this same wording
in all five methods. The adoption and evidence are in
the external corner-finish record.

On 2026-10-23 Daniel accepted Claude Code's D1–D3 and W1–W15 review
findings after the common phase-zero form was adopted. The rook quarter-board
controller must distinguish C3's phase-two continuation from the same board
reached after MR2/MF2's waiting move; the latter alone permits the post-wait
mate. This corrects code to the existing written method, not the method itself.

KQK half-board B1 explicitly ends with: "Then if this move produces mate,
we are finished. Otherwise, after any Black move, proceed to phase two."
Phase one's result is a cage or checkmate. Keep all its existing candidates;
there is no mating-move exclusion or global early-mate override.

In every method, the named-rule convention now continues: "From there,
check the rules in order and use the first one that supplies a candidate."
This covers non-applicable named rules without rechecking phase entry.
The phase-entry paragraph and all existing rule continuations remain.

Apply the accepted editorial findings consistently: remove misleading
"again" in rook FR2/FF2; say "move it to any such square" in the aligned B2
edge-line instructions; name the nearer shrink target in the rook R4
example; specify the queen half-board example's rank play; mark Qh3+ as
check in both queen examples; replace undefined corner-pattern shorthand;
use "farthest" for the queen half-board's far-end destinations; define
"guarded square", "rank cage" and "file cage" identically in queen
quarter-board and knight approach; allow "a nearest" shrink target;
remove the unused interior-size term; keep L3's continuation in its rule
paragraph; align queen Z1 as "play any mate in one" and the empty-edge-line
definition. Remove the redundant queen-boundary sentence from the
half-board king-step definition. These clarify existing move sets.
The adoption and verification are recorded in
[the Claude wording-review follow-up](../claude-wording-review-followup.md).

On 2026-10-23 Daniel approved the common phase-zero form for all five
methods: an explicit entry condition, the phase's actual result, and ordered
rules, using the same entry/skip convention as the other phases. Move the
shared geometry out of individual rule conditions where the phase entry
already supplies it. KRK quarter-board Q1 retains its complete condition
because C1/B1 still call that rule directly. Queen quarter-board's result
is mate or a final cage followed by phase five; queen half-board's phase
zero includes its finishing rules and has mate as its result.

In both queen half-board and quarter-board, put the reminder to remember
Black's corner for Z4 beside Z3, and identify that original corner in Z4's
example. Preserve the existing manoeuvre, continuations and task/sequence
state. This layout adds no later phase-zero calls, automatic rescans or
task restarts. Those are separate decisions if proposed later.

Use the same instruction-reading paragraph and note in all five methods:
"On entering a phase, check its rules in order and use the first one that
supplies a candidate. If it supplies several candidates, any may be chosen."
The note begins: "The instructions are designed so that, whenever you enter
a phase, one pass through its rules provides a move." The adoption and
entry-set verification are recorded in [the phase-zero form record](../phase-zero-form.md).

On 2026-10-23 Daniel adopted folding direction selection into the beginning
of the new phase two in both KRK and KQK half-board. Phase one still builds
a cage; phase two is now "shrink the cage and mate", entered when a cage
exists. Before its first White move, choose rank play if only a rank cage
exists, file play if only a file cage exists, or either if both exist, and
immediately make a move using that direction's instructions on the same
turn. Preserve the chosen direction in core play. The optional rook switch
rules retain their existing behavior. Selection after cage building occurs
after Black's reply; selection also applies when a cage exists at startup.
Remove the separate selection phase and its S1–S3 rule labels, renumber the
former phase three to two, and retain the FR/FF labels and continuations.
This rearranges the existing choice without changing play. The phase-zero
layout was adopted separately above; later phase-zero references remain
unadopted.
The adoption and exact comparison are recorded in
[the selection-subsection verification](../half-board-selection-subsection.md).

On 2026-10-23 Daniel explicitly added a common phase-scan sentence to all
five methods: "When told to proceed to a phase, enter it only if its entry
condition holds; otherwise continue to the next phase and apply the same
check." Named-rule continuations still do not recheck phase entry. This
makes the existing scan convention explicit without adding a fallback.

On 2026-10-23 Daniel adopted knight approach Z2 after Z1 at startup: if
Black is in a corner, the queen is at knight distance from Black and our
king guards the inward diagonal neighbour of that corner, move the queen
to that square to mate. Reflect the a8 picture at every corner. Z1 keeps
priority; Z2 does not become a later mate override. Knight approach now
forbids only six-square cages, matching quarter-board. This supersedes
the earlier four-or-six-square exclusion. C1's after-Black continuation
stays unchanged: the new startup rule handles the additional mating cases.

On 2026-10-23 Daniel adopted KQK quarter-board A1's explicit mate-or-continue
ending: "Then if this move produces mate, we are finished. Otherwise, after
any Black move, proceed to phase three." Retain its existing queen moves,
safety conditions, same-corner minimum cage and forbidden-cage exclusion.
This resolves the written continuation mismatch for its existing mating
choices; it does not change the knight approach method or adopt a global
early-mate policy.

On 2026-10-22 Daniel adopted "empty edge line" consistently in KRK half-board:
one of rank 1, rank 8, the a-file or the h-file, with neither king standing
on it. Omit examples of non-edge lines and a separate corner-inclusion note.
B2 is "Enter an empty edge line": if the rook is not on an empty edge line
and can move to one where Black does not attack it, play it; after Black's
reply continue with B1. This replaces KRK's separate corner exclusion with
the explicit move-availability condition. The other methods await their own
wording discussion; do not apply this adoption to them silently.
The [complete comparison](../krk-half-empty-edge-line.md) preserves all
normal and optional-switch play and records the new runtime identity.

Later on 2026-10-22 Daniel requested the same definition and preparation
wording in KQK half-board and KQK quarter-board. Substitute queen for rook in
B2's action and in B3/B4; the two queen methods use identical B2–B4 text.
Daniel explicitly confirmed retaining the queen-specific B2 continuation:
after Black's move, if there is a cage, proceed to phase two; otherwise
continue with B1. This differs from KRK because Black can create a queen cage.
KQK quarter-board now splits corner preparation into B3 (not already in a
corner) and B4 (another corner), both continuing with B1. Its registry has
18 rules. Keep phase one B1 and all other playing instructions unchanged.
The [queen alignment record](../queen-edge-line-alignment.md) retains
the full before/after equivalence and the confirmed continuation distinction.

Daniel also strengthened the independent-review requirement on 2026-10-22:
a genuine instruction gap must be reported as a failure at the affected
position and rule, even if the AI believes it can infer the intended play.
Disclosure alone does not authorize filling a missing definition, target
procedure or continuation. Preserve partial derivations and distinguish such
a gap from ordinary rule inapplicability. Apply this to future review prompts;
retain all original independent-review inputs unchanged.

On 2026-10-22 Daniel additionally required a prominent
**DEEP RED — INSTRUCTION/CONTINUATION MISMATCH** finding when actual play
does not fulfil a stated result or continuation. If a rule says to continue
after a Black move but White's prescribed move ends the game, flag it even
when it is checkmate, unless the written instructions explicitly authorize
termination there. Report the FEN, remembered state, selecting rule, exact
quotation and witness line. A win does not resolve the instruction mismatch.
Do not silently supply a terminal exception or exclude the move. Keep chess
statistics and instruction compliance separate; report these findings outside
the limit on readability comments. Apply this to future first readings and
measurements, retaining all existing frozen review inputs unchanged.

On 2026-10-21 Daniel replaced the repeated uniqueness notes with an asterisk
beside each instruction that always offers one move when reached in the
method. Give its explanation once per method: "(*) When this instruction
applies, it allows exactly one move." Mark ordinary rule titles. For KRK
half-board Q1 and Q2, mark each of the three numbered steps instead of the
whole rule; for KRK quarter-board R3, mark both numbered steps. Retain these
markers even where the specified piece and destination make uniqueness
obvious. Keep uniqueness out of the move-selection sentence itself. The
markers describe play reached under the existing priorities and continuations;
they add no player check or destination restriction. Do not mark a rule that
sometimes offers tied choices or a phase-selection instruction that makes no
move. Verify the scope before asserting uniqueness. Daniel also explicitly
removed KRK half-board FF2's parenthetical about never increasing distance to mate.
Use plain asterisks separated from the preceding text by a space, without a
backslash escape. Daniel's screenshot showed the escape appearing in the
reader's display; the markers must remain readable in both source and rendered text.
The [adoption record](../move-uniqueness-notes-2026-10-21.md) retains the
complete graph counts. Historical review inputs remain unchanged.

On 2026-10-21 Daniel approved the KQK half-board readability follow-up:
define the king approach square only when Black is on the immediately
neighboring queen rank/file, mirroring KRK half-board's target definition.
Explicitly allow diagonal queen moves in FR1/FF1 while retaining maximum
tightening, all tied candidates and the existing destination restrictions.
Keep the depth-based meaning of tightening explicit in The words. These
clarifications preserve the reviewed moves and need no controller change;
retain the original independent inputs unchanged.

On 2026-10-21 Daniel aligned KQK half-board B2's continuation with the
explicit timing convention: "Then after Black's move, if there is a cage,
proceed to phase two. Otherwise, continue with B1." This clarifies the
existing test after Black's reply and changes no permitted move or controller.
Preserve the earlier independent-review inputs and their original wording.

On 2026-10-20 Daniel explicitly requested adding "Tightening a cage means
reducing its depth" to KRK half-board's The words. Place this definition
beside the existing depth and smaller definitions. Keep tighten in the
playing rules; this makes its existing meaning explicit without changing
permitted moves or the controller.

On 2026-10-20 Daniel approved simplifying KRK quarter-board R4's action:
move our king one step, keeping the rook guarded and staying at king
distance one from that same shrink target. Keep the existing condition
and continuation with R1 after Black replies. This replaces "the other
square" without adding rank/file cases, a target switch or another player
check. The controller already supplies exactly this move; no runtime
change is needed.

On 2026-10-20 Daniel approved replacing KRK quarter-board C4's two-leg route
with a direct preparation: move the rook to our king's file or an adjacent
file, or our king's rank or an adjacent rank, on a square not attacked by
Black's king. Retain the continuation to C1 after Black replies. Do not
repeat the absence of a direct connection, which C2/C3 already establish,
or choose and remember a guarded target. The controller uses this destination
condition directly, including checking moves whose later connection line
is currently blocked by Black. This is the approved extension of C4's
permitted choices, not an unchanged-move wording substitution.
The adoption and verification are recorded in
`decisions/krk-quarter-c4-alignment.md`.

On 2026-10-20 Daniel approved explicit KRK quarter-board continuation timing:
R1 checks for a rank or file cage after White's move; R3 checks after its
rook move. B4 instead checks for a cage after Black's reply, then proceeds
to phase three or continues with B1. These clarify the existing continuations.
He also approved replacing KQK cage-knight K2's "queen wall" condition and
destination wording with Black's king being adjacent to the queen's rank
or file, and accepted "K2 Reposition the queen" as its title. Use the same
title in the controller's displayed rule label. Preserve the same permitted
moves and safety requirements; only that display label changes in the code.

On 2026-10-22 Daniel chose to retain the Black-rank/file crossing wording
in KQK cage-knight K1/K2/F3 rather than replace it with same-corner cage
wording. These instructions emphasize the queen's knight approach. Keep
their existing valid-cage requirements; this decision changes no moves.

On 2026-10-22 Daniel renamed the method to **KQK knight approach method**.
Use that title and remove the opening development-date/publication-review
notice from its instruction document. The existing Plan of play is enough;
add no introductory explanation for the name. This is a presentation change,
not a change to the playing rules or the overall publication gate. Existing
file paths, code identifiers and CLI selectors remain stable.

Later on 2026-10-22 Daniel accepted the same-corner wording for the
quarter-board methods. KRK quarter R1 makes a smaller cage with the same
corner; FR1/FF1 retain the one-line cage with the same corner. KQK quarter
phase-two entry/A1 make a smaller cage with the same corner, and R2
retains the cage with the same corner. Preserve all other conditions,
selection priorities, continuations and the final rook target limit.
This is equivalent wording, not different play. Daniel reopened discussion
of alignment for knight approach K1/K2/F3; keep their crossing wording
pending his decision. The assessment and adoption are recorded in
`decisions/cage-corner-wording-assessment.md`.

Daniel then explicitly approved the same-corner alignment for KQK knight
approach K1/K2/F3 on 2026-10-22: keep a valid cage with the same corner,
preserving their knight-distance or adjacency tasks, safety and continuations.
This supersedes the earlier decision to retain crossing wording. No one-line
or shrinking requirement is added. He also requested natural document and
source filenames: `docs/methods/kqk-knight-approach-method.md` and
`src/kqk/knight_approach.rs`, with module `kqk::knight_approach`. Update current
references and packet builders; preserve frozen review inputs and historical
source identities. The canonical CLI selector is `--knight-approach`;
there is no `--cage-knight` compatibility alias. Daniel explicitly rejected
that unrequested addition: use the new name directly rather than adding
backward compatibility for this development rename. Do not add compatibility
aliases for development renames unless requested. This supersedes the earlier
instruction to keep those paths and identifiers stable.

On 2026-10-23 Daniel requested replacing "valid cage" with the forbidden-cage
terminology in KQK knight approach. Its forbidden cages have four or six
squares, exactly preserving the former size-greater-than-six restriction;
quarter-board still forbids only six squares. Apply the exclusion where the
knight approach instructions formerly required a valid cage, including phase
entry/result and final-cage wording. Preserve safety and continuations.

Daniel also requested ordinary king distance as KQK quarter-board R3's
criterion, rather than a shortest imagined route. Use king distance to the
nearest queen shrink target, remove the special route-distance definition,
and state king distance explicitly in R3/R4. Actual king moves remain legal
and outside the cage. Phase three has two shrink targets; the nearest
ordinary distance equals the former outside-cage route distance there.
This does not promise a legal route onto a target while Black remains fixed.
The exact equivalence checks and committed source identities are recorded in
`decisions/kqk-forbidden-cages-and-target-distance.md`.

On 2026-10-20 Daniel explicitly clarified the KQK cage-knight K2 and F3
continuations: test whether there is a final cage immediately after White's
move, then follow the selected continuation after Black replies. Use
"Then if after White's move there is a final cage" in both rules. The
controller already sets its continuation from the position after White's
move; this clarification requires no runtime change. Preserve the original
independent-review inputs and readings with their different timing choices.

On 2026-10-20 Daniel combined KRK quarter-board R3 and its former R2
restoration into one two-move R3 manoeuvre: move the king to a shrink target,
then after Black's reply play the unique guarded rook move restoring the cage.
After the rook move, keep the former conditional continuation to phase four
for a rank/file cage, otherwise R1, after Black replies. Remove standalone R2
and keep the other rule numbers. The controller remembers the pending rook
step explicitly, labelled R3.2 in output. No historical cage-existence test
or fresh phase entry intervenes between the two steps. Preserve frozen review
inputs and original independent implementations; verify unchanged permitted play.
The adoption and reproducible checks are in
`decisions/krk-quarter-r3-maneuver.md`.

On 2026-10-19 Daniel accepted clearer KRK quarter-board Q3 wording: replace
the edge-relative knight-distance parenthesis with "two diagonal steps inward
from that corner". This identifies the same square in all eight corner/edge
orientations. Keep the opposition alternative and mating-task continuation.
Retain the earlier independent-review packets with their original wording.

On 2026-10-19 Daniel accepted the KRK half-board review's target-definition
clarification: define the king target only when Black is on the rank next to
the rook in rank play, or the file next to it in file play. This states the
definition's domain, not a new rule-entry test. Spell out rank and file
differences in FR5/FF5. Use farthest for the most distant edge destination
in FR2/FR3/FR6 and their file counterparts; retain farther for comparative
one-step movements. These editorial clarifications change no permitted move.

On 2026-10-19 Daniel approved a short Plan of play before The words in all
five methods, giving the overall idea before the definitions. Present it as
two numbered steps for the half-board methods and three for the quarter-board
and cage-knight methods. These outlines summarize the existing instructions;
they do not replace their rule order, conditions or continuations.

On 2026-10-19 Daniel extended the same vocabulary subsections to both KRK
methods: Distances, Cages, and Edges and finishing squares. Keep them one
heading level below The words and preserve the existing definitions.
Daniel then specified that The words is a separate H2 reference section
before How to play, also H2, rather than nested within it. Its subsections
are H3. Apply this to both KRK documents; the KQK glossaries already use H2.
Daniel then requested the same structure for all three KQK methods: keep
The words at H2 with H3 subsections and use How to play for the following
H2 playing section, replacing Instructions or The instructions.

On 2026-10-19 Daniel extended the same three vocabulary subsection titles
to KQK half-board: Distances, Cages, and Edges and finishing squares.
Group its existing definitions under these titles without changing their wording.

On 2026-10-19 Daniel also requested vocabulary alignment between KQK
cage-knight and quarter-board. Use the same Distances, Cages, and Edges and
finishing squares subsections. Shared definitions use identical wording;
retain the quarter-board's distinct cage restrictions and shrink-target terms.
Copy the entire Edges and finishing squares section, including the empty-edge
line definition and fixed-square table, into the quarter-board's words.
Keep one table there rather than duplicating it in the explanation.

On 2026-10-24 Daniel replaced that section in KQK knight approach and
quarter-board, keeping the two identical, so that the finishing-square
definitions visibly apply only to one-line cages. The words now has
Distances, Cages, "Finishing squares for one-line cages" (cage lock, support
mating and mating squares, then the two tables) and "Edge lines" (empty edge
line). The table captions read "Table for a rank cage:" and "Table for a
file cage:", so they no longer look like definitions of rank and file cage.
The definitions themselves are unchanged. The other three methods keep
"Edges and finishing squares"; unifying terms across all methods is a
separate open task.

On 2026-10-19 Daniel requested word-for-word alignment of cage-knight
phase four's mating instructions and quarter-board phase five's mating
instructions. Keep their entry condition, result and M1/M2 text identical;
only their phase numbers differ. This is wording alignment, without changing
the permitted moves or continuations.

On 2026-10-19 Daniel requested a geometric cage definition for KQK
quarter-board, removing the turn-dependent protection paragraphs and the
persistence note. Put guarded-or-not-attacked destinations explicitly in
B1, phase two's entry and A1, R1 and R2. Preserve the forbidden-cage
exclusions, minima, ties and other continuations. L1/L2 already state their
safety requirement; retain it locally in code when the cage helper changes.

Daniel clarified that R2 continues with R1, not phase one. He also explicitly
accepted "without reaching or crossing Black's rank or file" in R2, after
checking showed that guarded Qb2+ from Ka1/Qb1 against Kd2 reaches Black's
rank without crossing it and loses the cage. With that strict boundary,
remove the redundant "preserving the cage" clause: the rectangle shrinks,
our king stays outside and Black stays inside. Do not apply this no-reaching
condition to L1/L2, whose existing instructions allow landing on Black's line.

Daniel aligned the quarter-board finish with the other queen methods:
M1 is the conditional king approach to the support mating square and returns
to M1 after Black replies; M2 is the queen move that mates. Keep phase five
and the existing finishing squares. This renames and reorders the existing
actions; it does not add an early-mate shortcut.

The adoption and reproducible checks are recorded in
`decisions/kqk-quarter-geometric-and-mating.md`.

On 2026-10-19 Daniel requested the same geometric cage and explicit local
B1 safety for KQK half-board: remove the turn-dependent capture paragraph,
and copy KRK half-board's three rank/file cases with queen in place of rook.
The queen destination must be guarded or not attacked by Black. Retain
KQK's existing corner and neighbouring-corner knight-distance exclusions
before finding each axis's minimum. Preserve ties, free choice between
available axes and the continuation to phase two. FR1 and FF1 are unchanged;
they already require unattacked destinations. The controller already uses
geometric cages and these local B1 filters, so no runtime change is needed.

The adoption and checks are recorded in
`decisions/kqk-half-geometric-cage-and-b1.md`.

On 2026-10-19 Daniel made the KQK cage-knight cage definition purely
geometric: remove "In a legal position", the turn-dependent queen-safety
paragraphs and the persistence note. C1 explicitly moves to a guarded square
or a square not attacked by Black while building a valid cage; K2 states
the same safety condition. C2's continuation tests for a cage without the
word "valid": any cage formed with its queen on an edge is large enough.
Keep validity in C1 and the other existing restrictions.

Daniel also merged this method's phases four and five into phase four,
"mate", entered when the final cage is present, with result checkmate.
M1 is the former T1 king approach, conditional on our king not already
occupying the support mating square; after Black replies continue with M1.
M2 is the former M1 fixed queen move to the mating square. This supersedes
the historical T1/M1 names and separate support/mating phases for this
method only. Update its controller and examples without changing the other
methods' finishing phases.

The adoption, exact source identities and reproduction are recorded in
`decisions/kqk-cage-knight-geometric-and-mate.md`.

On 2026-10-18 Daniel confirmed his earlier KRK half-board instruction:
remove the White-to-move/Black-to-move qualification from the cage definition.
A cage is geometric on either turn. Put capture safety explicitly in B1:
the rook moves to a square the black king does not attack or that our king
guards. Choose each available axis's smallest cage among those eligible
moves, with either type free when both are available. Preserve all ties
and B1's continuation to phase two after Black replies. The controller
already applies this filter before minimizing each axis. This relocation
does not change the quarter-board definition or the other methods.

Daniel then asked to retain his explicit three-case B1 presentation: only
rank cages can be made, only file cages can be made, or both types can be
made. Apply these cases among eligible rook moves; they do not classify the
current board into mutually exclusive cage types. Both cages may coexist.
Because B1 begins without either cage and a rook move changes only one
coordinate, its two types are available through different rook moves.

On 2026-10-18 Daniel accepted this entry convention for the KRK half-board
instructions: "Check a phase's entry condition when starting the method or
when told to proceed to that phase. When an instruction names a rule,
continue at that rule, in the same or another phase, without rechecking the
phase's entry condition." This distinguishes phase entry from a direct
rule continuation; it adds no check after every Black reply.

Daniel then explicitly requested carrying this paragraph over word for word
to all four other methods: KRK quarter-board, KQK cage-knight, KQK half-board
and KQK quarter-board. All five documents now use the same convention in
"How to perform the instructions". This extends the common reading guidance;
it does not change individual rule conditions or continuations.

Daniel subsequently accepted explicit king-step instructions in FR5 and FF5,
because he finds this king movement the hardest part to play. Remove the
shared movement definition from the glossary. FR5 states a step along the
target's rank if our king is on that rank, otherwise along the target's file
if on that file, otherwise diagonally reducing both differences. FF5 states
the file case first, then rank, then diagonal. Keep the existing FR1/FF1
continuations. Omit the separate outside-cage condition: these steps towards
the target keep the king on its side of the active rook line as a consequence.
This does not impose the unused cage as another boundary or change the
target definition. The controller already implements these steps.

On 2026-10-15 Daniel requested the same short reading guidance in every
method document. State which White pieces we play against Black's king and
that White has the move immediately above "How to perform the instructions".
On 2026-10-17 Daniel specified the exact opening paragraph for every method's
instructions: "We play White's king and queen against Black's king, with White
to move, in any legal position." Use "rook" in place of "queen" for KRK.
Inside that section, say to start with phase zero, enter a phase if its entry
condition holds and otherwise skip it. Then use exactly:

"Use the first rule in the phase that supplies a candidate. If it supplies
several candidates, any may be chosen."

Keep phase-specific actions and continuations in their own rules, not in this
reading section. Daniel approved qualifying the one-pass note for phases that
play moves and the 50-White-move mating bound assuming that the half-move
clock is zero in the starting position. Use these notes in the four complete
methods. In the unfinished KQK quarter-board
draft, explicitly label them as design goals that are not yet met, rather than
claiming guarantees contradicted by its known gaps and stalemate choices.

Daniel clarified the terminology: use **half-move clock**, not "move counter"
or "fresh move counter". The assumption is that the starting position has a
half-move clock of zero. It is not an instruction to reset a clock during play.

Daniel specified that rook half-board FR4 must state the mating case first:
"A check on rank 1 or rank 8 is mate. If the check is on another rank, then
after any Black move, continue with FR2." The continuation applies only to
the nonmating case. The checked 2,280 nonterminal
FR4 reply edges never select FR1: Black stands on the rank next to the rook,
so no rank remains between them on which to tighten the cage. This permits
removing the reading section's general FR1/FF1 restart instruction. No change
to the controller's permitted moves is needed. Daniel then specified that FF4
must match FR4: it states the mate on the a-file or h-file. Daniel then set
both continuations to FR3 and FF3: after a non-mating check the cage cannot be
tightened, so neither FR1/FF1 nor FR2/FF2 can apply. The 2,280 non-mating
reply edges of each lead only to FR3/FF3 or FR5/FF5.

In both half-board documents, phase two's entry condition is simply
"there is a cage", as Daniel specified on 2026-10-15. Do not add a check that
rank or file play has not yet been chosen: the phase continuations already
ensure that no direction has been chosen when phase two is reached.

On 2026-10-15 Daniel removed the unused **final cage** definition from both
half-board methods and renamed phase three **shrink the cage and mate** in
the instructions, explanations and examples. The term had appeared only in
headings, so requiring its definition added unnecessary vocabulary. This is
a presentation change, not a change to the moves. The other methods retain
their final-cage definitions where their playing instructions use them.

## Review delivery

On 2026-10-14 Daniel instructed that completed reviews and review follow-ups
must always be committed and pushed to the active development branch through
`review-process/review/`, without waiting for another publication request.
Follow the two-folder exchange protocol in `AGENTS.md`.

On 2026-10-23 Daniel set the order for independent review rounds, this one
and any later one: KRK half-board, KRK quarter-board, KQK knight approach,
KQK half-board, KQK quarter-board. He also froze the method instructions
for round two at commit `5601f5c`: make no further method changes during
the round.

## Source organisation

Source organisation, confirmed by Daniel on 2026-10-14: group methods by piece
set. Keep rook methods at `krk/half.rs` and `krk/quarter.rs`, and the existing
queen method at `kqk/cage_knight.rs`. Future queen variants can use `kqk/half.rs`
and `kqk/quarter.rs`; their full module paths distinguish them from the rook
methods. Do not flatten these into competing top-level names.

On 2026-10-14 Daniel began the KQK half-board investigation using the KRK
half-board instructions as its starting point. Removing phase zero and building
a rank or file cage on the first queen move are hypotheses to check, not adopted
playing rules. Discuss the adaptation before implementing the full method.

Keep the new method's controller in `kqk/half.rs`, separate from `krk/half.rs`
and `kqk/cage_knight.rs`. One method must not call another method's controller
or depend on its rule choices. If genuinely common mechanics are needed, extract
them into a shared module and have each method use that module directly,
including the cage-knight method where appropriate. Shared mechanics must not
contain method-specific priorities, continuations or remembered state. Changes
to shared code require regression checks for every affected method; sharing a
helper does not by itself guarantee unchanged behaviour.

For the KQK half-board draft, Daniel specified on 2026-10-14 that B1 excludes
stalemate-producing cages before choosing the smallest safe cage on each axis.
Investigate the rook's complete B1--B3 preparation with queen moves: B2 reaches
an empty board-edge rank or file on an unattacked square; B3, when already on
such a line or in a corner and unable to build the cage, reaches a free corner
on an unattacked square. There is no king-step preparation rule in this
half-board proposal. Check every permitted choice and Black reply, including
whether B3 is necessary and whether exceptional starts remain. This specifies
the current phase-one investigation, not adoption of a complete queen method.
The B1--B3 check verifies that this phase reaches
a safe cage or checkmate from every uncaged start within three White moves,
with every permitted choice and Black reply retained. Deleting B3 or replacing
it with unrestricted repeated edge-line moves loses that guarantee. This result
does not yet settle phase zero or any play after the cage is built.

At Daniel's subsequent request, the phase-zero investigation
checks the ordinary queen draft without a startup override. All 48 queen
positions matching the rook's startup shapes, and all 376 corner-opposition
starts, mate under every permitted continuation within nine White moves.
The rook's special startup task is therefore unnecessary for those positions.
This supports a draft without that task, not adoption of a complete method:
the literal ordinary queen rules still allow stalemate in FR1/FF1 tightening
and FR5/FF5 king approach outside that startup cohort. Investigate those rules
and the handling of existing cages explicitly before claiming a universal
queen method. Do not silently extend B1's stalemate filter to other rules.

Daniel then explicitly requested an experiment excluding stalemate-producing
moves from the candidates throughout the queen half-board draft. Check whether
the existing rules still supply a move everywhere. Filter before smallest-depth
selection and use the first existing rule with remaining candidates; add no
new fallback rule or general mate search. In particular, if king approach has
no nonstalemating candidate, test the existing waiting rule next. Keep this
experimental global exclusion distinct from the earlier B1-only investigation,
and defer the final human-facing treatment of stalemate until later discussion.
The global-exclusion check finds no move
gaps in all 153,804 position-and-axis states. Every one of the 144,508 legal
starts mates under every permitted choice and reply, with maximum 47 White
moves. Filtering must precede depth minimization and rule selection: FR1/FF1
can give way to FR2/FF2, and rejected king approaches give way to the existing
waiting rule even off the target. This is an experimental model result; the
wording and practical treatment of stalemate remain undecided.

Daniel subsequently requested implementing and pushing the checked queen
half-board baseline to the development repository, with the global stalemate
prohibition and with FR3 and FF3 **retained**. This supersedes the assistant's
interrupted proposal to remove them during implementation. Keep B1--B3,
S1--S3 and FR1--FR6/FF1--FF6; omit phase zero and optional switches as in the
checked model. Do not remove or renumber another rule in this adoption.
Further simplification and the eventual treatment of stalemate remain later
work. Publishing this development branch does not authorize a release, archival
deposit or announcement that the instructions are ready for learners.

Daniel then requested removing KQK half-board FR3 and FF3 after completing that
baseline, and checking whether any other rules never fire. Remove only those
two rules, preserve the remaining rule numbers, and count every remaining
playing rule and the S1--S3 axis selections over the complete legal-start graph.
Verify that permitted choices and continuations are unchanged. The earlier
retention decision describes the baseline, not the current instructions.
The removal check records an identical
complete graph after removal and positive use counts for every remaining rule.

On 2026-10-14 Daniel directed that both the KQK half-board and quarter-board
tasks must require removing the global stalemate prohibition. It puts too much
burden on the player and leaves the method designer's work of guiding the player
around concrete stalemate moves undone. Develop explicit playing instructions
for those particular situations and verify every permitted choice and Black
reply without a global stalemate check. The current filtered implementation
and experiments remain research baselines, not the intended final treatment.
This request records work in `TASKS.md`; it does not remove the existing filters
before their replacements have been developed and checked.

On 2026-10-15 Daniel authorized checking and adopting one general geometric
condition for the KQK half-board method: if Black's king is in a corner, no
move may leave our queen at knight distance from it. This includes a king
move when the queen already stands there. Apply the condition before cage
depth minimization and rule selection; retain the existing next-rule order.
The complete-state precheck found identical choices and continuations to the
filtered baseline. Implement this checked condition in place of the general
stalemate test, then verify the committed build before recording its evidence.
This explicitly permits one corner-specific condition in the reading guidance;
it replaces the earlier requirement to resolve this half-board task exclusively
through local rules. It does not adopt the edge-wide alternative, a two-line
quarter-board rule, or any change to the queen quarter-board proposal.

Daniel then requested that the half-board wording spell out the two situations:
if Black's king is in a corner, never move our queen to knight distance from
it; if Black's king is in a corner and our queen is already at knight distance,
do not play a king move prescribed by the rules. Do not compress these into
one resulting-position condition in the playing instructions. Keep these
playing instructions in "How to perform the instructions" for now, as an
explicit exception to its usual reading-only purpose; Daniel chose this to
avoid further complication. The two statements preserve the adopted move set.

Daniel subsequently asked to investigate moving the queen restriction into
B1, FR1 and FF1, and replacing the general king-move restriction with a new
corner/knight-distance startup finish. Test a one-square queen shift along the
near-edge rank or file (Qc7-d7 or Qb6-b5 against Ka8), followed by the king
approach and queen mate. This is research, not authorization to remove the
implemented restrictions before a complete replacement is checked. The
corner-finish investigation finds 448 of
472 startup entries immediately suitable for the existing finish, but also
occupied destinations, stalemating shifts and king-on-wall entries. Ordinary
play can reach the same corner pattern after Black replies, so a startup-only
rule does not cover all king-move stalemates. Resolve those cases and local
continuations before proposing adoption.

Daniel then made the proposed queen corner finish concrete: with Qd7 against
Ka8 and our king a1, take our king to b6, the inward knight post not on the
queen's rank, then mate with Qb7. Choose available steps minimizing king
distance rather than wandering. The [single-target check](../kqk-corner-single-target.md)
verifies the fixed post and mating square in every final-cage orientation,
provided king destinations remain outside the queen's rectangle. All tied
closest steps terminate, including suitable wall entries, but ties can add one
move relative to an actual shortest legal route. Do not equate these two
distance claims or silently drop cage preservation. This refines the finishing
research; it does not yet adopt a changed whole half-board method or resolve
the earlier illegal/stalemating queen shifts and later-phase entry routes.

Daniel next proposed avoiding a corner-knight queen post when giving the
opposition check on a penultimate rank/file. The
checking-post follow-up
verifies availability within the half-board FR4/FF4 conditions: if the ordinary
checking post is knight-distant from a corner, the diagonal checking square
one step farther from Black is always legal, unattacked and not knight-distant
from any corner. Qb5+ replaces Qb6+ in Kd8/Qc6 v Kb8, allowing Kc7 and Qb7#.
This removes the checking-rule example as an obstruction once adopted; a full
modified-method check and the other corner-entry cases remain pending. Do not
silently apply this bounded result as an adopted controller change.

On 2026-10-15 Daniel adopted the checked alternative for FR4/FF4: when the
ordinary checking post is knight-distant from a board corner, give the diagonal
check on the same line one square farther from Black. He also requested a new
half-board phase zero: first mate immediately in corner opposition; otherwise
shift a corner-knight queen one square to the final post and use the fixed
king target and queen mate discussed above. He asked whether a blocked shift should use his Qc6+ followed by Qb5 route
or return to phase two with Qc1. The implementation chooses the former
(reflected for other corners), keeping the same finish. B1 must explicitly route a later
corner-knight reply into phase zero. Put queen-destination restrictions locally
in B1, FR1 and FF1, before minimizing, and remove the general king-move ban
only with the complete replacement checked. Keep all permitted tied closest
king steps outside the corner rectangle. The production controller remains
independent of the cage-knight controller; extract shared corner-opposition
and mate enumeration mechanics and regression-check every affected method.

The complete local-corner verification
finds that this replacement mates from all 144,508 legal starts under every
allowed choice and reply, with maximum 47 White moves. Initial opposition
starts mate in one, ordinary shifts within nine White moves, and blocked
shifts in four. B1's explicit re-entry covers later corner-knight replies.
The other three production graphs remain exactly unchanged after extracting
the shared mechanics. This adopts the local replacement as development work;
it does not supply the independent publication reviews or human practice.

Daniel then explicitly confirmed Qc6+ followed by Qb5 for the blocked shift.
His reason is structural: in the KQK half-board method, once a phase-zero
condition applies, complete that finishing sequence through mate. Do not
return to phase two from that sequence. This confirms the implemented route;
it does not change the measured moves or continuations.

## KRK half-board: turn-dependent cage and phase one

Decided by Daniel on 2026-10-15. The cage is turn-dependent: with White to
move the rank-cage and file-cage conditions are all; with Black to move, after
our move, it is a cage only if the black king cannot capture the rook. This
gives "If the rook can make a cage" in B1 its meaning, which the former text
left undefined: in 1,828 reachable positions, such as Ka1/Rc1 against Kb3, a
cage could be made only where the rook would be lost, so neither B1 nor
B2/B3 supplied a move. B1 now reads "If the rook can make a cage, move it to
make the smallest rank cage or the smallest file cage; which of the two is
free". "The rook" is necessary: in 1,920 positions only a king move could make
a cage. B2 keeps only "The rook is not on an empty edge rank or file". B3 is
split: B3 "The rook is not in a corner: move it to a corner", B4 "Move the rook
to another corner", both where the black king does not attack it. No rule
restates a condition that the rule order already establishes, and the cage
definitions are not repeated. The controller's moves are unchanged. See the
[turn-dependent cage record](../krk-half-turn-dependent-cage.md).

On 2026-10-17 Daniel aligned the KQK half-board rank-cage, file-cage and
cage definitions with KRK half-board, substituting queen for rook. Use the
same depth, smaller and turn-dependent capture-safety wording; both cages
may exist. Reuse these terms rather than introducing additional terminology.
The existing shared geometry and queen-capture restrictions already implement
these definitions; no playing rule or permitted move changes.

Daniel then aligned KQK half-board phase one with the KRK presentation:
B1 says "If the queen can make a cage" and relies on the cage definition
for capture safety, retaining its corner-knight exclusion before minimising
and its existing conditional continuation. B2 requires only that the queen
is not on an empty edge rank or file, retaining its conditional cage exit.
B3 moves to a corner when the queen is not already in one; B4 moves to
another corner. Both continue with B1. This splits the old B3 label rather
than introducing a new move or continuation.

Daniel then requested the explicit corner exclusion in half-board B2:
the rook or queen is neither on an empty edge rank or file nor in a corner.
Use this wording for both KRK and KQK, directing pieces already in a corner
to B4 when B1 supplies no move. This supersedes the shorter B2 premise above.

On 2026-10-18 Daniel approved the broader forward-only KQK half-board B1
proposal. Keep the existing corner exclusion and also exclude queen
destinations at knight distance from a corner when Black is one square from
that corner along a rank, file or diagonal. Apply exclusions before choosing
each axis's smallest cage. B1 always proceeds to phase two after Black's
reply; remove its return to phase zero. Phase zero is used only at startup.
The isolated experiments retain the
edge-only failure and the approved all-neighbours variant before adoption.
The adopted-version verification
records the exact committed instructions and implementation.

On 2026-10-24, after round-two review, Daniel approved rewording KRK
half-board FR2 (and its mirror FF2) to begin with "If", name the direction
of the one-square tightening move and measure the far end from the black
king's file (rank in file play). This is editorial: both independent reviews
showed that this measure picks the same end as the earlier wording wherever
the rule applies.

The same day Daniel approved one destination phrase for FR2, FR3 and FR6:
"along its rank to the edge file farthest from the black king's file" (FF2,
FF3, FF6: "along its file to the edge rank farthest from the black king's
rank"). The measure is the file (or rank) difference, never king distance;
with eight files the two edge files never tie. This settles the round-two
wording point on "farthest". The moves are unchanged: Grok's selector, which
used this measure throughout, matched the controller in all 314,640 paired
states.

## KRK quarter-board: reach and approach the final rook target

On 2026-10-24 Daniel split FR1/FF1 into FR1/FF1 "Reach the final rook
target" and FR2/FF2 "Approach the final rook target", renumbering the build,
opposition and approach rules to FR3–FR5 and FF3–FF5. He also dropped "and
making it smaller" as redundant. Play is unchanged: the controller graph is
identical apart from rule labels. See
[the split record](../krk-quarter-fr1-split.md).

## KRK quarter-board: wording after Grok's review (2026-11-13)

On 2026-11-13 Daniel settled five wording points of Grok's independent
review; no move changes. 2.4 names its two cases by rank and file and keeps
a necessary "If" as a final rule, an approved exception to the rule-form
template. The target cage is defined by the pieces alone; Black's two
squares are a note. 3.3 moves the king "to a square that guards the rook",
as 3.4 does, which supersedes the "keeping the rook guarded" wording of
2026-10-20. The plan of play starts with "Connect our king and rook" and
notes that they then stay connected, except during the mating task and on
the mating move. In all six methods the Note in "How to play" says that a
rule whose condition holds always has a move to play, and every Plan of
play begins by saying that it is an informal overview and that the playing
instructions follow under How to play. The finishing squares are defined
from the quarter cage's corner for a one-line quarter cage; the word Target
corner is removed and nothing about the targets is fixed or remembered.
5.R2/5.F2 "Wait and mate" are two-move manoeuvres whose second move mates
without naming a corner; the controller labels that move 5.R2(2)/5.F2(2).
See the
[decision record](../krk-quarter-wording-after-grok-2026-11-13.md)
for the wording and the checks.

On 2026-11-14 Daniel revised further wording of this method, without changing
a move: when the shrink and final targets are determined (an instruction in
3.2 and at the start of phase four, with fact-only notes), the mating task as
three-move manoeuvres, the second move of 3.2 worded from the board, 1.1/2.1
and 1.2, 3.4 without "orthogonally", and one shrink rule 4.R1/4.F1 in phase
four in place of two rook rules, which renumbers the king rules to
4.R2–4.R4 / 4.F2–4.F4. The same decision record carries each change and its
check.

## KRK phase-zero rules use Z

On 2026-10-24 Daniel renamed the KRK phase-zero rules from Q to Z, matching
the KQK methods: KRK half-board Z1/Z2 and KRK quarter-board Z1–Z3 (C1 and B1
now say "If Z1 applies, follow Z1"). The example files are `z1-rank.pgn` and
`z2-file.pgn`. Entries above dated before this rename, and historical
records and pinned checkers, keep the old Q names. All three KRK controller
graphs are identical apart from these labels.

The same day Daniel merged KRK quarter-board Z1–Z3 into one rule, "Z1 Early
finish. Perform the mating task." The entry condition is exactly the union
of the former three pictures (checked on all 249,984 placements), and all
three performed the same task. The mating task is now its own section after
phase five, so phase zero, C1 and B1 refer to it without pointing back into
phase zero. C1 and B1 state corner opposition themselves; the other two
pictures do occur mid-game, where the method keeps its ordinary rules. The
controller graph is unchanged.

Also on 2026-10-24 Daniel split KQK knight approach's phase zero into phase
zero A (corner opposition, ZA1 "Play any mate in one") and phase zero B
(guarded corner mate, ZB1), matching KQK half-board and quarter-board. Each
phase-zero rule is now a plain action; the conditions are in the entries.
Principle: one phase zero per distinct finishing action. The controller graph
is identical apart from labels (Z1 to ZA1 on 784 moves, Z2 to ZB1 on 16).

Daniel then reworded knight approach K3 to "There is a one-line cage: move
the queen to its cage lock square", because the cage lock square is defined
only for one-line cages. In all 2,848 reachable K3 positions Black is in a
corner, a one-line cage with a single orientation exists, and K3's one move
goes to its lock square. The wording names that move; play is unchanged.

## Phase exit states

On 2026-10-24 Daniel renamed each phase's "Result" to "Exit state", defined
once in all five methods: the position when a phase is left, after Black's
reply to the phase's last White move, or at mate. It adds no check for the
player. Knight approach phase two now exits with "the final cage, or a cage in
which our last move put the queen at knight distance", because Black's reply
often leaves knight distance. All 26 exit states were measured on the
controller graphs and hold; play is unchanged. Entries above that say
"Result" mean the exit state. See [the exit-state record](../exit-state.md).

## KQK: the knight's-move corner block is not a cage

On 2026-10-25 Daniel replaced the KQK quarter-board and knight approach term
"forbidden cage" with one clause in the cage definition: the queen is not a
knight's move from the block's corner. These are exactly the six-square
blocks. Rules no longer repeat "excluding the forbidden cages"; knight
approach phase one enters on "there is no cage". KQK half-board keeps its own
knight-square exclusion. All three KQK graphs are identical. See
[the record](../kqk-knight-corner-block.md).

## Measurement reproducibility

Adopted by Daniel on 2026-10-14:

1. Commit the exact source of every adopted or production build before recording
   its measurement. A patch is not a substitute for that commit.
2. Experiments may use a retained base commit and a permanent patch in
   `decisions/evidence/`, or an exact committed checker that generates the patch.
   Name the base commit and the patch/checker version in the record.
3. At recording time reconstruct the experimental source and verify that its
   runtime identity matches the measured build before accepting the result.
4. Never squash or rebase away a commit that a record cites. Preserve the
   original measured tree and distinguish it from later combined adoptions.

A runtime identity alone cannot recover an uncommitted tree. Describe missing
historical snapshots honestly; do not claim that a nearby commit reproduces a
different recorded identity. These requirements govern future recordings and
do not retroactively supply missing historical sources.

## Purpose

Develop complete KRK and KQK mating procedures expressed as human-readable,
human-understandable instructions, with reproducible computational verification.
Daniel's contribution should be clearly attributable in a lasting, citable
document. Since 2026-10-29, ease of learning, remembering or practical execution
is not a publication claim; practical usability remains untested.

The playing instructions define the methods. Code implements and measures them;
it must not silently supply judgment or safeguards absent from the instructions.
Mathematical correctness, faithful implementation and human usability are
separate claims, each needing its own evidence.

## Publication is premature

**Current status: NOT READY FOR FURTHER PUBLICATION.**

The repository and release 0.2.0 already exist publicly. Preserve that history.
This decision governs scientific papers, preprints, archival deposits and
publication-readiness announcements or releases. Since 2026-10-29, learner
readiness is not claimed. Ordinary development and review can continue.

Development releases, decided by Daniel on 2026-10-14 when he asked to cut
release 0.3.0: cutting a version tag and GitHub release is not the publication
this gate governs. Clearly labelled development releases are allowed; the gate
stays for papers, archives and publication-readiness announcements.

Earlier development releases were labelled as not yet certified for learners;
preserve those historical labels. Future development releases state that
practical usability has not been tested and do not clear a publication candidate.
An assistant prepares one only when Daniel asks for it; a generic request to
publish is not such a request. It carries the technical verification in
[RELEASING.md](../../RELEASING.md), not the readiness evidence below, and neither
passes nor replaces this gate.
Because archives stay gated, it must not create an archival deposit: any automatic
GitHub-to-Zenodo archiving stays off.

Do not assume that publication will attract contributors who will correct the
instructions. Readers may learn the method once and memorize it. The project
must take responsibility for clarity and correctness before asking them to do so.
Later corrections remain possible and must be made honestly, but are not a
substitute for preparation.

Before publication, the exact candidate must pass the evidence gate in
[publication readiness](../../publication-readiness.md):

1. At least two other independent AIs must understand the instructions as intended.
2. Each must independently derive and play the technique from those instructions,
   documenting ambiguities and failures rather than repairing them silently.
3. Each must assess readability, interpretation and player obligations. Since
   2026-10-29, practical human testing is optional and not a publication condition;
   practical usability is explicitly untested and not claimed.
4. Further simplification must be investigated and the remaining issues resolved
   or explicitly justified. The manuscript and attribution package must be ready.

Passing software checks alone does not pass this gate. Historical reviews are
valuable evidence, but do not automatically satisfy this new review requirement.
Use [RELEASING.md](../../RELEASING.md) to check the gate whenever publication is proposed.

On 2026-10-22 Daniel clarified the review plan: the first independent AI
round is diagnostic, not confirmation of a finished method. Its purpose is
to expose problems that lead to revised playing instructions. Further review
rounds must assess the revised candidate; do not declare completion from the
first round's successful implementations or mating figures. A later round
is not automatically confirming either: unresolved findings still need work.

Once a replacement review round has been received and recorded, Daniel
permits deleting superseded first-round results and redundant review artifacts
from the current repository. They need not be kept as a historical collection.
Before that cleanup, preserve the current instructions, adopted decisions,
unresolved work and evidence still needed for the current candidate, and update
references and dependencies affected by the removal. This is a retention-policy
clarification; it does not request deletion now or a rewrite of Git history.
Until superseded, keep each ongoing round's inputs and outputs frozen so its
independence and findings can be assessed accurately.

On 2026-10-15 Daniel made the independent instruction-review boundary explicit:
an AI must be able to assess and independently implement the written method
without seeing the project's code. Use fresh reviewer contexts and isolated
instruction-only workspaces. Retain the supplied inputs and access record, and
freeze each reviewer's initial interpretation, findings, games and derived code
before comparison with the project implementation or intended resolutions.
Give reviewers the concerns learned from missed general playing checks and
ambiguous target-arrival wording: audit every demand on the player, phase
continuations and boundary cases, without providing the candidate's answers.
Code agreement and exhaustive mating results do not establish usability.
Consulting project code during independent derivation does not meet this
requirement; an unsupported claim of independent derivation is insufficient.
Apply the detailed procedure in [publication readiness](../../publication-readiness.md)
to both independent reviewers and every method included in a candidate. This
strengthens the existing publication gate; it does not certify a current method
or change the permission for clearly labelled development work.

## Simplicity is part of the method

On 2026-10-26 Daniel asked to retain the practical Gemini review workflow for
future rounds. Use the installed Antigravity CLI (`agy.exe`), check the available
model IDs and request high effort explicitly. Argon High remains preferred;
Daniel now authorizes Flash High when Argon's quota is exhausted, superseding
his earlier prohibition on that fallback. If a requested version is absent
from the installed inventory, clarify the actual version rather than inventing
an alias. Preserve the isolated workspace and frozen artifacts across a model
switch. Daniel explicitly confirmed `gemini-3.8-flash-high` as the available
Flash High option on that date. Record both models and their access stages,
and do not count the switch as another independent review. The
[review instructions](../../docs/instruction-litmus-test.md)
record CLI setup, staged freezing, bounded measurement and audit-preserving
cache requirements. No playing instruction or publication gate changes.

On 2026-10-18 Daniel requested a small instruction-only first test for all five
methods: have an AI independently implement the instructions, then request
measurements including every permitted choice. The headline lengths are the
maximum and mean of each start's longest permitted mating line, with every
starting position weighted once. Report universal success and failures before
interpreting those figures. Do not substitute random-play averages or conceal
failing branches. Keep the first test small, preserve the initial independent
artifacts before measurement and comparison, and use separate isolated inputs
for each method. The [test procedure](../../docs/instruction-litmus-test.md) and packet
exporter implement this workflow; generating packets is not an AI test result
or publication certification.

Later on 2026-10-18, after the local Gemini and Grok KRK half-board runs,
Daniel emphasized that the main wording problems must be part of the review,
even when exhaustive play succeeds. Identify the few phrases the reviewer
could not confidently implement, distinguishing an actual interpretive
decision from an alternative merely listed for completeness. Ask focused
follow-up questions when the saved artifacts do not establish this, and keep
retrospective answers distinct from the frozen first reading. Agreement on
code or measurements does not show that the wording felt natural. This
process clarification does not adopt any change to the playing instructions.

Aim for instructions that can be read, understood and then remembered. Minimize
the number of checks, exceptions, phase decisions and facts a player must retain.
A shorter mating line is useful, especially because a long line leaves little
reserve for mistakes, but an extra rule also has a cost in concentration.

Phase results state the target position only. Keep the bare playing instructions
together in one uninterrupted section, so readers can see what to memorize.
Put explanations in a separate section, repeating the corresponding phase titles
in order. Put phase information, such as move bounds and which piece moves, there
too. Keep examples in their own section, also arranged in phase order.

No general playing checks, decided by Daniel on 2026-10-15. "How to perform
the instructions" explains how to read the rules: start, rule order, free
choice among allowed moves, and entering or skipping a phase when a rule says
to proceed to it. It must never contain a playing instruction, and above all
no check the player applies after every move or every Black reply, such as
"proceed to the next phase if the current phase's Result is reached". Such a
check is an instruction hidden in the instructions; it makes the player carry
general rules in mind instead of focusing on one simple task. Every exit
belongs in the rule that makes the move: when a phase's Result can be reached
by that move or by Black's reply to it, the rule's continuation says so,
using the attached "- Then ..." form. Explanations must not reintroduce a
general check either, for example "at each turn, look at what is already
achieved". The queen quarter-board proposal's general stalemate prohibition
remains scheduled for replacement. For the queen half-board, Daniel authorized
the single corner-specific geometric condition recorded above on 2026-10-15;
the adoption record gives its evidence.
Verify every continuation against the complete graph with
`tools/checks/explicit_continuations_check.py` after any rule change. The
[explicit-continuations record](../explicit-continuations.md) lists the
exits added on 2026-10-15.

For worked games, explain the decisions phase by phase: why a phase is entered,
which rule supplies each move, and exactly when its goal is reached and the next
phase begins. Present the complete game after that explanation.

Minimize vocabulary as well as rules. Integrate the knight-move geometry into
"queen knight distance" rather than defining another term. Assume ordinary chess
knowledge, such as a guarded square. Explain the queen's rectangle first, then
call it a cage when Black's king is inside and our king is outside.
The cage definition also requires that the queen is not attacked by the black
king or guarded by our king. State this condition in the definition, rather
than repeating it in C1 and K2.

The valid-cage definition, revised on 2026-10-10, is a cage with cage size
greater than two. Cage size counts interior squares, including Black's square;
the queen's rank and file are walls and do not count. This replaces the
four-picture exception list. Do not mention checkmate in this definition.
The former K2 selected the smallest valid smaller cage, retaining tied minima.
On 2026-10-12, Daniel replaced that area comparison with the adjacency-based
preparation described below.

On 2026-10-17 Daniel aligned the cage-knight cage definition with KQK
quarter-board: use the inclusive rectangular block, our king outside the
whole block, and the same turn-dependent queen-protection condition. Cage
size now counts all squares of that block; a valid cage has size greater
than six. This supersedes interior-size counting and the greater-than-two
wording above. The validity thresholds are equivalent, so the permitted
cages and moves are unchanged. Update current examples and implementation
terminology; historical evidence retains its original counting convention.

Once phase five is entered, M1 requires only a mate in one. No condition on
the cage after the mating move applies. Z1 in phase zero is the explicit startup
mating task.
The other phases follow their own instructions; do not add a general early-mate
override. A player may depart from the method to mate earlier, but those choices
are not part of the method or its measurements.

KQK move order, adopted on 2026-10-09: state explicitly that we play White's
king and queen and White has the move. Start with phase zero, then follow
the phases through mate in phase five. Use "Result" instead of "Goal" in
the KQK instructions. Each rule states which phase or rule to use next,
after Black's reply; proceeding never permits two consecutive White moves.
Check completed results before selecting another rule (superseded on
2026-10-15 by "No general playing checks": each rule's continuation now
states its exit). A final cage reached in an earlier phase advances directly
to phase four, or phase five if our king is already on the target band. Record completion before Black replies;
check the next phase's entry condition after Black replies, with White to
move, as clarified on 2026-10-10. Phase two's entry condition is "there is no
final cage and our queen is not at knight distance"; phase three's is "there
is no final cage". Do not repeat the valid-cage invariant in these entry
conditions. Do not require knight distance when entering phase three after
Black's reply: K1 has already completed phase two.

Attach post-move continuations to their move instruction with a hyphen and
"Then", as adopted on 2026-10-10. Use
"- Then after any Black move, proceed to phase [number]"
for phase advances and "- Then after any Black move, continue with [label]"
for restarts. The continuation applies only after that rule's move is played;
it is not an independent instruction. Keep any post-move branching, such as
F3's final-cage check, inside that attached continuation. In K2 and F3,
check for the final cage immediately after White's move, then wait for
Black's reply before advancing to phase four or restarting the phase.
Put the final-cage condition before "after any Black move" in the wording;
the player must not need to know that the final cage survives Black's reply.

Keep "How to perform the instructions" short, with the start/phase-entry
paragraph, explicit rule order and freedom of choice, and the one-pass note.
On 2026-10-10, Daniel accepted review10's correction: use the current phase's
rules in order and play any move allowed by the first rule that supplies one.
At that revision, K2 said "any move" creating the smallest cage size to include
tied minima; the 2026-10-12 adoption replaces that selection.
Put concrete continuations in the rules. K2's final-cage exit is explicit in
its continuation.

Daniel declined review10's proposed merger of phases two and three on
2026-10-10. Keep phase two as short preparation and phase three as the repeated
final-cage task. K1 and F3 share the same queen-move test, but their
continuations differ. Explain this shared move in phase three.
Reusing the label K1 for F3 is under consideration, not an adopted renaming.

On 2026-10-10, Daniel rejected the proposed K2 continuation that returns to
phase two and rechecks its entry condition: phase continuations should show
forward progress, and restarting the same phase at its entry is unnatural to
read. (On 2026-10-27 he adopted a forward K2 continuation to phase three at
knight distance; see the knight-approach continuation entries above.) Investigate instead a phase two that makes one queen move to the smallest
reachable valid cage, then proceeds to phase three. Daniel explicitly chose
one shrink, not repeated shrinking. This is research, not an adopted change;
check the newly reachable phase-three positions and king-obstruction cases.

Daniel subsequently identified comparing cage areas as cumbersome for his
blitz play. On 2026-10-10 he requested research into C1 building a valid cage
whose queen rank or file is adjacent to Black's rank or file, followed directly
by the final-cage phase, deleting knight preparation and its two rules.
Prioritize visible geometry over requiring the smallest cage. The
[adjacent-wall investigation](../kqk-adjacent-cage.md) measures this proposal
and its necessary F1 condition; it remains development research, not an adopted
change to the current playing instructions.

Daniel requested implementation of the adjacent-wall proposal on 2026-10-10,
then interrupted that work because he dislikes the explicit two-and-three
placement condition in F1. Check his revised idea of retaining phase two with
K1 alone before adopting a changed method. The
[K1-only investigation](../kqk-adjacent-k1.md) finds one-move preparation
always available away from corners in the reachable variant, but 3,472
non-final corner positions have no valid K1 move. Keep the implementation
draft on hold while the corner treatment is resolved.

Daniel then proposed a new K1 creating the final cage when Black is in a
corner, followed by K2 using the former knight-distance move. The
[corner-preparation investigation](../kqk-adjacent-corner-prep.md)
finds that 1,032 reachable corner positions cannot finish in one queen move.
A two-move corner task has complete local availability evidence, but its
full-method measurement was stopped at Daniel's explicit request on
2026-10-10. Do not continue checking until he resumes that work. Retain the
unverified checker as a draft and distinguish it from completed evidence.
The branch was renamed to `further-grinding` at Daniel's request.

On 2026-10-11, Daniel proposed leaving C1 open and using three preparation
rules: K1 creates the final cage if possible; K2 creates a valid cage with
a queen wall adjacent to Black, without crossing Black's rank or file;
K3 reaches knight distance without crossing either line. His K2 continuation
records knight distance immediately after White's move, then advances to
phase three after Black replies, or restarts K1 otherwise. The
[three-rule investigation](../kqk-three-rule-preparation.md) verifies
the timing repair but finds a repetition even with the crossing restriction:
Ka1/Qc6 against Kg8 permits Qf3 Kh7 Qc6 Kg8. Keep the proposal unadopted;
82,008 starts lose the universal mating guarantee. This new investigation
does not resume the previously stopped two-move corner task.

On 2026-10-12, Daniel revised the preparation order: retain the current
open C1, then try K1 (the existing knight-distance move), K2 (establish
wall adjacency if neither wall is adjacent, without a minimum-area search),
and K3 (create the final cage). K2 continues directly at K1 after Black's
reply. He notes that K2 cannot itself reach knight distance, since K1 would
already have supplied that move; check this consequence of rule priority.
The investigation measured every permitted choice, the corner-finishing
guarantee and whether K2 can repeat before the adoption below. It did not
resume the stopped two-move corner task.

The [12 October investigation](../kqk-knight-adjacent-finish.md) confirms
the new order: all 144,508 starts mate, overall maximum remains 32 White
moves, and the mean longest-line cost is 0.063 moves. No selected K2 move
reaches knight distance; K3 creates the final cage uniquely in all 2,848
states where it is selected. K2 can still repeat after Black removes the
new adjacency, so phase two takes at most three moves. Daniel adopted this
order on 2026-10-12 and requested implementation and publication. Its K2 is
an adjacency move, without a strict area-decrease test;
128 permitted choices preserve the area, while none enlarges it in the
checked reachable graph.

Current preparation instructions: use K1, then K2, then K3. C1 still permits
any valid cage. K2's non-final continuation retries K1 directly after Black's
reply, even if the queen is then at knight distance; it never rechecks phase
entry. A K1 move completes preparation before Black replies. Any final cage
created by K1 or K2 exits immediately after Black's reply, and K3 explicitly
advances to phase four. Keep the current F1â€“F4, T1â€“T3 and M1 unchanged.
Replace old minimum-area examples and the two-move preparation bound with
the measured three-move bound.

Publish this adoption as development work on `further-grinding`. The generic
request to publish does not revise the publication gate: independent AI
reviews and human practice for this exact version remain pending, so no
formal release, tag, archival deposit or readiness announcement is authorised
by that request alone.

Daniel also requests a later human-facing improvement to cage validity:
avoid asking players to think about tiny invalid cages everywhere on the
board. Investigate a corner-specific explanation of the size-one/size-two
exclusion, with visible pictures for Black in a corner or its neighbouring
edge square. Keep this as a development task until the exact wording and
scope are checked.

Phase-two rules are K1â€“K3. Keep their labels consistent in instructions,
examples and code. The adjacency-based K2 and final-cage K3 were adopted on
2026-10-12; avoid reintroducing the former L-shape association.

Phase three uses F1â€“F4 for the final cage; phase four uses T1â€“T3 for the
target band. Keep these labels consistent in rules, continuations, examples
and the implementation. These naming changes do not change the permitted moves.

T2 reduces target band distance, corrected on 2026-10-10: distance to Black
in the 2026-10-09 wording was a slip of the pen. Define target band distance
after target band as the king distance from our king to its nearest square.
T1 still takes priority when our king can reach the target band immediately.
T3 keeps target band distance unchanged. Use the same defined term in both
rules. Ordinary chess legality is assumed; omit "legal" when describing
king destinations in the playing instructions. Remove redundant
opening fallback phrases from K2, F4, T2 and T3: rule order supplies the priority.

Plan an illustrated complete game through all five phases as the reader's first
introduction, before the formal instructions. It should anchor the method in a
concrete example. Track this work and further readability checks in the
[development task list](../../TASKS.md).

For every proposed simplification:

- Look for geometry that makes a move forced. If exactly one queen move meets a
  rule, state that directly within its proven scope instead of asking the player
  to search among candidates.
- Check whether a condition is redundant, or can be replaced by an easier visible
  condition. Verify edge cases, stalemate, capture and remembered method state.
- Separate a statement about a particular phase or an existing cage from a claim
  about every legal position. Do not generalize a corner observation unchecked.
- Compare the worst-case line, ordinary effort, memory burden and margin for
  mistakes. Do not optimize move count at the expense of an unexamined rule.
- Reconcile the final prose, examples and implementation, including every move
  allowed by a rule and every legal reply by the defending king.

Current decision: the KRK rank/file cage switch remains optional. The proposed
selective mandatory switch is an experiment, not an adopted instruction. Any
change to this decision needs an explicit method decision from Daniel.

Retained research idea: [KQK corner finishing within two queen moves](../kqk-corner-final-cage-research.md).
Its specified plans were checked computationally, but are not adopted instructions.
For now, C1 still requires a valid cage.

Use "valid cage" and "queen knight distance" as separate concepts in the current
KQK instructions; drop "L cage" and "L-distance". Every move in phases two and
three must keep the cage valid. Put phase facts, such as a move bound and which
piece moves, under Information in the explanations rather than in the instructions.

Current KQK decision, 2026-10-09: F1 is "Corner finish". If Black is in a
corner, move the queen to a cage lock square of that corner (wording of
2026-10-25). This establishes the final cage: exactly one of the corner's two
cage lock squares is reachable. The guarantee applies to reachable
phase-three positions, not arbitrary corner positions. F3 can also establish the final
cage when Black is outside the corner; retain every permitted Follow choice,
including a non-final move when a final-cage move is also available. This
replaces the earlier priority for every available final-cage move. F2 is
"Invert": if the queen is on an edge and Black is already at knight
distance, move orthogonally inward to knight distance. This move is always
possible and unique under those conditions; do not ask the player to check
its availability. F3 "Follow" reaches another queen square at knight distance
without crossing Black's rank or file. Follow can enlarge the cage; do not
describe it as a shrinking rule.
F4 "King march", adopted on 2026-10-10, permits any king step outside the
cage, staying off its walls. No distance comparison to Black is required.
This supersedes the 2026-10-09 reduce-or-maintain king-distance rule, which
had already removed Manhattan distance from the KQK playing vocabulary.
The exhaustive comparison preserves the 23-move phase-three and 32-move
overall bounds, with up to six extra moves for individual starts. Daniel
chose the freedom to concentrate on the queen moves. F3 retains every
permitted Follow choice; diagonal preference remains an optimization idea.
F1 has no rank/file-crossing condition: such a final-cage move cannot cross
either line in reachable phase three, so that check is redundant there.

On 2026-10-12, Daniel began refining the KRK quarter-board instructions to
the same presentation standard as KQK. Group cage-related definitions under
"Cages" in "The words", and make "Once the cage is one line" a subsection
of "The words". This first structural edit does not change the playing rules.
Keep individual terms such as king distance and connection directly under
"The words"; do not create a subsection for a single term.

Quarter-board phase-zero and connection refinement, adopted on 2026-10-12:
call the startup section "Phase zero"; Q1â€“Q3 each give the position followed
by the mating task, and Q3 otherwise advances to phase one. Move the startup
introduction to Explanations. Split the former C2 into C2 building the
smallest guarded cage (then phase three) and C3 connecting on a guarded
square (then phase two). Rename the former preparation C3 to C4. Its first
move continues with C1 after Black replies: the
[complete check](../krk-quarter-phase-zero-connection.md) confirms that
skipping C1 permits stalemate. After C3, phase two's B1 supplies the remaining
opposition check. All permitted controller moves and mating bounds are
preserved by this refinement.

Quarter-board instruction-reading guidance, refined on 2026-10-12: align
the short start, phase-entry, first-applicable-rule and one-pass wording with
KQK. Until every quarter-board rule has an explicit continuation, retain
one short default: after Black's reply, restart the current phase unless its
goal is reached, then advance. Complete specified manoeuvres as directed.

Quarter-board simplification adopted on 2026-10-12 after review12: C2
allows any guarded cage, removing the minimum-area comparison. Retain
R1's strictly-smaller comparison. Define the complete three-White-move
mating task once in phase zero; Q1â€“Q3 call it, while C1 and B1 refer
directly to Q1. Once a task starts, complete it through mate without
returning to another rule or phase. Permit every forced sequence within
the original allowance; the implementation must remember the remaining
White moves, never resetting the allowance after Black replies. Label
C1/B1 "Corner opposition" and give each ordinary phase a Result.
Phase Information belongs in the explanations; distinguish ordinary
connection/building bounds from C1/B1's separate mating task.

Quarter-board cage definition and continuations, refined on 2026-10-12:
a cage requires our rook to be guarded by our king, always. Do not use
KQK's alternative "not attacked or guarded" for this KRK method. This
absorbs the guarding requirement in C2, B2, B3 and R1; their shorter
wording permits no unguarded resulting cage. B2/B3 proceed to phase three,
and B4 restarts B1. R1 checks for a rank or file cage immediately after
White shrinks; if present, enter phase four after Black replies, otherwise
restart R1. R2 keeps its required rook follow-up before its continuation.
FR1/FR2 restart FR1 and FF1/FF2 restart FF1 while the final cage is absent.
Once the phase Result is reached, advance rather than playing another
restart move. MR2/MF2 wait for Black's reply and then play MR1/MF1.

On 2026-10-17 Daniel adopted the KQK quarter-board definition's explicit
rectangular blocks for KRK quarter-board: opposite corners are the rook's
square and a board corner, both included. Black occupies the block away from
the rook's rank and file, our king is outside the whole block, and our king
always guards the rook. There is no distinction by side to move. This
clarifies the existing inclusive cage geometry and protection requirement.

On 2026-10-18 Daniel superseded guarding as part of the KRK quarter-board
cage definition: keep the geometry and remove the persistence note. State
guarded destinations explicitly in C2, B2, B3, R1, FR1 and FF1, preserving
the existing minimum, non-crossing conditions, targets and continuations.
Daniel also explicitly accepted the additional R2 wording: "the only rook
move to a guarded square that re-establishes it". After R3 Kb2 Ke2 from
Ka1/Rb1 against Kd2, both Rc1 and Rd1 restore a geometric cage, but only
Rc1 is guarded; Rd1 permits Kxd1. The controller's cage-size helper becomes
geometric, with guarding kept locally in the individual rules, including R1
and the remembered R2 restoration. This does not adopt a global guarding
instruction or change the mating moves. The check and adoption are recorded
in `decisions/krk-quarter-geometric-cage-proposal.md`.

Quarter-board phase-three rule split, adopted on 2026-10-12: keep R1 Shrink,
then R2 Restore the cage, R3 Reach a shrink target, R4 Move aside and
R5 Approach a shrink target. Define the two shrink targets once: the squares
next to the rook towards Black, one on its rank and one on its file. R3
continues directly with R2 after Black replies, even though the cage was
lost by placing our king on its wall. R2 has exactly one restoring rook move
in every reachable case; no previous cage size needs to be remembered.
Daniel explicitly approved giving R2 the same rank/file-cage phase-four
exit as R1. R4 and R5 restart R1. The split preserves every permitted move
and the 33-White-move maximum; retain the
[verification](../krk-quarter-five-reduction-rules.md).

Quarter-board phase entries, shortened on 2026-10-12: use "Enter if:"
as in KQK. Phase one: our king and rook are not connected. Phase two:
there is no cage. Phase three: there is no one-line cage. Phase four:
there is no final cage. Phase five: there is the final cage. Earlier
phases and direct continuations supply the other prerequisites; do not
repeat them or add "use these rules" phrases. Keep move bounds and
explanatory guidance in the explanations.

On 2026-10-12, Daniel clarified his intended quarter-board R1: shrink
without crossing Black's rank or file, choosing the smallest cage available
under that restriction. He uses blitz play as a reference for judging rule
simplicity; comparing areas after crossing a line is too cumbersome for that
purpose. The [research](../krk-quarter-noncrossing-shrink.md) preserves
mate from all 175,168 starts, with maximum 36 instead of 33. No position
offers both crossing and non-crossing shrinks; crossing is the sole rook
shrink in 480 positions. Optional crossing shortcuts also preserve mate and
the 36-move bound. This request was to measure the proposal; adoption and
wording remain pending. These checks do not establish observed blitz usability.

Daniel then requested measurement of R1 always choosing the smallest guarded
cage, with crossing permitted. The [comparison](../krk-quarter-smallest-shrink.md)
preserves mate from all starts and the 33-move maximum; the mean longest line
falls from 24.262 to 24.074. This too is research, not an adopted change.

Daniel subsequently adopted the non-crossing R1 on 2026-10-12: choose the
smallest cage obtainable without crossing Black's rank or file. Do not
offer crossing as an optional tip; its measured benefit does not justify
the extra instruction. The cage-size definition stays. In the explanations,
describe the unique shrink axis and moving as far as possible while keeping
the cage. Update the quarter-board maximum to 36 and phase-three bound to 30;
keep the other rules and R2 restoration unchanged. Retain the
[adoption verification](../krk-quarter-noncrossing-adoption.md).

On 2026-10-13, Daniel asked whether the shrink-target king rules could be
replaced by reducing king distance to Black while keeping the rook guarded.
The [check](../krk-quarter-king-distance.md) finds no such move in 800
of the 3,520 positions where adopted R1 cannot shrink, including every R4
case. Keep the current rules; this strict-distance formulation is not a
complete replacement. No conclusion is made about the unspecified video's
full method or a different distance/continuation rule.

Daniel clarified that king distance may remain unchanged when no reducing
step exists, still guarding the rook. The
[complete check](../krk-quarter-king-distance-fallback.md) confirms that
this fills move gaps but permits cycles: 166,224 of 175,168 starts lose the
universal mating guarantee. Ka3/Rb3 against Kc4 permits Ka2 Kc5 Ka3 Kc4,
repeating the board and method state. Keep the current target-based rules.
A target-free rule with an additional progress condition remains a different,
unverified proposal; do not silently choose a preferred unchanged-distance step.

Daniel next proposed excluding the rook's square from hypothetical king
routes. He confirmed the shortest-route reading: a2 to c4 with Rb3 has
distance three, not four. The [complete check](../krk-quarter-rook-route-distance.md)
validates the metric by BFS and a separate formula, but the guarded
reduce-or-keep rule still permits cycles from 166,224 starts. Kb5/Rb6
against Kc7 permits Ka6 Kd7 Kb5 Kc7. Keep the existing playing rules;
this corrected distance alone is not an adequate progress condition.

Daniel also requested Manhattan distance for the same guarded reduce-or-keep
king rule. The [check](../krk-quarter-manhattan-distance.md) finds 480
reachable method states without a move; only 8,976 starts retain universal
mate. Ke5/Rd4 against Ke3 requires Kd5, increasing Manhattan distance from
two to three. Keep this proposal unadopted and retain the current king rules.

Daniel then specified reduce Manhattan distance if possible, otherwise keep
it unchanged if possible, otherwise increase it, still guarding the rook.
The [check](../krk-quarter-manhattan-fallback.md) fills move gaps but still
admits cycles because it permits any reduction. The precise follow-up,
[minimum Manhattan distance](../krk-quarter-minimum-manhattan.md), exactly
reproduces every current R3â€“R5 move set in all 3,520 relevant boards. It retains
mate from all starts, the 36-move maximum, phase-three maximum 30 and every
individual starting bound. This provides a verified way to replace the three
target-based king rules with one instruction and remove their target definition,
while retaining R2 restoration. This follow-up is research pending adoption;
do not silently replace the current instructions before Daniel's decision.

On 2026-10-13 Daniel chose to retain the visual king rules and adopt the
R5 simplification. R5 Approach is a king step orthogonally to a square that
guards the rook, with the same R1 continuation. The target-distance comparison
is removed from both instruction and runtime. Both targets are at distance two
in every R5 position, and the two orthogonal choices give the same play.
Keep this geometry in the phase-three explanation, not the bare instruction.
For review13's B4 note, say only in the phase-two explanation that our king
and rook share a rank or file when B4 is reached; do not add a proof or describe
it as trivial. Record review13's forced-move property in the explanations:
in phases three to five, every rule has one move except R5's two permitted moves.
The minimum-Manhattan alternative remains unadopted research.
The [review13 response and adoption check](../krk-quarter-r5-adoption.md)
confirms that the complete move graph and every starting bound are unchanged.

The proposed KQK F2-to-F3 shortcut was checked on 2026-10-12 and not adopted.
Black can reach a corner after inversion: Ka1/Qe1 against Kg2 permits
Qe3 Kh1, requiring F1. In the adopted KQK graph, 512 of 11,032 F2 reply
edges reach a corner. Keep F2's continuation at F1.

## Half-board instruction structure

The phase-zero and selection layout below records the 2026-10-13 form.
The common instruction-reading guidance above supersedes those parts.

On 2026-10-13 Daniel began aligning the half-board presentation with the other
methods. Phase zero checks Q1 Corner mate â€” kings sharing a rank, then Q2 Corner
mate â€” kings sharing a file. Each rule begins with its own starting-position
description and keeps its prescribed three-rook-move sequence. Check them only
at startup; once either applies, complete its sequence. This split changes the
labels, not the permitted moves. Keep geometric explanations outside the bare
instructions.

Phase one is "no cage yet": enter if there is no cage; result, a cage.
Order its rules as P1 Cage now, P2 Enter an edge line, P3 Go to a corner.
P1 advances to phase two after Black's reply; P2 and P3 return to P1 after
Black's reply. Phase two is "choose rank or file": enter if there is a cage
and no playing direction has been chosen; result, rank or file play chosen.
S1 chooses rank if only a rank cage exists; S2 chooses file if only a file
cage exists; S3 freely chooses either when both exist. Selection plays no move
and proceeds immediately to phase three, "shrink cage and mate": enter if
rank or file play is chosen; result, mate. Title its two rule groups simply
"Rank Instructions" and "File Instructions", without repeating rule ranges.
Optional switches remain within phase three,
without returning to selection. The one-pass move guarantee applies to the
phases that play moves. This structural split preserves every allowed move.

Split rank play's combined first rule into CR1 Optional switch and CR2 Tighten
cage; shift the later rank rules to CR3â€“CR7. Keep file play at CF1â€“CF6 for now.
Daniel explicitly retained switches when rank tightening is unavailable:
compare with the current rank depth then. Otherwise compare with CR2's best
rank tightening. A switch creates the smallest qualifying safe file cage and
must also shrink an existing file cage. If accepted, it continues with CF1
after Black's reply; if declined, continue through the rank rules. CR2 returns
to CR1 after Black's reply. The later wording refinement removes the repeated
rook-capture condition from CR1 and CF1 and states it in the general instructions:
only consider moves that leave the rook safe from capture. Keep the geometric
cage definition; Black may attack an unguarded rook with its reply, and the
evade rules then apply. Explain that distinction in the explanation section.
This is a structural split of the same move choices, not a change to the
switch policy.

King distance (Chebyshev) is the first definition; king target square is the
last, with rank and file versions. CR6 and CF5 refer to that definition;
CR7 and CF6 use the same target for waiting. Move the target description out
of the approach rules. Explicit file continuations CF2â€“CF6 return to CF1
after Black's reply, except that mate ends play.

On 2026-10-13, a king approach allowing any safe, cage-preserving reduction
of Chebyshev distance to the target raised the maximum from 47 to 59 moves.
Daniel explicitly retained the current shared-rank/shared-file/diagonal
steps. Define their meaning once: along the shared line, or diagonally
reducing both coordinate differences, staying on our king's side of the
rook's rank or file. Do not substitute an arbitrary distance reduction.
The proposed CF4-to-CF5 continuation also fails: 100,988 starts lose universal
mate, including 60 local move gaps. Keep CF4-to-CF1. See the
[research](../krk-half-target-and-continuations.md).

Daniel initially split rank waiting into CR7 and CR8, then approved merging
them on 2026-10-13 after the equivalence check. CR7 Wait moves along the rook's
rank to the edge file furthest from Black; if already there, move one square
inward instead. CF6 uses the same pattern along the rook's file to the furthest
edge rank. Both return to the first rule of their direction after Black replies.
This removes the king-between comparison and keeps seven rank rules.
Treat seven as a presentation preference, not a scientific memory limit.
Keep the fact that our king is already on the target, and the geometric
reasoning, in the explanation. The inward-step exception belongs in the bare
rule because it is an action the player needs to choose. CR3 and CR4 explicitly
continue with CR1 after Black's reply. See the
[adoption check](../krk-half-wait-edge-adoption.md).

Earlier on 2026-10-13, Daniel decided to retain CR1. This decision was
subsequently superseded by the separate optional extension below.
At that stage, the comparison was streamlined: the
rank cage obtainable with CR2, or the existing rank cage if CR2 is unavailable.
Fold the existing-file condition into "tightening it if one already exists".
Do not drop that condition: the smallest available file cage may have the
same depth as the existing cage.

On 2026-10-13 Daniel superseded the decision to retain the switch in the core
instructions: place CR0/CF0 in a separate Optional Optimization section at the
same level as Instructions. Core rank and file play each use rules 1â€“6 and
keep their chosen direction. Including the extension means checking rule 0
first on every turn; its measured maximum is 31 instead of 47. Freely declining
switches on individual turns would retain the 47-move bound. Evaluate queen
versions of both rook methods later; record these comparisons as tasks.

On 2026-10-14 Daniel aligned the half-board phase names with the quarter-board
method: phase one is "build a cage", with B1â€“B3 replacing P1â€“P3; phase two
is "select rank or file", retaining S1â€“S3. This is a naming change only.

Later on 2026-10-14, Daniel renamed half-board phase three to "build the
final cage and mate". Rank rules are FR1â€“FR6 and file rules FF1â€“FF6; optional
switches are FR0/FF0. A final cage means a one-rank or one-file cage (depth one).
These names supersede CR/CF in the current instructions; playing moves are unchanged.

On 2026-10-14, following review15, restore rook safety directly in FR0/FF0:
choose the smallest qualifying cage among moves whose destination cannot be
captured. Do not replace this with "unattacked": an attacked but guarded rook
is allowed. Keep this condition in the individual rules, rather than adding a
general safety instruction. Define opposition once under The words, including
its shared-file meaning in rank play and shared-rank meaning in file play.

## Authorship and the eventual paper

Preserve Daniel's authorship and the development history. The aim is a stable
paper explaining the methods, their reasoning, their limits and the verification
evidence, with a clear author name and a permanent citation.

Research and cite relevant earlier teaching methods. State precisely what Daniel
developed or refined; do not claim worldwide originality without supporting
research. Disclose significant AI assistance and distinguish the author's
contribution, implementation assistance and independent review.

Keep dated drafts, source history, review reports, counterexamples and the final
artifact identities. An eventual public archive provides a dated, attributable
record; a DOI or timestamp alone does not establish who first invented an idea.

The [authorship and publication plan](../../docs/authorship-and-publication.md) records
the initial arXiv/Zenodo research. Do not upload or submit the paper merely to
obtain a date before the publication gate is satisfied.

## 2026-11-28 — KRK half-board reaches the edge

Daniel adopted 1.2 “Reach the edge”. When 1.1 cannot build the cage and the rook is off the edge, move it to any edge square that Black's king does not attack. After Black's reply, resume at 1.1. See the [full-game comparison and adoption record](../krk-half-reach-edge-2026-11-28.md).

## 2026-12-18 — `main` is permanent

Daniel decided that `main`, the GitHub default branch, published version tags and published
releases are never part of a clean-up. Deleting or changing any of them needs his explicit,
separate authorization. The rule is in [AGENTS.md](../../AGENTS.md).

## Pushed version tags are permanent (2026-12-18)

Daniel extended tag protection to the first push. Another machine can fetch a tag
before the GitHub release is published. Recreating the draft tag for 1.0.0 left
Windows with an older commit even though the four PDFs matched. The
[release procedure](../../RELEASING.md#publish) therefore requires an annotated
tag on the verified merge commit and forbids retagging. Keep minor name errors
as Daniel determines. Substantive changes to tagged files or published assets
use the next unused version. Both reviewers still check the tagged draft.

## Branch protection (2026-12-18)

Daniel requires a pull request for every change to `main`, including Zenodo records
added after publication. A rejected push never authorizes weakening protection.
Changing branch protection or repository rulesets requires Daniel's explicit,
separate authorization naming the repository and the intended change. See the
[project instructions](../../AGENTS.md).

## Software and research releases (2026-12-18)

Daniel confirmed that `1.0.0` is the scientific paper’s tag. Further work,
starting with the random-play study in `1.1.0`, can be released separately.
The paper and books remain available in the repository at their published
edition. Carrying them forward unchanged requires no new edition, publication
decision or deposit. Check their identity against the original tag. Verify
new work on its own merits and keep the PR, permanent annotated tag and
independent draft checks in the [release procedure](../../RELEASING.md).
The [publication gate](../../publication-readiness.md) continues to govern
new manuscripts, archival deposits and scientific readiness claims.

For `1.1.0`, Daniel chose to verify the study and documentation and compare
the unchanged method files byte for byte with `1.0.0`. The published method
checks stand for those same inputs. If the comparison fails, investigate
the difference before relying on the earlier verification.

## KRK King-Pursuit (2026-12-19)

Daniel chose **King-Pursuit** for the [KRK method in development](../../docs/methods/krk-king-pursuit-method.md).
The name describes how our king repeatedly seeks opposition while the rook
cuts off space from the side. The development branch is `king-pursuit`.
The playing instructions are unchanged.

The current evidence uses the new name in paths, imports, game headers,
agent reports and a traceback. For the exact files before the rename, see
[commit 12232fe6](https://github.com/dlbbld/krk-and-kqk/tree/12232fe6619a63cd385d4ca3f04abdc970cd1df9).
The original research commits cited in the records still identify the runs.

## King-Pursuit early rook cut (2026-12-19)

Daniel approved cutting on our king's line before the king walks when the
rook can close the edge from beyond Black. In the [Rh1 example](../drafts/krk-king-pursuit-rh1-experiment.md),
after 5.Kb2 Kd2 6.Rh3 Kd1, play 7.Rh2 while our king is still on b2.
The king covers c2 and the rook covers d2 through g2. The rook must land
at least two files beyond Black in the pursuit direction. This priority
applies at the edge plan's E.6 king walk, including rotations and reflections.
It does not approve other proposed entries or replace the released methods.

## King-Pursuit general cut restrictions (2026-12-20)

Daniel approved both restrictions on the [general cut](../drafts/krk-king-pursuit-general-experiment.md#general-cut).
Apply them before comparing the widths of the available strips, including
when reconsidering the cut after taking opposition.

1. When Black's king stands on an edge, consider only an edge he occupies.
   At a corner either adjoining edge qualifies.
2. Skip a proposed cut if the rook already stands on that line behind
   Black's king in the chosen picture. There is no need to slide the rook
   along that line to establish the cut again.

These restrictions govern the choice of a new cut. They leave ordinary
play and subsequent rook moves in pursuit unchanged.

## King-Pursuit fourth rank and direction after opposition (2026-12-20)

Daniel approved the [two example corrections](../drafts/krk-king-pursuit-general-experiment.md#two-opening-corrections)
and both additional continuations.

- With Ka1 and Rd1 against Ke2, close the fourth rank with 1.Rd4.
  Keep the rank closed with 1...Ke3 2.Ra4, then tighten after 2...Kd2
  with 3.Ra3. Return the rook behind our king on the second rank only
  once our king has left the corner. In the line with 4...Kc1 5.Rh2 Kd1
  play 6.Kb1 to avoid repeating.
- With Kb1 and Ra1 against Kc4, play 1.Kc2. Answer both 1...Kb4 and
  1...Kb5 with 2.Rd1. The rook cuts on the far side of both kings, and
  White pursues towards the a-file side of the board.

The wider geometries in the development checker are experimental.

## King-Pursuit nearest safe cage (2026-12-20)

Daniel approved the [nearest safe cage](../drafts/krk-king-pursuit-general-experiment.md#nearest-safe-cage)
for the developing rook-cut method. At the rook escape in 1.3d, use
the fourth rank when the nearer cut is attacked and both kings fit
inside as described there. With Ka1 and Rg1 against Kf2 play 1.Rg4.
With Kc1 and Ra4 against Kb5 the same idea gives 1.Rd4.

The cut completes set-up. In the fourth-rank plan, take mate first,
then tighten as far as permitted before entering the push. Keep the
cut when the rook must escape. Aim our king at rank two with the rook
on rank four, and rank one with the rook on rank three. In Daniel's
example, 8.Ra2 tightens the cage and 9.Rb2 begins the push.

## King-Pursuit parallel pursuit (2026-12-20)

Daniel asked to [keep our king two ranks from the rook](../drafts/krk-king-pursuit-general-experiment.md#parallel-pursuit)
when advancing into opposition would put him on the adjacent rank.
After 7...Ke2 in the Rg4 example, play 8.Kc1. Follow Black along rank
two with our king on rank one. If Black steps onto rank one, the rook
can shrink the cage. At the end of the board, use the finish in Daniel's
variations with 10...Kh2 or 10...Kh1 and 11.Kf2.

Apply the same choice in the four-rank cage with our king aiming for
rank two. The same position can arise during the push or before it.
In either case the king move keeps the cage and its direction.

## King-Pursuit cut before opposition on the same edge (2026-12-20)

**Withdrawn later the same day.** Daniel initially approved the same-edge cut.
When both kings stand on the same edge and our king would move into
opposition, first close the adjacent line if that narrows the cage and
the move is permitted. Resume cage play in the same direction.

In the Rg4 line this gives 10.Rb2. Answer 10...Ke1 with 11.Ra2 and
10...Kg1 with 11.Kd1. Continuing the push without returning to cage
play would allow 10...Kg1 11.Ra2 Kh1 12.Rb2 Kg1, repeating the position.
The same priority gives 1.Rc1 Ka4 2.Rb1. When only Black is on the
edge, the existing opposition rule remains in force.

Daniel then withdrew this exception and restored opposition priority
during the push. Play 10.Kd1 in the Rg4 line and 1.Rc1 Ka4 2.Ka2 in
the other example. The [nearest safe cage](../drafts/krk-king-pursuit-general-experiment.md#nearest-safe-cage)
and [parallel pursuit](../drafts/krk-king-pursuit-general-experiment.md#parallel-pursuit)
remain in force.

## King-Pursuit escape along an existing cut (2026-12-20)

Daniel approved [preserving an existing cut](../drafts/krk-king-pursuit-general-experiment.md#escape-along-an-existing-cut)
during set-up. After checking for mate, if both kings are on the same
edge and the rook already closes the adjacent line, escape an attack
on the unprotected rook along that line to our king's end. Continue
with edge play. With Ka1 and Rd2 against Ke1 this gives 1.Ra2. Answer
both 1...Kd1 and 1...Kf1 with 2.Kb1.

The rook stays on its cut. The earlier decision to take opposition
during the push still applies.

## King-Pursuit five-file cage and wider parallel pursuit (2026-12-20)

Daniel approved the [five-file cage](../drafts/krk-king-pursuit-general-experiment.md#keep-the-five-file-cage)
at the ordinary rook escape in 1.3d. With our king on b1 or c1, Black
on d4 through d6 and our rook attacked on the e-file one rank below
Black, preserve the cut with Re8. This entry includes rotations and
reflections. After 1.Re8 Kd3 in Daniel's example, 2.Kc1 denies Black
the second rank.

Extend [parallel pursuit](../drafts/krk-king-pursuit-general-experiment.md#parallel-pursuit)
to the five-file cage. In four- and five-file cages continue it even
when Black reaches the far edge. The rook's file counts towards cage
width. Daniel's 8.Kc5 and 10.Kb6 both keep our king two files from
the rook. The three-file cage keeps its existing corner finish.

## King-Pursuit with rook cuts adopted (2026-12-25)

Daniel adopted the complete rook-cut version of King-Pursuit, together with
the rules that were still proposals: the general cut, the look for a new cut
after opposition, Choose the side, the edge play with its four-file form,
the pursuit with the rook in front, and the nearest or farthest square in
rules 1.5a to 1.5c. The approvals of 19 and 20 December are part of it.

The [playing instructions](../../docs/methods/krk-king-pursuit-method.md)
replace the rules of 15 December. They have four phases and one board picture
for all directions. The longest game falls from 39 to 30 White moves. The
[adoption record](../krk-king-pursuit-rook-cuts-2026-12-25.md) lists the
source of every rule, the old and new rule numbers and the checks.
