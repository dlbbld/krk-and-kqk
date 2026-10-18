# KRK half-board: what the independent readings tell us about wording

2026-10-18. Coordinator assessment of the frozen local Gemini and Grok
artifacts, following Daniel's request to identify the main implementation
uncertainties as part of the review. Repository commit
`a6f895deb5a9342111d70e1a08b23ccd2a06bba8`, runtime source identity
`85c2b8f9c8206ca2`; no new method measurement or production change.

The inputs are the first readings and code already frozen in `330e202`
(Gemini) and `1dfed8a` (Grok), plus their measurement records. This is a
coordinator synthesis, not another independent instruction-only reading.

## What is established, and what is not

The initial prompt explicitly asked for competing readings. Listing an
alternative therefore does not establish that the AI found the wording
difficult. Nor does successful implementation establish that the wording
was natural: it can conceal a substantive inference. The saved artifacts
support the distinctions below, but they do not rank the reviewers' actual
difficulties. Follow-up answers must distinguish evidence in the original
files from retrospective judgment.

| Wording point | Evidence in the original artifacts | Assessment |
| --- | --- | --- |
| "Cannot capture" versus "does not attack" | Gemini substitutes `unattacked` by default, while retaining `legal_capture`. Grok explicitly uses each expression as written. | A demonstrated choice-set divergence for Gemini; no demonstrated capture-wording error by Grok. Ask both about clarity, without assuming they had the same problem. |
| Phase entry versus "continue with B1" | Grok rechecks phase entry at a B1 resume; Gemini directly resumes B1. | A demonstrated control-flow interpretation difference. It is dormant on the measured legal-start graphs, so a passing run does not settle the wording question. |
| B1's separate rank/file minima versus a global minimum | Both initial readings list the alternative; both default to the free choice between each axis's minimum. Gemini implements a flag for the global reading. | A recorded alternative with measured consequences; actual initial uncertainty and severity still need confirmation. |
| Active cage line and king-target geometry | Both readings discuss which rook line constrains king movement and why the knight-move target exists when the approach is reached. | Evidence that interpretation/geometric inference was documented; no demonstrated reachable failure. Whether this was difficult is not recorded reliably enough to rank it. |

The [Gemini first reading](evidence/instruction-litmus/2026-10-18-gemini-agy-krk-half/stage-one/reading.md)
and [Grok first reading](evidence/instruction-litmus/2026-10-18-grok-local-krk-half/stage-one/reading.md)
are the primary evidence. The detailed outcomes and identities are in the
[Gemini intake and measurement record](instruction-litmus-gemini-agy-krk-half.md)
and [Grok intake and measurement record](instruction-litmus-grok-local-krk-half.md).

## Gemini's four configurations are two binary interpretation choices

Gemini has one frozen source file with two switches:

1. A rook that Black cannot legally capture, or the stricter requirement
   that Black does not attack it.
2. Each axis's own smallest cage, or a global minimum across both axes.

Their Cartesian product gives four measured configurations. These are not
four independent implementations or evidence of four equally serious
wording problems. The current written capture-safety/free-axis reading is
one of the four. Both switches materially change choices and mean longest
lines, as the [comparison](instruction-litmus-comparison.md) records.

The original impossible Rb7 stalemate example was a chess/path oversight,
later corrected by Gemini. It is separate from the genuine capture/attack
choice. Similarly, Gemini's missing executable repetition check is a
measurement defect, not evidence that a playing instruction was ambiguous.

## "Tighten" and depth

Neither initial reading flags "tighten" itself as an uncertainty. Both
implementations require the resulting active cage's depth to be strictly
less than the current depth and select the smallest eligible resulting
depth. Gemini's FR1/FF1 use `new_depth < curr_depth` followed by a minimum;
Grok's `rule_tighten` rejects `nd >= old` and retains the minimum depth.
The frozen sources are retained alongside the readings.

The bare definitions explicitly define depth and "smaller", but do not
explicitly define "tighten" in terms of depth. The explanation describes
moving the boundary towards Black, but the isolated reviewers were not
given that explanation. Thus the evidence establishes agreement on the
operation, not whether making that connection was effortless or inferred.

A wording candidate for discussion is to retain the natural verb and link
it once to the defined quantity: "To tighten a rank or file cage is to
reduce its depth." This is a presentation proposal, not an adopted edit.
Ask whether the link would have helped before rewriting the instructions;
also check whether "as far as possible" communicated selection of the
smallest eligible depth without an extra interpretation.

## Questions and next use

Prepared post-measurement prompts:

- [Gemini questions](evidence/instruction-litmus/2026-10-18-krk-half-wording/questions-gemini.md).
- [Grok questions](evidence/instruction-litmus/2026-10-18-krk-half-wording/questions-grok.md).

Each asks for at most three genuinely important wording decisions, grounded
in the original artifacts, then targeted answers about capture wording,
continuations or the two Gemini switches, and "tighten"/depth. It requests
minimal clarifications preserving the selected meaning, without editing
frozen artifacts or running another search. The questions are ready to give
to the existing reviewer contexts; they have not been sent by the coordinator.

Retain responses as new diagnostic artifacts with their supplied prompts.
They are retrospective follow-ups, not replacements for the independent
first readings. Use them to prioritize wording improvements and distinguish
clarification of existing rules from a proposal to change permitted play.
The latter still requires Daniel's explicit agreement under the standing
method policy.

Future initial-review prompts now request this short assessment directly.
Existing packet inputs and measurements retain their original identities.
No method text or controller was changed by this review.

## Gemini's diagnostic response received

Daniel subsequently supplied `C:/temp/agy/wording-feedback.md`. The
[unchanged response](evidence/instruction-litmus/2026-10-18-krk-half-wording/gemini-wording-feedback.md)
and [receipt](evidence/instruction-litmus/2026-10-18-krk-half-wording/gemini-feedback-receipt.json)
were frozen in `4d963b9`. The raw SHA-256 is
`df561a7a5c39551abba6e5334f70006b2404bd23622914d55c6e1adb9b95fcd6`.
The received prompt matches the retained questions exactly. The original
selector, first reading and access file remain byte-exact to `330e202`.
The preceding synthesis describes what was known before this response.

The response usefully separates three cases:

1. **Capture versus attack was a genuine uncertainty.** Gemini says it
   chose `unattacked` to harmonize the cage definition with the attack-based
   later rules, and that its mistaken Rb7 example increased confidence in
   that choice. The frozen first reading corroborates the competing readings
   and selected default. The claimed chronology refers to an unprovided log;
   it remains self-reported, not independently verified from that log.
2. **B1's global-minimum reading was precautionary.** Gemini says the
   independent rank/file minima were clear on first reading. Thus this
   alternative should not be presented as another confirmed difficult
   passage merely because it was implemented and measured.
3. **The depth meaning of "tighten" required a short inference.** Gemini
   connects the defined "smaller"/depth terminology with the phase title and
   FR1/FF1 wording. It points out that neither "tighten" nor "shrink" is
   explicitly linked to depth in the bare definitions, and endorses adding
   that link. This is a prompted, retrospective clarity judgment. The initial
   source already implements strict depth reduction and minimum eligible
   resulting depth; no new mathematical failure is reported.

### Assessing the proposed wording

Replacing "cannot capture" with "does not attack" would select Gemini's
stricter experimental rule and change permitted moves. It is not a wording-only
clarification of the current method and is not adopted. Gemini also supplies
the literal alternative, "cannot legally capture", which preserves the
current capture-safety meaning and is a suitable clarification candidate.

Its proposed link, "Smaller means a smaller depth; tightening a cage reduces
its depth", addresses the missing vocabulary connection Daniel identified.
Keep this as a candidate while Grok's diagnostic answer is pending. Do not
replace the correctly understood free B1 choice with a global minimum based
on the existence of the precautionary parameter.

### Checking the examples

The response's first new example is valid: White Kb6/Ra5 against Kb8.
The frozen selector gives B1 Ra7 under `legal_capture`, because Kb6 guards
a7, but B3 Ra1 under `unattacked`. This supports the capture/attack distinction.

Its second example, White Kb6/Ra1 against Ka8 with White to move, is invalid:
the rook already checks Black along the a-file. It cannot be used as a legal
starting-position witness. This is another example-legality error, distinct
from the useful wording feedback. The
[bounded check](evidence/instruction-litmus/2026-10-18-krk-half-wording/gemini-example-check.json)
records python-chess legality and candidate inspection for the valid example;
it rejects the second example as outside the method's input scope.

The checker is committed in `4d963b9`; it uses the unchanged frozen selector
from `330e202`. Reproduce with:

```text
python -B tools/checks/krk_half_wording_examples.py --source decisions/evidence/instruction-litmus/2026-10-18-gemini-agy-krk-half/stage-one/krk_half.py --output target/gemini-wording-feedback-examples.json --fen "1k6/8/1K6/R7/8/8/8/8 w - - 0 1" --fen "k7/8/1K6/8/8/8/8/R7 w - - 0 1"
```

Gemini's feedback is now retained and assessed. Grok's response remains
pending. No method wording or production controller has been changed in
response to this diagnostic submission.
