# KQK half-board: startup investigation

Development research, 2026-10-14. No new playing method is adopted here.

Daniel proposed adapting the KRK half-board method for a queen, possibly removing
phase zero and replacing cage preparation with a first-move cage-building task.
This check addresses availability of that first queen move and the safety of a
literal B1 adaptation. It does not measure a complete method or human usability.

## Definition and scope

Use the half-board definition: a rank cage exists when the queen's rank strictly
separates the kings, and a file cage when its file strictly separates them.
Depth counts the ranks or files on Black's side, excluding the queen's line.
These are not the rectangular cages or size-validity rules of the cage-knight
method.

Enumerate every legal KQK White-to-move position, including positions where the
queen is attacked. For each legal queen move forming either cage, independently
classify the resulting Black-to-move position as queen capture available,
continuing play, checkmate or stalemate. A usable move here means no available
queen capture and either continuing play or checkmate. Every continuing usable
cage retains its separating axis after every legal Black reply.

## Results

| First-move availability | Positions |
| --- | ---: |
| All legal starts | 144,508 |
| Already have a geometric half-board cage | 70,448 |
| Have no geometric half-board cage | 74,060 |
| Uncaged: no queen move forming even a geometric cage | 120 |
| Uncaged: no cage-forming queen move safe from capture | 424 |
| Uncaged: no usable cage-forming queen move, counting mate as usable | 448 |
| Uncaged: no usable cage-forming queen move or queen mate outside that definition | 408 |
| Uncaged: no usable cage move by either White piece or queen mate | 296 |

The failure counts overlap; they are not categories to add together. Every
already-caged start has a queen move leaving safe continuing cage play.

Counterexample: **White Ka1/Qh3, Black Kc2, White to move**. A separating rank
does not exist between ranks 1 and 2. The only separating file is b, and the
queen can reach only b3 on it. **Qb3+ Kxb3** loses the queen. No king move builds
a cage either, and there is no mate in one. Thus the one-move claim fails even
if the cage-building task may use either White piece or finish with mate.

A different obstruction: **White Kc3/Qh3, Black Ka2**. The only separating file
is b. The white king blocks Qb3, and neither queen diagonal reaches another
square of that file. No queen move forms even a geometric cage.

The literal queen version of B1 chooses the smallest safe rank cage and/or the
smallest safe file cage, retaining all tied choices. In **1,016 initially
uncaged positions**, that selection permits stalemate. For example, **White
Ka1/Qc1, Black Ka8** permits **Qc7 stalemate**, the sole smallest rank cage.
Capture safety and a separating line therefore do not suffice as the queen's
playing instruction. Excluding stalemate in a checker does not make that test
part of an adopted method; the eventual written rule must specify the intended
selection or geometry.

All **376** legal starts with Black in a corner and White's king two squares
away along a bordering edge have a queen mate in one. In **240** of them, no
mating queen move also satisfies the separating-line cage definition. Startup
and mating instructions must therefore allow a finish whose resulting position
is not a half-board cage.

## Consequences for the draft

Use the KRK half-board phase structure as a starting point for discussion,
then derive the queen's actual rules phase by phase. The first cage-building
task needs preparation in some positions. Later tightening, evasion, checking,
king-approach and waiting rules also need queen-specific checking; the extra
diagonals change Black's available replies.

This result neither establishes nor rules out a method without a separate phase
zero. A normal queen rule might absorb the corner finish. Decide this only after
the draft explicitly handles those starts and all its permitted continuations
have been checked. No existing startup rule has been removed.

Keep the future controller at `src/kqk/half.rs`, with its own rule selection,
phase transitions and state. Reuse mechanics through common modules, rather
than invoking `krk::half` or `kqk::cage_knight`. Any extraction used by existing
methods needs checks that their permitted moves and continuations are preserved.
This investigation changes no Rust source or existing playing instructions.

## Reproduction

The checker and unchanged runtime source are retained in commit
`6d1b001aea2ec298bb699877f804b91957963c57`.
The contextual runtime source identity is `4034ef255d2957b4`; this investigation
runs a separate Python model and does not execute or measure a Rust build.

Run `python tools/checks/kqk_half_startup_check.py` with python-chess `1.11.2`.
The default output is ignored `target/kqk-half-startup.json`. The checker verifies
that its own file and the runtime source files match their retained HEAD snapshot
before recording results. The recorded output is
[kqk-half-startup-results.json](evidence/kqk-half-startup-results.json).
Compare counts and checker identity when reproducing from a later commit that
retains identical source; the reported commit will then differ.

Checker SHA-256, with UTF-8 bytes and LF line endings:
`5ad187f3949b3eb255c47ffe7669c0eb3a56bd8899ba93e44d5ee93daad6fd03`.
This is a raw checker-file hash after the stated line-ending normalization,
not a Git commit or a runtime source identity. The measured file exactly
matches the LF blob in the retained commit.
