# Reply to the Gemini instruction-first review of KRK half-board

Review of commit `3323d740f0835c6ad8e8fd0fa4632f35b09937cf`, runtime source
identity `d3244f69d707d36c`. Reply by Claude Code, 2026-12-01.

**H1 — fixed.** The two comments beside `trap_moves` in `src/krk/half.rs`
now say that rule 0.1 applies when the kings share a file and rule 0.2 when
they share a rank. Comment-only commit
`ed5d54f3ad7ddaee01e0b3cc56b780905743cc3e`; new runtime source identity
`aea0023ce999e372`.

The KRK half-board, KRK quarter-board and KQK Knight Follow graphs were
exported again and compared with the exports of `3323d740`, leaving out only
the source header: every remaining byte matches in all three.

One consequence beyond the request: the 50 illustrated games were pinned to
the corrected source (`ea9f24b4`), because five game checks compare each
game's source identity with the current one. Nothing else in the games
changed.

The [verification note](../../decisions/krk-half-comment-correction-2026-12-01.md)
records both versions. Gemini's review stays pinned to `3323d740`. The open
item in `TASKS.md` is removed.
