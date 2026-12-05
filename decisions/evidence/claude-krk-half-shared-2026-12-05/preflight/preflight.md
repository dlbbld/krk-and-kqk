# KRK half-board review preflight, 2026-12-05

Repository `dlbbld/krk-and-kqk`, branch `codex/post-0.8.0`.
Fetched and verified remote commit `d10c686dd9c6eecfe97698f1930fc01ef740e329`.
The packet records runtime source identity `443117dacc17f82e`.

Requested reviewer is Anthropic Claude Code with Claude Opus 5.5 at high effort.
The Windows desktop bundle supplies Claude Code CLI `2.1.330`. Its help lists
`--model` and `--effort high`. The preflight authentication check reported
`Not logged in`. The coordinator started the Claude subscription login flow.
Effective model and effort are pending an authenticated preflight. No review
prompt has been sent and no substitute has been selected.

Generated with `python tools/prepare_independent_review.py --method krk-half
--date 2026-12-05 --ref d10c686dd9c6eecfe97698f1930fc01ef740e329 --output
target/claude-krk-half-2026-12-05`. The manifest SHA-256 is
`ea989e45dc72abcc0458cf312710e6e40c801a565a54592f30056a0def2983fc`.
Only the three stage-one ZIP entries were extracted into the separate Windows
reviewer directory. Each extracted file matched its manifest hash.

| Program | SHA-256 of Git blob, LF |
| --- | --- |
| `review_checker.py` | `f379ab58556ea259924e435280ce9874f08f48a9d75bed2b72c2b7680b7b561c` |
| `review_paired_compare.py` | `e922cffd327295e574f919f2e9aa721052d2ede8cc906f4851dba963fdc07ba7` |
| `review_board_compare.py` | `c676155828a31141bcd5f5c5be592fc0ed12808f38156398f7ed9fe22c93f504` |

The first two match the reciprocal audit of commit `784165da`. The third
has only docstring changes since the audited implementation under its former
name. `controls.log` records 77 tests and 10 subtests passing for the shared
checker and document gates. `review-controls.log` records 73 tests and 16
subtests passing for the shared checker and review materials. Ubuntu WSL ran
the controls with Python 3.14 and chess 1.11.2. A Bubblewrap smoke test ran
Python with chess in a read-only runtime with no Windows drive or home
directory mounts and only a loopback interface.
