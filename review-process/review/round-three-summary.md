# Round three: Codex and Grok reviews of the current methods

Coordinator: Claude Code, 2026-10-26, on the iMac. Packets were built with
`tools/prepare_independent_review.py` from `8778492` (runtime source identity
`e4e7d81c5b593e36`). They have the same three stages as round two: reading
and implementation, measurement, and comparison with the author's source.
Raw evidence is in `/Users/claudecode/review-round3` on the iMac, with a
SHA-256 freeze per stage. It is not yet under `decisions/evidence/`.

**Status: diagnostic.** Codex co-authored the methods, so its readings are not
independent in the sense of the publication gate, even though each run started
with no repository access and no history. Grok's two reviews follow the
round-two protocol. Neither replaces human practice.

## Reviewers and isolation

- **Codex**, GPT-6.1 Sol at effort high, through the Codex CLI bundled with
  the ChatGPT app (0.162.0-alpha.17.2), as macOS user `reviewer`, in a
  workspace-write sandbox without network. Daniel's ChatGPT account has the
  GitHub app connected (241 `github.*` tools). Apps, browser use, memories
  and web search were therefore switched off for every run. A probe confirmed
  that no GitHub, web or browser tool was offered and that `curl` could not
  reach GitHub. The model was confirmed in each session record.
- **Grok** 4.7 at effort high, Grok CLI 1.0.67, sandbox `review`, web search
  off, with the round-two tool allowlist. The stream lists `search_tool` and
  `use_tool` as available, but the tool-call audit shows they were never
  called. A probe confirmed that Grok's sandbox cannot read Codex's
  workspace, Codex's history or the project account.
- One fresh workspace and session per method and reviewer. Codex's history
  databases, Grok's sessions and memory, the workspace and the reviewer's
  temporary files were archived and cleared between methods. Grok started
  only after Codex's last stage, which unpacks the author source, was frozen
  and its temporary files removed.
- Prompts are the round-two lines, one per stage. Usage-limit stops were
  resumed with one fixed, recorded message. Codex resumed twice: KRK
  half-board stage two and KQK half-board stage two.

## Results

Codex reviewed all five methods and Grok the two KQK board methods. Codex's
KQK quarter-board run was paused for the usage limit and completed later the
same evening, after Daniel reset the limit.

| Method | Reviewer | Stages | Own comparison | Coordinator pair check |
| --- | --- | --- | --- | --- |
| KRK half-board | Codex | 1–3 | complete equivalence, 379,896 paired states | 0 mismatches; 312,368 White states, 1,398,992 successors |
| KRK quarter-board | Codex | 1–3 | equivalence | 0 mismatches; 302,808 / 3,477,312 |
| KQK knight approach | Codex | 1–3 | equivalence | 0 mismatches; 265,256 / 2,006,800 |
| KQK half-board | Codex | 1–3 | equivalence, 313,648 paired states | 0 mismatches; 247,552 / 1,363,800 |
| KQK half-board | Grok | 1–3 | complete equivalence | 0 mismatches; 247,552 / 1,363,800 |
| KQK quarter-board | Grok | 1–3 | 0 mismatches, 293,848 paired states | 0 mismatches; 293,848 / 2,118,832 |
| KQK quarter-board | Codex | 1–3 | complete equivalence, 486,584 paired states | 0 mismatches; 293,896 / 2,118,864 |

The coordinator check walks the frozen stage-one selector beside the author's
graph (build `e4e7d81c5b593e36`) from every legal start. It compares White
candidate sets, legal Black replies and successors through the reviewer's
own continuation memory. Every selector is byte-identical at all three
freezes, so none was adjusted after the author's source was revealed.

Codex's KRK half-board measurement reproduced the author's figures: all
175,168 starts mate, longest line 47, mean 21.98219.

**For all seven reviews, a reader working only from the current text derived
exactly the controller's moves, replies and continuations from every legal
start.** Round two achieved this for some readers and methods. Round three
achieved it for all seven reviews, including the corner-level lock squares
and the renamed cages.

## Main wording points the reviewers raised

These are readings the reviewers had to settle, not errors in reached play.
None changed a move. They are candidates for Daniel's decision, not adopted.

- **One-rank and one-file overlap** (Codex, KRK quarter-board): the 2×2
  case is both, so the FR/FF lists and final targets would be ambiguous. Z1
  removes it at startup. This is round two's O7 again; it is still
  unexplained in the text.
- **"Smallest king distance"** (Grok, KQK quarter M1/ZB4/L3; Codex, KQK half
  ZB5): it means the minimum among the outside moves, not a strict
  reduction from the current square. Both read it the same way, and Grok
  shows a position where a strict-reduction reading would lose the queen.
- **"A nearest" queen shrink target with ties** (Grok and Codex, KQK quarter
  R3/R4): both read it as any target at the minimum distance. Codex also reads
  R4's "the same target" as within one king move, not as a commitment carried
  over from R3.
- **ZB4's "or" under the one-move star** (Codex and Grok, KQK half-board):
  both legal steps are returned; in reached play only one is ever legal.
- **"The other cage lock square of Black's starting corner"** (Grok and
  Codex, KQK quarter ZB3): "other" refers to the lock square blocked at ZB2,
  but the text remembers only the corner. Grok recovers it from where our
  king stands; Codex remembers the blocked lock square as well. Both raised
  this independently; it is the strongest wording candidate of the round.
- **"Inward"** (Grok, KQK half FR6/FF6): read as one step along the queen's
  line, not diagonally.
- **"Interior"** (Codex, knight approach): the edge line counts, the queen's
  line does not.
- **King approach square** (Codex, KRK half-board): read as recomputed each
  move, not fixed when the approach starts.

The full findings, inferences and usability predictions are in each frozen
`reading.md` and `usability.md`.

## Process notes

- Codex reached the ChatGPT usage limit three times (KRK half stage two, KQK
  half stage two, KQK quarter stage three). Each stage resumed the same
  session with the fixed recovery message. The last resume happened right
  after Daniel reset the limit. Grok ran without interruption.
- Durations: Codex about 40–90 minutes per method; Grok about 2.2 and 2.6
  hours for its two methods.
- Daniel confirmed two macOS permission dialogs during setup; later runs
  were not blocked.

## Open

- Decide which raw evidence moves to `decisions/evidence/`, with a dated
  record.
- Decide whether to act on the wording points above. O7 (2×2 explanation)
  remains open from round two.
