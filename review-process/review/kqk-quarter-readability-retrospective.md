# Quarter-board review: readability and Gemini's session delay

Reviewed method snapshot: `c8b4694`; runtime `cb118d80c3a47924`, unchanged.
Original independent input/author source: `a4d9267e114422410dbb41ad06fbcc210dde0ed3`.
Codex, 2026-10-21. Retrospective of frozen records; no new blind review,
exhaustive measurement or adopted wording change.

## QR1 — Duration does not establish instruction difficulty

The retained Gemini stage-one transcript shows five interrupted-stream errors
at roughly ten-minute intervals within the first hour, with resumed responses.
The root cause of those interruptions and of the quota consumption is not
established. Later scratch testing adds avoidable work: importing test_sim.py
from check_games.py repeats a complete initial-move census before its new
5,000-game loop. That loop has a per-game cap. No infinite game loop is
established, and neither observation explains every elapsed minute.

## QR2 — Keep the purposes of follow-ups separate

The L1 follow-up corrects the independent selector's extra reaching ban and
incorrect queen-attack analysis. Measurement feedback addresses a history-cache
defect and weak checker controls. Comparison qualifications concern partial
coverage and reporting. The latter are not further ambiguities in the playing
rules. The frozen original report and received code remain unchanged.

## QR3 — Two strongest wording recommendations

Gemini's table-row concern is structural: phase four needs its targets before
the final cage exists, but the introductory text identifies rows from the
final cage's corner and queen square. Explicitly describe choosing the row
from the current one-line cage's corner and orientation.

Grok's route-distance concern is a real interpretation boundary: a geometric
path outside the cage differs from a hypothetical legal king route avoiding
attacks. Explicitly distinguish the distance calculation from actual move
legality. Both recommendations preserve the reviewed intended interpretation;
neither is adopted by this retrospective.

## QR4 — Other findings need context

L1 already allows reaching Black's line without going past it. Kc6/Qf7 against
Kd8 permits Qd7 mate. Gemini's opposite assertion was an implementation and
chess-geometry mistake. A contrast example can help; do not add its extra ban.
The frozen Grok selector also returns L1 Qd7, despite an overbroad sentence in
its reading about retaining a cage when landing on that line.

Gemini correctly permits a guarded four-square mating cage because only size
six is forbidden. Grok's forward phase scan follows the common convention;
its entered-but-empty phase is hypothetical and absent from actual measured
play. Grok determines the final-cage shape from queen/board-edge confinement,
as the text names, rather than adding White king attack exclusions. These
points can support optional explanations, without new playing restrictions.

Permanent findings and exact delay timestamps are appended to
`decisions/kqk-quarter-independent-2026-10-21.md`. Pending recommendations are
stated in full in TASKS. No method, source, frozen independent artifact or
marker presentation changed. The document/dependency gate and whitespace
check pass; no additional engine run is needed for this historical analysis.
