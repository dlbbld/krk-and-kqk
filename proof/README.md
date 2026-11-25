# Proof-system backup for KRK half-board: feasibility probe

**Status: development experiment, started and paused on 2026-11-25.**
Nothing here is project evidence, and no proof of the method exists yet.
The project's statement that its verification is not proof-assistant
certified stays as it is.

Daniel asked whether the KRK half-board mating guarantee can also be proved
in a proof system, as an independent backup to the exhaustive graph check,
and how to go about it. This directory holds what was found before the work
was paused, so that it can be continued on another computer.

## The statement a proof would establish

From each of the 175,168 legal starting positions with White to move, every
game in which White plays a move the instructions permit and Black plays
any legal move ends in checkmate within 37 White moves.

Three things must be written in the proof system: the chess rules for king
and rook against king, the method (rules 0.1 to 2.F7, with the remembered
playing direction and manoeuvre step), and the proof.

## What is established so far

- **Size.** The half-board graph has 242,840 states (board plus method
  memory) and 1,100,296 edges. The existing binary exports it in about one
  second (`krk_daniel --half graph`; it printed build identity
  `b803a5c998ab9804`). This is a size reading, not a recorded measurement.
  For a proof system the domain is small.
- **Lean 4 works on the iMac.** Version 4.36.0, installed with
  `brew install elan-init`. No other proof tool was installed.
- **First independent agreement.** [Probe.lean](Probe.lean) defines a legal
  White-to-move position from the chess rules alone: three distinct squares,
  kings not next to each other, Black's king not attacked by the rook, with
  our king able to block the rook's line. Lean counts 175,168 such positions,
  the project's number.
- **Compiler-trusted check is fast.** [Native.lean](Native.lean) proves the
  count with `native_decide` in under one second. That kind of proof trusts
  Lean's compiler in addition to its kernel.

## The open measurement

[Kernel.lean](Kernel.lean) proves the same count with `decide +kernel`,
which relies on Lean's kernel alone. The run was interrupted on 2026-11-25
because the iMac was busy with other work; its duration is unknown.

The result decides how strong the cheap proof can be. It evaluates the
legality test on 262,144 piece placements. A complete proof would evaluate
move generation and the method's rules on 242,840 states with about 1.1
million edges, so it will cost more than this run; how much more is not
yet known.

## Routes under consideration

These are preliminary and have not been discussed with Daniel.

1. **Proof by computation.** Give every state a number (the remaining White
   moves) and let Lean check, state by state, that each permitted White move
   followed by each legal Black reply either mates or reaches a state with a
   smaller number. The top-level theorem then follows by a short induction.
   This is the cheap route. With the kernel alone it is the strongest form;
   with `native_decide` it also trusts the compiler.
2. **Proof from named lemmas.** State facts a player would recognise, for
   example: phase zero mates in three moves; phase one makes a half cage
   within four White moves; the rook is never captured; the depth of the
   half cage never grows. Let Lean check each over all positions and combine
   them by a short argument. This also explains why the method works. It is
   more work, and it needs a simple quantity that always decreases; whether
   one exists for this method is not known.
3. **A written mathematical proof**, formalised line by line. Not cheap.

Preliminary recommendation: route 1 first, as the backup layer; then add
lemmas from route 2 where they come cheaply.

## What a proof adds, and what it does not

It adds a third implementation of the chess rules and of the method, checked
by a small trusted kernel, with the theorem written out explicitly.

It does not remove the step from the written instructions to a formal
definition: the Lean definition of the method must still be compared with
the prose. For the backup to be independent, that definition must be written
from [the instructions](../docs/methods/krk-half-board-method.md), not from
the Rust controller. The session that wrote this probe read the instructions,
the verification notes and the Python graph verifier, and saw the controller's
state labels in the exported graph. It did not read the controller's source.

## Prior work

- Marić, Janičić and Maliković proved a variant of Bratko's KRK strategy
  correct in Isabelle/HOL with the Z3 solver (CADE 2015), with a bound of 33
  moves over the same 175,168 positions. Their later paper compares a plain
  program, a constraint solver and a proof assistant:
  <https://arxiv.org/abs/1801.07528>. Their proof follows route 2. Details
  of its size and effort were not verified here.
- Hurd built endgame tables in HOL4 that follow formally from the laws of
  chess: <https://gilith.com/papers/chess.pdf>.

## How to continue

Install Lean's version manager `elan` (<https://lean-lang.org/install/>);
the [lean-toolchain](lean-toolchain) file selects version 4.36.0.

In this directory:

```
lake build
```

builds the probe and the compiler-trusted proof and prints the count.

```
lake build Kernel
```

runs the open kernel measurement. Time it and watch its memory use; it
occupies one processor core.

Next steps after that, in order:

1. Record the kernel timing and choose between kernel-only and
   compiler-trusted computation.
2. Write the chess rules: White's and Black's legal moves, check, checkmate
   and stalemate. Compare the move counts with the exported graph.
3. Write the method from the instructions as the set of permitted moves in
   each state.
4. Prove the theorem by route 1, then compare states and bounds with the
   graph. Any difference is a finding to report, not something to repair
   silently.
