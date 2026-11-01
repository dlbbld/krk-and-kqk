# Knight Push overall development audit — 2026-10-28

Candidate: `852249f4d8c554235ba9792696364fbcff8d6587`.
Runtime source identity: `1785c5ee1ee72bd7`.
Supplementary checker: `f565714baa84ca09abc9c7a938321b1a13ca18f3`.
The candidate's playing document and all 22 runtime files remain unchanged.

Daniel requested another thorough overall review before a fresh independent
AI review, potentially with Grok. This audit covers instructions, controller
separation, document alignment, all choices/replies, terminal and phase
semantics, draw histories, symmetry, finishing definitions, support tools and
the staged review inputs. It adopts no playing change.

## Outcome

No losing case or controller/instruction mismatch was found. Knight Push has
its own four-phase controller and held direction; neither it nor its geometry
delegates playing decisions to another method. Shared cage and finishing
vocabulary does not establish historical originality or observed usability.

| Check | Result |
| --- | --- |
| Knight Push universally mating / legal starts | 144,508 / 144,508 |
| Maximum White moves | 30 |
| Sum of per-start longest White-move lengths | 1,877,140 |
| Mean per-start longest White-move length | 12.989869072992498 |
| Reached position-and-method states | 213,252 |
| Document-model paired states | 288,352 |
| Document-model gaps / mismatches | 0 / 0 |
| Supplementary rule/move/continuation combinations | 536,984 |
| Eight-transform symmetry state comparisons | 1,706,016 |
| Own finish detector versus definition/table | 144,508 positions; 896 final cages; 0 differences |
| Third board visit on one path, White or Black turn | 0; 250 controls pass |
| Independent chess replay | All seven method variants' complete graphs pass |
| Longest-line games replayed legally to mate | 400 per variant; 2,800 method games |
| Cross-method live checks | 32 / 32 pass |
| Rust tests | 130 pass, including 24 Knight Push instruction tests and 2 CLI tests |
| Python tests with WSL build locations | 75 pass |
| Release build, formatting, Clippy with warnings denied, document gates | Pass |

The mean weights every legal starting board once and takes its longest
continuation over all permitted White choices and legal Black replies. It is
not average random or human play. The clock starts at zero. The bound supplies
no measured allowance for mistakes.

The other method variants retain their maxima: KRK half-board 47, its optional
optimization 31, KRK quarter-board 36, KQK Knight Approach 33, KQK half-board
47 and KQK quarter-board 37. The seven-variant scope excludes the separate
historical mandatory-one-strip experiment.

This is code-aware verification. The document model comes from the development
process, and neither it nor this audit supplies a blinded independent review
or actual human practice. The publication-readiness gate remains unmet.

## Open support work

- **KP-R1:** Add Knight Push selection to the PGN export interface and explicit
  Knight Push filename/selector routing to `example_games_check.py`. The current
  exporter selects only Knight Approach or queen half-board; an unrecognised
  example filename falls back to KRK half-board. Add and graph-replay fresh
  teaching PGNs covering held rank/file play, inversion, waiting and long
  defence. The retained longest witness below is evidence, not a completed
  teaching example in the method document.
- **KP-R2:** Integrate the supplementary checker into routine verification, or
  extend the shared finishing-table checker to include Knight Push's own
  detector. The shared checker currently names only Knight Approach and queen
  quarter-board. This audit closes the immediate coverage gap with a direct
  full-domain comparison; the detector needed no correction.
- **KP-R3:** Update the current review guide's five-entry packet table and
  README's five-method exporter description. The actual builders support six
  methods. Distinguish standalone Knight Push review from Daniel's existing
  ordered five-method round; preserve historical release counts and frozen
  inputs. No change to the ordered-round policy is adopted here.

These tasks are stated in full in `TASKS.md` and do not depend on temporary
review correspondence.

## Direction-specific scope

FR1 creates only a queen one-rank quarter cage; FF1 creates only a queen
one-file quarter cage. FR2/FF2 retain their previously approved conditions and
can create the opposite one-line orientation, including the final cage.

For example, start with Ka1/Qb5 against Kg6:
`8/8/6k1/1Q6/8/8/8/K7 w - - 0 1`. A1 permits Qe5, ...Kh7. The equal
four-by-four cage permits rank play. FR1 cannot make a one-rank cage in one
queen step, and FR2 permits Qg5, ...Kh8. This creates the h8 final **one-file**
cage while retaining four ranks. The complete graph's witness is
1241 → 144703 → 1426; node 188059 has the same choice with held rank memory.
The file reflection is analogous.

This matches the literal current instructions; it is not a losing line or a
proposed replacement rule. Do not state the broader claim that every one-rank
cage originates exclusively in rank play, or vice versa. No global orientation
restriction was added during this review.

## Retained evidence and reproducibility

The [evidence manifest](evidence/knight-push-overall-review-2026-10-28/manifest.json)
records normalized-LF SHA-256 hashes of committed runtime, checking, test and
method files, raw retained-artifact hashes, exact candidate/checker identities,
execution versions and the one initial environment-path failure. In addition:

- [Supplementary symmetry/geometry/finish receipt](evidence/knight-push-overall-review-2026-10-28/geometry-symmetry-finish.json).
- [Document-model receipt](evidence/knight-push-overall-review-2026-10-28/live/knight-push-document-model.json).
- [Live-check summary](evidence/knight-push-overall-review-2026-10-28/live/summary.json).
- [Full-graph replay logs and orchestration results](evidence/knight-push-overall-review-2026-10-28/validation-summary.json).
- [Both-turn board history](evidence/knight-push-overall-review-2026-10-28/live/board-history-kqk-knight-push.json).
- [One current 30-move witness](evidence/knight-push-overall-review-2026-10-28/longest-30.pgn), matched against the current producer and replayed legally to mate without repetition or fifty-move draw.
- [Reusable supplementary checker](../tools/checks/knight_push_review_check.py).

The graph SHA-256 is
`b80aac60aff1c20c8cf75e6bb938332beede845e1767fdc31adcd3fbc0089b27`.
The KQK executable SHA-256 is
`519b0164ea569f36ca1c0a953f7dd06ed63b4e44794fc3a71b0368f976ef072b`.
These are distinct from the Git commit and runtime FNV identity.
The evidence directory has Git `-text` attributes, preserving the exact raw
artifact bytes and their hashes across Windows checkouts. Source/checker
dependency hashes explicitly normalize CRLF to LF; retained driver hashes are
raw bytes, with their line-ending forms recorded in the manifest.

Execution used Ubuntu through WSL, Python 3.14.4, chess module 1.11.2 and
Rust/Cargo 1.96.0, with the separate `target/wsl-tests` build. Windows security
settings and native build artifacts were preserved; native Windows Rust
execution is not claimed. The first Python suite found two missing legacy
`target/release/krk_multi` paths. All 75 tests then passed with only that test
helper's binary location routed to the WSL build. Both logs are retained. The
original overall wrapper therefore exits 1 from the retained initial result;
none of its seven graph replays or 32 live checks failed.

At recording, committed blobs were compared with the measured files using
CRLF-to-LF normalization, including exact equality of all runtime files with
candidate `852249f`. An initial raw WSL Git working-tree diff treated Windows
CRLF as changes; that attempt was not accepted as evidence. The final recording
driver uses normalized committed archive bytes. No source was rewritten to
satisfy the check.

To reproduce the supplementary check from its retained checker commit in WSL:

```text
cargo build --release --bins --target-dir target/wsl-tests
./target/wsl-tests/release/kqk_daniel --knight-push graph > target/knight-push-review.tsv
python3 tools/checks/knight_push_review_check.py --graph target/knight-push-review.tsv --binary-dir target/wsl-tests/release --output target/knight-push-review-fresh.json
```

The retained `drivers/` contains the exact orchestration and binary-location
adapters actually used. Copy them back to their original `target/` filenames
in a fresh checkout to reproduce those locations. The child adapter runs each
existing validator/checker unchanged and forwards supported `--binary-dir`
arguments; it does not alter playing rules. The unit-test adapter supplies the
one legacy example-generator binary path. Use a fresh output directory for
receipt-protecting checks, as the existing runner-maintenance task requires.
Rust command outcomes were captured in this development chat; no separate
Rust log was saved, and the manifest labels that provenance explicitly.

## Frozen independent-review inputs

The [initial packet](evidence/knight-push-overall-review-2026-10-28/review-packet/01-initial.zip)
is generated from candidate `852249f`, using the committed staged builder. Its
instruction SHA-256 with UTF-8 LF is
`99b0a95093e94a1b3a552b8369bcd6dcf240392c44db2eaa4818d08a314cf42e`.
The coordinator manifest retains all input, template and archive hashes.

Give a fresh isolated reviewer **only `01-initial.zip` initially**. The rest
of that directory is coordinator/later-stage material, including author code.
Do not supply this audit, existing results, examples or intended resolutions
before its initial reading and derivation are frozen. Freeze measurement
separately before comparison, and retain per-state candidate/reply/memory
comparison artifacts. No Grok or other independent AI was launched here.
