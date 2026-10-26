# Independent implementation (first reading)

Python 3 standard library only (tested with Python 3.13.17). No chess library:
`kqk_mechanics.py` is a small KQK move generator written for this review.

| File | Role |
| --- | --- |
| `kqk_mechanics.py` | Chess legality only: moves, check, mate, stalemate, FEN. |
| `kqk_method.py` | The method: definitions, rules ZA1…M2, phase entry, continuations, labelled `InstructionGap`. |
| `play.py` | Game driver and single-position selector; reviewer's tie and Black policies. |
| `positions.py` | Hand-picked single positions with stated method memory (findings P1–P13). |
| `make_games.py` | Regenerates `games.md` and `positions.md`. |
| `trial_games.py` | 128 small local trial games (8 starts × 16 policy pairs). Not a measurement. |
| `test_mechanics.py` | Mechanics self-test. |

Run from the repository root:

```sh
cd src
python3 play.py --fen "8/8/8/4k3/8/8/8/3QK3 w - - 0 1"            # one game, rule labelled on every move
python3 play.py --fen "..." --white far --black away --md         # other policies, markdown table
python3 play.py --select "8/8/3Q4/8/8/8/8/k5K1 w - - 0 1" --mode rule:F1 --phase P3   # all candidates in one position
python3 play.py --select "..." --mode rule:F1 --phase P3 --strict-star   # (*) zero-move = gap reading
python3 make_games.py && python3 test_mechanics.py
```

`--mode` is the method memory: `start`, `proceed:P2` (entry check) or `rule:F1`
(continue at a rule without entry check). White tie policies: `first`, `last`,
`far`, `near`, `random:SEED`. Black policies: `center`, `corner`, `away`, `edge`,
`random:SEED`, `script:Kb7,Ka8|center`. Every policy captures an unprotected queen.
