# Reply to the method book structure review

Review commit `8fb2745409302aa951e5eb8fd6ab12792d11f704`, runtime source identity `443117dacc17f82e`.

| Finding | Change and check |
| --- | --- |
| B1 · Repository links | The three books use the same absolute GitHub URLs in HTML and print for rules, measurements, games and the project. Each of the 17 repository-link occurrences names the planned `1.0.0` tag. The files and Markdown fragments exist in the candidate. The live destinations require publication of that tag. Knight Follow links directly to the measurement that identifies its exact mean. |
| B2 · Navigation | The first page of each book now has a vertical table of contents. All 30 entries were exercised in the HTML and resolved to the pages containing the corresponding headings in Chromium PDF exports. The exports retained the external URLs. |
| B3 · Game diagrams | All five teaching games distinguish the played White move from its alternatives, end with the mating move and a separate diagram of the resulting position, and label the score **Copyable PGN**. The quarter-board checker compares the played arrows and boards with the two scores. |
| B4 · Half-board callouts | The two practical tips and the two bookmark reminders use the series’ green background. Each reminder names its subject. Optional explanations keep their yellow background. |
| B5 · Longest defences | Both rook chapters open directly under **The longest defence**, with the move count in the introduction and a diagram of the starting position. The historical half-board caption names the choice facing White. The current read-through guidance points to the two 19-move games with goal-based stage titles. |

All three book checkers passed against the current method graphs. The half-board check also replayed the earlier defence against its historical graph. A comparison with the review commit found identical playing instructions and embedded game scores in all three books.
