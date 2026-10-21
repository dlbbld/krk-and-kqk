# Access Record Addendum: Revision 02

**Date:** 2026-10-21  
**Workspace:** `C:\temp\agy-kqk-quarter`  
**Revision Directory:** `C:\temp\agy-kqk-quarter\revision-02`

---

## 1. Post-Initial Inputs and Files Read

1. **File Read:**
   - `C:\temp\kqk-quarter-review-2026-10-21\01-gemini-L1-followup.md`
   - Received post-freezing of the initial artifacts (`reading.md`, `kqk.py`, `access.md`).

2. **Clarifications & Constraints in Input:**
   - Prompted to examine concrete position: `3k4/5Q2/2K5/8/8/8/8/8 w - - 0 1` (White: `Kc6`, `Qf7`; Black: `Kd8`).
   - Posed three specific questions on legality and checkmate status of `Qf7-d7`, attack on `e8`, and L1 wording ("without going past") vs. R2 ("without reaching or crossing").
   - Explicit instructions maintained:
     - Keep initial artifacts frozen and unchanged.
     - Zero access to author code, previous reviews, or other reviewers' findings.
     - No external engines or endgame tablebases used.
     - Do not run large census or random-game measurements to answer these questions; wait for the measurement prompt.
     - State the reason for revision and save revised code and reading in `revision-02`.

---

## 2. Reason for Revision

1. **Rule L1 Phrasing vs. Implementation Discrepancy:**
   - The supplied text for Rule L1 specifies: *"without going past Black's rank or file"*.
   - In contrast, Rule R2 specifies: *"without reaching or crossing"*, and Rule L2 specifies: *"retaining a one-line cage"*.
   - In the initial implementation, `kqk.py` erroneously applied `without_crossing_black(q_src, q_dest, bk)` to L1, which forbade moves landing on Black's rank or file (`df == bf` or `dr == br`).
   - Consequently, in position `3k4/5Q2/2K5/8/8/8/8/8 w - - 0 1`, move `Qf7-d7` (landing on Black's file `d`) was disallowed by L1.
   - Reaching Black's rank or file does not "go past" Black's rank or file. Forbidding reaching was an interpretation and implementation discrepancy inadvertently transferred from R2.

2. **Geometric Analysis Error in Initial Reading:**
   - Initial `reading.md` (Point 1) claimed that `1. Qf7-d7+` was not checkmate and that Black could play `1... Kd8-e8`.
   - On proper chessboard geometry, `Qd7` directly covers `e8` along the `d7-e8` diagonal, and `Kc6` protects `d7` while covering `c7` and `c8`.
   - Thus `Qf7-d7` is immediate checkmate (`Qd7#`).

3. **Correction in Revision 02:**
   - `revision-02\kqk.py`: Rule L1 updated to use `without_going_past_black(q_src, q_dest, bk)`, which allows landing on Black's rank or file while forbidding crossing past them.
   - `revision-02\reading.md`: Point 1 corrected to state that `Qf7-d7#` is immediate checkmate and that L1 permits landing on Black's line.

---

## 3. Cryptographic Hashes (SHA-256)

### Initial Frozen Deliverables (`C:\temp\agy-kqk-quarter\`)
- `reading.md`: `95E0263F992A9FE9966512D3CF15B182C7674BA46973AA7ACB1565F0597266B4`
- `kqk.py`: `1CF3CB3E1BD33D5CBD72C21C31D69A8A35D067DD43D015353341CA094920B69C`
- `access.md`: `1B76C91B80003659760E9ADCE37D6ABE7D297B06E0AF2D891920F0F04EE05A7E`

### Revision 02 Deliverables (`C:\temp\agy-kqk-quarter\revision-02\`)
- `reading.md`: `DE4D87D922E8AB31D10A72800BC03381F7540D0843EFDC5C0B49E2E47F3D1601`
- `kqk.py`: `0483A3392FF78B035981DA00FE24013FF6FAF3E7C3A52DAF2B617C28CF331ED3`
- `access.md`: (Computed upon file creation)
