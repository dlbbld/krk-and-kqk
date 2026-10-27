# measurement.md: stage two, exhaustive measurement of the frozen first reading (KRK half-board)

Date: 2026-10-26. This file reports one interpretation: the frozen first reading (`reading.md`, as
implemented by `krk_method.py`). It makes no claim of equivalence with the author's code or results,
which I have not seen. No clarification was available.

**Who ran what.** The **coordinator** executed the original full-domain run (`full-v4/`) with the
unchanged v4 harness in a network-isolated workspace. I did not run it. The earlier reviewer
session wrote the harness and controls and ran the controls. That session was interrupted, and I
have no trace of it, only its files. In this session I assessed the retained outputs. I also ran
the separate supplementary jobs in section 8, which have their own identities. They replace
nothing.

---------------------------------------------------------------------------------------------------

## 1. Result (frozen reading; coordinator's full-v4 run, harness v4)

| Indicator | Result |
| --- | --- |
| Legal starting positions examined | **175,168**. Counted three independent ways: harness geometric, harness python-chess `is_valid()`, and my ray-based count. All three sets are identical (section 3). |
| Starts that mate under every choice and reply | **175,168 of 175,168** |
| Maximum L(s) across all starts | **47** White moves (60 starts reach 47) |
| Mean L(s), weighting each starting position once | **21.982188527584945** (= 3,850,576 / 175,168) |
| Failure types and number of affected starts | **None**. 0 for each type: labelled gap 0, empty candidate set 0, selector error 0, illegal instructed move 0, stalemate 0, rook loss 0, state cycle 0, claimable threefold 0, fifty-move limit 0. |
| DEEP RED instruction/continuation mismatches and affected starts | **0 findings, 0 starts.** All 504 mating edges were authorised by their rule's text: FR4 228, FF4 228, Z1.3 24, Z2.3 24. No White move ended the game (mate or stalemate) under a rule that requires a Black reply. |
| One-move claim violations, rules and affected starts | **0** (several moves: 0; no move: 0). This counts per starred rule. The per-turn note on F11 is in section 5. |
| Instruction-gap results, rules and affected starts | **0** |
| Exhaustive run and draw checks complete? | **Yes, for this reading.** The run was exhaustive over every permitted White candidate and every legal Black reply. It checked state cycles, repetition on actual board history on both turns across distinct memory states (second occurrence and claimable threefold), and the fifty-move limit (100 plies, halfmove clock 0 at the start). Run status `complete: true`, exit 0, witness errors 0. **Limitation:** the original stdout/progress log of this run was not retained (section 2). |

Supporting figures:
- Deepest non-mate position on any permitted line: ply **92** (fifty-move limit 100).
- Every position on every permitted line occurs once: second occurrences 0.
- State graph: 382,496 states (312,368 with White to move), 640,464 edges and 9 method-memory values.
  There are no non-trivial strongly connected components. 109,512 boards are held by more than one
  memory state; none of them recurs on a single line.

Distribution of L(s), as L:starts, recomputed from `full-v4/starts.csv.gz`:
1:168 2:456 3:480 4:1356 5:840 6:2012 7:2096 8:4084 9:5584 10:6104 11:9096 12:5916 13:5476 14:3264
15:4880 16:6792 17:7604 18:8640 19:7792 20:3260 21:3680 22:5556 23:7436 24:6984 25:7088 26:1800
27:3432 28:3932 29:5316 30:6396 31:5144 32:2736 33:1664 34:2664 35:3024 36:4004 37:3924 38:2812
39:1808 40:904 41:1424 42:1640 43:1912 44:1928 45:1416 46:584 47:60.

**Scope.** All of these figures belong to the frozen first reading only. Its competing readings are
in section 6. One of them (F7) is untested and is reached by most starts. So the instructions are
**not** confirmed beyond this reading. The comparison with the author's implementation is still to
come, and code equivalence is not claimed.

---------------------------------------------------------------------------------------------------

## 2. Identities, provenance and retained material

### Frozen inputs (`harness/FROZEN_SHA256SUMS`; re-verified in this session, unchanged)

| File | SHA-256 |
|---|---|
| `instructions.md` | `177a3fbe43003e67cc0aa97ccad25bb9e456ca1292b6a4b526c3633e5c3afeb3` |
| `reading.md` | `88b46b571c30b245bb692569082b1b68bcd8cbe41fead9700185ee0c8e7d80c1` |
| `krk_method.py` (method selector) | `769c0a5153fe7540fdc52497893213c3c05e8990935cf3f36c57205884139ab5` |
| `prompt.md` | `bcd74f9c65a077d5638b3132658fa28583a3c8ae4d845ef2567855de775e84c7` |
| `02-measure.md` | `58c8c97fb696ebdc00577b4ab8bc744f2dd6c9eaf51994b1150164a59764f1df` |
| `harness/krk_harness.py` (v4) | `7cc28b63fb385b7400408658d0da0da15824105bb6d07e5ce9653dec021f530a` |
| `harness/harness_controls.py` (v2) | `29b722cc56f1954f3b6d81aa86daf3f60a225b1f73b3b78c0104940ff6a0f65e` |
| python-chess 1.11.2 `/mechanics/chess/__init__.py` | `1fde6a8e932508d14b31f6a584497b49c2969fc3c7cdc675347f819f0d667a5b` |

The file mtimes were reset when the workspace was copied (all 05:10Z), so `FROZEN_SHA256SUMS` carries
no creation time I can check. `harness/versions/HASHES.log` records the harness and control
versions with times. Its v4 entry (04:00:59Z) precedes the full run (04:06:29Z). The selector was
never changed, and the harness refuses to run if the selector's hash differs from
`FROZEN_METHOD_SHA256`.

### Harness history (all versions preserved in `harness/versions/`)

| Version | SHA-256 | Recorded | Change | Used for |
|---|---|---|---|---|
| harness v1 | `11f651e8…aaaa7bb` | 03:59:15Z | first version | controls v1. It **crashed** in C01 (`Graph.mem_str` missing); the log is retained in `control_runs/v1`. |
| harness v2 | `a1616c36…058417c` | 03:59:27Z | fix for the v1 crash | controls v2: 120/120 passed |
| harness v3 | `25fac116…b47` | 04:00:32Z | progress logs; counts written before witnesses; witness errors recorded | controls v3: 121/121 passed; v3-cli |
| harness v4 | `7cc28b63…021f530a` | 04:00:59Z | the recorded command includes the script path | controls v4: 121/121 passed; **full-v4 run** |
| controls v1 | `54f3a35d…f5d6` | 03:59:15Z | | v1, v2 |
| controls v2 | `29b722cc…0f65e` | 04:00:32Z | adds C19, an injected witness failure | v3, v4 |

### The full run (`full-v4/`, executed by the coordinator)

- Command (`run_status.json`): `/usr/bin/python3 harness/krk_harness.py full --out /work/full-v4`, with
  `PYTHONPATH=/mechanics` (summary metadata).
- Started 2026-10-26T04:06:29Z, analysis ended 04:07:17Z, run ended 04:07:20Z. Exit status 0,
  `complete: true`, `witnesses_complete: true`, `witness_errors: 0`.
- The metadata confirms the harness hash `7cc28b63…` (v4) and selector hash `769c0a51…`. It also gives
  Python 3.14.4 and python-chess 1.11.2 at `/mechanics`.
- I cannot see the coordinator's commit of v4: there is no git repository in this workspace. What I
  can check is that the hash in the run metadata equals the v4 file and its versioned copy.
- Retained output files (read-only; SHA-256):

  | File | SHA-256 |
  |---|---|
  | `summary.json` (machine-readable summary) | `30e7b2b5fba01868816ab1d44789ffd1aa188074336a9f5a9590eff04a779f75` |
  | `starts.csv.gz` (per-start rows) | `449ded6d3348cca6c5b59b2b9122b448c49bdcbd0c1c2a5db7beebaad368a823` |
  | `findings.json` (`[]`, no finding classes) | `4f53cda18c2baa0c0354bb5f9a3ecbe5ed12ab4d8e11ba873c2f11161202b945` |
  | `witnesses.md` | `339b0abb19788789c6546d4e91031ba1caa53be18679cc058fca82d66f7eee13` |
  | `run_status.json` | `59af07d7b0ea8cca5e2a3ddbcb03f9e95cf8a7814fd10a3af64100e1309dd6ff` |
  | `longest.pgn` | `405b81832af330af6097062379bd60e9bfa33de0eb275de03679e6161a82d194` |

- **Not retained:** the stdout/progress log of the full run. The harness prints it to stdout, and it
  is not in `full-v4/`. I have **not** recreated it. My reproduction log (section 8c) is a separate
  run and does not stand in for it.
- `longest.pgn` is not written by the harness code. It is byte-identical to the `pgn` field of
  `summary.json["longest_line_success_cohort"]`. I assume the coordinator extracted it; who made it
  and when is not recorded.

### Controls (they test the harness, not the method)

Controls v4 (`harness/control_runs/v4/stdout.txt`, 04:00:59–04:01:01Z) passed **121/121**. Each
control runs the graph harness and, independently, a brute-force walker over every permitted line on
a real python-chess move stack. The two are compared with each other and with hand-derived
expectations:

- success with the frozen selector (C01 Z1, C02 Z2);
- a failing choice, where one branch mates and one stalemates, so the start fails (C03);
- a mate under a rule requiring a Black reply: RED, but a chess success (C04);
- rook loss (C05);
- a starred tie, where both branches are explored and the longest line is counted (C06);
- a starred gap, recorded as GAP plus STAR0 (C07);
- a board+memory state cycle (C08);
- repetition across **distinct memory states** with no state cycle: a second occurrence with White to
  move only (C09), a claimable threefold with White to move (C10), second occurrences on both turns
  (C11), and a threefold first reached on Black's turn (C12). These controls separate a second
  occurrence (REP2, not a draw) from a claimable threefold (REP3, failure);
- the same board on different branches with distinct memories, which must not count as repetition
  (C13);
- fifty-move boundaries: limit 4/5 (C14/C15), mate on White's 50th move allowed (C16), and White's
  51st move hitting halfmove clock 100 fails (C17);
- the frozen adapter on the stage-one F2 position: B1 stalemate gives RED plus STALEMATE (C18);
- an injected witness failure, which is recorded while the counts are kept (C19);
- the start counter on the hand-derived BK=a8 sub-domain: 2,922 (geometric = python-chess).

The successful controls do not replace the full-domain result. They support trust in the harness
mechanics.

---------------------------------------------------------------------------------------------------

## 3. Start domain

Positions with exactly a White king, a White rook and a Black king, White to move. Halfmove clock 0, no
castling rights, no en-passant square. Legal means the three squares are distinct, the kings are not
adjacent, and the rook does not give check unless our king stands between.

Derivation: there are 210 unordered pairs of adjacent squares (56 horizontal, 56 vertical, 98
diagonal), so 64·63 − 2·210 = **3,612** ordered king placements with the kings not adjacent. That gives
3,612 · 62 = 223,944 rook placements. Of these, 48,776 give check (counted directly with python-chess
`is_check()` in this session), leaving **175,168**.

- Harness count 1 (geometric) is 175,168 and count 2 (python-chess `Board.is_valid()`) is 175,168, with
  identical sets.
- My third count (rays from the black king, stopping at our king; `verify_outputs.py`) is 175,168. Its
  set equals the FEN set in `full-v4/starts.csv.gz`.

---------------------------------------------------------------------------------------------------

## 4. Chess outcomes (separate from instruction compliance)

Every start mates on every permitted continuation. There is no stalemate, no rook loss, no
repetition (not even a second occurrence) and no line reaching the fifty-move limit. The longest
line takes 47 White moves (93 plies). The deepest non-mate position is at ply 92. The Note's claim
"Following the rules leads to mate within 50 White moves, whichever permitted candidates and Black
replies are chosen" holds under this reading.

### Longest line (one of the 60 starts with L = 47; the first chosen by the harness)

Start FEN `8/8/8/8/8/1k6/8/K1R5 w - - 0 1`. Each White move is annotated with the selecting rule and
the **method memory before the move**:

```
[SetUp "1"]
[FEN "8/8/8/8/8/1k6/8/K1R5 w - - 0 1"]

1. Rc8 {B2; phase=start} Ka3 2. Rc2 {B1; phase=one continue_at=B1} Kb3 3. Rh2 {FR3; phase=one proceed_to=phase two} Kc3 4. Kb1 {FR5; phase=two play=rank continue_at=FR1} Kd3 5. Kc1 {FR5; phase=two play=rank continue_at=FR1} Ke3 6. Kd1 {FR5; phase=two play=rank continue_at=FR1} Kf3 7. Ke1 {FR5; phase=two play=rank continue_at=FR1} Kg3 8. Ra2 {FR3; phase=two play=rank continue_at=FR1} Kf3 9. Rb2 {FR6; phase=two play=rank continue_at=FR1} Kg3 10. Kf1 {FR5; phase=two play=rank continue_at=FR1} Kh3 11. Kg1 {FR5; phase=two play=rank continue_at=FR1} Kg3 12. Rb3+ {FR4; phase=two play=rank continue_at=FR1} Kf4 13. Kf2 {FR5; phase=two play=rank continue_at=FR1} Ke4 14. Ke2 {FR5; phase=two play=rank continue_at=FR1} Kd4 15. Rh3 {FR6; phase=two play=rank continue_at=FR1} Kc4 16. Kd2 {FR5; phase=two play=rank continue_at=FR1} Kb4 17. Kc2 {FR5; phase=two play=rank continue_at=FR1} Ka4 18. Kb2 {FR5; phase=two play=rank continue_at=FR1} Kb4 19. Rh4+ {FR4; phase=two play=rank continue_at=FR1} Kc5 20. Kc3 {FR5; phase=two play=rank continue_at=FR1} Kd5 21. Kd3 {FR5; phase=two play=rank continue_at=FR1} Ke5 22. Ra4 {FR6; phase=two play=rank continue_at=FR1} Kf5 23. Ke3 {FR5; phase=two play=rank continue_at=FR1} Kg5 24. Kf3 {FR5; phase=two play=rank continue_at=FR1} Kh5 25. Kg3 {FR5; phase=two play=rank continue_at=FR1} Kg5 26. Ra5+ {FR4; phase=two play=rank continue_at=FR1} Kf6 27. Kf4 {FR5; phase=two play=rank continue_at=FR1} Ke6 28. Ke4 {FR5; phase=two play=rank continue_at=FR1} Kd6 29. Rh5 {FR6; phase=two play=rank continue_at=FR1} Kc6 30. Kd4 {FR5; phase=two play=rank continue_at=FR1} Kb6 31. Kc4 {FR5; phase=two play=rank continue_at=FR1} Ka6 32. Kb4 {FR5; phase=two play=rank continue_at=FR1} Kb6 33. Rh6+ {FR4; phase=two play=rank continue_at=FR1} Kc7 34. Kc5 {FR5; phase=two play=rank continue_at=FR1} Kd7 35. Kd5 {FR5; phase=two play=rank continue_at=FR1} Ke7 36. Ra6 {FR6; phase=two play=rank continue_at=FR1} Kf7 37. Ke5 {FR5; phase=two play=rank continue_at=FR1} Kg7 38. Kf5 {FR5; phase=two play=rank continue_at=FR1} Kh7 39. Kg5 {FR5; phase=two play=rank continue_at=FR1} Kg7 40. Ra7+ {FR4; phase=two play=rank continue_at=FR1} Kf8 41. Kf6 {FR5; phase=two play=rank continue_at=FR1} Ke8 42. Ke6 {FR5; phase=two play=rank continue_at=FR1} Kd8 43. Rh7 {FR6; phase=two play=rank continue_at=FR1} Kc8 44. Kd6 {FR5; phase=two play=rank continue_at=FR1} Kb8 45. Kc6 {FR5; phase=two play=rank continue_at=FR1} Ka8 46. Kb6 {FR5; phase=two play=rank continue_at=FR1} Kb8 47. Rh8# {FR4; phase=two play=rank continue_at=FR1}
```

The final position is `1k5R/8/1K6/8/8/8/8/8 b - - 93 47`: checkmate, halfmove clock 93, final position
occurring once. White's 47th move is FR4 on rank 8, where the text says "A check on rank 1 or
rank 8 is mate", so termination is authorised. In this session I replayed the line on python-chess.
At each White move I queried the unchanged selector, and the move was a candidate with the stated
rule and memory. Every starred rule supplied exactly one move. All 94 positions occur once
(`stage2-analysis/logs/verify_outputs.log`).

How the line goes: B2 brings the rook to the empty 8th rank. B1 builds the smallest rank cage on rank
2, where the black king then attacks the rook. Phase two follows in rank play, with Black dragging
our king across to the far side. The pattern repeats on each rank: FR5 king walk, FR6 wait or FR3
evasion, FR4 check. That costs about seven White moves per rank of depth.

---------------------------------------------------------------------------------------------------

## 5. Instruction compliance (separate categories)

### 5a. DEEP RED: instruction/continuation mismatches: **none found**

- No White move ended the game under a rule whose text continues "Then after any Black move …". That
  covers B1 to B4, FR1 to FR3, FR5, FR6, FF1 to FF3, FF5, FF6, Z1.1, Z1.2, Z2.1, Z2.2, and FR4/FF4 off
  the edge.
- Every mate was played by a rule that authorises it. Z1.3 and Z2.3 say "That is mate." FR4 and FF4 on
  an edge line say "A check on rank 1 or rank 8 is mate" (FF4: "A check on the a-file or h-file is
  mate"). Every such authorised move really was mate (AUTH_NOT_MATE 0).
- Phase results. Phase one's "Exit state: a half cage" held after every B1 and Black reply. The
  selector would have raised the labelled gap `B1 … told to proceed to phase two but its entry
  condition fails`, and it did so 0 times. Phase zero's "Exit state: mate" held: the selector's
  `Z … game continues after … 'That is mate'` gap fired 0 times, and AUTH_NOT_MATE was 0. Phase
  two's "Exit state: mate" held, because every terminal was mate.
- In phase zero, "wait for Black's reply after each of the first two moves" is always possible. All
  104 reached phase-zero Black-to-move states have exactly one legal reply (census, section 8b).
- The potential red finding F2 (B1 stalemating under "continue with B1") is **not reached** from any
  legal start under this reading: stalemate count 0. Its constructed examples remain valid for
  positions outside the method's reach (control C18).

### 5b. One-move (*) claims: **no violation found**

- Over every reached White-to-move position, no starred rule (Z1.1–Z2.3, FR1–FR6, FF1–FF6) supplied
  several moves, and none supplied no move. Rule usage over all White edges:
  FR1/FF1 52,236 each; FR2/FF2 8,020 each; FR3/FF3 11,492 each; FR4/FF4 1,388 each; FR5/FF5 34,888
  each; FR6/FF6 1,488 each; Z1.1 28, Z1.2 28, Z1.3 24; Z2.1 28, Z2.2 28, Z2.3 24.
  The FR and FF counts are exactly equal, as the diagonal symmetry predicts.
- The harness counts per **rule**. The per-turn note: in **12,544** reached positions (12,544 starts,
  all at the start of the method; F11), phase two is entered with both a rank and a file cage. The turn
  then offers two moves, one from an FR rule and one from an FF rule, each the unique move of its rule.
  The text permits this choice: "If both half cages exist, choose either direction". So I do not
  count it as a (*) violation. If the (*) claim were read per turn rather than per rule, these 12,544
  positions would be the affected set. Example: `8/8/8/8/8/2k5/1R6/K7 w - - 0 1`, memory `phase=start`.
- The non-starred rules B1–B4 allow choices. The most candidates in any White position was 4.

### 5c. Instruction gaps: **none raised**

The frozen selector raised no labelled gap anywhere in the reachable domain. That includes F3 (B4
"another corner" with the rook not in a corner), F12 (FR5 approach square undefined), F13 (illegal
approach step), F15b, the FR2/FR3 "already on the far edge" gaps, and "proceed to phase two" without
a cage. It never returned an empty candidate set, never raised an unexpected exception and never
proposed an illegal move. The Note's claim "whenever you enter a phase, one pass through its rules
provides a move" holds under this reading.

---------------------------------------------------------------------------------------------------

## 6. First-reading findings after measurement (frozen reading only)

Reach counts come from the census in section 8b (`independent_check.py`, `census_f9.py`). "Affected
starts" are the starts from which some permitted line reaches the situation.

| Finding (reading.md) | Status after measurement |
|---|---|
| F1: B1 reached by "continue with B1" while a half cage already exists | **Not reached** (0 positions). The competing readings A/B/C give the same graph over the legal domain. The wording point stands, but it has no effect here. |
| F2: B1 stalemate (potential RED) | **Not reached** (stalemate 0). Possible only from constructed, unreachable memory states. |
| F3: B4 with the rook not in a corner | **Not reached** (0). B4 is reached only with the rook in a corner: 560 positions, 1,228 starts. |
| F4: B3 condition vs assertion | Label only. The candidate sets are identical. B3 is used in 2,544 positions (3,184 starts). |
| F5: meaning of "attack" | **Indicator only, no separate run.** Treating a king-guarded square next to the black king as not attacked would change no reached candidate set in B2/B3/B4 or FR1/FF1: the indicator found 0 positions. In phase two this follows from the geometry: every tightening or FR2/FF2 square lies on Black's side, at least two lines from our king. B1 and FR3/FF3 state the protection rule explicitly. |
| F6: FR2 names no attacker | No effect. |
| F7: "inward" in FR6/FF6 | **Reached and untested.** "Already on that file: one square inward" is played in 576 positions, and **166,960 starts** can reach one. I implemented "along the rank". The other reading (along the file) is not implemented or measured, and it would change these lines. |
| F8: B1 "smallest" per kind vs overall | **Reached.** Both kinds are available in 25,352 positions (25,096 starts). The per-kind minima differ in 20,552 positions (20,888 starts). A separate edge-filter reanalysis of the overall-minimum reading is in section 8b. |
| F9: a move making both cages | **Impossible in the reached domain.** Of 99,760 reached B1 positions, none has a safe rook move making both kinds (`census_f9.py`). With no cage present, one rook move changes only its rank or only its file, so it can create at most one kind. |
| F10: B1's kind not carried into phase two | **Not reached.** Phase two is never entered with both directions after B1. |
| F11: direction tie at phase-two entry | Reached: 12,544 positions and starts, all at the start of the method. Both directions are explored, and all succeed. |
| F12, F13: FR5 approach square undefined; illegal step | **Not reached** (no gaps). FR5/FF5 supplies 69,776 White edges in the graph (34,888 each). 24,360 positions with phase-two memory have an FR5/FF5 move. The remaining FR5/FF5 edges are at phase-two entry, from the start or after B1. |
| F14: the Note's claims | Hold under this reading: one pass always provides a move, and mate always comes within 50 (max 47). |
| F15: phase-zero details | No gap was raised, so (b) is not reached. For (c), Black's replies are always forced: 104 states with one reply. 56 starts enter phase zero (Z1.1 28, Z2.1 28) and all mate in 3. |
| F16, F17, F20, F21 | Wording/consistency points. Measurement does not bear on them. |
| F18: moving approach square | No failure on any line, so it was not a problem in practice. No separate claim is made. |
| F19: RED audit | Confirmed over the full domain: RED 0 (section 5a). |
| F22: phase-two entry after B1 | Confirmed: the exit state held on every branch. |

---------------------------------------------------------------------------------------------------

## 7. Untested claims and interpretations; remaining open points

1. **F7, the other "inward" reading.** It is not implemented, and it is reached by 166,960 starts. It
   is the only competing reading that the census shows to be both reached and unmeasured.
2. **F5, a protection-aware "attack".** Not run as a separate implementation. The census indicator
   says it changes no reached candidate set; that is evidence, not a measured result.
3. **F8, the overall-minimum reading.** Reported only as an edge filter on the frozen selector's output
   (section 8b), not as a separate implementation. Combined with F7 or other variants, it is untested.
4. No combination of alternative readings has been measured.
5. Starts with a nonzero halfmove clock, castling or en passant are outside the stated method ("We
   assume that the half-move clock is zero") and were not measured.
6. The measurement tests the frozen code. That the code matches the text rests on my own reading and
   code review. **Code equivalence with the author's implementation is not claimed** and has not been
   checked.
7. Human usability is not measured (see `usability.md`; predictions only).
8. Provenance gaps: the full run's stdout/progress log was not retained. Who produced `longest.pgn`
   is not recorded. I have no conversation trace of the interrupted preparation session.

With no RED finding, no (*) violation and no gap remaining **under the frozen reading**, these
categories are clear for that reading. The instructions as a whole are still **not fully confirmed**,
because points 1–4 and 6 remain open.

---------------------------------------------------------------------------------------------------

## 8. Stage-two supplementary analysis (run by me in this session; separate identities)

Every job used `PYTHONPATH=/mechanics PYTHONDONTWRITEBYTECODE=1` and read the originals only. The
hashes of all 273 pre-existing files under /work are the same before and after
(`stage2-analysis/logs/originals_sha256_before.txt` and `originals_sha256_after.txt`). Script hashes
are logged in `stage2-analysis/logs/SCRIPT_HASHES.log`.

### 8a. `verify_outputs.py`: check of the retained outputs

SHA-256 `78ed9e82dc52610463e64db607c57437c6cd982280595cafe49df4e059202f1b`. Log:
`stage2-analysis/logs/verify_outputs.log`.

- Results: the ray-based start count matches (section 3). Success, max L, sum L and mean L recomputed
  from `starts.csv.gz` agree with `summary.json`. The deepest non-mate ply is 92. The longest-line
  replay was described in section 4.
- **A correction is on record.** The first run of this script had a bug in my code: the
  "occurrences" line counted repeated moves instead of positions, and it printed 3. That log is kept as
  `verify_outputs.run1-buggy-occurrence-line.log`. I fixed the line and reran; positions occur once.
  The script's hash was recorded only after the fix, so the first run has no recorded script hash. No
  harness or selector result was affected.

### 8b. `independent_check.py`: independent full-domain re-check and census

SHA-256 `36f5e16b05494b05c5a9ad13b1ab5ef4ab4c72392f6a0b20c8cda13287aff83d`, recorded before the run.
Run 05:17:11–05:18:25Z, exit 0. Log: `stage2-analysis/logs/independent_check.log`. Results:
`stage2-analysis/results/independent_summary.json` and `independent_starts.csv.gz`.

- **How it differs from the harness.** It shares only the frozen selector and python-chess with it.
  It has its own graph builder and ray-based starts, and it finds cycles by three-colour DFS instead of
  Tarjan. Repetition is tested pairwise for each of the 109,512 multi-state boards. Each test is a
  forward search pruned only by the longest remaining path; the harness uses topological order,
  interval labels and memory order instead.
- **Result.** States, edges and memory values are identical to the harness: 382,496 states, 640,464
  edges, 9 memory values. It finds 0 state cycles and 0 second occurrences, and no failure category.
  Success is 175,168, max L 47 and mean L 21.982188527584945. **The per-start rows (FEN, success, L,
  deepest ply, categories) match `full-v4/starts.csv.gz` with 0 mismatches.**
- **F8 overall-minimum reanalysis** (a separate interpretation result; an edge filter on the frozen B1
  output). It keeps only the B1 moves whose cage depth equals the minimum over both kinds, and drops
  20,552 B1 edges. That reading's candidate sets are exact subsets of the frozen ones, and never empty.
  Result: all 175,168 starts succeed; max L **47**; mean L **20.66715381804896** (sum 3,620,224);
  18,720 starts have a shorter longest line. These figures are the overall-minimum reading combined
  with all other frozen choices. They are not the frozen result.
- **The census** (frozen reading) supplies the counts used in sections 5 and 6.

### 8c. Reproduction of the unchanged v4 harness (run by me; not the original run)

Command: `cd /work && PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=/mechanics python3 -u harness/krk_harness.py
full --out /work/stage2-analysis/repro-v4-by-reviewer/out`. Run 05:17:19–05:18:17Z, exit 0. The full
stdout is in `stage2-analysis/repro-v4-by-reviewer/stdout.txt`, and the harness hash was recorded
before the run.

Against the coordinator's output, `summary.json` is identical apart from the start/end timestamps and
the `--out` path in the command. `starts.csv.gz` content, `findings.json` and `witnesses.md` are
identical. So the run is deterministic. This log is **my** run, and it is not the missing original
log.

### 8d. `census_f9.py`: phase-one census for F9

SHA-256 `79b57263512b4ee3c04dc71d6e9dcc0000eaff4a51b3444fac8b7601ad98c397`. Run 05:20:10–05:20:39Z,
exit 0. Log: `stage2-analysis/logs/census_f9.log`. It examined 193,584 phase-one positions, 99,760 of
them B1 positions. No position has a candidate or qualifying move making both kinds.

---------------------------------------------------------------------------------------------------

## 9. Reproduction commands

```
# controls (harness checks; not the method)
cd /work && PYTHONPATH=/mechanics python3 harness/harness_controls.py --out harness/control_runs/<tag>
PYTHONPATH=/mechanics python3 harness/krk_harness.py count --bk a8
# full domain (the coordinator ran this as /usr/bin/python3 harness/krk_harness.py full --out /work/full-v4)
cd /work && PYTHONPATH=/mechanics python3 harness/krk_harness.py full --out <new dir> [--fifty-plies 100]
# stage-two supplementary checks
cd /work && PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=/mechanics python3 stage2-analysis/scripts/verify_outputs.py
cd /work && PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=/mechanics python3 stage2-analysis/scripts/independent_check.py
cd /work && PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=/mechanics python3 stage2-analysis/scripts/census_f9.py
```

The access record for this stage is in `access-stage2.md`. The first-stage `access.md` is unchanged.
