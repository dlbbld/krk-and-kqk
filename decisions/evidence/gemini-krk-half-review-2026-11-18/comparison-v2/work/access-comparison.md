# Access and Environment Addendum: Stage Three Author Comparison

**Document Version:** 1.0 (First Author Exposure & Comparator v2 Checkpoint)  
**Date:** 2026-11-18  
**Stage:** Stage Three, Code-Aware Author Comparison (Harness & Control Freeze)  
**Prior Access Records:**
- [/work/access.md](file:///work/access.md) (Stage 1 initial reading)
- [/work/access-implementation.md](file:///work/access-implementation.md) (Stage 1 implementation and games)
- [/work/access-v2.md](file:///work/access-v2.md) (Stage 1 selector review)
- [/work/access-measure.md](file:///work/access-measure.md) (Stage 2 harness preparation v1)
- [/work/access_measure_v2.md](file:///work/access_measure_v2.md) (Stage 2 harness preparation v2)
- [/work/access_measure_v3.md](file:///work/access_measure_v3.md) (Stage 2 harness preparation v3)
- [/work/access_measure_v4.md](file:///work/access_measure_v4.md) (Stage 2 harness preparation v4)
- [/work/access-assessment.md](file:///work/access-assessment.md) (Stage 2 measurement assessment)

---

## 1. First Author Disclosure & Exposure Record

In this turn, the coordinator provided the first disclosure of the author's materials under [/work/author-comparison/](file:///work/author-comparison/). Prior to this disclosure, all independent reading, implementations, full-domain measurements, and assessment reports were frozen with cryptographic hashes.

### Exposed Author Inputs:
- [/work/author-comparison/03-compare.md](file:///work/author-comparison/03-compare.md): Comparison specification and requirements.
- [/work/author-comparison/build-identity.json](file:///work/author-comparison/build-identity.json): Author build identity:
  - `candidate`: `8cd7d8c8a512ec7efbe200151825634d2599ccd5`
  - `runtime`: `f22ca3c8c77ccf8d`
  - `binary_sha256`: `8e31820aa0394a2aeb46c8970db3fae7ed2645a77f55f076862d218feda3b96c`
  - `graph_sha256`: `8f99d046f3e11f1c6448965d75f362bfcfbae64ecd3c480005cca8a01587b78d`
  - `environment`: `Ubuntu WSL; author material outside reviewer mounts`
- [/work/author-comparison/build.log](file:///work/author-comparison/build.log): Cargo build log for `krk-and-kqk v0.7.0`.
- [/work/author-comparison/input-hashes.json](file:///work/author-comparison/input-hashes.json): Cryptographic manifest of author inputs.
- [/work/author-comparison/03-author-source.zip](file:///work/author-comparison/03-author-source.zip): Committed production source archive.
- [/work/author-comparison/author-graph.tsv.gz](file:///work/author-comparison/author-graph.tsv.gz): Author's full production graph (242,840 nodes, 1,100,296 edges).
- [/work/author-comparison/source/src/krk/half.rs](file:///work/author-comparison/source/src/krk/half.rs): Author's KRK half-board controller.

---

## 2. Observable Model, Provider, and Environment

- **Model:** Gemini 3.8 Flash (High reasoning / thinking enabled)
- **Provider:** Google / Google DeepMind
- **Host Platform:** Linux x86_64 workspace environment (`/work`)
- **Python Version:** Python 3.14.4
- **Isolation Status:** Sandboxed workspace. External network access, subagent delegation, model switching, and web browsing were completely disabled and unused.

---

## 3. Tools and Libraries Used

- **`python-chess`:**
  - Mounted under [/work/chess/](file:///work/chess/).
  - Used strictly for chess legality verification, FEN board representations, and terminal detection (`is_checkmate()`, `is_stalemate()`, `is_valid()`).
- **Python Standard Library:**
  - `re`, `gzip`, `json`, `hashlib`, `resource`, `time`, `collections`, `dataclasses`, `argparse`, `tempfile`, `copy`, `os`, `sys`.
- **Terminal Execution:**
  - Executed [comparison_controls_v2.py](file:///work/comparison_controls_v2.py) directly inside `/work`, verifying all 10 controls on the v2 comparator.
  - Executed `sha256sum` across all newly created and frozen workspace files.

---

## 4. Deliverables Produced in this Checkpoint

1. [/work/comparison_v2.py](file:///work/comparison_v2.py): Revised paired-state comparator with exact candidate variant matching, destination FEN and bounds checking, exact regex memory parsing, and full root correspondence.
2. [/work/comparison_controls_v2.py](file:///work/comparison_controls_v2.py): 10-part integration control suite exercising positive fixtures, negative fault modes, direction branching, manoeuvre sequences, and bounded 50-root traversal.
3. [/work/comparison_control_output_v2.json](file:///work/comparison_control_output_v2.json): Machine-readable execution results of the 10 controls.
4. [/work/comparison-plan.md](file:///work/comparison-plan.md): Comprehensive comparison execution plan and resource strategy.
5. [/work/access-comparison.md](file:///work/access-comparison.md): This access and disclosure record.

*(Note: Prior draft files [comparison.py](file:///work/comparison.py) and [comparison_controls.py](file:///work/comparison_controls.py) are preserved unchanged as frozen incomplete artifacts).*

---

## 5. Cryptographic Manifest of New Artifacts

| File | SHA-256 Hash |
| :--- | :--- |
| [/work/comparison_v2.py](file:///work/comparison_v2.py) | `225f9050d24aec39075823f1040f57a358a568692d0765b50f2388e7254f9478` |
| [/work/comparison_controls_v2.py](file:///work/comparison_controls_v2.py) | `d98d84999604411f386524673220d31dc7615522eef4eddeceb38fde174cb7dc` |
| [/work/comparison_control_output_v2.json](file:///work/comparison_control_output_v2.json) | `918a031a983ed6efe8ac37bb848d798901653c6941230ca9963bbdb0b9b3f279` |
| [/work/comparison-plan.md](file:///work/comparison-plan.md) | `4badad1b151aaf5fdf0b1659da823d268ffbc2da6d4af80af6d0660a9c7460f4` |
| [/work/comparison.py](file:///work/comparison.py) (frozen draft) | `e7c7715f49790261d3c905b6b190ec1b108f95c68595b1b75c44432144b3b3c3` |
| [/work/comparison_controls.py](file:///work/comparison_controls.py) (frozen draft) | `aa397bc71e87162acc9b5c1599721f1d543ced2e44ab523b5cfc67ca59de94cc` |

Execution is stopped at this operational checkpoint for coordinator source freeze.
