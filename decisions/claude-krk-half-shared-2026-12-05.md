# Claude Code’s independent review of KRK half-board, 5 December 2026

Reviewed commit `d10c686dd9c6eecfe97698f1930fc01ef740e329` on
`codex/post-0.8.0`. Runtime source identity `443117dacc17f82e`.
Reviewer Anthropic Claude Opus 5.5 (`claude-opus-5-5`) at high effort
in Claude Code 2.1.330 on Windows. Coordinator Codex.

The two implementations permitted the same moves, applied the same
selecting rules and manoeuvre steps, and continued in the same way on
every paired state. Every legal start had the same longest mating line
length and every node in the author's graph was paired.
[Paired result](evidence/claude-krk-half-shared-2026-12-05/comparison/paired.json) ·
[Per-start and board comparison](evidence/claude-krk-half-shared-2026-12-05/comparison/by-board.json)

## Candidate and access

The half-board excerpt of `docs/methods/krk-half-board-method.md` has
SHA-256 `2be3ea6db90f9e6a342ea10007eccb246f9ee9f3f362136bdb9950e810dc2e8c`.
The packet manifest identifies the extraction, the exact initial archive,
each review program and the source given after the blind assessment.
[Packet manifest](evidence/claude-krk-half-shared-2026-12-05/packet/manifest.json)

Before starting the review, the authenticated CLI displayed “Opus 5.5 with
high effort” and its first-party model-usage metadata returned
`claude-opus-5-5`. The first stage used a fresh Claude Code session with
the three packet files in a Windows workspace outside the repository.
Restricted file tools could read and write inside the workspace and a
preflight probe confirmed that they blocked outside reads. The CLI used
safe mode, five file tools, no MCP servers or shell, and no extra working
directories. The coordinator executed small checks requested by Claude
with Python and python-chess in an offline Bubblewrap workspace in Ubuntu
WSL. A first response spent over twelve minutes without producing a file.
The coordinator interrupted it and resumed the same isolated session
with a request to save the selector first. The review inputs and model
settings stayed the same.
[Model, effort and isolation verification](evidence/claude-krk-half-shared-2026-12-05/preflight/model-effort-verification.md) ·
[First-stage access record](evidence/claude-krk-half-shared-2026-12-05/first/access.md)

## Blind reading and measurement

Claude derived the selector and five sample games. Every sample game mated,
in 3, 10, 11, 8 and 17 White moves. The reading accounts for rule order,
choices, phase and manoeuvre memory and continuations. The usability report
identifies rule 1.1's search for the smallest cage and remembering phase,
direction and manoeuvre step as player obligations.
[Reading](evidence/claude-krk-half-shared-2026-12-05/first/reading.md) ·
[Games](evidence/claude-krk-half-shared-2026-12-05/first/games.md) ·
[Player obligations](evidence/claude-krk-half-shared-2026-12-05/first/usability.md)

The coordinator froze the reading and both selectors before running the
audited shared checker. The two selectors differ in how they handle an
undefined approach square when rule 2.R6 or 2.F6 would be tried. Both
complete blind checks gave identical per-start and reached-board tables.

| Check | Observed for each reading |
| --- | ---: |
| Legal White-to-move KRK starts with half-move clock zero | 175,168 |
| Starts mating under every permitted White choice and legal Black reply | 175,168 |
| Longest line in White moves including mate | 37 |
| Sum of the longest lines over starts | 3,178,180 |
| Mean of those longest lines | 18.143610705 |
| Selector states with memory | 313,312 |
| Failure or audit records | 0 |
| Most occurrences of one board on a line, White to move / Black to move | 2 / 1 |

Every rule was exercised. There was no third occurrence of a board, instruction
gap, one-move claim violation or ending where a Black reply was required.
[Main reading result](evidence/claude-krk-half-shared-2026-12-05/blind/summary.json) ·
[Approach-gap reading result](evidence/claude-krk-half-shared-2026-12-05/blind-approachgap/summary.json)

Claude's first-stage example for the undefined approach square used
`8/8/4k3/8/4R3/8/2K5/8 w - - 0 1`. The local test gives 2.R7
`e4a4` under the main reading and a 2.R6 gap under the alternate reading.
Claude later identified that the rook on e4 already checks the black king
on e6 with White to move. The coordinator reproduced the invalid position
and two nearby legal ones using Claude's witness checks. In those two
legal examples rule 2.R2 selects `e4h4` with Black's king on d6 and
rule 2.R1 selects `e4e5` with Black's king on c6. Claude also derived
why earlier rules cover the corresponding legal cases and replayed a
two-occurrence line that ends in mate. The assessment preserves its first
reading and classifies the purported legal counterexample as a reasoning
error in that reading.
[Blind assessment and witness replay](evidence/claude-krk-half-shared-2026-12-05/second/measurement.md)

## Author comparison

After the coordinator froze the blind assessment, the author graph was
built from exact Git blobs for the candidate. Each build input matched
the raw SHA-256 in the packet. The half-board graph reported runtime
identity `443117dacc17f82e`. The paired comparison used the frozen main
selector and completed within its work budget.

| Paired comparison | Count |
| --- | ---: |
| Starts | 175,168 |
| Paired states and White move sets compared | 313,984 |
| Shared White moves compared for rule and step | 359,936 |
| Black reply sets compared | 359,936 |
| Successors paired | 1,404,656 |
| Author nodes paired | 242,840 of 242,840 |
| Differences of any reported kind | 0 |

Claude's code audit identified input legality checks, geometry checks in
the corner and trap manoeuvres, and an assertion that the trap check
supplies exactly one move. It also identified the author's unconditional
calculation of the approach square and the selector's explicit check
filter for moves described as giving check. None changes play in the
reviewed domain. For example, the controller recalculates the corner
geometry during the manoeuvre. Each legal Black reply preserves the
geometry needed for the next step. The controller and selector also store
memory differently. The comparison links each state to the state after
the same White move and Black reply and found equal continuations.
[Claude's comparison and controller audit](evidence/claude-krk-half-shared-2026-12-05/third/comparison.md) ·
[Comparison access record](evidence/claude-krk-half-shared-2026-12-05/third/access-stage3.md)

## Proposals for Daniel’s decision

| Proposal | Scope and evidence |
| --- | --- |
| Say “Start with phase zero” in the general procedure. | Both implementations already do this. Claude left the meaning of “first phase” open as a wording issue. |
| Explain that Black's king is next to the rook line when 2.R6 or 2.F6 is reached, or broaden the definition of the approach square. | Daniel declined this on 6 December. The definition gives the condition, and the square is defined whenever play reaches the rule. See the [decision and counts](gemini-krk-half-shared-2026-12-06.md#findings-on-the-playing-instructions). |
| Clarify that a rule whose condition holds supplies a legal move, with no need to fall through on grounds of illegality. | The selector recorded no fall-through notes. Any new wording would need to make clear which conditions it covers. |
| Add “If the kings share a rank” to 0.2. | Claude proposes making explicit the division between the two corner rules. |
| State that no half cage exists when 1.1 is reapplied. | Claude's board argument concludes that the preceding Black reply cannot already have made a half cage. |
| Combine 2.R2/2.R3 and 2.F2/2.F3 using the attacked tightening square and attacked rook conditions. | This is a candidate for a separate equivalence check. The compared controller currently keeps the selecting rules distinct. |
| Teach the approach square as a knight's move across the rook line towards the centre, and illustrate the trap as a named pattern. | These are presentation proposals. The formal conditions remain the reference for the review. |

The comparisons support the existing moves, priority and continuations.
Decisions on the remaining wording proposals are pending.
[Exact proposed text](evidence/claude-krk-half-shared-2026-12-05/third/comparison.md#3-proposed-changes-to-the-playing-instructions)

## Reproducibility

The [evidence checksum list](evidence/claude-krk-half-shared-2026-12-05/SHA256SUMS)
covers the packet, frozen archives and readable reports. The archives for
stages one through three contain their own raw SHA-256 manifests, inputs,
scripts where applicable and conversation and tool traces with private
reasoning omitted. The main blind archive and approach-gap blind archive
retain every per-start line length, reached-board candidate set and finding.
The comparison archive retains each paired state, the complete differences
file and both summaries. The author archive holds the graph, its hash and the
build scope. The programs archive holds the exact LF versions that ran.

The checker and paired comparator match the [reciprocal audit of the shared
programs](selector-return-repair-audit-2026-12-01.md). The coordinator ran the
checker controls and review-material tests before the first stage. Both
shared checker processes exited 0 and both result freezes verified. An
outer wrapper reported an error after those freezes because the coordinator
edited a later part of its script during execution. The underlying checker
outputs and exit codes were unaffected. For the graph build, the coordinator
used Git blobs directly when WSL Git interpreted the Windows checkout's
line endings as changes.
[Controls](evidence/claude-krk-half-shared-2026-12-05/preflight/review-controls.log) ·
[Blind execution note](evidence/claude-krk-half-shared-2026-12-05/preflight/blind-execution-note.md)
