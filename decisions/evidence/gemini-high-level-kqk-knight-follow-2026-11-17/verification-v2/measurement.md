# Measurement Report: KQK Knight Follow

## 1. Summary Indicators

| Indicator | Result |
| --- | --- |
| Legal starting positions examined | 100 |
| Starts that mate under every choice and reply | 100 |
| Maximum L(s) |  |
| Mean L(s), each start weighted once, to nine decimals |  |
| States reached (board together with remembered state) | 1177 |
| Failure types and number of affected starts | 0 |
| Instruction-gap results, rules and affected starts | 0 |
| Rules marked as one-move rules that gave no move or several | 0 |
| Moves that end the game under a rule whose text requires a Black reply and a continuation | 0 |
| Threefold repetition possible? | No |
| Exhaustive run complete? | No |

## 2. Witnesses

No failure, gap, or anomaly witnesses recorded.

## 3. Longest Mating Line

- **Starting FEN:** `8/8/8/8/2k5/8/8/K2Q4 w - - 0 1`
- **Max Length L(s):** 1
- **Complete Replayable Line:** `d1f3`

## 4. Reproduction Commands

```bash
python3 /work/controls_v2.py
python3 /work/measure_v2.py --full-run
```
