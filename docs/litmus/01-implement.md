# First reading and implementation: {{METHOD_NAME}}

Your inputs are this prompt, `instructions.md` and `selector-interface.md`.
Work in a fresh, isolated workspace. Do not access the author's repository, code, tests, measurements,
examples, explanations, prior reviews or development conversations.

Start from zero knowledge of this project. Do not use earlier chats, saved
memories, previous implementations, earlier instruction versions or prior
review results. Ordinary chess knowledge and general programming skills are
allowed. If you already remember this project's rules or implementation,
disclose that before proceeding; do not claim that an instruction to forget
makes this an independent first reading. Use a fresh reviewer context instead.
Do not browse for this method or retrieve any project material beyond the
three supplied files.

Implement the method literally from the supplied definitions and playing
instructions, in the form that `selector-interface.md` describes. That file
concerns only the form of your program; it adds no rule and no hint about
the method. General chess libraries may supply chess legality and terminal
position detection. They must not choose moves for the method or add safety
conditions. Do not use an engine or tablebase to replace a written rule.

Return every candidate the instructions allow at that point, including tied
choices. Select rules exactly as the instructions describe; this prompt does
not define rule selection. Preserve any phase, direction, continuation or other
remembered fact the instructions require. A mating task explicitly delegated
by a rule must be interpreted from that rule. Explain your interpretation.

If the instructions mark a rule as allowing exactly one move, treat that
mark as a claim to test, not as permission to pick one move. Implement the
rule from its wording and return every move the wording allows. Report each
position you find where such a rule supplies no move or several moves.

Do not repair gaps or ambiguities silently. Record competing readings and
which one, if any, you implemented. A missing instruction is a finding, not
permission to invent a fallback, filter or automatic phase transition.
Merely disclosing an invented instruction does not make it part of the method.
If a genuine gap leaves the required candidates undetermined, report an
instruction-gap failure with the position and rule. Preserve the partial
implementation; do not complete the missing instruction using chess knowledge,
inferred intent, or a convenient choice. Do not turn this failure into ordinary
rule inapplicability and silently continue to a later rule.

In the code, make every such case return a labelled instruction-gap result
naming the rule, as `selector-interface.md` describes. Do not fall through to a default, the first legal
move, a nearest table entry or any other convenient choice.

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
and instruction compliance separately. Do not declare full instruction
compliance while any finding remains unresolved.

## Scope of this stage

Keep this stage to reading, implementation and small local checks: the
games requested below and individual positions you choose. Do not enumerate
all starting positions or run exhaustive game searches, and do not write a
measuring program. After this stage a checker that you do not write follows
every move your selector permits; a later request gives you its result. Make no claim about success over all positions. Save
your artifacts before any longer computation, and save partial artifacts
before stopping at a blocker.

## Deliverables

1. `reading.md`, with these parts:
   - **Rule account.** For each phase and rule: its entry condition or
     condition, its candidate set and how ties are handled, the memory it
     reads or sets, and its result or continuation. Quote the supplied text
     that supports each part. Mark which rules allow exactly one move and
     which allow a choice. For each rule give the values your selector
     returns in `rule`, `step`, `one_move` and `expect`, with the sentence
     each value rests on.
   - **Terms.** Every term that is undefined, defined in more than one way,
     or used differently from its definition.
   - **Inferences.** Every point where your implementation relies on an
     inference the text does not state, including any filter, fallback or
     default in your code. Say whether it is ordinary chess mechanics or a
     method choice. Leave unresolved inferences unresolved.
   - **Findings.** Every missing instruction, undefined lookup, materially
     different reading, unsupported playing assumption and red finding.
     This list has no limit.
   - **Main wording points.** Separately, at most three wording points that
     most affected your confidence in implementing the method. Quote each
     phrase, state the chosen reading, and explain the practical consequence
     of another reading. Distinguish an uncertainty you actually had to
     resolve from an alternative listed only for completeness. Say when a
     point was clear; do not invent ambiguities to fill the list. Keep
     wording problems separate from coding mistakes or measurement
     difficulties. This limit applies only to this part.

   Consider arrival on a target, already occupying it, tied choices and a
   goal reached by Black's reply.
2. Your selector, `selector.py`, in the form of `selector-interface.md`, and
   a short command that prints the permitted moves for one position and
   memory. If you implemented a second reading, save it as
   `selector-<name>.py` and say which file is your main reading.
3. `games.md`: three to five complete games from starting positions you
   choose to exercise phase changes, edges and corners, tied choices,
   stalemate risks and long defence. For each White move give the FEN
   before it, the move, the selecting rule and the remembered state.
   Choose Black's replies yourself and say how.
4. `usability.md`: for each phase, the checks, calculations and remembered
   facts demanded of a human player; how hard they are to keep in mind;
   plausible human mistakes; and any simpler equivalent wording or rule.
   Mark each statement as a prediction. AI play does not establish human
   usability. Keep wording proposals here, not in `reading.md`.
5. `access.md`: model/provider/version if known, date, tools and libraries used,
   files read, and every clarification or additional input received. Include
   automatically loaded project context, memories, skills or other environment
   documents if any. Say when a model/version or input history is unknown;
   do not infer an identity or certify isolation from this prompt alone.

Stop here. Save these initial artifacts before requesting measurements or
seeing any author explanation or implementation.
