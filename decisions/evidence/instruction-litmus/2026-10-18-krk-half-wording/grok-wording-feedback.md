# KRK half-board: wording feedback

Diagnostic only. The frozen reading, selector, and measurement were not revised, and no search was rerun.

Additional input: `C:\temp\grok\wording-followup-2026-10-18.md`, SHA-256 `3CB270CC952BB5794AFBFC0B65657022F4D9024100B61A3DD6DAA73559272A15`. The phrases below are quoted from the instruction text that reading was made from. Sources for what was uncertain at the time are `reading.md` (the open-readings list and the unresolved-wording note) and the selector that implements that reading.

Three instruction phrases affected implementation confidence. Ordinary chess legality, coding, and the later measurement harness are separate and are not treated as wording problems. The mate-within-50 sentence was read as an assurance, not as a rule, and the measurement is not used here as evidence that the wording was easy to follow.

## Phrases that affected confidence

### 1. "the smallest rank cage or the smallest file cage; which of the two is free"

Evidenced uncertainty, recorded as open reading 1 before any full-game measurement.

Chosen reading: each orientation keeps its own minimum depth, and both moves are candidates when both cages can be made, including when the depths differ. "Which of the two is free" was read as permission to use either orientation, in parallel with S3's "choose either."

Material alternative: keep only the move whose depth is smaller across the two orientations.

The difference is the candidate set on the turn B1 fires. If the best rank cage has depth 1 and the best file cage has depth 2, the chosen reading offers both rook moves and the alternative offers only the rank-cage move. The stored phase is phase two either way. The stored play can differ, because the move that is kept locks rank play or file play in phase three, and the checking move later in the game is the one that belongs to that play.

Smallest clarification that keeps the chosen meaning: "Offer the minimum rank-cage move and the minimum file-cage move. Keep both when the depths differ."

### 2. "after any Black move, continue with B1"

Evidenced uncertainty, recorded as open reading 2. The competing sentence is phase one's "**Enter if:** there is no cage," together with "Enter a phase if its entry condition holds; otherwise skip it."

Chosen reading: "continue with B1" names the resume point inside phase one. On the next White turn the phase entry is tested first. A cage skips phase one, and phase two selects the play.

Material alternative: resume at B1 and apply B1 even though a cage is already on the board.

If Black's reply has created a cage, the chosen reading spends the turn in phase three (a tighten, a check, or a king step, with play stored). The alternative spends it on B1 and stores phase two again, so the rook may leave or rebuild the cage. The one-ply census in the reading showed that B1 replies from cageless, non-corner positions left a cage; that supports the entry test on those positions and does not decide B2, B3, or B4, whose resumes use the same sentence.

Smallest clarification: "A continuation names the rule to resume inside its phase. Test the phase entry on that turn first. If the entry fails, skip the phase."

### 3. "Keep our king on its side of the rook's rank or file, outside the cage."

Evidenced uncertainty, recorded as open reading 6, with the counterexample written at the same time: rook on e7, black king on g8, white king on c5, both cages present, rank-play target f6. That square is a knight move from g8 on the rank beside the rook, and it lies on Black's side of the e-file.

Chosen reading: in rank play the boundary is the rook's rank; in file play it is the rook's file. "The rook's rank or file" names the line of the play already chosen.

Material alternative: while both cages exist, refuse any king step that enters either cage.

Under the alternative, FR5 cannot play the approach to f6. FR5 then supplies nothing, and FR6 moves the rook instead. The phase stays phase three and still resumes at FR1, but the piece that moves changes, and the cage that is checked from can change with it.

Smallest clarification: "In rank play, stay on our side of the rook's rank. In file play, stay on our side of the rook's file. The other cage is not a second boundary."

Other alternatives were written down and were less open. "Farther" was taken along the rank or file because FR6 says "that file" and "that rank" in the singular; king distance was the precautionary alternative and would add the other end when the Chebyshev distances tie. The king target's "a knight's move" was kept as one of the three written conditions; the one-ply census then found that whenever FR5 was the first rank rule, that square existed. Restarting at Q1 every turn was rejected because FR4 says to continue at FR3, which would never be reached if FR1 were always tried first. The sentence that the king target is used in the waiting rules was left unresolved: FR6 and FF6 name the farther edge and do not mention the target, so no target-based wait was added. That is a recorded gap, not a second implemented rule.

## Focused questions

1. "Cannot capture" and "does not attack" did not require a coin toss between two licensed readings. The cage paragraph uses capture, and only after our move; the same paragraph says that with White to move, nothing more is needed. B1 repeats the capture test by telling the rook to make a cage. FR1, FF1, B2, B3, and B4 say "does not attack." Open reading 8 records the precaution of leaving those verbs in their own sentences. A protected square next to the black king can be B1's cage and still be illegal for FR1. A minimal clarification, if one is wanted: "Use 'cannot capture' only for the cage after our move, including B1. Use 'does not attack' only where a rule says those words. A square our king defends can still be attacked."

2. The interpretation came from "**Enter if:** there is no cage" and from "Enter a phase if its entry condition holds; otherwise skip it," applied to B2–B4's "continue with B1." The relationship between a phase entry and an internal continuation was not stated. It was a choice, the one in open reading 2. The clarification in phrase 2 above is enough to remove the inference.

3. "Tighten" was read as a strictly smaller depth, and "as far as possible" as the minimum such depth among rook moves to squares the black king does not attack. Ties at that depth are all kept. The link is the glossary sentence "**Smaller** means a smaller depth," the phase title "shrink the cage," and FR2's separate case, "The rook could move one square to tighten the cage." FR1 itself does not say "depth," and this link was not listed as an open reading. Defining "tighten" once, as moving the rook so the cage depth is strictly smaller, would make FR1 and FF1 direct. That one definition is worth adding. Repeating it under both FR1 and FF1 would be the extra wording. "As far as possible" can then stay as the smallest of those depths.
