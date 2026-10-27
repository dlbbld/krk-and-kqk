# Access and Environment Supplement (`access-supplement.md`)

## 1. Coordinator Mechanics Feedback Disclosed (`2026-10-26T19:00:12Z`)
- **Additional Input Received:** Ordinary chess-legality (`python-chess` `chess.Board.is_valid()`) replay feedback from the coordinator, performed without importing `/work/kqk.py` and without supplying any author code, tests, explanations, or results:
  1. Confirmed that four selected games in `games.md` (`game2_zero_b.json`, `game3_r1_tie.json`, `game1_b4_l_phases.json`, and `game5_b4_l3.json`) replay legally from valid starting positions to checkmate.
  2. Flagged that the selected `ZA1` game `game1_zero_a.json` (`k1K5/8/8/3Q4/8/8/8/8 w - - 0 1`) and two unselected raw trials (`game4_full_phases.json` at `8/8/3k4/3Q4/2K5/8/8/8 w - - 0 1` and `game5_corner_escape_long.json` at `7Q/6k1/8/8/8/8/8/K7 w - - 0 1`) have `chess.Board.is_valid() == False` with status `1024` (`STATUS_OPPOSITE_CHECK`, opposite king already in check by the queen on White's turn).
  3. Independently confirmed our Turn 3 rejection of the Turn 1 `R1` counterexample FEN `k7/8/2Q5/8/8/8/8/7K w - - 2 2` (`trial_f1_inspect.json`) for the same reason (`STATUS_OPPOSITE_CHECK = 1024`).

## 2. Repeated CLI Stream-Interruption Statuses and Server Restart Notices
- Throughout the first-reading stage (Turns 1, 2, and 3), the provider/CLI repeatedly reported stream interruption / `ERROR` statuses (and `<SYSTEM_MESSAGE>` notices at `2026-10-26T18:42:07Z` and `2026-10-26T18:49:40Z`, plus `2026-10-26T19:00:12Z` that subagents/background tasks were stopped due to server restart) even when the coordinator process exited zero and artifacts were saved to `/work`.
- These statuses are preserved and disclosed verbatim without inferring an unobservable root cause.

## 3. Model, Effort, Tools, and Preservation of Prior Artifacts
- **Model & Effort:** `Gemini 4 Argon (High)` throughout; no model switching or delegation.
- **Tools & Libraries Used in This Supplement Turn:** `run_command`, `write_file`, and `/work/chess` (`python-chess` 1.11.2).
- **Preservation Verification:** Every existing file from Turns 1–3 remains completely unchanged, as verified by identical SHA-256 digests:

| File Path | SHA-256 Hash | Status |
| :--- | :--- | :--- |
| `/work/prompt.md` | `d84160416e2471ab77ffcb9ba66eac8116a04fe2eec6024c9ce0f7eff9f0677a` | Unchanged original input |
| `/work/instructions.md` | `36c8e7741b7e9d87e9d9bc8483799cd36ced17306ac101f2666c0ba12bf365f2` | Unchanged original input |
| `/work/reading.md` | `fb6e00867e8277cb33fd6fe46823971a844a1b234046bb507bb5431dfd8a5159` | Unchanged Turn 1 artifact |
| `/work/kqk.py` | `7f7f286cb952ab01a69b775c1a7e7ec393bc059ec9193e11710a8bfef562a42c` | Unchanged Turn 2 selector |
| `/work/README_kqk.md` | `7f7d1966b5501a572324277e242f30d3daebc75c52c7f54a4266f4908ce5c11d` | Unchanged Turn 2 guide |
| `/work/games.md` | `0d1c84509c5146c8ac7024d94a91b82e5f8c1c41c5f4093c031edf7cdbe8a597` | Unchanged Turn 3 artifact |
| `/work/usability.md` | `524a95e23182c6e58e1997023fc353f2ddcae1deccb132e4d9717ec77b2c4ef1` | Unchanged Turn 3 artifact |
| `/work/access.md` | `7ba107062cce0686211427154663e0e683b50d2f8645a0d3f4190ba9a4f11cf5` | Unchanged Turn 3 artifact |
| `/work/game_outputs/game1_b4_l_phases.json` | `927eba59c9d4729e99c7194098214cf9b6493d05b4ac5b68a4e13d7b2badf917` | Unchanged valid game trace |
| `/work/game_outputs/game1_zero_a.json` | `f14b55984bdb06b6f0010542a97400de7ab34f5fa4f51ab10c48bb1099143190` | Unchanged preserved invalid-start trial |
| `/work/game_outputs/game2_zero_b.json` | `3eecc6420196746c81383dc8bdda74acccb55f74b04b32f9977587a3484da2cc` | Unchanged valid game trace |
| `/work/game_outputs/game3_r1_tie.json` | `a5f8ed796502a1d24bc4b58b10bdf0f19ff5b7e3638b1eeeb464de932e56100d` | Unchanged valid game trace |
| `/work/game_outputs/game4_full_phases.json` | `8d85a725911ffb2a6d6f65f39fa9cc310f4626ebea09a890a9a82cb8c9344502` | Unchanged preserved invalid-start trial |
| `/work/game_outputs/game5_b4_l3.json` | `2537231c609a49c7bbea5274c046d0da21999bd9c7dd6a1da6c59243c83f9376` | Unchanged valid game trace |
| `/work/game_outputs/game5_corner_escape_long.json` | `d3409ad1a5f55a4088886ad3039a7a9d7bd2783a424a90e840b8419bc7edad7f` | Unchanged preserved invalid-start trial |
| `/work/game_outputs/trial_f1_inspect.json` | `2ca6ce35464874dab07ed624c76f1f07238d86d5a76a7957060152df527602e6` | Unchanged preserved invalid-start trial |
| `/work/game_outputs/game1_zero_a_legal.json` | `2ee7f4d6a3f629ec45f87db913984fac3a56704b60272e8dd0bd4662ce7560b5` | New legal `ZA1` game trace |
| `/work/first-stage-errata.md` | `529e035734c65440fd39e559981bf9a13d9c108555e4091ccbf0915b479f00d2` | New first-stage errata report |
| `/work/games-supplement.md` | `6ff3602b90bb6f1811ac8c76aab51f0d58f6f1c251fdc0d4cc0df55a78835f91` | New validated games supplement |
