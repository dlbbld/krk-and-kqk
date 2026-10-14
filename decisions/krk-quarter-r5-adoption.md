# Quarter-board: simplified R5 and response to review13

Adopted at Daniel's request on 2026-10-13, after a review found that R5's
king-distance comparison never discriminates. Current source
**`5c6e77a8ebaa041a`**.

R5 Approach now says:

> Move our king orthogonally to a square that guards the rook - Then after
> any Black move, continue with R1.

The runtime directly retains those guarded orthogonal king steps after R1–R4
fail. It no longer computes a nearer shrink target or compares target distances.
R3 and R4 keep their visual target instructions. The minimum-Manhattan alternative
remains research and was not adopted.

## Review13 details addressed

| Finding | Response |
| --- | --- |
| R13-2, forced ordinary moves | The phase-three explanation says that phases three to five offer one move per rule except R5's two choices. The scope excludes phase zero's mating task. |
| R13-3, equal R5 target distances | Adopt the stronger guarded orthogonal-step wording, verified to reproduce both existing choices in all 1,600 R5 positions. Keep the equal-distance geometry in the explanation. |
| R13-4, B4 presupposes a shared line | The phase-two explanation states only: "When B4 is reached, our king and rook share a rank or file." Remove the further geometric explanation there; add no condition to the bare B4 instruction and no claim of triviality. |
| R13-1 and R13-5 | Retain the already verified whole-task mating allowance, guarded cage definition and non-crossing minimum R1. Their behavior and measured costs are unchanged. |

## Verification

The [independent checker](../tools/checks/krk_quarter_r5_adoption_check.py) derives R5 directly
from the new wording and compares every White choice, complete Black reply and
remembered successor with the production graph. It recomputes all longest-line
values and phase bounds and verifies the one-move/two-move claims for every
reachable rule in phases three to five.

All **175,168 legal starts** still mate under every permitted continuation.
The maximum is **36 White moves**, mean longest line **24.956658750**, and
phase-three maximum **30**. The graph retains **180,048 states, 528,616 White
choices and 2,603,496 Black-reply/terminal edges**. R2 restoration is unique
in all **1,392** applicable states.

Separately, the new graph was compared record by record with the preserved
source-2fc49d89230d477f graph. All **2,783,545 non-source records** are identical
after replacing only the R5 title. Every root, position, remembered state,
White move, Black reply, successor and mating bound is unchanged.
The [retained results](evidence/krk-quarter-r5-adoption-results.json) record the final
source, executable, instructions, model and checker identities.

All **60 Rust tests pass under Ubuntu/WSL**, including guarded orthogonal R5
fixtures in all eight board symmetries. Formatting and native Windows Clippy
compilation pass. Release compilation and graph execution use the approved
`target/wsl-tests` directory. New native Windows executable execution is not
claimed; Windows security settings remain unchanged.

## Reproduction

With a usable native release executable:

```text
python ../tools/checks/krk_quarter_r5_adoption_check.py
```

For Ubuntu/WSL, from the repository's Linux path:

```sh
cargo build --release --bins --offline --target-dir target/wsl-tests
cargo test --offline --target-dir target/wsl-tests
python3 -c "import sys; from pathlib import Path; sys.path[:0] = ['tools', 'review']; import method_tools; method_tools.executable = lambda method: Path('target/wsl-tests/release/krk_daniel').resolve(); import krk_quarter_r5_adoption_check as check; check.main()"
```

The source-2fc49d89230d477f graph is historical comparison evidence. To repeat
that comparison, export it from commit 3a06eab separately; do not replace the
new graph or present review13's older identity as the current candidate.
This is development adoption and technical verification, not a completed
publication-gate review or observed human usability evidence.
