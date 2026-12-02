# Access addendum, stage four

Date: 2026-12-02. `access.md`, `access-stage2.md`, and `access-stage3.md` were not changed. `selector.py`, `reading.md`, `instructions.md`, `games.md`, `usability.md`, `measurement.md`, and `comparison.md` were not changed.

Model and provider, as stated in this session's system prompt: Grok 4.7, released by xAI. That identity is not certified from the prompt alone. No separate build number was available.

This stage continued after a context compaction. The compaction summary is this review's own notes, not author material.

New inputs:

- `04-explanations-and-companion.md` (SHA-256 `f74e9a0c3a6fadcee389cc689a57b84515b92c7bafeaf6c3d085f3960b5b64b3`)
- `04-written-material.zip` (SHA-256 `1d7b994a4f8cb3f743da0a06ac86b35ba2bef0102847f2159934db63d8d7df17`)

Extracted from that zip and read:

- `method.md` (SHA-256 `568a755de0aaa9b26c1a449d03da5e766b15e14a521226b7b74223d6c1db021f`), the whole file. The block from "Definitions" through the end of "Playing instructions" was compared with `instructions.md` (SHA-256 `3ae6200cd84cb068bdbd4c0638775f43c6193909f6ec18f28a0b2ee4129f12e0`) by a script. Stripped of surrounding whitespace, the two blocks are the same text. `instructions.md` was not re-read as prose in this sitting.
- `companion/companion.md` (SHA-256 `6523b5061ab81e8e88f39bf00aaf0330a62b6e03f479ed115dfa19663a27416d`), the whole file.
- Every PGN under `companion/games/` (21 files), replayed by `replay_companion.py` and searched for the move comments: `kqk-knight-follow-illustrated-adjacent-line.pgn`, `along-neighbouring-file.pgn`, `another-corner.pgn`, `complete.pgn`, `corner-finish.pgn`, `corner-mate.pgn`, `diagonal-straight.pgn`, `edge-file.pgn`, `edge-file-follow.pgn`, `edge-line-cage.pgn`, `edge-line-no-cage.pgn`, `edge-mate.pgn`, `edge-rank.pgn`, `follow.pgn`, `follow-enlarges.pgn`, `guarded-build.pgn`, `interior.pgn`, `king-detour.pgn`, `longest.pgn`, `reply-knight-distance.pgn`, `two-squares.pgn`.
- Every SVG under `companion/images/` (28 files), parsed as markup by the same program: `overview-1.svg`, `overview-2.svg`, `overview-3.svg`, and the `kqk-knight-follow-illustrated-` diagrams `adjacent-line-01`, `along-neighbouring-file-01`, `another-corner-01`, `complete-01` through `complete-12`, `corner-finish-02`, `corner-mate-01`, `edge-file-01`, `edge-line-cage-01`, `edge-line-no-cage-02`, `edge-mate-01`, `follow-enlarges-01`, `guarded-build-01`, `king-detour-01`, `longest-01`. They were not raster-rendered.

Also read for this stage: frozen `reading.md` (SHA-256 `b041656038d857fc4db4b95072df650fc016ff4a121c33efe26a0f76e7c1e49d`), the whole file; `access-stage3.md`, as the pattern for this addendum; the longest-line section of `measurement.md`; `selector.py`, imported and read in part, not edited (SHA-256 `be415946e32125a606132b8a464446b0f8509a8a58a3abdd3c6b7d08ddffc8c7`); `replay_companion.py`, the program written for this stage (SHA-256 `9c2e01fbfa029d73329e1aea6652aff2a50f11bc131c1297509dde1c57e0a577`).

Tools: the file reader, the shell, `unzip` to extract the archive, and `python3`. Library: python-chess 1.11.1, for legality, check, checkmate, stalemate, and PGN. No engine, no tablebase, no measuring program, no comparing program, and no network search.

One further Python invocation checked the target-cage definition on every legal placement of the White king, the White queen, and the Black king, White to move. It used `selector.target_cage_corner` and python-chess. It is not kept, and it does not walk lines or record lengths. The result is stated in `explanations-review.md` and `companion-review.md`: 144508 legal positions, 896 targets, all 896 confined to two orthogonally adjacent edge squares.

The replay was run again at the end of this stage:

```text
unzip -d /tmp/kqk-written 04-written-material.zip
python3 replay_companion.py /tmp/kqk-written/companion
```

It reported `GAME FAILURES 0` and `DIAGRAM FAILURES 0`.

Automatically loaded environment: the system prompt's list of bundled skill and workflow paths. Those files were not opened. No clarification and no other input.
