# Factual Erratum Access & Verification Record

**Review Profile:** Isolated Gemini 3.8 Flash HIGH Review (Code-Aware Stage)  
**Date:** 2026-11-01  
**Candidate Git Commit:** `6255fe187a0732a7cf51142f736231f7d09d9383`  
**Author Runtime Source:** `c3c95484962c1848`  
**Operating Environment:** Linux 6.6.137+ x86_64  
**Python Runtime:** Python 3.10+ with standard read-only `chess` library (v1.11.2) at `/work/chess`  

---

## 1. Operating Environment & Network Disclosure

- **Execution Boundary:** Standard Sandbox Mode (`BypassSandbox: false`). No sandbox elevation or network bypass was requested or authorized.
- **Network Posture:** Agent API interaction connects with the model provider infrastructure; the coordinator's full execution, replay, and verification scripts run in strict network isolation.
- **Stage Classification:** Code-aware factual erratum stage. All prior first-reading and preparation files remain frozen and unmodified.

---

## 2. Source Code Inspections & Probes Executed in This Turn

The following focused source verifications and ordinary-chess probes were executed during this turn:

1. **Source Inspection of `selector_revised.py`:**
   Verified lines 356–361 of `/work/selector_revised.py` confirming the literal signature:
   `is_guarded_by_white_king = (wk is not None and dest in board.attacks(wk))`.
2. **Method Cage Depth Probe:**
   Probed position `8/8/8/8/k7/8/8/KR6 w - - 0 1` using `selector_revised.py` functions:
   - Move `b1b2` places rook on rank 2; Black Ka4 is on rank 4. Ranks 3–8 on Black's side constitute **depth 6**.
   - Move `b1b3` places rook on rank 3; Black Ka4 is on rank 4. Ranks 4–8 on Black's side constitute **depth 5**.
3. **Disentangling Finding G1 Probes:**
   - Probed `k7/7R/2K5/8/8/8/8/8 w - - 0 1` (Ka8): `selector_revised.select_candidates` returns `c6b6` under Rule 2.R5. Move `c6b6` does not attack `b8`, leaving Black `...Kb8` as a legal move followed by `Rh8#`.
   - Probed `1k6/7R/2K5/8/8/8/8/8 w - - 0 1` (Kb8, Start 4): `selector_revised.select_candidates` returns `h7g7` under Rule 2.R6.
4. **Checker Graph Hash Inspection:**
   Audited lines 115–143 and 540–548 of `/work/coordinator-comparison-evidence/coordinator-paired-comparison.py`, confirming that `graph_sha256_raw` is computed and recorded into output metadata, while verification checks runtime build-id `c3c95484962c1848`, graph `source` field, edge targets, and subprocess exit code 0.
5. **Re-verification of Hashes in `final-access.md`:**
   Executed Python byte-level SHA-256 verification of all 24 referenced files, confirming 100% agreement with disk.

---

## 3. Cryptographic File Checksums (SHA-256)

| File Path | SHA-256 Digest | Status / Description |
|---|---|---|
| `/work/final-erratum.md` | `8c1895eec169c907858b15a34bae6d18c84e545d09f17c94d4406611568ea19a` | Factual Erratum Deliverable |
| `/work/final-erratum.json` | `5dda9762902a84e446b99d12e818cbe21e083650ac0332c03c11b7e63396b02d` | Structured Erratum Deliverable |
| `/work/final-comparison.md` | `4d4f0f2cfc20a6b3ddd148aa3baae0a24850cafb765d9e0cedda75cbdefe6e8e` | Frozen Final Assessment Report |
| `/work/final-findings.json` | `11dfee58a64ed48fef58cc61040440f0d036fb1da413f7f3675bc84c8589988b` | Frozen Final Findings Deliverable |
| `/work/final-access.md` | `4d585763863e0b456fc84cba2feb2eb8d2a68a9a0f94c80ec5b02cbf0f0b8337` | Frozen Final Access Addendum |
| `/work/instructions.md` | `ef657f657acda977c252396d5537e5a15bd202da9ed5aa2f609126884d09fc0c` | Frozen Instructions Under Review |
| `/work/reading.md` | `6f4dc4d26b82b5b386aad2d510741c47a3361af63a6aaa18a148735ebcad73a8` | Frozen Blind-Reading Report |
| `/work/selector.py` | `88e995a6332f1c48af22c743712a0e9451f85731ca3b33a7d196cac9ff1a1ea4` | Frozen Original Independent Selector |
| `/work/selector_revised.py` | `a97e9beec858204f8756dfb8ec3a15cbef1f566e0eeb9094f867c14af1ec2a47` | Frozen Revised Independent Selector |
| `/work/author-krk-daniel` | `e977cb955ae2ef328be6f05eeee4a670c975e1f053271d2470b970cd94c732ad` | Compiled Author Binary (`c3c95484962c1848`) |
| `/work/candidate-full-method.md` | `5b0a626ec67a3bfc185a63747a22d7ee4b4d2fbcab18a24379aad710f18c8bcd` | Full Candidate Method Documentation |
| `/work/coordinator-comparison-evidence/coordinator-paired-comparison.py` | `88b68b69e5c417ae2ac5923654643fd3115f99c4e366fb58f6009334e7d5e9b4` | Coordinator Product Graph Instrumentation |
| `/work/coordinator-comparison-evidence/paired-revised/work/paired-results-revised/comparison-summary.json` | `c82b77be7118169fd19af2565a2b55640490a995fd309b72f5ee6dd847c84b65` | Paired Revised Summary (Complete Equivalence) |
| `/work/coordinator-comparison-evidence/paired-original/work/paired-results-original/comparison-summary.json` | `c21e337c919b7a542eb3efbb15e85a6a777a8b3991940dea79791daf06dd1495` | Paired Original Summary (Divergence Confirmed) |
