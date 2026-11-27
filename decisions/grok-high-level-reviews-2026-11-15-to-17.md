# Grok high-level reviews of 2026-11-15 and 2026-11-17

Three high-level reviews as described in
[docs/high-level-review.md](../docs/high-level-review.md): development
checks in which the reviewer has the whole method document and the
illustrated companion, but no program, test or measured figure. They are
**not** qualifying reviews of the publication gate. Coordinator: Claude Code.
This record replaces the three run summaries of the review exchange.

Reviewer in all three: Grok 4.7, effort high, web search off, network
restricted, run as the separate macOS user `reviewer` on the iMac in a fresh
workspace and session. Each run had one input, "Read prompt.md in this folder
and follow it.", ended normally after 68 to 74 minutes and was frozen
read-only with SHA-256 sums. In each run Grok's session ran out of context
once and continued from its own summary.

| Run | Method | Source commit | Author runtime source identity |
| --- | --- | --- | --- |
| 2026-11-15 | KRK half-board | `12846b62205e4d3d508824143375617c8eeaa010` | `ec2f249b4d53e004` |
| 2026-11-17 | KRK half-board, second run on the revised text | `22efadfbb8b83db59eddf1c05d545ebf790d53b0` | `f22ca3c8c77ccf8d` |
| 2026-11-17 | KQK Knight Follow | `9810669e5e2cfe05d58391eda2122d176c8668cd` | `4d241a147da76bb8` |

A second Knight Follow run on the revised text was made on 2026-11-25; its
results are in the
[wording record of 2026-11-26](kqk-knight-follow-wording-after-grok-2026-11-26.md).
Gemini's high-level reviews have their own records.

## Comparison with the author's graph

`tools/high_level_review_compare.py` compared Grok's result files with the
author's graph. In all three runs the moves and lengths agree and the rule
numbers agree, with no difference of any kind: the longest line of every
start, the permitted moves on every board and the rule number of every move.

| Indicator | Half-board, 15 Nov | Half-board, 17 Nov | Knight Follow, 17 Nov |
| --- | ---: | ---: | ---: |
| Starting positions, all mating | 175,168 | 175,168 | 144,508 |
| Maximum longest line | 37 | 37 | 32 |
| Mean longest line | 18.143610705 | 18.143610705 | 14.725080964 |
| Board–move pairs | 216,424 | 216,224 | 439,976 |
| Boards where a move has another rule number | 0 | 0 | 0 |

The comparison is by board. It does not show that the instructions stand
alone. Grok's programs count remembered states differently from the author's
graph; this was not examined, since boards, moves and lengths agree. The
Knight Follow run covers the text with the 32-move maximum, before the
changes of 2026-11-23 to 2026-11-26.

## Findings on the instructions and what was decided

In every run Grok stated that the definitions and playing instructions
settled every move. This is its own statement; a high-level review cannot
prove it. It found no contradiction.

| Run | Finding | Decision |
| --- | --- | --- |
| Half-board, 15 Nov | 1.1 does not say which moves it permits if it were resumed with a half cage on the board. Never reached: none of the 87,312 phase-one states has a half cage. | No added sentence (Daniel, 2026-11-16). Phase one's entry condition already says there is no half cage. |
| Half-board, 15 Nov | "Guards" is not defined, and the explanations say "protects" in two places. | Always "guards" (Daniel, 2026-11-16). |
| Half-board, 17 Nov | Step 2 of 0.1 and 0.2 moves the rook "farther from Black's king's rank", which would name two squares if the rook stood level with Black's king. | No change. In all 56 positions of that step the rook is not level with Black's king. |
| Knight Follow, 17 Nov | No gap in reached positions; two referrals the wording does not define never occur. | No change. |

Two errors in Grok's first half-board report were found by the coordinator:
it gave the longest preparation in phase one as two White moves, where the
graph and Grok's own result files have four, and it counted 43 diagrams
instead of 42.

## Findings on the companions and what was decided

Grok replayed every companion game against its own program and read every
diagram as SVG markup. It found no wrong move, rule label or position.

Half-board companion:

- The first caption of four mate-trap games described the reply played as
  if it were the only one. Reworded on 2026-11-15; each names all three
  replies.
- Legend, 2026-11-17: in a mating diagram the pale squares are the rook's
  line, not a cage, and the green ring always marks the king approach
  square. Daniel approved new legend sentences and a new second overview
  caption on 2026-11-17, and they are made.
- The captions of the corner moves in games 1 and 2 stay as they are
  (Daniel, 2026-11-17).
- Grok proposed five additional examples. The longest defence is shown
  since. The other four were not taken up: a start where both playing
  directions exist, tied moves inside one rule, phase zero when the farther
  square is off the board, and a 1.1 move to an attacked square our king
  guards. On 2026-11-18 Daniel asked for a simpler companion of
  [two complete games](half-companion-complete-games-2026-11-18.md), which
  replaced the separate walkthroughs.
- Still open: the legend does not explain the colour of the mated king's
  square. [TASKS.md](../TASKS.md) holds the point.

Knight Follow companion: Daniel approved the corrections on 2026-11-17 and
they were made. Game 1, move 1 gives the real reason why there is no quarter
cage; two captions say "after this move"; the scope sentence no longer
mentions rank play or file play; the legend names the light orange square of
the mated king; three short entry cases and the longest defence were added.
The companion has been rebuilt since for the later method changes.

Daniel decided on 2026-11-17 that the longest defence stays in a high-level
review packet as an allowance, so a later reviewer sees the maximum before
it measures. The packet builder permits it in that section only; the number
of starts and the mean stay hidden.

## Frozen outputs

Outside the repository, on the iMac in `/Users/claudecode/review-high-level/`:
the packets with their manifests, the pre-run checks, and for each run the
frozen workspace with Grok's program, its two result files and four reports,
its session, the run stream, `SHA256SUMS` and the comparison result. The run
folders are `krk-half`, `krk-half-2026-11-17` and `kqk-knight-follow`.
