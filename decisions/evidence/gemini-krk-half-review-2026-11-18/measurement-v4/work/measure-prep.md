# Stage Two Measurement Preparation Report: KRK Half-Board Method

**Document Version:** 1.0 (Harness Preparation & Pre-Enumeration Freeze)  
**Date:** 2026-11-17  
**Status:** Bounded smoke checks and positive/negative controls completed. Full-domain enumeration stopped and awaiting coordinator freeze.

---

## 1. Scope Separation of Selectors

The generic measurement harness `/work/measure_harness.py` provides unified, independent auditing for both implementations without silent modifications:

1. **Original Selector (`original_krk_v1`):**
   - Source: `/work/krk.py`
   - Scope: The baseline frozen implementation. When entering Phase 2 with both half cages existing and direction unset, it defaults to `direction = 'rank'`.
2. **Revised Selector (`revised_krk_v2`):**
   - Source: `/work/krk_v2.py`
   - Scope: The reviewer implementation correction. When entering Phase 2 with both half cages existing and direction unset, it exposes all candidate moves under **both** `direction = 'rank'` and `direction = 'file'` with their distinct successor memories.

---

## 2. Cryptographic Source Hashes (SHA-256)

All input files, frozen artifacts, source implementations, controls, and harness scripts have been hashed:

| File Path | SHA-256 Digest | Status |
|---|---|---|
| `/work/instructions.md` | `1b3c664fcafa400bed0a2ef6a055d23080076e7feda11ca8c1c18d3177599f8a` | Read-only input |
| `/work/prompt.md` | `bcd74f9c65a077d5638b3132658fa28583a3c8ae4d845ef2567855de775e84c7` | Read-only input |
| `/work/02-measure.md` | `58c8c97fb696ebdc00577b4ab8bc744f2dd6c9eaf51994b1150164a59764f1df` | Read-only input |
| `/work/reading.md` | `f238c8dedb74d2e8055f086d317c033ccfb7e4e4db9e2ba4cea39baf4b81530f` | Frozen First-Stage |
| `/work/access.md` | `4d29bbf86cc3a7fe82d2e3e16a93216468ae09b2c04c73ed94355d7b9e1052b5` | Frozen First-Stage |
| `/work/krk.py` | `3380ed95bcf678cc16c955a2873bdd7fa8b1e216313db06f08e85bbd219390d1` | Frozen Implementation |
| `/work/errata.md` | `3e7be05ef6e04316f7ef6e1b001bf3ccd43da533d53e7629be214c9deb4c863e` | Frozen Errata |
| `/work/games.md` | `9e596740d50086196a9e79a1ffc15697d918352f1eba931fbd92217e210a942a` | Frozen Games |
| `/work/usability.md` | `5747ac9a819d3245d151108ff4752b4d5baec5354ec4bbcae225f3fd85721046` | Frozen Usability |
| `/work/access-implementation.md` | `0cc9a581c05cf54b2f58a3f1cad87b107fc07a2d72440efa12860844e7fcf3dc` | Frozen Access |
| `/work/krk_v2.py` | `857e8832d90fcbf0a3ee4da7c784681c000e54fd1fd0916d1b009b7e4bca120b` | Frozen Implementation V2 |
| `/work/errata_games.md` | `81f7d9c3591e21a30862f779d15dbb1b64a3c7110de5427cfb736b13db3be86f` | Frozen Errata Games |
| `/work/direction_controls.md` | `1b6d77cb377092386075b067352696676e8e2829c9a3a0e1b74d15b139dae754` | Frozen Controls |
| `/work/access-v2.md` | `3fd690f7670c8d5dc9d6e82f2de37f6dcdc5ead149319d4cb271e1da4ab9bbd6` | Frozen Access V2 |
| `/work/check_games.py` | `bc918895244845daca46274c338801665faeea9a75fe82fde0f9698196184b87` | Replay Verification |
| `/work/replay_output.txt` | `35c6a40f2fb8d29f88b35aee59dd88f63a0c1ebc94991051c84849d9c2329927` | Replay Output Log |
| `/work/measure_harness.py` | `f3778f12ad77427505ff4692dac918dda2049037423f051c5669499f4b9b360d` | Generic Harness |
| `/work/measure_controls.py` | `8448a6cce54ea2c9c433be7afaf7c6978b59bb342e9ebd89373ab595c8c19e55` | Focused Controls |
| `/work/control_output.json` | `7350ec95015e85e880c6de9a3c420b8fbc4277e6164e367217f6db5c644e9bee` | Control Output Log |
| `/work/measure_full.py` | `5565d2ac7f68bdc30e6da29afdd12df39e386def79f3702ed3047b0cb7162c8d` | Full Enumeration Runner |
| `/work/run-plan.md` | `9bab8c9ff59e24c99aae27e1fc251128df3ee404b76bf50c87ce87ea18684893` | Full Run Plan |
| `/work/access-measure.md` | `dc0329c1d25b63e4f9805369807002e4276cb3b309226b9fb015e1d36ef4514b` | Stage Two Access |

---

## 3. Independent Derivation of Starting Positions

The enumeration domain is strictly defined by chess rules and the problem statement:
- Exactly 3 pieces: White King, White Rook, Black King on an 8x8 board.
- White to move; halfmove clock = 0; no castling rights; no en-passant square.
- Total 3-square placements: $64 \times 63 \times 62 = 249,984$.
- Inadmissible placements:
  - Kings in contact ($\text{distance} \le 1$): 43,856 permutations.
  - Black king already in check on White's turn: 30,960 permutations.
- **Exact Total Legal Starts:** **175,168**.

---

## 4. Verification of Harness Controls

All 9 positive, negative, and audit controls were executed via `/work/measure_controls.py` and logged to `/work/control_output.json`:

1. **Control 1 (Positive Control - Phase 0):** FEN `k7/1R6/K7/8/8/8/8/8 w - - 0 1` succeeded in 3 White moves ($L(s) = 3$), checkmate, 0 errors. **PASS**.
2. **Control 2 (Positive Control - Multi-Branch Open Board):** FEN `8/8/8/3k4/8/8/8/R3K3 w - - 0 1` succeeded across all branching replies in $L(s) = 24$ White moves, 3,362 nodes evaluated in 0.61s. **PASS**.
3. **Control 3 (Failed-Branch Propagation):** Verified that if any branch fails, the failure immediately propagates to the top level, setting `is_success = False`, `longest_line = None`, and producing an exact failure witness line. **PASS**.
4. **Control 4 (DEEP RED Continuation Mismatch Audit):** Verified that when a rule prescribes a continuation but White's move ends the game without authorization, a DEEP RED mismatch is flagged prominently with rule, FEN, quotation, and witness line, independently of chess success. **PASS**.
5. **Control 5 (One-Move Claim `*` Violations):** Verified that rules marked `(*)` that supply != 1 candidate are captured and audited. **PASS**.
6. **Control 6 (Both-Turn Board Repetition):** Verified that 2nd occurrences of a board position on a path are logged as audit events without ending the branch, whereas 3rd occurrences trigger `threefold_repetition` failure. Checked on both White's and Black's turns. **PASS**.
7. **Control 7 (Fifty-Move Boundary):** Verified that reaching 100 halfmoves without checkmate terminates the branch as a `fifty_move_limit` failure. **PASS**.
8. **Control 8 (Cache Isolation & Anti-Leakage):** Verified that running a clean start immediately after a failing start does not inherit any failures, audit events, or prefixes from the previous start. **PASS**.
9. **Control 9 (Selector Scope Comparison):** Verified that on tied start `8/8/8/4k3/8/3R4/8/2K5 w - - 0 1`, `krk.py` evaluates under scope `original_krk_v1` while `krk_v2.py` evaluates under scope `revised_krk_v2`, both successfully executing. **PASS**.

---

## 5. Readiness and Operational Checkpoint

- The measurement harness `/work/measure_harness.py`, controls `/work/measure_controls.py`, runner `/work/measure_full.py`, and plan `/work/run-plan.md` are complete and verified.
- **Operational Constraint Observed:** Full-domain enumeration has NOT been executed. The workspace is halted at this operational checkpoint for coordinator review and freeze.
