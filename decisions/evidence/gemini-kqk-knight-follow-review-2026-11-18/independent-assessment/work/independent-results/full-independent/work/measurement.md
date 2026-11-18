# Measurement Result: Frozen KQK Knight Follow Implementation

- **Command:** `measurement.py --full --progress-every 10000 --output-json /work/measurement-summary.json --per-start-csv /work/measurement-per-start.csv --output-md /work/measurement.md`
- **Started (UTC):** `2026-11-18T17:17:40Z`
- **Finished (UTC):** `2026-11-18T17:23:49Z`

## Frozen File & Harness SHA-256 Hashes

| File | SHA-256 |
| --- | --- |
| `/work/instructions.md` | `2ea62c89c2d09ba20f6d9a97261889f044f5a9f5a0dd2e3fe361b2f9a6e978d9` |
| `/work/reading.md` | `f9300a1d60868250daa4e6deaf44da0ea92d4d517b113f62c03141ac497f9009` |
| `/work/knight_follow.py` | `eb56339d54f60cba8792f724d44cbbdf5fb64ec864bf34b31ea7a4660897c483` |
| `/work/measurement.py` | `dda73b1d7ea5176948275e50218c036ba990e7ca4a77755428f2bb2b1ed1e0f1` |

## Independent Legal Starting Position Derivation

- Distinct `(WK, WQ, BK)` triples: `64 × 63 × 62 = 249984`
- Excluded adjacent-king triples: `420 × 62 = 26040`
- Non-adjacent king pairs: `3612`
- Excluded Black-king-in-check triples (accounting for White king ray-blocking): `79436`
- **Legal KQK White-to-move starts:** `144508`

## Summary Indicators

| Indicator | Result |
| --- | --- |
| Legal starting positions examined | 144508 |
| Starts that mate under every choice and reply | 144508 |
| Maximum L(s) across all starts | 32 |
| Mean L(s), weighting each starting position once | 14.725081 (exact: `2127892/144508`) |
| Failure types and number of affected starts | None (0) |
| DEEP RED instruction/continuation mismatches and affected starts | None (0) |
| One-move claim violations, rules and affected starts | None (0) |
| Instruction-gap results, rules and affected starts | None (0) |
| Exhaustive run and draw checks complete? | Yes (exhaustive legal KQK White-to-move domain; exact cycle, acyclic threefold on both turns across distinct memories, and 50-move draw checks complete) |

## Graph Statistics

- `nodes_total`: `375060`
- `nodes_white`: `270392`
- `nodes_black`: `104668`
- `edges_total`: `957656`
- `sccs_total`: `375060`
- `directly_cyclic_nodes`: `0`
- `can_reach_cycle_nodes`: `0`
- `dag_board_groups_ge3`: `39728`
- `dag_board_groups_dfs_checked`: `0`
- `acyclic_3fold_trigger_nodes`: `0`

## Concrete Witnesses

### `longest_mating_line`

- **Start FEN:** `8/8/8/8/8/7Q/2k5/K7 w - - 0 1` (`proceed to phase 1`)
- **End FEN:** `k7/1QK5/8/8/8/8/8/8 b - - 63 32` (plies=63, halfmove=63, mate=True, stalemate=False, rep3=False, fifty=False)
- **L(s):** `32` White moves
- **Rule-labelled PGN:** `1. Qh1 {1.3} Kd3 2. Qg2 {1.1} Ke3 3. Kb1 {3.6} Kf4 4. Qh3 {3.5} Ke5 5. Qf3 {3.4} Kd4 6. Qe2 {3.5} Kc3 7. Ka1 {3.6} Kd4 8. Qf3 {3.5} Ke5 9. Qg4 {3.5} Kf6 10. Qh5 {3.5} Ke7 11. Qf5 {3.4} Kd6 12. Qe4 {3.5} Kc5 13. Qd3 {3.5} Kb4 14. Qc2 {3.5} Ka3 15. Kb1 {3.6} Kb4 16. Qd3 {3.5} Kc5 17. Qe4 {3.5} Kd6 18. Qf5 {3.5} Ke7 19. Qg6 {3.5} Kd8 20. Qe6 {3.4} Kc7 21. Qd5 {3.5} Kb6 22. Qc4 {3.5} Ka5 23. Qb3 {3.5} Ka6 24. Qb4 {3.4} Ka7 25. Qb5 {3.4} Ka8 26. Kc2 {4.1} Ka7 27. Kc3 {4.1} Ka8 28. Kc4 {4.1} Ka7 29. Kc5 {4.1} Ka8 30. Kc6 {4.1} Ka7 31. Kc7 {4.1} Ka8 32. Qb7# {4.2}`
