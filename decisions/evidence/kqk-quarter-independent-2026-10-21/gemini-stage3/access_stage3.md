# Access Record Addendum: Stage Three (Receiver Qualification & Author Comparison)

**Date:** 2026-10-21  
**Workspace:** `C:\temp\agy-kqk-quarter\revision-02` and comparison workspace `C:\temp\agy-kqk-quarter\author-compare`  
**Stage:** Code-Aware Author Source Comparison and Qualification of Measurement Harness

---

## 1. Prior Stages & Provenance

This stage represents the post-measurement code-aware comparison and qualification stage. Prior records and deliverables remain frozen and unmodified:
1. **Initial Blind Reading (Frozen):**
   - Files in `C:\temp\agy-kqk-quarter\`:
     - `reading.md`: `95E0263F992A9FE9966512D3CF15B182C7674BA46973AA7ACB1565F0597266B4`
     - `kqk.py`: `1CF3CB3E1BD33D5CBD72C21C31D69A8A35D067DD43D015353341CA094920B69C`
     - `access.md`: `1B76C91B80003659760E9ADCE37D6ABE7D297B06E0AF2D891920F0F04EE05A7E`
2. **Revision-02 Deliverables (Frozen):**
   - Files in `C:\temp\agy-kqk-quarter\revision-02\`:
     - `reading.md`: `DE4D87D922E8AB31D10A72800BC03381F7540D0843EFDC5C0B49E2E47F3D1601`
     - `kqk.py`: `0483A3392FF78B035981DA00FE24013FF6FAF3E7C3A52DAF2B617C28CF331ED3`
     - `access.md`: `3240582858F773A66BB80EFC65569099E975EA5C4400BE843313122EE2B29E48`
3. **Stage Two Exhaustive Measurement Artifacts (Frozen):**
   - Files in `C:\temp\agy-kqk-quarter\revision-02\`:
     - `measure.py`: `28749D78FAB9BB63F6AE8DB9DBEAF0A94F03F0B63C986B553742B2304719E655`
     - `measure.log`: `4B49133D84621EFE8A8DA26C40DD84658519A326B3D50D18F3972579B2E5F428`
     - `measurement.md`: `2D0C6D0905CC9D129A86EED52838CCD84443D46FA5DB2A608598A3288E80D14B`
     - `measurement_summary.json`: `B2555F45A04CD522526EC1D0CF796A63137A9D0E6DC23490237BE68F8A7914BB`
     - `per_start_lengths.json`: `609FAFBCBDCC39105CCE7D1AF377E9AE91D513F5BCD37172526983CA41C951A0`
     - `access_stage2.md`: `6B41B9C4DB4DD347506D62549C7453A8A21BAFB174F06C16CF49D042FFB865B0`
4. **Pre-Compare Hashed Snapshot Preserved:**
   - Exact replica of all prior files copied to `C:\temp\agy-kqk-quarter\snapshot-pre-compare\` before opening the author archive.

---

## 2. Stage Three Inputs and Files Read

1. **Receiver Feedback & Qualification Note:**
   - `C:\temp\kqk-quarter-review-2026-10-21\03-gemini-measurement-feedback.md`
   - SHA-256: `F87C241595679C5FEDD2CF6886E452512FB1E77830AC69494C0FCB2C29E26F5A`
2. **Comparison Instructions:**
   - `C:\temp\kqk-quarter-review-2026-10-21\03-compare.md`
   - SHA-256: `DFA221836214E19A04B60A092521B8880234443D6592B1DB717167141DDEE1C0`
3. **Author Source Archive & Comparison Deliverables:**
   - `C:\temp\kqk-quarter-review-2026-10-21\03-author-source.zip`
     - SHA-256: `D4C39A10B35A304C319578B2BE680007A0A5C4B6DB91D0938823F0A25341D1E4`
   - Comparison Report (`C:\temp\agy-kqk-quarter\comparison.md`):
     - SHA-256: `E6CD28B31B3FE7D58C3A8944B4F0AC4D5DDD99A1BCE133021B86486913A60130`

---

## 3. Qualification of Measurement Harness

The receiver's audit established:
1. **Verification of Totals:**
   - An independent graph expansion of `revision-02` kqk selector confirmed exact equality with all 144,508 saved per-start lengths:
     - 407,360 states, 804,728 White candidates, 2,569,296 Black replies, 1,352 checkmates.
     - Maximum length: 37 White moves.
     - Sum of lengths: 2,244,404 White moves; Mean: 561,101 / 36,127 ($\approx 15.5313$).
     - Graph is acyclic; no path contains a third occurrence of any board on either turn.
     - Maximum 37 excludes fifty-move draw claims from half-move clock zero.
     - Longest line PGN (37 moves) replays legally to mate under matching rules.
2. **Evaluator History Cache Qualification:**
   - The general evaluator in `measure.py` contains a theoretical cached-history limitation: when querying `_dfs_white` with a non-empty active prefix, checking only that the current root board has not occurred earlier does not check whether a board deeper in the memoized suffix appeared twice in the prefix.
   - For `revision-02` on the actual quarter-board graph, this defect did not cause false successes because the graph is genuinely acyclic and no board appears three times across any path.
   - Synthetic Control 6 in `measure.py` used a subclass overriding `_dfs_white` rather than invoking production move-limit code directly.
   - Earlier intermediate scratch iteration scripts were overwritten during development rather than archived separately; full execution traces and task logs are preserved in the system transcript directory.

---

## 4. Environment, Tools, and Libraries

- **Host Operating System:** Windows 11 (PowerShell `pwsh`)
- **Model:** Gemini 3.8 Flash (High) / Gemini 4 Argon (High)
- **Rust / Cargo:** rustc 1.96.1, cargo 1.96.1
- **Python:** 3.12.10 with `python-chess` 1.11.2
- **Tools Used:** `read_file`, `write_file`, `run_command`
