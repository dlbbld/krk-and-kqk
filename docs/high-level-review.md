# High-level review

Introduced by Daniel on 2026-11-15 as a second level of independent AI
review. It is a development check that can be run often. It is **not** one of
the two qualifying reviews of the [publication gate](../publication-readiness.md),
which stay instruction-first.

**Status since 2026-12-01.** Daniel decided to have one review instead of two
levels. The check of the explanations and the companion is now the optional
[fourth stage of the instruction-first review](instruction-litmus-test.md#stage-four-is-optional),
where the reviewer uses the selector it has already written. The high-level
review is no longer run as a routine second review. This procedure and its
builder stay until the first instruction-first review with the shared
checker has been timed; the [task list](../TASKS.md) holds the decision
whether to remove them. Stage four uses the written material this builder
produces.

## Two levels

| | Instruction-first review | High-level review |
| --- | --- | --- |
| Reviewer receives | Definitions and playing instructions only | The whole method document and the illustrated companion |
| Reviewer never receives | Program, tests, results, explanations, examples (first stage) | Program, tests, results |
| Question | Does the text alone determine the moves? | Does the written material describe one method, and does that method give the author's results? |
| Comparison | Every state, against the author's graph, by a program of the coordinator; the reviewer assesses the differences | Result files, against the author's graph, by a program of the author |
| Stages | Three, each frozen before the next, and an optional fourth for the explanations and the companion | One |
| Procedure | [Instruction-only test](instruction-litmus-test.md) | This document |

With the explanations and the companion at hand, a reviewer can fill a gap
in the instructions from an example. A high-level review therefore cannot
show that the instructions stand alone. To keep that finding, the reviewer
must list every place where it needed the explanations or the companion.

## What the reviewer does

The [request](litmus/high-level.md) has four tasks:

1. Implement the method from the written material, with every permitted move
   and the remembered state.
2. Play every permitted game from every legal start, with every Black reply,
   and report the number of starts, the maximum and the mean of the longest
   lines. Write two result files, `per-start.tsv` and `reached.tsv`.
3. Check the illustrated companion: replay its games, check its rule labels,
   captions and diagrams, and assess whether it covers the main aspects of
   the method.
4. Report where the instructions were not enough, and every contradiction
   between instructions, explanations and companion.

## Hidden figures

The reviewer must not know the author's results, or it could fit its reading
to them. The packet builder removes the sections of the method document that
report measurements and implementation, turns links to project records into
plain words, and fails if a measured figure remains anywhere in the packet:
the number of starts, the maximum, the mean, and the figures of earlier
variants. For Knight Follow it also removes the measured number of starts
covered by the opening corner mate. Diagram files come from the images
referenced by the current companion.

**Allowance for the longest defence (Daniel, 2026-11-17).** The companions of
KRK quarter-board and KQK Knight Follow show the longest defence, and since
2026-11-18 the companion of KRK half-board does too; Daniel extended the
allowance to it on that day. That section and its game stay in the packet.
The reviewer of these methods therefore sees the author's maximum and one longest line before it measures,
and its agreement on the maximum is not blind. The number of starts and the
mean stay hidden, in that section too, and the maximum stays forbidden
everywhere else in the packet. The comparison by board does not use the
maximum. The request tells the reviewer to check the stated maximum with its
own measurement and not to fit its implementation to it.

## Comparison

Maximum and mean count only the longest line from each start. A reviewer that
permits one move fewer or one more somewhere can still reach the same two
numbers. The comparison therefore uses the reviewer's two files:

- `per-start.tsv`: for each start, the longest line and the moves permitted
  at the start;
- `reached.tsv`: for each board that occurs with White to move, every
  permitted move with the number of its rule, over all remembered states.

[high_level_review_compare.py](../tools/high_level_review_compare.py) derives
the same tables from the author's exported graph and reports every difference
with the position. Moves and lengths decide the result. Rule numbers are
compared and reported separately. The comparison is by board; two readings
that permit the same moves on every board but divide them differently between
remembered states are not distinguished here. The instruction-first review's
state-by-state comparison covers that.

## Running one

Build the packet from a committed state, with the author's graph of that
state:

```text
python tools/prepare_high_level_review.py --method krk-half --date YYYY-MM-DD \
    --graph target/live/graphs/krk-half.tsv --output <new coordinator directory>
```

Give the reviewer only the `packet` folder, in a fresh workspace and session
outside every repository, with web access off and the tool's memory cleared,
as for an instruction-first review. Answer a clarification request only with
"No clarification is available; record the uncertainty as a finding." Freeze
the reviewer's folder with SHA-256 sums when it finishes. Then compare:

```text
python tools/high_level_review_compare.py --graph target/live/graphs/krk-half.tsv \
    --per-start <frozen>/per-start.tsv --reached <frozen>/reached.tsv --output <result>.json
```

A reviewer is started only when Daniel names the reviewer and the method.
Findings about the instructions go to Daniel; a method change needs his
agreement, as always. Findings about the companion are feedback for the
companion.

Packets are defined per method in the builder. Three are defined: KRK
half-board (2026-11-15), KRK quarter-board (2026-11-16) and KQK Knight Follow
(2026-11-17).
