# Measurement Report: KQK Knight Follow

## 1. Summary Indicators

| Indicator | Result |
| --- | --- |
| Legal starting positions examined | 144508 |
| Starts that mate under every choice and reply | 144508 |
| Maximum L(s) | 32 |
| Mean L(s), each start weighted once, to nine decimals | 14.725080964 |
| States reached (board together with remembered state) | 270392 |
| Failure types and number of affected starts | 0 |
| Instruction-gap results, rules and affected starts | 0 |
| Rules marked as one-move rules that gave no move or several | 0 |
| Moves that end the game under a rule whose text requires a Black reply and a continuation | 0 |
| Threefold repetition possible? | No |
| Exhaustive run complete? | Yes |
| Cache boundary evictions | 15 |

## 2. Witnesses

No failure, gap, or anomaly witnesses recorded.

## 3. Longest Mating Line

- **Starting FEN:** `8/8/8/8/8/7Q/2k5/K7 w - - 0 1`
- **Max Length L(s):** 32
- **Complete Replayable Line:** `h3h8 c2d3 h8h2 d3e3 h2g2 e3f4 g2h3 f4e5 h3f3 e5d4 f3e2 d4c3 a1b1 c3d4 e2f3 d4e5 f3g4 e5f6 g4h5 f6e7 h5f5 e7d6 f5e4 d6c5 e4d3 c5b4 d3c2 b4a3 b1c1 a3b4 c2d3 b4c5 d3e4 c5d6 e4f5 d6e7 f5g6 e7d8 g6e6 d8c7 e6d5 c7c8 d5d6 c8b7 d6c5 b7b8 c5c6 b8a7 c6b5 a7a8 c1c2 a8a7 c2c3 a7a8 c3c4 a8a7 c4c5 a7a8 c5c6 a8a7 c6c7 a7a8 b5b7`

## 4. Reproduction Commands

```bash
python3 /work/controls_v4.py
python3 /work/measure_v4.py --full-run
```
