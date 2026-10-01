# Handover — bring the quarter-board method to the end

Written 2026-09-28.  Read this, then `docs/krk-quarter-board-method.md`.  The
half-board method is finished and reviewed three times; the quarter-board method is
where the work is.

## Task 0, and it comes before the method work: separate the two methods

Daniel asked whether the quarter-board method should get its own repository.  **No —
one repository, but the two methods must share no method code.**  Extract the common
code as common code, then have each method use it.  That is Daniel's instruction of
2026-09-28 and it is the groundwork for everything below.

A separate repository would duplicate the cage vocabulary, `tools/krk_graph.py`, the
PGN wrapper and the validator, and make the quarter-versus-half comparisons
cross-repo, for nothing the extraction does not give.

### What the split looks like, measured

`src/bin/krk_daniel.rs` is 8,072 lines and 168 top-level items.  Reachability from
`quarter()` and from `daniel2()`, with comments stripped so prose cannot fake a call
edge:

| | items | ~lines |
|---|---:|---:|
| genuinely shared primitives | 40 | 1,455 |
| half-board only | 32 | 1,130 |
| CLI, audits, modes, reports (reached from neither) | 42 | 3,382 |

**The quarter method has no exclusive set of its own yet, and that is the finding**:
`daniel2()` reaches `quarter()`, so everything the quarter method touches is also
reachable from the half-board side.  Two things cause it, and they are the first two
things to fix:

1. **`Cfg` is one struct for both methods** (`src/bin/krk_daniel.rs:269`), carrying a
   `quarter: bool` flag at line 324 alongside the half-board's own flags.  Split it
   into a shared part plus `QuarterCfg` and `HalfCfg`.
2. **`composed()` dispatches to either method** on that flag.  The two callers should
   choose their method themselves instead.

### The order to do it in, and what to verify after each step

Each step must end with the same figures and a green harness, or be reverted:

    ./target/release/krk_daniel selftest        # quarter 21.006/32, half 16.322/33
    ./target/release/krk_multi audit-stateful   # 190,512, 21.818, worst 47
    ./target/release/krk_multi prose-cmp        # 0 differences
    .venv/bin/python tools/krk_validate.py --quarter
    .venv/bin/python tests/evidence_harness.py

1. **`src/lib.rs` with `pub mod core;`** — move the 40 shared items (board geometry,
   move generation, FEN and naming, the DTM solver, the audit and report plumbing)
   into `core`, leaving both methods importing them.  Nothing else moves.
2. **`pub mod half;`** — move the 32 half-board items and `daniel2()` out.
3. **Split `Cfg`**, then **`pub mod quarter;`** — with the flag gone, the quarter
   method's own set finally exists and can move.
4. **Retire `composed()`** in favour of each binary calling its own method.
5. **`krk_multi.rs` stops including `krk_daniel.rs` by `#[path]`** and uses the
   library instead.

### The hazard that will bite: the source digest

Provenance is a digest over **one file**, `src/bin/krk_daniel.rs`: the binary's
`build_id()`, `tests/evidence_harness.py`'s `_source_digest()`, and every published
game's `Annotator`.  Splitting the file changes what "the source" means, so that
definition has to move with it — cover the library's files, in a fixed order — and
all 56 games need one final re-stamp.  Do that as its own commit, after the code
moves and with no behaviour change in the same commit, so the digest change is the
only thing in the diff.

## Where the quarter-board method stands

**The program is complete and always has been**: `krk_daniel --quarter` mates from
all 175,168 positions, mean 21.006 White moves, worst **32**, none over fifty.  (The
47 belongs to the half-board method.  Do not mix them up; it wasted an hour on
2026-09-28.)

**What was finished on 2026-09-28** — rule 1:

- Daniel ruled that the method must not depend on a mate-in-one search: it plays
  only the two mates its own geometry gives.
- Without any mating rule (`QCHECK=0`) the method converts **0.0000%** — nothing
  else in it ever plays the mating move.  That is why the rule exists.
- `quarter_check` in `src/bin/krk_daniel.rs` states the two shapes geometrically:
  the kings in **opposition**, two apart on a line with the black king on the last
  line (1,176 positions); and the black king in a **corner** with our king a
  **knight's move** away (336).  Play reaches 140 of those 1,512; the rest are
  starting positions only.
- It plays the **same move as the old search in all 175,168 positions** — 0
  differences — so no figure that does not name the rule moved.  `QMATE1=1` restores
  the search.

**What that cost in re-stamping**, all done: the rule's label in `QNAMES`; the
validator's label list, census count, rule-row constant and per-root census digest;
`EXPECT_GAMES` 54 → 56; the publication inventory's rows and its declared count; four
harness fixtures that pinned the old label; and two derived guard codes in
`tests/guard-manifest.txt`.  The **action-map digest is untouched** — the independent
evidence that no move changed.

## What is left, in the order to do it

1. **Write the remaining rules out.**  `docs/krk-quarter-board-method.md` has the
   cage definition and rule 1.  The rest exist only in the program.  Read them from
   `quarter()` in `src/bin/krk_daniel.rs`; their labels and per-rule counts are in
   `docs/krk-quarter-method-audit.md`, and `krk_daniel --quarter qrule` gives the
   rule and move for any position.  The order is: setup (protected square, then the
   file-then-rank route), same-line step-off, cage creation, shrink, corner finish, the
   confinement rule, close in, opposition post and the step toward it, waiting move.
2. **Get Daniel to rule which choices are free.**  Every figure the quarter method
   has is the single move the program picks.  It has **never been measured
   multi-valued** — no "every allowed move must mate" audit exists for it, unlike the
   half-board method.  Until that is done its instructions cannot be trusted the way
   the half-board's are.  Seven of its rules are recorded as claimed but not
   established in `docs/for-daniel-open-decisions.md`.
3. **Then build the multi-valued audit**, the way `src/bin/krk_multi.rs` did for the
   half-board: the position plus whatever the player must remember, every allowed
   move played against every defence, the longest line reported.  Expect the same
   two discoveries as last time: a choice the program silently resolves, and a rule
   whose words are looser than the code.

## How to work on it without the traps that bit this session

- **The two methods share one file and one evidence corpus.**  Any change to
  `krk_daniel.rs` re-stamps every published game in `docs/`, half-board included.
  Run `tools/regen_published_games.py --check`, then with `KRKDUMP=1`, and check the
  diff touches only `Annotator` and `[Round "N"]` lines.
- **Four gates will refuse you, and each one is right**: `EXPECT_GAMES`, the
  inventory's placement rows, the inventory's declared count in its own header, and
  the validator's pinned constants.  Do not force any of them; make each edit
  deliberately and say why in the commit.
- **A rename disarms tests silently.**  Renaming rule 1 made three mutation fixtures
  apply nothing, a rotation fixture select nothing, and a count-header mutant write
  the count that had become correct.  After any rename, run the harness and read
  every "was accepted" as "the guard was never given a mutant".
- **One live harness failure is NOT quarter-board work.**  The harness stands at
  **97/98**; the one red is `no move notation outside a complete PGN was 197 loose`,
  and all 197 are in `docs/krk-half-board-method.md`, from two hand-written `~~~pgn`
  blocks added by `358853a`.  They carry only a `[FEN …]` header and hard-wrapped
  moves, so they do not parse as complete published games.  The content is right —
  the 47-move line regenerates identically through `tools/krk_multi_pgn.py` — so the
  fix is to re-emit both with full headers, which makes them published games and
  takes the corpus 56 → 58 with two new inventory rows, or to remove them.  That is
  the half-board document's business and Daniel asked for those examples, so it is
  Daniel's call, not a quarter-board task.
- **`krk_multi` is the half-board method's audit.**  It compiles `krk_daniel.rs` as a
  module.  Nothing in it is about the quarter method yet; step 3 above is where that
  changes.

## The commands worth knowing

```bash
cargo build --release --bin krk_daniel --bin krk_multi
./target/release/krk_daniel selftest
./target/release/krk_daniel --quarter --depth=7 --cut=7 full
QCHECK=0 ./target/release/krk_daniel --quarter --depth=7 --cut=7 full   # 0.0000%
printf '8/8/8/8/8/1R6/8/k1K5 w - - 0 1\n' | ./target/release/krk_daniel --quarter --depth=7 --cut=7 qrule
.venv/bin/python tools/krk_validate.py --quarter
.venv/bin/python tests/evidence_harness.py
printf '8/8/8/8/2k5/8/3K4/R7 w - - 0 1\n' | .venv/bin/python tools/krk_pgn.py --quarter
```

Every line shown to Daniel comes from `tools/krk_pgn.py` or
`tools/krk_multi_pgn.py`, complete, with headers, never hand-typed.  Every position
is a FEN.  Both are binding rules in `CLAUDE.md`, and the harness enforces them over
`docs/`.
