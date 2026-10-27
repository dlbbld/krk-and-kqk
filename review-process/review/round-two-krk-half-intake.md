# Round two intake: KRK half-board

Packet commit: `97b67fa` (method text frozen at `5601f5c`). Author build checked:
`6eb2a791663519e1` (`krk_daniel --half`, commit `cbf70ab`; `src/` unchanged since `5601f5c`).
Coordinator: Claude Code (Opus 5.5). Dates: 2026-10-23 to 2026-10-24.
Raw evidence: coordinator folder `/Users/claudecode/review-round2/1-krk-half` on the iMac
(frozen copies with SHA-256 lists for each stage). It is not yet under `decisions/evidence/`.

## Setup

| | Gemini | Grok |
| --- | --- | --- |
| Tool | AGY 1.4.6, `gemini-3.8-flash-high`, effort high | Grok CLI 1.0.67, `grok-4.7`, effort high |
| Isolation | macOS user `reviewer`, AGY `--sandbox`, deny rules for web and Grok's folder | same user, sandbox `strict` (stages 1–2), `review` (stage 3) |
| Inputs | `prompt.md` `bcd74f9c…`, `instructions.md` `1ec3a8ce…`, identical bytes | same |
| Prompts sent | one line per stage, recorded; no clarifications | same |

The repository and the coordinator files are unreadable from `reviewer`. Each reviewer's sandbox
was tested against a marker file in the other's folder before launch. Both tools' memory
and sessions were empty before stage one.

## Results

| | Gemini | Grok |
| --- | --- | --- |
| Starts derived | 175,168 | 175,168 |
| Frozen selector, all starts mate | 154,716 (20,452 lose the rook) | 175,168 |
| Max / mean L(s) | undefined; corrected run 47 / 21.982188 | 47 / 3,850,576/175,168 = 21.982189 |
| DEEP RED, one-move violations, gaps | 0 | 0 on the reached tree |
| Own comparison verdict | "complete equivalence" from per-start L(s) only | agreement on all moves; scan-entry difference |

## Coordinator state-by-state check

`pair_check.py` (SHA-256 prefix `d33029b8cfbe`) walks a frozen selector beside the author's
`krk_daniel --half graph` from every legal start. It compares the White candidate set, the
legal Black replies and the paired successors in every state. Each reviewer's code ran as
`reviewer` on copies.

| Selector | Paired states | Successors | Mismatches |
| --- | --- | --- | --- |
| Grok, frozen | 314,640 | 1,408,224 | 0 |
| Gemini, frozen | 300,908 | 1,261,136 | 19,308, all B1 rook moves to unguarded squares |
| Gemini, corrected run | 314,640 | 1,408,224 | 0 |

## Findings

- **G1 — Gemini B1 coding error.** `board.is_attacked_by(WHITE, to)` counts the moving rook
  as guarding its own destination. Witness `8/8/8/8/8/8/R7/K2k4 w`: B1 offers Rc2, Kxc2.
  This is a coding error, not a wording problem. Gemini reported it and ran a separately
  labelled correction, as stage two allows.
- **G2 — Gemini's equivalence verdict is unsupported.** It quoted the rule that equal
  aggregates and lengths do not establish equivalence, then compared only per-start L(s).
  The coordinator check shows the corrected selector is in fact equivalent. The
  machine-readable comparison record (commit `9518a6d`) now applies from KRK quarter-board on.
- **G3 — Gemini record-keeping.** `access.md` was edited in place at stages two and three
  instead of adding addenda; the stage-one original is in the freeze. It reports
  python-chess 1.10.0; 1.11.1 actually ran. It attributes "Rule 4 … continue at Rule 3" to
  the method text, which contains no such words.
- **K1 — Author controller restarts at FR1/FF1 after a non-edge FR4/FF4 check.** The text
  says "continue with FR3" (and FF3), and its explanation says FR1 and FR2 cannot apply
  there. On the 2,280 reached states this changes no move. Off the reached tree, with the
  memory forced, the move or rule label can differ, e.g. `8/8/8/8/2k5/8/R7/K7 w` (FR1 `a2a3`
  versus a forced FR3 start `a2h2`). This is a code difference from approved text: ordinary
  implementation work, deferred because the round is frozen.
- **K2 — Grok's reading findings 1–8 need forced memories.** Examples are a false FR4/FF4 mate
  sentence at `4k3/8/4KR2/8/8/8/8/8 w` with FR1/rank, FR3 with no legal far-end move, and
  Q1.2/Q2.2 two-move cases. None is reached from a legal start. They remain counterexamples
  only for those memories.

## Incidents

- Two watchdog loop alarms were false (repeated saves of one file); loop detection now ignores
  file writes.
- AGY's terminal sandbox refused `mkdir` in the workspace at stage three. Gemini unpacked the
  author source into `/tmp/author_source`; the coordinator deleted it after the freeze.
- Grok's stage-three resume was refused because its session was created under `strict`. A new
  session ran under `review`, which adds the Rust toolchain. The refused attempt is kept.
- The xAI API returned 500 errors from about 01:28 to 01:47 local time. Grok retried by itself
  and finished; no input was sent.

## Open

- Record the evidence under `decisions/evidence/` when Daniel decides how much to keep.
- Correct K1 in `src/krk/half.rs` after the round, if Daniel agrees.
- Human-usability evidence remains separate; AI predictions in `usability.md` are not trials.
