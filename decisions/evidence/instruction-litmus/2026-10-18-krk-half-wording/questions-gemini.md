# KRK half-board: wording follow-up for the local Gemini reviewer

Both your first reading and your measurement are now frozen. This is a new
diagnostic follow-up, not a replacement reading or another measurement.
Keep all earlier files unchanged. Use your own original `reading.md`,
`krk_half.py` and reports; do not consult author code or other reviewers.
Save a concise answer as a new `wording-feedback.md`, recording this prompt
as an additional input.

First identify **at most three phrases** that most affected your confidence
when implementing the instructions. For each, quote the phrase, state your
chosen reading and the material alternative, and say how moves, checks or
remembered state would differ. Distinguish an uncertainty evidenced in your
initial artifacts from a precautionary alternative and from a retrospective
judgment. Do not invent three problems if fewer mattered. Keep ordinary chess,
coding and measurement mistakes separate.

Then address these focused questions, briefly:

1. You implemented `unattacked` as the default reading of "the black king
   cannot capture the rook", while also implementing `legal_capture`.
   Which wording led to that choice? Did the proposed Rb7 stalemate influence
   the choice, or was it a later example? State what your records establish;
   if the chronology was not recorded, say so. After correcting that example,
   what uncertainty about the wording remains?
2. Your four measured configurations combine the two cage readings with two
   B1 minimum-selection readings. Which of those two choices was actually
   difficult to settle, and which was an alternative recorded for completeness?
3. In FR1/FF1, how did you understand "tighten the cage" and "as far as
   possible"? Your code requires a smaller depth and chooses the minimum
   eligible depth. Was that connection immediate from the text, or did it
   require an inference? Identify the text that established it. Would defining
   "tighten" once in terms of depth help, or add unnecessary wording?

For your main points, suggest the smallest wording clarification that would
have helped while preserving the selected meaning. Do not add playing rules,
edit the selector, or rerun searches. Numerical success does not by itself
answer whether the wording was natural to implement.
