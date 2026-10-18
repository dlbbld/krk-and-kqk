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
