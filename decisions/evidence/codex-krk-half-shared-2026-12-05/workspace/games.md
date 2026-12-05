# Five local games

Each row gives the position and selector memory **before** White moves, followed by White's SAN, its selecting rule and step if numbered, and Black's reply. The start memory `('phase', 0)` means start with the phase entry checks. `('phase', 2)` means proceed to phase two and select a direction. A `rule` memory resumes checking at that rule, and a `step` memory resumes a manoeuvre. Each final move labelled mate was verified as checkmate.

## 1. Rare corner start and stalemate risk

Black played the available replies `Kb8` and `Ka8`. The legal but unselected `1.Rb5` would stalemate immediately. The rook would cover b8 along the b-file and the white king would cover a7 and b7. The prescribed `1.Rc4` leaves b8 open.

| White move | FEN | Memory | White | Rule and step | Black |
| --- | --- | --- | --- | --- | --- |
| 1 | `k7/8/K7/8/1R6/8/8/8 w - - 0 1` | `('phase', 0)` | Rc4 | 0.1 step 1 | Kb8 |
| 2 | `1k6/8/K7/8/2R5/8/8/8 w - - 2 2` | `('step', '0.1', 2)` | Rc3 | 0.1 step 2 | Ka8 |
| 3 | `k7/8/K7/8/8/2R5/8/8 w - - 4 3` | `('step', '0.1', 3)` | Rc8# | 0.1 step 3 | — |

## 2. Edge to corner to file cage

White chose `Ra4` from `Rb8`, `Ra4` and `Rb1`, then `Ra1` from `Ra8` and `Ra1`. I chose `Kg4` to keep the white king blocking the rook's route to a cage and `Kh5` to take Black to the h-file. Thereafter Black chose the destination farthest inward, measured by distance to the nearest edge, then the one closest to the rook by king-move distance, then UCI order if tied.

After `4.Ke5 Kh3`, the approach square is f4. White reaches it with `5.Kf4`. The reply `5...Kh2` changes it to f3, but 2.F3 has priority. After `6...Kh3` the square is f4 again, and White is already there, so 2.F7 supplies `7.Rg7`. Black's `7...Kh4` creates opposition and the next White move switches to 2.F4.

| White move | FEN | Memory | White | Rule | Black |
| --- | --- | --- | --- | --- | --- |
| 1 | `8/8/8/8/1R1K1k2/8/8/8 w - - 0 1` | `('phase', 0)` | Ra4 | 1.2 | Kg4 |
| 2 | `8/8/8/8/R2K2k1/8/8/8 w - - 2 2` | `('rule', '1.1')` | Ra1 | 1.3 | Kh5 |
| 3 | `8/8/8/7k/3K4/8/8/R7 w - - 4 3` | `('rule', '1.1')` | Rg1 | 1.1 | Kh4 |
| 4 | `8/8/8/8/3K3k/8/8/6R1 w - - 6 4` | `('phase', 2)` | Ke5 | 2.F6 | Kh3 |
| 5 | `8/8/8/4K3/8/7k/8/6R1 w - - 8 5` | `('rule', '2.F1')` | Kf4 | 2.F6 | Kh2 |
| 6 | `8/8/8/8/5K2/8/7k/6R1 w - - 10 6` | `('rule', '2.F1')` | Rg8 | 2.F3 | Kh3 |
| 7 | `6R1/8/8/8/5K2/7k/8/8 w - - 12 7` | `('rule', '2.F1')` | Rg7 | 2.F7 | Kh4 |
| 8 | `8/6R1/8/8/5K1k/8/8/8 w - - 14 8` | `('rule', '2.F1')` | Rh7# | 2.F4 | — |

## 3. Unequal cage choices and the longest defence in these games

Rule 1.1 permits both `Ra6` (depth 3) and `Rd1` (depth 5). I chose the former. Black chose the legal destination farthest from White's king by king-move distance, then farthest from the nearest edge, then closest to the rook, then first in UCI order. This defence took twelve White moves in this line.

| White move | FEN | Memory | White | Rule | Black |
| --- | --- | --- | --- | --- | --- |
| 1 | `8/4k3/8/8/8/8/1K6/R7 w - - 0 1` | `('phase', 0)` | Ra6 | 1.1 | Kd8 |
| 2 | `3k4/8/R7/8/8/8/1K6/8 w - - 2 2` | `('phase', 2)` | Ra7 | 2.R1 | Kc8 |
| 3 | `2k5/R7/8/8/8/8/1K6/8 w - - 4 3` | `('rule', '2.R1')` | Kc3 | 2.R6 | Kb8 |
| 4 | `1k6/R7/8/8/8/2K5/8/8 w - - 6 4` | `('rule', '2.R1')` | Rh7 | 2.R3 | Kc8 |
| 5 | `2k5/7R/8/8/8/2K5/8/8 w - - 8 5` | `('rule', '2.R1')` | Kd4 | 2.R6 | Kd8 |
| 6 | `3k4/7R/8/8/3K4/8/8/8 w - - 10 6` | `('rule', '2.R1')` | Ke5 | 2.R6 | Ke8 |
| 7 | `4k3/7R/8/4K3/8/8/8/8 w - - 12 7` | `('rule', '2.R1')` | Kd6 | 2.R6 | Kf8 |
| 8 | `5k2/7R/3K4/8/8/8/8/8 w - - 14 8` | `('rule', '2.R1')` | Ke6 | 2.R6 | Kg8 |
| 9 | `6k1/7R/4K3/8/8/8/8/8 w - - 16 9` | `('rule', '2.R1')` | Ra7 | 2.R3 | Kh8 |
| 10 | `7k/R7/4K3/8/8/8/8/8 w - - 18 10` | `('rule', '2.R1')` | Kf6 | 2.R6 | Kg8 |
| 11 | `6k1/R7/5K2/8/8/8/8/8 w - - 20 11` | `('rule', '2.R1')` | Rb7 | 2.R7 | Kf8 |
| 12 | `5k2/1R6/5K2/8/8/8/8/8 w - - 22 12` | `('rule', '2.R1')` | Rb8# | 2.R4 | — |

## 4. Rank trap after Black crosses the checking line

I chose `Ka5` to make the rank cage disappear. Black's next reply, `Ka4`, was forced. Rank play remains the playing direction. The final line of check is a file because the trap manoeuvre explicitly uses it.

| White move | FEN | Memory | White | Rule and step | Black |
| --- | --- | --- | --- | --- | --- |
| 1 | `8/8/1k6/7R/2K5/8/8/8 w - - 0 1` | `('phase', 0)` | Rh6+ | 2.R5 | Ka5 |
| 2 | `8/8/7R/k7/2K5/8/8/8 w - - 2 2` | `('step', '2.R5', 1)` | Rg6 | 2.R5 step 1 | Ka4 |
| 3 | `8/8/6R1/8/k1K5/8/8/8 w - - 4 3` | `('step', '2.R5', 2)` | Ra6# | 2.R5 step 2 | — |

## 5. Corner to corner and a chase down the a-file

The white king blocks the rook on the eighth rank. The rook starts in a corner and 1.4 applies. Black again used the priorities in game 3, taking the king down the a-file before the rook waits and Black enters opposition.

| White move | FEN | Memory | White | Rule | Black |
| --- | --- | --- | --- | --- | --- |
| 1 | `k1K4R/8/8/8/8/8/8/8 w - - 0 1` | `('phase', 0)` | Rh1 | 1.4 | Ka7 |
| 2 | `2K5/k7/8/8/8/8/8/7R w - - 2 2` | `('rule', '1.1')` | Rb1 | 1.1 | Ka6 |
| 3 | `2K5/8/k7/8/8/8/8/1R6 w - - 4 3` | `('phase', 2)` | Kc7 | 2.F6 | Ka5 |
| 4 | `8/2K5/8/k7/8/8/8/1R6 w - - 6 4` | `('rule', '2.F1')` | Kc6 | 2.F6 | Ka4 |
| 5 | `8/8/2K5/8/k7/8/8/1R6 w - - 8 5` | `('rule', '2.F1')` | Kc5 | 2.F6 | Ka3 |
| 6 | `8/8/8/2K5/8/k7/8/1R6 w - - 10 6` | `('rule', '2.F1')` | Kc4 | 2.F6 | Ka2 |
| 7 | `8/8/8/8/2K5/8/k7/1R6 w - - 12 7` | `('rule', '2.F1')` | Rb8 | 2.F3 | Ka1 |
| 8 | `1R6/8/8/8/2K5/8/8/k7 w - - 14 8` | `('rule', '2.F1')` | Kc3 | 2.F6 | Ka2 |
| 9 | `1R6/8/8/8/8/2K5/k7/8 w - - 16 9` | `('rule', '2.F1')` | Rb7 | 2.F7 | Ka3 |
| 10 | `8/1R6/8/8/8/k1K5/8/8 w - - 18 10` | `('rule', '2.F1')` | Ra7# | 2.F4 | — |

All five lines ended in checkmate. On these lines, every `reply` move had a Black reply, every prescribed mate was mate, and phase one's exits left half cages. Each selected starred rule supplied one move within its chosen direction. These checks concern these lines only.
