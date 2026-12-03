# Structural audit of the three method books

Reviewed commit `718be43c8d792c0e2cbd9585faee4da2f43de7b1` on `codex/post-0.8.0`. Runtime source identity `443117dacc17f82e`.

Daniel asked on 3 December 2026 for a structural review of the three method books after his rework. This review covers the three HTML books. It is not one of the two independent AI reviews required by the publication gate. Every reviewer and checker was Claude (Opus 5.5).

## How it was made

1. **Review.** For each book, a fresh reviewer saw only the book (HTML and print) and the formal method document. It worked in five passes:
   1. headings and order, measured against the order of play and the order of the rules;
   2. the playing instructions read as an excerpt, with three test games played from that chapter alone;
   3. a table of every rule against its lesson diagrams, game moves and practice questions;
   4. the first use of each term, marking and symbol, set against its explanation;
   5. information a player needs that appears only in an optional part.
2. **Verification.** Two further checkers per book tried to refute every finding:
   - one against the text of the book and of the formal document;
   - one against python-chess and the method program (`moves` and the full graph export).
   They also re-checked the problems that this morning's blind test of the pre-rework books (`11a439dd`) had found and that are still present.
3. **The playing instructions against the program.** For each book, a checker implemented the chapter **The playing instructions** on its own, without the lessons or the formal document. It then compared the chapter's moves and continuations with the program graph at every node.

Only the findings that survived are listed, in their corrected form. **Checked and not taken in** lists the claims that did not hold.

## Result

**The playing instructions are exact.** Implemented on its own, each chapter gives the program's moves and continuations at every node of the method graph:

| Book | Nodes compared | Differences |
| --- | --- | --- |
| Half-board | 242,840, including all 175,168 starts | none |
| Quarter-board | 176,672 | none |
| Knight Follow | 195,148, including all 144,508 starts | none |

Errors deliberately inserted into the implementations were detected, so the comparison can find differences. In each place where the chapter's wording allows two readings, both readings give the same moves. H10 lists the wording that could still be tighter.

**The rest of the content checks out, apart from the sentences listed below:**
- The diagrams, games, practice answers and statistics agree with the program.
- Eight of the nine test games played from the chapters alone were confirmed move by move. The ninth, Knight Follow game A, started from an illegal position and is excluded.
- No information needed for play sits only in an optional part.

**The books are not ready for publication.** The defects lie in naming, numbering, teaching order, definitions and illustration, plus a few wrong sentences. The most important changes, in order:

1. Give every rule one name. Show it with its number in the lessons, game captions, PGN comments and practice (S1, S2).
2. Correct the wrong sentences in K2 to K6, Q7 and H8.
3. Teach each term before its first use. Teach the rules in their order, or say why not (S3, H2, H3, Q2, Q4, Q5, K1, K7).
4. Fill the illustration gaps (H4 to H6, Q3, Q6, K9).

## Findings shared by the three books

### S1 · One rule, several names, no visible number (medium)

The playing instructions number the rules "step 1", "step 2" within each phase and give each step a name. The books never show the formal ids (2.R5, 3.4, …). Lessons, game captions and PGN comments use other names for the same rule:

- **Half-board:**
  - 2.R3 is "Move the attacked rook" in the playing instructions, but "Evade the attack on the rook", "Save the attacked rook" and "Move the rook out of attack" elsewhere.
  - 2.R7 is "Wait with the rook" and "Wait on the king approach square".
  - The chapter's introduction says "Check the rules in order", but its links say "step".
- **Quarter-board:**
  - 14.Re2 and 16.Rf2 apply the same rule (4.R1) under different captions, "Shrink the one-line cage with the rook" and "Reach the rook lock".
  - 15.Ke3 and 17.Kf3 (4.R4) are "Approach the king's lock" and "Keep the rook guarded".
  - Moves 4, 7 and 10 (all 3.4) carry three different captions.
- **Knight Follow:**
  - Formal 3.5 "Keep the queen in place" is the chapter's "Wait with our king".
  - Formal 3.1 "Corner finish" is "Lock Black's corner", "corner lock" and "Lock the corner".

A reader cannot tell which rule a game move applies, and cannot match the book to the formal document or its game tables.

Fix: use the chapter's name for each rule everywhere, with the formal id in front, for example "2.R3 Move the attacked rook".

Half-board [419](https://github.com/dlbbld/krk-and-kqk/blob/718be43c8d792c0e2cbd9585faee4da2f43de7b1/docs/methods/illustrated/krk-half-board-method-book.html#L419), [428–446](https://github.com/dlbbld/krk-and-kqk/blob/718be43c8d792c0e2cbd9585faee4da2f43de7b1/docs/methods/illustrated/krk-half-board-method-book.html#L428-L446), [748–767](https://github.com/dlbbld/krk-and-kqk/blob/718be43c8d792c0e2cbd9585faee4da2f43de7b1/docs/methods/illustrated/krk-half-board-method-book.html#L748-L767) · Quarter-board [397–405](https://github.com/dlbbld/krk-and-kqk/blob/718be43c8d792c0e2cbd9585faee4da2f43de7b1/docs/methods/illustrated/krk-quarter-board-method-book.html#L397-L405) · Knight Follow [267–271](https://github.com/dlbbld/krk-and-kqk/blob/718be43c8d792c0e2cbd9585faee4da2f43de7b1/docs/methods/illustrated/kqk-knight-follow-method-book.html#L267-L271), [296](https://github.com/dlbbld/krk-and-kqk/blob/718be43c8d792c0e2cbd9585faee4da2f43de7b1/docs/methods/illustrated/kqk-knight-follow-method-book.html#L296)

### S2 · Practice numbering does not follow the phases (low)

- **Quarter-board:** the practice sets are numbered 1 to 6, while the phases are numbered 1 to 5.
- **Knight Follow:**
  - The practice sets are numbered 1 to 6, while the phases are numbered 0 to 4.
  - Set 4 trains the phase-3 rules 3.2 and 3.3, and Q5.1 trains 3.1.
  - Q1.1, the phase-0 corner mate, is filed under "1. Build a valid quarter cage", and no set covers phase 0.
- **Half-board:** the first practice heading, "Build the cage", also covers rules 1.2 to 1.4.

Fix: name each set after its phase and rules.

Quarter-board [512–588](https://github.com/dlbbld/krk-and-kqk/blob/718be43c8d792c0e2cbd9585faee4da2f43de7b1/docs/methods/illustrated/krk-quarter-board-method-book.html#L512-L588) · Knight Follow [323–394](https://github.com/dlbbld/krk-and-kqk/blob/718be43c8d792c0e2cbd9585faee4da2f43de7b1/docs/methods/illustrated/kqk-knight-follow-method-book.html#L323-L394) · Half-board [597](https://github.com/dlbbld/krk-and-kqk/blob/718be43c8d792c0e2cbd9585faee4da2f43de7b1/docs/methods/illustrated/krk-half-board-method-book.html#L597)

### S3 · The lessons hide the phases (low)

The phases appear only in the playing instructions. The lessons speak of other things instead:
- "jobs": 2 in half-board, 4 in quarter-board (one of them in a practice question), 1 in Knight Follow;
- "stage", "setup" and "preparation";
- "the opening". Quarter-board uses this word in three senses: the start of the game (125), a phase-entry condition (274), and an opportunity in Q5.2 (578).

The chapter titles mislead too:
- "Before the first move", in both rook books, teaches phases that last several moves.
- Knight Follow's chapter "Reach the target cage" teaches phase 4.

Fix: name the chapters and lesson headings after the phases and rules, and replace "job", "stage", "setup", "preparation" and "opening".

### S4 · The diagram keys do not match the diagrams (low)

- **Half-board:**
  - The key says "An amber line marks the rook's fence", but 49 of the 85 cage diagrams draw none: Rank play 24, File play 3, Practice 20, and 2 in the idea chapter.
  - Lighter arrows appear from "Before the first move" on, but are explained only in the game chapter.
  - Dark outlines also appear on boards that are not mates.
  - The orange cross is not in the key.
- **Quarter-board:**
  - Outlines appear on Black-to-move boards (149, 257, 266), although the key limits them to mating diagrams.
  - Green cage shading is drawn on 2×2 rectangles that are not valid cages (140, 148, 157).
  - The four plan diagrams and the box "How long does mate take?" sit under "Additional diagram markings" without a heading of their own, and the contents lists "Reading the diagrams" as a chapter.
- **Knight Follow:**
  - The knight-distance outline is missing from 8 lesson boards where the queen stands at knight distance, including the phase-3 boards at 417 and 424. Ten more are question boards, where leaving it out is reasonable. No board draws it wrongly.
  - The statistics box also sits under "Additional diagram markings".

Fix: complete each key, and either draw each marking wherever it applies or say when it is drawn.

Half-board [155–161](https://github.com/dlbbld/krk-and-kqk/blob/718be43c8d792c0e2cbd9585faee4da2f43de7b1/docs/methods/illustrated/krk-half-board-method-book.html#L155-L161) · Quarter-board [81–98](https://github.com/dlbbld/krk-and-kqk/blob/718be43c8d792c0e2cbd9585faee4da2f43de7b1/docs/methods/illustrated/krk-quarter-board-method-book.html#L81-L98) · Knight Follow [84–100](https://github.com/dlbbld/krk-and-kqk/blob/718be43c8d792c0e2cbd9585faee4da2f43de7b1/docs/methods/illustrated/kqk-knight-follow-method-book.html#L84-L100)

### S5 · Consistency points (low)

- "Black guards" breaks the books' own rule that our king guards and Black's king attacks (half-board 253, 610, 618; quarter-board 567).
- Headings spell "defense", the body "defence": half-board 5 against 8, quarter-board 2 against 4.
- In half-board, the 47-move PGN of the earlier method and the two current 37-move PGNs share the White tag "Fixed-direction KRK method", while the book's own games use "KRK half-board method".

## Half-board

### H1 · The rules for play appear in three places (low)

The rules appear in the playing instructions and in two appendices, "The seven cage-play steps in rank play" and "… in file play".
- **Placement.** The appendices come after Practice, but three ordinary chapters follow them: both longest defences and "Why the method works".
- **Inconsistent pointers.** The lessons point to different versions. Rank play tells the reader to "look for the first move that applies in the seven steps of rank play" (266), a list the reader has not yet seen. File play points to both versions.
- **Differing wording.** The mate sentence differs: "On the last rank or file in your playing direction" (441) against "On the first or eighth rank" (711).

The appendices are presented as optional one-direction versions and otherwise agree with the chapter.

Fix:
- Place the appendices directly after the playing instructions or at the true end.
- Point the lessons to the playing instructions.
- Use one mate sentence.

[266](https://github.com/dlbbld/krk-and-kqk/blob/718be43c8d792c0e2cbd9585faee4da2f43de7b1/docs/methods/illustrated/krk-half-board-method-book.html#L266), [417](https://github.com/dlbbld/krk-and-kqk/blob/718be43c8d792c0e2cbd9585faee4da2f43de7b1/docs/methods/illustrated/krk-half-board-method-book.html#L417), [705–733](https://github.com/dlbbld/krk-and-kqk/blob/718be43c8d792c0e2cbd9585faee4da2f43de7b1/docs/methods/illustrated/krk-half-board-method-book.html#L705-L733)

### H2 · The direction choice is taught inside the first build lesson (medium)

- **Placement.** "Choose your direction when it is your turn" is an h4 under "Direct cage build", ahead of "Multi-step cage build". Yet it applies to every start, and the playing instructions make it the start of phase 2.
- **Terms not yet taught.** Its captions already rely on the king approach square ("The king approach square is d1. Walk towards it with Kb1.") and on tightening ("Tighten with Rc2."). Both are explained only in Rank play.
- **Back-reference.** The multi-step section then has to point back to the choice.

Fix: make the choice an h3 after the multi-step build, and limit its captions to naming the direction.

[211–222](https://github.com/dlbbld/krk-and-kqk/blob/718be43c8d792c0e2cbd9585faee4da2f43de7b1/docs/methods/illustrated/krk-half-board-method-book.html#L211-L222), [258](https://github.com/dlbbld/krk-and-kqk/blob/718be43c8d792c0e2cbd9585faee4da2f43de7b1/docs/methods/illustrated/krk-half-board-method-book.html#L258)

### H3 · Terms used before they are explained (medium)

- **"King approach square".** The term appears at 161, 221, 296 and 315, before the lesson that explains it, "A knight's move across the fence" (363).
- **The box at 296.** "How it works · Can Black keep chasing the rook?" tells the reader "Our king on e4 already holds the king approach square, so the rook waits with Rb5". Both the rook wait and the approach square are taught later. The box also continues the far-edge example at 278 but is separated from it.
- **Depth and tightening.** "Depth", "rank cage", "file cage", "smallest" and "tighten" first appear in "Direct cage build" (214, 222). They are explained in Rank play (270) and File play (401).

Fix:
- Move the approach-square lesson ahead of its first use, or define the square in one line there.
- Add the depth definition to "Direct cage build".
- Move the box after King moves.

[296](https://github.com/dlbbld/krk-and-kqk/blob/718be43c8d792c0e2cbd9585faee4da2f43de7b1/docs/methods/illustrated/krk-half-board-method-book.html#L296), [363](https://github.com/dlbbld/krk-and-kqk/blob/718be43c8d792c0e2cbd9585faee4da2f43de7b1/docs/methods/illustrated/krk-half-board-method-book.html#L363)

### H4 · The rook waiting move has no lesson of its own (medium)

- **Where the rule sits.** Rule 2.R7 sits under the h3 "King moves", with a single caption, "Wait on the king approach square".
- **What that caption shows.** White Kd4, Rh5, Black Kc6: Rg5. This is only the "one square inward" case.
- **The ordinary case.** The rook moving to the far edge first appears in the rank game, at 10.Ra6.

The rule itself is stated in full, both in the caption and in the playing instructions.

Fix: add an h4 "Wait with the rook" with both cases.

[361–371](https://github.com/dlbbld/krk-and-kqk/blob/718be43c8d792c0e2cbd9585faee4da2f43de7b1/docs/methods/illustrated/krk-half-board-method-book.html#L361-L371), [477](https://github.com/dlbbld/krk-and-kqk/blob/718be43c8d792c0e2cbd9585faee4da2f43de7b1/docs/methods/illustrated/krk-half-board-method-book.html#L477)

### H5 · File play has no subheadings, and four of its rules have no lesson diagram (medium)

- **What the chapter shows.** The File play chapter shows 2.F5, the trap finish, 2.F6 and 2.F4, in that order, with no headings.
- **What it lacks.** There is no lesson diagram for 2.F2, 2.F3, 2.F7 or the mate on the a- or h-file. The mate gets only the sentence "The same opposition check on file a or h is mate." These cases first appear in the file game and in Practice.
- **File tightening.** Tightening in file play (2.F1) is shown once, in "Choose your direction" (Rc2).

Fix: add headings in rule order with the chapter's names, and a diagram for each of 2.F2, 2.F3, 2.F7 and the edge mate.

[398–412](https://github.com/dlbbld/krk-and-kqk/blob/718be43c8d792c0e2cbd9585faee4da2f43de7b1/docs/methods/illustrated/krk-half-board-method-book.html#L398-L412)

### H6 · Cases shown only in Practice or nowhere (low)

- **Approach square with Black on files e to h.** Every King-moves diagram has Black on files a to d. The only e-to-h case is the box at 296, without explanation.
- **Check with mate trap, second pattern.** Our king on the f-file with Black on g or h; in file play, rank 6 with Black on 7 or 8. Shown only in Q3.5, Q3.7 and Q4.10.
- **Trap finish with the rook going to the edge** rather than one square inward. Shown only in A3.6, A3.7 and A4.10.
- **Evading with a guarded rook.** Shown only in the file-play answer A4.3.
- **Phase 0 with the kings on a file, when the waiting move would leave the board.** Shown nowhere. The rank version appears only in Q2.5.

Partial tightening is illustrated: Rc2 at 222 and Rf2 in A1.3.

Fix: one diagram per case, where the rule is taught.

[368–393](https://github.com/dlbbld/krk-and-kqk/blob/718be43c8d792c0e2cbd9585faee4da2f43de7b1/docs/methods/illustrated/krk-half-board-method-book.html#L368-L393), [652–699](https://github.com/dlbbld/krk-and-kqk/blob/718be43c8d792c0e2cbd9585faee4da2f43de7b1/docs/methods/illustrated/krk-half-board-method-book.html#L652-L699)

### H7 · Earlier-method material sits inside a current lesson (low)

The box "Why the check with mate trap saves time" sits under Rank play > Rook moves.
- **The Kb4 diagram.** The box shows the earlier method's Kb4 (White Kc4, Rh5, Black Ka6; the current method permits only Rh6+). It uses the normal move arrow and the caption title "Take the king approach square", the same title the games give permitted moves (484, 489). The box itself is labelled "the earlier way".
- **The game and the figure.** The box also holds the 47-move PGN and a historic figure. Together they push King moves far from the rook lessons.

Fix: title the caption "Earlier method: Kb4", and move the 47-move game to an appendix.

[311–359](https://github.com/dlbbld/krk-and-kqk/blob/718be43c8d792c0e2cbd9585faee4da2f43de7b1/docs/methods/illustrated/krk-half-board-method-book.html#L311-L359)

### H8 · An explanation that does not hold (low)

The sentence at 298 reads "With Black already on the last rank the check would only cost a move."
- **The check mates by force.** With the trap pattern and Black on rank 1 or 8, the check forces mate in three. Rank play example: White Kc6, Rh7, Black Kb8, White to move.

  | Move | White | Black |
  | --- | --- | --- |
  | 1 | Rh8+ | Ka7 |
  | 2 | Rg8 | Ka6 |
  | 3 | Ra8# | |

- **It is not slower.** There are 44 method positions of this kind. Compared with the method, the check is slower in 20, as fast in 20 and faster in 4. One of the faster cases is White Kc3, Rc2, Black Ka1, where the method can need 9 moves.

Fix: give the real reason the trap excludes the edge rank, or drop the sentence.

[298](https://github.com/dlbbld/krk-and-kqk/blob/718be43c8d792c0e2cbd9585faee4da2f43de7b1/docs/methods/illustrated/krk-half-board-method-book.html#L298)

### H9 · "Why keep the same direction?" does not mark the switch as outside the method (low)

- **What the box shows.** Switching to file play with 1.Rb3 halves the longest game here. The box then says the method keeps its direction "because it is easier to play that way".
- **What it leaves out.** 1.Rb3 is not a method move, so the guarantee does not cover that line, and the box does not say so.

Fix: add one sentence saying so.

[228–234](https://github.com/dlbbld/krk-and-kqk/blob/718be43c8d792c0e2cbd9585faee4da2f43de7b1/docs/methods/illustrated/krk-half-board-method-book.html#L228-L234)

### H10 · Wording in the playing instructions (low)

None of these points changes a move.
- **Step 4.** "On the last rank or file in your playing direction, this is checkmate." The appendix says "On the first or eighth rank".
- **Step 6.** "Take one step towards the square along a shared rank or file, diagonally otherwise."
  - This does not say that the diagonal step must bring the king closer in both rank and file. In 2,988 of the 8,720 positions with a diagonal approach step, a second diagonal step also reduces the king distance.
  - Rank play example: White Kb1, Rd5, Black Kb6, White to move, approach square c4. The method plays only Kc2, but Ka2 is also one king step closer.
  - The implementation of the chapter read "towards" as closer in both rank and file, which matches the program. The formal document says "reducing both coordinate differences".
- **Undefined terms.** "Half cage" (used only in headings and link texts), "inward", "tightening square" and "beside the fence" are not defined in the chapter.

Fix:
- Step 4: "If Black's king is on rank 1 or 8 (rank play) or on the a- or h-file (file play), the check is mate."
- Step 6: "diagonally, one square closer in both rank and file".
- Add one line for each undefined term.

[438–446](https://github.com/dlbbld/krk-and-kqk/blob/718be43c8d792c0e2cbd9585faee4da2f43de7b1/docs/methods/illustrated/krk-half-board-method-book.html#L438-L446)

### H11 · Smaller points (low)

- "To remember · Read Black's reply" (377) says "The next lesson shows them". The next section is an optional "How it works" page.
- The "How it works" boxes sit at different heading levels:
  - h5: "Why the opposition check wins a rank" and "Why the same check at the edge mates";
  - h4: "Why the check with mate trap saves time", "Why a knight's move?" and "The king approach square on the last two ranks";
  - same level as the section it explains: "Why keep the same direction?";
  - no heading at all: the two "Leave Black a move" boxes.
- In print, the links in the playing instructions have no page numbers.

## Quarter-board

### Q1 · The corner procedure has two names and sits in the wrong place (medium)

- **Names.** The procedure is called:
  - "rare corner start mate" in the lessons and the formal document;
  - "corner finish" in the playing instructions;
  - "The corner start" in a practice heading;
  - "corner manoeuvre" in an answer.
- **Placement.** Its h4, "Corner finish for phases 1 and 2", sits inside Phase 1, although Phase 2 uses it too.

Fix: use one name, and give the procedure a section of its own.

[279–305](https://github.com/dlbbld/krk-and-kqk/blob/718be43c8d792c0e2cbd9585faee4da2f43de7b1/docs/methods/illustrated/krk-quarter-board-method-book.html#L279-L305), [535](https://github.com/dlbbld/krk-and-kqk/blob/718be43c8d792c0e2cbd9585faee4da2f43de7b1/docs/methods/illustrated/krk-quarter-board-method-book.html#L535)

### Q2 · The corner mate is checked first, taught last and presented as optional (medium)

- **Order.** Rules 1.1 and 2.1 check for the corner mate first. The chapter "Before the first move" teaches it last, after Connect and Build, which already tell the reader to check for it.
- **"Can" instead of "must".** The lesson says "so White can begin the rare corner start mate" (154), but the rule is compulsory.
  - At White Kc1, Re2, Black Ka1, White to move, the only permitted move is Re3.
  - Connecting the rook instead, with Rb2, stalemates.
- **The answer to Q2.3.** Q2.3 asks which instruction takes priority. A2.3 does not name it, and says "The corner manoeuvre continues with 2.Re3", although the manoeuvre begins with 2.Re3.

Fix:
- Teach the corner mate first, or state its condition at the first mention.
- Say "must" instead of "can".
- Name rule 1.1 in A2.3.

[110](https://github.com/dlbbld/krk-and-kqk/blob/718be43c8d792c0e2cbd9585faee4da2f43de7b1/docs/methods/illustrated/krk-quarter-board-method-book.html#L110), [154](https://github.com/dlbbld/krk-and-kqk/blob/718be43c8d792c0e2cbd9585faee4da2f43de7b1/docs/methods/illustrated/krk-quarter-board-method-book.html#L154), [535](https://github.com/dlbbld/krk-and-kqk/blob/718be43c8d792c0e2cbd9585faee4da2f43de7b1/docs/methods/illustrated/krk-quarter-board-method-book.html#L535)

### Q3 · The cage test has no diagram (medium)

- **The definition.** "What does the starting position need?" defines a valid cage without a diagram: "Black's king must be inside, off both rook lines, and our king must be outside the whole rectangle. A two-by-two rectangle is too small to be a valid cage."
- **The commonest failure.** Our king standing inside the rectangle is why Rd6 and Rc6 fail (113), and why Rf4 and Rf3 fail (440). No caption names that reason.

Fix: add three diagrams there (a valid cage, our king inside, a 2×2 rectangle), and name the reason in the captions.

[103–113](https://github.com/dlbbld/krk-and-kqk/blob/718be43c8d792c0e2cbd9585faee4da2f43de7b1/docs/methods/illustrated/krk-quarter-board-method-book.html#L103-L113)

### Q4 · The wait is taught before the approach, and the approach lesson has no text (low)

- **Order.** "How can the king wait without leaving the rook?" (rule 3.4) comes before "When neither target is within reach" (rule 3.3). The rules check 3.3 first.
- **No text.** The approach section consists of a caption only. Its condition, each shrink target two king steps away, is stated only in A4.2, after the playing instructions.

Fix: swap the two sections, and state the condition in the lesson.

[187–210](https://github.com/dlbbld/krk-and-kqk/blob/718be43c8d792c0e2cbd9585faee4da2f43de7b1/docs/methods/illustrated/krk-quarter-board-method-book.html#L187-L210)

### Q5 · Terms before explanation (medium)

- **Lock squares and the target cage.** The chapter introduction (162) uses "lock squares" and "target cage" before "Find the two finishing squares". "Target cage" is defined only in the playing instructions (322). The same squares are called "finishing squares", "lock squares", "locks", "rook's lock" and "rook cage lock square".
- **Opposition.** First used at 154, defined in the next chapter (188).
- **The key.** It uses cage, shrink targets, lock squares and king steps before any of them is explained.

Fix:
- Rename the lesson "Find the lock squares", and define the target cage there.
- Move the forward pointers after it.
- Add "(this is called opposition)" at the first use.

[162](https://github.com/dlbbld/krk-and-kqk/blob/718be43c8d792c0e2cbd9585faee4da2f43de7b1/docs/methods/illustrated/krk-quarter-board-method-book.html#L162), [211–213](https://github.com/dlbbld/krk-and-kqk/blob/718be43c8d792c0e2cbd9585faee4da2f43de7b1/docs/methods/illustrated/krk-quarter-board-method-book.html#L211-L213)

### Q6 · Cases without a lesson diagram (medium)

- **3.2 with our king stepping onto the rook's file**, after which the rook moves along its rank. There is no lesson diagram. The case appears only after the playing instructions: in the reflected game, A4.2, A4.6, Q4.5 and the longest defence.
- **4.F4 branches 2 and 3** occur in 80 positions each. Neither appears in any diagram, game move or question.
- **4.R4 branch 3** has a single lesson diagram (245).

Fix: add one diagram for each.

[172–198](https://github.com/dlbbld/krk-and-kqk/blob/718be43c8d792c0e2cbd9585faee4da2f43de7b1/docs/methods/illustrated/krk-quarter-board-method-book.html#L172-L198), [240–246](https://github.com/dlbbld/krk-and-kqk/blob/718be43c8d792c0e2cbd9585faee4da2f43de7b1/docs/methods/illustrated/krk-quarter-board-method-book.html#L240-L246)

### Q7 · Two captions are wrong (low)

- **The captions.** "From f3 the rook checks along the first rank." (20.Rf1#) and "From c6 the rook checks along the a-file." (20.Ra6#).
- **The error.** The rook gives no check from f3 or c6. It checks from f1 and from a6, after the move.

Fix: for example, "The rook moves from f3 to f1 and checks along the first rank."

[408](https://github.com/dlbbld/krk-and-kqk/blob/718be43c8d792c0e2cbd9585faee4da2f43de7b1/docs/methods/illustrated/krk-quarter-board-method-book.html#L408), [480](https://github.com/dlbbld/krk-and-kqk/blob/718be43c8d792c0e2cbd9585faee4da2f43de7b1/docs/methods/illustrated/krk-quarter-board-method-book.html#L480)

### Q8 · Smaller points (low)

- **Step back in opposition.** The name (233, 327, 334) belongs to a move that always leaves opposition (40 of 40 positions), while phase 3 rule 4 says "move our king into opposition". Consider "Step back out of opposition".
- **Q5.2 (578): "If Black replies …Kd1, use the opening."** After 1.Kb3 (White Ka2, Rb2, Black Kc1), …Kd1 is Black's only move, and "the opening" means an opportunity here (S3).
- **116: "the rook can reach our king in one move".** This means a square next to our king.
- **121: "In the first diagram that move is blocked".** No building move exists there, so nothing is blocked.
- **"Opening condition".** The playing instructions' introduction says "read its opening condition" (274), while each phase says "Enter this phase if …".
- **Two similarly named waiting moves.** The corner procedure's "Prepare the rook waiting move" and "Rook waiting move" and phase 5's "Wait with the rook" are different manoeuvres. The text at 157 relies on the words "the ordinary rook wait" to tell them apart, before phase 5 is taught.
- **Counting the lock squares (322).** "From the cage corner, count two squares along one edge and one square in" gives the corner's diagonal neighbour if the corner counts as the first square. Only the next sentence, about the knight's move, settles it.
- **Game section titles.**
  - "Keep the same corner as you shrink the cage" (384, 456) covers moves 9 to 12 (3.3, 3.4, 3.2), and none of these is about the corner.
  - "Make the target cage" ends before the cage is made.
  - "Connect the rook and build the first cage" ends with a phase-3 move.

## Knight Follow

### K1 · Terms used before they are taught (medium)

Chapters 1 and 2 use these terms, and act on them, before they are defined:
- "target cage";
- "lock square": "Here g5 is also a lock square for h8, so the target cage is ready and the king walk begins.";
- "the finish": "If the target cage is already present, go to the finish.";
- "support mating square";
- "corner finish": "the next move is the corner finish 2.Qg5".

They are defined in chapter 3. Chapter 1 also says "return to step 1 of phase 1" before the phases appear.

Fix: move "Find the three finishing squares" ahead of chapter 2, or define each term at its first use. Use the chapter's rule names, for example "Lock Black's corner".

[121](https://github.com/dlbbld/krk-and-kqk/blob/718be43c8d792c0e2cbd9585faee4da2f43de7b1/docs/methods/illustrated/kqk-knight-follow-method-book.html#L121), [136–144](https://github.com/dlbbld/krk-and-kqk/blob/718be43c8d792c0e2cbd9585faee4da2f43de7b1/docs/methods/illustrated/kqk-knight-follow-method-book.html#L136-L144), [201–217](https://github.com/dlbbld/krk-and-kqk/blob/718be43c8d792c0e2cbd9585faee4da2f43de7b1/docs/methods/illustrated/kqk-knight-follow-method-book.html#L201-L217)

### K2 · The tip "If you miss a step" gives a false reason (medium)

The tip (281) says: "Knight Follow has no manoeuvre with a second move to remember, so you can work out what to play from the position on the board."
- **The phase matters.** Take White Kd4, Qc4, Black Ka1, White to move, reached by 1.Qc4 Ka1 from White Kd4, Qc8, Black Kb2.
  - In phase 3, the phase the game is in, only Qb4 is permitted.
  - Read from the start, the instructions permit Qb4, Qb5 or Qe2.
  - Over the graph, 416 positions with Black in a corner behave like this.
- **Rereading is still safe.** The phase-3 move is always among the reread moves, and every reread move is a method move from a fresh start. The longest remaining game grows by at most one White move.
- **The page contradicts the tip.** The "How it works" note below it says "The program keeps the board and the stage reached".

Fix: "Remember your phase. If you lose it, read the instructions again from the beginning; this still mates, at a cost of at most one move."

[281–282](https://github.com/dlbbld/krk-and-kqk/blob/718be43c8d792c0e2cbd9585faee4da2f43de7b1/docs/methods/illustrated/kqk-knight-follow-method-book.html#L281-L282)

### K3 · A caption and a practice question are wrong about d1 and g7 (medium)

- **The caption.** "From d1 the queen cannot reach a knight's move from g7." (White Ka1, Qd1, Black Kg7.)
- **Why it is wrong.** Qh5 reaches a knight's move from g7. The method excludes it only because it would switch the cage corner from h8 to a8. The method plays Qd6, Qf1 or Qf3 (2.2).
- **The practice question.** Q2.2 asks "Can White reach knight distance now?" about the same position and expects no.

Fix: "…cannot reach knight distance while keeping the h8 corner; Qh5 would switch the cage to a8."

[142](https://github.com/dlbbld/krk-and-kqk/blob/718be43c8d792c0e2cbd9585faee4da2f43de7b1/docs/methods/illustrated/kqk-knight-follow-method-book.html#L142), [343](https://github.com/dlbbld/krk-and-kqk/blob/718be43c8d792c0e2cbd9585faee4da2f43de7b1/docs/methods/illustrated/kqk-knight-follow-method-book.html#L343)

### K4 · "Knight distance first" leaves out the conditions (medium)

- **The box** (146): "Before the chase, bring the queen a knight's move from the black king. If she cannot get there in one move, step next to its rank or file and look again."
- **The counterexample.** White Ka1, Qb1, Black Kd4, White to move.
  - The box allows Qf5, which leaves our king inside the a1–f5 rectangle.
  - It also allows Qb5, which switches the corner to h1.
  - The method allows only Qb3 or Qc2.

Fix: add "keeping a valid cage towards the same corner".

[146](https://github.com/dlbbld/krk-and-kqk/blob/718be43c8d792c0e2cbd9585faee4da2f43de7b1/docs/methods/illustrated/kqk-knight-follow-method-book.html#L146)

### K5 · Two captions misstate the position (low)

- **"Give Black the move"** (186), White Kc2, Qb3, Black Kd4: "No other square at knight distance preserves the valid cage towards h8." c2 would, but our king stands on it. This is exactly the case the lesson describes just above (184).
- **A3.2** (363): "Qc3 keeps the h1 corner and restores the knight's-move shape." The queen on b2 is already a knight's move from d1, as 155 says.

Fix: "…except c2, where our king stands" and "keeps the knight's-move shape".

[186](https://github.com/dlbbld/krk-and-kqk/blob/718be43c8d792c0e2cbd9585faee4da2f43de7b1/docs/methods/illustrated/kqk-knight-follow-method-book.html#L186), [363](https://github.com/dlbbld/krk-and-kqk/blob/718be43c8d792c0e2cbd9585faee4da2f43de7b1/docs/methods/illustrated/kqk-knight-follow-method-book.html#L363)

### K6 · Practice Q4.2 and A4.2 (low)

The position is White Kf1, Qa2, Black Kc3, White to move. The method plays only Qe2 (3.3).
- **Q4.2** says "Two squares, d5 and e2, are at knight distance". a4 and b1 are also reachable.
- **A4.2** says "The inversion takes priority over the diagonal move to d5". This suggests Qd5 would otherwise be played. In fact Qd5 switches the corner to a1, so it is never a follow move here.

Fix: list all four squares, and say why each square other than e2 fails.

[371](https://github.com/dlbbld/krk-and-kqk/blob/718be43c8d792c0e2cbd9585faee4da2f43de7b1/docs/methods/illustrated/kqk-knight-follow-method-book.html#L371), [377](https://github.com/dlbbld/krk-and-kqk/blob/718be43c8d792c0e2cbd9585faee4da2f43de7b1/docs/methods/illustrated/kqk-knight-follow-method-book.html#L377)

### K7 · Chapter order and titles (medium)

- **Chapter 2 teaches the rules in reverse.** It teaches Follow (3.4), Invert (3.2, 3.3), Wait (3.5) and then Corner (3.1). This is the reverse of the checking order, which the chapter itself states at 152 and 189.
  - The corner rule, checked first, comes last and depends on chapter 3's table.
  - Earlier sections already tell the reader to "start again with the corner check" (163, 166, 184), while 104 uses a similar phrase for the corner-mate check made "once, at the start".
  - The follow rule's exit check (163) comes after an h4, a figure and a box.
- **Chapter 3's title.** "Reach the target cage" teaches phase 4. The target cage is reached in chapter 2.

Fix:
- Teach the corner rule first, or say why it comes last.
- Write "start again by checking whether Black's king is in a corner".
- Retitle chapter 3 after phase 4.

[149–200](https://github.com/dlbbld/krk-and-kqk/blob/718be43c8d792c0e2cbd9585faee4da2f43de7b1/docs/methods/illustrated/kqk-knight-follow-method-book.html#L149-L200)

### K8 · "Diagonal follow square" is not defined (low)

The term is used at 184, 296 and 358. Wherever rule 3.5 applies (1,840 positions), it means the square of the one-square diagonal follow move. One line can define it.

### K9 · Missing illustrations (low)

- **Rule 1.4** (queen already in a corner): practice Q1.4 only.
- **Inversion over four squares** (Black two squares from the edge): practice Q4.2 only. The lessons show two-square inversions.
- **Rule 1.2 giving mate** (8 graph edges): nowhere.
- **A king march with a file lock** (b4, b5, g4, g5): nowhere. Every king-march lesson uses d7, and the game uses d2. Example: White Ka4, Qb5, Black Ka8, White to move: Kb4 (4.3), Kc5 (4.4), Kc6 (4.2), Qb7# (4.1).

Fix: one diagram each.

### K10 · Smaller points (low)

- **A2.1** (348) says "…so there is no edge inversion here". Inversion is a phase-3 rule, and the position is in phase 2.
- **A3.1** (362) ends "Invert with 2.Qc4", before practice set 4 drills inversion.
- **The box "How it works · Why is the inversion necessary?"** (171–180) draws 1.Kc2 and 2.Qb3, which the method does not play, with the normal move arrow. The box does frame them as a hypothesis ("Suppose we leave out the inversion").
- **The verification box** says "The formal Knight Follow instructions settle choices such as when our king waits" (282), although the chapter settles that in step 5.
- **Variant terms:** "file finish", "one-line cage", "support square", "preparation" (Q1.3), "Knight Follow" as a name for phase 3, and "Follow" both with and without a capital.
- **Rank and file order.** The lesson says "Approach along a file or rank" (226), the playing instructions "Approach along a rank or file" (277).

## Automatic checks

These are mechanical: they list what the scripts found, and the findings above decide what matters.

| Check | Half-board | Quarter-board | Knight Follow |
| --- | --- | --- | --- |
| Links from the playing instructions to other chapters | 6 targets: both appendices, the rare corner start diagrams, the two build examples, the rank and file approach diagrams; each is an extra beside the full rule | none | none |
| Rules per phase against the formal document | 2, 4, 7: same order and count | 4, 3, 4, 4 + 4, 2 + 2 (manoeuvre moves listed separately): same order | 1, 4, 2, 5, 4: same order and count |
| Formal rule ids shown to the reader | none | none (diagrams carry `data-rule`, which is not displayed) | none |
| Every rule states its continuation or ends in mate | yes | yes | yes |
| Rule 1.3 fires with the piece off the edge | 0 of 19,032 graph edges | not applicable | 0 of 2,256 graph edges |
| HTML elements closed in order | yes | yes | yes |
| Cage diagrams without the amber fence the key promises | 49 of 85 | not applicable | not applicable |

## Checked and not taken in

- **Half-board F5 and F6.** The claims that partial tightening and file tightening are not illustrated are wrong: Rc2 at 222, and Rf2 in A1.3.
- **Heading forms** (half-board F14, quarter-board F20, Knight Follow F15 and F17). These are editorial preferences.
- **Quarter-board F4 ("Rc4 fails").** Rc4 is the valid build (124).
- **Which corner the cage belongs to** (quarter-board F16, Knight Follow F5). The definition admits only one corner. Adding "towards Black's king" would be a convenience, not a fix.
- **Quarter-board F18** (phase 3 rule 4 lacks "keeping the rook guarded"). Exactly one legal move fits the text in each of the 480 positions where the rule applies.
- **Knight Follow F19** (the condition of rule 1.3). The book's wording is equivalent on the whole graph: 0 of 2,256 edges have the queen off the edge. The formal document also guarantees that rule 1.2 supplies a move whenever the queen is off the edge.
- **Knight Follow F22** (the PGN file name contains "island-book"). File names keep their names, and the link text reads "open the PGN".
- **Knight Follow test game A.** It started from an illegal position, with Black in check from Qd1 and White to move.
- **This morning's blind test, half-board B-F2.** The claim that "1.Rh8+ Ka7 releases Black" is wrong, because the trap finish mates. H8 gives the actual problem with the sentence.
