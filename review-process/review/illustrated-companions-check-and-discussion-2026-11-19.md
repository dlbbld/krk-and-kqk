# Illustrated companions: check and discussion on how to proceed

Exchange between Daniel and Claude, 2026-11-18 and 2026-11-19 (times in UTC),
copied word for word from the session. Repository `krk-and-kqk`, branch
`codex/post-0.7.0`, companions as at commit `150b0eaf`.

Nothing in the repository was changed in this exchange. Daniel's decision so
far: no change yet; the basic questions below come first.

Contents:

1. Daniel's instruction to check the illustrations
2. Claude's check results
3. Daniel's reply and question on how to proceed
4. Claude's answer

## 1. Daniel's instruction (2026-11-18, 23:50)

> Please check the illustration for the methods. I reviewed them today and I found many major problems. So just check them for really major problems like, you know, major from our method if there's really major features failing in the examples, then tell it. Go deep

## 2. Claude's check results (2026-11-19, 00:00)

I found no error in the three companions, but I did find major gaps in what the examples show. Every move, rule label, caption claim and picture agrees with the instructions and the program. I changed nothing.

**What I checked**
- All games replayed against the program with their remembered state; all project checks for the companions pass.
- Every caption of the main games and entry cases checked against the rules: cage sizes, approach squares, lock squares, "Black has only", "also permitted".
- All 34 PDF pages looked at as pictures: pieces, arrows, shading and rings.
- How often each rule starts a game and occurs in play, counted on our full graphs.

**Major problems, all three companions**

1. **The main games open with the rarest route, and the "See the plan" pictures present it as the plan.**

| Method | Opening shown | Share of all starts | Typical start, not shown as an opening |
| --- | --- | --- | --- |
| KRK half-board | 1.2, then 1.3, then 1.1 | 1.2 starts 1.6% | 1.1 at once: 47%; a half cage already exists: 51% |
| KRK quarter-board | 1.3, then 2.3, then 2.2 | 1.3 starts 12%; 2.3 is 0.7% of positions | 1.4: 42%; 1.2: 35% (both only as entry diagrams) |
| KQK Knight Follow | 1.2 | 176 of 144,508 starts (0.1%) | 1.1: 51%; 2.1: 43% |

2. **Both KRK companions show the same game twice.** Game 2 is Game 1 with ranks and files exchanged, so half of the walkthrough diagrams teach nothing new.

**KRK half-board**
- The choice of direction is never shown. In 26% of the 1.1 positions two moves are permitted, and in 7% of the starts both half cages exist. Every example has only one possible direction; the caption still says "choose rank play".
- The mate-trap check is the featured technique, but no caption says when it applies (our king on the c-file, Black on the a- or b-file, two ranks apart, rook between). The overview picture "The early mate trap" shows the position after Black has retreated, so the trap is not visible.
- The king approach square is named at every move, but the companion never shows how to find it.
- The case "our king guards the square" in 1.1 occurs only in the longest-defence game (2. Rb1 with Black's king on c2), without a word.

**KRK quarter-board**
- The three overview pictures stop at move 5. The one-line cage, the lock squares, the target cage and the mate are missing from the plan.
- During the two-move shrinking manoeuvre the cage shading disappears (moves 8 and 10), because our king stands inside the block. The caption says the cage shrinks from 20 to 15, but the picture shows no cage.
- The entry case "1.2: build a guarded cage directly" shows a shaded cage before the building move.
- Of the four cases of 3.3 only two are shown; of the three cases of 4.R4 only one. The diagonal king step is never shown.

**KQK Knight Follow**
- Following at knight distance, the idea that names the method, is shown in two moves only: Qa4, a step back to the edge, and Qd7, the last move before the target cage. No picture marks knight distance, and the usual diagonal chase appears only in the longest-defence move list.
- The overview gives its middle picture to the king waiting move (0.8% of positions). Its caption "No queen rule supplies a move" is not true for the position shown, which is after Black's reply.
- 3.1 Corner finish and 3.2 Invert from edge rank are not illustrated at all. 1.3 appears only in the longest-defence caption.
- Move 2 builds a 48-square cage with Qa3 although Qb3 (42 squares) is also permitted; move 3 then "shrinks" to exactly Qb3. The caption does not mention Qb3.

**One drawing fault in all three:** for a one-square move the orange arrow is almost all head and covers the moving piece. In quarter-board move 17 (Rf3) the rook is hidden under arrow and ring.

Shall I draft replacement examples for these gaps — yes, or not now?

## 3. Daniel's reply and question (2026-11-19, 13:05)

> Yes, totally agree on the findings. That's what I was looking for. Thank you. So no, no change yet needed. First we need, I need to think some basic things. Now first I have one diagram, we have one diagram for the white move and the black move. But I think we must discuss variations. We actually already do. We must do this more to show more variations in our method. That's one thing to do. And then I think we make one diagram showing the white move with a smaller arrow. And we can look on lichess. On lichess the arrow is also, you see a bit through. So it's a bit transparent. That's then how it should be technically. And then we make a second arrow where we then show the black move. And here then also we would start the variation. So each diagram now goes into two diagrams. I mean first there is a whole history of centuries of proposing chess move variations with diagrams. And it cannot be me that I now invent the best method to display it. I mean this will not be for print. So the space is not the problem. It should just be somehow, we don't want too many pages. Well, I mean in the end if it's helpful, yes, but I mean it really should be easy. So the overall idea is that an average player goes through these explanation. He will not read the instructions. You need to have some idea first before you read the instructions. Instructions would only be for a mathematician or really technical person. So the player needs first the idea. So the illustration is extremely important and it should be more. But then we have to think of, I mean what we do? We have the explanation in the method. But that should be really not, that we should really get clear if we keep the role what we have. And I think the explanation in the instruction document should only explain why we do that. But the illustrated should then show really an example how we play. So do you agree with that? And then what you think about presenting diagrams?

## 4. Claude's answer (2026-11-19, 13:06)

Yes, I agree with the role split, and I would sharpen it in one place. On the diagrams I agree with the direction, but I would not double every move.

**Roles of the three texts**

| Text | Job | Reader |
| --- | --- | --- |
| Playing instructions | The exact rules | The technical reader, and the player who wants to look something up |
| Explanations in the method document | Why each rule exists | The reader who wants the reasons |
| Illustrated companion | How we play, shown on examples | The player; this is the entry point |

Two consequences follow from this:

- **The companion must stand alone.** Today it leans on the instructions: it says "check with mate trap" or "the approach square is d4" without saying when or how. If the player reads only the companion, each caption must give the condition in plain words at the moment the rule is used.
- **The examples move out of the explanations.** The method document still has worked examples and a complete game. Under your split those belong in the companion, and the explanations keep only the reasons.

One caution: the companion then becomes a second statement of the method. It should keep the rule numbers and stay generated from checked games, so the two cannot drift apart.

**Diagrams**

Your split fixes a real fault. Today the blue arrow shows Black's reply in a position where White's piece has not yet moved.

I would still not make two diagrams for every move. The half-board game would go from 15 to 30 diagrams, and most Black replies change nothing. What matters about Black's move is the branch: the same position, different replies, a different rule for White.

My recommendation:

- **One diagram per White decision, as now.** White's arrow becomes thinner and semi-transparent, as on Lichess, so the piece stays visible.
- **A second diagram, Black to move, only where Black's choice matters.** It shows the position after White's move with one arrow per reply, and each reply gets its short line.
- **Elsewhere, name Black's reply in the text only.** The next diagram shows it as played.

Example of a branch diagram, from the half-board game after the mate-trap check: White king c3, rook h5, Black king b5, Black to move.
- a) ...Ka4 refuses: Rg5, then Ra5 mate.
- b) ...Kc6 retreats: the cage has depth four and the main line continues.

That is also the convention of chess books: diagrams at the decision points, variations as short labelled lines, each ending in mate or rejoining the main line. I would keep variations one level deep.

**Three further points**

- **Order.** The typical game comes first, then the "what if Black plays differently" branches, then the rare cases (phase zero, edge and corner preparation) at the end.
- **Show what the rule looks at.** Mark the knight-distance squares, the two steps to the approach square, and the cage before and after a shrink. That teaches more than a second arrow.
- **Format.** Since this is not for print, a PGN with variations, arrows and circles can be imported into a Lichess study, where the reader steps through one board and clicks the branches. Cage shading is not possible there, so I see it as an addition to the pages rather than a replacement.

If it helps your thinking, I can mock up one short sequence in both layouts for comparison, without touching the companions.
