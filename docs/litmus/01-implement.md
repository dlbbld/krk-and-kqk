# First reading and implementation: {{METHOD_NAME}}

Your inputs are this prompt and `instructions.md`. Work in a fresh, isolated
workspace. Do not access the author's repository, code, tests, measurements,
examples, explanations, prior reviews or development conversations.

Start from zero knowledge of this project. Do not use earlier chats, saved
memories, previous implementations, earlier instruction versions or prior
review results. Ordinary chess knowledge and general programming skills are
allowed. If you already remember this project's rules or implementation,
disclose that before proceeding; do not claim that an instruction to forget
makes this an independent first reading. Use a fresh reviewer context instead.
Do not browse for this method or retrieve any project material beyond the
two supplied files.

Implement the method literally from the supplied definitions and playing
instructions. General chess libraries may supply chess legality and terminal
position detection. They must not choose moves for the method or add safety
conditions. Do not use an engine or tablebase to replace a written rule.

Return every candidate allowed by the first applicable rule, including tied
choices, and preserve any phase, direction, continuation or other remembered
fact the instructions require. A mating task explicitly delegated by a rule
must be interpreted from that rule. Explain your interpretation.

Do not repair gaps or ambiguities silently. Record competing readings and
which one, if any, you implemented. A missing instruction is a finding, not
permission to invent a fallback, filter or automatic phase transition.
Merely disclosing an invented instruction does not make it part of the method.
If a genuine gap leaves the required candidates undetermined, report an
instruction-gap failure with the position and rule. Preserve the partial
implementation; do not complete the missing instruction using chess knowledge,
inferred intent, or a convenient choice. Do not turn this failure into ordinary
rule inapplicability and silently continue to a later rule.

**DEEP RED — INSTRUCTION/CONTINUATION MISMATCH.** Check every phase's stated
result and every rule's continuation against the actual play. If a rule says
"then after any Black move, continue/proceed ..." but its White move ends
the game, flag the mismatch prominently, even if the outcome is checkmate,
unless the instructions explicitly authorize termination at that point.
A win does not excuse a continuation that cannot occur. Do not dismiss this
as a minor wording issue or silently assume a terminal-position exception.

For each finding, give the FEN, required method memory, selecting rule,
exact instruction quotation, and a concrete line showing the actual outcome
and why the stated result or continuation is not fulfilled. Preserve the
literal candidate: do not silently reject it, invent a continuation, or
assume the phase result overrides the move instruction. Report chess success
and instruction compliance separately. Report these red findings in addition
to the limited list of wording points below; do not omit them to meet that
list's limit. Do not declare full instruction compliance while any remain
unresolved.

Deliver:

1. `reading.md`: a short account of priorities and remembered state; unresolved
   wording; and the checks, calculations and memory demanded of a player.
   Consider arrival on a target, already occupying it, tied choices and a goal
   reached by Black's reply. Do not claim that AI play establishes human usability.
   Identify at most three wording points that most affected your confidence
   in implementing the method. Quote each phrase, state the chosen reading,
   and explain the practical consequence of another reading. Distinguish an
   uncertainty you actually had to resolve from an alternative listed only
   for completeness. Say when a point was clear; do not invent ambiguities
   to fill the list. Keep wording problems separate from coding mistakes or
   measurement difficulties.
2. Your independent source code and a short command for running it. Label the
   selecting rule on each move so a game can be explained.
3. `access.md`: model/provider/version if known, date, tools and libraries used,
   files read, and every clarification or additional input received. Include
   automatically loaded project context, memories, skills or other environment
   documents if any. Say when a model/version or input history is unknown;
   do not infer an identity or certify isolation from this prompt alone.

Stop here. Save these initial artifacts before requesting measurements or
seeing any author explanation or implementation. Do not report success from
inspection alone.
