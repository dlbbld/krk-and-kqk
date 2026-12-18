# Changelog

## 1.1.0 — Random winning play in five chess endgames — 2026-12-18

How long does mate take if White always keeps a forced win but chooses
uniformly among the moves that do so? Black chooses uniformly among the
longest defences against perfect play. Repetitions are allowed and move-count
draws are ignored.

The [study](decisions/random-measure.md) starts each endgame from a position
where perfect play takes the most moves to mate. It covers a queen,
a rook, bishop and knight, opposite-coloured bishops and two rooks. From
the same mate-in-seven position with two rooks, allowing rook captures
increases the mean from about 6,108 to 27.7 billion White moves.

- Exact rational bounds certify the first 18 decimal places of all six
  means. An independent implementation confirms them.
- The [checkmate counts](decisions/random-measure.md#reachable-checkmate-positions)
  distinguish individual final boards from classes under rotation and reflection.
- The [reproduction instructions](decisions/random-measure.md#reproduce-the-results)
  cover both the means and the checkmate counts.

The three playing methods, their proofs, the paper and the illustrated
method books remain unchanged from [1.0.0](https://github.com/dlbbld/krk-and-kqk/releases/tag/1.0.0).

## 1.0.0 — Human-readable mating procedures for KRK and KQK — 2026-12-08

This version brings together three step-by-step procedures for king and rook
or king and queen against a lone king. The paper gives their full playing
instructions, complete games, and computational verification of the mating
guarantees under the stated starting conditions.

- The three illustrated method books are available as standalone HTML and A4
  print editions.
- The paper includes the written instructions, examples, and the results of
  exhaustive graph checks and formal Lean proofs.
- Gemini and Grok independently derived all three methods from the written
  instructions. Their allowed moves and continuations agreed with the
  reference program throughout reachable play.

### Changes since 0.8.0

- Lean witnesses, 2026-12-08: Daniel decided that the Lean witnesses replay the
  games printed as a longest defence. The KRK half-board witness now replays
  the game from Ka1, Rc6 against Kb3 that ends with 37.Rg8#, and the KQK
  Knight Follow witness the game from Ka1, Qh3 against Kc2 that ends with
  31.Qb7#. These are the games in the method texts, their example PGNs and
  the method books. The KRK quarter-board witness already replayed its
  printed game. Only the starting positions, the move lists and the comments
  naming them changed. The kernel accepts both witnesses without a native
  computation axiom and rejects each when its last move is changed. The
  [proof guide](proof/README.md) names the three games and records the
  rejection checks.
- Unadopted experiments removed from the controller, 2026-12-07: Daniel
  decided to remove the six quarter-board experiments (final-rank pattern,
  last-rank chase, half-board finish, fixed rank or file play,
  forced-opposition mate, edge-opposition finish) and the half-board
  one-strip experiment with its `krk_one_strip_experiment` executable and
  `tools/measure_one_strip.py`. The six quarter-board files had been compiled
  in but lay outside the runtime source identity. Every compiled Rust source
  file is now part of it. `SOURCE_FILES` has 15 entries and the runtime source
  identity is `dfb8de021c2f3b69`. The method files `src/krk/half.rs`,
  `src/krk/quarter.rs` and `src/kqk/knight_follow.rs` are unchanged. The
  removed files are byte-identical at tag `0.8.0`; their decision records stay.
- Claims in the Notes, 2026-12-05: Daniel decided that the facts stated in
  the Notes of the method documents are checked. One check reads the 13 Notes
  of KRK half-board, KRK quarter-board and KQK Knight Follow, refuses a Note
  it does not know, and tests each claim on the complete graphs or on every
  placement it speaks of. All hold; 27 of 27 live checks pass. The
  [record](decisions/note-claims-2026-12-05.md) lists the claims and cases.
  The [Codex audit](decisions/codex-verification-checker-audit-2026-12-06.md)
  found a wording-matching gap, which Claude fixed in `1c5fc313`.
- The same general checks for all three methods, 2026-12-05: the
  rule-priority check now covers additional factual conditions of both rook
  methods, a Lean kernel replay covers the 36-move quarter-board game, one mating-rules check
  covers KRK half-board, KRK quarter-board and KQK Knight Follow, and the
  quarter-board book has tests as the other two books have. 24 of 24 live
  checks, 180 Python tests and the Lean build pass. The
  [record](decisions/checks-for-all-three-methods-2026-12-05.md) has the
  results. See the [Codex audit](decisions/codex-verification-checker-audit-2026-12-06.md)
  for the recheck and the priority check's scope. On 6 December the priority check was
  tightened to reject a wrongly directed rare corner mate, an earlier
  condition it cannot evaluate and an unknown rule label; the results on the
  verified graphs are unchanged.
- KRK half-board instruction-model pairing, 2026-12-05: Daniel decided that a
  general check which one method has, the other methods have too. KRK
  half-board now has a model written from its instruction document and a
  pairing check, as KRK quarter-board and KQK Knight Follow have. On runtime
  source identity `443117dacc17f82e` it compares 313,984 paired states
  without a difference, and all 21 live checks pass. The
  [record](decisions/krk-half-instruction-model-pairing-2026-12-05.md) has
  the result and the five rejection controls. The paper's coverage table
  reads "yes" in that row for all three methods. The
  [Codex audit](decisions/codex-verification-checker-audit-2026-12-06.md)
  found a duplicate-start gap, which Claude fixed in `1c5fc313`.
- Method books, 2026-12-05: Daniel decided that the worked answers are shown
  the same way in all three books. The 20 rule and step labels above the
  quarter-board answers now link to the playing instructions, as in the
  other two books. The four half-board answers with a line of several moves
  number White's moves, as the quarter-board answer does. Both book
  checkers require the new form, and the
  [book requirements](decisions/development/method-books/method-book-requirements.md#boards-games-and-exercises)
  state it. No move, position or wording of an answer changed.
- Method books, 2026-12-05: Daniel keeps the hints under the half-board
  practice questions. The
  [book requirements](decisions/development/method-books/method-book-requirements.md#boards-games-and-exercises)
  now allow a short hint beside the facts a question states.
- Whole-method verification, 2026-12-05: on a clean checkout of `d1ed7c9a`,
  runtime source identity `443117dacc17f82e`, all Rust and Python tests, the
  evidence harness, the audits, all 20 live checks and the Lean proofs pass.
  The three methods mate from every start within 37, 36 and 31 White moves,
  as the paper's result table says. The Lean rules agree with the program
  graphs in every compared pair. The instruction excerpts and the program
  graphs are those of the December reviews
  ([record](decisions/whole-method-verification-2026-12-05.md)).
- Licences, 2026-12-05: the software is licensed under GPL-3.0-only and the
  written material under CC BY 4.0. The new `LICENSE` states the split and
  names the chess-piece artwork by Colin M. L. Burnett, which keeps its own
  licences; `LICENSES/GPL-3.0-only.txt` holds the GPL text. The package
  declares the licence. No source file changed, so the runtime source
  identity is the same
  ([decision](decisions/development/project-decisions.md#licences-2026-12-05)).
  Each method book states CC BY 4.0 above its artwork credit, so the PDF made
  from the HTML carries it too, and the paper states both licences under
  “Availability and reproducibility”.
- KRK half-board explanations, 2026-12-05: Daniel had Grok's three points
  fixed. The preparation example ends with 2.Rh8 Kd2 and says that 3.Rh3 is
  then the 1.1 move. The tied 1.1 example is printed once, under one
  heading; both example games stay, and the example generator lets two
  games share a heading. A note under the plan of play names the rare corner
  start. The playing instructions are unchanged: the instruction excerpt has
  the same SHA-256 as in both independent reviews
  ([record](decisions/grok-krk-half-shared-2026-12-02.md#proposals-and-daniels-decision)).
- Paper files, 2026-12-04: the paper's source is `paper/paper.tex` (until
  now `main.tex`) and its compiled PDF is committed beside it as
  `paper/paper.pdf`. The copy `output/pdf/paper-draft.pdf` is removed, and
  the front page links to the new place. The text of the paper is unchanged.
  The front page calls it the paper, and the release procedure gains the
  step to compile the PDF from its source last.
- Method books, 2026-12-04: the playing instructions of each book hold the
  playing instructions alone. **Tip · If you spot a mate** stands once, in
  the illustrated **How this is organized** section, followed there by
  **Tip · If you miss a step** and **How it works · How do we know the method
  gives mate?**, which no longer close the playing instructions. All three
  books; no playing instruction changed
  ([decision](decisions/development/project-decisions.md#tips-and-the-verification-box-in-the-method-books-2026-12-04)).
- Dated checker removed, 2026-12-04: `tools/checks/article_wording_check.py`
  belonged to the wording refinements of 16 November. It last passed at
  commit `df98729e`; three wording changes adopted from 28 to 30 November
  replaced phrases it looked for. Its comparison of the quarter-board move
  sets still passed. No test and no live check ran it
  ([record](decisions/article-presentation-cage-lock-2026-11-16.md)).
- Superseded review rounds, 2026-12-04: Daniel had the review reports and
  transcripts older than each method's preceding independent review round
  removed: 20 records and 5,260 evidence files, about 447 MB. The current
  and the preceding round of every method stay, with the inputs of the
  shared-checker pilot. The paper's section on the independent reviews now
  cites the six reviews of 1 and 2 December, whose instruction text is the
  text of Appendix A. No method, controller or measurement changed
  ([record](decisions/superseded-review-rounds-removed-2026-12-04.md)).
- Method books, 2026-12-04: Daniel restated the goal of the method books.
  They are written so that anyone who wants to learn these mating methods
  can try to do so, at every chess level and mainly for beginners. This
  replaces the goal recorded on 2026-11-19, and two book notes follow
  ([decision](decisions/development/project-decisions.md#the-goal-of-the-method-books-2026-12-04)).
  One sentence of the author's own experience is removed from the closing
  chapter of the Knight Follow book. The announcement of a proposed method
  correction is written with one exclamation mark. No playing instruction
  changed.
- KRK quarter-board explanations, 2026-12-04: Daniel had the sentence
  “Either piece may move” removed from the explanations of phases three and
  four. Grok's review had pointed out that on a single turn only one piece
  has a permitted move. The playing instructions are unchanged: the
  instruction excerpt has the same SHA-256 as in both independent reviews
  ([record](decisions/grok-krk-quarter-shared-2026-12-02.md#proposals-and-daniels-decision)).
- Evidence scripts, 2026-12-04: two storing scripts of the Claude cloud
  review of 26 October checked that a private account e-mail address did not
  occur in the stored files, and so contained the address themselves. A
  placeholder replaces it in both
  (`freeze-cloud-measurement.py` and `freeze-cloud-comparison.py` under
  `decisions/evidence/claude-review-2026-10-26/kqk-knight-approach/`). The
  scripts as they ran are in commits `01393e1c` and `b1b9397a`. No record
  stores a hash of either script, and no stored result changed. The folder
  went with the superseded review rounds later the same day.
- Review exchange, 2026-12-04: removed 42 files of the review exchange whose
  findings are fixed or carried by a permanent record under `decisions/`.
  The exchange keeps the quarter-board method book review of 4 December with
  its reply and two checkers, and the working document of open review
  findings. `TASKS.md` states the two points that were still open in the
  removed files. No method, controller or measurement changed.
- Independent AI review, 2026-12-02: Daniel removed the separate high-level
  review procedure with its request and its packet command. There is one
  review again, called the independent AI review; the optional fourth stage
  checks the explanations and the companion. Dated records of earlier
  high-level reviews keep their names. The scripts that run a reviewer on
  the iMac are now in `tools/review_coordinator/`, with one settings file per
  review. `tools/prepare_high_level_review.py` is now
  `tools/review_written_material.py`, and `tools/high_level_review_compare.py`
  is now `tools/review_board_compare.py` with a new description and the same
  code. The release procedure gains a step to rebuild the companion PDFs.
  No playing instruction and no method program changed
  ([decision](decisions/development/project-decisions.md#one-name-for-the-review-and-no-high-level-procedure-2026-12-02)).
- Fixed the remaining shared-checker findings and added the printed first
  step to quarter-board manoeuvre labels 3.2, 5.R2 and 5.F2. The new
  runtime source identity is `443117dacc17f82e`. All three methods retain
  their moves, rule numbers and per-start lengths. The 50 illustrated games
  now cite and replay against the new source. [Verification](decisions/shared-checker-repairs-2026-12-01.md)
- Independent AI review, 2026-12-01: Daniel adopted a new division of work.
  The reviewer derives its reading and one selector from the instructions
  alone, in a method-neutral form. The coordinator measures the frozen
  selector with `tools/review_checker.py` and compares it with the author's
  graph on every paired state with `tools/review_paired_compare.py`. The
  reviewer assesses its own blind result before any author material, still
  reads the author's controller against its reading, and writes no measuring
  or comparing program. The check of the explanations and the companion is
  an optional fourth stage of the same review and no gate requirement; the
  separate high-level review is no longer run as a routine second review.
  Claude Code and Codex audit each other's review programs. No playing
  instruction and no method program changed
  ([adoption record](decisions/shared-review-checker-2026-12-01.md)).
- Review programs, 2026-12-01: Codex's
  [audit](decisions/shared-review-checker-audit-2026-12-01.md) found seven
  defects before any live run, and both programs were corrected. The checker
  now fails every start from which a board can occur a third time, always
  ends, keeps the findings after every reply and writes every finding to a
  file. The comparison certifies equivalence only with complete coverage,
  checks both stated endings and the step numbers, and pairs several
  continuations of one move by the play that follows. All five frozen
  reviewer programs give the same figures as before
  ([corrections](decisions/shared-review-checker-2026-12-01.md#audit-and-corrections)).
- Comment correction, 2026-12-01: two comments beside `trap_moves` in
  `src/krk/half.rs` named the phase-zero rules the wrong way round; rule 0.1
  applies when the kings share a file and rule 0.2 when they share a rank.
  Found by Gemini's instruction-first review of KRK half-board. No program
  behaviour changed: the three exported graphs are identical apart from the
  source header
  ([verification note](decisions/krk-half-comment-correction-2026-12-01.md)).
  The runtime source identity is `aea0023ce999e372`, and the 50 illustrated
  games are pinned to the corrected source.
- Follow-up to the review of the repository cleanup, 2026-12-01: `krk_daniel`
  and `kqk_daniel` refuse an unknown option before or after the command. Until
  then a retired selector after the command was ignored, so
  `kqk_daniel audit --knight-push` reported the Knight Follow result. The
  queen validator no longer offers the rook selectors. The stage-three driver
  reads exactly the four current graphs and records success only after
  reading them. The graph fingerprint names the methods it compared, and the
  review packet export says three tests. Table 3 of the paper cites commit
  `2db6041f` for the Knight Follow row; its figures were already those of
  that program. The runtime source identity is `d3244f69d707d36c`; the exported graphs
  are unchanged apart from the header, and the 50 illustrated games are
  pinned to the new source.
- Repository scope, 2026-11-30: KQK half-board, KQK quarter-board and KQK
  Knight Push are removed, so that the repository covers the three methods of
  the paper. They had been frozen since 2026-11-15 and carried no publication
  claim. Removed with them: their instructions, controllers and command-line
  modes, tests, checkers, example games, companions, research records and
  evidence, the freeze record `FROZEN.md`, and the glossary terms only they
  used. [Release 0.8.0](https://github.com/dlbbld/krk-and-kqk/tree/0.8.0)
  holds their last complete version; none of the removed files changed after
  it. Earlier entries of this changelog, the project decision log and records
  that cover several methods keep their history and name the removed files
  without a link. The programs of KRK half-board, KRK quarter-board and KQK
  Knight Follow play as before: their exported graphs are identical apart from
  the identity header. The source list is shorter, so the runtime source
  identity is `1d9629b48765fa64`; the 50 illustrated games are pinned to the
  new source and the three companions are rebuilt. `kqk_daniel` keeps
  `--knight-follow` as its only method.
- Programs and companions, 2026-11-30: the KRK quarter-board and Knight
  Follow programs follow the playing instructions as fixed that day; the
  runtime source identity is `893b5879864c4c90`. Quarter-board: rules 1.1 and
  2.1 are labelled “Rare corner start”, 3.3 is the approach and 3.4 the king
  waiting move, read from the opposition; the exported graph differs only in
  these labels, and the rule listing prints 3.3 before 3.4. Knight Follow: phase one has 1.2 Reach the edge, 1.3 Go to a
  corner and 1.4 Go to another corner, phase four has 4.1 Mate and the king's
  walk 4.2 to 4.4, and 3.5 is named “Keep the queen in place”. All 144,508
  starts mate; the longest line stays 31 White moves, the mean is
  14.381792012 (14.382788496 before) and there are 195,148 reachable states
  (195,172 before). The Knight Follow graph equals the Lean method by play in
  288,336 compared pairs. The half-board program is unchanged; the two moves
  of the trap mate keep the labels 2.R5(1), 2.R5(2) and 2.F5(1), 2.F5(2).
  The 46 companion games of the three methods are pinned to the new source,
  and the three companions are rebuilt. The Knight Follow companion has a new
  12-move main game from the same start, a short game for 1.4, and entry
  cases for 4.3 and the inversion from an edge file; the note that its games
  followed earlier instructions is gone. The checkers that hold their own
  reading of the rules follow the fixed text.
- KRK quarter-board: phase two and rule 2.2 now say “build a valid quarter cage”.
  The phase entry reads “there is no valid quarter cage”. The permitted moves
  and the entry positions are unchanged.

- KRK quarter-board, 2026-11-28: rule 1.2 has the heading “Connect with a
  valid quarter cage” in place of “Build the quarter cage”. A valid quarter
  cage already exists before 72,824 of the rule's 93,144 moves. The rule
  text and the moves are unchanged. The heading is the program's label, so
  the runtime source identity changes to `188249e2f85ea5e6`. The 25 example
  games of the two previous identities are pinned to the new source and the
  quarter-board companion is rebuilt. The pinned-games check, which had
  stopped at the half-board source since rule 1.2 “Reach the edge”, accepts
  that file again.
- KRK quarter-board, 2026-11-28: rule 2.3 reads “Move the rook to a square
  diagonally next to our king” in place of the two sentences that
  distinguished the rook on our king's rank from the rook on our king's
  file. The permitted moves are the same in all 1,312 positions where the
  rule is played. A note says that 2.3 is played at most once. The program
  and the runtime source identity are unchanged. An experiment of the same
  day, a phase one without rule 1.2 and 2.3 as a two-move manoeuvre, was
  measured and not adopted.
- Method books, 2026-11-27 and 2026-11-28: each of the three method books
  ends with an optional chapter “Why the method works” after “The longest
  defence”: a short chess overview in the two rook books and the cage-total
  argument in the Knight Follow book. Every chess statement in the chapters
  was then compared with the program's graph. The Knight Follow argument
  holds in every step; one caption said our king can take a reply away from
  Black, which it never does. Eleven passages in the three chapters were
  corrected, and the credits line moved to the end of each book. The
  [check](decisions/method-books-why-the-method-works-check-2026-11-28.md)
  lists the counts and the corrections, and
  `tools/checks/why_the_method_works_counts.py` reproduces the counts. No
  playing rule changed; the book checkers report no difference from the
  program's graph.
- KRK quarter-board method book, 2026-11-27: four editorial corrections
  from the review of 2026-11-22. Two captions of “Wait beside the rook”
  name the attacked target one king step away, e3 in the complete game and
  c5 in the reflected game, instead of d2 and b4. “Step back in opposition”
  says the king steps one square sideways onto the rook's line. The first
  step of “Build the target cage” is headed “Shrink the cage”. The share of
  starts that first connect the rook reads roughly 89%. No playing rule
  changed; the book checker reports no difference from the program's graph.
- Repository organisation, 2026-11-26: the README leads with the three
  article methods, and a [research record index](decisions/README.md)
  separates the evidence used in the paper from the development history.
  The dated decision log moved from `PROJECT_DNA.md`, now a short summary, to
  [decisions/development/project-decisions.md](decisions/development/project-decisions.md).
  Processed correspondence in the review exchange, the records of the
  retired protocol harness under `tests/` and three unused tools
  (`atomic_publish.py`, `check_brief_claims.py` and
  `build_playing_instructions_pdf.py`) were removed. The rest of the
  exchange was then extracted and the folder emptied: open findings are in
  [TASKS.md](TASKS.md), the measurements that were not adopted in an
  [experiments record](decisions/experiments-not-adopted-2026-11-23-to-25.md)
  with their patches and scripts, the Grok high-level runs in a
  record of their own (`grok-high-level-reviews-2026-11-15-to-17.md`, removed on 2026-12-04),
  and the three checkers that compare the method books with the program's
  graph in `tools/checks/`. The Knight Follow book checker was brought up to
  the current edition. No method, controller or measurement changed.
- Independent review, 2026-11-26: Grok 4.7 reviewed KQK Knight Follow
  instruction-first on the text changed between 2026-11-23 and 2026-11-26,
  from the request and the instructions alone. Its own program mates from
  all 144,508 legal starts, with a longest line of 31 White moves and a mean
  of 14.382788496, and matches the author's program on every reached state.
  No instruction gap and no continuation mismatch. Its findings are wording
  points that are not reached in play; nothing was changed. This is one of
  the two independent reviews; the second on this text is open. See the
  [record](decisions/grok-kqk-knight-follow-review-2026-11-26.md).
- KQK Knight Follow, 2026-11-26: the definitions now include **Square
  attacked by Black's king**: a square next to Black's king, including
  diagonally. Rules 1.1, 1.2, 1.3 and 2.2 used the words without a
  definition, as Grok's high-level review of 2026-11-25 noted. Rule 4.1 no
  longer says "staying outside the valid quarter cage" in its first
  sentence: the clause was redundant, since the step along the support
  mating square's rank or file never enters the cage and the straight step
  states the condition itself. Both decided by Daniel. No permitted move
  changes; the instruction excerpt and the paper's appendix C do. The
  document model and the Lean rules follow the shorter 4.1. See the
  [adoption record](decisions/kqk-knight-follow-wording-after-grok-2026-11-26.md).
- KQK Knight Follow companion, 2026-11-26, after the same review, requested
  by Daniel. The second overview caption describes the position shown, after
  the king's waiting move and Black's reply. The legend says that the
  diagram of a mating move has no rings, also when it shows the position
  before the move. Game 1, move 7 says that an inversion may change the
  corner and a 3.4 move keeps it; the longest defence says that it plays one
  of the choices where two keep the length. Five short entry cases are
  added, four with new games: a building move to a square next to both
  kings, both cage outcomes after 1. Qh3+ under rule 1.2, the corner finish
  3.1 where knight distance would stalemate, and a following move that
  enlarges the cage.
  The guides check replays 62 illustrated games with 546 White choices.

## 0.8.0 — Knight-follow and lean proofs — 2026-11-25

This is a development release. It collects the revised KQK Knight Follow
method, the Lean proofs for the three article methods, the reviews and
teaching material written since 0.7.0, and the current paper draft. It is
not cleared for scientific publication and creates no archival deposit.

- KQK Knight Follow now begins with a corner mate as phase zero and brings
  the queen to knight distance in phase two; it uses one support mating
  square per corner and one rule, 3.4 Follow, for following. All 144,508
  legal starts mate; the longest game is 31 White moves, one fewer than in
  0.7.0. The entries below give each change and its adoption record.
- Lean 4 proofs, in [proof/](proof/README.md), for KRK half-board, KRK
  quarter-board and KQK Knight Follow. For each method and every legal
  White-to-move start, every game played by the written rules ends in
  checkmate within 37, 36 and 31 White moves respectively, and no game
  reaches the same position three times. Games replayed by Lean's kernel
  show that 37 and 31 are reached; for quarter-board, that 36 is reached is
  a result of the program's graph. The theorems over all starts trust Lean's
  compiler in addition to its kernel. The Lean rules were written from the
  instructions and agree with the program's exported graph on every
  reachable state: the same moves, replies, continuations and move counts.
  The paper reports the half-board proof; its coverage of the other two is
  an open task.
- Both KRK methods state that the starting position has no castling rights.
- The one-time instruction printout is retired; the paper's appendices carry
  the instructions.
- The generated-example inventory of KRK half-board no longer counts the two
  method-book games, which `tests/test_krk_half_method_book.py` checks
  against the book. The complete Python suite passes again.
- Fresh candidate verification is recorded in
  [the release record](decisions/release-0.8.0-verification.md).

### Changes since 0.7.0

- KQK Knight Follow, 2026-11-25: phase zero is back as the **corner mate**
  (0.1): with Black's king in a corner, the queen moves to the square
  diagonally next to it when our king guards that square. A block with the
  queen diagonally next to its corner is no longer a valid quarter cage, so
  no building move mates and 1.1 is **Build a valid quarter cage**. Phase
  two, **establish knight distance**, replaces the one largest shrink: 2.1
  **Move to knight distance** and 2.2 **Move to an adjacent rank or file**.
  The player no longer compares cage sizes. Phase three is named "follow at
  knight distance until the target cage is reached"; its rules are
  unchanged. All 144,508 legal starts mate, with the same maximum of 31
  White moves; the mean of each start's longest game changes from
  14.047665181 to 14.382788496. Instructions, glossary, controller, tests,
  checkers, example games, companion, method book and paper follow. See the
  [adoption record](decisions/kqk-knight-follow-establish-knight-distance-2026-11-25.md).
- Article presentation after 0.7.0, 2026-11-16: the three article methods
  open with the starting domain, the zero halfmove clock and the mating
  guarantee, and are ordered introduction, plan, definitions, how to follow
  the instructions, playing instructions. KRK half-board cages include the
  rook's line, so every depth is one higher and 2.R5/2.F5 require depth
  greater than two; phase zero lists the file case as 0.1 and the rank case
  as 0.2. KRK quarter-board 3.3 is **King waiting move**, 3.4 names its two
  king moves and 4.R4/4.F4 give three cases; the finishing squares are the
  **rook cage lock square** and **king cage lock square**. KQK Knight Follow
  says **queen cage lock square** and **target cage**. No permitted move
  changed. See the
  [adoption record](decisions/article-presentation-cage-lock-2026-11-16.md),
  which also holds the review results and the corrected leftovers.
- Manoeuvre step names, 2026-11-17: in KRK quarter-board and KRK half-board
  each manoeuvre step begins with a bold name, and "How to follow the
  instructions" says so. The corner manoeuvre's steps are **Prepare rook
  waiting move**, **Rook waiting move** and **Rank mate** or **File mate**;
  the program prints them as 1.1(1)-1.1(3), 2.1(1)-2.1(3), 0.1(1)-0.1(3) and
  0.2(1)-0.2(3), and no longer prints "Quick mating task". The other steps
  are **Rook waiting move** and **File mate** or **Rank mate** in half-board
  2.R5 and 2.F5, **King to shrink target** and **Shrink with rook** in
  quarter-board 3.2, and **Rook waiting move** and **Rank mate** or **File
  mate** in quarter-board 5.R2 and 5.F2. These names follow the
  [alignment record](decisions/manoeuvre-step-name-alignment-2026-11-17.md),
  which replaced the first names of the same day. KRK quarter-board
  4.R4/4.F4 name our king and say one square. The quarter-board companion
  names tied moves in three captions, shades the invalid quarter cage and adds
  the single mating move and the longest defence. The comparison program of
  the high-level review no longer counts a move twice. No permitted move
  changed. See the
  [adoption record](decisions/manoeuvre-step-names-2026-11-17.md).
- KRK half-board after Gemini's high-level review, 2026-11-17, approved by
  Daniel: 2.R2 and 2.F2 say "Black's king attacks that square"; the
  explanations say "playing direction" instead of "axis"; the companion
  explains the step numbers in parentheses, the corner game's third caption
  names the selection of file play, and a short entry case shows an interior
  opposition check (White king c5, rook a6, Black king c7). No permitted
  move changed. See the
  review record (`gemini-high-level-krk-half-2026-11-16.md`, removed on 2026-12-04).
- KRK quarter-board, 2026-11-17, approved by Daniel: "How to follow the
  instructions" no longer explains **3.2(2)** and **1.1(2)**. No instruction
  refers to a single manoeuvre step; the companion and the rule-numbering
  guide explain the notation where it is used. KRK half-board never had the
  sentence. No permitted move changed.
- High-level review packets, 2026-11-17: by Daniel's allowance the
  longest-defence section of a companion and its game stay in the packet, so
  the reviewer of KRK quarter-board or KQK Knight Follow sees the maximum.
  The number of starts and the mean stay hidden; the request tells the
  reviewer to check the stated maximum itself. Extended by Daniel on
  2026-11-18 to KRK half-board, whose companion shows its longest defence
  since that day.
- KQK Knight Follow companion, 2026-11-17, approved by Daniel after Grok's
  high-level review: four captions are corrected (the reason why game 1
  starts without a quarter cage, two cage sizes now given as "after this
  move", and the scope no longer mentions rank play or file play); the
  waiting move of game 2 names its five squares; game 1, move 5 names
  Black's other reply and White's answer; the introduction explains the
  colour of the mated king's square. Three short entry cases are added: a
  valid quarter cage after Black's reply to 1.2, two moves that make the
  smallest quarter cage in 2.1, and a 3.4 move after which phase three
  continues. The longest defence of 32 White moves is shown with the rule of
  each White move. The playing instructions are unchanged.
- KRK half-board companion, 2026-11-17, approved by Daniel after Grok's
  second high-level review: the diagram legend says that a mating diagram
  has no half cage and that any pale squares there are the rook's rank or
  file; the green ring is described as the king approach square; and the
  second overview caption gives the rank cage's depth, two, instead of "one
  rank behind the rook". The paper draft's caption of the same picture
  (Figure 1) is corrected likewise. Pictures, games and instructions are
  unchanged.
- Independent review, 2026-11-18: Grok 4.7 reviewed KRK quarter-board
  instruction-first at commit `f3520fc`, as one of the two independent
  reviews of the publication gate. Its own program mates from all 175,168
  starts (maximum 36, mean 24.908864633) and equals the author's program on
  every paired state. Three wording points, none reached in play, stay as
  they are by Daniel's decision of 2026-11-18. No instruction changed;
  publication status is unchanged. See the
  [record](decisions/grok-krk-quarter-review-2026-11-18.md).
- Independent review, 2026-11-18: Grok 4.7 reviewed KQK Knight Follow
  instruction-first at commit `063a1e8`, as an independent review of the
  publication gate. Its own program mates from all 144,508 starts (maximum
  32, mean 14.725080964) and equals the author's program on every paired
  state. Four wording points, none reached in play, are open for Daniel's
  decision. The Exit state definition changed in `c9922e39` while the review
  ran; Grok reviewed the earlier wording. No instruction changed by the
  review; publication status is unchanged. See the
  record (`grok-kqk-knight-follow-review-2026-11-18.md`, removed on 2026-12-04).
- Independent review, 2026-11-18: Grok 4.7 reviewed KRK half-board
  instruction-first at commit `737b6eb`, as an independent review of the
  publication gate, with the current Exit state wording. Its own program
  mates from all 175,168 starts (maximum 37, mean 18.143610705) and equals
  the author's program on every paired state. Six wording points, none
  reached in play, and two wrong comments in `src/krk/half.rs` are open for
  Daniel's decision. No instruction changed by the review; publication
  status is unchanged. See the
  [record](decisions/grok-krk-half-review-2026-11-18.md).
- KQK Knight Follow support mating square, 2026-11-23, adopted by Daniel:
  our king goes to one square per corner, two diagonal steps from it (c6
  for corner a8, f6 for h8, c3 for a1, f3 for h1), for both queen cage lock
  squares. Rule 4.1's stepping instruction is unchanged. All 144,508 starts
  mate; the longest game falls from 32 to 31 White moves and the mean from
  14.725080964 to 14.047665181. Instructions, glossary, controller, example
  games, companion, method book and paper appendix follow. KQK quarter-board
  and Knight Push keep the earlier squares. Gemini's and Grok's reviews of
  Knight Follow cover the earlier table; the review of the changed
  instructions is still to come. The definition now names the square
  directly, "the square two diagonal steps from the quarter cage corner",
  instead of a table row; the table is unchanged. Four definitions that
  no rule uses any more (the one-line quarter cage terms) are removed from
  the Knight Follow instructions. See the
  [adoption record](decisions/kqk-knight-follow-support-square-2026-11-23.md).
- Paper draft, revision pass of 2026-11-24: all three result rows are stated
  at source commit `9e03d17`; a table gives the verification coverage per
  method; the review section says what the six reviews cover after Knight
  Follow's change of 2026-11-23; the comparison with optimal play cites the
  UCI King-Rook vs. King dataset and is reproduced by the new
  `paper/tools/optimal_maxima.py` (KRK 16, KQK 10 White moves); the
  limitations say that no pen-and-paper argument is given and that the
  distance to fifty moves is not a tolerance for mistakes. The draft is
  still not a submission candidate.
- KQK Knight Follow, one rule for following, 2026-11-24, decided by Daniel:
  3.4 Restore knight distance and 3.5 Follow are merged into **3.4 Follow**,
  "If you can move the queen to a square at knight distance, keeping a valid
  quarter cage with the same quarter cage corner, play it (also if the queen
  is already at knight distance)". The king waiting move is 3.5. The merged
  rule carries no (*) marker. No permitted move changes: the graph is the
  same apart from rule names, with all 144,508 starts mating, a longest game
  of 31 White moves and a mean of 14.047665181. Instructions, controller
  labels, tests, checks, example games, companion, paper and the method
  book's links follow. The review of the changed instructions is still to
  come. See the
  [adoption record](decisions/kqk-knight-follow-follow-merge-2026-11-24.md).

## 0.7.0 — Three article methods, refined instructions — 2026-11-16

This is a development release; practical usability has not been tested.
It collects the refined KRK half-board, KRK quarter-board and KQK Knight
Follow instructions, the current paper draft and the instruction-only printing
copy. Further method changes and renewed independent AI reviews are expected.
It is not cleared for scientific publication and creates no archival deposit.

- Clarify after checking all 55 article rules that their bold headings add
  no instruction. Refresh the paper appendices and both reading PDFs.
- Use Aptos body text with Aptos Display headings in the instruction-only
  printing PDF. List numbers explicitly match the body's font and size;
  embedded font subsets preserve the appearance on other computers.
- Strengthen verification: discover the complete Python suite, reject stale
  or wrong-method model graphs, validate half-board successor edges, and
  retain boundary and deliberate-fault rejection tests. The three non-article
  KQK methods remain frozen after focused completeness and mid-level reviews.
- Fresh candidate verification is recorded in
  [the release record](decisions/release-0.7.0-verification.md).

### Changes since 0.6.0

- Approved refinements of the three article methods, 2026-11-16: KRK
  half-board phase zero is **Stalemate prevention** and its second rook move
  is one prescribed square; KRK quarter-board loses **Build with the king**,
  so **Step the rook off the shared line** is now 2.3, and 3.3 names its
  king move in four cases; all three methods say **Definitions**, name
  Black's king in geometric statements and mark **Note:** text as
  explanation. See the
  [adoption record](decisions/approved-method-refinements-2026-11-16.md).
  KRK quarter-board now has mean longest line 24.909 (maximum 36 as before);
  KRK half-board and KQK Knight Follow keep their figures.
- Follow-up to that adoption, 2026-11-16: the quarter-board instruction model
  states 3.3 in the four written cases and compares them with the earlier
  wording on every reached position; the replaced quarter-board companion
  example has a caption for every move; README, implementation notes and the
  rule-number table use the new names and numbers; small wording slips in
  the three method texts are corrected, and KRK half-board's explanations
  say "guards" throughout. No permitted move changed.
- Surface check, 2026-11-16: `method_surface_check.py` reads a step label
  such as 0.1(2) as numbered step 2 inside rule 0.1, as the documents write
  it, and accepts the quarter-board label shared by two internal rules. It
  passes again for all six methods. No method text or program changed.
- High-level review, 2026-11-15: a second, faster level of independent AI
  review for development. The reviewer gets the method document and the
  illustrated companion with the measured figures removed, plays every
  permitted game and checks the companion; a program compares its result
  files with the author's graph. Packet builder, comparison and
  procedure added, with a packet for KRK
  half-board. It does not count towards the publication gate.
- KRK half-board companion, 2026-11-15: the first caption of each of the
  four mate-trap games now names all three Black replies to the check. The
  first high-level review found that the caption read as if the reply shown
  were forced. Moves, rule labels and diagrams are unchanged.
- Frozen methods, 2026-11-15: Daniel froze KQK half-board, KQK quarter-board
  and KQK Knight Push, the methods outside the article. The
  freeze record `FROZEN.md` (removed on 2026-11-30, kept in release 0.8.0)
  holds their state, the meaning of frozen and the
  parked tasks; each method document carries a status line. No playing
  instruction changed.
- Completed before the freeze, 2026-11-15: illustrated companions for KQK
  quarter-board (two games, three entry cases) and KQK half-board (two games,
  five entry cases); the builder, the companion check and its replay tool
  cover both methods. A KQK half-board document model written from the text,
  agreeing with the controller in all 202,508 states, runs as the live check
  `kqk-half-document-model` (34 live checks). The captions of the two main
  Knight Push companion games now explain each position.

- Integrate the measured KRK half-board mate trap check as 2.R5/2.F5, with
  explicit refusal wait and mate steps. Retain the depth-one edge finish and
  the existing axis-switch variant's playing choices. Reuse the retained
  37-move experiment with focused integration checks while refining wording;
  fresh whole-method verification is part of this release; renewed independent
  instruction review remains pending.
- Name 2.R4/2.F4 **Check in king opposition**, as requested by Daniel.
- KRK half-board, 2026-11-12: drop the optional rank/file switching rules
  2.R0/2.F0 from the instructions; the controller keeps them as an experiment
  (`--half-optimized`). Rename 2.R5/2.F5 to **Check with mate trap**. Reword
  the king approach square, the exit state and rule 1.1 without changing a
  move. Remove the eight example games that showed or referred to the switch.
- All six methods, 2026-11-12: one reworded exit-state sentence; every exit
  state says checkmate, not mate; phases one and two of the KQK
  quarter-board, Knight Follow and Knight Push add ", or checkmate". The KQK
  half-board takes the reworded king approach square. The exit-state checker
  now fails a mate in a phase whose exit state does not name checkmate.
- KQK Knight Follow, 2026-11-14: add an illustrated companion, requested by
  Daniel. Two main games and two short entry cases show all twelve rules; the
  companion check and the example-games check now cover Knight Follow games.
- KRK quarter-board, 2026-11-14: rebuild the illustrated companion for the
  wording of 2026-11-13. Captions follow the new 3.3, finishing-square and
  5.R2/5.F2 wording; two one-move entry cases show 5.R1 and 5.F1.
- KRK quarter-board, 2026-11-14: say when the targets are determined, as
  worded by Daniel. The king shrink targets definition drops "Always
  determine them from the current position"; 3.2 determines them from the
  rook's current square; phase four opens by determining both final targets;
  two notes say when the targets change. No move changes.
- KRK quarter-board, 2026-11-14: the mating task no longer says "Keep our
  king where it is" (Daniel); its steps move only the rook. No move changes.
- KRK half-board, 2026-11-14: step 2 of 2.R5/2.F5 no longer says "Keep our
  king fixed" (Daniel); the step moves the rook. No move changes.
- KRK half-board, 2026-11-14: remove "In rank play the kings share a file; in
  file play they share a rank" from the words (Daniel). It follows from the
  half cage: whenever 2.R4 or 2.F4 is read, the kings can only share the line
  across the play direction. The skipped-condition check now reads 2.R4/2.F4
  with the Opposition definition alone. No move changes. The KQK half-board
  drops the same sentence for the same reason.
- KRK quarter-board, 2026-11-14: 1.1 and 2.1 no longer add "with one square
  between the kings" (Daniel); the Opposition definition already says it. No
  move changes.
- KRK quarter-board, 2026-11-14: 3.4 reads "Move our king to another square
  that guards the rook", without "orthogonally" (Daniel). In all 1,600 states
  where 3.4 moves, our king stands diagonally next to the rook, so the two
  orthogonal steps are the only king moves that guard it. No move changes.
- KRK quarter-board, 2026-11-14: step 1 of the mating task says "two files
  away from the kings' edge file" (A) and "two ranks away from the kings'
  edge rank" (B), without "inward" (Daniel). No move changes. The Inward
  definition is removed from this method; three Explanations sentences are
  reworded so that they no longer use the word.
- KRK quarter-board, 2026-11-14: the mating task drops "Complete the task
  instead of resuming another rule or phase" and "The rook may be anywhere",
  and writes A and B as three-move manoeuvres with "After Black's reply" in
  steps 2 and 3, like 3.2 and 5.R2 (Daniel). No move changes. Each of the
  task's eight numbered steps now carries the (*) mark, and the Explanations
  no longer say "Remember both final targets".
- KQK quarter-board, 2026-11-14: treat the queen shrink targets like the king
  shrink targets (Daniel). The definition drops "Always determine them from
  the current position"; 3.3 determines them from the queen's current square;
  a note at the start of phase three says when they change. No move changes.
- KRK quarter-board, 2026-11-14: the second move of 3.2 is worded from what
  is on the board (Daniel): "if our king is on the rook's rank, move the rook
  one square along its file towards Black's king's rank. Otherwise move the
  rook one square along its rank towards Black's king's file." It replaces
  "identify the corner on Black's side …". Same move in all 1,392 states.
- KRK quarter-board, 2026-11-14: 1.2 says "so that there is a valid quarter
  cage" instead of "building a valid quarter cage" (Daniel): in 40,208 of the
  60,456 states where 1.2 moves, a valid quarter cage already exists before
  the move. No move changes. The phase-four rules are re-wrapped; two source
  lines were 167 characters long.
- KRK half-board, 2026-11-14: phase zero is two rules, each a three-move
  manoeuvre (Daniel): **0.1 Stalemate trap - sharing a rank** ("If the kings
  share a rank, perform this three-move manoeuvre") and **0.2 Stalemate trap -
  sharing a file**. "Keep our king where it is" and the case selection "that
  holds on entering this phase" are gone. 2.R5/2.F5 make the check the rule's
  own move, followed on refusal by a two-move manoeuvre; its moves are labelled
  2.R5(1), 2.R5(2) / 2.F5(1), 2.F5(2). Controller labels follow; no move
  changes. The rules-in-detail section gains 2.R5/2.F5 examples and is no
  longer marked as pending a refresh.
- KRK quarter-board, 2026-11-14: phase four has one rook rule (Daniel).
  **4.R1/4.F1 Reach the final rook target** is worded like 3.1 Shrink and
  replaces the former 4.R1 and 4.R2 (4.F1 and 4.F2); the king rules become
  4.R2-4.R4 / 4.F2-4.F4. Same move in all 848 phase-four states.
- All six methods, 2026-11-14: source lines over 90 characters are re-wrapped
  without changing a word.
- Illustrated companions, 2026-11-14: captions follow the new wording and
  labels; the half-board mate-trap captions say why the rule applies and name
  ranks and files; new entry cases show the half-board 0.1 trap with the kings
  sharing a rank and Knight Follow's straight king step of 4.1. All 28 games
  are pinned to the current source, and the check's pin exception is removed.
- Illustrated companions, 2026-11-14: rechecked against the current
  instructions for KRK half-board, KRK quarter-board and Knight Follow. The
  half-board 2.R4/2.F4 captions name the rank or file, the quarter-board 1.2
  captions no longer say "build", and the Knight Follow inversion captions
  name the rule's condition.
- Explanations and illustrated companions, 2026-11-14, after Codex's review
  of the three article methods. No playing rule and no controller changed.
  KRK quarter-board: the 3.2 explanation says that the pending rook step is
  remembered and only its direction is read from the board; the phase-one
  explanation says the rook performs the mating task. Knight Follow: a final
  cage skips phase three only after phase two has been played or skipped,
  with a new one-move entry case (Kb6, Qd7 v Ka8: Qb7 mate under 2.1). KRK
  half-board: the mate-trap paragraph points to the measurement of
  2026-11-12; the 0.1 entry case now starts with a file cage on the board
  (Kc1, Rb2 v Ka1). All companions: the generated sentence "Resume according
  to the selected rule's continuation" is removed; the captions that need a
  continuation state it. 29 games, 199 White choices.
- Paper draft, 2026-11-14: KQK Knight Follow replaces Knight Push, as
  confirmed for the article on 2026-11-11. The method descriptions, appendix,
  figures and measured figures follow the current instructions (KRK
  half-board 37 moves at most, KRK quarter-board 36, Knight Follow 32). The
  draft remains a draft; the publication gate is unchanged.
- Checker maintenance, 2026-11-15: `tools/live_checks.py` writes every run
  into a fresh directory under `target/live/runs/`, so it can be repeated;
  it rejects unknown `--only` names and an empty selection before exporting
  graphs, and `--list` prints the names. The optional KRK half-board
  optimization checker writes to ignored `target/` by default and refuses to
  overwrite recorded evidence.
- Paper draft, 2026-11-15: state that completed reviews covered earlier
  texts; give the longest-line recurrence, its assumptions and each method's
  remembered state; separate graph legality from agreement with the written
  moves; credit the piece artwork; render the figures as PDF with a portable
  script; correct the Stroehlein thesis type and record a catalogue check of
  every reference.

## 0.6.0 — Six methods, explicit instructions — 2026-11-01

This is a development release; practical usability has not been tested.
It collects the six current methods, their explicit instructions, example
implementations and verification work before the proposed KRK half-board
edge-push refinement. It is not cleared for scientific publication.

### Methods and presentation

- Add the separate five-phase KQK Knight Push method, its geometry, legality
  helpers, document model, rule tests and complete examples.
- Rename Knight Approach to Knight Follow, replace its preparation with one
  maximum shrink, and distinguish Restore, Follow and Wait instructions.
- Replace KRK half-board phase zero with the phase-one stalemate-trap move.
  Its adopted core maximum remains 47 White moves; the 37-move edge-push
  refinement is retained as an unadopted experiment only.
- Replace the KRK quarter-board delegated mating search with explicit rook
  setup, waiting and mating instructions.
- Refine KQK half-board crossing and waiting play, retaining explicit mate
  endings. Refine KQK quarter-board king-target play, edge opposition,
  one-line transitions and diagonal shrinking.
- Use phase-based numeric rule identifiers across all six methods, distinguish
  king and queen shrink targets, and align current examples and public labels.
- Add illustrated companions for KRK half-board, KRK quarter-board and Knight
  Push, plus manuscript and verification-methodology development material.

### Reviews and evidence

- Retain the completed staged technical preparation across all six methods,
  including full-domain graph checks, continuation and terminal checks,
  document models, board history, example games and rejection controls.
- Retain the isolated Gemini KRK half-board review and Grok Knight Follow
  review with their actual candidate identities, independent derivations,
  measurements, later comparisons and corrections. Retain Codex's code-aware
  Knight Push audits separately from instruction-first independent reviews.
- Preserve research source commits, patches, input identities and full
  per-start results. Experimental findings do not silently change adopted play.
- The exact release candidate receives fresh technical verification under
  Linux/WSL. This development release does not complete the independent-review
  publication gate and makes no claim of tested human usability.

## 0.5.0 — Refined methods, consistent definitions — 2026-10-27

Development release, not yet certified for learners. This release refines the
five methods and their example implementations following the received reviews
and Daniel's decisions. The publication-readiness gate remains pending.

### Methods and instructions

- Give rook and queen quarter-cage shapes and sizes distinct qualified names.
  Define their line shapes by total rank/file counts and make shrink-target
  scope and nearest-target choices explicit.
- Remove phase zero from the three KQK methods and KRK quarter-board. Exclude
  the rook's two-by-two corner block from rook quarter cages. Split KRK
  half-board's retained corner sequences into phase zero A and phase zero B.
- Make KRK half-board continuation memory follow the written phase-one and
  phase-two instructions directly. Recompute its king approach square from
  Black's current position.
- Identify the KRK quarter-board R2 restoring corner from the current board,
  without remembering the corner across Black's reply. Keep its committed
  rook step and allow any forced mate within the whole three-White-move task.
- Let knight-approach K2 proceed forward when Black's reply establishes knight
  distance. Split inversion into explicit edge-rank and edge-file rules.
- Split KQK quarter-board L3/L4, explicitly retaining closest-available king
  moves even when they are no closer. Clarify the inward direction in the
  KQK half-board waiting rules.
- Clarify conditional rules, unconditional final rules, empty-edge corners
  and the shared mating-square definition. Retain the approved move choices
  and continuations for wording-only changes.

### Review and verification

- Preserve original review evidence and permanent adoption records; retain
  only unresolved instruction findings in the working review summary.
- Verify the final committed candidate under Ubuntu/WSL: 105 Rust tests,
  75 Python tests, all six complete graph checks and method audits,
  2,400 complete game replays, and all 28 live checks pass. Full-domain
  board-history checks find no third-occurrence path for either turn.
  See the [release verification record](decisions/release-0.5.0-verification.md).
- Update example continuation handling and stale test fixtures; clear the
  release's code-style failures without changing the playing instructions.

## 0.4.0 — Five methods, clearer instructions — 2026-10-23

Development release, not yet certified for learners. This minor release adds
the KQK half-board and quarter-board controllers and improves the written
instructions across all five methods. The
[publication-readiness gate](publication-readiness.md) remains pending;
the first independent AI review round is diagnostic, with a further round
on the revised instructions and recorded human practice still required.

### Methods and instructions

- Add complete KQK half-board and unconnected quarter-board methods, with
  every permitted White choice, legal Black reply and continuation represented.
- Rename the KQK cage-knight method to **knight approach**. Its Rust module
  is now `kqk::knight_approach`; its explicit selector is `--knight-approach`.
  The former module name and `--cage-knight` selector are removed.
- Define cages geometrically and put piece-safety requirements in the playing
  rules. Clarify forbidden cages, targets, final cages and finishing-table rows.
- Align phase entry and named-rule continuation wording across all methods.
  Half-board direction selection is part of the shrinking phase; phase zero
  has an explicit entry condition and result. Mark instructions that allow
  exactly one move in positions reached by the method.
- Make the KRK quarter-board shrink maneuver explicit and preserve the
  continuation after its waiting move in the controller.
- Give KQK half-board its own corner-finish procedure, aligned with the
  knight approach mating instructions. The queen establishes the final cage
  immediately; an orthogonal king preparation handles blocked lock squares.
- Improve the KQK quarter-board one-line-cage instructions, retain the cage's
  corner during the final shrink, and explicitly distinguish A1 mate from
  continued play.

### Verification and review

- Retain independent AI readings, exhaustive measurements, later controller
  comparisons, and the wording improvements they prompted. These are
  development evidence, not certification for learners.
- Extend the standard evidence harness to cover the KQK quarter-board
  controller as well as the other five method variants, with complete graph
  checks and 400 complete game replays per variant.
- Record release checks against the exact candidate commit and runtime source
  identity in the [0.4.0 verification record](decisions/release-0.4.0-verification.md).

### Release verification

All 103 Rust tests and all 59 Python tests pass. Independent complete-graph
checks cover every variant, with 400 complete game replays each (2,400 total).
Formatting, Clippy with warnings denied, and documentation checks pass.

| Method | Mating / legal starts | Maximum White moves |
| --- | --- | --- |
| KRK half-board | 175,168 / 175,168 | 47 |
| KRK half-board with optional optimization | 175,168 / 175,168 | 31 |
| KRK quarter-board | 175,168 / 175,168 | 36 |
| KQK knight approach | 144,508 / 144,508 | 33 |
| KQK half-board | 144,508 / 144,508 | 47 |
| KQK quarter-board | 144,508 / 144,508 | 37 |

Lengths count White moves; move-clock draw rules are excluded from these
theoretical lengths. The release verification record states the precise scope.

## 0.3.0 — Method refinements — 2026-10-14

Development release, not yet certified for learners. The three methods are
refined and simplified, and their verification is reorganised. The
[publication-readiness gate](publication-readiness.md) — independent AI reviews
and recorded human practice — remains pending.

### KQK cage method

- A valid cage has a cage size greater than two, counting only the squares
  inside the queen's walls, including Black's square. This replaces 0.2.0's
  count of at least two free unattacked squares and accepts the same cages.
- Explicit move order. We play White's king and queen, White to move. Phase zero
  Z1 plays the corner-opposition mate in one at the start; phases one to five
  each have an entry condition and a Result, and every rule states its
  continuation after Black's reply.
- Phase two uses queen moves only: K1 reaches knight distance, K2 moves a queen
  wall next to Black, K3 creates the final cage. This replaces 0.2.0's
  smallest-cage L2 shrink, so no cage-area comparison is needed; phase two now
  takes at most three White moves instead of two.
- Phase three: F1 Corner finish moves the queen one square towards the nearest
  edge when Black is in a corner. F2 Invert applies only when Black is already
  at knight distance; 0.2.0's mandatory inward edge move, the only move allowed
  to cross Black's rank or file, is gone, and other edge positions use F3 Follow
  without crossing. F4 King march allows any king step outside the cage,
  replacing 0.2.0's distance comparisons; it can add up to six moves to
  individual starts.
- Renamed labels: Q1 → Z1, L1–L2 → K1–K3, H1–H4 → F1–F4, and phase four's
  F1–F3 → T1–T3. Z1 and T1–T3 keep their moves; the others changed as described
  above. The longest line stays 32 White moves; the mean longest line rises from
  14.235 to 14.723.

### KRK quarter-board method

- Phase zero Q1–Q3 call one complete mating task of at most three White moves,
  whose allowance decreases until mate; C1 and B1 follow Q1.
- A cage requires the rook to be guarded by our king. C2 accepts any guarded
  cage without comparing areas, and connection is split into C2–C4.
- Phase three: R1 shrinks to the smallest cage obtainable without crossing
  Black's rank or file; then R2 Restore the cage, R3 Reach a shrink target,
  R4 Move aside and R5 Approach, a guarded orthogonal king step.
- Short "Enter if" phase entries. The non-crossing R1 raises the longest line
  from 33 to 36 White moves, and the mean from 23.828 to 24.957, in exchange
  for a simpler shrink.

### KRK half-board method

- Phase zero Q1/Q2 corner mates; phase one "build a cage" (B1–B3, with B1
  Cage now first); phase two "select rank or file" (S1–S3); phase three "build
  the final cage and mate" (FR1–FR6 for rank play, FF1–FF6 for file play,
  formerly CR1–CR6 and CF1–CF6).
- Rank/file switches leave the core rules, which now keep the chosen direction.
  The separate Optional Optimization (FR0/FF0) is checked first on every
  phase-three turn, so every qualifying switch is played, choosing among moves
  that keep the rook safe from capture; in 0.2.0 a switch could be declined.
  With it the longest line is 31 White moves; the core keeps 47.
- Waiting moves the rook to the edge furthest from Black, or one square inward
  when already there. This replaces the king-between comparison and gives the
  same moves. Opposition is defined once under The words.

### Repository and tooling

- **Breaking Rust API change:** group playing methods by piece set. Replace
  `krk_and_kqk::half` and `::quarter` imports with
  `krk_and_kqk::krk::{half, quarter}`. The KQK playing API moves from
  `krk_and_kqk::kqk` to `krk_and_kqk::kqk::cage_knight`; KQK legality remains
  in `kqk::position`. The `Rule` variants and `RULES` arrays follow the renamed
  instruction labels. The module move itself changes no playing rule or bound.
- Added: `half::Play::optimized` and the `--half-optimized` selector for the
  optional FR0/FF0 extension, and the experimental `krk::half_one_strip` module
  with its `krk_one_strip_experiment` executable.
- Extract reusable Python checking utilities into `kqk_model`, `graph_tools`
  and `runtime_tools`; name the current KQK alignment checker
  `tools/checks/kqk_current_rule_check.py`.
- Label and pin the open-cage and five-reduction-rule quarter-board checkers
  to their historical runtime sources instead of applying them to today's rules.
- Method documents live in `docs/methods/`; adoption and research records in
  `decisions/`, with evidence in `decisions/evidence/` and checkers in
  `tools/checks/`. Reviews are exchanged in the throwaway `review-process/`.
- Historical checkers refuse builds they do not model, naming the commit to use
  or stating that the measured snapshot was never committed.
- Measurements now require a recoverable source: a commit for adopted builds, a
  base commit with a permanent patch for experiments, an identity check at
  recording time, and no rewriting of cited commits.
- Labelled development releases are permitted without the readiness evidence;
  the gate still governs papers, archives and readiness announcements.

### Verification

All three methods mate from every legal start under every permitted White
choice and Black reply. The full harness passes 61 Rust tests and 32 Python
tests, independent complete-graph checks of all four variants, and 1,600
complete game replays.

| Method | Mating / legal starts | Longest White moves | Mean longest line |
| --- | --- | --- | --- |
| KRK half-board | 175,168 / 175,168 | 47 | 21.982188528 |
| Half-board with optional optimization | 175,168 / 175,168 | 31 | 16.770574534 |
| KRK quarter-board | 175,168 / 175,168 | 36 | 24.956658750 |
| KQK cage method | 144,508 / 144,508 | 32 | 14.722672793 |

Move-clock draw rules are excluded from theoretical method lengths.
Release verification is recorded in
[release-0.3.0-verification.md](decisions/release-0.3.0-verification.md).

## 0.2.0 — Three mating methods — 2026-10-06

Development release of three human-playable mating methods: KRK half-board,
KRK quarter-board and KQK cage. Further chess work and polishing will
continue.

- Separate instructions, practical explanations and examples for each method.
- Rust library implementations organised around the named instructions,
  with chess legality and measurement kept in supporting modules.
- Every permitted White move and every legal Black reply included in
  measurements; the longest continuation determines each starting position's
  length.
- Quarter-board phase progress, quick mating checks and the rook follow-up
  in the shrink manoeuvre represented explicitly in the implementation.
- Five KQK phases, an initial corner mate in one and a smallest-cage L2
  shrink retaining all tied moves. Phase two completes within two White moves.
- Independent graph verification, complete-game replay and tests of
  instructed move sets and remembered phase progress.

All three methods mate from every legal start under every permitted
continuation. The full harness passes 46 Rust tests and 11 Python tests,
independent complete-graph checks, and 1,200 complete game replays.

| Method | Mating / legal starts | Longest White moves |
| --- | --- | --- |
| KRK half-board | 175,168 / 175,168 | 47 |
| KRK quarter-board | 175,168 / 175,168 | 33 |
| KQK cage method | 144,508 / 144,508 | 32 |

Move-clock draw rules are excluded from theoretical method lengths.
Release verification is recorded in
[release-0.2.0-verification.md](decisions/release-0.2.0-verification.md).
