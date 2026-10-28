# KRK half-board: phase-one startup alternatives — 2026-10-28

Research requested by Daniel; **neither alternative is adopted**.
Base: `c65ce4dac2c7c1405ae5d0000c984951100cc3c0`, production runtime
identity `1785c5ee1ee72bd7`. Checker:
`53c674d0eb8a7ec6e0c27d0ac2295a30f661388b`.

Daniel proposed removing phase zero A/B and either excluding stalemates in
B1 and B2, or inserting a first phase-one rule, provisionally B0. He clarified
B0's action as reaching the opposite empty edge line: Ka3/Rb5 against Ka1
plays Rh5, then after Black replies continues with ordinary B1. This is not
the old sequence's one-line first move Rc5.

## Technical assessment

| Isolated variant | Universally mating / legal starts | Maximum White moves |
| --- | --- | --- |
| Delete phase zero without replacement | 175,120 / 175,168 | Undefined over all starts; successful cohort maximum 47 |
| B1/B2 local stalemate exclusions | 175,168 / 175,168 | 47 |
| B0 to the opposite empty edge line | 175,168 / 175,168 | 47 |
| Local exclusions plus optional optimization | 175,168 / 175,168 | 31 |
| B0 plus optional optimization | 175,168 / 175,168 | 31 |

Complete independent chess replay checks every exported White choice, Black
reply and mating value. Both successful alternatives pass both-turn board
history checks, with zero third visits and 250 controls. All their terminal
choices are the existing FR4/FF4 mates; no new immediate-mate continuation
or guard in B3/B4 is required.

The local exclusions remove stalemate-producing destinations in B1 **before**
minimum-depth selection, and in B2 before deciding its availability. Other
rules and their continuations are unchanged. Simply deleting phase zero
allows 48 B1 stalemates. In Daniel's Ka3/Rb5/Ka1 example, Rb2 stalemates;
after excluding it, B2 must also exclude Rb8. Rh5 is safe.

The B0 experiment keeps phase one's existing no-half-cage entry. It uses the
old special-position condition within that phase and moves directly to the
opposite empty edge. B0 continues at B1 without a new phase-entry check;
B2/B3/B4 restart at B0. Both variants of the method have 48 reached B0
states/reply edges, with the prescribed reflected edge move and a unique
Black reply. The next White rule is always B1, which creates the cage.
Across every permitted path B0 is used at most once. No extra remembered
"already done B0" flag or further exclusion is necessary.

The core mean per-start longest line is 21.986024844720497 with the local
exclusions and 21.984654731457802 with B0. These are equally weighted
worst-continuation averages, not human-play averages. Existing special
three-move finishes are replaced by ordinary play; the overall maxima stay
unchanged. The half-move clock starts at zero.

## Playing assessment

Prefer B0: it gives a positive, visible preparatory action, followed by normal
cage-building, instead of adding stalemate rejection to two candidate searches.
It also removes the memorized three-rook-move finish. This is a usability
prediction, not a human-practice result. The special geometry still needs
recognition; putting it in phase one does not erase that condition. The benefit
is that it belongs only to cage-building and disappears once the cage exists.

For eventual renumbering, provisional B0 becomes B1 and old B1–B4 become
B2–B5. The new special rule would continue with new B2, while new B3–B5
restart at new B1. No renumbering or adopted instruction change was made.

## Exact experiments

[Receipts, logs and patches](evidence/krk-half-phase-one-options-2026-10-28/manifest.json)
identify each retained artifact. Runtime identities are `a40ea613b8653c29`
(deletion only), `737c33b7db8c1869` (local guards), and `6e1e1efc01ec8f03`
(B0). The [committed checker](../tools/checks/krk_half_phase_one_startup_check.py)
reconstructs each isolated tree from the retained base, verifies every runtime
file, independently applies its retained patch, and requires the resulting
source identity to match the measured executable. Checker hashes normalize
CRLF to LF; patches and receipts retain exact LF bytes.

Run the checker's `--prepare` in a fresh checkout, build each generated
`target/krk-half-phase-one-options/<variant>/Cargo.toml` with its own target
directory under `target/wsl-tests/krk-phase-one-options/<variant>`, then run
the checker without `--prepare`. It writes incremental results under `target/`.
Execution used the approved WSL route and preserves native Windows artifacts
and security settings. No native Windows Rust execution is claimed.
