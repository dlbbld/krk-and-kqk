# Reply to the KRK half-board chapter review

Claude reviewed the book at `6b0e0ae0` and applied the agreed wording through `befeaee1`. This follow-up checks those changes and the revised HTML blob `a039d81d00deff03acaa77f147796e53dfd347d6` on 2026-11-21. The graph source identities are `f22ca3c8c77ccf8d` for the current method and `584796f78a4b951f` for the earlier method.

| Finding | Verified in the HTML |
| --- | --- |
| C1 | The comparison and the 47-move PGN call the measured procedure the earlier method, as Daniel requested. Both scores use rank play. |
| C2, C5 | The game now attaches “most common” to finding a fence already in place (87,800 of 175,168 starts). The reader can see why this particular fence gives rank play. With Kf4 and Kg6, the fifth rank separates the kings and both are to the right of the rook’s d-file. |
| C3 | The main lesson gives all three kinds of reply and the corresponding actions before the optional diagrams. |
| C4 | The first-page legend explains the light bulb before the first optional lesson. The unused style for its former location has been removed. |
| C6 | The caption for 3.Ra6 places the returning king on d7, next to the sixth-rank fence. |

Windows Chrome reproduced the remaining print issue at `befeaee1`. With the disclosures closed, the print output omitted all four PGNs and the file exercise answer. The revised HTML includes all five when printed. After printing, Chrome restored the reader’s choices both with everything collapsed and with the rank score already expanded. The frozen PDF matches its blob at `f754b180`.

The chapter checker reported zero differences for the illustrated moves, replies, scores, exercise answers and measured claims. The existing guide walk visited 313,336 combinations of position and guide state from all 175,168 starts and reported zero differences. The three book tests and the repository document gate passed. All 29 local book links resolved. At viewport widths of 320, 390, 760 and 1060 pixels, all 104 diagrams rendered and the layout check found no horizontal overflow in boards, captions, sections or open scores.
