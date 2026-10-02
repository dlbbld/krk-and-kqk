//! Exact engine for king and queen against a lone king (KQK).
//!
//! This is the queen counterpart to `krk_daniel.rs`.  It is a fresh,
//! independent binary rather than an extension of the rook file: the two
//! pieces have different attack geometry (the queen also hits the
//! diagonals), different legal-position counts, and — per the project goal —
//! the queen method is expected to need *fewer* rules, not the rook's rule
//! set with a queen dropped in.  Sharing one file would also collide the
//! rook's method-keyed constants (case-inventory, guard-manifest, digests)
//! with the queen's; a separate binary avoids that entirely instead of
//! requiring every rook constant to be re-keyed by material first.
//!
//! Nothing here is sampled.  Every legal position is enumerated and every
//! black reply is expanded, exactly as in the rook engine.

pub use krk_and_kqk::board::{NPOS, adjacent, fx, fy, idx, mk, name, on, unidx};
use std::env;

// ---------------------------------------------------------------- primitives

/// Does the queen on `q` attack `t` (rank, file, or diagonal), with the white
/// king as the only blocker?
pub fn queen_hits(q: u8, t: u8, blocker: u8) -> bool {
    if q == t {
        return false;
    }
    let (qx, qy) = (fx(q), fy(q));
    let (tx, ty) = (fx(t), fy(t));
    let (dx, dy) = (tx - qx, ty - qy);
    if dx != 0 && dy != 0 && dx.abs() != dy.abs() {
        return false; // not on a rank, file, or diagonal
    }
    let (sx, sy) = (dx.signum(), dy.signum());
    let steps = dx.abs().max(dy.abs());
    let (bxr, byr) = (fx(blocker), fy(blocker));
    for i in 1..steps {
        if qx + sx * i == bxr && qy + sy * i == byr {
            return false;
        }
    }
    true
}

/// Legal with White to move: distinct squares, kings apart, Black not in
/// check (a position with Black already in check and White to move cannot
/// have arisen).
pub fn legal_wtm(wk: u8, wq: u8, bk: u8) -> bool {
    wk != wq && wk != bk && wq != bk && !adjacent(wk, bk) && !queen_hits(wq, bk, wk)
}

/// Legal with Black to move (White has just moved; Black may be in check).
pub fn legal_btm(wk: u8, wq: u8, bk: u8) -> bool {
    wk != wq && wk != bk && wq != bk && !adjacent(wk, bk)
}

pub fn white_moves(wk: u8, wq: u8, bk: u8, out: &mut Vec<(u8, u8)>) {
    out.clear();
    for dy in -1..=1 {
        for dx in -1..=1 {
            if dx == 0 && dy == 0 {
                continue;
            }
            let (x, y) = (fx(wk) + dx, fy(wk) + dy);
            if !on(x, y) {
                continue;
            }
            let d = mk(x, y);
            if d == wq || d == bk || adjacent(d, bk) {
                continue;
            }
            out.push((d, wq));
        }
    }
    for (dx, dy) in [
        (1, 0),
        (-1, 0),
        (0, 1),
        (0, -1),
        (1, 1),
        (1, -1),
        (-1, 1),
        (-1, -1),
    ] {
        let (mut x, mut y) = (fx(wq) + dx, fy(wq) + dy);
        while on(x, y) {
            let d = mk(x, y);
            if d == wk || d == bk {
                break;
            }
            out.push((wk, d));
            x += dx;
            y += dy;
        }
    }
}

/// Black replies. `true` in the tuple marks a capture of the queen.
pub fn black_moves(wk: u8, wq: u8, bk: u8, out: &mut Vec<(u8, bool)>) {
    out.clear();
    for dy in -1..=1 {
        for dx in -1..=1 {
            if dx == 0 && dy == 0 {
                continue;
            }
            let (x, y) = (fx(bk) + dx, fy(bk) + dy);
            if !on(x, y) {
                continue;
            }
            let d = mk(x, y);
            if d == wk || adjacent(d, wk) {
                continue;
            }
            if d == wq {
                out.push((d, true)); // queen is undefended here by construction
                continue;
            }
            if queen_hits(wq, d, wk) {
                continue;
            }
            out.push((d, false));
        }
    }
}

pub fn fen(wk: u8, wq: u8, bk: u8, wtm: bool) -> String {
    krk_and_kqk::board::fen_three(wk, wq, b'Q', bk, wtm)
}

// ------------------------------------------------------------- ground truth: DTM

/// Optimal-play DTM over all of KQK, by retrograde (backward-induction)
/// analysis — no tablebase is read or needed, exactly as the rook engine's
/// `optimal_dtm()`.  `wtm[i]` / `btm[i]` hold plies to mate, -1 unknown,
/// -2 stalemate (Black to move, no legal move, not in check).
pub fn optimal_dtm() -> (Vec<i16>, Vec<i16>) {
    let mut wtm = vec![-1i16; NPOS];
    let mut btm = vec![-1i16; NPOS];
    let mut wm = Vec::with_capacity(32);
    let mut bm = Vec::with_capacity(8);

    // Terminal: Black to move, no move, in check -> mate (0 plies).
    for i in 0..NPOS {
        let (wk, wq, bk) = unidx(i);
        if !legal_btm(wk, wq, bk) {
            continue;
        }
        black_moves(wk, wq, bk, &mut bm);
        if bm.is_empty() {
            btm[i] = if queen_hits(wq, bk, wk) { 0 } else { -2 };
        }
    }
    loop {
        let mut changed = false;
        // White to move: win if some move reaches a known-won BTM node.
        for i in 0..NPOS {
            let (wk, wq, bk) = unidx(i);
            if !legal_wtm(wk, wq, bk) || wtm[i] >= 0 {
                continue;
            }
            white_moves(wk, wq, bk, &mut wm);
            let mut best = i16::MAX;
            for &(nk, nq) in &wm {
                let v = btm[idx(nk, nq, bk)];
                if v >= 0 && v + 1 < best {
                    best = v + 1;
                }
            }
            if best != i16::MAX {
                wtm[i] = best;
                changed = true;
            }
        }
        // Black to move: value = 1 + max over replies, needs all replies known.
        for i in 0..NPOS {
            let (wk, wq, bk) = unidx(i);
            if !legal_btm(wk, wq, bk) || btm[i] != -1 {
                continue;
            }
            black_moves(wk, wq, bk, &mut bm);
            let mut worst = -1i16;
            let mut all = true;
            for &(d, cap) in &bm {
                if cap {
                    all = false;
                    break;
                }
                let v = wtm[idx(wk, wq, d)];
                if v < 0 {
                    all = false;
                    break;
                }
                worst = worst.max(v);
            }
            if all {
                btm[i] = worst + 1;
                changed = true;
            }
        }
        if !changed {
            break;
        }
    }
    (wtm, btm)
}

// ------------------------------------------------------- Daniel's candidate method
//
// Daniel's dictation (2026-09-06): reuse the KRK cage — our king outside it,
// our king not standing on either of its two walls — but built by the queen's
// rank and file exactly as it would be by a rook's.  Prefer a queen move that
// both creates (or shrinks) that cage AND lands the queen a knight's move from
// the black king; if none does both, take the best plain cage move; if no
// move creates a cage at all yet, bring the queen to a side of the board as a
// setup step.  When no queen move can shrink the cage any further, walk the
// king toward the black king instead.
//
// Confirmed against three of Daniel's own games (2026-09-06): every queen move
// but the mating one is knight-distance from the black king AND strictly
// shrinks the rank/file cage relative to its value before that move (the one
// apparent counterexample — a smaller cage was on offer via Qc7 in the first
// game — turned out to stalemate, which every move here is required not to).

/// The rank/file cage the queen cuts around the black king — identical in
/// shape to the rook's cage (`cage_size` in krk_daniel.rs): not a cage if the
/// black king shares the queen's rank or file, if our own king is inside the
/// rectangle, or if our own king stands on one of its two walls (which punches
/// a hole in it).  The queen's *extra* diagonal reach only ever restricts the
/// black king further, so this rank/file rectangle is a cage for the queen
/// whenever it would be one for a rook on the same square — this definition
/// does not need to be re-derived, only reused.
/// The cage's (file-span, rank-span) separately, rather than their product —
/// Daniel, 2026-09-08: "queen first reduces the number of files of the cage
/// if possible, otherwise reduces the number of ranks" needs the two counts
/// apart, not just the total square count `cage_size_q` returns. Same
/// rectangle, same three no-cage exceptions (shared file/rank with the black
/// king, our own king inside it, our own king on one of its two walls) —
/// `cage_size_q` is now just this function's product, not a re-derivation.
pub fn cage_dims_q(wk: u8, wq: u8, bk: u8) -> Option<(i32, i32)> {
    if fx(bk) == fx(wq) || fy(bk) == fy(wq) {
        return None;
    }
    let (qx, qy) = (fx(wq), fy(wq));
    let (bx, by) = (fx(bk), fy(bk));
    let (fl, fh) = if bx < qx { (0, qx - 1) } else { (qx + 1, 7) };
    let (rl, rh) = if by < qy { (0, qy - 1) } else { (qy + 1, 7) };
    if fx(wk) >= fl && fx(wk) <= fh && fy(wk) >= rl && fy(wk) <= rh {
        return None; // our own king is inside it
    }
    if (fx(wk) == qx && fy(wk) >= rl && fy(wk) <= rh)
        || (fy(wk) == qy && fx(wk) >= fl && fx(wk) <= fh)
    {
        return None; // our own king stands on a wall, which opens it
    }
    Some((fh - fl + 1, rh - rl + 1))
}

pub fn cage_size_q(wk: u8, wq: u8, bk: u8) -> Option<i32> {
    cage_dims_q(wk, wq, bk).map(|(f, r)| f * r)
}

#[inline]
pub fn is_knight_dist(a: u8, b: u8) -> bool {
    let dx = (fx(a) - fx(b)).abs();
    let dy = (fy(a) - fy(b)).abs();
    (dx == 1 && dy == 2) || (dx == 2 && dy == 1)
}

#[inline]
pub fn manhattan(a: u8, b: u8) -> i32 {
    (fx(a) - fx(b)).abs() + (fy(a) - fy(b)).abs()
}

/// Is `sq` safe for the queen: not capturable (the black king does not attack
/// it, or our own king defends it)?  Same formula as the rook's `rook_safe`.
#[inline]
/// Daniel's cage rule (2026-09-14): when the queen builds or shrinks the cage
/// it may not land adjacent to the black king unless our own king protects it.
/// There is no separate "the queen may not be captured" check anywhere in the
/// method and no stalemate check either; both filters, and the switches that
/// once turned them on and off, have been removed.
pub fn queen_protected_or_not_adjacent(sq: u8, bk: u8, wk: u8) -> bool {
    // QUEEN_SAFETY_ON is the control the document's counterfactual needed and the
    // binary could not express.  docs/kqk-cage-knight-method.md said "without the
    // rule above it would be [capturable], in 7,316 of them" and NOTHING in this
    // build could remove the rule, so that figure could be neither reproduced nor
    // refuted - which is exactly the kind of published number this project retracts.
    // It is a measuring switch only: the method never clears it, and
    // `queen_capture_check` sets it for its second pass and restores it.
    if !QUEEN_SAFETY_ON.load(std::sync::atomic::Ordering::Relaxed) {
        return true;
    }
    !adjacent(sq, bk) || adjacent(sq, wk)
}

/// Daniel's landing rule, on or off.  Always true in the shipped method.
pub static QUEEN_SAFETY_ON: std::sync::atomic::AtomicBool =
    std::sync::atomic::AtomicBool::new(true);

/// Is the black king stalemated after this move? NOT used by the method -
/// only by the measuring subcommands, which confirm the rules never produce
/// a stalemate on their own.
pub fn is_stalemate_after(nk: u8, nq: u8, bk: u8) -> bool {
    let mut bm = Vec::with_capacity(8);
    black_moves(nk, nq, bk, &mut bm);
    bm.is_empty() && !queen_hits(nq, bk, nk)
}

/// Daniel's "deadly embrace" (2026-09-07): the queen delivers mate ONE
/// square straight from the black king — orthogonally adjacent, same rank
/// or file, not diagonal — with the black king on an edge of the board and
/// the queen defended by our own king. Preferred over every other
/// mate-in-one square: played "completely independent" of whether some
/// other mate is also available, and only when no deadly-embrace mate
/// exists does the generic mate-in-one rule (any square) apply.
///
/// Confirmed against Daniel's own example: at
/// [FEN "8/8/8/8/6Q1/8/7k/5K2 w - - 18 10"] (one move before the mate in Daniel's
/// [FEN "8/8/8/8/8/6k1/8/KQ6 w - - 0 1"] game) both Qh4# and Qg2# are legal
/// checkmates, but only Qg2# is the deadly embrace — h2 is on the edge,
/// g2 is one square straight from h2 (same rank), and g2 is defended by the
/// king on f1. Qh4 shares the file but is two squares away, not one.
#[inline]
pub fn is_deadly_embrace(wk: u8, wq: u8, bk: u8) -> bool {
    let on_edge = fx(bk) == 0 || fx(bk) == 7 || fy(bk) == 0 || fy(bk) == 7;
    let one_square_straight = (fx(wq) == fx(bk) && (fy(wq) - fy(bk)).abs() == 1)
        || (fy(wq) == fy(bk) && (fx(wq) - fx(bk)).abs() == 1);
    on_edge && one_square_straight && adjacent(wq, wk)
}

pub fn deadly_embrace_mate(wk: u8, wq: u8, bk: u8) -> Vec<(u8, u8)> {
    let mut wm = Vec::new();
    white_moves(wk, wq, bk, &mut wm);
    let mut bm = Vec::new();
    let mut out = Vec::new();
    for &(nk, nq) in &wm {
        if nk != wk || !is_deadly_embrace(wk, nq, bk) {
            continue; // only a queen move can be this pattern
        }
        black_moves(nk, nq, bk, &mut bm);
        if bm.is_empty() && queen_hits(nq, bk, nk) {
            out.push((nk, nq));
        }
    }
    out
}

/// Rule 1, Daniel's, 2026-09-06: "if there's a mate in one, play it."
///
/// Deadly-embrace mates (above) are preferred, per Daniel's instruction
/// 2026-09-07. UNSPECIFIED, Daniel's call, NOT filled in here (Daniel,
/// 2026-09-06: he creates every rule; a gap is to be flagged, not
/// defaulted): which square to play when more than one NON-deadly-embrace
/// move mates, or when more than one deadly-embrace square does (measured:
/// never happens across all 144,508 positions, see `deadly_embrace_tally`).
/// This picks the first one `white_moves` happens to generate, which
/// carries no meaning — 992 of the 144,508 legal roots have more than one
/// mating square (`mate1_survey`), including the position one move before
/// the mate in each of Daniel's own three example games:
///   [FEN "8/8/8/8/1Q6/8/2K5/k7 w - - 0 1"]   mates: a4, b2, b1, a5, a3
///   [FEN "8/8/8/8/1Q6/8/k7/2K5 w - - 0 1"]   mates: a4, b2
/// (`kqk_daniel mates "<fen>"` lists every mating square for any position.)
pub fn mate_in_one_q(wk: u8, wq: u8, bk: u8) -> Option<(u8, u8)> {
    let embrace = deadly_embrace_mate(wk, wq, bk);
    if let Some(&mv) = embrace.first() {
        return Some(mv);
    }
    let mut wm = Vec::new();
    white_moves(wk, wq, bk, &mut wm);
    let mut bm = Vec::new();
    for &(nk, nq) in &wm {
        black_moves(nk, nq, bk, &mut bm);
        if bm.is_empty() && queen_hits(nq, bk, nk) {
            return Some((nk, nq));
        }
    }
    None
}

/// Candidate queen moves that are safe, do not stalemate, and create a cage —
/// paired with (creates-knight-distance, cage size, destination square) so the
/// caller can prefer knight-distance and then the smallest cage.
fn queen_cage_candidates(wk: u8, bk: u8, wm: &[(u8, u8)], cur_cage: Option<i32>) -> Vec<(bool, i32, u8)> {
    let mut out = Vec::new();
    for &(nk, nq) in wm {
        if nk != wk {
            continue; // a king move, not a queen move
        }
        // Daniel's cage rule, 2026-09-14: when the queen builds or shrinks the
        // cage it may not land adjacent to the black king unless our own king
        // protects it. Part of the cage rule, not a separate check applied to
        // every move: at White's move the queen is never adjacent to the black
        // king (that would be check), so a king move cannot expose it, and a
        // mating move by definition cannot be answered by a capture.
        if !queen_protected_or_not_adjacent(nq, bk, wk) {
            continue;
        }
        // A non-mating check is excluded from cage/shrink candidates: it does
        // not stick.  Measured 2026-09-06: a non-mating check on the black
        // king lets it "escape" to a square that is the mirror image of where
        // it came from, and the mirror-image check is then available right
        // back — an exact 2-cycle (e.g. wk=e2/wq=f2/bk=h1 <-> wk=e2/wq=f3/
        // bk=g1) that never lets the king approach. Excluding checks that are
        // not mate turns this from 78.42% into full completeness on the same
        // 144,508 positions.
        //
        // EXCEPT when there is no cage at all yet: Daniel, 2026-09-08 —
        // "if we're not yet in the L position, we establish the smallest
        // cage possible", and at [FEN "8/8/8/8/8/8/4k1K1/7Q w - - 0 1"] the
        // ONLY move that creates any cage at all is Qf1+ (a check, not
        // mate) — excluding it left zero cage candidates and fell through
        // to a king move instead. The oscillation the check-exclusion was
        // built to stop is specifically a check that keeps shuffling an
        // ALREADY-established cage sideways forever; a check that
        // establishes the very first cage is a different thing (there is
        // nothing yet to shuffle away from).
        // REMOVED on Daniel's instruction, 2026-09-12: "now remove 'a cage
        // move never gives a non-mating check'." It was never Daniel's rule -
        // it was introduced while formalising the method, to stop a corner
        // oscillation that otherwise held an earlier rule set at 78.42%.
        let _ = cur_cage;
        if let Some(cage) = cage_size_q(wk, nq, bk) {
            out.push((is_knight_dist(nq, bk), cage, nq));
        }
    }
    out
}

/// Pick the best of the candidates: knight-distance ones first, smallest cage
/// within the preferred group, ties broken by the lower square index (an
/// arbitrary but total order — Daniel has not yet ruled on a tie-break here).
pub static N_KD_PREF_CHANGED_PICK: std::sync::atomic::AtomicUsize =
    std::sync::atomic::AtomicUsize::new(0);

/// Picks knight-distance candidates first, then smallest cage, then (as a
/// now-mostly-inert tie-break — see below) same-side over crossing.
///
/// History: Daniel, 2026-09-08 morning, tried the crossing rule as a pure
/// tie-break here ("if two squares tie... we choose the one that does not
/// cross"), which measured incomplete at 94.13%. Superseded the same day
/// (afternoon, "back to... once the cage is built") by a HARD same-side
/// exclusion applied upstream, in `daniel_kqk`'s `all_cands` — every
/// candidate `best_cage_move` sees once a cage exists is already same-side,
/// so the `!same_side` key below is now a no-op there (still active for the
/// "no cage yet" case, where crossing is not yet meaningful anyway).
fn best_cage_move(wk: u8, wq: u8, bk: u8, cands: &[(bool, i32, u8)]) -> Option<(u8, u8)> {
    let key = |sq: u8, cage: i32| (cage, !same_side(wq, sq, bk), sq);
    let best_kd = cands
        .iter()
        .filter(|&&(kd, _, _)| kd)
        .min_by_key(|&&(_, cage, sq)| key(sq, cage));
    let best_any = cands.iter().min_by_key(|&&(_, cage, sq)| key(sq, cage));
    if let (Some(&(_, _, kd_sq)), Some(&(_, _, any_sq))) = (best_kd, best_any) {
        if kd_sq != any_sq {
            N_KD_PREF_CHANGED_PICK.fetch_add(1, std::sync::atomic::Ordering::Relaxed);
        }
    }
    let pick = best_kd.or(best_any);
    pick.map(|&(_, _, nq)| (wk, nq))
}

/// Daniel, 2026-09-12: "if there's a f***ing tie, then every move must
/// work." Stress-test for the arbitrary final tie-break in `best_cage_move`
/// (lower square index, among candidates already equal on cage size and
/// same-side) — same as `best_cage_move` in every other respect, but the
/// LAST tie-break is reversed (higher square index instead of lower). If
/// the exhaustive audit stays complete with this reversed, the tie was
/// genuinely free to break either way; if not, the original tie-break was
/// silently load-bearing and the rule as stated ("any tied square works")
/// was never actually true.
fn best_cage_move_rev(wk: u8, wq: u8, bk: u8, cands: &[(bool, i32, u8)]) -> Option<(u8, u8)> {
    let key = |sq: u8, cage: i32| (cage, !same_side(wq, sq, bk), std::cmp::Reverse(sq));
    let best_kd = cands
        .iter()
        .filter(|&&(kd, _, _)| kd)
        .min_by_key(|&&(_, cage, sq)| key(sq, cage));
    let best_any = cands.iter().min_by_key(|&&(_, cage, sq)| key(sq, cage));
    let pick = best_kd.or(best_any);
    pick.map(|&(_, _, nq)| (wk, nq))
}

/// Setup: no cage is reachable yet at all.  Bring the queen to a side of the
/// board (rank 1/8 or file a/h), among safe, non-stalemating destinations,
/// nearest to where the queen already stands.
fn queen_to_side(wk: u8, wq: u8, _bk: u8, wm: &[(u8, u8)]) -> Option<(u8, u8)> {
    let mut cands: Vec<(i32, u8)> = Vec::new();
    for &(nk, nq) in wm {
        if nk != wk {
            continue;
        }
        let on_edge = fx(nq) == 0 || fx(nq) == 7 || fy(nq) == 0 || fy(nq) == 7;
        if !on_edge {
            continue;
        }
        cands.push((manhattan(wq, nq), nq));
    }
    if let Some(&(_, nq)) = cands.iter().min_by_key(|&&(d, sq)| (d, sq)) {
        return Some((wk, nq));
    }
    // fall back further: any safe, non-stalemating queen move at all
    let mut any: Vec<(i32, u8)> = Vec::new();
    for &(nk, nq) in wm {
        if nk != wk {
            continue;
        }
        any.push((manhattan(wq, nq), nq));
    }
    any.into_iter().min_by_key(|&(d, sq)| (d, sq)).map(|(_, nq)| (wk, nq))
}

/// King march: no queen move shrinks the cage further.  Step the king one
/// square closer to the black king (Manhattan distance), safely and without
/// stalemating.
///
/// Sometimes no king move reduces that distance at all — not because the
/// king has nothing left to do, but because it is blocked on a rank or file
/// two squares from the black king and every square one square closer is
/// illegal (adjacent to the black king).  Measured 2026-09-06:
/// [FEN "8/8/8/8/2Q5/8/1K1k4/8 w - - 0 1"] is exactly this — kb2/kd2 share a
/// rank two apart, and the greedy rule fell through to an arbitrary square,
/// producing a cycle.  The fix is the same idea the queen itself already
/// uses for safety: aim the king at a square a KNIGHT'S MOVE from the black
/// king, which is always reachable from a direct-Manhattan-blocked post in
/// one step (b2 -> b1 or b3 here) and is a real step around the block.
/// Is the black king confined to EXACTLY a corner and the one square
/// adjacent to it along a rank or file — the shape Daniel's king-target-band
/// rule needs? Returns (corner, other) if so, in either order of which
/// square `bk` currently occupies.
fn corner_pair_confinement(wk: u8, wq: u8, bk: u8) -> Option<(u8, u8)> {
    let mut bm = Vec::new();
    black_moves(wk, wq, bk, &mut bm);
    if bm.len() != 1 || bm[0].1 {
        return None; // not exactly one quiet reply
    }
    let other = bm[0].0;
    let mut bm2 = Vec::new();
    black_moves(wk, wq, other, &mut bm2);
    if bm2.len() != 1 || bm2[0].1 || bm2[0].0 != bk {
        return None; // the two squares must be each other's only move
    }
    let is_corner = |s: u8| (fx(s) == 0 || fx(s) == 7) && (fy(s) == 0 || fy(s) == 7);
    if is_corner(bk) {
        Some((bk, other))
    } else if is_corner(other) {
        Some((other, bk))
    } else {
        None
    }
}

/// Daniel's king-target-band rule (2026-09-06/07), confirmed against Daniel's own
/// restatement (2026-09-07): once the black king is confined to exactly a
/// corner and the one square adjacent to it, the king's destination is any
/// of up to three squares — "opposite the two available squares with one
/// square in between" (each confined square, shifted two steps
/// perpendicular to the confinement axis), "and then the diagonal square of
/// the corner with one diagonal square in between" (the corner, shifted two
/// steps perpendicular AND two steps along the confinement axis, toward the
/// other square). Verified against four generated and checked positions
/// (corner a8 confined along the file, corner h8 along the file, corner a1
/// along the rank, and Daniel's own example) before this was written.
/// Genuinely multi-valued: which of the (up to three) squares, and by which
/// shortest route, is not decided — any of them is the method.
fn king_target_band(wk: u8, wq: u8, bk: u8) -> Option<Vec<u8>> {
    let (c, o) = corner_pair_confinement(wk, wq, bk)?;
    let (cx, cy) = (fx(c), fy(c));
    let (ox, oy) = (fx(o), fy(o));
    let targets = if cx == ox {
        // confined along the FILE (y varies, x is the shared/fixed coord)
        let perp = if cx == 0 { 2 } else { -2 };
        let conf = 2 * (oy - cy).signum();
        vec![mk(cx + perp, cy), mk(ox + perp, oy), mk(cx + perp, cy + conf)]
    } else {
        // confined along the RANK (x varies, y is the shared/fixed coord)
        let perp = if cy == 0 { 2 } else { -2 };
        let conf = 2 * (ox - cx).signum();
        vec![mk(cx, cy + perp), mk(ox, oy + perp), mk(cx + conf, cy + perp)]
    };
    Some(targets.into_iter().filter(|&t| on(fx(t), fy(t))).collect())
}

/// EXPERIMENT (not shipped): every king move that is a shortest PATH step
/// (not merely a one-ply Chebyshev improvement — see `dist_to_band`, fixed
/// 2026-09-10 for the queen-blocks-the-diagonal detour bug) toward ANY
/// square in the target band, whenever the band applies — every one of
/// them is "the method", per Daniel's instruction not to decide the tie.
/// Falls back to the ordinary single-valued `king_march` when the band does
/// not apply (the confinement is not this exact shape).
fn king_march_multi(wk: u8, wq: u8, bk: u8, wm: &[(u8, u8)]) -> Vec<(u8, u8)> {
    if let Some(band) = king_target_band(wk, wq, bk) {
        if band.contains(&wk) {
            return Vec::new(); // already on a target square: not this rule's move to make
        }
        let dist = dist_to_band(wq, bk, &band);
        let here = dist[wk as usize];
        if here < 0 {
            return Vec::new(); // unreachable from here (should not normally arise)
        }
        // Same preference as king_march: prefer outside the cage, fall back
        // to inside only if nothing outside qualifies (an outright ban
        // collapsed audit_v2 to 74.64% the same way it did the shipped
        // policy — see king_march's own note).
        let mut outside = Vec::new();
        let mut inside = Vec::new();
        for &(nk, nq) in wm {
            if nq != wq {
                continue;
            }
            let d = dist[nk as usize];
            if d >= 0 && d < here {
                if in_cage_q(nk, wk, wq, bk) {
                    inside.push((nk, nq));
                } else {
                    outside.push((nk, nq));
                }
            }
        }
        if !outside.is_empty() {
            return outside;
        }
        if !inside.is_empty() {
            return inside;
        }
    }
    king_march(wk, wq, bk, wm).into_iter().collect()
}

/// Shortest-path king-move distance from every square to the nearest square
/// in `band`, over the graph of LEGAL king steps at this exact (wq, bk) —
/// never onto the queen's own square, never onto a square that stalemates
/// the black king. Multi-source BFS from the band outward.
///
/// Bug found by Daniel (2026-09-10): the earlier version compared each
/// candidate's own Chebyshev distance to the band against the CURRENT
/// square's Chebyshev distance, requiring strict improvement every single
/// move. That fails whenever the queen sits on the direct diagonal between
/// the king and its target — [FEN "8/8/8/8/8/8/4Q3/3K2k1 w - - 0 1"]: the
/// king (d1) is Chebyshev-2 from f3 (its nearest target), and the direct
/// path runs through e2 — occupied by our own queen. Every OTHER adjacent
/// square (d2, e1) ties at distance 2 rather than improving on it, so the
/// old rule found nothing and let the queen tier act instead, when the
/// right move is a detour (d1-d2-e3-f3) that doesn't reduce Chebyshev
/// distance on its first step but is still shortest overall. BFS instead of
/// a greedy one-ply check handles a detour like this automatically.
fn dist_to_band(wq: u8, _bk: u8, band: &[u8]) -> [i32; 64] {
    use std::collections::VecDeque;
    let mut dist = [-1i32; 64];
    let mut q = VecDeque::new();
    for &t in band {
        if t as usize == wq as usize {
            continue; // can't stand where the queen is
        }
        if dist[t as usize] == -1 {
            dist[t as usize] = 0;
            q.push_back(t);
        }
    }
    while let Some(cur) = q.pop_front() {
        let (cx, cy) = (fx(cur), fy(cur));
        for dx in -1i32..=1 {
            for dy in -1i32..=1 {
                if dx == 0 && dy == 0 {
                    continue;
                }
                let (nx, ny) = (cx + dx, cy + dy);
                if !on(nx, ny) {
                    continue;
                }
                let nsq = mk(nx, ny);
                if nsq == wq || dist[nsq as usize] != -1 {
                    continue;
                }
                dist[nsq as usize] = dist[cur as usize] + 1;
                q.push_back(nsq);
            }
        }
    }
    dist
}

/// Single-valued pick from the corner-target-band rule above, for the
/// shipped policy `daniel_kqk` (2026-09-10) — same target band as
/// `king_march_multi`, but by shortest king-move PATH (`dist_to_band`,
/// fixed 2026-09-10 for the detour bug above) rather than a greedy one-ply
/// Chebyshev check, and deterministic: cage-avoidance preferred (outside
/// first, matching every other tier in this file), tie broken by the lower
/// square index. Daniel has not ruled on this tie-break; `king_march_multi`
/// is deliberately multi-valued and is what states Daniel's rule precisely.
/// Returns None (not a fallback move) both when the confinement pattern
/// does not apply and when it applies but the king is already on a target
/// square — in the latter case this is deliberately NOT "this rule's move
/// to make", left for the ordinary king_march tier further down the chain.
fn king_target_band_march(wk: u8, wq: u8, bk: u8, wm: &[(u8, u8)]) -> Option<(u8, u8)> {
    let band = king_target_band(wk, wq, bk)?;
    if band.contains(&wk) {
        return None; // already on a target square: not this rule's move to make
    }
    let dist = dist_to_band(wq, bk, &band);
    let here = dist[wk as usize];
    if here < 0 {
        return None; // unreachable from here (should not normally arise)
    }
    let mut outside: Vec<(i32, u8)> = Vec::new();
    let mut inside: Vec<(i32, u8)> = Vec::new();
    for &(nk, nq) in wm {
        if nq != wq {
            continue;
        }
        let d = dist[nk as usize];
        if d >= 0 && d < here {
            if in_cage_q(nk, wk, wq, bk) {
                inside.push((d, nk));
            } else {
                outside.push((d, nk));
            }
        }
    }
    // Daniel's unconditional cage ban, 2026-09-12: no fallback into the cage
    // here either.
    if KING_CAGE_BAN.load(std::sync::atomic::Ordering::Relaxed) {
        if outside.is_empty() && !inside.is_empty() {
            N_KING_INSIDE_BANNED.fetch_add(1, std::sync::atomic::Ordering::Relaxed);
        }
        return outside.into_iter().min_by_key(|&(d, sq)| (d, sq)).map(|(_, nk)| (nk, wq));
    }
    if outside.is_empty() && !inside.is_empty() {
        N_KING_INSIDE_FALLBACK.fetch_add(1, std::sync::atomic::Ordering::Relaxed);
    }
    outside
        .into_iter()
        .min_by_key(|&(d, sq)| (d, sq))
        .or_else(|| inside.into_iter().min_by_key(|&(d, sq)| (d, sq)))
        .map(|(_, nk)| (nk, wq))
}

/// Daniel, 2026-09-12: same stress test as `best_cage_move_rev` /
/// `king_march_rev`, for `king_target_band_march`'s tie-break — reversed to
/// the HIGHER square index instead of the lower one.
fn king_target_band_march_rev(wk: u8, wq: u8, bk: u8, wm: &[(u8, u8)]) -> Option<(u8, u8)> {
    let band = king_target_band(wk, wq, bk)?;
    if band.contains(&wk) {
        return None;
    }
    let dist = dist_to_band(wq, bk, &band);
    let here = dist[wk as usize];
    if here < 0 {
        return None;
    }
    let mut outside: Vec<(i32, u8)> = Vec::new();
    let mut inside: Vec<(i32, u8)> = Vec::new();
    for &(nk, nq) in wm {
        if nq != wq {
            continue;
        }
        let d = dist[nk as usize];
        if d >= 0 && d < here {
            if in_cage_q(nk, wk, wq, bk) {
                inside.push((d, nk));
            } else {
                outside.push((d, nk));
            }
        }
    }
    outside
        .into_iter()
        .min_by_key(|&(d, sq)| (d, std::cmp::Reverse(sq)))
        .or_else(|| inside.into_iter().min_by_key(|&(d, sq)| (d, std::cmp::Reverse(sq))))
        .map(|(_, nk)| (nk, wq))
}

#[inline]
fn chebyshev(a: u8, b: u8) -> i32 {
    (fx(a) - fx(b)).abs().max((fy(a) - fy(b)).abs())
}

/// Is `sq` inside the queen's cage — the same rank/file rectangle
/// `cage_size_q` uses, tested for an arbitrary square rather than only for
/// where our king currently stands. Our own king must never step into a
/// cage the queen has established (Daniel, 2026-09-07), mirroring the rook
/// method's own "our king never steps into the cage" constraint.
///
/// Only a constraint when a cage genuinely exists RIGHT NOW, from the king's
/// CURRENT square: `cage_size_q` itself returns None whenever our own king
/// already sits inside the notional rectangle (no cage — the black king
/// could already walk out through wherever our king stands), so testing a
/// destination against that rectangle without checking this first false-
/// flagged every square in it as "the cage", even ones our own king is
/// already occupying or could freely move within. Measured 2026-09-07:
/// without this check, completeness drops to 99.9142% (124 of 144,508
/// unresolved) — e.g. [FEN "8/8/8/8/8/7Q/2k5/K7 w - - 0 1"], where a1 (our
/// king's own square) and a2 (the only improving move) sit in the exact
/// same notional rectangle, which is not a real cage since our king is
/// already standing in it.
pub static N_IN_CAGE_EXCLUDED: std::sync::atomic::AtomicUsize =
    std::sync::atomic::AtomicUsize::new(0);

/// Same side of the black king's CURRENT file and CURRENT rank as before —
/// Daniel, 2026-09-08: "once we have the knight distance, we never change
/// the side of our queen to the black king."
fn same_side(old_wq: u8, new_wq: u8, bk: u8) -> bool {
    (fx(new_wq) - fx(bk)).signum() == (fx(old_wq) - fx(bk)).signum()
        && (fy(new_wq) - fy(bk)).signum() == (fy(old_wq) - fy(bk)).signum()
}

/// Is `sq` on the edge of the board — file a/h or rank 1/8? Daniel,
/// 2026-09-10: "no more crossing the line unless the queen is at the edge
/// ... the queen can only pass the rank or file the black king stands on
/// if it's on the edge."  Daniel's own example needing a crossing move (Qc1 ->
/// Qc5, against a black king on d3) has the queen on c1 — rank 1, an edge
/// square — before the move, matching this exception exactly.
#[inline]
/// Daniel's corner rule (2026-09-12). Scope: the black king stands ON a corner,
/// or on one of the two squares one step from a corner ALONG A RANK OR FILE
/// (a1: a2/b1; a8: a7/b8; h1: g1/h2; h8: g8/h7 — Manhattan distance 1, so the
/// diagonal neighbour b2 is NOT in scope). Returns that corner.
fn corner_scope(bk: u8) -> Option<u8> {
    for &c in &[0u8, 7, 56, 63] {
        if (fx(bk) - fx(c)).abs() + (fy(bk) - fy(c)).abs() <= 1 {
            return Some(c);
        }
    }
    None
}

/// The two squares a knight's move FROM THE CORNER (a8: b6, c7). Within
/// `corner_scope` these are barred as queen destinations. Measured from the
/// corner, not from the black king — which is why a knight-distance-to-the-
/// black-king square such as c6 against a black king on a7 stays available.
///
/// These two squares are exactly the two that stalemate a black king sitting
/// on that corner, so the rule is the geometric statement of "do not stalemate
/// the cornered king" — applicable by eye, without testing candidate moves.
fn corner_barred(corner: u8) -> [u8; 2] {
    let mut out = [64u8; 2];
    let mut n = 0;
    for (df, dr) in [(1, 2), (2, 1), (-1, 2), (-2, 1), (1, -2), (2, -1), (-1, -2), (-2, -1)] {
        let (nf, nr) = (fx(corner) + df, fy(corner) + dr);
        if on(nf, nr) && n < 2 {
            out[n] = mk(nf, nr);
            n += 1;
        }
    }
    out
}



/// Daniel's method with NO tie-break when the queen first reaches an L cage
/// (2026-09-15): "if you have a cage, we can go to an L-cage. Any move to an
/// L-cage is okay... our method does not make a tiebreak. Both of them are
/// valid solutions, we must evaluate both lines, and we are interested in the
/// longest game."
///
/// An exact copy of `daniel_kqk`, rule for rule and in the same order, except
/// at the two points where Daniel has ruled the choice free: with no valid cage
/// EVERY cage-building move is allowed, and from a valid non-L cage EVERY
/// L-cage move is allowed, of any size, instead of the smallest one. Everywhere
/// else the choice is the shipped one. With L_ESTABLISH_MULTI off this must
/// reproduce the shipped audit exactly, which is how the copy is checked.
pub static L_ESTABLISH_MULTI: std::sync::atomic::AtomicBool = std::sync::atomic::AtomicBool::new(true);

/// THE QUEEN METHOD'S RULES, NAMED (2026-10-01).
///
/// Daniel's convention for the half-board method — groups, each counting from one,
/// rules named and never a bare number — applied to the four rules
/// `docs/kqk-cage-knight-method.md` already states.  This NAMES existing rules and
/// changes none of them.  Rule 3, Cage, has four distinct branches and they get
/// four names, because a census that lumped them could not show which one decides.
///
///   M1  Mate in one, preferring the deadly embrace
///   F1  Corner finish - our king by Chebyshev to the target band, then mate
///   C1  Build a cage - an L cage if one can be built, else any
///   C2  Hold an L cage - only another L cage
///   C3  Leave a non-L cage - to an L cage, else only a strict shrink
///   C4  Final cage - the corner's confining move, the queen's last before mate
///   K1  King march - one square closer by Manhattan, never into the cage
///   K2  Knight-post step - when no king move reduces the distance
pub const KQK_RULES: [&str; 8] = [
    "M1 mate in one",
    "F1 corner finish",
    "C1 build a cage",
    "C2 hold an L cage",
    "C3 leave a non-L cage",
    "C4 final cage",
    "K1 king march",
    "K2 knight-post step",
];

/// Which rule the last call to `daniel_kqk_allowed_l_establish` decided by.
///
/// A SINK set at each return site, not a second implementation that re-derives the
/// branch: the quarter method's census is read the same way, and the reason is that
/// a re-derivation drifts from the function it describes and then the census
/// authenticates the wrong thing.  Here the label is the branch actually taken.
pub mod rule {
    use std::cell::RefCell;
    thread_local! {
        pub static LAST: RefCell<&'static str> = RefCell::new("(no rule)");
    }
}

pub fn rule_clear() {
    rule::LAST.with(|r| *r.borrow_mut() = "(no rule)");
}

pub fn rule_last() -> &'static str {
    rule::LAST.with(|r| *r.borrow())
}

fn rule_set(name: &'static str) {
    rule::LAST.with(|r| *r.borrow_mut() = name);
}

pub fn daniel_kqk_allowed_l_establish(wk: u8, wq: u8, bk: u8) -> Vec<(u8, u8)> {
    use std::sync::atomic::Ordering::Relaxed;
    if let Some(mv) = mate_in_one_q(wk, wq, bk) {
        rule_set(KQK_RULES[0]);
        return vec![mv];
    }
    let mut wm = Vec::new();
    white_moves(wk, wq, bk, &mut wm);
    if let Some(mv) = king_target_band_march(wk, wq, bk, &wm) {
        rule_set(KQK_RULES[1]);
        return vec![mv];
    }
    let cur_cage = match cage_size_q(wk, wq, bk) {
        None => None,
        Some(c) => {
            let mut bm = Vec::new();
            black_moves(wk, wq, bk, &mut bm);
            if bm.is_empty() { None } else { Some(c) }
        }
    };
    let raw_cands = queen_cage_candidates(wk, bk, &wm, cur_cage);
    let all_cands: Vec<(bool, i32, u8)> = match cur_cage {
        None => raw_cands,
        Some(_) => raw_cands
            .into_iter()
            .filter(|&(_, _, sq)| edge_cross_allowed(wq, bk) || same_side(wq, sq, bk))
            .collect(),
    };
    let corner = corner_scope(bk);
    let all_cands: Vec<(bool, i32, u8)> = match corner {
        None => all_cands,
        Some(c) => {
            let barred = corner_barred(c);
            all_cands.into_iter().filter(|&(_, _, sq)| !barred.contains(&sq)).collect()
        }
    };
    let progress_cands: Vec<(bool, i32, u8)> = match cur_cage {
        None => all_cands.clone(),
        Some(cs) => all_cands.iter().copied().filter(|&(kd, cage, _)| kd || cage < cs).collect(),
    };
    let in_l_cage = cur_cage.is_some() && is_knight_dist(wq, bk);
    let progress_cands: Vec<(bool, i32, u8)> = if in_l_cage && L_CAGE_LOCK.load(Relaxed) {
        progress_cands
            .into_iter()
            .filter(|&(kd, _, sq)| kd || corner_pair_confinement(wk, sq, bk).is_some())
            .collect()
    } else {
        progress_cands
    };
    // Daniel, 2026-09-12: with no valid cage, build one - "which cage we don't
    // care". Every cage-building move is the method - ahead of the corner
    // rule's two-square preference, because Daniel ruled on exactly such a
    // position ([FEN "k7/2Q5/3K4/8/8/8/8/8 w - - 0 1"]: d7, c6 and h7 all
    // fine) that the final cage must not be required when building.
    //
    // Corrected 2026-09-15 (Daniel: "if you can play the L cage, you play it"):
    // the free choice is among L-cage moves when any exists, and among all
    // cage moves only when none does. The 2026-09-12 ruling was given on a
    // position with no L cage available and had been over-extended.
    if cur_cage.is_none() && L_ESTABLISH_MULTI.load(Relaxed) && !progress_cands.is_empty() {
        let l_moves: Vec<(u8, u8)> =
            progress_cands.iter().filter(|&&(kd, _, _)| kd).map(|&(_, _, sq)| (wk, sq)).collect();
        rule_set(KQK_RULES[2]);
        if !l_moves.is_empty() {
            return l_moves;
        }
        return progress_cands.iter().map(|&(_, _, sq)| (wk, sq)).collect();
    }
    if corner.is_some() {
        let mut confining: Vec<(i32, u8)> = progress_cands
            .iter()
            .filter(|&&(_, _, sq)| corner_pair_confinement(wk, sq, bk).is_some())
            .map(|&(_, cage, sq)| (cage, sq))
            .collect();
        if !confining.is_empty() {
            confining.sort();
            rule_set(KQK_RULES[5]);
            return vec![(wk, confining[0].1)];
        }
    }
    // From a valid non-L cage, every L-cage move is the method.
    if cur_cage.is_some() && !in_l_cage && L_ESTABLISH_MULTI.load(Relaxed) {
        let all_l: Vec<(u8, u8)> = progress_cands
            .iter()
            .filter(|&&(kd, _, _)| kd)
            .map(|&(_, _, sq)| (wk, sq))
            .collect();
        if !all_l.is_empty() {
            rule_set(KQK_RULES[4]);
            return all_l;
        }
    }
    if let Some(mv) = best_cage_move(wk, wq, bk, &progress_cands) {
        // C2 from inside an L cage, C3's strict-shrink fallback from outside one
        rule_set(if in_l_cage { KQK_RULES[3] } else { KQK_RULES[4] });
        return vec![mv];
    }
    if let Some(mv) = king_march(wk, wq, bk, &wm) {
        return vec![mv];
    }
    Vec::new()
}

/// Daniel, 2026-09-15: the queen may cross the black king's file or rank from
/// the edge of the board ONLY when it already holds an L cage - "moving from
/// the edge orthogonally inside the board to an L position is only meant for
/// the case where we have an L position." Called only where a valid cage
/// already exists, so the L cage reduces to the queen being a knight's move
/// from the black king.
fn edge_cross_allowed(wq: u8, bk: u8) -> bool {
    on_edge(wq)
        && (!EDGE_CROSS_NEEDS_L.load(std::sync::atomic::Ordering::Relaxed) || is_knight_dist(wq, bk))
}

/// Switchable only so the change can be measured (KQK_EDGE_L=0 restores the
/// old any-edge-square exception).
pub static EDGE_CROSS_NEEDS_L: std::sync::atomic::AtomicBool = std::sync::atomic::AtomicBool::new(true);

fn on_edge(sq: u8) -> bool {
    fx(sq) == 0 || fx(sq) == 7 || fy(sq) == 0 || fy(sq) == 7
}

fn in_cage_q(sq: u8, wk: u8, wq: u8, bk: u8) -> bool {
    if cage_size_q(wk, wq, bk).is_none() {
        return false; // no real cage right now: nothing to avoid entering
    }
    let (qx, qy) = (fx(wq), fy(wq));
    let (bx, by) = (fx(bk), fy(bk));
    let (fl, fh) = if bx < qx { (0, qx - 1) } else { (qx + 1, 7) };
    let (rl, rh) = if by < qy { (0, qy - 1) } else { (qy + 1, 7) };
    // Strict interior OR standing on either wall — landing on a wall
    // punctures the cage the same way it does for cage_size_q's own "our
    // king stands on a wall" check, which this had missed (only tested
    // strict-interior bounds): [FEN "8/8/8/6Q1/8/5k2/8/7K w - - 0 1"]
    // played Kg1, standing exactly on the g-file wall, before this was
    // added (Daniel, 2026-09-08).
    let on_wall = (fx(sq) == qx && fy(sq) >= rl && fy(sq) <= rh)
        || (fy(sq) == qy && fx(sq) >= fl && fx(sq) <= fh);
    let inside = (fx(sq) >= fl && fx(sq) <= fh && fy(sq) >= rl && fy(sq) <= rh) || on_wall;
    if inside {
        N_IN_CAGE_EXCLUDED.fetch_add(1, std::sync::atomic::Ordering::Relaxed);
    }
    inside
}

/// Never entering the cage is a PREFERENCE, not an absolute ban — matching
/// the rook methods' own wording ("when closing in, a destination inside
/// the cage is not playable", i.e. only where a real alternative exists).
/// Banning it outright collapsed completeness from 100% to ~55%
/// (Daniel, 2026-09-08): the queen's current file/rank often runs straight
/// through the only squares that make any Manhattan progress at all, and a
/// king that can never set foot on either simply stops being able to
/// approach in large parts of the position space. So: prefer a candidate
/// outside the cage; only step onto/into it when no outside candidate
/// exists.
fn king_march(wk: u8, wq: u8, bk: u8, wm: &[(u8, u8)]) -> Option<(u8, u8)> {
    let cur = manhattan(wk, bk);
    let mut outside: Vec<(i32, u8)> = Vec::new();
    let mut inside: Vec<(i32, u8)> = Vec::new();
    for &(nk, nq) in wm {
        if nq != wq {
            continue; // a queen move, not a king move
        }
        let d = manhattan(nk, bk);
        if d < cur {
            if in_cage_q(nk, wk, wq, bk) {
                inside.push((d, nk));
            } else {
                outside.push((d, nk));
            }
        }
    }
    if let Some((_, nk)) = outside.into_iter().min_by_key(|&(d, sq)| (d, sq)) {
        rule_set(KQK_RULES[6]);
        return Some((nk, wq));
    }
    // Daniel, 2026-09-12: "establish 'our king never enters the cage' as
    // unconditional." The rule was Daniel's all along, carried from the rook method;
    // the weakening to a preference - falling back to a destination inside the
    // cage when nothing outside qualifies - was not. Under the ban that
    // fallback is simply not taken, here or at the knight-post below.
    if !KING_CAGE_BAN.load(std::sync::atomic::Ordering::Relaxed) {
        if let Some((_, nk)) = inside.into_iter().min_by_key(|&(d, sq)| (d, sq)) {
            N_KING_INSIDE_FALLBACK.fetch_add(1, std::sync::atomic::Ordering::Relaxed);
            return Some((nk, wq));
        }
    } else if !inside.is_empty() {
        N_KING_INSIDE_BANNED.fetch_add(1, std::sync::atomic::Ordering::Relaxed);
    }
    // Manhattan-blocked: step to a knight-distance post instead.
    let mut kd_outside: Vec<u8> = Vec::new();
    let mut kd_inside: Vec<u8> = Vec::new();
    for &(nk, nq) in wm {
        if nq != wq || !is_knight_dist(nk, bk) {
            continue;
        }
        if in_cage_q(nk, wk, wq, bk) {
            kd_inside.push(nk);
        } else {
            kd_outside.push(nk);
        }
    }
    if KING_CAGE_BAN.load(std::sync::atomic::Ordering::Relaxed) {
        if !kd_outside.is_empty() {
            rule_set(KQK_RULES[7]);
        }
        return kd_outside.into_iter().min().map(|nk| (nk, wq));
    }
    kd_outside.into_iter().min().or_else(|| kd_inside.into_iter().min()).map(|nk| (nk, wq))
}

/// Daniel's rule, unconditional as of 2026-09-12: our king never steps into the
/// cage - neither its interior nor either of its two walls, since standing on a
/// wall punctures the cage exactly as `cage_size_q` says it does.
pub static KING_CAGE_BAN: std::sync::atomic::AtomicBool =
    std::sync::atomic::AtomicBool::new(true);
/// How often the ban actually removed the only remaining king step (the
/// preference version would have stepped into the cage here).
pub static N_KING_INSIDE_BANNED: std::sync::atomic::AtomicUsize =
    std::sync::atomic::AtomicUsize::new(0);
/// How often the preference version actually took that fallback.
pub static N_KING_INSIDE_FALLBACK: std::sync::atomic::AtomicUsize =
    std::sync::atomic::AtomicUsize::new(0);

/// Daniel, 2026-09-12: same stress test as `best_cage_move_rev`, for
/// `king_march`'s two tie-breaks (the Manhattan-improving branch and the
/// knight-distance-post fallback) — both reversed to the HIGHER square
/// index instead of the lower one.
fn king_march_rev(wk: u8, wq: u8, bk: u8, wm: &[(u8, u8)]) -> Option<(u8, u8)> {
    let cur = manhattan(wk, bk);
    let mut outside: Vec<(i32, u8)> = Vec::new();
    let mut inside: Vec<(i32, u8)> = Vec::new();
    for &(nk, nq) in wm {
        if nq != wq {
            continue;
        }
        let d = manhattan(nk, bk);
        if d < cur {
            if in_cage_q(nk, wk, wq, bk) {
                inside.push((d, nk));
            } else {
                outside.push((d, nk));
            }
        }
    }
    if let Some((_, nk)) = outside.into_iter().min_by_key(|&(d, sq)| (d, std::cmp::Reverse(sq))) {
        return Some((nk, wq));
    }
    if let Some((_, nk)) = inside.into_iter().min_by_key(|&(d, sq)| (d, std::cmp::Reverse(sq))) {
        return Some((nk, wq));
    }
    let mut kd_outside: Vec<u8> = Vec::new();
    let mut kd_inside: Vec<u8> = Vec::new();
    for &(nk, nq) in wm {
        if nq != wq || !is_knight_dist(nk, bk) {
            continue;
        }
        if in_cage_q(nk, wk, wq, bk) {
            kd_inside.push(nk);
        } else {
            kd_outside.push(nk);
        }
    }
    kd_outside.into_iter().max().or_else(|| kd_inside.into_iter().max()).map(|nk| (nk, wq))
}

/// Branch tallies, so a rule's usage can be MEASURED rather than assumed —
/// the project's own binding rule: "is a new term actually being evaluated?"
pub static N_MATE1: std::sync::atomic::AtomicUsize = std::sync::atomic::AtomicUsize::new(0);
/// Daniel's L-cage lock, 2026-09-15. Switchable only so the change can be
/// measured against the method without it (KQK_L_LOCK=0).
pub static L_CAGE_LOCK: std::sync::atomic::AtomicBool = std::sync::atomic::AtomicBool::new(true);
pub static N_L_LOCK_REMOVED: std::sync::atomic::AtomicUsize = std::sync::atomic::AtomicUsize::new(0);
pub static N_INVALID_CAGE: std::sync::atomic::AtomicUsize = std::sync::atomic::AtomicUsize::new(0);
pub static N_CORNER_CONFINE: std::sync::atomic::AtomicUsize = std::sync::atomic::AtomicUsize::new(0);
pub static N_CAGE_KD: std::sync::atomic::AtomicUsize = std::sync::atomic::AtomicUsize::new(0);
pub static N_CAGE_PLAIN: std::sync::atomic::AtomicUsize = std::sync::atomic::AtomicUsize::new(0);
pub static N_QUEEN_KNIGHT_REPOSITION: std::sync::atomic::AtomicUsize =
    std::sync::atomic::AtomicUsize::new(0);
pub static N_KING_MANHATTAN: std::sync::atomic::AtomicUsize = std::sync::atomic::AtomicUsize::new(0);
pub static N_KING_KNIGHT_FALLBACK: std::sync::atomic::AtomicUsize =
    std::sync::atomic::AtomicUsize::new(0);
pub static N_SIDE_SETUP: std::sync::atomic::AtomicUsize = std::sync::atomic::AtomicUsize::new(0);
pub static N_WAITING_MOVE: std::sync::atomic::AtomicUsize = std::sync::atomic::AtomicUsize::new(0);
/// Retired tally from the Chebyshev-no-queen-move reading (measured
/// 26.0858%, superseded same day) — kept defined so old callers/prints
/// don't need to churn, always 0 under the shipped policy now.
pub static N_KING_CHEBYSHEV_NO_QUEEN: std::sync::atomic::AtomicUsize =
    std::sync::atomic::AtomicUsize::new(0);
pub static N_KING_APPROACH_KD_FROM_QUEEN: std::sync::atomic::AtomicUsize =
    std::sync::atomic::AtomicUsize::new(0);
pub static N_OPPOSITION_CHECK: std::sync::atomic::AtomicUsize = std::sync::atomic::AtomicUsize::new(0);
pub static N_CORNER_BAND_MARCH: std::sync::atomic::AtomicUsize = std::sync::atomic::AtomicUsize::new(0);

pub fn reset_tallies() {
    use std::sync::atomic::Ordering::Relaxed;
    for c in [
        &N_MATE1,
        &N_INVALID_CAGE,
        &N_CORNER_CONFINE,
        &N_CAGE_KD,
        &N_CAGE_PLAIN,
        &N_QUEEN_KNIGHT_REPOSITION,
        &N_KING_MANHATTAN,
        &N_KING_KNIGHT_FALLBACK,
        &N_SIDE_SETUP,
        &N_WAITING_MOVE,
        &N_KING_CHEBYSHEV_NO_QUEEN,
        &N_KING_APPROACH_KD_FROM_QUEEN,
        &N_OPPOSITION_CHECK,
        &N_CORNER_BAND_MARCH,
    ] {
        c.store(0, Relaxed);
    }
}

pub fn print_tallies() {
    use std::sync::atomic::Ordering::Relaxed;
    println!("branch tallies (a position may be visited more than once across the fixpoint's passes, so these are relative, not a census):");
    println!("  mate in one:              {}", N_MATE1.load(Relaxed));
    println!("  corner-target-band march: {}", N_CORNER_BAND_MARCH.load(Relaxed));
    println!("  king, cage+KD already set (retired):{}", N_KING_CHEBYSHEV_NO_QUEEN.load(Relaxed));
    println!("  invalid cage, treated as none:{}", N_INVALID_CAGE.load(Relaxed));
    println!("  corner rule, confine to two:{}", N_CORNER_CONFINE.load(Relaxed));
    println!("  cage move, file-reduce, KD:{}", N_CAGE_KD.load(Relaxed));
    println!("  cage move, file-reduce, plain:{}", N_CAGE_PLAIN.load(Relaxed));
    println!("  queen KD, rank-reduce (files const):{}", N_QUEEN_KNIGHT_REPOSITION.load(Relaxed));
    println!("  king approach, KD from queen (plateau):{}", N_KING_APPROACH_KD_FROM_QUEEN.load(Relaxed));
    println!("  opposition check (plateau):{}", N_OPPOSITION_CHECK.load(Relaxed));
    println!("  king march (Manhattan):   {}", N_KING_MANHATTAN.load(Relaxed));
    println!("  king march (knight post): {}", N_KING_KNIGHT_FALLBACK.load(Relaxed));
    println!("  queen to the side:        {}", N_SIDE_SETUP.load(Relaxed));
    println!("  waiting move:             {}", N_WAITING_MOVE.load(Relaxed));
}

/// Daniel's newest rule (2026-09-08): once we ALREADY have a cage AND the
/// queen is ALREADY at knight distance from the black king, on White's move
/// we do not move the queen at all — we move the king, to the square
/// nearest the black king by CHEBYSHEV distance (not Manhattan), never
/// entering the cage. Implemented as a HARD exclusion here (not the soft
/// "prefer outside, fall back inside" used everywhere else in this file):
/// Daniel stated it as "of course, obeying the rule not to enter the cage",
/// so this is implemented literally rather than softened by me, per Daniel's
/// standing instruction to work from the stated logic and measure it.
///
/// UNSPECIFIED by Daniel, flagged rather than filled in: what happens when
/// EVERY legal king move would enter the cage (no candidate survives the
/// hard exclusion)? Implemented here as "the rule does not fire" — falls
/// through to the existing tier chain below (shrink / reposition / soft
/// march / waiting move) rather than declining outright. Also unspecified:
/// the tie-break when two king squares are equally near by Chebyshev
/// distance — broken here by smallest square index, purely for
/// determinism, not because Daniel said so.
fn king_chebyshev_no_cage(wk: u8, wq: u8, bk: u8, wm: &[(u8, u8)]) -> Option<(u8, u8)> {
    let mut cands: Vec<(i32, u8)> = Vec::new();
    for &(nk, nq) in wm {
        if nq != wq {
            continue; // a queen move, not a king move
        }
        if in_cage_q(nk, wk, wq, bk) {
            continue; // hard: never enter the cage, no fallback
        }
        cands.push((chebyshev(nk, bk), nk));
    }
    cands.into_iter().min_by_key(|&(d, sq)| (d, sq)).map(|(_, nk)| (nk, wq))
}

/// Daniel, 2026-09-08 (evening): when the cage has genuinely plateaued (no
/// file-reduce move, no rank-reduce-with-constant-files knight-distance
/// move), approach with the king to a square at knight distance FROM THE
/// QUEEN (not from the black king), picking whichever such square is
/// nearest the black king.
///
/// Two choices Daniel did not state, flagged rather than resolved by
/// assumption: "nearest" is broken by Manhattan distance (matching
/// king_march's own convention elsewhere in this file); and cage-avoidance
/// is a soft preference (outside the cage first, inside only if nothing
/// outside qualifies), matching king_march's own soft preference rather
/// than the hard ban king_chebyshev_no_cage used and that measured badly.
fn king_approach_kd_from_queen(wk: u8, wq: u8, bk: u8, wm: &[(u8, u8)]) -> Option<(u8, u8)> {
    let mut outside: Vec<(i32, u8)> = Vec::new();
    let mut inside: Vec<(i32, u8)> = Vec::new();
    for &(nk, nq) in wm {
        if nq != wq {
            continue; // a queen move, not a king move
        }
        if !is_knight_dist(nk, wq) {
            continue; // hard requirement: the king's NEW square, knight-distance from the queen
        }
        let d = manhattan(nk, bk);
        if in_cage_q(nk, wk, wq, bk) {
            inside.push((d, nk));
        } else {
            outside.push((d, nk));
        }
    }
    outside
        .into_iter()
        .min_by_key(|&(d, sq)| (d, sq))
        .or_else(|| inside.into_iter().min_by_key(|&(d, sq)| (d, sq)))
        .map(|(_, nk)| (nk, wq))
}

/// Daniel, 2026-09-09: once our king reaches DIRECT OPPOSITION with the
/// black king (same file or the same rank, exactly two squares apart — the
/// classic sense of the term), give a check with the queen along the
/// shared line's OTHER axis: if the kings share a FILE, the queen slides to
/// the black king's RANK (keeping the queen's own file); if they share a
/// RANK, the queen slides to the black king's FILE (keeping the queen's own
/// rank) — [FEN "8/8/8/8/8/4K1k1/8/6Q1 w - - 0 1"] is exactly this: our
/// king e3 and the black king g3 share rank 3, two files apart, and the
/// queen (f1) slides to g1, the black king's file.
///
/// Daniel, explicitly, on why the two standing hard exclusions do not block
/// this: a non-mating check is fine here ("I never had this rule that you
/// cannot check with our queen" — the "exclude a non-mating check" rule was
/// never meant to cover this), and crossing the black king's rank/file is
/// fine here too ("not crossing... only applies when we go from knight
/// distance position to knight distance position" — this move is neither).
/// Both exclusions therefore apply only within `all_cands`/`best_cage_move`
/// as before; this function bypasses them entirely by working straight off
/// `wm`, not off `all_cands`.
fn opposition_check(wk: u8, wq: u8, bk: u8, wm: &[(u8, u8)]) -> Option<(u8, u8)> {
    let target = if fx(wk) == fx(bk) && (fy(wk) - fy(bk)).abs() == 2 {
        mk(fx(wq), fy(bk)) // share a file: queen goes to the black king's rank
    } else if fy(wk) == fy(bk) && (fx(wk) - fx(bk)).abs() == 2 {
        mk(fx(bk), fy(wq)) // share a rank: queen goes to the black king's file
    } else {
        return None; // not in direct opposition
    };
    for &(nk, nq) in wm {
        if nk != wk || nq != target {
            continue; // not a queen move, or not to the target square
        }
        if !queen_hits(nq, bk, wk) {
            continue; // must actually give check
        }
        return Some((nk, nq));
    }
    None
}

/// Daniel, 2026-09-10: for the ONE specific transition of establishing the
/// cage with the queen ALREADY at knight distance from the black king (not
/// yet in the L position, or re-establishing knight-distance after it was
/// lost), there is NO preference for smaller cage size — "in fast chess you
/// will not be able to make the assessment" — every same-side
/// knight-distance cage-forming move is equally the method. Genuinely
/// multi-valued at exactly that one decision point.
///
/// Every other tier stays exactly as single-valued as `daniel_kqk`,
/// including — once already in the L position — the queen's re-approach:
/// the exhaustive scan just confirmed that case never has more than one
/// same-side knight-distance option to begin with (histogram over the
/// 12,264 already-L positions: {0: 2704, 1: 9560}, never 2+), so there is
/// nothing there for this rule to widen.
pub fn daniel_kqk_allowed_kd_establish(wk: u8, wq: u8, bk: u8) -> Vec<(u8, u8)> {
    if let Some(mv) = mate_in_one_q(wk, wq, bk) {
        return vec![mv];
    }
    let mut wm = Vec::new();
    white_moves(wk, wq, bk, &mut wm);
    if let Some(mv) = king_target_band_march(wk, wq, bk, &wm) {
        return vec![mv];
    }
    let cur_cage = cage_size_q(wk, wq, bk);
    let raw_cands = queen_cage_candidates(wk, bk, &wm, cur_cage);
    let all_cands: Vec<(bool, i32, u8)> = match cur_cage {
        None => raw_cands,
        Some(_) => raw_cands.into_iter().filter(|&(_, _, sq)| on_edge(wq) || same_side(wq, sq, bk)).collect(),
    };
    let already_l = cur_cage.is_some() && is_knight_dist(wq, bk);
    if !already_l {
        let kd_moves: Vec<(u8, u8)> =
            all_cands.iter().filter(|&&(kd, _, _)| kd).map(|&(_, _, sq)| (wk, sq)).collect();
        // Daniel, 2026-09-10 (mid-turn addition): "if our queen is at the
        // edge with knight distance to the black king, we will always move
        // inside the board ... this will make the cage always smaller and
        // it's automatically playable." A deterministic preference layered
        // on top of the no-cage-size-preference rule above, not a
        // contradiction of it: when the CURRENT queen square is on the
        // edge, prefer whichever of these KD-establishing candidates move
        // OFF the edge (into the board interior); only fall back to an
        // edge-to-edge KD move if no interior one exists. Off the edge, no
        // preference among candidates still applies as stated.
        let kd_moves = if on_edge(wq) {
            let inside: Vec<(u8, u8)> =
                kd_moves.iter().copied().filter(|&(_, sq)| !on_edge(sq)).collect();
            if !inside.is_empty() {
                inside
            } else {
                kd_moves
            }
        } else {
            kd_moves
        };
        if !kd_moves.is_empty() {
            return kd_moves; // every (edge-preferred) same-side KD-establishing move
        }
    }
    let progress_cands: Vec<(bool, i32, u8)> = match cur_cage {
        None => all_cands.clone(),
        Some(cs) => all_cands.iter().copied().filter(|&(kd, cage, _)| kd || cage < cs).collect(),
    };
    if let Some(mv) = best_cage_move(wk, wq, bk, &progress_cands) {
        return vec![mv];
    }
    if let Some(mv) = king_march(wk, wq, bk, &wm) {
        return vec![mv];
    }
    if let Some(mv) = best_cage_move(wk, wq, bk, &all_cands) {
        return vec![mv];
    }
    Vec::new()
}

pub fn daniel_kqk(wk: u8, wq: u8, bk: u8) -> Option<(u8, u8)> {
    use std::sync::atomic::Ordering::Relaxed;
    if let Some(mv) = mate_in_one_q(wk, wq, bk) {
        N_MATE1.fetch_add(1, Relaxed);
        return Some(mv);
    }
    let mut wm = Vec::new();
    white_moves(wk, wq, bk, &mut wm);
    // Daniel, 2026-09-10 (something "fundamentally missing"): once the black
    // king is confined to exactly a corner-pair (the corner and the one
    // square adjacent to it on a rank or file — `corner_pair_confinement`),
    // march the king toward the pre-computed target band (Chebyshev
    // distance — "king with Chebyshev distance") BEFORE the general queen
    // tier, rather than letting the queen keep shuffling the cage. This is
    // the corner-mate finish, established and verified early in this
    // session (`king_target_band`) but never wired into the single-valued
    // shipped policy — only into the multi-valued `king_march_multi`.
    // Confirmed against Daniel's own example
    // ([FEN "8/8/8/8/5k2/8/8/K5Q1 w - - 0 1"]): without this, the policy
    // cycles the queen (Qc6/Qd7/Qb5) forever once the black king is down to
    // {a8, b8}, never letting the king approach to deliver the "deadly
    // embrace" mate Daniel's alternate line shows (24. Ka3 Kb8 25. Ka4 Ka8
    // 26. Ka5 Kb8 27. Ka6 Ka8 28. Qa7#) — the queen mate-in-one preference
    // for the orthogonal ("deadly embrace") square over a diagonal one is
    // already in `mate_in_one_allowed`/`is_deadly_embrace`, unchanged; the
    // piece that was missing is the king actually being allowed to approach
    // instead of the queen taking every turn.
    if let Some(mv) = king_target_band_march(wk, wq, bk, &wm) {
        N_CORNER_BAND_MARCH.fetch_add(1, Relaxed);
        return Some(mv);
    }
    // Daniel, 2026-09-12: a cage leaving the black king NO square at all is an
    // INVALID cage. "We look at this as we don't have yet established a cage."
    // A valid cage leaves it at least one square. So an invalid cage does not
    // count, and the rules go back to establishing one.
    let cur_cage = match cage_size_q(wk, wq, bk) {
        None => None,
        Some(c) => {
            let mut bm = Vec::new();
            black_moves(wk, wq, bk, &mut bm);
            if bm.is_empty() {
                N_INVALID_CAGE.fetch_add(1, Relaxed);
                None
            } else {
                Some(c)
            }
        }
    };
    let cur_dims = cage_dims_q(wk, wq, bk);
    // Daniel's Chebyshev-no-queen-move rule (2026-09-08 morning) measured
    // 26.0858% — the king alone, barred from the cage, repeatedly runs out
    // of room to improve while the frozen queen never reshapes the box (see
    // three generated cycles reported that turn, e.g.
    // [FEN "8/8/8/8/8/8/5k2/KQ6 w - - 0 1"] 1. Qd3 Ke1 2. Kb1 Kf2 3. Kc1 Ke1
    // 4. Kc2 Kf2 5. Kc1 Ke1, repeating). Daniel: "back to" the crossing
    // constraint below instead — the queen keeps moving. Kept, unused, for
    // the record rather than deleted (same convention as queen_to_side).
    let _ = king_chebyshev_no_cage;
    let raw_cands = queen_cage_candidates(wk, bk, &wm, cur_cage);
    let _ = cur_dims; // no longer used to split file-reduce vs rank-reduce, see below
    // Daniel, 2026-09-10 — collapses the whole file-then-ranks/plateau
    // structure back to one rule: "establish the cage with L-distance
    // [knight distance] if possible; if not possible with one move, just
    // establish a cage, the smallest cage, which is not L-distance." So:
    // any knight-distance cage-forming move is taken UNCONDITIONALLY
    // (regardless of whether it happens to shrink the current cage —
    // `best_cage_move` already ranks the KD group by smallest cage among
    // itself); failing that, a NON-knight-distance move is taken only if it
    // is a genuine improvement (strictly smaller cage than now — otherwise
    // "we cannot further improve" and the king moves instead, below).
    //
    // Crossing the black king's current file/rank, reinstated as a hard
    // exclusion (2026-09-10) with an edge exception: "no more crossing the
    // line unless the queen is at the edge ... the queen can only pass the
    // rank or file the black king stands on if it's on the edge."  Daniel's own
    // example needing a crossing move (Qc1->Qc5, against a black king on
    // d3) has the queen on c1 — rank 1, an edge square — before the move,
    // matching this exception exactly; the opposition_check tier from
    // 2026-09-09 stays dropped ("forget this also king opposite each other,
    // queen giving check").
    let all_cands: Vec<(bool, i32, u8)> = match cur_cage {
        None => raw_cands, // no cage yet: nothing to avoid crossing
        Some(_) => raw_cands
            .into_iter()
            .filter(|&(_, _, sq)| edge_cross_allowed(wq, bk) || same_side(wq, sq, bk))
            .collect(),
    };
    // Daniel's corner rule, 2026-09-12, confirmed the same day. In scope (the
    // black king on a corner, or one step from it along a rank or file):
    //   1. bar the two squares a knight's move from THE CORNER;
    //   2. if a barred-free candidate confines the black king to exactly two
    //      squares (the corner plus one), play it -- for the a8 corner those
    //      are b5, leaving a7/a8, and d7, leaving a8/b8;
    //   3. otherwise fall through to the ordinary cage rule below.
    // The two parts never collide: b5 and d7 are not a knight's move from a8.
    let corner = corner_scope(bk);
    let all_cands: Vec<(bool, i32, u8)> = match corner {
        None => all_cands,
        Some(c) => {
            let barred = corner_barred(c);
            all_cands.into_iter().filter(|&(_, _, sq)| !barred.contains(&sq)).collect()
        }
    };
    let progress_cands: Vec<(bool, i32, u8)> = match cur_cage {
        None => all_cands.clone(), // no cage yet: establish the smallest possible cage
        Some(cs) => all_cands.iter().copied().filter(|&(kd, cage, _)| kd || cage < cs).collect(),
    };
    // Daniel, 2026-09-15: "If we have an L-cage, we never go to a non-L-cage
    // anymore" - except to the final cage, the queen move that confines the
    // black king to a corner and one square along its rank or file (black king
    // a8, queen b5 or d7), which is the queen's last move before the mate.
    let in_l_cage = cur_cage.is_some() && is_knight_dist(wq, bk);
    let progress_cands: Vec<(bool, i32, u8)> = if in_l_cage && L_CAGE_LOCK.load(Relaxed) {
        let before = progress_cands.len();
        let kept: Vec<(bool, i32, u8)> = progress_cands
            .into_iter()
            .filter(|&(kd, _, sq)| kd || corner_pair_confinement(wk, sq, bk).is_some())
            .collect();
        if kept.len() < before {
            N_L_LOCK_REMOVED.fetch_add(1, Relaxed);
        }
        kept
    } else {
        progress_cands
    };
    if corner.is_some() {
        let mut confining: Vec<(i32, u8)> = progress_cands
            .iter()
            .filter(|&&(_, _, sq)| corner_pair_confinement(wk, sq, bk).is_some())
            .map(|&(_, cage, sq)| (cage, sq))
            .collect();
        if !confining.is_empty() {
            confining.sort();
            N_CORNER_CONFINE.fetch_add(1, Relaxed);
            return Some((wk, confining[0].1));
        }
    }
    if let Some(mv) = best_cage_move(wk, wq, bk, &progress_cands) {
        if progress_cands.iter().any(|&(kd, _, _)| kd) {
            N_CAGE_KD.fetch_add(1, Relaxed);
        } else {
            N_CAGE_PLAIN.fetch_add(1, Relaxed);
        }
        return Some(mv);
    }
    // Retired the same day, kept for the record (same convention as
    // queen_to_side): the files-then-ranks tiers, the plateau's
    // knight-distance-from-queen king approach, and the opposition-check
    // queen tier — all superseded by the single rule above.
    let _ = (opposition_check, king_approach_kd_from_queen);
    // Ordinary king march (Manhattan), as a further fallback below when tier
    // 3 finds no knight-distance-from-queen king square either. Daniel, on
    // handing over the tier-3 rule: "that alone is not enough. I would also
    // correct that" — he already expects this plain fallback to be
    // insufficient on its own and intends to refine it further; keeping it
    // as the safety net beneath tier 3 rather than as a rival to it.
    //
    // King before "bring the queen to the side": the side-setup is a genuine
    // last resort, not a rival to a real king improvement.  Measured
    // 2026-09-06: [FEN "8/8/8/8/1k6/8/1K6/Q7 w - - 0 1"] has no cage-forming
    // queen move, but the king has a knight-distance post one step away
    // (Ka2/Kc2) — checking queen_to_side first found A move (it always
    // finds something, since it only needs *a* safe square) and took it
    // instead, producing an a1<->b1 / b4<->c4 2-cycle that never let the
    // king move at all.
    if let Some(mv) = king_march(wk, wq, bk, &wm) {
        if manhattan(mv.0, bk) < manhattan(wk, bk) {
            N_KING_MANHATTAN.fetch_add(1, Relaxed);
        } else {
            N_KING_KNIGHT_FALLBACK.fetch_add(1, Relaxed);
        }
        return Some(mv);
    }
    // "Bring the queen to a side of the board" (Daniel's setup fallback for
    // when no cage exists at all yet) is PROVEN DEAD by the exhaustive audit:
    // tallied across all 144,508 legal positions, it fires 0 times — whenever
    // there is no cage move, `king_march` (including its knight-post
    // fallback) always has something.  Measured 2026-09-06; kept as
    // `queen_to_side` below rather than deleted outright, in case a future
    // rule change reopens the gap it was meant to cover, but it is not called
    // from the shipped policy.  Confirmed by re-running the audit with the
    // call removed: still 144508/144508, unchanged.
    let _ = queen_to_side; // silence "never used" — kept for the record above
    // Waiting move: neither a shrink nor a king approach is available without
    // stalemating — every king move here removes the last flight square from
    // an already-fully-boxed black king ([FEN "8/8/8/8/8/8/5Q2/K6k w - - 0 1"]
    // measured 2026-09-06: the black king already has zero legal replies
    // regardless of where our king stands, so every king move stalemates).
    // The queen must move instead, giving Black back a square without giving
    // up the confinement: the safe, non-stalemating, non-checking queen move
    // with the SMALLEST resulting cage, even though it cannot be smaller than
    // the current one (that was already ruled out above).  This turned out to
    // be exactly what the original catch-all picked by accident every time it
    // fired (verified: same 144508/144508, unchanged) — naming it turns an
    // implementation accident into an actual, statable rule.
    // Rule 5, the waiting move, REMOVED on Daniel's instruction, 2026-09-14.
    // Never Daniel's rule, and measured at 0 firings once the corner rules,
    // invalid cage and unconditional cage ban were in place.
    let _ = &all_cands;
    // Rule 4b, the true last-resort catch-all, DROPPED (Daniel, 2026-09-10):
    // proven dead across all 144,508 positions (0 firings) — the waiting
    // move above always finds something first whenever this would have been
    // reached. Not a rival rule kept "just in case"; Daniel's own method is now
    // exactly four rules, no unfired fifth one hiding at the bottom.
    None
}

/// Daniel, 2026-09-12, THE precise question (after two mis-scoped
/// measurements): take the ACTUAL SHIPPED `daniel_kqk` — king moves happen
/// exactly as they always have (queen has nothing → king_march; already at
/// the L position and it cannot be improved → king_march; corner-pair →
/// the target-band march) — and relax EXACTLY ONE thing: when `cur_cage`
/// is LITERALLY `None` (no cage exists AT ALL yet, not "not yet
/// knight-distance" — Daniel's own words this time: "for establishing the
/// initial cage, when we have no cage"), instead of picking the smallest
/// cage, allow ANY cage-forming move — knight-distance ones preferred as a
/// group (any of them), else any cage-forming move at all (any of them).
/// Every other tier is untouched, single-valued, identical to `daniel_kqk`.
/// Multi-valued only at this one point; audited with `full_solve_multi`,
/// which requires the actual real target (MATE, not "reaches corner
/// confinement" — this is the real method, king moves included) for every
/// one of the allowed choices.
pub fn daniel_kqk_allowed_no_cage_any_size(wk: u8, wq: u8, bk: u8) -> Vec<(u8, u8)> {
    if let Some(mv) = mate_in_one_q(wk, wq, bk) {
        return vec![mv];
    }
    let mut wm = Vec::new();
    white_moves(wk, wq, bk, &mut wm);
    if let Some(mv) = king_target_band_march(wk, wq, bk, &wm) {
        return vec![mv];
    }
    // Brought level with the shipped policy, 2026-09-12: Daniel's invalid cage
    // (a cage leaving the black king no square) counts as no cage, and the
    // corner rule bars the two squares a knight's move from the corner.
    let cur_cage = match cage_size_q(wk, wq, bk) {
        None => None,
        Some(c) => {
            let mut bm = Vec::new();
            black_moves(wk, wq, bk, &mut bm);
            if bm.is_empty() { None } else { Some(c) }
        }
    };
    let raw_cands = queen_cage_candidates(wk, bk, &wm, cur_cage);
    let all_cands: Vec<(bool, i32, u8)> = match cur_cage {
        None => raw_cands.clone(),
        Some(_) => raw_cands.into_iter().filter(|&(_, _, sq)| edge_cross_allowed(wq, bk) || same_side(wq, sq, bk)).collect(),
    };
    let all_cands: Vec<(bool, i32, u8)> = match corner_scope(bk) {
        None => all_cands,
        Some(c) => {
            let barred = corner_barred(c);
            all_cands.into_iter().filter(|&(_, _, sq)| !barred.contains(&sq)).collect()
        }
    };
    if cur_cage.is_none() {
        // THE relaxed step: no cage at all yet -- knight-distance group
        // preferred (any of them), else any cage-forming move (any of
        // them), no size ranking either way.
        let kd_group: Vec<(u8, u8)> =
            all_cands.iter().copied().filter(|&(kd, _, _)| kd).map(|(_, _, sq)| (wk, sq)).collect();
        if !kd_group.is_empty() {
            return kd_group;
        }
        if !all_cands.is_empty() {
            return all_cands.iter().map(|&(_, _, sq)| (wk, sq)).collect();
        }
        // no cage-forming move of any kind: fall through to king_march
        // exactly as the shipped policy does.
    } else {
        let cs = cur_cage.unwrap();
        let in_l_cage = is_knight_dist(wq, bk);
        let progress_cands: Vec<(bool, i32, u8)> = all_cands
            .iter()
            .copied()
            .filter(|&(kd, cage, _)| kd || cage < cs)
            // Daniel's L-cage lock (2026-09-15), same as the shipped policy.
            .filter(|&(kd, _, sq)| {
                !in_l_cage
                    || !L_CAGE_LOCK.load(std::sync::atomic::Ordering::Relaxed)
                    || kd
                    || corner_pair_confinement(wk, sq, bk).is_some()
            })
            .collect();
        if let Some(mv) = best_cage_move(wk, wq, bk, &progress_cands) {
            return vec![mv];
        }
    }
    if let Some(mv) = king_march(wk, wq, bk, &wm) {
        return vec![mv];
    }
    // Rule 5, the waiting move, removed on Daniel's instruction (2026-09-14).
    Vec::new()
}

/// EXPERIMENT (not shipped): what if the cage rule never falls back to a
/// plain (non-knight-distance) cage move at all — only knight-distance cage
/// moves, king march, and the waiting move?  Tests whether "cage, plain"
/// (384,086 firings under the shipped policy) is genuinely load-bearing or
/// just a convenient extra.
/// STRESS TEST (not shipped), Daniel 2026-09-12: "if there's a f***ing tie,
/// then every move must work" — is the corner-target-band tie-break (lower
/// square index) genuinely free to break either way? Identical to
/// `daniel_kqk` except `king_target_band_march` is replaced with its
/// reversed-tie-break twin; everything else (cage rule, king_march, waiting
/// move) is untouched. If the exhaustive audit stays at 100.0000% here,
/// this particular tie was never a landmine; if it drops, the original
/// tie-break was silently load-bearing.
pub fn daniel_kqk_rev_band(wk: u8, wq: u8, bk: u8) -> Option<(u8, u8)> {
    if let Some(mv) = mate_in_one_q(wk, wq, bk) {
        return Some(mv);
    }
    let mut wm = Vec::new();
    white_moves(wk, wq, bk, &mut wm);
    if let Some(mv) = king_target_band_march_rev(wk, wq, bk, &wm) {
        return Some(mv);
    }
    let cur_cage = cage_size_q(wk, wq, bk);
    let raw_cands = queen_cage_candidates(wk, bk, &wm, cur_cage);
    let all_cands: Vec<(bool, i32, u8)> = match cur_cage {
        None => raw_cands,
        Some(_) => raw_cands.into_iter().filter(|&(_, _, sq)| on_edge(wq) || same_side(wq, sq, bk)).collect(),
    };
    let progress_cands: Vec<(bool, i32, u8)> = match cur_cage {
        None => all_cands.clone(),
        Some(cs) => all_cands.iter().copied().filter(|&(kd, cage, _)| kd || cage < cs).collect(),
    };
    if let Some(mv) = best_cage_move(wk, wq, bk, &progress_cands) {
        return Some(mv);
    }
    if let Some(mv) = king_march(wk, wq, bk, &wm) {
        return Some(mv);
    }
    if let Some(mv) = best_cage_move(wk, wq, bk, &all_cands) {
        return Some(mv);
    }
    None
}

/// STRESS TEST (not shipped), same question, for `best_cage_move`'s
/// tie-break (the rule-2 queen move) instead of the corner-band's.
pub fn daniel_kqk_rev_cage(wk: u8, wq: u8, bk: u8) -> Option<(u8, u8)> {
    if let Some(mv) = mate_in_one_q(wk, wq, bk) {
        return Some(mv);
    }
    let mut wm = Vec::new();
    white_moves(wk, wq, bk, &mut wm);
    if let Some(mv) = king_target_band_march(wk, wq, bk, &wm) {
        return Some(mv);
    }
    let cur_cage = cage_size_q(wk, wq, bk);
    let raw_cands = queen_cage_candidates(wk, bk, &wm, cur_cage);
    let all_cands: Vec<(bool, i32, u8)> = match cur_cage {
        None => raw_cands,
        Some(_) => raw_cands.into_iter().filter(|&(_, _, sq)| on_edge(wq) || same_side(wq, sq, bk)).collect(),
    };
    let progress_cands: Vec<(bool, i32, u8)> = match cur_cage {
        None => all_cands.clone(),
        Some(cs) => all_cands.iter().copied().filter(|&(kd, cage, _)| kd || cage < cs).collect(),
    };
    if let Some(mv) = best_cage_move_rev(wk, wq, bk, &progress_cands) {
        return Some(mv);
    }
    if let Some(mv) = king_march(wk, wq, bk, &wm) {
        return Some(mv);
    }
    if let Some(mv) = best_cage_move_rev(wk, wq, bk, &all_cands) {
        return Some(mv);
    }
    None
}

/// STRESS TEST (not shipped), same question, for `king_march`'s tie-break
/// (rule 3, the plain king approach) instead of the other two.
pub fn daniel_kqk_rev_march(wk: u8, wq: u8, bk: u8) -> Option<(u8, u8)> {
    if let Some(mv) = mate_in_one_q(wk, wq, bk) {
        return Some(mv);
    }
    let mut wm = Vec::new();
    white_moves(wk, wq, bk, &mut wm);
    if let Some(mv) = king_target_band_march(wk, wq, bk, &wm) {
        return Some(mv);
    }
    let cur_cage = cage_size_q(wk, wq, bk);
    let raw_cands = queen_cage_candidates(wk, bk, &wm, cur_cage);
    let all_cands: Vec<(bool, i32, u8)> = match cur_cage {
        None => raw_cands,
        Some(_) => raw_cands.into_iter().filter(|&(_, _, sq)| on_edge(wq) || same_side(wq, sq, bk)).collect(),
    };
    let progress_cands: Vec<(bool, i32, u8)> = match cur_cage {
        None => all_cands.clone(),
        Some(cs) => all_cands.iter().copied().filter(|&(kd, cage, _)| kd || cage < cs).collect(),
    };
    if let Some(mv) = best_cage_move(wk, wq, bk, &progress_cands) {
        return Some(mv);
    }
    if let Some(mv) = king_march_rev(wk, wq, bk, &wm) {
        return Some(mv);
    }
    if let Some(mv) = best_cage_move(wk, wq, bk, &all_cands) {
        return Some(mv);
    }
    None
}

/// THE rigorous version of Daniel's demand (2026-09-12): "if there's a
/// f***ing tie, then every move must work." Not reversing which extreme of
/// a tie wins (that only tests two candidates out of possibly many) —
/// every candidate tied for best at whichever tier fires, at ALL FOUR
/// decision points (mate-in-one, corner-band march, the queen's cage move,
/// and king_march's own two branches), is returned together as one set of
/// allowed moves. Audited with `full_solve_multi`, which requires EVERY
/// member of that set to itself resolve to mate before the position counts
/// as solved — the strongest test available that an arbitrary tie is
/// genuinely free to break any which way, not merely at its two extremes.
pub fn daniel_kqk_allowed_all_ties(wk: u8, wq: u8, bk: u8) -> Vec<(u8, u8)> {
    let mates = mate_in_one_all(wk, wq, bk);
    if !mates.is_empty() {
        return mates.into_iter().map(|nq| (wk, nq)).collect();
    }
    let mut wm = Vec::new();
    white_moves(wk, wq, bk, &mut wm);
    // Corner-target-band tier: every king move tied for the smallest
    // distance-to-band, at whichever preference level (outside the cage,
    // else inside) actually has candidates.
    if let Some(band) = king_target_band(wk, wq, bk) {
        if !band.contains(&wk) {
            let dist = dist_to_band(wq, bk, &band);
            let here = dist[wk as usize];
            if here >= 0 {
                let mut outside: Vec<(i32, u8)> = Vec::new();
                let mut inside: Vec<(i32, u8)> = Vec::new();
                for &(nk, nq) in &wm {
                    if nq != wq {
                        continue;
                    }
                    let d = dist[nk as usize];
                    if d >= 0 && d < here {
                        if in_cage_q(nk, wk, wq, bk) {
                            inside.push((d, nk));
                        } else {
                            outside.push((d, nk));
                        }
                    }
                }
                let group = if !outside.is_empty() { &outside } else { &inside };
                if !group.is_empty() {
                    let best = group.iter().map(|&(d, _)| d).min().unwrap();
                    return group.iter().filter(|&&(d, _)| d == best).map(|&(_, nk)| (nk, wq)).collect();
                }
            }
        }
    }
    let cur_cage = cage_size_q(wk, wq, bk);
    let raw_cands = queen_cage_candidates(wk, bk, &wm, cur_cage);
    let all_cands: Vec<(bool, i32, u8)> = match cur_cage {
        None => raw_cands,
        Some(_) => raw_cands.into_iter().filter(|&(_, _, sq)| on_edge(wq) || same_side(wq, sq, bk)).collect(),
    };
    let progress_cands: Vec<(bool, i32, u8)> = match cur_cage {
        None => all_cands.clone(),
        Some(cs) => all_cands.iter().copied().filter(|&(kd, cage, _)| kd || cage < cs).collect(),
    };
    // Rule 2's own tie-break, widened to every tied candidate: knight-distance
    // group preferred if non-empty, then every candidate tied for smallest
    // cage within whichever group actually has one.
    let cage_ties = |cands: &[(bool, i32, u8)]| -> Vec<(u8, u8)> {
        let kd_group: Vec<(i32, u8)> = cands.iter().copied().filter(|&(kd, _, _)| kd).map(|(_, c, s)| (c, s)).collect();
        let group = if !kd_group.is_empty() {
            kd_group
        } else {
            cands.iter().copied().map(|(_, c, s)| (c, s)).collect()
        };
        if group.is_empty() {
            return Vec::new();
        }
        let best = group.iter().map(|&(c, _)| c).min().unwrap();
        group.iter().filter(|&&(c, _)| c == best).map(|&(_, sq)| (wk, sq)).collect()
    };
    let ties = cage_ties(&progress_cands);
    if !ties.is_empty() {
        return ties;
    }
    // king_march tier, widened: every Manhattan-improving move tied for
    // smallest distance (outside preferred, else inside); if none improve,
    // every knight-distance-post move (outside preferred, else inside) --
    // that fallback never had a distance tie-break at all, so ALL of them
    // are already "tied" under the rule as stated.
    let cur = manhattan(wk, bk);
    let mut m_outside: Vec<(i32, u8)> = Vec::new();
    let mut m_inside: Vec<(i32, u8)> = Vec::new();
    for &(nk, nq) in &wm {
        if nq != wq {
            continue;
        }
        let d = manhattan(nk, bk);
        if d < cur {
            if in_cage_q(nk, wk, wq, bk) {
                m_inside.push((d, nk));
            } else {
                m_outside.push((d, nk));
            }
        }
    }
    let m_group = if !m_outside.is_empty() { &m_outside } else { &m_inside };
    if !m_group.is_empty() {
        let best = m_group.iter().map(|&(d, _)| d).min().unwrap();
        return m_group.iter().filter(|&&(d, _)| d == best).map(|&(_, nk)| (nk, wq)).collect();
    }
    let mut kd_outside: Vec<u8> = Vec::new();
    let mut kd_inside: Vec<u8> = Vec::new();
    for &(nk, nq) in &wm {
        if nq != wq || !is_knight_dist(nk, bk) {
            continue;
        }
        if in_cage_q(nk, wk, wq, bk) {
            kd_inside.push(nk);
        } else {
            kd_outside.push(nk);
        }
    }
    let kd_group = if !kd_outside.is_empty() { &kd_outside } else { &kd_inside };
    if !kd_group.is_empty() {
        return kd_group.iter().map(|&nk| (nk, wq)).collect();
    }
    // Waiting move: same cage-tie widening as rule 2.
    cage_ties(&all_cands)
}

pub fn daniel_kqk_kd_only(wk: u8, wq: u8, bk: u8) -> Option<(u8, u8)> {
    if let Some(mv) = mate_in_one_q(wk, wq, bk) {
        return Some(mv);
    }
    let mut wm = Vec::new();
    white_moves(wk, wq, bk, &mut wm);
    let cur_cage = cage_size_q(wk, wq, bk);
    let all_cands = queen_cage_candidates(wk, bk, &wm, cur_cage);
    let kd_only: Vec<(bool, i32, u8)> = all_cands
        .iter()
        .copied()
        .filter(|&(kd, cage, _)| kd && cur_cage.is_none_or(|cs| cage < cs))
        .collect();
    if let Some(mv) = best_cage_move(wk, wq, bk, &kd_only) {
        return Some(mv);
    }
    if let Some(mv) = king_march(wk, wq, bk, &wm) {
        return Some(mv);
    }
    let kd_waiting: Vec<(bool, i32, u8)> = all_cands.into_iter().filter(|&(kd, _, _)| kd).collect();
    if let Some(mv) = best_cage_move(wk, wq, bk, &kd_waiting) {
        return Some(mv);
    }
    for &(nk, nq) in &wm {
        return Some((nk, nq));
    }
    None
}

/// EXPERIMENT (not shipped): drop the knight-distance preference entirely —
/// among cage moves, always take the smallest cage, full stop.  Tests whether
/// knight-distance is load-bearing for CORRECTNESS or only for matching
/// Daniel's games / for the resulting mean and worst case.
pub fn daniel_kqk_no_kd_pref(wk: u8, wq: u8, bk: u8) -> Option<(u8, u8)> {
    if let Some(mv) = mate_in_one_q(wk, wq, bk) {
        return Some(mv);
    }
    let mut wm = Vec::new();
    white_moves(wk, wq, bk, &mut wm);
    let cur_cage = cage_size_q(wk, wq, bk);
    let all_cands = queen_cage_candidates(wk, bk, &wm, cur_cage);
    let shrink_cands: Vec<(bool, i32, u8)> = match cur_cage {
        None => all_cands.clone(),
        Some(cs) => all_cands.iter().copied().filter(|&(_, cage, _)| cage < cs).collect(),
    };
    // smallest cage, ignoring the knight-distance flag entirely
    if let Some(&(_, _, nq)) = shrink_cands.iter().min_by_key(|&&(_, cage, sq)| (cage, sq)) {
        return Some((wk, nq));
    }
    if let Some(mv) = king_march(wk, wq, bk, &wm) {
        return Some(mv);
    }
    if let Some(&(_, _, nq)) = all_cands.iter().min_by_key(|&&(_, cage, sq)| (cage, sq)) {
        return Some((wk, nq));
    }
    for &(nk, nq) in &wm {
        return Some((nk, nq));
    }
    None
}

/// EXPERIMENT (not shipped): the tie-break inside a cage pick is currently
/// "lowest square index" — not a human-teachable rule, just a deterministic
/// one.  Try "nearest the centre of the board" instead (a real candidate a
/// person could apply) and see whether it changes the two aggregate figures.
fn best_cage_move_centre_tb(wk: u8, cands: &[(bool, i32, u8)]) -> Option<(u8, u8)> {
    let centre_dist = |sq: u8| (2 * fx(sq) - 7).abs() + (2 * fy(sq) - 7).abs();
    let best_kd = cands
        .iter()
        .filter(|&&(kd, _, _)| kd)
        .min_by_key(|&&(_, cage, sq)| (cage, centre_dist(sq), sq));
    let pick = best_kd.or_else(|| {
        cands
            .iter()
            .min_by_key(|&&(_, cage, sq)| (cage, centre_dist(sq), sq))
    });
    pick.map(|&(_, _, nq)| (wk, nq))
}

pub fn daniel_kqk_centre_tb(wk: u8, wq: u8, bk: u8) -> Option<(u8, u8)> {
    if let Some(mv) = mate_in_one_q(wk, wq, bk) {
        return Some(mv);
    }
    let mut wm = Vec::new();
    white_moves(wk, wq, bk, &mut wm);
    let cur_cage = cage_size_q(wk, wq, bk);
    let all_cands = queen_cage_candidates(wk, bk, &wm, cur_cage);
    let shrink_cands: Vec<(bool, i32, u8)> = match cur_cage {
        None => all_cands.clone(),
        Some(cs) => all_cands.iter().copied().filter(|&(_, cage, _)| cage < cs).collect(),
    };
    if let Some(mv) = best_cage_move_centre_tb(wk, &shrink_cands) {
        return Some(mv);
    }
    if let Some(mv) = king_march(wk, wq, bk, &wm) {
        return Some(mv);
    }
    if let Some(mv) = best_cage_move_centre_tb(wk, &all_cands) {
        return Some(mv);
    }
    for &(nk, nq) in &wm {
        return Some((nk, nq));
    }
    None
}

/// EXPERIMENT (not shipped): combine the two simplifications that each held
/// up alone — no knight-distance preference, and the centre-distance
/// tie-break — into the simplest describable cage rule: "smallest cage;
/// nearest the centre breaks a tie."
pub fn daniel_kqk_simplest(wk: u8, wq: u8, bk: u8) -> Option<(u8, u8)> {
    let centre_dist = |sq: u8| (2 * fx(sq) - 7).abs() + (2 * fy(sq) - 7).abs();
    let pick_smallest = |cands: &[(bool, i32, u8)]| -> Option<(u8, u8)> {
        cands
            .iter()
            .min_by_key(|&&(_, cage, sq)| (cage, centre_dist(sq), sq))
            .map(|&(_, _, nq)| (wk, nq))
    };
    if let Some(mv) = mate_in_one_q(wk, wq, bk) {
        return Some(mv);
    }
    let mut wm = Vec::new();
    white_moves(wk, wq, bk, &mut wm);
    let cur_cage = cage_size_q(wk, wq, bk);
    let all_cands = queen_cage_candidates(wk, bk, &wm, cur_cage);
    let shrink_cands: Vec<(bool, i32, u8)> = match cur_cage {
        None => all_cands.clone(),
        Some(cs) => all_cands.iter().copied().filter(|&(_, cage, _)| cage < cs).collect(),
    };
    if let Some(mv) = pick_smallest(&shrink_cands) {
        return Some(mv);
    }
    if let Some(mv) = king_march(wk, wq, bk, &wm) {
        return Some(mv);
    }
    if let Some(mv) = pick_smallest(&all_cands) {
        return Some(mv);
    }
    for &(nk, nq) in &wm {
        return Some((nk, nq));
    }
    None
}

/// The shipped method's action set, but rule 1 is genuinely multi-valued:
/// ANY mate-in-one move is allowed (Daniel, 2026-09-06), not just the first
/// one `white_moves` happens to generate. Every other rule still names one
/// deterministic move — this composes with `full_solve_multi` to confirm
/// that allowing the tie doesn't change completeness, before the same
/// machinery is needed for the harder, non-terminal king-march tie.
/// Every mate-in-one move Daniel currently allows: the deadly embrace
/// (2026-09-07) if one is available — measured never more than one square
/// at once, see `deadly_embrace_tally` — narrowing what was "any mate-in-one
/// square" down to that specific preference; otherwise every mate-in-one
/// square is still equally the method, per the 2026-09-06 ruling.
fn mate_in_one_allowed(wk: u8, wq: u8, bk: u8) -> Vec<(u8, u8)> {
    let embrace = deadly_embrace_mate(wk, wq, bk);
    if !embrace.is_empty() {
        return embrace;
    }
    mate_in_one_all(wk, wq, bk).into_iter().map(|nq| (wk, nq)).collect()
}

pub fn daniel_kqk_allowed(wk: u8, wq: u8, bk: u8) -> Vec<(u8, u8)> {
    let mates = mate_in_one_allowed(wk, wq, bk);
    if !mates.is_empty() {
        return mates;
    }
    daniel_kqk(wk, wq, bk).into_iter().collect()
}

/// Both of Daniel's confirmed multi-valued rules together: any mate-in-one
/// square, AND (once the cage rule has nothing left to shrink) any square in
/// the king-target-band, reached by any shortest step — everything else
/// stays the single deterministic choice `daniel_kqk` already makes.
pub fn daniel_kqk_allowed_v2(wk: u8, wq: u8, bk: u8) -> Vec<(u8, u8)> {
    let mates = mate_in_one_allowed(wk, wq, bk);
    if !mates.is_empty() {
        return mates;
    }
    let mut wm = Vec::new();
    white_moves(wk, wq, bk, &mut wm);
    let cur_cage = cage_size_q(wk, wq, bk);
    let all_cands = queen_cage_candidates(wk, bk, &wm, cur_cage);
    let shrink_cands: Vec<(bool, i32, u8)> = match cur_cage {
        None => all_cands.clone(),
        Some(cs) => all_cands.iter().copied().filter(|&(_, cage, _)| cage < cs).collect(),
    };
    if let Some(mv) = best_cage_move(wk, wq, bk, &shrink_cands) {
        return vec![mv];
    }
    // Queen knight-distance reposition (rule 2b) — this policy predates that
    // rule and was missing it entirely, which produced the same king-shuffle
    // oscillation rule 2b was added to fix (Daniel's kings-blocked case, here
    // wk=b1/b2 vs bk=e2/d1 with the queen stuck at c3, unable to help): a
    // real, separate bug from today's cage-boundary work, caught by
    // `find_unresolved_v2` when this policy's own audit dropped to 74.64%.
    let kd_reposition: Vec<(bool, i32, u8)> = all_cands
        .iter()
        .copied()
        .filter(|&(kd, _, _)| kd)
        .collect();
    if let Some(mv) = best_cage_move(wk, wq, bk, &kd_reposition) {
        return vec![mv];
    }
    let king_moves = king_march_multi(wk, wq, bk, &wm);
    if !king_moves.is_empty() {
        return king_moves;
    }
    if let Some(mv) = best_cage_move(wk, wq, bk, &all_cands) {
        return vec![mv];
    }
    for &(nk, nq) in &wm {
        return vec![(nk, nq)];
    }
    Vec::new()
}

// -------------------------------------------------------- method audit (fixpoint)

/// Solve the policy's own graph: at each White-to-move node the policy names
/// ONE action (or none); at each Black-to-move node every legal reply counts.
/// `val[i]` is plies-to-mate under the policy, -1 if never resolved (a cycle,
/// or the policy handed back an illegal/unsafe move), mirroring `optimal_dtm`
/// but for a fixed controller instead of best play.
pub fn full_solve_q<F: Fn(u8, u8, u8) -> Option<(u8, u8)>>(policy: F) -> (Vec<i16>, i64) {
    let mut wtm = vec![-1i16; NPOS];
    let mut btm = vec![-1i16; NPOS];
    let mut bm = Vec::with_capacity(8);
    let mut illegal_actions = 0i64;

    for i in 0..NPOS {
        let (wk, wq, bk) = unidx(i);
        if !legal_btm(wk, wq, bk) {
            continue;
        }
        black_moves(wk, wq, bk, &mut bm);
        if bm.is_empty() {
            btm[i] = if queen_hits(wq, bk, wk) { 0 } else { -2 };
        }
    }
    loop {
        let mut changed = false;
        for i in 0..NPOS {
            let (wk, wq, bk) = unidx(i);
            if !legal_wtm(wk, wq, bk) || wtm[i] >= 0 {
                continue;
            }
            let Some((nk, nq)) = policy(wk, wq, bk) else {
                continue; // policy declines: stays unresolved, counted below
            };
            // self-check: the policy must only ever name a legal White move.
            let mut wmoves = Vec::new();
            white_moves(wk, wq, bk, &mut wmoves);
            if !wmoves.contains(&(nk, nq)) {
                illegal_actions += 1;
                continue;
            }
            let v = btm[idx(nk, nq, bk)];
            if v >= 0 {
                wtm[i] = v + 1;
                changed = true;
            }
        }
        for i in 0..NPOS {
            let (wk, wq, bk) = unidx(i);
            if !legal_btm(wk, wq, bk) || btm[i] != -1 {
                continue;
            }
            black_moves(wk, wq, bk, &mut bm);
            let mut worst = -1i16;
            let mut all = true;
            for &(d, cap) in &bm {
                if cap {
                    all = false;
                    break;
                }
                let v = wtm[idx(wk, wq, d)];
                if v < 0 {
                    all = false;
                    break;
                }
                worst = worst.max(v);
            }
            if all {
                btm[i] = worst + 1;
                changed = true;
            }
        }
        if !changed {
            break;
        }
    }
    (wtm, illegal_actions)
}

/// Generalization of `full_solve_q` for a rule that leaves some moves
/// genuinely UNDECIDED (Daniel, 2026-09-06: mate-in-one does not pick among
/// several mating squares — "any mate-in-one move is our method" — and the
/// king's approach to a confinement post does not pick among equally-near
/// squares or equally-short routes either).
///
/// `allowed(wk, wq, bk)` returns every move the rule permits here (empty if
/// none). A White-to-move node resolves only when it has at least one
/// allowed move AND **every** allowed move leads to a resolved Black-to-move
/// node — a human is free to play any of them, so completeness must hold no
/// matter which one they pick, not just for one traced choice. Its value is
/// the WORST case across the allowed moves (the longest a human could make
/// it by choosing differently each time), exactly as a Black-to-move node's
/// value is already the worst case across every legal Black reply. This is
/// the same fixpoint as `full_solve_q` with one word changed: an action set
/// needs ALL of its members to resolve, not any one of them.
/// Daniel, 2026-09-12: "the method all people advertise" -- the textbook
/// technique where the queen ALONE, via a chain of knight-distance ("L
/// distance") moves, confines the black king all the way down to a corner
/// and its one adjacent edge square, with the king never moving until that
/// confinement is reached (only then does the king come in to finish the
/// mate). What fraction of the 144,508 legal positions actually admit this?
///
/// Policy: at each step, if `corner_pair_confinement` already holds (or
/// there's a mate-in-one), this phase is DONE (success). Otherwise, play
/// the queen move with the smallest resulting cage among every
/// knight-distance, cage-forming, safe, non-stalemating destination
/// (mirrors rule 2's own preference, restricted to queen moves only -- the
/// king never moves in this sub-method, by definition of what's being
/// measured). If no such move exists, this position does NOT follow the
/// advertised method (a king move would be needed here) -- a DETERMINED
/// failure, not merely "unresolved".
///
/// Solved by the same backward-induction fixpoint used everywhere else in
/// this file, over three outcomes per position: SUCCESS (reaches the
/// terminal condition; the recorded value is how many plies it took),
/// FAILURE (-2: provably cannot reach it -- either the policy is stuck, or
/// every one of Black's replies leads only to failure), or UNRESOLVED (-1:
/// a genuine cycle, still open when the fixpoint settles).
fn corner_pair_target_reached(wk: u8, wq: u8, bk: u8) -> bool {
    mate_in_one_q(wk, wq, bk).is_some() || corner_pair_confinement(wk, wq, bk).is_some()
}

/// Daniel, 2026-09-12: relax the condition — the very FIRST cage-forming
/// queen move (when no cage exists yet) no longer has to be knight-distance
/// too; it's allowed to be any safe, non-stalemating, cage-forming move
/// ("establish the smallest cage possible" — the same exemption rule 2
/// itself has always had for this exact moment). Once a cage already
/// exists, every subsequent queen move must still be knight-distance —
/// unchanged from before. `require_kd_even_first` reproduces the earlier,
/// stricter reading when true (kept for comparison).
fn queen_only_kd_move(wk: u8, wq: u8, bk: u8, require_kd_even_first: bool) -> Option<(u8, u8)> {
    let mut wm = Vec::new();
    white_moves(wk, wq, bk, &mut wm);
    let cur_cage = cage_size_q(wk, wq, bk);
    let mut best: Option<(i32, u8)> = None;
    for &(nk, nq) in &wm {
        if nk != wk {
            continue; // a king move -- forbidden in this sub-method by definition
        }
        let already_kd = is_knight_dist(nq, bk);
        if !already_kd && (require_kd_even_first || cur_cage.is_some()) {
            continue;
        }
        let Some(cage) = cage_size_q(wk, nq, bk) else {
            continue;
        };
        if best.is_none_or(|(c, _)| cage < c) {
            best = Some((cage, nq));
        }
    }
    best.map(|(_, nq)| (wk, nq))
}

pub fn solve_queen_only_confine(require_kd_even_first: bool) -> Vec<i16> {
    let mut wtm = vec![-1i16; NPOS];
    let mut btm = vec![-1i16; NPOS];
    for i in 0..NPOS {
        let (wk, wq, bk) = unidx(i);
        if legal_wtm(wk, wq, bk) && corner_pair_target_reached(wk, wq, bk) {
            wtm[i] = 0;
        }
    }
    for i in 0..NPOS {
        let (wk, wq, bk) = unidx(i);
        if !legal_btm(wk, wq, bk) {
            continue;
        }
        let mut bm = Vec::new();
        black_moves(wk, wq, bk, &mut bm);
        if bm.is_empty() {
            btm[i] = if queen_hits(wq, bk, wk) { 0 } else { -2 }; // mate: success; stalemate: failure
        }
    }
    let mut iter_n = 0u32;
    loop {
        iter_n += 1;
        let mut changed = false;
        for i in 0..NPOS {
            let (wk, wq, bk) = unidx(i);
            if !legal_wtm(wk, wq, bk) || wtm[i] != -1 {
                continue; // != -1, not >= 0: a -2 (determined failure) cell must also be skipped,
                          // or it gets needlessly reprocessed forever, forcing changed=true every
                          // pass with no actual progress -- the bug that made the first run of this
                          // scan hang indefinitely instead of converging in a few seconds.
            }
            let Some((nk, nq)) = queen_only_kd_move(wk, wq, bk, require_kd_even_first) else {
                wtm[i] = -2; // stuck: no knight-distance queen move available
                changed = true;
                continue;
            };
            let v = btm[idx(nk, nq, bk)];
            if v >= 0 {
                wtm[i] = v + 1;
                changed = true;
            } else if v == -2 {
                wtm[i] = -2;
                changed = true;
            }
        }
        if iter_n % 5 == 0 || !changed {
            let w_unresolved = wtm.iter().filter(|&&v| v == -1).count();
            let b_unresolved = btm.iter().filter(|&&v| v == -1).count();
            eprintln!("iter {iter_n}: changed={changed} wtm unresolved={w_unresolved} btm unresolved={b_unresolved}");
        }
        for i in 0..NPOS {
            let (wk, wq, bk) = unidx(i);
            if !legal_btm(wk, wq, bk) || btm[i] != -1 {
                continue;
            }
            let mut bm = Vec::new();
            black_moves(wk, wq, bk, &mut bm);
            let mut any_fail = false;
            let mut all_determined = true;
            let mut worst = -1i32;
            for &(d, cap) in &bm {
                if cap {
                    any_fail = true;
                    break;
                }
                let v = wtm[idx(wk, wq, d)];
                if v == -2 {
                    any_fail = true;
                    break;
                }
                if v == -1 {
                    all_determined = false;
                    continue;
                }
                worst = worst.max(v as i32);
            }
            if any_fail {
                btm[i] = -2;
                changed = true;
            } else if all_determined {
                btm[i] = (worst + 1) as i16;
                changed = true;
            }
        }
        if !changed {
            break;
        }
    }
    wtm
}

/// Daniel, 2026-09-12: drop the cage-SIZE comparison entirely, at every
/// step, not just the first move — "too hard to see in blitz." The rule
/// becomes: if any knight-distance cage-forming move exists, ANY of them is
/// fine; otherwise, ANY cage-forming move at all is fine. No ranking within
/// either group. Since this makes every position with more than one
/// qualifying move a genuine multi-valued choice, "how much would that cost
/// us" has to be measured the same way every other tie in this project has
/// been: does EVERY one of the qualifying moves still reach the target
/// (not just the one a size-based rule happens to prefer)?
fn queen_only_any_cage_moves(wk: u8, wq: u8, bk: u8) -> Vec<u8> {
    let mut wm = Vec::new();
    white_moves(wk, wq, bk, &mut wm);
    let mut kd_moves = Vec::new();
    let mut any_moves = Vec::new();
    for &(nk, nq) in &wm {
        if nk != wk {
            continue; // a king move -- forbidden in this sub-method by definition
        }
        if cage_size_q(wk, nq, bk).is_none() {
            continue;
        }
        if is_knight_dist(nq, bk) {
            kd_moves.push(nq);
        } else {
            any_moves.push(nq);
        }
    }
    if !kd_moves.is_empty() {
        kd_moves
    } else {
        any_moves
    }
}

/// Daniel, 2026-09-12, corrected TWICE now: the size-blindness is for
/// ESTABLISHING knight-distance (`!is_knight_dist(wq, bk)` — NOT merely
/// "no cage yet"; Daniel's own examples both already have a geometric cage at
/// the literal starting FEN, just not yet at knight-distance) -- if a
/// knight-distance move is available there, ANY of them is fine (no size
/// comparison, no check-exclusion: "there is no rule for the cage
/// establishing that disallows check"); if not, ANY cage-forming move is
/// fine (again no size comparison, checks still allowed). But "once we
/// have the cage, then with the queen we only play the L distance moves,
/// which are making the cage smaller" -- once ALREADY at knight-distance,
/// a queen move must be BOTH knight-distance AND a strict improvement over
/// the current cage size to count at all. If no such move exists there,
/// this position fails the method here (a king move would be needed).
fn queen_only_l_distance_shrink_or_any(wk: u8, wq: u8, bk: u8) -> Vec<u8> {
    let mut wm = Vec::new();
    white_moves(wk, wq, bk, &mut wm);
    let cur_cage = cage_size_q(wk, wq, bk);
    let already_kd = is_knight_dist(wq, bk);
    let mut kd_moves = Vec::new();
    let mut any_moves = Vec::new();
    for &(nk, nq) in &wm {
        if nk != wk {
            continue; // a king move -- forbidden in this sub-method by definition
        }
        let Some(cage) = cage_size_q(wk, nq, bk) else {
            continue;
        };
        let kd = is_knight_dist(nq, bk);
        if !already_kd {
            // establishing knight-distance for the first time (or after
            // losing it): no size comparison, checks allowed either way
            if kd {
                kd_moves.push(nq);
            } else {
                any_moves.push(nq);
            }
        } else if let Some(cs) = cur_cage {
            // already at knight-distance: must be KD AND strictly shrink
            if kd && cage < cs {
                kd_moves.push(nq);
            }
        }
    }
    if !kd_moves.is_empty() {
        kd_moves
    } else {
        any_moves
    }
}

pub fn solve_queen_only_confine_l_shrink_multi() -> Vec<i16> {
    let mut wtm = vec![-1i16; NPOS];
    let mut btm = vec![-1i16; NPOS];
    for i in 0..NPOS {
        let (wk, wq, bk) = unidx(i);
        if legal_wtm(wk, wq, bk) && corner_pair_target_reached(wk, wq, bk) {
            wtm[i] = 0;
        }
    }
    for i in 0..NPOS {
        let (wk, wq, bk) = unidx(i);
        if !legal_btm(wk, wq, bk) {
            continue;
        }
        let mut bm = Vec::new();
        black_moves(wk, wq, bk, &mut bm);
        if bm.is_empty() {
            btm[i] = if queen_hits(wq, bk, wk) { 0 } else { -2 };
        }
    }
    loop {
        let mut changed = false;
        for i in 0..NPOS {
            let (wk, wq, bk) = unidx(i);
            if !legal_wtm(wk, wq, bk) || wtm[i] != -1 {
                continue;
            }
            let moves = queen_only_l_distance_shrink_or_any(wk, wq, bk);
            if moves.is_empty() {
                wtm[i] = -2;
                changed = true;
                continue;
            }
            let mut any_fail = false;
            let mut all_determined = true;
            let mut worst = -1i32;
            for &nq in &moves {
                let v = btm[idx(wk, nq, bk)];
                if v == -2 {
                    any_fail = true;
                    break;
                }
                if v == -1 {
                    all_determined = false;
                    continue;
                }
                worst = worst.max(v as i32);
            }
            if any_fail {
                wtm[i] = -2;
                changed = true;
            } else if all_determined {
                wtm[i] = (worst + 1) as i16;
                changed = true;
            }
        }
        for i in 0..NPOS {
            let (wk, wq, bk) = unidx(i);
            if !legal_btm(wk, wq, bk) || btm[i] != -1 {
                continue;
            }
            let mut bm = Vec::new();
            black_moves(wk, wq, bk, &mut bm);
            let mut any_fail = false;
            let mut all_determined = true;
            let mut worst = -1i32;
            for &(d, cap) in &bm {
                if cap {
                    any_fail = true;
                    break;
                }
                let v = wtm[idx(wk, wq, d)];
                if v == -2 {
                    any_fail = true;
                    break;
                }
                if v == -1 {
                    all_determined = false;
                    continue;
                }
                worst = worst.max(v as i32);
            }
            if any_fail {
                btm[i] = -2;
                changed = true;
            } else if all_determined {
                btm[i] = (worst + 1) as i16;
                changed = true;
            }
        }
        if !changed {
            break;
        }
    }
    wtm
}

pub fn solve_queen_only_confine_multi() -> Vec<i16> {
    let mut wtm = vec![-1i16; NPOS];
    let mut btm = vec![-1i16; NPOS];
    for i in 0..NPOS {
        let (wk, wq, bk) = unidx(i);
        if legal_wtm(wk, wq, bk) && corner_pair_target_reached(wk, wq, bk) {
            wtm[i] = 0;
        }
    }
    for i in 0..NPOS {
        let (wk, wq, bk) = unidx(i);
        if !legal_btm(wk, wq, bk) {
            continue;
        }
        let mut bm = Vec::new();
        black_moves(wk, wq, bk, &mut bm);
        if bm.is_empty() {
            btm[i] = if queen_hits(wq, bk, wk) { 0 } else { -2 };
        }
    }
    loop {
        let mut changed = false;
        for i in 0..NPOS {
            let (wk, wq, bk) = unidx(i);
            if !legal_wtm(wk, wq, bk) || wtm[i] != -1 {
                continue;
            }
            let moves = queen_only_any_cage_moves(wk, wq, bk);
            if moves.is_empty() {
                wtm[i] = -2;
                changed = true;
                continue;
            }
            // Multi-valued: EVERY qualifying move must itself resolve, and
            // if any one of them is a determined failure, a human free to
            // pick any of the tied moves could pick that one -- so the
            // whole position counts as failing.
            let mut any_fail = false;
            let mut all_determined = true;
            let mut worst = -1i32;
            for &nq in &moves {
                let v = btm[idx(wk, nq, bk)];
                if v == -2 {
                    any_fail = true;
                    break;
                }
                if v == -1 {
                    all_determined = false;
                    continue;
                }
                worst = worst.max(v as i32);
            }
            if any_fail {
                wtm[i] = -2;
                changed = true;
            } else if all_determined {
                wtm[i] = (worst + 1) as i16;
                changed = true;
            }
        }
        for i in 0..NPOS {
            let (wk, wq, bk) = unidx(i);
            if !legal_btm(wk, wq, bk) || btm[i] != -1 {
                continue;
            }
            let mut bm = Vec::new();
            black_moves(wk, wq, bk, &mut bm);
            let mut any_fail = false;
            let mut all_determined = true;
            let mut worst = -1i32;
            for &(d, cap) in &bm {
                if cap {
                    any_fail = true;
                    break;
                }
                let v = wtm[idx(wk, wq, d)];
                if v == -2 {
                    any_fail = true;
                    break;
                }
                if v == -1 {
                    all_determined = false;
                    continue;
                }
                worst = worst.max(v as i32);
            }
            if any_fail {
                btm[i] = -2;
                changed = true;
            } else if all_determined {
                btm[i] = (worst + 1) as i16;
                changed = true;
            }
        }
        if !changed {
            break;
        }
    }
    wtm
}

pub fn trace_worst_over_choices(allowed: fn(u8, u8, u8) -> Vec<(u8, u8)>) {
    eprintln!("solving (~4s)...");
    let (wtm, _illegal) = full_solve_multi(allowed);
    let black_value = |wtm: &[i16], nk: u8, nq: u8, bk: u8| -> i16 {
        let mut bm = Vec::new();
        black_moves(nk, nq, bk, &mut bm);
        if bm.is_empty() {
            return if queen_hits(nq, bk, nk) { 0 } else { -2 };
        }
        let mut worst = -1i16;
        for &(d, cap) in &bm {
            if cap {
                return -2;
            }
            let v = wtm[idx(nk, nq, d)];
            if v < 0 {
                return -1;
            }
            worst = worst.max(v);
        }
        worst + 1
    };
    let stdin = std::io::stdin();
    for line in std::io::BufRead::lines(stdin.lock()) {
        let line = line.unwrap();
        let line = line.trim();
        if line.is_empty() {
            continue;
        }
        let Some((mut wk, mut wq, mut bk)) = parse_fen(line) else {
            eprintln!("bad FEN: {line}");
            continue;
        };
        let mut uci: Vec<String> = Vec::new();
        let mut ok = true;
        for _ in 0..400 {
            let actions = allowed(wk, wq, bk);
            if actions.is_empty() {
                eprintln!("policy declined at {}", fen(wk, wq, bk, true));
                ok = false;
                break;
            }
            let &(nk, nq) = actions
                .iter()
                .max_by_key(|&&(nk, nq)| black_value(&wtm, nk, nq, bk))
                .unwrap();
            uci.push(format!("{}{}", name(if nk != wk { wk } else { wq }), name(if nk != wk { nk } else { nq })));
            let mut bm = Vec::new();
            black_moves(nk, nq, bk, &mut bm);
            if bm.is_empty() {
                break; // mate
            }
            let mut worst_reply = bm[0].0;
            let mut worst_val = -2i32;
            for &(d, cap) in &bm {
                if cap {
                    worst_reply = d;
                    break;
                }
                let v = wtm[idx(nk, nq, d)];
                let score = if v < 0 { i32::MAX - 1 } else { v as i32 };
                if score > worst_val {
                    worst_val = score;
                    worst_reply = d;
                }
            }
            uci.push(format!("{}{}", name(bk), name(worst_reply)));
            wk = nk;
            wq = nq;
            bk = worst_reply;
        }
        if ok {
            println!("{} | {}", line, uci.join(" "));
        }
    }
}

pub fn full_solve_multi<F: Fn(u8, u8, u8) -> Vec<(u8, u8)>>(allowed: F) -> (Vec<i16>, i64) {
    let mut wtm = vec![-1i16; NPOS];
    let mut btm = vec![-1i16; NPOS];
    let mut bm = Vec::with_capacity(8);
    let mut illegal_actions = 0i64;

    for i in 0..NPOS {
        let (wk, wq, bk) = unidx(i);
        if !legal_btm(wk, wq, bk) {
            continue;
        }
        black_moves(wk, wq, bk, &mut bm);
        if bm.is_empty() {
            btm[i] = if queen_hits(wq, bk, wk) { 0 } else { -2 };
        }
    }
    loop {
        let mut changed = false;
        for i in 0..NPOS {
            let (wk, wq, bk) = unidx(i);
            if !legal_wtm(wk, wq, bk) || wtm[i] >= 0 {
                continue;
            }
            let actions = allowed(wk, wq, bk);
            if actions.is_empty() {
                continue; // rule declines here: stays unresolved
            }
            let mut wmoves = Vec::new();
            white_moves(wk, wq, bk, &mut wmoves);
            let mut worst = -1i16;
            let mut all_resolved = true;
            for &(nk, nq) in &actions {
                if !wmoves.contains(&(nk, nq)) {
                    illegal_actions += 1;
                    all_resolved = false;
                    continue;
                }
                let v = btm[idx(nk, nq, bk)];
                if v < 0 {
                    all_resolved = false;
                    continue;
                }
                worst = worst.max(v);
            }
            if all_resolved {
                wtm[i] = worst + 1;
                changed = true;
            }
        }
        for i in 0..NPOS {
            let (wk, wq, bk) = unidx(i);
            if !legal_btm(wk, wq, bk) || btm[i] != -1 {
                continue;
            }
            black_moves(wk, wq, bk, &mut bm);
            let mut worst = -1i16;
            let mut all = true;
            for &(d, cap) in &bm {
                if cap {
                    all = false;
                    break;
                }
                let v = wtm[idx(wk, wq, d)];
                if v < 0 {
                    all = false;
                    break;
                }
                worst = worst.max(v);
            }
            if all {
                btm[i] = worst + 1;
                changed = true;
            }
        }
        if !changed {
            break;
        }
    }
    (wtm, illegal_actions)
}

pub fn audit_method_multi(name: &str, allowed: impl Fn(u8, u8, u8) -> Vec<(u8, u8)>) {
    let (val, illegal_actions) = full_solve_multi(&allowed);
    let (mut tot, mut ok, mut worst, mut sum) = (0usize, 0usize, 0i32, 0i64);
    let mut worst_i = 0usize;
    for i in 0..NPOS {
        let (wk, wq, bk) = unidx(i);
        if !legal_wtm(wk, wq, bk) {
            continue;
        }
        tot += 1;
        if val[i] >= 0 {
            ok += 1;
            sum += val[i] as i64;
            if (val[i] as i32) > worst {
                worst = val[i] as i32;
                worst_i = i;
            }
        }
    }
    let (wk, wq, bk) = unidx(worst_i);
    println!("== {name} (multi-valued: every allowed move at every step must resolve) ==");
    println!(
        "  {ok}/{tot} mated ({:.4}%), mean {:.3} plies = {:.3} white moves, worst-case-over-all-choices {worst} plies = {} white moves ({})",
        100.0 * ok as f64 / tot as f64,
        sum as f64 / ok as f64,
        sum as f64 / ok as f64 / 2.0,
        (worst + 1) / 2,
        fen(wk, wq, bk, true),
    );
    if illegal_actions != 0 {
        println!("  ILLEGAL ACTIONS returned by the rule: {illegal_actions}");
    }
    println!("  unresolved (some allowed choice never converges): {}", tot - ok);
}

pub fn audit_method(name: &str, policy: impl Fn(u8, u8, u8) -> Option<(u8, u8)>) {
    let (val, illegal_actions) = full_solve_q(&policy);
    let (mut tot, mut ok, mut worst, mut sum) = (0usize, 0usize, 0i32, 0i64);
    let mut worst_i = 0usize;
    for i in 0..NPOS {
        let (wk, wq, bk) = unidx(i);
        if !legal_wtm(wk, wq, bk) {
            continue;
        }
        tot += 1;
        if val[i] >= 0 {
            ok += 1;
            sum += val[i] as i64;
            if (val[i] as i32) > worst {
                worst = val[i] as i32;
                worst_i = i;
            }
        }
    }
    let (wk, wq, bk) = unidx(worst_i);
    println!("== {name} ==");
    println!(
        "  {ok}/{tot} mated ({:.4}%), mean {:.3} plies = {:.3} white moves, worst {worst} plies = {} white moves ({})",
        100.0 * ok as f64 / tot as f64,
        sum as f64 / ok as f64,
        sum as f64 / ok as f64 / 2.0,
        (worst + 1) / 2,
        fen(wk, wq, bk, true),
    );
    if illegal_actions != 0 {
        println!("  ILLEGAL ACTIONS returned by the policy: {illegal_actions}");
    }
    println!("  unresolved (stuck / policy declined / cycle): {}", tot - ok);
}

/// Print up to `n` unresolved (stuck) roots, and simulate the policy on each
/// for up to `steps` White moves, so a cycle is visible rather than merely
/// counted.
pub fn trace_unresolved(policy: impl Fn(u8, u8, u8) -> Option<(u8, u8)>, n: usize, steps: usize) {
    let (val, _illegal) = full_solve_q(&policy);
    let mut shown = 0usize;
    for i in 0..NPOS {
        if shown >= n {
            break;
        }
        let (wk, wq, bk) = unidx(i);
        if !legal_wtm(wk, wq, bk) || val[i] >= 0 {
            continue;
        }
        shown += 1;
        println!("--- unresolved root: {} ---", fen(wk, wq, bk, true));
        let (mut ck, mut cq, mut cb) = (wk, wq, bk);
        let mut seen: Vec<(u8, u8, u8)> = Vec::new();
        for step in 0..steps {
            let Some((nk, nq)) = policy(ck, cq, cb) else {
                println!("  [{step}] policy declines at {}", fen(ck, cq, cb, true));
                break;
            };
            let mut bm = Vec::new();
            black_moves(nk, nq, cb, &mut bm);
            if bm.is_empty() {
                println!(
                    "  [{step}] {} -> mate/stalemate at {}",
                    fen(ck, cq, cb, true),
                    fen(nk, nq, cb, true)
                );
                break;
            }
            // worst-case (for White) legal Black reply, to stress the policy
            let mut worst_reply = bm[0].0;
            let mut worst_val = i32::MIN;
            for &(d, cap) in &bm {
                if cap {
                    worst_reply = d; // capturing the queen is worst for White
                    break;
                }
                let v = val[idx(nk, nq, d)];
                let score = if v < 0 { i32::MAX - 1 } else { v as i32 };
                if score > worst_val {
                    worst_val = score;
                    worst_reply = d;
                }
            }
            let key = (nk, nq, worst_reply);
            if seen.contains(&key) {
                println!(
                    "  [{step}] {} -> Q/K to {} then {} REPEATS a prior position -> cycle",
                    fen(ck, cq, cb, true),
                    name(nq),
                    fen(nk, nq, worst_reply, true)
                );
                break;
            }
            seen.push(key);
            println!(
                "  [{step}] {} -> ({}) Black best {} -> {}",
                fen(ck, cq, cb, true),
                if nk != ck { format!("K{}", name(nk)) } else { format!("Q{}", name(nq)) },
                name(worst_reply),
                fen(nk, nq, worst_reply, true)
            );
            ck = nk;
            cq = nq;
            cb = worst_reply;
            if step + 1 == steps {
                println!("  ... still going after {steps} steps, no cycle detected yet");
            }
        }
    }
}

// -------------------------------------------------------------------- selftest

pub fn selftest() {
    let mut n = 0usize;
    for i in 0..NPOS {
        let (wk, wq, bk) = unidx(i);
        if legal_wtm(wk, wq, bk) {
            n += 1;
        }
    }
    println!("legal KQK positions, White to move, queen present = {n}");
    println!("  expected (docs/krk-methods-written-out.md via Daniel, 2026-08-29) = 144508");
    let mut failures: Vec<String> = Vec::new();
    if n != 144508 {
        failures.push(format!("legal root count {n}, expected 144508"));
    }

    let (wtm, _btm) = optimal_dtm();
    let mut worst = -1i16;
    let mut worst_i = 0;
    let mut unsolved = 0;
    let mut sum = 0i64;
    let mut solved = 0i64;
    for i in 0..NPOS {
        let (wk, wq, bk) = unidx(i);
        if !legal_wtm(wk, wq, bk) {
            continue;
        }
        if wtm[i] < 0 {
            unsolved += 1;
        } else {
            sum += wtm[i] as i64;
            solved += 1;
            if wtm[i] > worst {
                worst = wtm[i];
                worst_i = i;
            }
        }
    }
    let (wk, wq, bk) = unidx(worst_i);
    let mean_plies = sum as f64 / solved as f64;
    println!(
        "optimal play: unsolved={unsolved} longest={} plies = {} white moves ({}), mean {:.3} plies = {:.3} white moves",
        worst,
        (worst + 1) / 2,
        fen(wk, wq, bk, true),
        mean_plies,
        mean_plies / 2.0,
    );
    if unsolved != 0 {
        failures.push(format!(
            "{unsolved} legal roots unsolved under optimal play"
        ));
    }

    if failures.is_empty() {
        println!("SELFTEST PASSED");
    } else {
        println!("SELFTEST FAILED:");
        for f in &failures {
            println!("  {f}");
        }
        std::process::exit(1);
    }
}

pub fn parse_fen(s: &str) -> Option<(u8, u8, u8)> {
    let board = s.split_whitespace().next()?;
    let mut wk = None;
    let mut wq = None;
    let mut bk = None;
    let mut rank = 7i32;
    let mut file = 0i32;
    for row in board.split('/') {
        file = 0;
        for c in row.chars() {
            if let Some(d) = c.to_digit(10) {
                file += d as i32;
            } else {
                let sq = mk(file, rank);
                match c {
                    'K' => wk = Some(sq),
                    'Q' => wq = Some(sq),
                    'k' => bk = Some(sq),
                    _ => {}
                }
                file += 1;
            }
        }
        rank -= 1;
    }
    let _ = file;
    Some((wk?, wq?, bk?))
}

pub fn explain(wk: u8, wq: u8, bk: u8) {
    println!("position: {}", fen(wk, wq, bk, true));
    let raw_cage = cage_size_q(wk, wq, bk);
    // Report the cage the way the rules see it: one that leaves the black king
    // no square is INVALID and counts as no cage (Daniel, 2026-09-12). The
    // diagnostic used to print the raw rectangle and mislead.
    let mut bm0 = Vec::new();
    black_moves(wk, wq, bk, &mut bm0);
    let cur_cage = if raw_cage.is_some() && bm0.is_empty() { None } else { raw_cage };
    if raw_cage.is_some() && bm0.is_empty() {
        println!("current cage: {raw_cage:?} -- INVALID (the black king has no square), counts as none");
    } else {
        println!("current cage: {cur_cage:?}");
    }
    let mut wm = Vec::new();
    white_moves(wk, wq, bk, &mut wm);
    let cands = queen_cage_candidates(wk, bk, &wm, cur_cage);
    println!("queen cage candidates (knight_dist, cage, dest):");
    let mut sorted = cands.clone();
    sorted.sort_by_key(|&(kd, cage, sq)| (!kd, cage, sq));
    for (kd, cage, sq) in &sorted {
        let qualifies_shrink = cur_cage.is_none_or(|cs| *cage < cs);
        println!(
            "  {} cage={} kd={} shrinks_current={}",
            name(*sq),
            cage,
            kd,
            qualifies_shrink
        );
    }
    let cur = manhattan(wk, bk);
    println!("king Manhattan distance to black king: {cur}");
    for &(nk, nq) in &wm {
        if nq != wq {
            continue;
        }
        let d = manhattan(nk, bk);
        let stale = false;
        println!("  K{} dist={} stalemates={}", name(nk), d, stale);
    }
    println!("policy chooses: {:?}", daniel_kqk(wk, wq, bk).map(|(nk, nq)| {
        if nk != wk {
            format!("K{}", name(nk))
        } else {
            format!("Q{}", name(nq))
        }
    }));
}

/// All mate-in-one queen destinations from this position (there may be more
/// than one — this rule's tie-break is NOT settled; Daniel's call, not
/// filled in here).
pub fn mate_in_one_all(wk: u8, wq: u8, bk: u8) -> Vec<u8> {
    let mut wm = Vec::new();
    white_moves(wk, wq, bk, &mut wm);
    let mut bm = Vec::new();
    let mut out = Vec::new();
    for &(nk, nq) in &wm {
        if nk != wk {
            continue; // a king move cannot itself deliver mate here
        }
        black_moves(nk, nq, bk, &mut bm);
        if bm.is_empty() && queen_hits(nq, bk, nk) {
            out.push(nq);
        }
    }
    out
}

/// Scan every legal root for mate-in-one, and report how many have exactly
/// one mating square versus more than one (a real tie) — printing a sample
/// of the tied ones so an actual tie-break rule can be read off real
/// positions instead of guessed.
pub fn mate1_survey(sample: usize) {
    let (mut one, mut tied) = (0usize, 0usize);
    let mut shown = 0usize;
    for i in 0..NPOS {
        let (wk, wq, bk) = unidx(i);
        if !legal_wtm(wk, wq, bk) {
            continue;
        }
        let squares = mate_in_one_all(wk, wq, bk);
        if squares.is_empty() {
            continue;
        }
        if squares.len() == 1 {
            one += 1;
        } else {
            tied += 1;
            if shown < sample {
                shown += 1;
                let names: Vec<String> = squares.iter().map(|&s| name(s)).collect();
                println!("{}  mates: {}", fen(wk, wq, bk, true), names.join(", "));
            }
        }
    }
    println!("mate-in-one roots: {one} with exactly one mating square, {tied} with more than one (a real tie)");
}

pub fn best_moves(wk: u8, wq: u8, bk: u8) {
    println!("computing exact DTM (whole table, ~1s)...");
    let (wtm, btm) = optimal_dtm();
    let v = wtm[idx(wk, wq, bk)];
    println!("position {}: optimal DTM = {v} plies", fen(wk, wq, bk, true));
    let mut wm = Vec::new();
    white_moves(wk, wq, bk, &mut wm);
    let mut scored: Vec<(i16, u8, u8)> = Vec::new();
    for &(nk, nq) in &wm {
        let bv = btm[idx(nk, nq, bk)];
        scored.push((bv, nk, nq));
    }
    scored.sort();
    for (bv, nk, nq) in scored {
        let mv = if nk != wk { format!("K{}", name(nk)) } else { format!("Q{}", name(nq)) };
        let mark = if bv >= 0 && bv + 1 == v { " <= OPTIMAL" } else { "" };
        println!("  {mv:6} -> btm={bv}{mark}");
    }
}

/// Play the policy against Black's WORST-CASE defense (by the exact DTM
/// table, computed once and reused for every input FEN), and print the game
/// as a UCI move list on one line: `<fen> | <uci moves...>`.  A separate
/// python-chess pass turns this into a checked, headered PGN — the project's
/// own binding rule (ALWAYS PGN, NEVER PROSE) requires a generated line
/// checked move-by-move for legality and mate, not a hand-typed one.
pub fn game_mode() {
    eprintln!("computing exact DTM (whole table, ~1s)...");
    let (wtm, _btm) = optimal_dtm();
    let stdin = std::io::stdin();
    for line in std::io::BufRead::lines(stdin.lock()) {
        let line = line.unwrap();
        let line = line.trim();
        if line.is_empty() {
            continue;
        }
        let Some((mut wk, mut wq, mut bk)) = parse_fen(line) else {
            eprintln!("bad FEN: {line}");
            continue;
        };
        if !legal_wtm(wk, wq, bk) {
            eprintln!("illegal root: {line}");
            continue;
        }
        let mut uci: Vec<String> = Vec::new();
        let mut ok = true;
        for _ in 0..400 {
            let Some((nk, nq)) = daniel_kqk(wk, wq, bk) else {
                eprintln!("policy declined at {}", fen(wk, wq, bk, true));
                ok = false;
                break;
            };
            let from = if nk != wk { wk } else { wq };
            uci.push(format!("{}{}", name(from), name(if nk != wk { nk } else { nq })));
            let mut bm = Vec::new();
            black_moves(nk, nq, bk, &mut bm);
            if bm.is_empty() {
                break; // mate (or, if this ever happens, stalemate — the PGN check below will tell)
            }
            // Black's worst-case reply, by the exact DTM table.
            let mut worst_reply = bm[0].0;
            let mut worst_val = -2i32;
            for &(d, cap) in &bm {
                if cap {
                    worst_reply = d; // capturing the queen is worst for White
                    break;
                }
                let v = wtm[idx(nk, nq, d)];
                let score = v as i32;
                if score > worst_val {
                    worst_val = score;
                    worst_reply = d;
                }
            }
            uci.push(format!("{}{}", name(bk), name(worst_reply)));
            wk = nk;
            wq = nq;
            bk = worst_reply;
        }
        if ok {
            println!("{} | {}", line, uci.join(" "));
        }
    }
}

/// Same as `game_mode`, except Black's adversary is the POLICY's OWN
/// fixpoint value (`full_solve_q`), not the exact-optimal-play DTM table —
/// this is the black defense that actually realizes the worst case reported
/// by `audit_method`, which the optimal-DTM adversary in `game_mode` is not
/// guaranteed to reach (a locally-worst-under-optimal-play reply need not be
/// locally-worst-under-THIS-policy's play).
pub fn game_mode_worst() {
    eprintln!("computing the policy's own fixpoint (whole table, ~4s)...");
    let (val, illegal) = full_solve_q(daniel_kqk);
    if illegal != 0 {
        eprintln!("WARNING: policy returned {illegal} illegal actions during solve");
    }
    let stdin = std::io::stdin();
    for line in std::io::BufRead::lines(stdin.lock()) {
        let line = line.unwrap();
        let line = line.trim();
        if line.is_empty() {
            continue;
        }
        let Some((mut wk, mut wq, mut bk)) = parse_fen(line) else {
            eprintln!("bad FEN: {line}");
            continue;
        };
        if !legal_wtm(wk, wq, bk) {
            eprintln!("illegal root: {line}");
            continue;
        }
        let mut uci: Vec<String> = Vec::new();
        let mut ok = true;
        for _ in 0..400 {
            let Some((nk, nq)) = daniel_kqk(wk, wq, bk) else {
                eprintln!("policy declined at {}", fen(wk, wq, bk, true));
                ok = false;
                break;
            };
            let from = if nk != wk { wk } else { wq };
            uci.push(format!("{}{}", name(from), name(if nk != wk { nk } else { nq })));
            let mut bm = Vec::new();
            black_moves(nk, nq, bk, &mut bm);
            if bm.is_empty() {
                break;
            }
            let mut worst_reply = bm[0].0;
            let mut worst_val = -2i32;
            for &(d, cap) in &bm {
                if cap {
                    worst_reply = d; // capturing the queen is worst for White
                    break;
                }
                let v = val[idx(nk, nq, d)];
                let score = v as i32; // -1 (unresolved) sorts lowest, which cannot happen post-audit
                if score > worst_val {
                    worst_val = score;
                    worst_reply = d;
                }
            }
            uci.push(format!("{}{}", name(bk), name(worst_reply)));
            wk = nk;
            wq = nq;
            bk = worst_reply;
        }
        if ok {
            println!("{} | {}", line, uci.join(" "));
        }
    }
}

/// Same job as `trace_unresolved`, but emits `fen | uci moves` lines (like
/// `game_mode`) instead of a human-readable trace, so the exact same cycles
/// can be piped through a PGN checker instead of hand-transcribed.  Uses the
/// SAME worst-reply scoring as `trace_unresolved` (unresolved sorts as
/// worst-for-White, not as -1) — `game_mode_worst`'s naive `v as i32` is
/// wrong for this purpose, since an unresolved reply (perpetual, never
/// mated) is the single worst outcome for White, not the least bad one.
pub fn trace_unresolved_uci(policy: impl Fn(u8, u8, u8) -> Option<(u8, u8)>, n: usize, max_steps: usize) {
    eprintln!("solving (~4s)...");
    let (val, _illegal) = full_solve_q(&policy);
    let mut shown = 0usize;
    for i in 0..NPOS {
        if shown >= n {
            break;
        }
        let (wk, wq, bk) = unidx(i);
        if !legal_wtm(wk, wq, bk) || val[i] >= 0 {
            continue;
        }
        shown += 1;
        let root_fen = fen(wk, wq, bk, true);
        let (mut ck, mut cq, mut cb) = (wk, wq, bk);
        let mut seen: Vec<(u8, u8, u8)> = Vec::new();
        let mut uci: Vec<String> = Vec::new();
        let mut closed = false;
        for _ in 0..max_steps {
            let Some((nk, nq)) = policy(ck, cq, cb) else {
                break; // policy declines - print what we have
            };
            let from = if nk != ck { ck } else { cq };
            uci.push(format!("{}{}", name(from), name(if nk != ck { nk } else { nq })));
            let mut bm = Vec::new();
            black_moves(nk, nq, cb, &mut bm);
            if bm.is_empty() {
                break; // mate/stalemate
            }
            let mut worst_reply = bm[0].0;
            let mut worst_val = i32::MIN;
            for &(d, cap) in &bm {
                if cap {
                    worst_reply = d;
                    break;
                }
                let v = val[idx(nk, nq, d)];
                let score = if v < 0 { i32::MAX - 1 } else { v as i32 };
                if score > worst_val {
                    worst_val = score;
                    worst_reply = d;
                }
            }
            uci.push(format!("{}{}", name(cb), name(worst_reply)));
            let key = (nk, nq, worst_reply);
            ck = nk;
            cq = nq;
            cb = worst_reply;
            if seen.contains(&key) {
                closed = true;
                break;
            }
            seen.push(key);
        }
        println!("{} | {} | {}", root_fen, uci.join(" "), if closed { "CYCLE" } else { "OPEN" });
    }
}

/// This binary's own source identity, stamped into every published KQK game.
///
/// Until 2026-09-30 this returned the PACKAGE VERSION — `kqk_daniel 0.1.0` — which
/// is the same string for every build of every commit, so a published KQK game
/// could not be bound to the source that produced it and the method document's
/// example game had in fact gone stale unnoticed.
///
/// FNV-1a, 64-bit, over the material-independent board primitives followed by
/// this file, with LINE ENDINGS NORMALISED.  The order is fixed and matches the
/// independent publisher-side check in `tools/kqk_pgn.py`.
pub fn build_id() -> String {
    const SOURCES: [&str; 2] = [include_str!("../board.rs"), include_str!("kqk_daniel.rs")];
    let mut h: u64 = 0xcbf2_9ce4_8422_2325;
    for src in SOURCES {
        let bytes = src.as_bytes();
        for (i, b) in bytes.iter().enumerate() {
            if *b == b'\r' && bytes.get(i + 1) == Some(&b'\n') {
                continue;
            }
            h ^= *b as u64;
            h = h.wrapping_mul(0x100_0000_01b3);
        }
    }
    format!("{h:016x}")
}

pub fn main() {
    let args: Vec<String> = env::args().collect();
    let mode = args.get(1).map(|s| s.as_str()).unwrap_or("selftest");
    match mode {
        "selftest" => selftest(),
        "king_first_manhattan_then_chebyshev_scan" => {
            // Daniel, 2026-09-12: same 448 roots, but the king move is now
            // chosen by Manhattan distance FIRST, then Chebyshev distance
            // as the tie-break among Manhattan-tied candidates (narrowing
            // the Manhattan-tied set from king_first_manhattan_scan, not
            // replacing it) -- does THAT combination always yield a queen
            // cage move (or mate) by White's second move?
            let mut roots = 0usize;
            let mut king_choices_checked = 0usize;
            let mut all_ok = true;
            let mut counter_shown = 0usize;
            for i in 0..NPOS {
                let (wk, wq, bk) = unidx(i);
                if !legal_wtm(wk, wq, bk) || cage_size_q(wk, wq, bk).is_some() || mate_in_one_q(wk, wq, bk).is_some()
                {
                    continue;
                }
                let mut wm = Vec::new();
                white_moves(wk, wq, bk, &mut wm);
                let has_queen_cage_now = wm.iter().any(|&(nk, nq)| {
                    nk == wk && cage_size_q(wk, nq, bk).is_some()
                });
                if has_queen_cage_now {
                    continue;
                }
                roots += 1;
                let king_moves: Vec<u8> =
                    wm.iter().filter(|&&(nk, nq)| nk != wk && nq == wq).map(|&(nk, _)| nk).collect();
                let best_man = king_moves.iter().map(|&nk| manhattan(nk, bk)).min().unwrap();
                let man_tied: Vec<u8> =
                    king_moves.iter().copied().filter(|&nk| manhattan(nk, bk) == best_man).collect();
                let best_cheb = man_tied.iter().map(|&nk| chebyshev(nk, bk)).min().unwrap();
                for &nk in man_tied.iter().filter(|&&nk| chebyshev(nk, bk) == best_cheb) {
                    king_choices_checked += 1;
                    let mut bm = Vec::new();
                    black_moves(nk, wq, bk, &mut bm);
                    for &(bk2, _cap) in &bm {
                        if mate_in_one_q(nk, wq, bk2).is_some() {
                            continue;
                        }
                        let mut wm2 = Vec::new();
                        white_moves(nk, wq, bk2, &mut wm2);
                        let queen_cage_now = wm2.iter().any(|&(nk2, nq2)| {
                            nk2 == nk
                                && cage_size_q(nk, nq2, bk2).is_some()
                        });
                        if !queen_cage_now {
                            all_ok = false;
                            if counter_shown < 10 {
                                println!(
                                    "root {} -> Manhattan-then-Chebyshev king move to {} -> black replies {} -> \
                                     still no mate-in-one and no queen cage move",
                                    fen(wk, wq, bk, true),
                                    name(nk),
                                    fen(nk, wq, bk2, true)
                                );
                                counter_shown += 1;
                            }
                        }
                    }
                }
            }
            println!(
                "{roots} roots checked, {king_choices_checked} (root, tied Manhattan-then-Chebyshev king choice) \
                 pairs, every one exhaustive over Black's replies: {}",
                if all_ok {
                    "ALWAYS a queen cage move (or mate) by White's second move".to_string()
                } else {
                    format!("{counter_shown}+ counter-examples shown above")
                }
            );
        }
        "king_first_manhattan_scan" => {
            // Daniel, 2026-09-12: same question as king_first_chebyshev_scan,
            // but mandating MANHATTAN distance (king_march's own metric,
            // what the shipped policy actually uses) instead of Chebyshev.
            // For every one of the 448 "no cage yet, no mate yet" roots:
            // every king move tied for smallest MANHATTAN distance to the
            // black king, then every legal black reply from there -- does
            // the queen always have a cage move (or mate) by White's
            // SECOND move?
            let mut roots = 0usize;
            let mut king_choices_checked = 0usize;
            let mut all_ok = true;
            let mut counter_shown = 0usize;
            for i in 0..NPOS {
                let (wk, wq, bk) = unidx(i);
                if !legal_wtm(wk, wq, bk) || cage_size_q(wk, wq, bk).is_some() || mate_in_one_q(wk, wq, bk).is_some()
                {
                    continue;
                }
                let mut wm = Vec::new();
                white_moves(wk, wq, bk, &mut wm);
                let has_queen_cage_now = wm.iter().any(|&(nk, nq)| {
                    nk == wk && cage_size_q(wk, nq, bk).is_some()
                });
                if has_queen_cage_now {
                    continue;
                }
                roots += 1;
                let king_moves: Vec<u8> =
                    wm.iter().filter(|&&(nk, nq)| nk != wk && nq == wq).map(|&(nk, _)| nk).collect();
                let best_man = king_moves.iter().map(|&nk| manhattan(nk, bk)).min().unwrap();
                for &nk in king_moves.iter().filter(|&&nk| manhattan(nk, bk) == best_man) {
                    king_choices_checked += 1;
                    let mut bm = Vec::new();
                    black_moves(nk, wq, bk, &mut bm);
                    for &(bk2, _cap) in &bm {
                        if mate_in_one_q(nk, wq, bk2).is_some() {
                            continue;
                        }
                        let mut wm2 = Vec::new();
                        white_moves(nk, wq, bk2, &mut wm2);
                        let queen_cage_now = wm2.iter().any(|&(nk2, nq2)| {
                            nk2 == nk
                                && cage_size_q(nk, nq2, bk2).is_some()
                        });
                        if !queen_cage_now {
                            all_ok = false;
                            if counter_shown < 10 {
                                println!(
                                    "root {} -> Manhattan king move to {} -> black replies {} -> \
                                     still no mate-in-one and no queen cage move",
                                    fen(wk, wq, bk, true),
                                    name(nk),
                                    fen(nk, wq, bk2, true)
                                );
                                counter_shown += 1;
                            }
                        }
                    }
                }
            }
            println!(
                "{roots} roots checked, {king_choices_checked} (root, tied Manhattan king choice) pairs, \
                 every one exhaustive over Black's replies: {}",
                if all_ok {
                    "ALWAYS a queen cage move (or mate) by White's second move".to_string()
                } else {
                    format!("{counter_shown}+ counter-examples shown above")
                }
            );
        }
        "king_first_chebyshev_scan" => {
            // Daniel, 2026-09-11: for each of the 496 "no cage, no queen
            // cage move" positions, play the king move that minimizes
            // CHEBYSHEV distance to the black king (every tied choice, not
            // just one). Then, for EVERY legal black reply from there
            // (exhaustive, not just one), check whether the queen now has
            // at least one cage-forming move. Reports any (root, king
            // choice, black reply) where it still does not.
            let mut roots = 0usize;
            let mut king_choices_checked = 0usize;
            let mut all_ok = true;
            let mut counter_shown = 0usize;
            for i in 0..NPOS {
                let (wk, wq, bk) = unidx(i);
                if !legal_wtm(wk, wq, bk) || cage_size_q(wk, wq, bk).is_some() {
                    continue;
                }
                // Same correction Daniel's own question exposed: a
                // mate-in-one AT THE ROOT means the king-move question is
                // moot -- rule 1 fires before rule 2 (or any king move) is
                // ever consulted. Excluded here, not just at the reply.
                if mate_in_one_q(wk, wq, bk).is_some() {
                    continue;
                }
                let mut wm = Vec::new();
                white_moves(wk, wq, bk, &mut wm);
                let has_queen_cage_now = wm.iter().any(|&(nk, nq)| {
                    nk == wk && cage_size_q(wk, nq, bk).is_some()
                });
                if has_queen_cage_now {
                    continue; // not one of the 496
                }
                roots += 1;
                let king_moves: Vec<u8> =
                    wm.iter().filter(|&&(nk, nq)| nk != wk && nq == wq).map(|&(nk, _)| nk).collect();
                let best_cheb = king_moves.iter().map(|&nk| chebyshev(nk, bk)).min().unwrap();
                for &nk in king_moves.iter().filter(|&&nk| chebyshev(nk, bk) == best_cheb) {
                    king_choices_checked += 1;
                    let mut bm = Vec::new();
                    black_moves(nk, wq, bk, &mut bm);
                    for &(bk2, _cap) in &bm {
                        // Self-test discipline: a mate-in-one waiting here
                        // is not a gap -- rule 1 resolves the position
                        // before rule 2 (the cage move) is ever consulted,
                        // regardless of whether a "cage" exists. Checked
                        // directly with mate_in_one_q, the same function
                        // rule 1 itself uses -- not re-derived.
                        if mate_in_one_q(nk, wq, bk2).is_some() {
                            continue;
                        }
                        let mut wm2 = Vec::new();
                        white_moves(nk, wq, bk2, &mut wm2);
                        let queen_cage_now = wm2.iter().any(|&(nk2, nq2)| {
                            nk2 == nk
                                && cage_size_q(nk, nq2, bk2).is_some()
                        });
                        if !queen_cage_now {
                            all_ok = false;
                            if counter_shown < 10 {
                                println!(
                                    "root {} -> Chebyshev king move to {} -> black replies {} -> \
                                     still no mate-in-one and no queen cage move",
                                    fen(wk, wq, bk, true),
                                    name(nk),
                                    fen(nk, wq, bk2, true)
                                );
                                counter_shown += 1;
                            }
                        }
                    }
                }
            }
            println!(
                "{roots} roots checked, {king_choices_checked} (root, tied Chebyshev king choice) pairs, \
                 every one exhaustive over Black's replies: {}",
                if all_ok { "ALWAYS a queen cage move next".to_string() } else { format!("{counter_shown}+ counter-examples shown above") }
            );
        }
        "no_cage_first_move_scan" => {
            // Daniel, 2026-09-11: for every legal position where NO cage
            // exists yet, is there always at least one queen move that
            // creates one (with or without knight-distance)? Scans every
            // legal position directly; for each with cur_cage == None,
            // checks every legal, safe, non-stalemating queen move for
            // cage_size_q(wk, nq, bk).is_some(). Reports the first few
            // counter-examples (a legal, cageless position where NO queen
            // move creates a cage) if any exist, and the totals either way.
            let mut no_cage_total = 0usize;
            let mut has_queen_cage_move = 0usize;
            let mut counter_examples = 0usize;
            for i in 0..NPOS {
                let (wk, wq, bk) = unidx(i);
                if !legal_wtm(wk, wq, bk) {
                    continue;
                }
                if cage_size_q(wk, wq, bk).is_some() {
                    continue; // already has a cage; not this question
                }
                no_cage_total += 1;
                let mut wm = Vec::new();
                white_moves(wk, wq, bk, &mut wm);
                let can_create = wm.iter().any(|&(nk, nq)| {
                    nk == wk // a queen move, not a king move
                        && cage_size_q(wk, nq, bk).is_some()
                });
                if can_create {
                    has_queen_cage_move += 1;
                } else {
                    counter_examples += 1;
                    if counter_examples <= 10 {
                        println!("counter-example: {}", fen(wk, wq, bk, true));
                    }
                }
            }
            println!(
                "{no_cage_total} legal positions have no cage yet; {has_queen_cage_move} of those \
                 have at least one queen move that creates one; {counter_examples} do NOT (a king \
                 move is needed first)"
            );
        }
        "queen_only_l_shrink_multi_census" => {
            // Daniel, 2026-09-12: measure queen_only_l_distance_shrink_or_any
            // (establishing knight-distance: any knight-distance move, no
            // size preference, checks allowed; once already at
            // knight-distance: must be knight-distance AND strictly shrink)
            // as a genuinely multi-valued policy -- every qualifying move
            // must itself succeed. Also reports how many succeed within 50
            // WHITE MOVES specifically (Daniel's stated bound), not just
            // "eventually".
            let val = solve_queen_only_confine_l_shrink_multi();
            let (mut tot, mut success, mut success_within_50, mut fail, mut unresolved) =
                (0usize, 0usize, 0usize, 0usize, 0usize);
            let (mut sum, mut worst, mut worst_i) = (0i64, -1i32, 0usize);
            for i in 0..NPOS {
                let (wk, wq, bk) = unidx(i);
                if !legal_wtm(wk, wq, bk) {
                    continue;
                }
                tot += 1;
                match val[i] {
                    v if v >= 0 => {
                        success += 1;
                        sum += v as i64;
                        if v as i32 > worst {
                            worst = v as i32;
                            worst_i = i;
                        }
                        let white_moves_n = (v + 1) / 2;
                        if white_moves_n <= 50 {
                            success_within_50 += 1;
                        }
                    }
                    -2 => fail += 1,
                    _ => unresolved += 1,
                }
            }
            let (wk, wq, bk) = unidx(worst_i);
            println!(
                "{success}/{tot} ({:.4}%) reach corner+edge-square confinement (or mate); of those, \
                 {success_within_50} ({:.4}% of all legal positions) do so within 50 white moves",
                100.0 * success as f64 / tot as f64,
                100.0 * success_within_50 as f64 / tot as f64
            );
            println!(
                "  mean {:.3} plies = {:.3} queen moves (of the ones that succeed); worst {worst} plies = {} \
                 queen moves ({})",
                sum as f64 / success as f64,
                sum as f64 / success as f64 / 2.0,
                (worst + 1) / 2,
                fen(wk, wq, bk, true),
            );
            println!(
                "  {fail} ({:.4}%) provably CANNOT via this method (a king move is required at some point)",
                100.0 * fail as f64 / tot as f64
            );
            println!(
                "  {unresolved} unresolved -- a real cycle (verify with a trace before trusting this number, \
                 per the project's own self-test discipline)"
            );
        }
        "queen_only_kd_confine_census" => {
            // Daniel, 2026-09-12, then relaxed same day: what percentage of
            // all 144,508 legal positions follow "the method all people
            // advertise" -- queen-alone confinement down to a corner and
            // its adjacent edge square, the king never moving until then?
            // Two readings, both computed for direct comparison: STRICT
            // (every queen move, including the very first cage-forming
            // one, must be knight-distance) and RELAXED (the first,
            // cage-CREATING move is exempt -- "establish the smallest cage
            // possible", same exemption rule 2 itself always had --
            // every move after that must still be knight-distance).
            for (label, require_kd_even_first) in [("STRICT (first move also knight-distance)", true), ("RELAXED (first cage-forming move exempt)", false)] {
                let val = solve_queen_only_confine(require_kd_even_first);
                let (mut tot, mut success, mut fail, mut unresolved) = (0usize, 0usize, 0usize, 0usize);
                let (mut sum, mut worst, mut worst_i) = (0i64, -1i32, 0usize);
                for i in 0..NPOS {
                    let (wk, wq, bk) = unidx(i);
                    if !legal_wtm(wk, wq, bk) {
                        continue;
                    }
                    tot += 1;
                    match val[i] {
                        v if v >= 0 => {
                            success += 1;
                            sum += v as i64;
                            if v as i32 > worst {
                                worst = v as i32;
                                worst_i = i;
                            }
                        }
                        -2 => fail += 1,
                        _ => unresolved += 1,
                    }
                }
                let (wk, wq, bk) = unidx(worst_i);
                println!("== {label} ==");
                println!(
                    "{success}/{tot} ({:.4}%) reach corner+edge-square confinement (or mate)",
                    100.0 * success as f64 / tot as f64
                );
                println!(
                    "  mean {:.3} plies = {:.3} queen moves (of the ones that succeed); worst {worst} plies \
                     = {} queen moves ({})",
                    sum as f64 / success as f64,
                    sum as f64 / success as f64 / 2.0,
                    (worst + 1) / 2,
                    fen(wk, wq, bk, true),
                );
                println!(
                    "  {fail} ({:.4}%) provably CANNOT via this method (a king move is required at some point)",
                    100.0 * fail as f64 / tot as f64
                );
                println!(
                    "  {unresolved} unresolved (should be 0 -- a real cycle would be a bug in this scan itself)"
                );
            }
            // Daniel, 2026-09-12: drop the cage-size comparison entirely --
            // any knight-distance move is fine if one exists, else any
            // cage-forming move is fine, no ranking. Multi-valued: EVERY
            // qualifying move at every step must itself succeed.
            let val = solve_queen_only_confine_multi();
            let (mut tot, mut success, mut fail, mut unresolved) = (0usize, 0usize, 0usize, 0usize);
            let (mut sum, mut worst, mut worst_i) = (0i64, -1i32, 0usize);
            for i in 0..NPOS {
                let (wk, wq, bk) = unidx(i);
                if !legal_wtm(wk, wq, bk) {
                    continue;
                }
                tot += 1;
                match val[i] {
                    v if v >= 0 => {
                        success += 1;
                        sum += v as i64;
                        if v as i32 > worst {
                            worst = v as i32;
                            worst_i = i;
                        }
                    }
                    -2 => fail += 1,
                    _ => unresolved += 1,
                }
            }
            let (wk, wq, bk) = unidx(worst_i);
            println!("== NO SIZE COMPARISON AT ALL (multi-valued: every qualifying move must itself succeed) ==");
            println!(
                "{success}/{tot} ({:.4}%) reach corner+edge-square confinement (or mate)",
                100.0 * success as f64 / tot as f64
            );
            println!(
                "  mean {:.3} plies = {:.3} queen moves (of the ones that succeed); worst {worst} plies = {} \
                 queen moves ({})",
                sum as f64 / success as f64,
                sum as f64 / success as f64 / 2.0,
                (worst + 1) / 2,
                fen(wk, wq, bk, true),
            );
            println!(
                "  {fail} ({:.4}%) provably CANNOT via this method (a king move is required at some point)",
                100.0 * fail as f64 / tot as f64
            );
            println!("  {unresolved} unresolved (should be 0 -- a real cycle would be a bug in this scan itself)");
        }
        "queen_only_any_cage_worst_trace" => {
            // Self-test: follow the ACTUAL solved wtm/btm arrays from
            // solve_queen_only_confine_multi, at each step picking whichever
            // candidate move (or, for Black, whichever reply) the solver
            // itself found unresolved/failing -- reconstructs the precise
            // branch responsible for the root being flagged -2/-1, rather
            // than guessing with a heuristic (which found nothing on the
            // first attempt: "largest cage" + "Black's first legal move"
            // reached the target fine, meaning the real problem branch is
            // a specific choice this trace needs to expose directly).
            eprintln!("solving (~4s)...");
            let wtm = solve_queen_only_confine_multi();
            let f = args.get(2).expect("need a FEN argument");
            let (wk, mut wq, mut bk) = parse_fen(f).expect("bad FEN");
            let mut seen: Vec<(u8, u8, u8)> = Vec::new();
            for step in 0..60 {
                if corner_pair_target_reached(wk, wq, bk) {
                    println!("[{step}] {} -> REACHED the target", fen(wk, wq, bk, true));
                    break;
                }
                let moves = queen_only_any_cage_moves(wk, wq, bk);
                if moves.is_empty() {
                    println!("[{step}] {} -> STUCK, no candidate", fen(wk, wq, bk, true));
                    break;
                }
                // Prefer a candidate the solver itself never resolved (-1);
                // failing that, one it resolved as a determined failure
                // (-2); only if EVERY candidate actually succeeds (which
                // would mean this root should not have been unresolved at
                // all) fall back to the first one, for a clean error signal.
                let nq = moves
                    .iter()
                    .copied()
                    .max_by_key(|&sq| {
                        let mut bm = Vec::new();
                        black_moves(wk, sq, bk, &mut bm);
                        if bm.is_empty() {
                            2 // treat mate/stalemate as "resolved", least interesting to follow
                        } else {
                            // worst-case over Black's replies from here, using the SAME
                            // determinism the solver itself uses (any -1 or -2 beats a
                            // resolved value, for the purposes of finding the culprit)
                            let mut interesting = 0i32; // 0 = found -1, 1 = found -2, 2 = all resolved
                            let mut any_unresolved = false;
                            let mut any_fail = false;
                            for &(d, cap) in &bm {
                                if cap {
                                    any_fail = true;
                                    continue;
                                }
                                match wtm[idx(wk, sq, d)] {
                                    -1 => any_unresolved = true,
                                    -2 => any_fail = true,
                                    _ => {}
                                }
                            }
                            if any_unresolved {
                                interesting = 0;
                            } else if any_fail {
                                interesting = 1;
                            } else {
                                interesting = 2;
                            }
                            -interesting // negate: min_by_key-style "most interesting first" via max_by_key on the negative
                        }
                    })
                    .unwrap();
                println!(
                    "[{step}] {} -> Q{} (candidates were {:?})",
                    fen(wk, wq, bk, true),
                    name(nq),
                    moves.iter().map(|&sq| name(sq)).collect::<Vec<_>>()
                );
                let mut bm = Vec::new();
                black_moves(wk, nq, bk, &mut bm);
                if bm.is_empty() {
                    println!("  -> mate/stalemate");
                    break;
                }
                // Black's worst reply, by the SAME criterion: prefer one
                // the solver left unresolved, else a determined failure,
                // else the numerically worst (largest wtm value).
                let mut new_bk = bm[0].0;
                let mut best_rank = -1i32; // 2=unresolved, 1=fail, 0=resolved(compare by value)
                let mut best_val = i32::MIN;
                for &(d, cap) in &bm {
                    if cap {
                        new_bk = d;
                        break;
                    }
                    let v = wtm[idx(wk, nq, d)];
                    let rank = if v == -1 {
                        2
                    } else if v == -2 {
                        1
                    } else {
                        0
                    };
                    let val = if rank == 0 { v as i32 } else { i32::MIN };
                    if rank > best_rank || (rank == best_rank && val > best_val) {
                        best_rank = rank;
                        best_val = val;
                        new_bk = d;
                    }
                }
                let key = (wk, nq, new_bk);
                if seen.contains(&key) {
                    println!("  REPEATS -> confirmed real cycle");
                    break;
                }
                seen.push(key);
                wq = nq;
                bk = new_bk;
            }
        }
        "queen_only_l_shrink_unresolved_sample" => {
            let val = solve_queen_only_confine_l_shrink_multi();
            let mut shown = 0;
            for i in 0..NPOS {
                let (wk, wq, bk) = unidx(i);
                if !legal_wtm(wk, wq, bk) || val[i] != -1 {
                    continue;
                }
                println!("{}", fen(wk, wq, bk, true));
                shown += 1;
                if shown >= 5 {
                    break;
                }
            }
        }
        "queen_only_l_shrink_dfs_cycle_find" => {
            // Self-test: rather than a single greedy heuristic trace
            // (which can miss the specific failing branch when several
            // tied candidates exist), exhaustively DFS every combination
            // of White's allowed queen moves and Black's legal replies
            // from this root, bounded to `max_depth` plies, reporting the
            // first genuine repeated position found along ANY path.
            let f = args.get(2).expect("need a FEN argument");
            let max_depth: usize = args.get(3).map(|s| s.parse().unwrap()).unwrap_or(30);
            let (wk, wq0, bk0) = parse_fen(f).expect("bad FEN");
            fn dfs(
                wk: u8,
                wq: u8,
                bk: u8,
                depth: usize,
                max_depth: usize,
                path: &mut Vec<(u8, u8, u8)>,
                trail: &mut Vec<String>,
            ) -> Option<Vec<String>> {
                if corner_pair_target_reached(wk, wq, bk) {
                    return None; // this path succeeds -- not the culprit
                }
                if depth >= max_depth {
                    return None; // gave up at the depth bound, not a proven cycle
                }
                let key = (wq, bk); // wk is fixed throughout this sub-method
                if path.contains(&(wk, wq, bk)) {
                    return Some(trail.clone()); // genuine repeat found
                }
                let moves = queen_only_l_distance_shrink_or_any(wk, wq, bk);
                if moves.is_empty() {
                    return None; // stuck, not a cycle
                }
                path.push((wk, wq, bk));
                for &nq in &moves {
                    let mut bm = Vec::new();
                    black_moves(wk, nq, bk, &mut bm);
                    if bm.is_empty() {
                        continue; // this queen choice mates/stalemates -- not the culprit
                    }
                    for &(d, _cap) in &bm {
                        trail.push(format!("Q{}", name(nq)));
                        trail.push(format!("K{}", name(d)));
                        if let Some(cyc) = dfs(wk, nq, d, depth + 1, max_depth, path, trail) {
                            return Some(cyc);
                        }
                        trail.pop();
                        trail.pop();
                    }
                }
                path.pop();
                let _ = key;
                None
            }
            let mut path = Vec::new();
            let mut trail = Vec::new();
            match dfs(wk, wq0, bk0, 0, max_depth, &mut path, &mut trail) {
                Some(cyc) => println!("CYCLE FOUND: {}", cyc.join(" ")),
                None => println!("no cycle found within depth {max_depth} (either it always succeeds, or the cycle is longer/needs a different branch)"),
            }
        }
        "queen_only_l_shrink_worst_trace" => {
            // Self-test for queen_only_l_shrink_multi_census's 7,008
            // unresolved: follow the ACTUAL solved wtm array (same
            // technique as queen_only_any_cage_worst_trace), picking at
            // each step whichever candidate the solver itself never
            // resolved, to reconstruct a concrete, verifiable cycle rather
            // than trusting the aggregate number.
            eprintln!("solving (~4s)...");
            let wtm = solve_queen_only_confine_l_shrink_multi();
            let f = args.get(2).expect("need a FEN argument");
            let (wk, mut wq, mut bk) = parse_fen(f).expect("bad FEN");
            let mut seen: Vec<(u8, u8, u8)> = Vec::new();
            for step in 0..60 {
                if corner_pair_target_reached(wk, wq, bk) {
                    println!("[{step}] {} -> REACHED the target", fen(wk, wq, bk, true));
                    break;
                }
                let moves = queen_only_l_distance_shrink_or_any(wk, wq, bk);
                if moves.is_empty() {
                    println!("[{step}] {} -> STUCK, no candidate", fen(wk, wq, bk, true));
                    break;
                }
                let nq = moves
                    .iter()
                    .copied()
                    .max_by_key(|&sq| {
                        let mut bm = Vec::new();
                        black_moves(wk, sq, bk, &mut bm);
                        if bm.is_empty() {
                            return 2;
                        }
                        let mut any_unresolved = false;
                        let mut any_fail = false;
                        for &(d, cap) in &bm {
                            if cap {
                                any_fail = true;
                                continue;
                            }
                            match wtm[idx(wk, sq, d)] {
                                -1 => any_unresolved = true,
                                -2 => any_fail = true,
                                _ => {}
                            }
                        }
                        if any_unresolved {
                            0
                        } else if any_fail {
                            1
                        } else {
                            2
                        }
                    })
                    .unwrap();
                println!(
                    "[{step}] {} -> Q{} (candidates were {:?})",
                    fen(wk, wq, bk, true),
                    name(nq),
                    moves.iter().map(|&sq| name(sq)).collect::<Vec<_>>()
                );
                let mut bm = Vec::new();
                black_moves(wk, nq, bk, &mut bm);
                if bm.is_empty() {
                    println!("  -> mate/stalemate");
                    break;
                }
                let mut new_bk = bm[0].0;
                let mut best_rank = -1i32;
                let mut best_val = i32::MIN;
                for &(d, cap) in &bm {
                    if cap {
                        new_bk = d;
                        break;
                    }
                    let v = wtm[idx(wk, nq, d)];
                    let rank = if v == -1 {
                        2
                    } else if v == -2 {
                        1
                    } else {
                        0
                    };
                    let val = if rank == 0 { v as i32 } else { i32::MIN };
                    if rank > best_rank || (rank == best_rank && val > best_val) {
                        best_rank = rank;
                        best_val = val;
                        new_bk = d;
                    }
                }
                let key = (wk, nq, new_bk);
                if seen.contains(&key) {
                    println!("  REPEATS -> confirmed real cycle");
                    break;
                }
                seen.push(key);
                wq = nq;
                bk = new_bk;
            }
        }
        "queen_only_any_cage_unresolved_sample" => {
            // Self-test: solve_queen_only_confine_multi reported 131,648
            // unresolved -- verify this is a genuine cycle, not a bug, by
            // printing a few unresolved roots and their candidate move sets.
            let val = solve_queen_only_confine_multi();
            let mut shown = 0;
            for i in 0..NPOS {
                let (wk, wq, bk) = unidx(i);
                if !legal_wtm(wk, wq, bk) || val[i] != -1 {
                    continue;
                }
                let moves = queen_only_any_cage_moves(wk, wq, bk);
                println!(
                    "{} -> candidates: {:?}",
                    fen(wk, wq, bk, true),
                    moves.iter().map(|&sq| name(sq)).collect::<Vec<_>>()
                );
                shown += 1;
                if shown >= 8 {
                    break;
                }
            }
        }
        "edge_orthogonal_reflection_check" => {
            // Daniel, 2026-09-12: a simpler, concrete version of "move
            // inward from the edge" -- move ORTHOGONALLY away from the
            // edge: reflect the queen's square straight across the black
            // king's file (if the queen sits on a FILE edge, a/h) or rank
            // (if on a RANK edge, 1/8), keeping the other coordinate fixed.
            // For [FEN "8/8/8/8/6k1/8/7Q/K7 w - - 0 1"] (queen h3, black
            // king g5): dx=1 either side of g-file, so reflecting h3
            // across the g-file (same rank 3) lands on f3 -- and f3 is
            // still knight-distance from g5, same as h3 was. Geometrically
            // this reflection ALWAYS preserves the knight-distance
            // relationship (same |dx|,|dy|, one sign flipped) -- but
            // Daniel's own worry is real: the reflected square might be
            // occupied by our OWN KING, making the move illegal, and (Daniel's
            // words) "we also don't have a cage yet" in that specific
            // case, changing what's actually being asked for. Scans the
            // same 2,304-position scope as edge_inward_already_l_check and
            // checks: is the orthogonal-reflection square (a) on the
            // board, (b) knight-distance from the black king (should
            // always be true, confirmed rather than assumed), (c) not our
            // own king's square, (d) a legal, safe, non-stalemating queen
            // move, and (e) does it actually shrink the cage?
            let mut in_scope = 0usize;
            let mut king_blocks = 0usize;
            let mut off_board = 0usize;
            let mut not_kd = 0usize; // should never happen -- self-test
            let mut illegal_or_unsafe = 0usize;
            let mut does_not_shrink = 0usize;
            let mut works = 0usize;
            let mut shown = 0usize;
            for i in 0..NPOS {
                let (wk, wq, bk) = unidx(i);
                if !legal_wtm(wk, wq, bk) || !on_edge(wq) {
                    continue;
                }
                let Some(cur_cage) = cage_size_q(wk, wq, bk) else {
                    continue;
                };
                if !is_knight_dist(wq, bk) {
                    continue;
                }
                // reflect wq across whichever of the black king's
                // coordinates matches the edge axis
                let (qx, qy) = (fx(wq), fy(wq));
                let (bx, by) = (fx(bk), fy(bk));
                let (rx, ry) = if qx == 0 || qx == 7 {
                    (2 * bx - qx, qy) // file edge: reflect the file, keep the rank
                } else {
                    (qx, 2 * by - qy) // rank edge: reflect the rank, keep the file
                };
                in_scope += 1;
                if !on(rx, ry) {
                    off_board += 1;
                    if shown < 10 {
                        println!("{} -> reflection is OFF BOARD ({rx},{ry})", fen(wk, wq, bk, true));
                        shown += 1;
                    }
                    continue;
                }
                let refl = mk(rx, ry);
                if !is_knight_dist(refl, bk) {
                    not_kd += 1; // would contradict the geometric argument -- flag loudly if it ever fires
                    if shown < 10 {
                        println!("{} -> reflection {} is NOT knight-distance (unexpected!)", fen(wk, wq, bk, true), name(refl));
                        shown += 1;
                    }
                    continue;
                }
                if refl == wk {
                    king_blocks += 1;
                    if shown < 10 {
                        println!(
                            "{} -> reflection {} is OUR OWN KING'S SQUARE -- move illegal",
                            fen(wk, wq, bk, true),
                            name(refl)
                        );
                        shown += 1;
                    }
                    continue;
                }
                let mut wm = Vec::new();
                white_moves(wk, wq, bk, &mut wm);
                if !wm.contains(&(wk, refl)) {
                    illegal_or_unsafe += 1;
                    if shown < 10 {
                        println!(
                            "{} -> reflection {} is illegal/unsafe/stalemating",
                            fen(wk, wq, bk, true),
                            name(refl)
                        );
                        shown += 1;
                    }
                    continue;
                }
                let Some(new_cage) = cage_size_q(wk, refl, bk) else {
                    illegal_or_unsafe += 1;
                    continue;
                };
                if new_cage < cur_cage {
                    works += 1;
                } else {
                    does_not_shrink += 1;
                    if shown < 10 {
                        println!(
                            "{} -> reflection {} cage={new_cage} vs current={cur_cage} -- does NOT shrink",
                            fen(wk, wq, bk, true),
                            name(refl)
                        );
                        shown += 1;
                    }
                }
            }
            println!(
                "{in_scope} in scope (cage exists, queen already knight-distance, on the edge): \
                 {works} the orthogonal reflection works cleanly (legal, safe, knight-distance, shrinks); \
                 {king_blocks} blocked by our OWN KING sitting on the reflection square; \
                 {off_board} reflection off the board; {not_kd} reflection not knight-distance (should be 0); \
                 {illegal_or_unsafe} illegal/unsafe/stalemating for another reason; \
                 {does_not_shrink} legal but does not shrink the cage"
            );
        }
        "edge_inward_already_l_check" => {
            // Daniel, 2026-09-12, narrowing the scope: "moving inward
            // across the black king rank or file only applies... we
            // ALREADY have a cage, and our queen is at knight distance
            // from the black king [before the move]. And White is to
            // move. Only for that situation we move the queen inward."
            // Scans exactly that: cur_cage.is_some() AND
            // is_knight_dist(wq, bk) BOTH true already, AND the queen is
            // on the edge. For every such position with at least one
            // knight-distance CROSSING candidate, checks whether it always
            // shrinks the cage relative to the CURRENT cage size (not
            // merely relative to a same-side alternative, since the
            // already-in-L-position scan found there is never more than
            // one same-side knight-distance candidate to begin with).
            let mut positions_checked = 0usize;
            let mut always_shrinks = 0usize;
            let mut not_always_shrinks = 0usize;
            let mut multiple_crossing = 0usize;
            let mut multi_tied_sizes = 0usize;
            let mut multi_different_sizes = 0usize;
            let mut shown = 0usize;
            let mut shown_tied = 0usize;
            let mut shown_diff = 0usize;
            for i in 0..NPOS {
                let (wk, wq, bk) = unidx(i);
                if !legal_wtm(wk, wq, bk) || !on_edge(wq) {
                    continue;
                }
                let Some(cur_cage) = cage_size_q(wk, wq, bk) else {
                    continue; // no cage yet -- out of scope
                };
                if !is_knight_dist(wq, bk) {
                    continue; // not already at knight-distance -- out of scope
                }
                let mut wm = Vec::new();
                white_moves(wk, wq, bk, &mut wm);
                let mut crossing_kd: Vec<(i32, u8)> = Vec::new();
                for &(nk, nq) in &wm {
                    if nk != wk || !is_knight_dist(nq, bk) || same_side(wq, nq, bk) {
                        continue;
                    }
                    let Some(cage) = cage_size_q(wk, nq, bk) else {
                        continue;
                    };
                    crossing_kd.push((cage, nq));
                }
                if crossing_kd.is_empty() {
                    continue; // no crossing candidate here at all -- not this scenario
                }
                positions_checked += 1;
                if crossing_kd.len() > 1 {
                    multiple_crossing += 1;
                    let sizes: std::collections::BTreeSet<i32> = crossing_kd.iter().map(|&(c, _)| c).collect();
                    if sizes.len() > 1 {
                        multi_different_sizes += 1;
                        if shown_diff < 5 {
                            let mut sorted = crossing_kd.clone();
                            sorted.sort();
                            println!(
                                "{} | current cage={cur_cage} | crossing candidates (cage,sq): {:?}  <- DIFFER",
                                fen(wk, wq, bk, true),
                                sorted.iter().map(|&(c, sq)| (c, name(sq))).collect::<Vec<_>>()
                            );
                            shown_diff += 1;
                        }
                    } else {
                        multi_tied_sizes += 1;
                        if shown_tied < 5 {
                            println!(
                                "{} | current cage={cur_cage} | crossing candidates (cage,sq): {:?}  <- TIE",
                                fen(wk, wq, bk, true),
                                crossing_kd.iter().map(|&(c, sq)| (c, name(sq))).collect::<Vec<_>>()
                            );
                            shown_tied += 1;
                        }
                    }
                }
                let best_crossing = crossing_kd.iter().map(|&(c, _)| c).min().unwrap();
                if best_crossing < cur_cage {
                    always_shrinks += 1;
                } else {
                    not_always_shrinks += 1;
                    if shown < 10 {
                        println!(
                            "{} -> current cage={cur_cage}, best crossing candidate cage={best_crossing} \
                             -- does NOT shrink",
                            fen(wk, wq, bk, true)
                        );
                        shown += 1;
                    }
                }
            }
            println!(
                "{positions_checked} positions: already have a cage, queen already knight-distance, on the \
                 edge, with a crossing knight-distance candidate available; it shrinks the current cage in \
                 {always_shrinks}; it does NOT in {not_always_shrinks}; {multiple_crossing} have MORE THAN \
                 ONE crossing knight-distance candidate -- of those, {multi_tied_sizes} tie on cage size \
                 ('move inward, any of them' is a complete instruction) and {multi_different_sizes} do NOT \
                 (some further tie-break, e.g. smallest cage, is still needed to pick a single square)"
            );
        }
        "edge_inward_vs_smallest_cage_check" => {
            // Daniel, 2026-09-12: is "the queen on the edge always crosses
            // inward, to the other side of the black king" the SAME thing
            // as "the queen always picks the smallest cage" -- or does the
            // current code only happen to pick the inward move because it
            // usually has the smaller cage, with no rule actually saying
            // "prefer inward" at all? Scans every legal position where the
            // cage already exists, the queen is on the edge, and there is
            // at least one knight-distance candidate that CROSSES (the
            // "inward" move) alongside at least one that does NOT cross
            // (same-side) -- checks whether the crossing one always has
            // the smaller (or equal) cage among the two groups, per
            // Daniel's own justification ("this will make the cage always
            // smaller").
            let mut positions_checked = 0usize;
            let mut inward_always_smallest = 0usize;
            let mut inward_not_smallest = 0usize;
            let mut shown = 0usize;
            for i in 0..NPOS {
                let (wk, wq, bk) = unidx(i);
                if !legal_wtm(wk, wq, bk) || !on_edge(wq) {
                    continue;
                }
                let cur_cage = cage_size_q(wk, wq, bk);
                if cur_cage.is_none() {
                    continue; // no cage yet -- not this scenario
                }
                let mut wm = Vec::new();
                white_moves(wk, wq, bk, &mut wm);
                let mut crossing_kd: Vec<(i32, u8)> = Vec::new();
                let mut same_side_kd: Vec<(i32, u8)> = Vec::new();
                for &(nk, nq) in &wm {
                    if nk != wk {
                        continue;
                    }
                    if !is_knight_dist(nq, bk) {
                        continue;
                    }
                    let Some(cage) = cage_size_q(wk, nq, bk) else {
                        continue;
                    };
                    if same_side(wq, nq, bk) {
                        same_side_kd.push((cage, nq));
                    } else {
                        crossing_kd.push((cage, nq));
                    }
                }
                if crossing_kd.is_empty() || same_side_kd.is_empty() {
                    continue; // need both groups present to compare
                }
                positions_checked += 1;
                let best_crossing = crossing_kd.iter().map(|&(c, _)| c).min().unwrap();
                let best_same_side = same_side_kd.iter().map(|&(c, _)| c).min().unwrap();
                if best_crossing <= best_same_side {
                    inward_always_smallest += 1;
                } else {
                    inward_not_smallest += 1;
                    if shown < 10 {
                        println!(
                            "{} -> crossing(inward) best cage={}, same-side best cage={} -- INWARD IS NOT SMALLEST",
                            fen(wk, wq, bk, true),
                            best_crossing,
                            best_same_side
                        );
                        shown += 1;
                    }
                }
            }
            println!(
                "{positions_checked} positions have both an inward(crossing) and a same-side knight-distance \
                 candidate; inward is the smaller (or tied) cage in {inward_always_smallest}; inward is LARGER \
                 in {inward_not_smallest}"
            );
        }
        "initial_cage_tie_by_ranks_check" => {
            // Daniel, 2026-09-12: "check, don't implement" -- for positions
            // with no cage yet, where multiple queen moves tie for the
            // SMALLEST resulting cage (total squares), would "prefer the
            // fewest ranks" always resolve the tie down to a single
            // candidate? Scans every legal, cageless position; for each
            // with >=2 candidates tied on total cage size, looks at the
            // (files, ranks) breakdown of the tied group and reports
            // whether taking the minimum rank-count among them leaves
            // exactly one square, or still >=2 (a further tie fewest-ranks
            // does NOT resolve).
            let mut positions_with_tie = 0usize;
            let mut resolved_by_ranks = 0usize;
            let mut not_resolved = 0usize;
            let mut shown = 0usize;
            for i in 0..NPOS {
                let (wk, wq, bk) = unidx(i);
                if !legal_wtm(wk, wq, bk) || cage_size_q(wk, wq, bk).is_some() {
                    continue; // only "no cage yet" positions are in scope
                }
                let mut wm = Vec::new();
                white_moves(wk, wq, bk, &mut wm);
                let mut cands: Vec<(i32, u8)> = Vec::new(); // (total cage size, dest)
                for &(nk, nq) in &wm {
                    if nk != wk {
                        continue;
                    }
                    let Some(cage) = cage_size_q(wk, nq, bk) else {
                        continue;
                    };
                    cands.push((cage, nq));
                }
                if cands.is_empty() {
                    continue;
                }
                let best_cage = cands.iter().map(|&(c, _)| c).min().unwrap();
                let tied: Vec<u8> = cands.iter().filter(|&&(c, _)| c == best_cage).map(|&(_, sq)| sq).collect();
                if tied.len() < 2 {
                    continue; // no tie here at all
                }
                positions_with_tie += 1;
                let ranks: Vec<(i32, u8)> = tied
                    .iter()
                    .map(|&sq| (cage_dims_q(wk, sq, bk).unwrap().1, sq)) // (rank-span, dest)
                    .collect();
                let best_ranks = ranks.iter().map(|&(r, _)| r).min().unwrap();
                let by_ranks: Vec<u8> = ranks.iter().filter(|&&(r, _)| r == best_ranks).map(|&(_, sq)| sq).collect();
                if by_ranks.len() == 1 {
                    resolved_by_ranks += 1;
                } else {
                    not_resolved += 1;
                    if shown < 10 {
                        println!(
                            "{} -> tied on cage={}: {:?}; still tied after preferring fewest ranks ({}): {:?}",
                            fen(wk, wq, bk, true),
                            best_cage,
                            tied.iter().map(|&sq| name(sq)).collect::<Vec<_>>(),
                            best_ranks,
                            by_ranks.iter().map(|&sq| name(sq)).collect::<Vec<_>>()
                        );
                        shown += 1;
                    }
                }
            }
            println!(
                "{positions_with_tie} cageless positions have a genuine tie for smallest initial cage; \
                 {resolved_by_ranks} are fully resolved by preferring fewest ranks; {not_resolved} are NOT \
                 (still tied afterward)"
            );
        }
        "queen_move_tie_census" => {
            // Daniel, 2026-09-12: "do we have ties for the queen move?"
            // "for all positions" -- "except multiple checkmates". Scans
            // every one of the 144,508 legal positions: does rule 1 fire
            // (and if so, how many mate-in-one squares -- multiplicity is
            // reported but excluded from the "tie" question, per Daniel's
            // instruction), else does rule 2's OWN candidate set
            // (`progress_cands`, exactly as `daniel_kqk` computes it) have
            // more than one square tied on rule 2's own full key (cage
            // size AND same-side status -- not just cage size, which
            // undercounts: two candidates could share a cage size while
            // differing on same-side, which best_cage_move's own key would
            // still treat as a genuine tie needing the square-index
            // fallback)?
            let mut mate_unique = 0usize;
            let mut mate_multi = 0usize;
            let mut rule2_no_tie = 0usize;
            let mut rule2_tie = 0usize;
            let mut neither = 0usize;
            let mut shown = 0usize;
            for i in 0..NPOS {
                let (wk, wq, bk) = unidx(i);
                if !legal_wtm(wk, wq, bk) {
                    continue;
                }
                let mates = mate_in_one_all(wk, wq, bk);
                if !mates.is_empty() {
                    if mates.len() == 1 {
                        mate_unique += 1;
                    } else {
                        mate_multi += 1;
                    }
                    continue;
                }
                let mut wm = Vec::new();
                white_moves(wk, wq, bk, &mut wm);
                let cur_cage = cage_size_q(wk, wq, bk);
                let raw_cands = queen_cage_candidates(wk, bk, &wm, cur_cage);
                let all_cands: Vec<(bool, i32, u8)> = match cur_cage {
                    None => raw_cands,
                    Some(_) => {
                        raw_cands.into_iter().filter(|&(_, _, sq)| on_edge(wq) || same_side(wq, sq, bk)).collect()
                    }
                };
                let progress_cands: Vec<(bool, i32, u8)> = match cur_cage {
                    None => all_cands.clone(),
                    Some(cs) => all_cands.iter().copied().filter(|&(kd, cage, _)| kd || cage < cs).collect(),
                };
                // Mirror best_cage_move's own grouping: knight-distance group
                // preferred if non-empty, else the whole set.
                let kd_group: Vec<(bool, i32, u8)> =
                    progress_cands.iter().copied().filter(|&(kd, _, _)| kd).collect();
                let group = if !kd_group.is_empty() { &kd_group } else { &progress_cands };
                if group.is_empty() {
                    neither += 1; // rule 2 has nothing either -- king_march (or later) takes over
                    continue;
                }
                let full_key: Vec<(i32, bool, u8)> =
                    group.iter().map(|&(_, cage, sq)| (cage, !same_side(wq, sq, bk), sq)).collect();
                let best = full_key.iter().map(|&(c, s, _)| (c, s)).min().unwrap();
                let tied: Vec<u8> =
                    full_key.iter().filter(|&&(c, s, _)| (c, s) == best).map(|&(_, _, sq)| sq).collect();
                if tied.len() > 1 {
                    rule2_tie += 1;
                    if shown < 10 {
                        println!(
                            "{} -> rule 2 tie: {:?}",
                            fen(wk, wq, bk, true),
                            tied.iter().map(|&sq| name(sq)).collect::<Vec<_>>()
                        );
                        shown += 1;
                    }
                } else {
                    rule2_no_tie += 1;
                }
            }
            println!(
                "mate-in-one, unique: {mate_unique} | mate-in-one, MULTIPLE (excluded from the tie question): \
                 {mate_multi} | rule 2, no tie: {rule2_no_tie} | rule 2, GENUINE TIE: {rule2_tie} | \
                 neither rule fires (king_march or later): {neither}"
            );
        }
        "kd_tie_scan" => {
            // Daniel, 2026-09-10, refined: NOT about establishing the cage
            // (or establishing knight-distance for the first time) -- only
            // positions where the cage AND knight-distance ALREADY both
            // hold before the move (we are already in the "L position"),
            // and there are TWO (or more) knight-distance destinations that
            // BOTH already satisfy same_side (never cross the black king's
            // current rank/file) -- not merely allowed through by the edge
            // exception -- with DIFFERENT cage sizes, so the smaller-cage
            // tie-break is what actually decides between them. Scans every
            // legal position directly against the same predicates the
            // shipped policy uses (same_side, is_knight_dist, cage_size_q),
            // not a re-derivation.
            let mut shown = 0usize;
            let mut already_l = 0usize;
            let mut hist: std::collections::BTreeMap<usize, usize> = std::collections::BTreeMap::new();
            for i in 0..NPOS {
                let (wk, wq, bk) = unidx(i);
                if !legal_wtm(wk, wq, bk) {
                    continue;
                }
                let cur_cage = cage_size_q(wk, wq, bk);
                if cur_cage.is_none() || !is_knight_dist(wq, bk) {
                    continue; // not already in the L position
                }
                already_l += 1;
                let mut wm = Vec::new();
                white_moves(wk, wq, bk, &mut wm);
                let raw = queen_cage_candidates(wk, bk, &wm, cur_cage);
                let mut kd_same_side: Vec<(i32, u8)> = raw
                    .iter()
                    .copied()
                    .filter(|&(kd, _, sq)| kd && same_side(wq, sq, bk))
                    .map(|(_, cage, sq)| (cage, sq))
                    .collect();
                kd_same_side.sort();
                kd_same_side.dedup();
                *hist.entry(kd_same_side.len()).or_insert(0) += 1;
                let distinct_sizes: std::collections::BTreeSet<i32> =
                    kd_same_side.iter().map(|&(c, _)| c).collect();
                if kd_same_side.len() >= 2 && distinct_sizes.len() >= 2 {
                    println!(
                        "{} | candidates(cage,sq): {:?}",
                        fen(wk, wq, bk, true),
                        kd_same_side.iter().map(|&(c, sq)| (c, name(sq))).collect::<Vec<_>>()
                    );
                    shown += 1;
                    if shown >= 10 {
                        break;
                    }
                }
            }
            if shown == 0 {
                println!("no such position found among all {NPOS} candidates");
            }
            eprintln!(
                "{already_l} of {NPOS} legal positions are already in the L position (cage + knight-distance both hold); \
                 histogram of same-side knight-distance candidate counts there: {hist:?}"
            );
        }
        "central_lengths" => {
            // Daniel, 2026-09-10: examples with our king in the middle of the
            // board. "Middle" not specified further -- read here as the
            // central 4x4 (files c-f, ranks 3-6), flagged as my choice, not
            // Daniel's. Lists every legal root with wk in that region, one line
            // per position: "<white moves> <fen>", sorted so min/median/max
            // can be picked directly.
            eprintln!("solving (~4s)...");
            let (val, _illegal) = full_solve_q(daniel_kqk);
            let mut rows: Vec<(i16, u8, u8, u8)> = Vec::new();
            for i in 0..NPOS {
                let (wk, wq, bk) = unidx(i);
                if !legal_wtm(wk, wq, bk) || val[i] < 0 {
                    continue;
                }
                let (x, y) = (fx(wk), fy(wk));
                if x >= 2 && x <= 5 && y >= 2 && y <= 5 {
                    rows.push((val[i], wk, wq, bk));
                }
            }
            rows.sort();
            for (v, wk, wq, bk) in &rows {
                println!("{} {}", (*v + 1) / 2, fen(*wk, *wq, *bk, true));
            }
            eprintln!("{} central-king positions total", rows.len());
        }
        "find_by_length" => {
            let n: i32 = args.get(2).expect("need a white-move count").parse().unwrap();
            let want_plies = 2 * n - 1; // mate delivered on White's move
            eprintln!("solving (~4s)...");
            let (val, _illegal) = full_solve_q(daniel_kqk);
            let mut shown = 0;
            for i in 0..NPOS {
                let (wk, wq, bk) = unidx(i);
                if !legal_wtm(wk, wq, bk) || val[i] != want_plies as i16 {
                    continue;
                }
                println!("{}", fen(wk, wq, bk, true));
                shown += 1;
                if shown >= 5 {
                    break;
                }
            }
            if shown == 0 {
                println!("no root found with white-move length {n}");
            }
        }
        "l_from_plain_cage_check" => {
            // Daniel, 2026-09-12: "check for all the positions where we can
            // establish the cage with the queen, which is however not at the
            // L distance from the black king. Can we always in the next move
            // go to L distance with our queen, maintaining a cage? And that
            // is now with or without crossing the black king's rank or file
            // to be evaluated."
            //
            // Two scopes, both exhaustive over all NPOS placements, both
            // using this file's own cage_size_q / is_knight_dist /
            // queen_cage_candidates -- so the standing constraints (queen
            // never capturable, never stalemate, a cage move never gives a
            // non-mating check unless no cage exists yet) all apply exactly
            // as the shipped method applies them.
            //
            // STATIC: a cage exists right now and the queen is NOT at
            //   knight-distance. Is a knight-distance cage move available
            //   immediately?
            // ONE FULL MOVE: no cage exists AND no knight-distance cage move
            //   exists either, so rule 2 falls back to a plain cage move.
            //   Play each such plain cage move, let the black king make
            //   EVERY legal reply, and ask whether a knight-distance cage
            //   move is available then. A pair only counts as resolved if
            //   every reply can be answered, not merely one.
            //
            // "Without crossing" is reported twice: the strict same_side
            // reading, and the SHIPPED rule (same_side OR the queen already
            // standing on the edge of the board, the 2026-09-10 exception).
            let mut st_total = 0usize;
            let (mut st_any, mut st_ss, mut st_ship) = (0usize, 0usize, 0usize);
            let (mut st_any_ng, mut st_ship_ng) = (0usize, 0usize);
            let mut st_shown = 0usize;
            for i in 0..NPOS {
                let (wk, wq, bk) = unidx(i);
                if !legal_wtm(wk, wq, bk) {
                    continue;
                }
                let Some(cur) = cage_size_q(wk, wq, bk) else {
                    continue; // no cage now -- that is the other scope
                };
                if is_knight_dist(wq, bk) {
                    continue; // already at knight-distance -- out of scope
                }
                if mate_in_one_q(wk, wq, bk).is_some() {
                    continue; // rule 1 takes precedence unconditionally
                }
                st_total += 1;
                let mut wm = Vec::new();
                white_moves(wk, wq, bk, &mut wm);
                let cands = queen_cage_candidates(wk, bk, &wm, Some(cur));
                let kd: Vec<(i32, u8)> = cands
                    .iter()
                    .filter(|&&(k, _, _)| k)
                    .map(|&(_, c, s)| (c, s))
                    .collect();
                if !kd.is_empty() {
                    st_any += 1;
                }
                if kd.iter().any(|&(_, s)| same_side(wq, s, bk)) {
                    st_ss += 1;
                }
                if kd.iter().any(|&(_, s)| same_side(wq, s, bk) || on_edge(wq)) {
                    st_ship += 1;
                }
                if kd.iter().any(|&(c, _)| c <= cur) {
                    st_any_ng += 1;
                }
                if kd
                    .iter()
                    .any(|&(c, s)| c <= cur && (same_side(wq, s, bk) || on_edge(wq)))
                {
                    st_ship_ng += 1;
                } else if st_shown < 6 {
                    println!(
                        "STATIC no shipped-legal non-growing L move | {} | cage={cur}",
                        fen(wk, wq, bk, true)
                    );
                    st_shown += 1;
                }
            }
            println!();
            println!("== STATIC: cage exists, queen not at knight-distance, no mate in one ==");
            println!("positions in scope:                                  {st_total}");
            println!(
                "  a knight-distance cage move exists:                {st_any} ({:.4}%)",
                100.0 * st_any as f64 / st_total as f64
            );
            println!(
                "  ... same-side only (strict, no crossing):          {st_ss} ({:.4}%)",
                100.0 * st_ss as f64 / st_total as f64
            );
            println!(
                "  ... shipped rule (same-side OR queen on edge):     {st_ship} ({:.4}%)",
                100.0 * st_ship as f64 / st_total as f64
            );
            println!(
                "  ... and the cage does not grow:                    {st_any_ng} ({:.4}%)",
                100.0 * st_any_ng as f64 / st_total as f64
            );
            println!(
                "  ... shipped-legal AND cage does not grow:          {st_ship_ng} ({:.4}%)",
                100.0 * st_ship_ng as f64 / st_total as f64
            );

            let mut fb_pos = 0usize;
            let mut pairs = 0usize;
            let (mut ok_any, mut ok_ss, mut ok_ship) = (0usize, 0usize, 0usize);
            let (mut shipped_total, mut shipped_ok, mut shipped_ok_ship) =
                (0usize, 0usize, 0usize);
            let mut fb_shown = 0usize;
            for i in 0..NPOS {
                let (wk, wq, bk) = unidx(i);
                if !legal_wtm(wk, wq, bk) {
                    continue;
                }
                if cage_size_q(wk, wq, bk).is_some() {
                    continue; // a cage already exists -- not the rule-2 fallback
                }
                if mate_in_one_q(wk, wq, bk).is_some() {
                    continue;
                }
                let mut wm = Vec::new();
                white_moves(wk, wq, bk, &mut wm);
                let cands = queen_cage_candidates(wk, bk, &wm, None);
                if cands.is_empty() || cands.iter().any(|&(k, _, _)| k) {
                    continue; // no cage at all, or an L-cage IS available
                }
                fb_pos += 1;
                // The pair loop below asks the question for EVERY plain cage
                // move. The shipped policy does not play every one of them --
                // it plays best_cage_move's pick (smallest cage, lower square
                // index on a tie) -- so that one choice is tracked separately:
                // it is the number that describes the method as it actually
                // plays, rather than the worst a human could do.
                let shipped_pick = best_cage_move(wk, wq, bk, &cands).map(|(_, nq)| nq);
                for &(_, _, nq) in &cands {
                    pairs += 1;
                    let mut bm = Vec::new();
                    black_moves(wk, nq, bk, &mut bm);
                    let (mut all_any, mut all_ss, mut all_ship) = (true, true, true);
                    for &(nbk, _) in &bm {
                        if mate_in_one_q(wk, nq, nbk).is_some() {
                            continue; // rule 1 ends it there
                        }
                        let cur2 = cage_size_q(wk, nq, nbk);
                        let mut wm2 = Vec::new();
                        white_moves(wk, nq, nbk, &mut wm2);
                        let c2 = queen_cage_candidates(wk, nbk, &wm2, cur2);
                        let kd2: Vec<u8> = c2
                            .iter()
                            .filter(|&&(k, _, _)| k)
                            .map(|&(_, _, s)| s)
                            .collect();
                        if kd2.is_empty() {
                            all_any = false;
                        }
                        if !kd2.iter().any(|&s| same_side(nq, s, nbk)) {
                            all_ss = false;
                        }
                        if !kd2
                            .iter()
                            .any(|&s| same_side(nq, s, nbk) || on_edge(nq))
                        {
                            all_ship = false;
                        }
                    }
                    if all_any {
                        ok_any += 1;
                    } else if fb_shown < 6 {
                        println!(
                            "FALLBACK unanswerable | {} | plain cage move Q->{} \
                             (shipped policy plays Q->{})",
                            fen(wk, wq, bk, true),
                            name(nq),
                            shipped_pick.map(name).unwrap_or_else(|| "-".into())
                        );
                        fb_shown += 1;
                    }
                    if all_ss {
                        ok_ss += 1;
                    }
                    if all_ship {
                        ok_ship += 1;
                    }
                    if shipped_pick == Some(nq) {
                        shipped_total += 1;
                        if all_any {
                            shipped_ok += 1;
                        }
                        if all_ship {
                            shipped_ok_ship += 1;
                        }
                    }
                }
            }
            println!();
            println!("== ONE FULL MOVE: rule-2 fallback (no cage, no L-cage move available) ==");
            println!("fallback positions:                                  {fb_pos}");
            println!("(position, plain cage move) pairs:                   {pairs}");
            if pairs > 0 {
                println!(
                    "  every black reply answerable by an L-cage:         {ok_any} ({:.4}%)",
                    100.0 * ok_any as f64 / pairs as f64
                );
                println!(
                    "  ... same-side only (strict, no crossing):          {ok_ss} ({:.4}%)",
                    100.0 * ok_ss as f64 / pairs as f64
                );
                println!(
                    "  ... shipped rule (same-side OR queen on edge):     {ok_ship} ({:.4}%)",
                    100.0 * ok_ship as f64 / pairs as f64
                );
            }
            if shipped_total > 0 {
                println!(
                    "the ONE plain cage move the shipped policy actually plays: {shipped_total}"
                );
                println!(
                    "  every black reply answerable by an L-cage:         {shipped_ok} ({:.4}%)",
                    100.0 * shipped_ok as f64 / shipped_total as f64
                );
                println!(
                    "  ... shipped rule (same-side OR queen on edge):     {shipped_ok_ship} ({:.4}%)",
                    100.0 * shipped_ok_ship as f64 / shipped_total as f64
                );
            }
        }
        "stalemate_check" => {
            // Daniel, 2026-09-12: "kick out the never stalemate - my technique
            // by design should never stalemate."
            //
            // Switches the stalemate exclusion OFF and asks the question it was
            // hiding: with nothing filtering them out, do Daniel's rules ever
            // actually play a move that stalemates the black king?
            //
            // Every legal White-to-move position is a legal STARTING position,
            // so reachability is not a separate question: if the rules play a
            // stalemating move anywhere, a game can begin there and the method
            // stalemates. One ply is therefore the whole test.
            let mut scanned = 0usize;
            let mut stalemating = 0usize;
            let mut by_king = 0usize;
            let mut already_stuck = 0usize;
            let mut no_move = 0usize;
            let mut shown = 0usize;
            let mut shown_nomove = 0usize;
            for i in 0..NPOS {
                let (wk, wq, bk) = unidx(i);
                if !legal_wtm(wk, wq, bk) {
                    continue;
                }
                scanned += 1;
                match daniel_kqk(wk, wq, bk) {
                    Some((nk, nq)) => {
                        if is_stalemate_after(nk, nq, bk) {
                            stalemating += 1;
                            if nk != wk {
                                by_king += 1;
                            }
                            // Was the black king already without a legal reply
                            // BEFORE White moved? Then White's task is to GIVE
                            // it a square, and no king move can do that.
                            let mut pre = Vec::new();
                            black_moves(wk, wq, bk, &mut pre);
                            if pre.is_empty() {
                                already_stuck += 1;
                            }
                            if shown < 1000 && std::env::var("SMDUMP").is_ok() {
                                let mv = if nk == wk {
                                    format!("Q{}", name(nq))
                                } else {
                                    format!("K{}", name(nk))
                                };
                                println!("  STALEMATES: {} plays {mv}", fen(wk, wq, bk, true));
                                shown += 1;
                            }
                        }
                    }
                    None => {
                        no_move += 1;
                        if shown_nomove < 6 {
                            println!("  NO RULE:    {}", fen(wk, wq, bk, true));
                            shown_nomove += 1;
                        }
                    }
                }
            }
            println!();
            println!("== stalemate exclusion OFF: do the rules ever stalemate? ==");
            println!("legal White-to-move positions scanned:  {scanned}");
            println!("positions where the rules play a stalemating move: {stalemating}");
            println!("  ...of those, the move played is a KING move:      {by_king}");
            println!("  ...of those, the black king already had no reply\n     before White moved (White must GIVE it a square): {already_stuck}");
            println!("positions where no rule produces a move:           {no_move}");
            // Can the method ever CREATE one of these, or can they only be
            // handed to it as a starting position? One method move from every
            // legal position, then every black reply, marking what is reached.
            let mut reachable = vec![false; NPOS];
            for i in 0..NPOS {
                let (wk, wq, bk) = unidx(i);
                if !legal_wtm(wk, wq, bk) {
                    continue;
                }
                if let Some((nk, nq)) = daniel_kqk(wk, wq, bk) {
                    let mut bm = Vec::new();
                    black_moves(nk, nq, bk, &mut bm);
                    for &(nbk, cap) in &bm {
                        if !cap {
                            reachable[idx(nk, nq, nbk)] = true;
                        }
                    }
                }
            }
            let mut reachable_stalemating = 0usize;
            for i in 0..NPOS {
                let (wk, wq, bk) = unidx(i);
                if !legal_wtm(wk, wq, bk) || !reachable[i] {
                    continue;
                }
                if let Some((nk, nq)) = daniel_kqk(wk, wq, bk) {
                    if is_stalemate_after(nk, nq, bk) {
                        reachable_stalemating += 1;
                    }
                }
            }
            println!("  ...of those, REACHABLE by playing the method (rather");
            println!("     than only as a given starting position):        {reachable_stalemating}");
            if stalemating == 0 && no_move == 0 {
                println!();
                println!("Daniel's claim holds: the rules never need the exclusion.");
            }
            println!();
            println!("== full exhaustive audit, same run, exclusion still OFF ==");
            reset_tallies();
            audit_method("daniel_kqk (no stalemate filter)", daniel_kqk);
        }
        "final_cage_pref_check" => {
            // Daniel, 2026-09-12: "if we can build the final cage, we build the
            // final cage. Otherwise the L cage, otherwise a non-L cage. Do we
            // have that in our rule if we have no cage, or is this automatic?"
            //
            // FINAL CAGE = after the move the black king is confined to exactly
            // a corner and one square along its rank or file
            // (`corner_pair_confinement`). Scope: positions with NO valid cage
            // (Daniel's invalid cage counts as none) and no mate in one, where
            // at least one final-cage move is actually available.
            let mut scope = 0usize;
            let mut played_final = 0usize;
            let mut shown = 0usize;
            for i in 0..NPOS {
                let (wk, wq, bk) = unidx(i);
                if !legal_wtm(wk, wq, bk) || mate_in_one_q(wk, wq, bk).is_some() {
                    continue;
                }
                let valid_cage = match cage_size_q(wk, wq, bk) {
                    None => None,
                    Some(c) => {
                        let mut bm = Vec::new();
                        black_moves(wk, wq, bk, &mut bm);
                        if bm.is_empty() { None } else { Some(c) }
                    }
                };
                if valid_cage.is_some() {
                    continue; // we already have a cage -- out of scope
                }
                let mut wm = Vec::new();
                white_moves(wk, wq, bk, &mut wm);
                let finals: Vec<u8> = wm
                    .iter()
                    .filter(|&&(nk, nq)| {
                        nk == wk
                            && !is_stalemate_after(nk, nq, bk)
                            && corner_pair_confinement(wk, nq, bk).is_some()
                    })
                    .map(|&(_, nq)| nq)
                    .collect();
                if finals.is_empty() {
                    continue;
                }
                scope += 1;
                match daniel_kqk(wk, wq, bk) {
                    Some((nk, nq)) if nk == wk && finals.contains(&nq) => played_final += 1,
                    other => {
                        if shown < 10 {
                            let mv = match other {
                                Some((nk, nq)) if nk == wk => format!("Q{}", name(nq)),
                                Some((nk, _)) => format!("K{}", name(nk)),
                                None => "-".into(),
                            };
                            let fs: Vec<String> = finals.iter().map(|&q| name(q)).collect();
                            println!(
                                "  NOT final: {} plays {mv}, final cage available at {:?}",
                                fen(wk, wq, bk, true),
                                fs
                            );
                            shown += 1;
                        }
                    }
                }
            }
            println!();
            println!("positions with no valid cage where a FINAL cage move exists: {scope}");
            println!("  ...where the method actually plays one:                    {played_final}");
            if scope == played_final {
                println!();
                println!("Automatic: no explicit final-cage preference is needed.");
            }
        }
        "queen_capture_check" => {
            // Daniel, 2026-09-12: remove the "queen may never be capturable"
            // constraint and measure whether the queen can ever actually be
            // captured. Every legal White-to-move position is a legal starting
            // position, so one ply is the whole test: if the rules ever leave
            // the queen takeable, a game can begin there and the queen is lost.
            let mut scanned = 0usize;
            let mut capturable = 0usize;
            let mut kd = 0usize;
            let mut guarded = 0usize;
            let mut not_adjacent = 0usize;
            let mut shown = 0usize;
            // Daniel, 2026-09-14: no separate safety check remains; the cage rule
            // itself keeps the queen off squares adjacent to the black king
            // unless our king protects it. This measures the shipped method.
            for i in 0..NPOS {
                let (wk, wq, bk) = unidx(i);
                if !legal_wtm(wk, wq, bk) {
                    continue;
                }
                scanned += 1;
                if let Some((nk, nq)) = daniel_kqk(wk, wq, bk) {
                    // Which of Daniel's three descriptions does the move satisfy?
                    if is_knight_dist(nq, bk) {
                        kd += 1;
                    } else if adjacent(nq, nk) {
                        guarded += 1;
                    } else if !adjacent(nq, bk) {
                        not_adjacent += 1;
                    }
                    if !queen_protected_or_not_adjacent(nq, bk, nk) {
                        capturable += 1;
                        if shown < 12 {
                            println!(
                                "  CAPTURABLE: {} plays Q{}",
                                fen(wk, wq, bk, true),
                                name(nq)
                            );
                            shown += 1;
                        }
                    }
                }
            }
            println!();
            println!("== shipped method, no separate safety check: can the queen ever be taken? ==");
            println!("legal White-to-move positions scanned:   {scanned}");
            println!("positions where the move leaves the queen capturable: {capturable}");
            println!();
            println!("where the queen lands:");
            println!("  at knight distance from the black king:   {kd}");
            println!("  otherwise guarded by our own king:        {guarded}");
            println!("  otherwise not adjacent to the black king: {not_adjacent}");
            println!("  none of the three (queen takeable):       {capturable}");
            // THE COUNTERFACTUAL, in the same invocation as the fact, so the two
            // cannot be quoted from different builds: with the landing rule off,
            // how often would the method leave the queen takeable?  Capturability
            // is judged by the rule's own formula, evaluated directly rather than
            // through the predicate the switch has just disabled.
            QUEEN_SAFETY_ON.store(false, std::sync::atomic::Ordering::Relaxed);
            let (mut would, mut differs, mut shown2) = (0usize, 0usize, 0usize);
            for i in 0..NPOS {
                let (wk, wq, bk) = unidx(i);
                if !legal_wtm(wk, wq, bk) {
                    continue;
                }
                QUEEN_SAFETY_ON.store(true, std::sync::atomic::Ordering::Relaxed);
                let with = daniel_kqk(wk, wq, bk);
                QUEEN_SAFETY_ON.store(false, std::sync::atomic::Ordering::Relaxed);
                let Some((nk, nq)) = daniel_kqk(wk, wq, bk) else { continue };
                if with != Some((nk, nq)) {
                    differs += 1;
                }
                if adjacent(nq, bk) && !adjacent(nq, nk) {
                    would += 1;
                    if shown2 < 6 {
                        println!("  WOULD BE TAKEABLE: {} plays Q{}",
                                 fen(wk, wq, bk, true), name(nq));
                        shown2 += 1;
                    }
                }
            }
            QUEEN_SAFETY_ON.store(true, std::sync::atomic::Ordering::Relaxed);
            println!();
            println!("== the same method with Daniel's landing rule REMOVED ==");
            println!("positions where the rule changes the move at all:     {differs}");
            println!("positions where the queen would be left takeable:     {would}");
        }
        "audit" => {
            if std::env::var("KQK_EDGE_L").as_deref() == Ok("0") {
                EDGE_CROSS_NEEDS_L.store(false, std::sync::atomic::Ordering::Relaxed);
                println!("(EDGE_CROSS_NEEDS_L off)");
            }
            if std::env::var("KQK_L_LOCK").as_deref() == Ok("0") {
                L_CAGE_LOCK.store(false, std::sync::atomic::Ordering::Relaxed);
                println!("(L_CAGE_LOCK off)");
            }
            N_L_LOCK_REMOVED.store(0, std::sync::atomic::Ordering::Relaxed);
            if std::env::var("KQK_CAGE_BAN").as_deref() == Ok("0") {
                KING_CAGE_BAN.store(false, std::sync::atomic::Ordering::Relaxed);
                println!("(KING_CAGE_BAN off: our king may fall back into the cage)");
            }
            N_KING_INSIDE_BANNED.store(0, std::sync::atomic::Ordering::Relaxed);
            N_KING_INSIDE_FALLBACK.store(0, std::sync::atomic::Ordering::Relaxed);
            reset_tallies();
            N_KD_PREF_CHANGED_PICK.store(0, std::sync::atomic::Ordering::Relaxed);
            N_IN_CAGE_EXCLUDED.store(0, std::sync::atomic::Ordering::Relaxed);
            audit_method("daniel_kqk", daniel_kqk);
            print_tallies();
            println!(
                "  knight-distance preference actually changed the pick: {} times",
                N_KD_PREF_CHANGED_PICK.load(std::sync::atomic::Ordering::Relaxed)
            );
            println!(
                "  L-cage lock removed a non-L shrink: {} times",
                N_L_LOCK_REMOVED.load(std::sync::atomic::Ordering::Relaxed)
            );
            println!(
                "  ban removed the last king step: {} times; preference took it: {} times",
                N_KING_INSIDE_BANNED.load(std::sync::atomic::Ordering::Relaxed),
                N_KING_INSIDE_FALLBACK.load(std::sync::atomic::Ordering::Relaxed)
            );
            println!(
                "  king-never-enters-cage actually excluded a candidate: {} times",
                N_IN_CAGE_EXCLUDED.load(std::sync::atomic::Ordering::Relaxed)
            );
        }
        "audit_rev_band" => audit_method("daniel_kqk_rev_band", daniel_kqk_rev_band),
        "audit_rev_cage" => audit_method("daniel_kqk_rev_cage", daniel_kqk_rev_cage),
        "audit_rev_march" => audit_method("daniel_kqk_rev_march", daniel_kqk_rev_march),
        "audit_all_ties" => audit_method_multi("daniel_kqk_allowed_all_ties", daniel_kqk_allowed_all_ties),
        "audit_no_cage_any_size" => {
            // Daniel, 2026-09-12: the ACTUAL shipped method, king moves and
            // all, with ONLY the "establish the initial cage when none
            // exists yet" step relaxed from "smallest cage" to "any cage,
            // knight-distance preferred as a group" -- does it still mate,
            // for every allowed choice, and how much worse does it get?
            audit_method_multi("daniel_kqk_allowed_no_cage_any_size", daniel_kqk_allowed_no_cage_any_size);
        }
        "audit_kd_only" => audit_method("daniel_kqk_kd_only", daniel_kqk_kd_only),
        "audit_no_kd_pref" => audit_method("daniel_kqk_no_kd_pref", daniel_kqk_no_kd_pref),
        "audit_centre_tb" => audit_method("daniel_kqk_centre_tb", daniel_kqk_centre_tb),
        "audit_simplest" => audit_method("daniel_kqk_simplest", daniel_kqk_simplest),
        "audit_mate1_tie" => audit_method_multi("daniel_kqk_allowed", daniel_kqk_allowed),
        "find_unresolved_v2" => {
            eprintln!("solving (~4s)...");
            let (val, _illegal) = full_solve_multi(daniel_kqk_allowed_v2);
            let (mut wk, mut wq, mut bk) = (0u8, 0u8, 0u8);
            'outer: for i in 0..NPOS {
                let (a, b, c) = unidx(i);
                if legal_wtm(a, b, c) && val[i] < 0 {
                    (wk, wq, bk) = (a, b, c);
                    break 'outer;
                }
            }
            println!("root: {}", fen(wk, wq, bk, true));
            let mut seen = Vec::new();
            for step in 0..30 {
                let mvs = daniel_kqk_allowed_v2(wk, wq, bk);
                if mvs.is_empty() {
                    println!("  [{step}] declines at {}", fen(wk, wq, bk, true));
                    break;
                }
                let (nk, nq) = mvs[0];
                let mut bm = Vec::new();
                black_moves(nk, nq, bk, &mut bm);
                if bm.is_empty() {
                    println!("  [{step}] {} -> mate/stalemate", fen(nk, nq, bk, true));
                    break;
                }
                let mut worst = bm[0].0;
                let mut worst_v = -2i32;
                for &(d, cap) in &bm {
                    if cap {
                        worst = d;
                        break;
                    }
                    let v = val[idx(nk, nq, d)];
                    let score = if v < 0 { i32::MAX - 1 } else { v as i32 };
                    if score > worst_v {
                        worst_v = score;
                        worst = d;
                    }
                }
                let key = (nk, nq, worst);
                let mvname = if nk != wk { format!("K{}", name(nk)) } else { format!("Q{}", name(nq)) };
                println!(
                    "  [{step}] {} -> ({mvname}) Black {} -> {}",
                    fen(wk, wq, bk, true),
                    name(worst),
                    fen(nk, nq, worst, true)
                );
                if seen.contains(&key) {
                    println!("  REPEATS -> cycle");
                    break;
                }
                seen.push(key);
                wk = nk;
                wq = nq;
                bk = worst;
            }
        }
        "audit_v2" => {
            N_IN_CAGE_EXCLUDED.store(0, std::sync::atomic::Ordering::Relaxed);
            audit_method_multi("daniel_kqk_allowed_v2", daniel_kqk_allowed_v2);
            println!(
                "  king-never-enters-cage actually excluded a candidate: {} times",
                N_IN_CAGE_EXCLUDED.load(std::sync::atomic::Ordering::Relaxed)
            );
        }
        "audit_l_establish" => {
            if std::env::var("KQK_L_MULTI").as_deref() == Ok("0") {
                L_ESTABLISH_MULTI.store(false, std::sync::atomic::Ordering::Relaxed);
                println!("(L_ESTABLISH_MULTI off: must reproduce the shipped audit)");
            }
            audit_method_multi("daniel_kqk_allowed_l_establish", daniel_kqk_allowed_l_establish);
        }
        "worst_l_establish" => trace_worst_over_choices(daniel_kqk_allowed_l_establish),
        "rule" => {
            // Which rule decides ONE position, read from the sink.  The analogue of
            // `krk_daniel qrule`, and the way a claim about a named rule is checked
            // against a position rather than argued.
            for line in std::io::stdin().lines() {
                let line = line.unwrap();
                let line = line.trim();
                if line.is_empty() {
                    continue;
                }
                let Some((wk, wq, bk)) = parse_fen(line) else {
                    println!("PARSE_FAIL {line}");
                    continue;
                };
                if !legal_wtm(wk, wq, bk) {
                    println!("ILLEGAL {line}");
                    continue;
                }
                rule_clear();
                let allowed = daniel_kqk_allowed_l_establish(wk, wq, bk);
                let label = if allowed.is_empty() { "(no rule)" } else { rule_last() };
                let names: Vec<String> = allowed
                    .iter()
                    .map(|&(nk, nq)| if nk != wk { format!("K{}", name(nk)) } else { format!("Q{}", name(nq)) })
                    .collect();
                println!("{label:<26} {:<22} {line}", names.join(" "));
            }
        }
        "rules" => {
            // WHICH RULE DECIDES EACH POSITION, as a census.
            //
            // The authority on that is the sink set at the branch actually taken,
            // read right after the allowed function returns.  The counts below are
            // pinned in tools/kqk_validate.py, which is what turns "the method has
            // four rules" into a statement a report can be checked against.
            eprintln!("solving (~4s)...");
            let mut hist: std::collections::BTreeMap<&'static str, usize> = Default::default();
            let mut example: std::collections::BTreeMap<&'static str, String> = Default::default();
            let mut n = 0usize;
            for i in 0..NPOS {
                let (wk, wq, bk) = unidx(i);
                if !legal_wtm(wk, wq, bk) {
                    continue;
                }
                n += 1;
                rule_clear();
                let allowed = daniel_kqk_allowed_l_establish(wk, wq, bk);
                let label = if allowed.is_empty() { "(no rule)" } else { rule_last() };
                *hist.entry(label).or_insert(0) += 1;
                example.entry(label).or_insert_with(|| fen(wk, wq, bk, true));
            }
            println!("positions: {n}");
            for (label, count) in &hist {
                println!("  {label:<26} {count:>7}   e.g. {}", example[label]);
            }
            let total: usize = hist.values().sum();
            println!("  {:<26} {total:>7}", "TOTAL");
        }
        "values" => {
            // Every legal White-to-move position and the RULED method's value
            // there, as `<index> <plies>`, where the value is the worst over
            // every allowed choice against the toughest defence — the same
            // number `audit_l_establish` summarises.
            //
            // tools/kqk_validate.py needs this to check a replayed game's LENGTH
            // against what the audit claims for that position.  Without it a
            // replay can only confirm "this line mates", which is a far weaker
            // statement: a line that mates in twelve where the audit says eleven
            // would pass.
            eprintln!("solving (~4s)...");
            let (val, _illegal) = full_solve_multi(daniel_kqk_allowed_l_establish);
            let mut n = 0usize;
            for i in 0..NPOS {
                let (wk, wq, bk) = unidx(i);
                if !legal_wtm(wk, wq, bk) {
                    continue;
                }
                n += 1;
                println!("{i} {}", val[i]);
            }
            eprintln!("positions: {n}");
        }
        "allmoves" => {
            // Every legal White-to-move position and the WHOLE SET of moves the
            // ruled method allows there, as `<index> <move> <move> ...`.
            //
            // The set, not one move: the queen method has been ruled
            // multi-valued from the start, so what identifies the shipped
            // configuration is the allowed-set map.  tools/kqk_validate.py
            // digests this dump and compares it against a pinned constant, which
            // is how a report can be bound to a configuration rather than
            // trusted because the binary said so.
            //
            // Sorted within each position so the digest does not depend on the
            // order the generator happens to produce, which would make the
            // pinned constant a property of the compiler rather than the method.
            let mut n = 0usize;
            for i in 0..NPOS {
                let (wk, wq, bk) = unidx(i);
                if !legal_wtm(wk, wq, bk) {
                    continue;
                }
                n += 1;
                let mut mv: Vec<String> = daniel_kqk_allowed_l_establish(wk, wq, bk)
                    .iter()
                    .map(|&(nk, nq)| if nk != wk {
                        format!("K{}", name(nk))
                    } else {
                        format!("Q{}", name(nq))
                    })
                    .collect();
                mv.sort();
                if mv.is_empty() {
                    println!("{i} NONE");
                } else {
                    println!("{i} {}", mv.join(" "));
                }
            }
            eprintln!("positions: {n}");
        }
        "allowed_l_establish" => {
            let f = args.get(2).expect("need a FEN argument");
            let (wk, wq, bk) = parse_fen(f).expect("bad FEN");
            let names: Vec<String> = daniel_kqk_allowed_l_establish(wk, wq, bk)
                .iter()
                .map(|&(nk, nq)| if nk != wk { format!("K{}", name(nk)) } else { format!("Q{}", name(nq)) })
                .collect();
            println!("{}", names.join(" "));
        }
        "worst_kd_establish" => {
            // Traces the worst-case line the audit above measured: at each
            // White step, among every allowed move (from
            // daniel_kqk_allowed_kd_establish), picks the one whose
            // resulting position is WORST for White (matching how
            // full_solve_multi itself defines a position's value: 1 + the
            // max, over every allowed action, of the black-reply value) --
            // i.e. the worst a human could do by picking any permitted
            // move, not just the worst black defense. Emits fen|uci-moves
            // for tools/kqk_pgn.py, same convention as `game`/`game_worst`.
            eprintln!("solving (~4s)...");
            let (wtm, _illegal) = full_solve_multi(daniel_kqk_allowed_kd_establish);
            let black_value = |wtm: &[i16], nk: u8, nq: u8, bk: u8| -> i16 {
                let mut bm = Vec::new();
                black_moves(nk, nq, bk, &mut bm);
                if bm.is_empty() {
                    return if queen_hits(nq, bk, nk) { 0 } else { -2 };
                }
                let mut worst = -1i16;
                for &(d, cap) in &bm {
                    if cap {
                        return -2;
                    }
                    let v = wtm[idx(nk, nq, d)];
                    if v < 0 {
                        return -1;
                    }
                    worst = worst.max(v);
                }
                worst + 1
            };
            let stdin = std::io::stdin();
            for line in std::io::BufRead::lines(stdin.lock()) {
                let line = line.unwrap();
                let line = line.trim();
                if line.is_empty() {
                    continue;
                }
                let Some((mut wk, mut wq, mut bk)) = parse_fen(line) else {
                    eprintln!("bad FEN: {line}");
                    continue;
                };
                let mut uci: Vec<String> = Vec::new();
                let mut ok = true;
                for _ in 0..400 {
                    let actions = daniel_kqk_allowed_kd_establish(wk, wq, bk);
                    if actions.is_empty() {
                        eprintln!("policy declined at {}", fen(wk, wq, bk, true));
                        ok = false;
                        break;
                    }
                    let &(nk, nq) = actions
                        .iter()
                        .max_by_key(|&&(nk, nq)| black_value(&wtm, nk, nq, bk))
                        .unwrap();
                    uci.push(format!("{}{}", name(if nk != wk { wk } else { wq }), name(if nk != wk { nk } else { nq })));
                    let mut bm = Vec::new();
                    black_moves(nk, nq, bk, &mut bm);
                    if bm.is_empty() {
                        break; // mate
                    }
                    let mut worst_reply = bm[0].0;
                    let mut worst_val = -2i32;
                    for &(d, cap) in &bm {
                        if cap {
                            worst_reply = d;
                            break;
                        }
                        let v = wtm[idx(nk, nq, d)];
                        let score = if v < 0 { i32::MAX - 1 } else { v as i32 };
                        if score > worst_val {
                            worst_val = score;
                            worst_reply = d;
                        }
                    }
                    uci.push(format!("{}{}", name(bk), name(worst_reply)));
                    wk = nk;
                    wq = nq;
                    bk = worst_reply;
                }
                if ok {
                    println!("{} | {}", line, uci.join(" "));
                }
            }
        }
        "audit_kd_establish" => {
            // Daniel, 2026-09-10: no cage-size preference when establishing
            // the L position (every same-side knight-distance move is
            // equally the method, edge-preferred toward the board
            // interior) -- measured as its own multi-valued policy. The
            // reported "worst" is the MAXIMUM over every one of White's
            // allowed choices at every step, not just over Black's replies
            // -- i.e. the worst case a human could reach by picking any
            // permitted move, per `full_solve_multi`'s own semantics.
            audit_method_multi("daniel_kqk_allowed_kd_establish", daniel_kqk_allowed_kd_establish);
        }
        "trace_fails" => trace_unresolved(daniel_kqk, 5, 40),
        "trace_fails_uci" => trace_unresolved_uci(daniel_kqk, 3, 60),
        "explain" => {
            let f = args.get(2).expect("need a FEN argument");
            let (wk, wq, bk) = parse_fen(f).expect("bad FEN");
            explain(wk, wq, bk);
        }
        "game" => game_mode(),
        "game_worst" => game_mode_worst(),
        "band" => {
            let f = args.get(2).expect("need a FEN argument");
            let (wk, wq, bk) = parse_fen(f).expect("bad FEN");
            match king_target_band(wk, wq, bk) {
                Some(band) => {
                    let names: Vec<String> = band.iter().map(|&s| name(s)).collect();
                    println!("confined at {}: target band = {}", fen(wk, wq, bk, true), names.join(", "));
                }
                None => println!("{}: confinement pattern does not apply here", fen(wk, wq, bk, true)),
            }
        }
        "mates" => {
            let f = args.get(2).expect("need a FEN argument");
            let (wk, wq, bk) = parse_fen(f).expect("bad FEN");
            let squares = mate_in_one_all(wk, wq, bk);
            let names: Vec<String> = squares.iter().map(|&s| name(s)).collect();
            println!("{}  mates: {}", fen(wk, wq, bk, true), names.join(", "));
        }
        "deadly_embrace_tally" => {
            let (mut none, mut one, mut many) = (0usize, 0usize, 0usize);
            let mut fired_at_all = 0usize;
            for i in 0..NPOS {
                let (wk, wq, bk) = unidx(i);
                if !legal_wtm(wk, wq, bk) {
                    continue;
                }
                let e = deadly_embrace_mate(wk, wq, bk);
                match e.len() {
                    0 => none += 1,
                    1 => {
                        one += 1;
                        fired_at_all += 1;
                    }
                    _ => {
                        many += 1;
                        fired_at_all += 1;
                        if many <= 3 {
                            eprintln!(
                                "MULTIPLE deadly-embrace mates at {}: {:?}",
                                fen(wk, wq, bk, true),
                                e.iter().map(|&(_, nq)| name(nq)).collect::<Vec<_>>()
                            );
                        }
                    }
                }
            }
            println!(
                "deadly-embrace mate available: {fired_at_all} of 144508 roots ({one} with exactly one square, {many} with more than one, {none} with none)"
            );
        }
        "mate1_survey" => {
            let n = args.get(2).and_then(|s| s.parse().ok()).unwrap_or(15);
            mate1_survey(n);
        }
        "bestmoves" => {
            let f = args.get(2).expect("need a FEN argument");
            let (wk, wq, bk) = parse_fen(f).expect("bad FEN");
            best_moves(wk, wq, bk);
        }
        "build" => println!("{}", build_id()),
        _ => {
            eprintln!("unknown mode: {mode}");
            std::process::exit(2);
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn queen_hits_rank_file_diagonal() {
        // rank
        assert!(queen_hits(mk(0, 0), mk(5, 0), mk(7, 7)));
        // file
        assert!(queen_hits(mk(2, 2), mk(2, 6), mk(7, 7)));
        // diagonal
        assert!(queen_hits(mk(2, 2), mk(5, 5), mk(7, 7)));
        // off all three
        assert!(!queen_hits(mk(2, 2), mk(5, 4), mk(7, 7)));
        // blocked on file by own king
        assert!(!queen_hits(mk(2, 2), mk(2, 6), mk(2, 4)));
        // blocked on diagonal by own king
        assert!(!queen_hits(mk(2, 2), mk(5, 5), mk(3, 3)));
    }

    #[test]
    fn parse_fen_roundtrip() {
        let (wk, wq, bk) = (mk(3, 1), mk(4, 6), mk(2, 4));
        let f = fen(wk, wq, bk, true);
        assert_eq!(parse_fen(&f), Some((wk, wq, bk)));
    }
}
