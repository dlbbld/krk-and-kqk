# Stage-Three Access and Provenance Addendum (`access-stage3.md`)

- **Date (UTC):** `2026-11-26` (Stage 3 timestamps from runtime metadata: `2026-11-26T16:38:15Z` through `2026-11-26T16:42:00Z`).
- **Preservation of Frozen Stage 1 and Stage 2 Artifacts:** All Stage 1 files (**[access.md](file:///work/access.md)**, **[reading.md](file:///work/reading.md)**, **[selector.py](file:///work/selector.py)**, **[generate_games.py](file:///work/generate_games.py)**, **[games.md](file:///work/games.md)**, **[usability.md](file:///work/usability.md)**) and Stage 2 files (**[measure_harness.py](file:///work/measure_harness.py)**, **[measurement.md](file:///work/measurement.md)**, **[access-stage2.md](file:///work/access-stage2.md)**), as well as the original inputs (**[prompt.md](file:///work/prompt.md)**, **[instructions.md](file:///work/instructions.md)**, **[02-measure.md](file:///work/02-measure.md)**), were kept strictly unchanged.
- **Assistant / Model / Provider / Version:** Antigravity assistant (Google DeepMind, Gemini model family, high-effort configuration indicated by runtime metadata). Exact underlying build/checkpoint and host infrastructure version remain not directly introspectable from inside the session.
- **New Inputs Read in Stage 3 (Code-Aware Comparison Stage):**
  1. **[03-compare.md](file:///work/03-compare.md)**: Stage 3 comparison instructions.
  2. **[author-graph-manifest.json](file:///work/author-graph-manifest.json)**: Manifest and provenance for the author's release build export (`author_candidate_git_commit: a9ccdb84779222d86f982b91f2cdb988f308e7df`, `runtime_source_identity: c2ae5cb5aed561e8`, `author_executable_sha256_raw: e2495d5c7108cefc5b94fdaf0adb3dc7fcfa56c43d475c503a04f1d253e6283f`).
  3. **[author-graph.tsv](file:///work/author-graph.tsv)** (SHA-256 `a58110db9ea7e06f35443825628a76ffb13b6eb6b5e2fc090c25da1a4e7ed761`, `122,720,949` bytes): Exact runtime graph exported by `target/release/kqk_daniel.exe --knight-follow graph`.
  4. **[03-author-source.zip](file:///work/03-author-source.zip)** (SHA-256 `547ccc5c737aae72a5aee334c174c596d01f9f73ce78d9a6cb67ce2381bb9d5e`), extracted to `/work/author-source/` using `python3 -m zipfile -e`:
     - `/work/author-source/src/kqk/knight_follow.rs`
     - `/work/author-source/src/kqk/geometry.rs`
     - `/work/author-source/src/kqk/position.rs`
     - `/work/author-source/src/board.rs`
     - `/work/author-source/src/bin/kqk_daniel.rs`
     - `/work/author-source/src/bin/support/measurement.rs`
  5. **Coordinator's Paired-State Comparison Outputs in `/work/paired-result/`:**
     - **[coordinator-paired.py](file:///work/paired-result/coordinator-paired.py)** (SHA-256 `eac41adac5c4ae660e8ea95a02b5778757f6a5fd49e5ab9761d7ee76c0389e4d`)
     - **[comparison-summary.json](file:///work/paired-result/comparison-summary.json)** (SHA-256 `d24dc36a71d70f910c6878c58f7210c44c91c9314db305e94e8f4d44d4fa837f`)
     - **[comparison-states.jsonl](file:///work/paired-result/comparison-states.jsonl)** (SHA-256 `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`, `0` mismatch records)
     - **[coordinator-first-reading-claims.txt](file:///work/paired-result/coordinator-first-reading-claims.txt)** (SHA-256 `0d239cc47fe80d2ed95054f93f420b688b2beced83762ba4d7e5a352717145fe`)
- **Files Created in Stage 3:**
  - `/work/author-source/` (Extracted read-only copy of `03-author-source.zip`)
  - **[comparison-summary.json](file:///work/comparison-summary.json)** & **[comparison-states.jsonl](file:///work/comparison-states.jsonl)** (Copied from `/work/paired-result/` to `/work/` for top-level access)
  - **[comparison.md](file:///work/comparison.md)** (Code-aware Stage 3 comparison report)
  - **[access-stage3.md](file:///work/access-stage3.md)** (This Stage 3 access addendum)
- **Tools and Libraries Used in Stage 3:**
  - Built-in file and command tools (`read_file`, `write_file`, `run_command`).
  - Python 3 (`zipfile`, `selector.py`, `/work/chess` `python-chess`) and `sha256sum`.
- **Additional Inputs / Explanations Received in Stage 3:**
  - Stage 3 user prompt instructing to read `/work/03-compare.md`, inspect `/work/03-author-source.zip`, `/work/author-graph.tsv`, `/work/author-graph-manifest.json`, and `/work/paired-result/` (including `coordinator-first-reading-claims.txt`), verify how `coordinator-paired.py` pairs states/moves/replies/terminals/memories, distinguish the state counts with and without `last_rule` and clarify `multi_state_white_boards` / `multi_state_black_boards`, and write `comparison.md` and `access-stage3.md` while keeping all earlier stages frozen.
  - No web browsing or external/prior reviews were used.
