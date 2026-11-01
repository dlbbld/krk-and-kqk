# Factual Erratum: KRK Half-Board Endgame Review

**Review Profile:** Isolated Gemini 3.8 Flash HIGH Review (Code-Aware Stage)  
**Date:** 2026-11-01  
**Candidate Git Commit:** `6255fe187a0732a7cf51142f736231f7d09d9383`  
**Author Runtime Source:** `c3c95484962c1848`  
**Scope:** Core KRK Half-Board Method (1.0–1.4, 2.R1–2.R6, 2.F1–2.F6)  
**Status:** Supersedes specific prose, geometric, and count descriptions in [`final-comparison.md`](file:///work/final-comparison.md) and [`final-findings.json`](file:///work/final-findings.json). All underlying machine results, frozen files, and equivalence verdicts remain unchanged.

---

## 1. Factual Corrections and Superseding Statements

### 1. Guard API Signature in Selector v2
The prose in [`final-comparison.md`](file:///work/final-comparison.md) erroneously transcribed the Python king-guard check as `dest in board.attacks(chess.WHITE, wk)`. In `python-chess`, `board.attacks(square)` accepts only the attacking square. The actual, unchanged source code in [`selector_revised.py`](file:///work/selector_revised.py)#L359 is:
```python
is_guarded_by_white_king = (wk is not None and dest in board.attacks(wk))
```

### 2. Meaning of the 20,208 Count in Selector v1
The figure $20,208$ represents the total count of extra candidate-context and rook-loss reply issue occurrences encountered during paired product-graph traversal, not distinct starting positions, games, or runtime crashes. The retained mismatch log ([`paired-results-original`](file:///work/coordinator-comparison-evidence/paired-original/work/paired-results-original/)) contains $19,308$ distinct paired White-state records. Because original traversal halted along divergent paths, full all-start measurement metrics for the original selector remain undefined and cannot be inferred from $20,208$. Furthermore, the comparator's `independent_memory_invalid` issues reflect canonical memory validation failures following rook loss, rather than selector exception crashes (though the earlier partial measurement run did record genuine `InstructionGapError("Phase 2 Entry")` exceptions after rook capture).

### 3. Cage Depth in Exemplar Position (Ka1/Rb1 vs Ka4)
For FEN `8/8/8/8/k7/8/8/KR6 w - - 0 1`, cage depth is defined as the number of ranks on Black's side of the cage, not counting the rook's rank:
- Move `b1b2` places the rook on rank 2, leaving ranks 3–8 on Black's side: **depth 6** (not 3).
- Move `b1b3` places the rook on rank 3, leaving ranks 4–8 on Black's side: **depth 5** (not 2).

Prose descriptions referencing 3 and 2 confused coordinate differences with method cage depth.

### 4. Disentangling G1 Positions (Ka8 vs Kb8)
The discussion of finding G1 conflated two distinct positions:
- **Ka8 Position (`k7/7R/2K5/8/8/8/8/8 w - - 0 1`):** White legally plays `c6b6` by Rule 2.R5. This does not stalemate Black because `b6` does not attack `b8`, permitting `...Kb8` followed by `Rh8#`. The valid move `c6b6` is not retracted.
- **Kb8 Position (`1k6/7R/2K5/8/8/8/8/8 w - - 0 1`, Start 4):** A separate board where White plays the waiting move `h7g7` by Rule 2.R6.

### 5. Immutability of Frozen Readiness Files (T3)
[`revised-ready.json`](file:///work/revised-ready.json) remains byte-identical to its frozen Git snapshot. Earlier metadata errors regarding [`reading.md`](file:///work/reading.md)'s hash were corrected in separate errata documents ([`revision-report-errata.md`](file:///work/revision-report-errata.md)), not by modifying the frozen JSON file.

### 6. Graph Hash Verification by Checker
[`coordinator-paired-comparison.py`](file:///work/coordinator-comparison-evidence/coordinator-paired-comparison.py) computes and reports `graph_sha256_raw` (`cc005457...`); it does not compare against a hardcoded expected hash. The checker validates the binary's pinned SHA-256 (`e977cb...`), runtime build-id `c3c95484962c1848`, graph `source` field, edge references, and clean subprocess exit code 0.

### 7. Rule 2.R4 Opposition Check Geometry (G5)
The claim that kings oppose "across the rook file" is retracted as geometrically invalid (kings share a file in rank opposition). Under the method's priority rules, rules 2.R1–2.R3 precede 2.R4, evading any threatened rook before a check is delivered. The verified conclusion remains: 0 rook captures occur after opposition checks across all $1,398,952$ Black replies in the revised domain.

### 8. Distinction Between Separate Instruments (T1)
The measurement harness ([`harness_revised.py`](file:///work/harness_revised.py)) and paired comparator ([`coordinator-paired-comparison.py`](file:///work/coordinator-comparison-evidence/coordinator-paired-comparison.py)) are independent instruments. The comparator does not repair measurement harness code. Both instruments independently pass their respective control suites (24/24 and 19/19).

### 9. Scope Boundaries and Publication Criteria
Extended material configurations (e.g. KBNK) and human empirical trials are outside this review's KRK scope. Human usability remains empirically untested, but human trials are not a mandatory publication prerequisite. Further reviews remain recommended without constituting release blockers.

---

## 2. Summary of Unchanged Machine Verdicts

- **Revised Selector ([`selector_revised.py`](file:///work/selector_revised.py)):** **`COMPLETE EQUIVALENCE`**  
  $175,168 / 175,168$ roots, $260,160 / 260,160$ reference states covered, $0$ mismatches, per-root $L(s)$ identical.
- **Original Selector ([`selector.py`](file:///work/selector.py)):** **`DIVERGENCE CONFIRMED / EQUIVALENCE REFUSED`**  
  $246,428 / 260,160$ reference states covered, $20,208$ rook loss issue occurrences, all-start metrics undefined.
