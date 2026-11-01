# KQK half-board: opposition checks at the waiting stage — 2026-10-31

**Isolated experiment; not adopted.** Daniel requested measuring the checks
he marked at moves 15, 22, 29, 36 and 43 of a 47-move half-board example,
while keeping the existing diagonal tightening moves, including 19.Qd7.
Production instructions and runtime source remain unchanged.

## Candidate and result

At the waiting stage only, when the kings are a knight's move apart, try
a legal queen move onto Black's rank (rank play) or file (file play), with
exactly one square between queen and Black. Require the queen to stand on
the **opposite side of Black from our king along that checking line**.
If this supplies a move, give the check; otherwise make the existing wait.
Restart at the ordinary first phase-two rule after Black's reply.

Daniel explicitly approved the opposite-side condition for the experimental
candidate during this investigation. This does not adopt the candidate into
the method. No early mate search, new startup rule, axis switching or general
stalemate filter is introduced. All higher-priority rules and all existing
tied tightening choices remain unchanged.

| Measurement | Current baseline | Opposite-side check experiment |
| --- | ---: | ---: |
| Legal starts | 144,508 | 144,508 |
| Starts mating under every choice/reply | 144,508 | 144,508 |
| Maximum White moves | 47 | **42** |
| Mean per-start longest White-move length | 19.298059623 | **17.525175077** |

Compared by identical starting board, **105,064 starts improve**, **39,444
stay equal**, and **none get longer**. The means weight each legal start's
longest permitted game once; they are not random-game or human-play averages.

The experimental graph contains 202,356 states. The new check occurs in 288
source states, with one checking choice in each: 240 checks force every Black
reply to retreat beyond the queen's new line, and 48 are mate. In the other
2,016 waiting-rule states, the original waiting move remains in use.

The supplied starting position remains a worst case, now 42 White moves.
Black changes its defence to avoid the earlier checks; replaying only the
original Black replies would not measure the new longest game.
The [experimental example](evidence/kqk-half-wait-check-2026-10-31/opposite-results.pgn)
uses that strongest-resistance line.

## Diagonal tightening: retained, not newly required

All five marked checking variations are returned by the experimental
controller in their supplied positions. The unchanged tightening rule still
permits 19.Qd7 in the original position.

There is a presentation issue to resolve separately: the current rule also
permits **19.Qd8**, because it creates the same minimum-depth half cage.
The measured candidate retains both moves and all other tied minima. It does
not introduce a preference for an inward diagonal. Daniel was asked whether
he wants such a preference; it is not included in these results or adopted
silently. A further experiment would need an exact definition of that tie
selection and its scope.

## Why the side condition matters

The first, literal interpretation allowed either two-square queen opposition
check at the waiting stage. It fails. Start with White **Kc1/Qd2**, Black
**Kb3**, rank play:

```pgn
[SetUp "1"]
[FEN "8/8/8/8/8/1k6/3Q4/2K5 w - - 0 1"]
[Result "*"]

1. Qd3+ Ka2 *
```

The queen checks from the same side of Black as our king. Black escapes
behind the queen's line; neither half cage remains, and the held-direction
controller has no continuation. The opposite-side version supplies no new
check here and retains the ordinary waiting move.

Independent replay of the literal experiment finds only 34,436 of 144,508
starts universally mating, with 152 local failing states. Its reported
14-move maximum and mean 7.282378906 apply **only to the surviving starts**;
they are not whole-method bounds. Among its new checking choices, 576 do
not force the intended retreat. The failed literal experiment is retained
separately from the successful restricted candidate.

## Verification and identities

- Retained production base: `8ec8da9` (full identifier in each receipt).
- Unchanged production runtime source: `111d899f16384bef`.
- Exact checker/input commit for both measurements:
  `9bdd17f` (full identifier in each receipt).
- Literal experiment runtime identity: `15c3e1ff6ec8d972`.
- Opposite-side experiment runtime identity: `2ecfc7caa07013b5`.

Each experiment is reconstructed from the retained base plus its permanent
patch. At recording time it is reconstructed again into a fresh directory;
every runtime file must agree with the measured source, whose runtime identity
must agree with the executable and exported graph. The main checkout's runtime
files must still equal the base. The checker requires its inputs to match a
committed snapshot. No production file is patched.

For both experiments, the retained base graph verifier independently replays
every legal White choice, the complete set of Black replies, captures, mates,
stalemates and successor boards, and recomputes all-successor longest-line
values. A separate geometric model checks every changed-rule move set and
every retained fallback wait; it also checks the actual retreat effect of
each new check. All six supplied test positions pass, including Qd7.

The successful candidate also passes the existing path-local board-history
check for both White and Black turns, with 250 toy-DAG negative/control cases
and no third visit on any permitted path. With a zero starting half-move
clock, its 42-move maximum remains below the fifty-move threshold.

Baseline averages and pointwise comparisons come from a fresh export by the
current production executable, with its identity checked. This task does not
claim a new independent full baseline audit; the full independent chess replay
is of the two experimental graphs.

Validation used Ubuntu/WSL and separate ignored build directories. Native
Windows executable validation is not claimed. Hashes for checkers, patches,
inputs and exported graphs are SHA-256 with LF line endings; the runtime
identities above are distinct FNV digests, and Git commits are distinct again.
Neither this experiment nor Daniel's specialist conversation is evidence of
tested practical usability or publication readiness.

## Retained files and reproduction

- [Literal patch](evidence/kqk-half-wait-check-2026-10-31/variant.patch)
- [Literal results](evidence/kqk-half-wait-check-2026-10-31/literal-results.json)
- [Opposite-side patch](evidence/kqk-half-wait-check-2026-10-31/opposite-side.patch)
- [Opposite-side results](evidence/kqk-half-wait-check-2026-10-31/opposite-results.json)
- [Supplied-position checks](evidence/kqk-half-wait-check-2026-10-31/cases.json)
- [Reconstruction and verification driver](../tools/checks/kqk_half_wait_check_experiment.py)

Use the exact checker/input snapshot with the retained base runtime files.
From the repository root in Ubuntu/WSL, with Python-chess installed:

```sh
cargo build --release --bin kqk_daniel --target-dir target/wsl-tests
python3 tools/checks/kqk_half_wait_check_experiment.py --variant opposite --prepare
cargo build --release --bin kqk_daniel --manifest-path target/kqk-half-wait-check-2026-10-31/opposite/source/Cargo.toml --target-dir target/kqk-half-wait-check-2026-10-31/opposite/build
python3 tools/checks/kqk_half_wait_check_experiment.py --variant opposite --measure --output target/kqk-half-wait-check-2026-10-31/opposite/reproduced.json
```

For the literal version, omit `--variant opposite` and omit `/opposite` in the
manifest/build paths. Preparation requires a fresh reconstruction directory
and refuses to overwrite one. `--reuse` reuses an exported graph but still
runs its full independent replay. Graphs and binaries are not retained in Git;
their identities are recorded and the committed base, patches and checker
regenerate them. No historical checker pin has been relaxed.
