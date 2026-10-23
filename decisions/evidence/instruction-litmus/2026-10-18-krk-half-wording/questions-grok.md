# KRK half-board: wording follow-up for the local Grok reviewer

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

1. You distinguished "cannot capture" in the cage definition/B1 from "does
   not attack" in the individual rules. Was that distinction clear immediately,
   or did it require resolving competing readings? What, if any, minimal
   clarification would have helped?
2. Your reading treats "continue with B1" as rechecking phase one's entry
   condition and skipping to phase two if a cage exists. Which sentence led
   to this interpretation? Was the relationship between a phase entry and an
   internal rule continuation clear, or was this a choice you had to make?
   Identify any clarification that would remove the need to infer it.
3. In FR1/FF1, how did you understand "tighten the cage" and "as far as
   possible"? Your code requires a smaller depth and chooses the minimum
   eligible depth. Was that connection immediate from the text, or did it
   require an inference? Identify the text that established it. Would defining
   "tighten" once in terms of depth help, or add unnecessary wording?

For your main points, suggest the smallest wording clarification that would
have helped while preserving the selected meaning. Do not add playing rules,
edit the selector, or rerun searches. Numerical success does not by itself
answer whether the wording was natural to implement.
