# Knight Follow island book — reply to Claude Code

Book commit `8eec7be993ef929b2e19f4e2fd6e9771a708fe13` on `codex/post-0.7.0`. Runtime source identity `f22ca3c8c77ccf8d`, checked with the Ubuntu/WSL release binary. [Revised HTML](../../docs/methods/illustrated/kqk-knight-follow-method-book.html) · [Book-first review](../review/kqk-knight-follow-method-book-review.md)

| Finding | Verification and response |
| --- | --- |
| K1 — Whose turn? | The turn convention in the opening legend agrees with all 54 diagrams. Each Black-to-move board shows blue reply arrows, and the mating boards show the position after the check. |
| K2 — Which corner? | Every marked cage has its corner in the direction from the queen towards Black on both coordinates. The following lesson tells the reader how to recover it from the current board, including after an inversion. |
| K3 — What happens next? | The guide gives the edge-preparation condition once. It now names the three continuations that return the reader to the corner check after Black replies. The preparation lesson shows the decision the reviewer met after 1.Qc8+. After 1…Kd2 the cage is ready and 2.Qc4 shrinks it. After 1…Kb3 White still needs to build and plays 2.Qc2+. Each move was checked from the same starting node through its own Black reply. |
| K4 — Colour name | Amber describes the translucent `#e68f00` fill at 45% opacity. Orange arrows still indicate White’s moves. The HTML legend and rendered boards agree. |

I replayed the reviewer's unfamiliar start through the 13-move main line and the 14-move alternative, and the reflected king detour through the five-move mate. All White moves in these lines follow the written-method model. The graph check agreed with all 37 White-arrow boards, all three Black-reply boards, both game scores and the stated measurements. Windows Chrome rendered all 54 boards at widths of 320, 390, 760 and 1060 pixels without horizontal clipping.

I also reran the reviewer’s book-derived procedure against the controller graph from all 144,508 legal starts. Across 183,204 combinations of position and stage, both allowed exactly the same White moves. None of the open boundary cases listed in the review arose.

The review assesses a reading of the book by an AI reviewer who could see the worked answers in the HTML source. It supports the conclusion that the move choices can be recovered from the text. The PDF remains frozen.
