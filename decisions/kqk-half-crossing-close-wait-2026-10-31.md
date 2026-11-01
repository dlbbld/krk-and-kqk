# KQK half-board: crossing 2.R2 and close 2.R6 wait — 2026-10-31

**Adopted for now.** Daniel proposed two queen-move changes for rank play,
with file play by analogy, asked for them to be measured, and then agreed to
adopt the measured version, including the corner exclusion below. He intends
to revise it further: he does not want the queen to run to the far edge in
the waiting positions that still use the ordinary wait.

## Rules

- **2.R2 Tightening square attacked.** Instead of moving to the edge file
  farthest from Black, the queen moves along its rank across the black king's
  file to the square at knight distance from Black. With Kb3/Qa4 against Kb6
  it plays **Qc4** instead of Qh4.
- **2.R6 Wait.** If the black king's file lies between the queen's file and
  our king's file, or our king's file lies between the queen's file and the
  black king's file, the queen moves along its rank to the file next to the
  black king's file on our king's side. Otherwise the previous wait remains.
  With Kd3/Qa4 against Kc5, and against Ke5, it plays **Qd4+**.
- File play (2.F2, 2.F6) is the same with ranks and files exchanged.

Daniel's claim that 2.R2 applies only with the queen on an edge file holds:
in all 960 reached 2.R2 states (and 960 2.F2 states) of the previous method,
the queen is on an edge line and Black is at knight distance. In every
reached state using the new wait, our king stands on the king approach
square, so the new square is directly in front of our king and guarded.

## Corner exclusion (method correction, approved)

As first described, the new wait fails: **111,364 starts** no longer mate
under every choice and reply (the wait change alone: 112,148). All failures
lead to eight stalemate positions, for example:

> Kc6/Qe7 against Kb8: the new wait plays Qc7+ Ka8, and 2.R5 then plays
> Kb6, stalemate.

Correction, approved by Daniel: do not use the new wait square if it is a
knight's move from a corner and Black's king is at king distance one from
that corner, the same exclusion that begins 1.1. The ordinary wait (here
Qh7) is played instead. This applies in 176 of the 2,304 reached waiting
states; the new wait is played in 1,872, and the ordinary wait remains in
the 256 states where neither king's file lies between.

## Results

| Variant | All starts mate | Maximum | Mean per-start longest | Shorter / same / longer |
| --- | --- | ---: | ---: | --- |
| Previous method (`4721a160ffab214f`) | yes | 47 | 19.298059623 | — |
| 2.R2 change only | yes | 45 | 18.767791403 | 25,596 / 118,912 / 0 |
| 2.R6 change with correction only | yes | 39 | 16.838957013 | 88,220 / 56,288 / 0 |
| **Both, adopted** | **yes** | **37** | **16.455365793** | **89,292 / 55,216 / 0** |

Compared by starting board against the previous production graph; means
weight each legal start's longest permitted game once. The
[longest game](evidence/kqk-half-crossing-close-wait-2026-10-31/longest.pgn)
starts from `8/8/8/8/8/7Q/2k5/K7 w - - 0 1`.

## Verification

Measured in Ubuntu/WSL on reconstructed trees: base commit
`00e6e2a5f857c87898ef67b50612bb36942d30c9` plus the retained patches in
[the evidence folder](evidence/kqk-half-crossing-close-wait-2026-10-31/)
([results](evidence/kqk-half-crossing-close-wait-2026-10-31/results.json)).
For each working variant, `tools/method_graph.py` replayed every permitted
White move and every legal Black reply with python-chess, recomputed every
longest-line value and confirmed the graph's source identity against that
variant's source. The both-turn board-history check found no path with a
third visit of the same board.

The adopted controller (runtime identity `759a2cbaa5d49618`) omits two
conditions of the measured patch (`4d799841ef919043`) that never apply in
reached states: a guarded-or-unattacked check on the new wait square and a
check that the queen is not already on its file. Its exported graph is
byte-identical to the measured graph apart from the source header line, so
the measurements above apply to it unchanged.

Also run on the adopted tree: `cargo test --all-targets`, `cargo clippy
--all-targets -- -D warnings`, `cargo fmt --check`, `rule_form_check.py`,
`doc_gates.py` and `illustrated_guides_check.py`. The illustrated guides
cover KRK and Knight Push, which do not use the KQK half-board; their
provenance check now also accepts exactly the hashed `play_cage` body change,
with negative controls. The full `live_checks.py` run was not repeated for the
adopted tree, because its graph is identical to the measured one.

These are computational checks, not evidence of human usability or an
independent instruction-only review.

## Follow-up: one file further instead of the edge (adopted)

Later on 2026-10-31 Daniel asked that the queen not run away when the corner
exclusion applies: with Kc6/Qe7 against Kb8, play **Qd7** instead of Qh7.
2.R6/2.F6 now use the next file (rank) beyond the excluded square, unless the
queen already stands there.

Of the 176 corner-excluded waiting states, 144 now use the square one file
further; it is always legal, safe and not stalemate. In the other 32 the queen
already stands there (for example Kc3/Qd2 against Kb1), and the edge wait
(Qh2) remains, as it does in the 256 states where neither king's file lies
between.

| Check | Before | After |
| --- | ---: | ---: |
| Starts mating under every choice and reply | 144,508 | 144,508 |
| Maximum White moves | 37 | 37 |
| Mean per-start longest game | 16.455365793 | 16.448833283 |
| Starts shorter / same / longer | — | 304 / 144,204 / 0 |

Measured on base `5d2ca59` plus
[one-file-further.patch](evidence/kqk-half-crossing-close-wait-2026-10-31/one-file-further.patch)
(runtime identity `c0466ff81e66a3c9`): independent python-chess replay of
every choice and reply, both-turn board history with no third visit, and a
start-by-start comparison ([results](evidence/kqk-half-crossing-close-wait-2026-10-31/results.json),
key `one_file_further`). The adopted source is the same code after rustfmt
(`ccfbdd7a701d2a61`); its exported graph is identical apart from the source
header. Rust tests, clippy, fmt, the rule-form check and the illustrated-guides
check pass on the adopted tree.
