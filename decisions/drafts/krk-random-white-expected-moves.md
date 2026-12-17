# Random White moves against best defence

**Working notes of 2026-12-15 to 2026-12-17.** Daniel asked how long White
needs to mate, on average, when White plays at random. A separate branch, `random-measure`, treats
the same question; only its final figure is compared below.

## The question

Start: White Kb1, Rc2, Black Kd3, White to move (`8/8/8/8/8/3k4/2R5/1K6 w - - 0 1`), mate in 16, a
longest KRK position.

- White chooses uniformly at random among its moves. Moves that stalemate or let Black's king capture
  the rook are excluded, so every remaining move still wins.
- Black plays tablebase moves: a reply with the greatest distance to mate.
- No 50-move, 75-move or repetition rule.
- Wanted: the expected number of White moves until mate.

Daniel's three questions, and the answers given in chat:

1. **Can it be computed exactly?** Yes, in principle. With a fixed rule for Black's ties the game is
   an absorbing Markov chain on the White-to-move positions. The expected number E satisfies one
   linear equation per position, E(p) = 1 + (1/n) · Σ E(position after Black's reply), with the sum
   over White's n moves and a mating move contributing nothing further. The solution is unique and
   rational, so an exact fraction exists. If Black's ties are resolved in the way that is worst for
   White, policy iteration over Black's choices gives that value.
2. **"Super memory" (White never returns to a position already seen).** The rule depends on the
   whole path, not on the position, so the chain above no longer applies; an exact value would need a
   state for every set of visited positions, which is out of reach. Monte Carlo simulation is feasible,
   but the rule needs a definition for the case where every White move leads to a position already seen.
3. **Does White mate with probability 1?** Yes. Every position has a forced mate in at most 16 White
   moves that works against every Black reply. Each of its moves is chosen with probability at least
   1/22, 22 being the most permitted White moves in any position, so each stretch of 16 moves mates
   with probability at least (1/22)^16 > 0. The positions are
   finite, so mate comes with probability 1 and the expected time is finite.

## What was computed

[build.py](../evidence/krk-random-white/build.py) builds the graph of all 175,168 White-to-move
positions with their 3,121,176 permitted moves and the distance to mate; the longest is 16 and no
position is unsolved. With Black playing tablebase moves, 113,512 positions can be reached from the
start.

- **Direct solution** ([expect.py](../evidence/krk-random-white/expect.py)): a sparse direct solver on
  all 175,168 equations ran for more than an hour without finishing and was stopped.
- **Iterative solution** ([expect2.py](../evidence/krk-random-white/expect2.py),
  [output](../evidence/krk-random-white/expect2-output.txt)): GMRES, restarted every 200 steps,
  tolerance 1e-13, at most 5,000 restarts.
  - Black choosing uniformly among his tablebase moves: after 12,116 seconds GMRES stopped at its
    limit without converging. Its last iterate gives about **2.77 × 10^10** White moves from the start,
    with the largest residual 2.7 × 10^-5.
  - Black choosing, among his tablebase moves, the one worst for White (policy iteration): ten
    iterations gave values between 1.12 × 10^12 and 1.36 × 10^12, with residuals near 10^-3. It was
    stopped after about 36 hours of processor time.

**The uniform figure has an error bound; the worst-case figures are not confirmed.** For this
chain the error of an approximate solution is at most the largest expected value times the largest
residual. A fact-check recomputed the residual of the saved uniform iterate exactly (1.96 × 10^-5;
the iterate file is not stored), so the start value lies between 2.77144 × 10^10 and
2.77155 × 10^10. The `random-measure` branch reports 27,714,941,952.37 for the same rules; that
branch was not otherwise compared. The worst-case values did not converge and remain unconfirmed.

The scripts keep the paths they ran with; the 108 MB graph file is not stored, build.py recreates it.
