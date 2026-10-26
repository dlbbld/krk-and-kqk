# Witness lines (strict-star)

One shortest-discovered example per category and rule. Full lists: findings/*.jsonl.

## K1 with queen already at knight distance — K1

> **K1 Bring the queen to knight distance.** If the queen can reach knight distance while keeping a queen quarter cage with the same corner, play it - Then after any Black move, proceed to phase three.

| ply | FEN before move | memory | rule | move | note |
| --- | --- | --- | --- | --- | --- |
| 0 | `8/8/8/8/6k1/8/8/KQ6 w - - 0 1` | phase=-; next=start of method | K2 | Qd3 |  |
| 1 | `8/8/8/8/6k1/3Q4/8/K7 b - - 1 1` | phase=P2; after K2: pending=continue with K1 (no entry check) |  | Kf4 |  |
| 2 | `8/8/8/8/5k2/3Q4/8/K7 w - - 2 2` | phase=P2; next=continue with K1 (no entry check) | K1 | (end of witness) |  |
