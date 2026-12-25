# King-Pursuit with rook cuts, 25 December 2026

Daniel adopted the complete rook-cut version of King-Pursuit, including the rules
that were proposals until then. The [playing instructions](../docs/methods/krk-king-pursuit-method.md)
state it in four phases. They replace the [rules of 15 December](drafts/krk-king-pursuit-all-starts.md).

## Result

White always takes the slowest permitted move and Black the best defence, from
all 175,168 legal starts with White to move.

| | [Rules of 15 December](https://github.com/dlbbld/krk-and-kqk/blob/7925983f260cb198996e0d5a4248144e971393a1/docs/methods/krk-king-pursuit-method.md) | Rook cuts |
| --- | ---: | ---: |
| Starts that always mate | 175,168 | 175,168 |
| Longest game, White moves | 39 | **30** |
| Mean of the longest games | 24.991939 | **19.031718** |
| Starts within 25 White moves | 77,896 (44.5%) | 142,880 (81.6%) |

The longest game is shorter from 152,412 starts, unchanged from 22,468 and one
move longer from 288. From 320 starts, 41 up to rotation and reflection, it takes
30 moves. In these games Black's king reaches the centre before a cut is possible,
and the push begins there. The [edge plan](drafts/krk-king-pursuit-edge-plan-experiment.md)
aimed at about 25 moves. That is reached from 81.6% of the starts, not from all.

## Where the rules come from

| Rules | Source | Approved |
| --- | --- | --- |
| 1.2 Escape along an existing cut | [Ka1 Rd2 against Ke1](drafts/krk-king-pursuit-general-experiment.md#escape-along-an-existing-cut) | 20 December |
| 1.3 Cut | [General cut](drafts/krk-king-pursuit-general-experiment.md#general-cut) | Both restrictions 20 December, the rule 25 December |
| 1.4 Start the push, 3.2 New cut | [Kb1 Ra1 against Kc4](drafts/krk-king-pursuit-general-experiment.md#two-opening-corrections) | Example 20 December, the general rule 25 December |
| 1.5a to c, nearest and farthest squares | [Set-up](drafts/krk-king-pursuit-general-experiment.md#set-up) | 25 December |
| 1.5d Nearest safe cage, 2.2 Tighten first, 2.9 Return on the cut | [Ka1 Rg1 against Kf2](drafts/krk-king-pursuit-general-experiment.md#nearest-safe-cage) and [Ka1 Rd1 against Ke2](drafts/krk-king-pursuit-general-experiment.md#two-opening-corrections) | 20 December |
| 1.5e Five-file cage | [Kb1 Re3 against Kd4](drafts/krk-king-pursuit-general-experiment.md#keep-the-five-file-cage) | 20 December |
| Parallel pursuit | [After 7...Ke2](drafts/krk-king-pursuit-general-experiment.md#parallel-pursuit) | 20 December |
| 2.3 Choose the side | [Ka1 Rd1 against Kc2](drafts/krk-king-pursuit-general-experiment.md#choose-the-side) | 25 December |
| 2.4 to 2.11, other cage play | [Phase E](drafts/krk-king-pursuit-edge-plan-experiment.md#daniel) and [Four files](drafts/krk-king-pursuit-general-experiment.md#four-files) | Early cut in 2.7 19 December, the rest 25 December |
| Phase four | [4.Rc8](drafts/krk-king-pursuit-rc8-experiment.md) | 25 December |
| 1.1, 1.5f, 1.6 to 1.8, 3.1, 3.3 to 3.6 | [Rules of 15 December](drafts/krk-king-pursuit-all-starts.md) | 15 December |

The [decision log](development/project-decisions.md#king-pursuit-early-rook-cut-2026-12-19)
has the dated approvals.

The [Rh1 experiment](drafts/krk-king-pursuit-rh1-experiment.md) played 1.Rh1, with our king
on a1 and Black's king on c2, from every rook square that allows it. The general cut replaced
this. The rook now goes to h1 only from d1. From e1, f1, g1 and the h-file it cuts at once,
for example with 1.Re3 from e1.

## New wording, same play

The measured [experiment](../tools/checks/krk_king_pursuit_general_experiment.py) stated its
rules in several drafts. The instructions state them once.

- Every rule is given in one board picture, with Black's king driven to the right and
  then up. The terms file push, rank push and push corner are no longer needed.
- Conditions of the experiment that never decide a move were left out or stated more simply.
  An example is that our king must stay to the right of the rook during the king walk.
- The phases are set up, cage play, push and rook in front. A parallel pursuit can lead
  from the push back to cage play, so phases no longer go forward only.

| 15 December | 1.1 | 1.2 | 1.3a–c | 1.3d | 1.4 | 1.5 | 1.6 | 2.1 | 2.2 | 2.3 | 2.4 | 2.5 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 25 December | 1.1 | 1.4 | 1.5a–c | 1.5f | 1.6 | 1.7 | 1.8 | 3.1 | 3.3 | 3.4 | 3.5 | 3.6 |

## Checks

- **Every start.** The [checker](../tools/checks/krk_king_pursuit_method.py) follows every
  permitted White move and every legal Black reply from all 175,168 starts. These are
  226,248 positions with White to move, counted once for each phase and picture. Every game
  ends in mate, and none reaches a position three times
  ([output](evidence/krk-king-pursuit-rook-cuts/check.txt)).
- **Same play as measured.** The checker and the experiment of 20 December permit the same
  White moves in all these positions
  ([script](evidence/krk-king-pursuit-rook-cuts/compare_with_experiment.py)).
- **The text alone.** Two Claude agents each wrote a program from the definitions and rules
  alone ([one](evidence/krk-king-pursuit-rook-cuts/reading-one.py),
  [two](evidence/krk-king-pursuit-rook-cuts/reading-two.py)). Both permit the same White moves
  as the checker in all these positions
  ([script](evidence/krk-king-pursuit-rook-cuts/compare_readings.py)). This is a check of the
  wording. It does not replace an independent AI review.
- **Daniel's lines.** The [tests](../tests/test_krk_king_pursuit_method.py) play the lines he
  approved in all eight orientations. They also check every example, game table, figure and
  (*) mark in the instructions.

[All comparison results](evidence/krk-king-pursuit-rook-cuts/comparisons.txt)

## Reproduce

The measured files are in commit `e1183929c49aadaeb8eb98aea9ee00c6e209fa7a`.

| File, LF bytes | SHA-256 |
| --- | --- |
| `docs/methods/krk-king-pursuit-method.md` | `0ed64dc4ae55a5bab07d6948c2e549d60ff896485696ff996e2d13c9aac98ddb` |
| `tools/checks/krk_king_pursuit_method.py` | `64199342412a37bc1a80bc5daf5fe9ff0b0ea69b7c7f9ffa69e6603804ab6e34` |
| `tests/test_krk_king_pursuit_method.py` | `1b683c5f99349ae95c4d0be9629d1e285da8f9615ccdfd000b7a57a51f61652b` |
| `decisions/evidence/krk-king-pursuit-rook-cuts/games.pgn` | `07e8bd1a948ceb582d39b6c5805d28dbc86f89856263918a4212ec7ea6abb024` |
| `decisions/evidence/krk-king-pursuit-rook-cuts/compare_with_earlier_rules.py` | `68437ca01699bc273256f864ae1fa6dd473398867ce1268d236a9e917a785aee` |
| `decisions/evidence/krk-king-pursuit-rook-cuts/compare_with_experiment.py` | `fa07b24f9bd8e4e3743172fcd1419f4505b114403681277bd399800bbda2e4dd` |
| `decisions/evidence/krk-king-pursuit-rook-cuts/compare_readings.py` | `6d96e5c490f9ec9efc51bb8c657091823e6e61fcdac96a44ce93843bfdfce515` |
| `decisions/evidence/krk-king-pursuit-rook-cuts/reading-one.py` | `9677474cacd347014f5d56d9921171a62959843851bc1410cae89a45256a27b6` |
| `decisions/evidence/krk-king-pursuit-rook-cuts/reading-two.py` | `9766220155472c5d2d34782289f8bdabfbc96bc454770a183f534d9d0b4dc12d` |

From the repository root, with Python and `python-chess`:

```sh
python tools/checks/krk_king_pursuit_method.py
python tests/test_krk_king_pursuit_method.py
cd decisions/evidence/krk-king-pursuit-rook-cuts
python compare_with_earlier_rules.py
python compare_with_experiment.py
python compare_readings.py reading-one.py reading-two.py
```
