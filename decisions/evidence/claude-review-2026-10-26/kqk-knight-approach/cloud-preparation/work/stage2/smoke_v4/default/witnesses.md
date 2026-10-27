# Witness lines (default)

One shortest-discovered example per category and rule. Full lists: findings/*.jsonl.

## DEEP RED — C1

> **C1 Build a queen quarter cage.** If a queen move to a square guarded by our king or a square not attacked by the black king can build a queen quarter cage, play it - Then after any Black move, proceed to phase two.

| ply | FEN before move | memory | rule | move | note |
| --- | --- | --- | --- | --- | --- |
| 0 | `1Q6/8/8/8/8/K7/8/k7 w - - 0 1` | phase=P1; next=continue with C1 (no entry check) | C1 | (end of witness) |  |

## K1 with queen already at knight distance — K1

> **K1 Bring the queen to knight distance.** If the queen can reach knight distance while keeping a queen quarter cage with the same corner, play it - Then after any Black move, proceed to phase three.

| ply | FEN before move | memory | rule | move | note |
| --- | --- | --- | --- | --- | --- |
| 0 | `8/8/8/8/8/5K2/6Q1/4k3 w - - 0 1` | phase=P2; next=continue with K1 (no entry check) | K3 | (end of witness) |  |

## exit state not met — P2

| ply | FEN before move | memory | rule | move | note |
| --- | --- | --- | --- | --- | --- |
| 0 | `8/8/8/8/8/5K2/6Q1/4k3 w - - 0 1` | phase=P2; next=continue with K1 (no entry check) | K3 | Qd2+ |  |
| 1 | `8/8/8/8/8/5K2/3Q4/4k3 b - - 1 1` | phase=P2; after K3: pending=continue with M1 (no entry check) |  | (end of witness) |  |

## instruction gap — K1..K3

| ply | FEN before move | memory | rule | move | note |
| --- | --- | --- | --- | --- | --- |
| 0 | `8/8/8/4Q3/5K2/3k4/8/8 w - - 0 1` | phase=P2; next=continue with K1 (no entry check) | K1..K3 | (end of witness) | INSTRUCTION-GAP [K1..K3] no rule of P2 supplied a candidate (FEN 8/8/8/4Q3/5K2/3k4/8/8 w - - 0 1) |

## instruction gap — M1

> **M1 Reach the support mating square.** If our king is not on the support mating square, move it to an available square outside the queen quarter cage with the smallest king distance to the support mating square - Then after any Black move, continue with M1.

| ply | FEN before move | memory | rule | move | note |
| --- | --- | --- | --- | --- | --- |
| 0 | `8/8/8/8/8/5K2/6Q1/4k3 w - - 0 1` | phase=P2; next=continue with K1 (no entry check) | K3 | Qd2+ |  |
| 1 | `8/8/8/8/8/5K2/3Q4/4k3 b - - 1 1` | phase=P2; after K3: pending=continue with M1 (no entry check) |  | Kf1 | FINDING: left P2 without its exit state ('the final cage, or a cage in which our last move put the queen at knight distance') |
| 2 | `8/8/8/8/8/5K2/3Q4/5k2 w - - 2 2` | phase=P2; next=continue with M1 (no entry check) | M1 | (end of witness) | INSTRUCTION-GAP [M1] no final cage, so the support mating square is undefined (FEN 8/8/8/8/8/5K2/3Q4/5k2 w - - 0 1) |

## memory cycle — (Black node)

Line to a node on a memory cycle, then the cycle twice (third occurrence of the board with the same method memory).

| ply | FEN before move | memory | rule | move | note |
| --- | --- | --- | --- | --- | --- |
| 0 | `8/8/6Q1/8/8/7K/8/k7 w - - 0 1` | phase=P3; next=continue with F1 (no entry check) | F4 | Kh2 |  |
| 1 | `8/8/6Q1/8/8/8/7K/k7 b - - 1 1` | phase=P3; after F4: pending=continue with F1 (no entry check) |  | Ka2 |  |
| 2 | `8/8/6Q1/8/8/8/k6K/8 w - - 2 2` | phase=P3; next=continue with F1 (no entry check) | F4 | Kh1 |  |
| 3 | `8/8/6Q1/8/8/8/k7/7K b - - 3 2` | phase=P3; after F4: pending=continue with F1 (no entry check) |  | Ka1 |  |
| 4 | `8/8/6Q1/8/8/8/8/k6K w - - 4 3` | phase=P3; next=continue with F1 (no entry check) | F4 | Kh2 |  |
| 5 | `8/8/6Q1/8/8/8/7K/k7 b - - 5 3` | phase=P3; after F4: pending=continue with F1 (no entry check) |  | Ka2 |  |
| 6 | `8/8/6Q1/8/8/8/k6K/8 w - - 6 4` | phase=P3; next=continue with F1 (no entry check) | F4 | Kh1 |  |
| 7 | `8/8/6Q1/8/8/8/k7/7K b - - 7 4` | phase=P3; after F4: pending=continue with F1 (no entry check) |  | Ka1 |  |
| 8 | `8/8/6Q1/8/8/8/8/k6K w - - 8 5` | phase=P3; next=continue with F1 (no entry check) | F4 | Kh2 |  |
| 9 | `8/8/6Q1/8/8/8/7K/k7 b - - 9 5` | phase=P3; after F4: pending=continue with F1 (no entry check) |  | (end of witness) |  |

## memory cycle — F4

> **F4 King march.** Move our king to any square outside the queen quarter cage - Then after any Black move, continue with F1.

Line to a node on a memory cycle, then the cycle twice (third occurrence of the board with the same method memory).

| ply | FEN before move | memory | rule | move | note |
| --- | --- | --- | --- | --- | --- |
| 0 | `8/8/6Q1/8/8/7K/8/k7 w - - 0 1` | phase=P3; next=continue with F1 (no entry check) | F4 | Kh2 |  |
| 1 | `8/8/6Q1/8/8/8/7K/k7 b - - 1 1` | phase=P3; after F4: pending=continue with F1 (no entry check) |  | Ka2 |  |
| 2 | `8/8/6Q1/8/8/8/k6K/8 w - - 2 2` | phase=P3; next=continue with F1 (no entry check) | F4 | Kh3 |  |
| 3 | `8/8/6Q1/8/8/7K/k7/8 b - - 3 2` | phase=P3; after F4: pending=continue with F1 (no entry check) |  | Ka1 |  |
| 4 | `8/8/6Q1/8/8/7K/8/k7 w - - 4 3` | phase=P3; next=continue with F1 (no entry check) | F4 | Kh2 |  |
| 5 | `8/8/6Q1/8/8/8/7K/k7 b - - 5 3` | phase=P3; after F4: pending=continue with F1 (no entry check) |  | Ka2 |  |
| 6 | `8/8/6Q1/8/8/8/k6K/8 w - - 6 4` | phase=P3; next=continue with F1 (no entry check) | F4 | Kh3 |  |
| 7 | `8/8/6Q1/8/8/7K/k7/8 b - - 7 4` | phase=P3; after F4: pending=continue with F1 (no entry check) |  | Ka1 |  |
| 8 | `8/8/6Q1/8/8/7K/8/k7 w - - 8 5` | phase=P3; next=continue with F1 (no entry check) | F4 | (end of witness) | (*) rule F1 supplies 0 moves (none) in 8/8/6Q1/8/8/7K/8/k7 w - - 0 1 |

## one-move claim — F1

> **F1 Corner finish.** * If Black is in a corner, move the queen to a cage lock square of that corner - Then after any Black move, continue with M1.

| ply | FEN before move | memory | rule | move | note |
| --- | --- | --- | --- | --- | --- |
| 0 | `8/8/6Q1/8/8/7K/8/k7 w - - 0 1` | phase=P3; next=continue with F1 (no entry check) | F4 | (end of witness) | (*) rule F1 supplies 0 moves (none) in 8/8/6Q1/8/8/7K/8/k7 w - - 0 1 |

## queen lost — K3

> **K3 Create the final cage.** * There is a one-line cage: move the queen to its cage lock square - Then after any Black move, continue with M1.

| ply | FEN before move | memory | rule | move | note |
| --- | --- | --- | --- | --- | --- |
| 0 | `8/8/8/8/8/5K2/6Q1/4k3 w - - 0 1` | phase=P2; next=continue with K1 (no entry check) | K3 | Qd2+ |  |
| 1 | `8/8/8/8/8/5K2/3Q4/4k3 b - - 1 1` | phase=P2; after K3: pending=continue with M1 (no entry check) |  | (end of witness) |  |
