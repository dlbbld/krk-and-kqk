//! The command-line driver for both KRK methods: the exhaustive audits, the
//! report modes, the validator's evidence path, and `main`.
//!
//! **The methods themselves are no longer here.**  Since the split of
//! 2026-09-29 (Daniel's instruction of 2026-09-28: the two methods share no
//! method code) they are `krk_and_kqk::half` and `krk_and_kqk::quarter`, over
//! the board in `krk_and_kqk::core`.  A driver that runs both is not one method
//! reaching into the other, so this file may use all three.
//!
//! What is still here that arguably should not be: the half-board method's
//! LEGACY ENTRY LAYER — `composed`, `controller`, `gen_candidates`,
//! `gen_tagged`, `fence_slides`, `setup`, `convert`, `entry3`, `entry4`,
//! `edge_mate`, `smallest_cage`, `corner_cage`, `walk_behind`,
//! `corner_to_corner`, `far_corner` and their counters.  `composed` is the one
//! function that dispatches on `Cfg::quarter`, and it is what keeps that layer
//! in the shared file; it goes when `composed` does, and the layer goes with
//! it.  Until then, read the module headers and not this file for what either
//! method is.
//!
//! Everything is computed in a normalised "north" frame: the rook holds a
//! horizontal fence on rank `wr.y`, the black king lives on ranks above it.
//! The four real orientations are dihedral images of this frame.
//!
//! Nothing here is sampled.  Every legal position is enumerated and every
//! black reply is expanded.

// The board itself lives in the library: geometry, legality, move generation,
// FEN and naming, position indexing and the exact DTM table.  Re-exported with
// `pub use`, not plain `use`, because `krk_multi.rs` includes this file as a
// module and reads those names through it.  (The split of 2026-09-29.)
pub use krk_and_kqk::core::*;
// The half-board method, likewise re-exported: the driver runs both
// methods, which is not the same as one method reaching into the other.
pub use krk_and_kqk::half::*;
// ...and the quarter-board method.  `half` and `quarter` do not see each
// other; only this driver sees both.
pub use krk_and_kqk::quarter::*;

use std::env;

// -------------------------------- the half-board method's legacy entry layer
//
// Candidate generation and dispatch, left behind by the split of 2026-09-29
// because `composed` below chooses between the two methods on a flag and so
// cannot live in either module.  Not shared code, and not a third method:
// half-board machinery in the wrong file, with a dated reason.

/// Safe squares along the fence, farthest from the black king first.
pub fn fence_slides(wk: u8, wr: u8, bk: u8, out: &mut Vec<(u8, u8)>) {
    let ry = fy(wr);
    let mut sqs: Vec<u8> = Vec::new();
    for dir in [-1i32, 1] {
        let mut x = fx(wr) + dir;
        while on(x, ry) {
            let s = mk(x, ry);
            if s == wk || s == bk {
                break;
            }
            if rook_safe(s, bk, wk) {
                sqs.push(s);
            }
            x += dir;
        }
    }
    sqs.sort_by_key(|&s| -((fx(s) - fx(bk)).abs()));
    for s in sqs {
        out.push((wk, s));
    }
}

/// Daniel's controller in the normalised north frame.  Returns (wk', wr').
pub fn controller(wk: u8, wr: u8, bk: u8, c: Cfg) -> Option<(u8, u8)> {
    if c.daniel2 {
        return daniel2(wk, wr, bk, c);
    }
    let mut cands: Vec<(u8, u8)> = Vec::with_capacity(16);
    gen_candidates(wk, wr, bk, c, &mut cands);
    for &(nk, nr) in &cands {
        if c.avoid_stalemate && stalemates(nk, nr, bk) {
            continue;
        }
        return Some((nk, nr));
    }
    None
}

/// The method's moves in strict rule order, best square first within a rule.
pub fn gen_candidates(wk: u8, wr: u8, bk: u8, c: Cfg, out: &mut Vec<(u8, u8)>) {
    gen_tagged(wk, wr, bk, c, out, &mut Vec::new())
}

pub fn gen_tagged(wk: u8, wr: u8, bk: u8, c: Cfg, out: &mut Vec<(u8, u8)>, tags: &mut Vec<&'static str>) {
    let (rx, ry) = (fx(wr), fy(wr));
    let (bx, by) = (fx(bk), fy(bk));
    debug_assert!(ry < by);

    // ---- rule 3: opposition -> checking advance -------------------------
    let in_opposition = fx(wk) == bx && fy(wk) == by - 2;
    if in_opposition && rx != bx {
        let fence_adjacent = ry == by - 1;
        if c.push_any_distance || fence_adjacent {
            // rook slides up its own file onto the black king's rank
            let mut clear = true;
            for y in (ry + 1)..by {
                let s = mk(rx, y);
                if s == wk || s == bk {
                    clear = false;
                    break;
                }
            }
            let dest = mk(rx, by);
            if clear && dest != wk && dest != bk && rook_safe(dest, bk, wk) {
                out.push((wk, dest));
                tags.push("CHECK");
            }
        }
    }

    // ---- rule 2: black attacks the rook -> slide to the other end -------
    let attacked = adjacent(wr, bk);
    let defended = adjacent(wr, wk);
    let must_evade = if c.evade_undefended_only {
        attacked && !defended
    } else {
        attacked
    };
    // repair 4: a rook within one file of the black king can neither check
    // safely nor squeeze, and can be boxed in by White's own king.
    let too_close = (rx - bx).abs() <= 1 && !(c.protected && adjacent(wr, wk));
    if must_evade || (c.keep_away && too_close) {
        let n0 = out.len();
        fence_slides(wk, wr, bk, out);
        for _ in n0..out.len() { tags.push(if must_evade { "EVADE" } else { "KEEPCLEAR" }); }
        if must_evade {
            return; // the king may not walk away from a hanging rook
        }
    }

    // ---- repair 3: quiet squeeze -----------------------------------------
    // Keep the fence immediately behind the black king.  Daniel's method only
    // advances the fence with check, so a voluntary Black retreat leaves a
    // corridor Black can run around in.
    if c.squeeze && ry < by - 1 && ((rx - bx).abs() >= 2 || c.protected) {
        let dest = mk(rx, by - 1);
        let mut clear = true;
        for y in (ry + 1)..(by - 1) {
            let s = mk(rx, y);
            if s == wk || s == bk {
                clear = false;
                break;
            }
        }
        if clear && dest != wk && dest != bk && (!c.protected || rook_safe(dest, bk, wk)) {
            out.push((wk, dest));
            tags.push("SQUEEZE");
        }
    }

    // ---- repair 1: tempo instead of the sideways chase -------------------
    let on_shadow_rank = fy(wk) == by - 2;
    if c.tempo && on_shadow_rank && (fx(wk) - bx).abs() == 1 {
        let n0 = out.len();
        fence_slides(wk, wr, bk, out);
        for _ in n0..out.len() { tags.push("PASS"); }
        return;
    }

    // ---- rule 1: walk the king -----------------------------------------
    let target = match c.walk {
        Walk::Post => mk(bx, (by - 2).max(0)),
        Walk::King => bk,
    };
    let dist = |s: u8| -> (i32, i32) {
        let dx = (fx(s) - fx(target)).abs();
        let dy = (fy(s) - fy(target)).abs();
        (dx.max(dy), dx + dy)
    };
    let here = dist(wk);
    let mut steps: Vec<(u8, (i32, i32))> = Vec::new();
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
            if d == wr || d == bk || adjacent(d, bk) {
                continue;
            }
            if !c.king_may_enter_cage && y > ry {
                continue;
            }
            if c.king_off_fence && y >= ry {
                continue;
            }
            // never walk away from a rook Black can then take
            if !rook_safe(wr, bk, d) {
                continue;
            }
            let sc = dist(d);
            if sc >= here {
                continue; // only moves that make progress
            }
            steps.push((d, sc));
        }
    }
    steps.sort_by_key(|&(d, sc)| (sc, d));
    for (d, _) in steps {
        out.push((d, wr));
        tags.push("WALK");
    }

    // ---- repair 2 / extension: rook waiting move -------------------------
    if c.rook_wait || c.tempo {
        let n0 = out.len();
        fence_slides(wk, wr, bk, out);
        for _ in n0..out.len() { tags.push("WAIT"); }
    }
}

// --------------------------------------------------------------------- audit

const FAIL: i32 = -2;
const UNKNOWN: i32 = -1;

#[derive(Clone, Copy, PartialEq, Debug)]
pub enum Why {
    Ok,
    NoMove,
    Stalemate,
    RookLost,
    LeftFence,
    Loop,
    Cycle,
}

pub struct Audit {
    val: Vec<i32>,
    why: Vec<Why>,
    mv: Vec<u16>,
    in_set: Vec<bool>,
}

pub fn fence_state(wk: u8, wr: u8, bk: u8) -> bool {
    legal_wtm(wk, wr, bk) && fy(wr) < fy(bk)
}

pub fn run_audit(c: Cfg) -> Audit {
    let mut val = vec![UNKNOWN; NPOS];
    let mut why = vec![Why::Ok; NPOS];
    let mut mv = vec![u16::MAX; NPOS];
    let mut in_set = vec![false; NPOS];
    let mut bm = Vec::with_capacity(8);

    for i in 0..NPOS {
        let (wk, wr, bk) = unidx(i);
        if !fence_state(wk, wr, bk) {
            continue;
        }
        in_set[i] = true;
        match controller(wk, wr, bk, c) {
            None => {
                val[i] = FAIL;
                why[i] = Why::NoMove;
            }
            Some((nk, nr)) => {
                mv[i] = (nk as u16) | ((nr as u16) << 8);
                // immediate terminal check
                black_moves(nk, nr, bk, &mut bm);
                if bm.is_empty() {
                    if rook_hits(nr, bk, nk) {
                        val[i] = 1; // mate in one white move
                    } else {
                        val[i] = FAIL;
                        why[i] = Why::Stalemate;
                    }
                } else {
                    for &(d, cap) in &bm {
                        if cap {
                            val[i] = FAIL;
                            why[i] = Why::RookLost;
                            break;
                        }
                        if !fence_state(nk, nr, d) {
                            val[i] = FAIL;
                            why[i] = Why::LeftFence;
                            break;
                        }
                    }
                }
            }
        }
    }

    // backward induction over the deterministic-white graph
    loop {
        let mut changed = false;
        for i in 0..NPOS {
            if !in_set[i] || val[i] != UNKNOWN {
                continue;
            }
            let (_, _, bk) = unidx(i);
            let m = mv[i];
            let (nk, nr) = ((m & 0xff) as u8, (m >> 8) as u8);
            black_moves(nk, nr, bk, &mut bm);
            let mut worst = 0;
            let mut all = true;
            let mut bad = false;
            for &(d, _) in &bm {
                let v = val[idx(nk, nr, d)];
                if v == FAIL {
                    bad = true;
                    break;
                }
                if v == UNKNOWN {
                    all = false;
                    break;
                }
                worst = worst.max(v);
            }
            if bad {
                val[i] = FAIL;
                why[i] = Why::Loop; // reaches a state the description does not cover
                changed = true;
            } else if all {
                val[i] = worst + 1;
                changed = true;
            }
        }
        if !changed {
            break;
        }
    }
    for i in 0..NPOS {
        if in_set[i] && val[i] == UNKNOWN {
            val[i] = FAIL;
            why[i] = Why::Cycle; // genuinely repeats forever
        }
    }
    Audit {
        val,
        why,
        mv,
        in_set,
    }
}

/// cage depth in ranks above the fence
#[inline]
pub fn depth(wr: u8) -> i32 {
    7 - fy(wr)
}

/// Daniel's entry test in the north frame.
pub fn entry_ok(wk: u8, wr: u8, bk: u8, max_depth: i32, king_outside: bool, strict: bool) -> bool {
    if !fence_state(wk, wr, bk) {
        return false;
    }
    if !rook_safe(wr, bk, wk) {
        return false;
    }
    if depth(wr) > max_depth {
        return false;
    }
    if king_outside && fy(wk) > fy(wr) {
        return false;
    }
    if strict && fy(wk) >= fy(wr) {
        return false;
    }
    true
}

pub fn report(tag: &str, a: &Audit, max_depth: i32, king_outside: bool, strict: bool) {
    let mut tot = 0usize;
    let mut ok = 0usize;
    let mut worst = 0;
    let mut worst_i = 0usize;
    let mut counts = [0usize; 7];
    let mut samples: Vec<usize> = Vec::new();
    for i in 0..NPOS {
        let (wk, wr, bk) = unidx(i);
        if !a.in_set[i] || !entry_ok(wk, wr, bk, max_depth, king_outside, strict) {
            continue;
        }
        tot += 1;
        if a.val[i] >= 0 {
            ok += 1;
            if a.val[i] > worst {
                worst = a.val[i];
                worst_i = i;
            }
        } else {
            let k = match a.why[i] {
                Why::Ok => 0,
                Why::NoMove => 1,
                Why::Stalemate => 2,
                Why::RookLost => 3,
                Why::LeftFence => 4,
                Why::Loop => 5,
                Why::Cycle => 6,
            };
            counts[k] += 1;
            if !samples.iter().any(|&j: &usize| a.why[j] == a.why[i]) {
                samples.push(i);
            }
        }
    }
    println!(
        "[{tag}] entry-set={tot} mated={ok} ({:.4}%) failed={} \
         longest={} white moves",
        100.0 * ok as f64 / tot.max(1) as f64,
        tot - ok,
        worst
    );
    println!(
        "        failure kinds: no-move={} stalemate={} rook-lost={} \
         left-fence={} runs-out-downstream={} repeats-forever={}",
        counts[1], counts[2], counts[3], counts[4], counts[5], counts[6]
    );
    if worst > 0 {
        let (wk, wr, bk) = unidx(worst_i);
        println!("        longest start: {}", fen(wk, wr, bk, true));
    }
    for (n, &i) in samples.iter().take(8).enumerate() {
        let (wk, wr, bk) = unidx(i);
        println!(
            "        fail[{n}] {:?} {}  (K{} R{} k{})",
            a.why[i],
            fen(wk, wr, bk, true),
            name(wk),
            name(wr),
            name(bk)
        );
    }
}

/// Which rule produced the move the controller plays.
/// WARNING (Codex review 1, P1): this labels the move `gen_tagged` would pick,
/// which is the OBSOLETE controller.  `--daniel` executes `daniel2()`, so these
/// names do not describe the move actually played.  It is left only for the
/// legacy trace modes and must not be quoted as provenance for the shipped
/// method; it now says so in its own output.
pub fn controller_rule(wk: u8, wr: u8, bk: u8, c: Cfg) -> &'static str {
    let mut cands = Vec::new();
    let mut tags = Vec::new();
    gen_tagged(wk, wr, bk, c, &mut cands, &mut tags);
    for (i, &(nk, nr)) in cands.iter().enumerate() {
        if c.avoid_stalemate && stalemates(nk, nr, bk) {
            continue;
        }
        return tags.get(i).copied().unwrap_or("?");
    }
    "NONE"
}

/// The cage-now census the half-board document publishes: how often the chosen
/// destination is defended by our own king, and how often an undefended one is
/// taken while a defended CANDIDATE (same candidate set, not merely some legal
/// rook move) was on offer.  Counted here rather than reimplemented in Python,
/// because the candidate set is this function's, and a looser Python reading of
/// the published sentence gives 37,300 rather than 18,052.
pub static CAGENOW_DECISIONS: std::sync::atomic::AtomicUsize =
    std::sync::atomic::AtomicUsize::new(0);
pub static CAGENOW_DEFENDED: std::sync::atomic::AtomicUsize =
    std::sync::atomic::AtomicUsize::new(0);
pub static CAGENOW_UNDEFENDED: std::sync::atomic::AtomicUsize =
    std::sync::atomic::AtomicUsize::new(0);
pub static CAGENOW_MISSED: std::sync::atomic::AtomicUsize =
    std::sync::atomic::AtomicUsize::new(0);

pub static ILLEGAL_OUTPUT: std::sync::atomic::AtomicUsize =
    std::sync::atomic::AtomicUsize::new(0);
pub static LAST_TIGHTEN_TIE: std::sync::atomic::AtomicUsize =
    std::sync::atomic::AtomicUsize::new(0);
pub static PICK_FIRES: std::sync::atomic::AtomicUsize = std::sync::atomic::AtomicUsize::new(0);
pub static PICK_TIES: std::sync::atomic::AtomicUsize = std::sync::atomic::AtomicUsize::new(0);
/// The label `qrule` emits when no selector returned an action.  It pairs only
/// with the NO MOVE action field.
pub const NO_RULE: &str = "(no rule)";

/// Audit the entry problem: from every legal KRK position, can White force a
/// position the proved loop-phase controller wins?
pub fn entry_audit(c: Cfg, max_depth: i32, strict: bool) {
    let a = run_audit(c);

    // sanity: what is actually in the entry set?
    let (mut n, mut bad_depth, mut bad_king, mut bad_safe) = (0usize, 0usize, 0usize, 0usize);
    for i in 0..NPOS {
        let (wk, wr, bk) = unidx(i);
        if !a.in_set[i] || !entry_ok(wk, wr, bk, max_depth, true, strict) {
            continue;
        }
        n += 1;
        if depth(wr) > max_depth {
            bad_depth += 1;
        }
        if fy(wk) >= fy(wr) {
            bad_king += 1;
        }
        if !rook_safe(wr, bk, wk) {
            bad_safe += 1;
        }
    }
    println!(
        "entry-set self-check: {n} states; violations depth={bad_depth} \
king-not-below-fence={bad_king} rook-hanging={bad_safe}"
    );

    // won[i]: some orientation puts this real position in the proved entry set
    let mut won = vec![false; NPOS];
    let mut direct = 0usize;
    let mut legal = 0usize;
    for i in 0..NPOS {
        let (wk, wr, bk) = unidx(i);
        if !legal_wtm(wk, wr, bk) {
            continue;
        }
        legal += 1;
        for o in 0..4 {
            let (k, r, b) = (xform(o, wk), xform(o, wr), xform(o, bk));
            let j = idx(k, r, b);
            if a.in_set[j] && entry_ok(k, r, b, max_depth, true, strict) && a.val[j] >= 0 {
                won[i] = true;
                break;
            }
        }
        if won[i] {
            direct += 1;
        }
    }
    println!(
        "legal WTM positions={legal}  already in a winning cage={direct} ({:.4}%)",
        100.0 * direct as f64 / legal as f64
    );

    // Composed worst case: setup moves chosen to minimise the total, then the
    // deterministic loop controller.  Values are White moves to mate.
    const NONE: i32 = i32::MAX / 4;
    let mut tot = vec![NONE; NPOS];
    // Once a cage exists the method is committed to it: those values are FIXED
    // at the loop-phase cost and must not be relaxed by free play.
    let in_cage: Vec<bool> = won.clone();
    for i in 0..NPOS {
        let (wk, wr, bk) = unidx(i);
        if !legal_wtm(wk, wr, bk) || !won[i] {
            continue;
        }
        // value of the winning cage, over whichever orientation is best
        let mut best = NONE;
        for o in 0..4 {
            let (k, r, b) = (xform(o, wk), xform(o, wr), xform(o, bk));
            let j = idx(k, r, b);
            if a.in_set[j] && entry_ok(k, r, b, max_depth, true, strict) && a.val[j] >= 0 {
                best = best.min(a.val[j]);
            }
        }
        tot[i] = best;
    }
    let mut wm = Vec::with_capacity(32);
    let mut bm = Vec::with_capacity(8);
    let mut round = 0;
    loop {
        round += 1;
        let (mut added, mut improved) = (0usize, 0usize);
        for i in 0..NPOS {
            let (wk, wr, bk) = unidx(i);
            if !legal_wtm(wk, wr, bk) || in_cage[i] {
                continue;
            }
            white_moves(wk, wr, bk, &mut wm);
            let mut best = NONE;
            for &(nk, nr) in &wm {
                black_moves(nk, nr, bk, &mut bm);
                if bm.is_empty() {
                    if rook_hits(nr, bk, nk) {
                        best = best.min(1);
                    }
                    continue; // stalemate is not a win
                }
                let mut worst = 0;
                let mut ok = true;
                for &(d, cap) in &bm {
                    if cap || tot[idx(nk, nr, d)] >= NONE {
                        ok = false;
                        break;
                    }
                    worst = worst.max(tot[idx(nk, nr, d)]);
                }
                if ok {
                    best = best.min(worst + 1);
                }
            }
            if best < tot[i] {
                if tot[i] >= NONE {
                    added += 1;
                } else {
                    improved += 1;
                }
                tot[i] = best;
                won[i] = true;
            }
        }
        let n: usize = (0..NPOS)
            .filter(|&i| {
                let (wk, wr, bk) = unidx(i);
                legal_wtm(wk, wr, bk) && tot[i] < NONE
            })
            .count();
        println!(
            "  round {round}: newly solved +{added}, shortened {improved} -> {n} ({:.4}%)",
            100.0 * n as f64 / legal as f64
        );
        if added == 0 && improved == 0 {
            break;
        }
    }
    let mut worst = 0;
    let mut worst_i = 0;
    let mut unsolved = 0;
    for i in 0..NPOS {
        let (wk, wr, bk) = unidx(i);
        if !legal_wtm(wk, wr, bk) {
            continue;
        }
        if tot[i] >= NONE {
            if unsolved < 6 {
                println!("  UNREACHABLE: {}", fen(wk, wr, bk, true));
            }
            unsolved += 1;
        } else if tot[i] > worst {
            worst = tot[i];
            worst_i = i;
        }
    }
    let (wk, wr, bk) = unidx(worst_i);
    println!(
        "composed method: unsolved={unsolved}  worst case={worst} White moves  ({})",
        fen(wk, wr, bk, true)
    );
    println!("  fifty-move limit: {}", if worst <= 50 { "SATISFIED" } else { "BROKEN" });

    // Daniel's proposed fallback: "put the rook in a corner".
    let mut rook_central = 0usize;
    let mut need_setup = 0usize;
    for i in 0..NPOS {
        let (wk, wr, bk) = unidx(i);
        if !legal_wtm(wk, wr, bk) {
            continue;
        }
        let in_cage = (0..4).any(|o| {
            let (k, r, b) = (xform(o, wk), xform(o, wr), xform(o, bk));
            let j = idx(k, r, b);
            a.in_set[j] && entry_ok(k, r, b, max_depth, true, strict) && a.val[j] >= 0
        });
        if in_cage {
            continue;
        }
        need_setup += 1;
        // can the rook reach any corner in one move at all?
        let on_edge = fx(wr) == 0 || fx(wr) == 7 || fy(wr) == 0 || fy(wr) == 7;
        if !on_edge {
            rook_central += 1;
        }
    }
    println!(
        "corner fallback: {need_setup} positions need setup; in {rook_central} of them \
({:.2}%) the rook cannot reach ANY corner in one move",
        100.0 * rook_central as f64 / need_setup as f64
    );
}

/// "The rook cuts Black off from an edge at most four lines away and my king is
/// on the near side of that line" — the human-checkable cage predicate.
pub fn in_cage(k: u8, r: u8, b: u8, max_depth: i32) -> bool {
    fence_state(k, r, b) && fy(k) < fy(r) && depth(r) <= max_depth
}

/// Walk the white king to the near side of the intended cut (normalised frame).
pub fn walk_behind(k: u8, r: u8, b: u8) -> Option<(u8, u8)> {
    let want_y = fy(b) - 2;
    let score = |s: u8| -> (i32, i32, u8) { ((fy(s) - want_y).max(0), (fx(s) - fx(b)).abs(), s) };
    let here = score(k);
    let mut best: Option<(u8, (i32, i32, u8))> = None;
    for dy in -1..=1 {
        for dx in -1..=1 {
            if dx == 0 && dy == 0 {
                continue;
            }
            let (x, y) = (fx(k) + dx, fy(k) + dy);
            if !on(x, y) {
                continue;
            }
            let d = mk(x, y);
            if d == r || d == b || adjacent(d, b) || !rook_safe(r, b, d) {
                continue;
            }
            if stalemates(d, r, b) {
                continue;
            }
            let sc = score(d);
            if sc < here && best.map_or(true, |(_, x)| sc < x) {
                best = Some((d, sc));
            }
        }
    }
    best.map(|(d, _)| (d, r))
}

/// Setup phase: reach a cage from an arbitrary position.
///
/// Rule S1  Push Black toward the nearer edge; take the shallower cage first.
/// Rule S2  Stand your king at least two lines on the near side of the line
///          you intend to cut on; if it is not, walk it there.
/// Rule S3  Cut directly behind the black king, keeping the rook two files
///          clear of it; if the rook is not clear, slide it clear first.
pub fn setup(wk: u8, wr: u8, bk: u8, cut_max: i32) -> Option<(u8, u8)> {
    // The two candidate directions are fixed by which half of the board the
    // black king stands in: it is pushed to the edge it is already nearer.
    // All four directions are considered; a direction is only usable if the
    // white king already stands on its near side.  Shallower cages first.
    // Pick the edge that is cheapest overall: how far Black already is from
    // it, plus how far White's king must travel to get behind the cut.
    let mut dirs: Vec<(i32, i32, usize)> = Vec::new();
    for o in 0..4 {
        let (k, b) = (xform(o, wk), xform(o, bk));
        let d = 8 - fy(b);
        if d > cut_max {
            continue;
        }
        let need = (fy(k) - (fy(b) - 2)).max(0);
        dirs.push((d + need, d, o));
    }
    dirs.sort();

    for &(_, _, o) in &dirs {
        let (k, r, b) = (xform(o, wk), xform(o, wr), xform(o, bk));
        if fy(k) > fy(b) - 2 {
            continue; // not behind the cut yet; handled in the second pass
        }
        let f = fy(b) - 1;
        // S3: cut directly behind the black king.  The test is whether the cut
        // square is safe, not whether it is two files clear: a cut the king
        // protects is perfectly good and is often available a move sooner.
        {
            let dest = mk(fx(r), f);
            let (lo, hi) = (fy(r).min(f), fy(r).max(f));
            let mut clear = dest != k && dest != b;
            for y in (lo + 1)..hi {
                let sq = mk(fx(r), y);
                if sq == k || sq == b {
                    clear = false;
                }
            }
            if clear && rook_safe(dest, b, k) && !stalemates(k, dest, b) {
                return Some((inv_xform(o, k), inv_xform(o, dest)));
            }
        }
        // S3b: rook not two files clear -> slide it clear along its own rank
        let mut slides = Vec::new();
        fence_slides(k, r, b, &mut slides);
        for &(_, d) in &slides {
            if (fx(d) - fx(b)).abs() >= 2 && !stalemates(k, d, b) {
                return Some((inv_xform(o, k), inv_xform(o, d)));
            }
        }
    }

    // second pass: no cut is ready, so walk the king behind the cheapest one
    for &(_, _, o) in &dirs {
        let (k, r, b) = (xform(o, wk), xform(o, wr), xform(o, bk));
        if fy(k) <= fy(b) - 2 {
            continue;
        }
        if let Some(m) = walk_behind(k, r, b) {
            return Some((inv_xform(o, m.0), inv_xform(o, m.1)));
        }
    }

    // last resort: a safe rook move that keeps everything legal
    let mut wm = Vec::new();
    white_moves(wk, wr, bk, &mut wm);
    for &(nk, nr) in &wm {
        if nk == wk && rook_safe(nr, bk, nk) && !stalemates(nk, nr, bk) {
            return Some((nk, nr));
        }
    }
    for &(nk, nr) in &wm {
        if rook_safe(nr, bk, nk) && !stalemates(nk, nr, bk) {
            return Some((nk, nr));
        }
    }
    None
}

/// CONVERT: we hold a cage that is too deep to finish inside fifty moves.
///
/// The deep cut is a shield — Black cannot cross it, so White's king can walk
/// on its own side without ever being shouldered.  Walk it to the far side of
/// the perpendicular cut, then slide the rook along the fence onto that line:
/// the result is a cage at most four lines deep, which the loop phase proves.
///
/// Normalised north frame: fence on rank `ry`, Black above it, king below it.
pub fn convert(wk: u8, wr: u8, bk: u8) -> Option<(u8, u8)> {
    let (rx, ry) = (fx(wr), fy(wr));
    let (bx, by) = (fx(bk), fy(bk));

    // rook attacked and undefended: hold the fence first
    if adjacent(wr, bk) && !adjacent(wr, wk) {
        let mut sl = Vec::new();
        fence_slides(wk, wr, bk, &mut sl);
        if let Some(&m) = sl.first() {
            return Some(m);
        }
    }

    // The shallow perpendicular cut is fixed by which half Black stands in.
    // Cut as tight as is SAFE, not as tight as possible: when Black hugs the
    // corner the tightest cut hangs, and a cut one line wider is still shallow.
    let east = bx >= 4;
    let cuts: Vec<i32> = if east {
        (3..=bx - 1).rev().collect() // cage = files above f, size 7-f <= 4
    } else {
        (bx + 1..=4).collect() // cage = files below f, size f <= 4
    };

    // A: king already past a cut -> install it by sliding along the fence
    for &f in &cuts {
        let king_ok = if east { fx(wk) < f } else { fx(wk) > f };
        if !king_ok || f == rx {
            continue;
        }
        let dest = mk(f, ry);
        let dir = if f > rx { 1 } else { -1 };
        let mut clear = dest != wk && dest != bk;
        let mut x = rx + dir;
        while x != f {
            let sq = mk(x, ry);
            if sq == wk || sq == bk {
                clear = false;
                break;
            }
            x += dir;
        }
        if clear && rook_safe(dest, bk, wk) && !stalemates(wk, dest, bk) {
            return Some((wk, dest));
        }
    }
    None
}


/// The whole method: setup until a cage exists, then the loop controller.
pub fn composed(wk: u8, wr: u8, bk: u8, c: Cfg, cage_max: i32, cut_max: i32) -> Option<(u8, u8)> {
    if c.quarter {
        return quarter(wk, wr, bk);
    }
    if c.daniel2 {
        // 44. Mate in one, ahead of everything — Daniel's rule, added
        // 2026-09-06, stated for the quarter method first and now made
        // general for this method too.  Several mates may be available; the
        // choice among them is counted but needs no rule, because every one
        // of them ends the game (Daniel, 2026-09-06: "any mate-in-one move
        // is our method" — the same reading already shipped for the quarter
        // method's own rule 1).  Placed here, at the entry to the WHOLE
        // daniel2 configuration, not inside daniel2() itself: composed()
        // can reach a move (the entry layer's rule 30, CAGE-NOW, among
        // others) without ever calling daniel2() for it, so a check buried
        // inside daniel2() can be silently bypassed — measured directly:
        // [FEN "5k2/8/5K2/8/8/8/8/3R4 w - - 0 1"] still took 9 white moves
        // with the check only inside daniel2(), because composed() never
        // reached that function for the first move at all.
        //
        // QMATE1H=0 removes it, to answer the separate question of whether
        // this method's OTHER rules still reach mate on their own: unlike
        // the quarter method (QMATE1=0 there converts 0.0000% — nothing
        // else in that method ever delivers the final move), this method
        // already reached its documented 175,168/175,168 with NO mate-in-one
        // rule at all, because rule 6 (Check) already produces the mate
        // itself whenever the black king is confined to the edge and the
        // kings stand in opposition. Adding this rule is expected to shorten
        // some games (it grabs a mate this method's other rules would
        // otherwise reach several moves later — 9 white moves without this
        // rule at the FEN above, 1 with it) without changing completeness.
        if std::env::var("QMATE1H").unwrap_or_default() != "0" {
            let mut wm = Vec::new();
            white_moves(wk, wr, bk, &mut wm);
            let mut bm = Vec::new();
            for &(nk, nr) in &wm {
                black_moves(nk, nr, bk, &mut bm);
                if bm.is_empty() && rook_hits(nr, bk, nk) {
                    return hr(44, Some((nk, nr)));
                }
            }
        }
        if c.edge_mate {
            // Daniel's edge mate is what you play when the ordinary move would
            // stalemate: try the ordinary rules first
            let mut c2 = c;
            c2.edge_mate = false;
            if c.mate_first {
                if let Some(m) = edge_mate(wk, wr, bk, true) {
                    return hr(24, Some(m));
                }
            }
            match composed(wk, wr, bk, c2, cage_max, cut_max) {
                Some((nk, nr)) if !stalemates(nk, nr, bk) => return Some((nk, nr)),
                other => {
                    if let Some(m) = edge_mate(wk, wr, bk, false) {
                        return hr(25, Some(m));
                    }
                    return hr(26, other);
                }
            }
        }
        // Daniel's own composition: any cage with our king outside -> the cage
        // manoeuvre; else from a corner make the smallest cage; else run the
        // rook to the far corner.
        let mut b2: Option<(i32, usize, usize)> = None;
        let mut depths: Vec<(i32, usize)> = Vec::new();
        for o in 0..4 {
            let (k, r, b) = (xform(o, wk), xform(o, wr), xform(o, bk));
            if fence_state(k, r, b) && fy(k) < fy(r) {
                // DANIEL'S KEYS, not the board's: on equal cage depth take the cage
                // that confines the black king between RANKS before the one between files
                // - "ranks before files on ties", which is already Daniel's rule in
                // the tightening step.  The orientation index remains only as a
                // last resort.  QORIENT=idx restores the old raw-index order,
                // which decided 2,240 choices by nothing.
                let is_file = if std::env::var("QORIENT").unwrap_or_default() == "idx" {
                    0
                } else {
                    (o >= 2) as usize
                };
                let sc = (depth(r), is_file, o);
                depths.push((depth(r), is_file));
                if b2.map_or(true, |x| sc < x) {
                    b2 = Some(sc);
                }
            }
        }
        // INSTRUMENTATION: the tie-break here is the orientation INDEX, which
        // is not a chess quantity - the same defect the entry rule had before
        // 2026-08-16.  Count how often it decides.
        if let Some(m) = depths.iter().min().copied() {
            htie(0, depths.iter().filter(|&&d| d == m).count());
        }
        if let Some((_, _, o)) = b2 {
            // tighten to a strictly smaller cage if one is safely available;
            // ranks before files when the number is equal
            if c.tighten {
                let cur = depth(xform(o, wr));
                if let Some((m, size, _)) = smallest_cage(wk, wr, bk) {
                    if size < cur {
                        htie(1, LAST_TIGHTEN_TIE.load(std::sync::atomic::Ordering::Relaxed));
                        return hr(27, Some(m));
                    }
                }
            }
            let (k, r, b) = (xform(o, wk), xform(o, wr), xform(o, bk));
            let (nk, nr) = daniel2(k, r, b, c)?;
            // no hr() here: daniel2 has already recorded which of its branches
            // decided, and wrapping would overwrite it with a generic label
            return Some((inv_xform(o, nk), inv_xform(o, nr)));
        }
        let (rx, ry) = (fx(wr), fy(wr));
        if c.cage_now {
            // "build the cage if possible, with our king outside" - before any
            // trip to the edge or the corner
            // QTRANSFER=0 removes the corner-transfer rule; QTRANSFER=after
            // keeps it but runs it AFTER cage-now, which is the priority
            // Daniel's later "build a cage first" instruction implies.  Both
            // were listed in the decision index with no control at all, so
            // there was no price to put beside them.  (Codex review 10, P1-9.)
            // RULED BY DANIEL, 2026-08-29: the corner-transfer rule is DELETED.
            // It ran before cage-now, so in 208 of its 220 positions it took a
            // corner trip when a cage was available - against Daniel's 2026-08-16
            // instruction to build the cage first - and removing it is very
            // slightly faster.  QTRANSFER=on restores it, QTRANSFER=after runs
            // it after cage-now (same outcome as deleting it).
            let qtransfer = std::env::var("QTRANSFER").unwrap_or_default();
            if qtransfer == "on"
                && adjacent(wr, bk) && !adjacent(wr, wk) && (rx == 0 || rx == 7) && (ry == 0 || ry == 7)
            {
                if let Some(m) = corner_to_corner(wk, wr, bk) {
                    return hr(29, Some(m));
                }
            }
            if let Some((m, _)) = corner_cage(wk, wr, bk) {
                return hr(30, Some(m));
            }
            if qtransfer == "after"
                && adjacent(wr, bk) && !adjacent(wr, wk) && (rx == 0 || rx == 7) && (ry == 0 || ry == 7)
            {
                if let Some(m) = corner_to_corner(wk, wr, bk) {
                    return hr(29, Some(m));
                }
            }
            // The LIVE entry4 call site.  It used to ignore c.entry4, which is
            // why turning the flag off appeared to change nothing - the flag
            // only controlled two call sites that cage_now had already made
            // unreachable.  It obeys the flag now, so the rule can be measured:
            // without it the method has NO MOVE in 4,944 positions.
            if !c.entry4 {
                return hr(31, None);
            }
            return hr(32, entry4(wk, wr, bk, c.manhattan, c.corner_first));
        }
        if (rx == 0 || rx == 7) && (ry == 0 || ry == 7) {
            if adjacent(wr, bk) && !adjacent(wr, wk) {
                if let Some(m) = corner_to_corner(wk, wr, bk) {
                    return hr(33, Some(m));
                }
            }
            if c.entry4 {
                if adjacent(wr, bk) && !adjacent(wr, wk) {
                    if let Some(m) = corner_to_corner(wk, wr, bk) {
                        return hr(34, Some(m));
                    }
                }
                if c.corner_before_cage {
                    // Daniel's literal order: a farther corner first, then cage
                    if let Some(m) = far_corner(wk, wr, bk, c.manhattan) {
                        return hr(35, Some(m));
                    }
                }
                if let Some((m, _)) = corner_cage(wk, wr, bk) {
                    return hr(36, Some(m));
                }
                return hr(37, entry4(wk, wr, bk, c.manhattan, c.corner_first));
            }
            if c.far_corner_first {
                if let Some(m) = far_corner(wk, wr, bk, c.manhattan) {
                    return hr(38, Some(m));
                }
                return hr(39, corner_cage(wk, wr, bk).map(|(m, _)| m));
            }
            if let Some((m, _)) = corner_cage(wk, wr, bk) {
                return hr(40, Some(m));
            }
            return hr(41, far_corner(wk, wr, bk, c.manhattan));
        }
        if c.entry4 {
            return hr(42, entry4(wk, wr, bk, c.manhattan, c.corner_first));
        }
        return hr(43, entry3(wk, wr, bk, c.other_corner));
    }
    let mut best: Option<(i32, usize)> = None;
    for o in 0..4 {
        let (k, r, b) = (xform(o, wk), xform(o, wr), xform(o, bk));
        if in_cage(k, r, b, cage_max) {
            let sc = (depth(r), o);
            if best.map_or(true, |x| sc < x) {
                best = Some(sc);
            }
        }
    }
    if let Some((d, o)) = best {
        let (k, r, b) = (xform(o, wk), xform(o, wr), xform(o, bk));
        let (nk, nr) = if d <= 4 {
            // even in a small cage, take a perpendicular re-cut that leaves a
            // strictly tighter one
            let tighter = if c.recut_tighter {
                convert(k, r, b).filter(|&(nk2, nr2)| {
                    (0..4).any(|o2| {
                        let (k2, r2, b2) =
                            (xform(o2, inv_xform(o, nk2)), xform(o2, inv_xform(o, nr2)), xform(o2, bk));
                        in_cage(k2, r2, b2, 4) && depth(r2) < d
                    })
                })
            } else {
                None
            };
            match tighter {
                Some(m) => m,
                None => controller(k, r, b, c)?,
            }
        } else {
            // deep cage: re-cut into a small one if that is safely available,
            // otherwise keep driving with the proved controller
            match convert(k, r, b) {
                Some(m) => m,
                None => controller(k, r, b, c)?,
            }
        };
        return Some((inv_xform(o, nk), inv_xform(o, nr))); // inner call sets the id
    }
    setup(wk, wr, bk, cut_max)
}

/// Exhaustive audit of the composed deterministic method over all of KRK.
pub fn full_solve(c: Cfg, cage_max: i32, cut_max: i32) -> (Vec<i32>, Vec<Why>, Vec<bool>) {
    let mut val = vec![UNKNOWN; NPOS];
    let mut why = vec![Why::Ok; NPOS];
    let mut mv = vec![u16::MAX; NPOS];
    let mut live = vec![false; NPOS];
    let mut bm = Vec::with_capacity(8);
    let mut legal = Vec::with_capacity(32);

    for i in 0..NPOS {
        let (wk, wr, bk) = unidx(i);
        if !legal_wtm(wk, wr, bk) {
            continue;
        }
        live[i] = true;
        match composed(wk, wr, bk, c, cage_max, cut_max) {
            None => {
                val[i] = FAIL;
                why[i] = Why::NoMove;
            }
            Some((nk, nr)) => {
                // The proof must not trust the thing it is proving: check that
                // the controller's output is a legal White move in THIS
                // position before using it.  Without this a non-adjacent king
                // step or a rook move through a blocker could contribute to a
                // reported universal proof.  (Codex review 6, P1.)
                white_moves(wk, wr, bk, &mut legal);
                if !legal.contains(&(nk, nr)) {
                    val[i] = FAIL;
                    why[i] = Why::NoMove;
                    ILLEGAL_OUTPUT.fetch_add(1, std::sync::atomic::Ordering::Relaxed);
                    continue;
                }
                mv[i] = (nk as u16) | ((nr as u16) << 8);
                black_moves(nk, nr, bk, &mut bm);
                if bm.is_empty() {
                    if rook_hits(nr, bk, nk) {
                        val[i] = 1;
                    } else {
                        val[i] = FAIL;
                        why[i] = Why::Stalemate;
                    }
                } else if bm.iter().any(|&(_, cap)| cap) {
                    val[i] = FAIL;
                    why[i] = Why::RookLost;
                }
            }
        }
    }
    loop {
        let mut changed = false;
        for i in 0..NPOS {
            if !live[i] || val[i] != UNKNOWN {
                continue;
            }
            let (_, _, bk) = unidx(i);
            let m = mv[i];
            let (nk, nr) = ((m & 0xff) as u8, (m >> 8) as u8);
            black_moves(nk, nr, bk, &mut bm);
            let (mut worst, mut all, mut bad) = (0, true, false);
            for &(d, _) in &bm {
                let v = val[idx(nk, nr, d)];
                if v == FAIL {
                    bad = true;
                    break;
                }
                if v == UNKNOWN {
                    all = false;
                    break;
                }
                worst = worst.max(v);
            }
            if bad {
                val[i] = FAIL;
                why[i] = Why::Loop;
                changed = true;
            } else if all {
                val[i] = worst + 1;
                changed = true;
            }
        }
        if !changed {
            break;
        }
    }
    for i in 0..NPOS {
        if live[i] && val[i] == UNKNOWN {
            val[i] = FAIL;
            why[i] = Why::Loop;
        }
    }
    (val, why, live)
}

/// Dump every failing position as a FEN, for classification.
/// Every legal White-to-move position, and the move the quarter method plays.
pub fn allmoves_mode(c: Cfg, cage_max: i32, cut_max: i32) {
    for i in 0..NPOS {
        let (wk, wr, bk) = unidx(i);
        if !legal_wtm(wk, wr, bk) {
            continue;
        }
        match composed(wk, wr, bk, c, cage_max, cut_max) {
            Some((nk, nr)) => {
                // the same membership check full_solve() makes: a serialised
                // action map must not carry an illegal move either.
                // (Codex review 7, P2.)
                let mut legal = Vec::new();
                white_moves(wk, wr, bk, &mut legal);
                if !legal.contains(&(nk, nr)) {
                    println!("{i} ILLEGAL");
                    continue;
                }
                if nk != wk {
                    println!("{} {}{}", i, name(wk), name(nk));
                } else {
                    println!("{} {}{}", i, name(wr), name(nr));
                }
            }
            None => println!("{i} NONE"),
        }
    }
}

pub fn failfens_mode(c: Cfg, cage_max: i32, cut_max: i32) {
    let (val, _why, live) = full_solve(c, cage_max, cut_max);
    for i in 0..NPOS {
        if live[i] && val[i] < 0 {
            let (wk, wr, bk) = unidx(i);
            println!("{}", fen(wk, wr, bk, true));
        }
    }
}

pub fn full_audit(c: Cfg, cage_max: i32, cut_max: i32) {
    let (val, why, live) = full_solve(c, cage_max, cut_max);
    let (mut tot, mut ok, mut worst, mut worst_i) = (0usize, 0usize, 0, 0usize);
    let mut kinds = [0usize; 6];
    let mut samples = Vec::new();
    for i in 0..NPOS {
        if !live[i] {
            continue;
        }
        tot += 1;
        if val[i] >= 0 {
            ok += 1;
            if val[i] > worst {
                worst = val[i];
                worst_i = i;
            }
        } else {
            let k = match why[i] {
                Why::NoMove => 1,
                Why::Stalemate => 2,
                Why::RookLost => 3,
                Why::LeftFence => 4,
                _ => 5,
            };
            kinds[k] += 1;
            if samples.len() < 8 {
                samples.push(i);
            }
        }
    }
    let sf = PASS_FIRES.load(std::sync::atomic::Ordering::Relaxed);
    if sf > 0 {
        println!(
            "  cage waiting move chosen {} times from 2+ candidates; UNDETERMINED in {}",
            sf,
            PASS_TIES.load(std::sync::atomic::Ordering::Relaxed)
        );
    }
    let pf = PICK_FIRES.load(std::sync::atomic::Ordering::Relaxed);
    if pf > 0 {
        println!(
            "  entry rook choice made {} times; furthest-then-nearest-the-centre was NOT unique in {}",
            pf,
            PICK_TIES.load(std::sync::atomic::Ordering::Relaxed)
        );
    }
    {
        use std::sync::atomic::Ordering::Relaxed;
        let sd = SHRINK_DECISIONS.load(Relaxed);
        if sd > 0 {
            println!("  shrink: {sd} consultations; the size key (SHRINK-SMALLEST-CAGE-ORDER, claimed-not-established) narrows the candidate set in {}, and separates candidates the ratified tie-break would leave tied in {}",
                     SHRINK_NARROWS.load(Relaxed), SHRINK_SEPARATES.load(Relaxed));
        }
    }
    let cd = CLOSE_DECISIONS.load(std::sync::atomic::Ordering::Relaxed);
    if cd > 0 {
        println!(
            "  close-in: {} consultations, Manhattan separates the Chebyshev-tied \
candidates in {}, no opposition candidate at all in {}",
            cd,
            CLOSE_MANH_DECIDES.load(std::sync::atomic::Ordering::Relaxed),
            CLOSE_NO_OPP.load(std::sync::atomic::Ordering::Relaxed)
        );
    }
    for s in 0..QN {
        let f = QFIRES[s].load(std::sync::atomic::Ordering::Relaxed);
        if f > 0 {
            // "consulted", not "chosen": qbest counts whenever the rule has a
            // candidate, and a rule can be consulted and then fall through -
            // close-in does, 56 times, when the waiting move ends up deciding.
            // The totals therefore exceed the position count; the authority on
            // what DECIDED each position is `qrule`, whose census sums to
            // exactly 175,168.  (Codex review 2, P2.)
            println!(
                "  quarter rule {:<34} consulted {:>7} times, NOT unique in {:>6}",
                QNAMES[s],
                f,
                QTIES[s].load(std::sync::atomic::Ordering::Relaxed)
            );
        }
    }
    for s in 0..HN {
        let f = HFIRES[s].load(std::sync::atomic::Ordering::Relaxed);
        if f > 0 {
            println!(
                "  half-board {:<38} consulted {:>7} times, NOT unique in {:>6}",
                HNAMES[s],
                f,
                HTIES[s].load(std::sync::atomic::Ordering::Relaxed)
            );
        }
    }
    let fires = APPROACH_FIRES.load(std::sync::atomic::Ordering::Relaxed);
    if fires > 0 {
        println!(
            "  approach rule fired {} times; the lowest-Manhattan square was NOT unique in {}",
            fires,
            APPROACH_TIES.load(std::sync::atomic::Ordering::Relaxed)
        );
    }
    let illegal = ILLEGAL_OUTPUT.load(std::sync::atomic::Ordering::Relaxed);
    println!("  controller outputs checked for legality; illegal = {illegal}");
    {
        use std::sync::atomic::Ordering::Relaxed;
        let n = PRED_CONSULT.load(Relaxed);
        if n > 0 {
            println!("  fence predicates over {n} consultations: Evade {}, q6 {}, Check {}; overlaps Evade&Check {}, Evade&q6 {}, q6&Check {}",
                     PRED_EVADE.load(Relaxed), PRED_Q6.load(Relaxed), PRED_CHECK.load(Relaxed),
                     PRED_EV_CH.load(Relaxed), PRED_EV_Q6.load(Relaxed), PRED_Q6_CH.load(Relaxed));
        }
        let (a, b, c2) = (Q6_CLEAR_SAFE.load(Relaxed), Q6_BLOCKED.load(Relaxed), Q6_ATTACKED.load(Relaxed));
        if a + b + c2 > 0 {
            println!("  q6 consultations {}: premise MET (advance square attacked) {c2}, path blocked {b}, premise NOT met (advance clear and safe -> q6 declines) {a}", a + b + c2);
        }
    }
    let sn = SETUPNEAR_DECISIONS.load(std::sync::atomic::Ordering::Relaxed);
    if sn > 0 {
        println!("  setup: {sn} direct-setup decisions; the nearest-the-rook key (SETUP-NEAR-ROOK-TIEBREAK, claimed-not-established) separates Daniel's tied candidates in {}",
                 SETUPNEAR_SEPARATES.load(std::sync::atomic::Ordering::Relaxed));
    }
    let cn = CAGENOW_DECISIONS.load(std::sync::atomic::Ordering::Relaxed);
    if cn > 0 {
        use std::sync::atomic::Ordering::Relaxed;
        println!("  cage-now: {cn} decisions; destination defended by our king in {}, undefended in {}, undefended although a defended candidate was on offer in {}",
                 CAGENOW_DEFENDED.load(Relaxed), CAGENOW_UNDEFENDED.load(Relaxed),
                 CAGENOW_MISSED.load(Relaxed));
    }
    let both = CHECK_EVADE_BOTH.load(std::sync::atomic::Ordering::Relaxed);
    if both > 0 {
        let unsafe_n = CHECK_EVADE_UNSAFE.load(std::sync::atomic::Ordering::Relaxed);
        println!("  Evade and Check both apply in {both} consultations; a Check-first order would propose an unplayable Check in {unsafe_n}");
    }
    println!(
        "FULL METHOD  positions={tot} mated={ok} ({:.4}%) failed={}",
        100.0 * ok as f64 / tot as f64,
        tot - ok
    );
    println!(
        "  failures: no-move={} stalemate={} rook-lost={} loop={}",
        kinds[1], kinds[2], kinds[3], kinds[5]
    );
    let (wk, wr, bk) = unidx(worst_i);
    let mut over = 0usize;
    let mut hist = [0usize; 8];
    for i in 0..NPOS {
        if live[i] && val[i] >= 0 {
            if val[i] > 50 {
                over += 1;
            }
            hist[((val[i] as usize) / 10).min(7)] += 1;
        }
    }
    println!(
        "  length histogram (white moves) 0-9:{} 10-19:{} 20-29:{} 30-39:{} \
40-49:{} 50-59:{} 60-69:{} 70+:{}",
        hist[0], hist[1], hist[2], hist[3], hist[4], hist[5], hist[6], hist[7]
    );
    let sum: i64 = (0..NPOS).filter(|&i| live[i] && val[i] >= 0).map(|i| val[i] as i64).sum();
    println!(
        "  positions needing more than 50 white moves = {over} ({:.4}%)   mean = {:.3} moves",
        100.0 * over as f64 / tot as f64,
        sum as f64 / ok as f64
    );
    println!(
        "  worst case = {worst} white moves  ({})  fifty-move rule: {}",
        fen(wk, wr, bk, true),
        if worst <= 50 { "SATISFIED" } else { "BROKEN" }
    );
    for &i in samples.iter() {
        let (wk, wr, bk) = unidx(i);
        println!("  fail {:?} {}", why[i], fen(wk, wr, bk, true));
    }
}

/// Emit complete games for independent replay: the hardest positions plus a
/// spread sample, each played against the defence that holds out longest.
/// Play the method from FENs on stdin against the defence that holds out
/// longest, so any position Daniel names can be turned into a PGN directly.
pub fn game_mode(c: Cfg, cage_max: i32, cut_max: i32) {
    use std::io::BufRead;
    let (val, _, live) = full_solve(c, cage_max, cut_max);
    let mut bm = Vec::new();
    for line in std::io::stdin().lock().lines() {
        let Ok(line) = line else { break };
        let line = line.trim();
        if line.is_empty() {
            continue;
        }
        // the same strict contract as `qrule`: `game` used to parse the
        // placement alone and answer for a normalised position.
        // (Codex review 9, P2-15.)
        let (mut wk, mut wr, mut bk) = match strict_record(line) {
            Ok(t) => t,
            Err(_) => {
                println!("GAME -1 {line}");
                println!("BADFEN");
                println!("END");
                continue;
            }
        };
        let i = idx(wk, wr, bk);
        let v = if live[i] { val[i] } else { -1 };
        println!("GAME {} {}", v, fen(wk, wr, bk, true));
        for _ in 0..200 {
            let Some((nk, nr)) = composed(wk, wr, bk, c, cage_max, cut_max) else {
                println!("NOMOVE");
                break;
            };
            if nk != wk {
                println!("M {}{}", name(wk), name(nk));
            } else {
                println!("M {}{}", name(wr), name(nr));
            }
            black_moves(nk, nr, bk, &mut bm);
            if bm.is_empty() {
                break;
            }
            let mut pick = bm[0].0;
            let mut best = -1;
            for &(d, _) in &bm {
                let v = val[idx(nk, nr, d)];
                let v = if v < 0 { 1 << 29 } else { v };
                if v > best {
                    best = v;
                    pick = d;
                }
            }
            println!("M {}{}", name(bk), name(pick));
            wk = nk;
            wr = nr;
            bk = pick;
        }
        println!("END");
    }
}

/// Why is the quarter method slower on average?  Solve both and compare
/// position by position.
pub fn cmpmean_mode(cage_max: i32, cut_max: i32) {
    let mut q = daniel_cfg();
    q.quarter = true;
    let (vq, _, lq) = full_solve(q, cage_max, cut_max);
    let (vh, _, lh) = full_solve(daniel_cfg(), cage_max, cut_max);
    let (mut n, mut sq, mut sh) = (0usize, 0i64, 0i64);
    let (mut qfast, mut hfast, mut same) = (0usize, 0usize, 0usize);
    let mut worst: Vec<(i32, usize)> = Vec::new();
    // how the gap depends on how far apart the pieces start
    let mut by_start: Vec<(i64, i64, usize)> = vec![(0, 0, 0); 9];
    for i in 0..NPOS {
        if !(lq[i] && lh[i] && vq[i] >= 0 && vh[i] >= 0) {
            continue;
        }
        let (wk, wr, bk) = unidx(i);
        n += 1;
        sq += vq[i] as i64;
        sh += vh[i] as i64;
        match vq[i].cmp(&vh[i]) {
            std::cmp::Ordering::Less => qfast += 1,
            std::cmp::Ordering::Greater => hfast += 1,
            _ => same += 1,
        }
        worst.push((vh[i] - vq[i], i));
        // bucket by how far the rook starts from our king
        let d = ((fx(wr) - fx(wk)).abs().max((fy(wr) - fy(wk)).abs())) as usize;
        by_start[d].0 += vq[i] as i64;
        by_start[d].1 += vh[i] as i64;
        by_start[d].2 += 1;
        let _ = bk;
    }
    println!("positions both mate: {n}");
    println!("  quarter mean {:.3}   half-board mean {:.3}   gap {:+.3}",
             sq as f64 / n as f64, sh as f64 / n as f64,
             (sq - sh) as f64 / n as f64);
    println!("  quarter faster {qfast}   half-board faster {hfast}   equal {same}");
    println!();
    println!("mean by starting rook-to-our-king distance (the quarter method must");
    println!("first walk the rook to the king before it can do anything):");
    println!("   dist   positions   quarter   half-board      gap");
    for (d, &(a, b, c)) in by_start.iter().enumerate() {
        if c == 0 {
            continue;
        }
        println!("   {:4} {:11} {:9.2} {:12.2} {:8.2}",
                 d, c, a as f64 / c as f64, b as f64 / c as f64,
                 (a - b) as f64 / c as f64);
    }
    worst.sort();
    println!();
    println!("where the quarter method loses most (half-board value minus quarter):");
    for &(g, i) in worst.iter().take(6) {
        let (wk, wr, bk) = unidx(i);
        println!("   quarter {:2}  half-board {:2}  gap {:+3}   {}",
                 vq[i], vh[i], -g, fen(wk, wr, bk, true));
    }
    println!();
    println!("...and with the setup excluded (rook already beside the king, and");
    println!("he is already down to 8 squares or fewer, so only the endgame is left):");
    let mut late: Vec<(i32, usize)> = worst
        .iter()
        .filter(|&&(_, i)| {
            let (wk, wr, bk) = unidx(i);
            adjacent(wk, wr) && free_region(wk, wr, bk) <= 8
        })
        .cloned()
        .collect();
    late.sort();
    for &(g, i) in late.iter().take(6) {
        let (wk, wr, bk) = unidx(i);
        println!("   quarter {:2}  half-board {:2}  gap {:+3}   {}",
                 vq[i], vh[i], -g, fen(wk, wr, bk, true));
    }
}

/// How big is the region the black king can still walk around in?  Flood fill from
/// Daniel's square over squares neither attacked by the rook nor next to our king.
/// Method-neutral: it says nothing about boxes, fences or cages, so it measures
/// both methods on the same footing.
pub fn free_region(wk: u8, wr: u8, bk: u8) -> usize {
    let ok = |s: u8| -> bool {
        s != wr && s != wk && !adjacent(s, wk) && !rook_hits(wr, s, wk)
    };
    let mut seen = [false; 64];
    let mut stack = vec![bk];
    seen[bk as usize] = true;
    let mut n = 0usize;
    while let Some(s) = stack.pop() {
        n += 1;
        for dy in -1..=1i32 {
            for dx in -1..=1i32 {
                if dx == 0 && dy == 0 {
                    continue;
                }
                let (x, y) = (fx(s) + dx, fy(s) + dy);
                if !on(x, y) {
                    continue;
                }
                let t = mk(x, y);
                if !seen[t as usize] && ok(t) {
                    seen[t as usize] = true;
                    stack.push(t);
                }
            }
        }
    }
    n
}

/// Where does each method actually spend its moves?  Walk the longest defence
/// from every legal position and tally White moves by how confined he already
/// is at the time of the move.
pub fn phases_mode(cage_max: i32, cut_max: i32) {
    let mut q = daniel_cfg();
    q.quarter = true;
    for (label, c) in [("quarter", q), ("half-board", daniel_cfg())] {
        let (val, _, live) = full_solve(c, cage_max, cut_max);
        // buckets by free region: 1-2, 3-4, 5-8, 9-16, 17-32, 33+
        let mut tally = [0u64; 6];
        let mut games = 0u64;
        let mut bm = Vec::new();
        for i in 0..NPOS {
            if !live[i] || val[i] < 0 {
                continue;
            }
            games += 1;
            let (mut wk, mut wr, mut bk) = unidx(i);
            for _ in 0..200 {
                let r = free_region(wk, wr, bk);
                let b = match r {
                    0..=2 => 0,
                    3..=4 => 1,
                    5..=8 => 2,
                    9..=16 => 3,
                    17..=32 => 4,
                    _ => 5,
                };
                let Some((nk, nr)) = composed(wk, wr, bk, c, cage_max, cut_max) else {
                    break;
                };
                tally[b] += 1;
                black_moves(nk, nr, bk, &mut bm);
                if bm.is_empty() {
                    break;
                }
                let mut pick = bm[0].0;
                let mut best = -1;
                for &(d, _) in &bm {
                    let v = val[idx(nk, nr, d)];
                    let v = if v < 0 { 1 << 29 } else { v };
                    if v > best {
                        best = v;
                        pick = d;
                    }
                }
                wk = nk;
                wr = nr;
                bk = pick;
            }
        }
        let tot: u64 = tally.iter().sum();
        println!("{label}: {games} games, {tot} white moves, mean {:.3}",
                 tot as f64 / games as f64);
        let names = ["1-2", "3-4", "5-8", "9-16", "17-32", "33+"];
        for (k, n) in names.iter().zip(tally.iter()) {
            println!("   squares he can still reach {:>6}: {:>9} moves  {:5.2} per game",
                     k, n, *n as f64 / games as f64);
        }
        println!();
    }
}

/// The positions whose games grind longest with the black king already down to a few
/// squares - the "stupid mater at the end".
pub fn grind_mode(c: Cfg, cage_max: i32, cut_max: i32, top: usize) {
    let (val, _, live) = full_solve(c, cage_max, cut_max);
    let mut worst: Vec<(usize, usize, usize)> = Vec::new(); // (grind, total, i)
    let mut bm = Vec::new();
    for i in 0..NPOS {
        if !live[i] || val[i] < 0 {
            continue;
        }
        let (mut wk, mut wr, mut bk) = unidx(i);
        let (mut grind, mut total) = (0usize, 0usize);
        for _ in 0..200 {
            let r = free_region(wk, wr, bk);
            let Some((nk, nr)) = composed(wk, wr, bk, c, cage_max, cut_max) else {
                break;
            };
            total += 1;
            if r <= 4 {
                grind += 1;
            }
            black_moves(nk, nr, bk, &mut bm);
            if bm.is_empty() {
                break;
            }
            let mut pick = bm[0].0;
            let mut best = -1;
            for &(d, _) in &bm {
                let v = val[idx(nk, nr, d)];
                let v = if v < 0 { 1 << 29 } else { v };
                if v > best {
                    best = v;
                    pick = d;
                }
            }
            wk = nk;
            wr = nr;
            bk = pick;
        }
        worst.push((grind, total, i));
    }
    worst.sort_by_key(|&(g, t, _)| (std::cmp::Reverse(g), std::cmp::Reverse(t)));
    for &(g, t, i) in worst.iter().take(top) {
        let (wk, wr, bk) = unidx(i);
        println!("{} moves of {} with the black king on 4 squares or fewer   {}",
                 g, t, fen(wk, wr, bk, true));
    }
}

/// Does standing away from the rook let the black king harass it?  Walk every
/// position against the defence that holds out longest and count how often the
/// black king ends up attacking the rook, and how many moves are rook moves.
pub fn rookattack_mode(c: Cfg, cage_max: i32, cut_max: i32) {
    let (val, _, live) = full_solve(c, cage_max, cut_max);
    let (mut games, mut wmoves, mut attacked, mut rookmoves, mut unguarded) =
        (0u64, 0u64, 0u64, 0u64, 0u64);
    let (mut direct, mut distant) = (0u64, 0u64);
    let mut bm = Vec::new();
    for i in 0..NPOS {
        if !live[i] || val[i] < 0 {
            continue;
        }
        games += 1;
        let (mut wk, mut wr, mut bk) = unidx(i);
        for _ in 0..200 {
            {
                let (dx, dy) = ((fx(wk) - fx(bk)).abs(), (fy(wk) - fy(bk)).abs());
                if (dx == 0 && dy == 2) || (dy == 0 && dx == 2) {
                    direct += 1;
                } else if (dx == 0 && dy % 2 == 0 && dy > 2)
                    || (dy == 0 && dx % 2 == 0 && dx > 2)
                {
                    distant += 1;
                }
            }
            if adjacent(bk, wr) {
                attacked += 1;
                if !adjacent(wk, wr) {
                    unguarded += 1;
                }
            }
            let Some((nk, nr)) = composed(wk, wr, bk, c, cage_max, cut_max) else { break };
            wmoves += 1;
            if nk == wk {
                rookmoves += 1;
            }
            black_moves(nk, nr, bk, &mut bm);
            if bm.is_empty() {
                break;
            }
            let mut pick = bm[0].0;
            let mut best = -1;
            for &(d, _) in &bm {
                let v = val[idx(nk, nr, d)];
                let v = if v < 0 { 1 << 29 } else { v };
                if v > best { best = v; pick = d; }
            }
            wk = nk; wr = nr; bk = pick;
        }
    }
    println!(
        "games {games}  white moves {wmoves} ({:.3}/game)  rook moves {rookmoves} ({:.1}%)  \
black king attacking the rook {attacked} ({:.3}/game)  of those unguarded {unguarded}",
        wmoves as f64 / games as f64,
        100.0 * rookmoves as f64 / wmoves as f64,
        attacked as f64 / games as f64,
    );
    println!(
        "  kings in DIRECT opposition {} times ({:.3}/game); in DISTANT opposition {} ({:.3}/game)",
        direct, direct as f64 / games as f64, distant, distant as f64 / games as f64
    );
}

pub fn validate(c: Cfg, cage_max: i32, cut_max: i32, n: usize) {
    let (val, _, live) = full_solve(c, cage_max, cut_max);
    // Sample every live position, FAILURES INCLUDED.  The old version filtered
    // to val[i] >= 0, so it could not reveal a failed root: the 1.68% default
    // controller still emitted 400 clean games while hiding 172,228 failures.
    // (Codex review 1, P1.)  Half the sample is a uniform stride over the whole
    // legal set, half is the longest games, so it is both representative and
    // stress-biased, and the two halves are reported separately.
    let all: Vec<usize> = (0..NPOS).filter(|&i| live[i]).collect();
    let mut picks: Vec<usize> = Vec::new();
    let stride = (all.len() / (n / 2).max(1)).max(1);
    for k in (0..all.len()).step_by(stride).take(n / 2) {
        picks.push(all[k]);
    }
    let uniform = picks.len();
    // Failures first, then the longest games.  Before 2026-08-17 this was
    // sorted by -val alone, and since FAIL is negative a failing position
    // sorted BEHIND every mate - so the "stress" half could never contain one,
    // and a method with thousands of exhaustive failures produced 400 clean
    // games.  (Codex review 2, P1.)
    let mut ranked: Vec<(i32, i32, usize)> = all
        .iter()
        .map(|&i| (if val[i] < 0 { 0 } else { 1 }, -val[i], i))
        .collect();
    ranked.sort();
    // Skip anything the uniform half already took: appending blindly produced
    // 400 games with 399 distinct starts under QSETUP=40, and the validator
    // accepted it.  (Codex review 3, P1.)
    let taken: std::collections::HashSet<usize> = picks.iter().copied().collect();
    for &(_, _, i) in ranked.iter().filter(|&&(_, _, i)| !taken.contains(&i)) {
        if picks.len() >= n {
            break;
        }
        picks.push(i);
    }
    let mut distinct = picks.clone();
    distinct.sort_unstable();
    distinct.dedup();
    eprintln!(
        "validate: {} games, {} distinct starts ({} uniform over all {} legal \
positions, {} longest); failures in the sample: {}",
        picks.len(),
        distinct.len(),
        uniform,
        all.len(),
        picks.len() - uniform,
        picks.iter().filter(|&&i| val[i] < 0).count()
    );
    let mut bm = Vec::new();
    for &i in &picks {
        let (mut wk, mut wr, mut bk) = unidx(i);
        println!("GAME {} {}", val[i], fen(wk, wr, bk, true));
        for _ in 0..200 {
            let Some((nk, nr)) = composed(wk, wr, bk, c, cage_max, cut_max) else {
                println!("NOMOVE");
                break;
            };
            if nk != wk {
                println!("M {}{}", name(wk), name(nk));
            } else {
                println!("M {}{}", name(wr), name(nr));
            }
            black_moves(nk, nr, bk, &mut bm);
            if bm.is_empty() {
                break;
            }
            let mut pick = bm[0].0;
            let mut best = -1;
            for &(d, _) in &bm {
                let v = val[idx(nk, nr, d)];
                let v = if v < 0 { 1 << 29 } else { v };
                if v > best {
                    best = v;
                    pick = d;
                }
            }
            println!("M {}{}", name(bk), name(pick));
            wk = nk;
            wr = nr;
            bk = pick;
        }
        println!("END");
    }
}

/// Score FENs from stdin against the exact KRK tablebase computed here.
/// Prints plies-to-mate for the side to move, and for White-to-move positions
/// the best plies achievable, so a supplied move can be judged.
pub fn dtm_mode() {
    let (wtm, btm) = optimal_dtm();
    let mut input = String::new();
    std::io::Read::read_to_string(&mut std::io::stdin(), &mut input).unwrap();
    let mut wm = Vec::new();
    for line in input.lines() {
        let line = line.trim();
        if line.is_empty() {
            continue;
        }
        let Some((wk, wr, bk)) = parse_fen(line) else {
            println!("PARSE_FAIL");
            continue;
        };
        let white_to_move = line.split_whitespace().nth(1) == Some("w");
        if white_to_move {
            if !legal_wtm(wk, wr, bk) {
                println!("ILLEGAL");
                continue;
            }
            let i = idx(wk, wr, bk);
            white_moves(wk, wr, bk, &mut wm);
            let mut best = i32::MAX;
            for &(nk, nr) in &wm {
                let v = btm[idx(nk, nr, bk)];
                if v >= 0 {
                    best = best.min(v as i32 + 1);
                }
            }
            println!("W {} {}", wtm[i], best);
        } else {
            if !legal_btm(wk, wr, bk) {
                println!("ILLEGAL");
                continue;
            }
            let i = idx(wk, wr, bk);
            // is the rook capturable right now?
            let mut bm = Vec::new();
            black_moves(wk, wr, bk, &mut bm);
            let hangs = bm.iter().any(|&(_, cap)| cap);
            println!("B {} {}", btm[i], if hangs { "HANGS" } else { "safe" });
        }
    }
}

/// Daniel's entry procedure, dictated 2026-08-10:
///   * one of the rook's lines is always completely free;
///   * run the rook down that free line to the edge square farthest from the
///     black king;
///   * then along the edge into the corner farthest from the black king,
///     moving your own king out of that corner first if it is sitting there;
///   * then build the cage.
pub fn entry3(wk: u8, wr: u8, bk: u8, other_corner_ok: bool) -> Option<(u8, u8)> {
    let corner_of = |x: i32, y: i32| -> bool { (x == 0 || x == 7) && (y == 0 || y == 7) };
    let (rx, ry) = (fx(wr), fy(wr));
    let (bx, by) = (fx(bk), fy(bk));
    let safe_after = |nk: u8, nr: u8| -> bool { rook_safe(nr, bk, nk) && !stalemates(nk, nr, bk) };

    // already in a corner: nothing prescribed here, the cage step takes over
    if corner_of(rx, ry) {
        return None;
    }

    let file_free = fx(wk) != rx && bx != rx;
    let rank_free = fy(wk) != ry && by != ry;

    // on an edge already -> go to the far corner along that edge
    let on_file_edge = ry == 0 || ry == 7; // rook sits on rank 1 or 8
    let on_rank_edge = rx == 0 || rx == 7;
    if on_file_edge || on_rank_edge {
        let mut opts: Vec<(i32, i32)> = if on_file_edge {
            vec![(if bx >= 4 { 0 } else { 7 }, ry), (if bx >= 4 { 7 } else { 0 }, ry)]
        } else {
            vec![(rx, if by >= 4 { 0 } else { 7 }), (rx, if by >= 4 { 7 } else { 0 })]
        };
        if !other_corner_ok {
            opts.truncate(1);
        }
        for (cx, cy) in opts {
        let dest = mk(cx, cy);
        if dest == wk {
            // "if Daniel's own king is in that corner, first he moves out"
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
                    if d == wr || d == bk || adjacent(d, bk) || corner_of(x, y) {
                        continue;
                    }
                    if safe_after(d, wr) {
                        return Some((d, wr));
                    }
                }
            }
            return None;
        }
        let dir = if cx != rx { (cx - rx).signum() } else { 0 };
        let vdir = if cy != ry { (cy - ry).signum() } else { 0 };
        let (mut x, mut y) = (rx + dir, ry + vdir);
        let mut blocked = false;
        while (x, y) != (cx, cy) {
            let sq = mk(x, y);
            if sq == wk || sq == bk {
                blocked = true;
                break;
            }
            x += dir;
            y += vdir;
        }
        if blocked {
            continue;
        }
        if safe_after(wk, dest) {
            return Some((wk, dest));
        }
        }
        return None;
    }

    // not on an edge -> run down a free line to its far edge square
    for use_file in [file_free, rank_free] {
        if !use_file {
            continue;
        }
        let dest = if use_file == file_free && file_free {
            mk(rx, if by >= 4 { 0 } else { 7 })
        } else {
            mk(if bx >= 4 { 0 } else { 7 }, ry)
        };
        if safe_after(wk, dest) {
            return Some((wk, dest));
        }
    }
    if rank_free {
        let dest = mk(if bx >= 4 { 0 } else { 7 }, ry);
        if safe_after(wk, dest) {
            return Some((wk, dest));
        }
    }
    None
}

/// Rook already in a corner and attacked by the black king: move it into
/// another corner.  Either of the two reachable ones; if our king blocks one,
/// take the other.
pub fn corner_to_corner(wk: u8, wr: u8, bk: u8) -> Option<(u8, u8)> {
    let (rx, ry) = (fx(wr), fy(wr));
    if !((rx == 0 || rx == 7) && (ry == 0 || ry == 7)) {
        return None;
    }
    // The two corners the rook can reach along its own lines.  Collect the ones
    // it can actually reach and land on safely FIRST, then choose: counting
    // ties over both targets regardless of whether they are legal reported a
    // tie every single time.  (Codex review 2 found the choice unruled; the
    // first instrument for it was wrong in the other direction.)
    let mut valid: Vec<u8> = Vec::new();
    for t in [mk(rx, 7 - ry), mk(7 - rx, ry)] {
        let (tx, ty) = (fx(t), fy(t));
        let (dx, dy) = ((tx - rx).signum(), (ty - ry).signum());
        let (mut x, mut y) = (rx + dx, ry + dy);
        let mut clear = true;
        while (x, y) != (tx, ty) {
            let sq = mk(x, y);
            if sq == wk || sq == bk {
                clear = false;
                break;
            }
            x += dx;
            y += dy;
        }
        if !clear || t == wk || t == bk {
            continue;
        }
        if rook_safe(t, bk, wk) && !stalemates(wk, t, bk) {
            valid.push(t);
        }
    }
    if valid.is_empty() {
        return None;
    }
    // DELETED BY DANIEL, 2026-08-29, together with the corner-transfer rule
    // this choice point belonged to.  It chose WHICH corner to run to, and
    // with the transfer rule gone the choice never arises: the control that
    // measured it changed 180 actions before that ruling and 0 after.  The
    // remaining order is the generator's, which is now reachable only through
    // QTRANSFER=on.
    htie(5, valid.len());
    Some((wk, valid[0]))
}

pub fn far_corner(wk: u8, wr: u8, bk: u8, manhattan: bool) -> Option<(u8, u8)> {
    let (rx, ry) = (fx(wr), fy(wr));
    if !((rx == 0 || rx == 7) && (ry == 0 || ry == 7)) {
        return None;
    }
    let dist = |s: u8| -> i32 {
        let (dx, dy) = ((fx(s) - fx(bk)).abs(), (fy(s) - fy(bk)).abs());
        if manhattan { dx + dy } else { dx.max(dy) }
    };
    let here = dist(wr);
    let mut best: Option<(i32, u8)> = None;
    for t in [mk(rx, 7 - ry), mk(7 - rx, ry)] {
        let (tx, ty) = (fx(t), fy(t));
        let (dx, dy) = ((tx - rx).signum(), (ty - ry).signum());
        let (mut x, mut y) = (rx + dx, ry + dy);
        let mut clear = t != wk && t != bk;
        while (x, y) != (tx, ty) {
            let sq = mk(x, y);
            if sq == wk || sq == bk {
                clear = false;
                break;
            }
            x += dx;
            y += dy;
        }
        if !clear || !rook_safe(t, bk, wk) || stalemates(wk, t, bk) {
            continue;
        }
        let d = dist(t);
        if d > here && best.map_or(true, |(bd, _)| d > bd) {
            best = Some((d, t));
        }
    }
    best.map(|(_, t)| (wk, t))
}

pub fn cornerattacked_mode() {
    let (mut total, mut fail, mut ex) = (0usize, 0usize, 0usize);
    for i in 0..NPOS {
        let (wk, wr, bk) = unidx(i);
        if !legal_wtm(wk, wr, bk) {
            continue;
        }
        let (rx, ry) = (fx(wr), fy(wr));
        if !((rx == 0 || rx == 7) && (ry == 0 || ry == 7)) {
            continue;
        }
        if !adjacent(wr, bk) {
            continue;
        }
        total += 1;
        if corner_to_corner(wk, wr, bk).is_none() {
            if fail == 0 {
                ex = i;
            }
            fail += 1;
        }
    }
    println!("rook in a corner and attacked by the black king: {total} positions");
    println!("  no move to another corner available: {fail}");
    if fail > 0 {
        let (wk, wr, bk) = unidx(ex);
        println!("    e.g. {}", fen(wk, wr, bk, true));
    }
}

/// The smallest cage reachable in one rook move, our king outside.  Ties go to
/// a RANK cage rather than a file cage - Daniel: ranks are easier to play.
pub fn smallest_cage(wk: u8, wr: u8, bk: u8) -> Option<((u8, u8), i32, bool)> {
    let mut wm = Vec::new();
    white_moves(wk, wr, bk, &mut wm);
    let mut best: Option<((u8, u8), i32, bool)> = None;
    let mut keys: Vec<(i32, bool)> = Vec::new();
    for &(nk, nr) in &wm {
        if nk != wk || !rook_safe(nr, bk, nk) || stalemates(nk, nr, bk) {
            continue;
        }
        for o in 0..4 {
            let (k, r, b) = (xform(o, nk), xform(o, nr), xform(o, bk));
            if !fence_state(k, r, b) || fy(k) >= fy(r) {
                continue;
            }
            let size = depth(r);
            // "ranks before files" here is DANIEL'S, dictated with the tighten
            // rule itself: commit 6538dd9b records it as one of two qualifiers
            // of Daniel's that were load-bearing, and records that Daniel
            // accepted its cost in one position for playability.  It had no
            // control until 2026-08-24 - QTIGHTTB=0 drops it, 6,916 outputs -
            // and an earlier version of this comment mistook that missing
            // control for audit authorship.  (Codex review 11, P1-8;
            // review 12, P1-2.)
            let is_file = o >= 2 && std::env::var("QTIGHTTB").unwrap_or_default() != "0";
            let key = (size, is_file);
            keys.push(key);
            if best.map_or(true, |(_, s, f)| key < (s, f)) {
                best = Some(((nk, nr), size, is_file));
            }
        }
    }
    // The tie count is STASHED, not counted here: this function is called on
    // every position with a cage, but its answer is only used when it finds a
    // strictly smaller one.  Counting at the call site overstated the ties by
    // a factor of three.
    LAST_TIGHTEN_TIE.store(
        keys.iter().min().copied().map_or(0, |m| keys.iter().filter(|&&k| k == m).count()),
        std::sync::atomic::Ordering::Relaxed,
    );
    best
}

/// From the corner: the smallest cage, rank-wise or file-wise, with our king
/// outside it.  Returns (move, cage size).
pub fn corner_cage(wk: u8, wr: u8, bk: u8) -> Option<((u8, u8), i32)> {
    let mut wm = Vec::new();
    white_moves(wk, wr, bk, &mut wm);
    let mut best: Option<((u8, u8), (i32, i32, i32, i32))> = None;
    let mut keys: Vec<(i32, i32, i32, i32)> = Vec::new();
    let mut any_defended = false;
    for &(nk, nr) in &wm {
        if nk != wk {
            continue; // a rook move
        }
        if !rook_safe(nr, bk, nk) || stalemates(nk, nr, bk) {
            continue;
        }
        for o in 0..4 {
            let (k, r, b) = (xform(o, nk), xform(o, nr), xform(o, bk));
            if !fence_state(k, r, b) || fy(k) >= fy(r) {
                continue;
            }
            let size = depth(r);
            // DANIEL'S KEYS, but the AUDIT'S APPLICATION of them - he has never
            // ruled on this choice point, and unlike the orientation and fence
            // extensions this one is not a no-op: it changes 4,020 moves.
            // (Codex review 3, P1: do not call this Daniel's rule.)  Smallest
            // cage, then RANKS BEFORE FILES, then nearest the centre, then the
            // move along the rank.  Before 2026-08-17 this kept the first rook move the
            // generator happened to produce among equal cages, so the answer
            // depended on ray order.  (Codex review 2, P1.)  QCCTB=0 restores
            // the generator order.
            let raw = std::env::var("QCCTB").unwrap_or_default() == "0";
            let key = if raw {
                (size, 0, 0, 0)
            } else {
                let to_centre = |sq: u8| {
                    let (f, r) = (fx(sq), fy(sq));
                    [(3, 3), (3, 4), (4, 3), (4, 4)]
                        .iter()
                        .map(|&(cf, cr)| (f - cf).abs() + (r - cr).abs())
                        .min()
                        .unwrap()
                };
                (
                    size,
                    (o >= 2) as i32,
                    to_centre(nr),
                    (fy(nr) != fy(wr)) as i32,
                )
            };
            keys.push(key);
            if adjacent(nr, nk) {
                any_defended = true;
            }
            if best.map_or(true, |(_, k)| key < k) {
                best = Some(((nk, nr), key));
            }
        }
    }
    if let Some(m) = keys.iter().min().copied() {
        htie(4, keys.iter().filter(|&&k| k == m).count());
    }
    if let Some(((bnk, bnr), _)) = best {
        use std::sync::atomic::Ordering::Relaxed;
        CAGENOW_DECISIONS.fetch_add(1, Relaxed);
        if adjacent(bnr, bnk) {
            CAGENOW_DEFENDED.fetch_add(1, Relaxed);
        } else {
            CAGENOW_UNDEFENDED.fetch_add(1, Relaxed);
            if any_defended {
                CAGENOW_MISSED.fetch_add(1, Relaxed);
            }
        }
    }
    best.map(|(m, k)| (m, k.0))
}

pub fn corner_cage_mode() {
    let mut hist = [0usize; 9];
    let mut none = 0usize;
    let (mut worst, mut worst_i) = (0, 0usize);
    let mut ex_none = 0usize;
    let mut total = 0usize;
    for i in 0..NPOS {
        let (wk, wr, bk) = unidx(i);
        if !legal_wtm(wk, wr, bk) {
            continue;
        }
        let (rx, ry) = (fx(wr), fy(wr));
        if !((rx == 0 || rx == 7) && (ry == 0 || ry == 7)) {
            continue; // rook not in a corner
        }
        total += 1;
        match corner_cage(wk, wr, bk) {
            None => {
                if none == 0 {
                    ex_none = i;
                }
                none += 1;
            }
            Some((_, size)) => {
                hist[size.clamp(0, 8) as usize] += 1;
                if size > worst {
                    worst = size;
                    worst_i = i;
                }
            }
        }
    }
    println!("rook in a corner, White to move: {total} legal positions");
    println!("  smallest cage with our king outside, by size:");
    for (n, c) in hist.iter().enumerate() {
        if *c > 0 {
            println!("    {n} lines: {c}");
        }
    }
    println!("  no cage available at all: {none}");
    if none > 0 {
        let (wk, wr, bk) = unidx(ex_none);
        println!("    e.g. {}", fen(wk, wr, bk, true));
    }
    let (wk, wr, bk) = unidx(worst_i);
    println!("  largest smallest-cage: {worst} lines  ({})", fen(wk, wr, bk, true));
}

/// Daniel's edge mate, dictated 2026-08-10: black king on an edge, white king
/// two lines across.  Same trichotomy as the cage manoeuvre, with rank and file
/// swapped: opposite -> the rook mates on the black king's line; one across -> rook waiting
/// move; two across -> rook checks along Daniel's own edge line, driving the black king over.
pub fn edge_mate(wk: u8, wr: u8, bk: u8, narrow: bool) -> Option<(u8, u8)> {
    for o in 0..4 {
        let (k, r, b) = (xform(o, wk), xform(o, wr), xform(o, bk));
        if fy(b) != 7 || fy(k) != 5 {
            continue;
        }
        if narrow && !(is_corner(b) && (fx(k) - fx(b)).abs() == 2) {
            continue;
        }
        let dx = fx(k) - fx(b);
        let clear_file = |from: u8, ty: i32| -> bool {
            let x = fx(from);
            let (lo, hi) = (fy(from).min(ty), fy(from).max(ty));
            for y in (lo + 1)..hi {
                let sq = mk(x, y);
                if sq == k || sq == b {
                    return false;
                }
            }
            true
        };
        if dx == 0 {
            // mate: the rook swings onto the black king's rank
            let dest = mk(fx(r), 7);
            if fx(r) != fx(b) && clear_file(r, 7) && dest != k && dest != b && rook_safe(dest, b, k)
            {
                return Some((inv_xform(o, k), inv_xform(o, dest)));
            }
        } else if dx.abs() == 1 {
            // waiting move along the rook's own file
            let mut best: Option<u8> = None;
            for y in 0..7 {
                if y == fy(r) {
                    continue;
                }
                let sq = mk(fx(r), y);
                if sq == k || sq == b || !clear_file(r, y) || !rook_safe(sq, b, k) {
                    continue;
                }
                if stalemates(k, sq, b) {
                    continue;
                }
                if best.map_or(true, |t| (fy(sq) - 7).abs() < (fy(t) - 7).abs()) {
                    best = Some(sq);
                }
            }
            if let Some(sq) = best {
                return Some((inv_xform(o, k), inv_xform(o, sq)));
            }
        } else if dx.abs() == 2 {
            // check along Daniel's own edge line, from a safe distance
            let dest = mk(fx(b), fy(r));
            let (lo, hi) = (fx(r).min(fx(b)), fx(r).max(fx(b)));
            let mut clear = dest != k && dest != b;
            for x in (lo + 1)..hi {
                let sq = mk(x, fy(r));
                if sq == k || sq == b {
                    clear = false;
                }
            }
            if clear && rook_safe(dest, b, k) && !stalemates(k, dest, b) {
                return Some((inv_xform(o, k), inv_xform(o, dest)));
            }
            // not reachable safely yet: put the rook at a safe distance first
            let mut best: Option<u8> = None;
            for y in 0..7 {
                if y == fy(r) {
                    continue;
                }
                let sq = mk(fx(r), y);
                if sq == k || sq == b || !clear_file(r, y) || !rook_safe(sq, b, k) {
                    continue;
                }
                if stalemates(k, sq, b) {
                    continue;
                }
                if best.map_or(true, |t| (fy(sq) - 7).abs() > (fy(t) - 7).abs()) {
                    best = Some(sq);
                }
            }
            if let Some(sq) = best {
                return Some((inv_xform(o, k), inv_xform(o, sq)));
            }
        }
    }
    None
}

/// Daniel's entry procedure, restated 2026-08-10:
///   interior rook -> farthest edge square from the black king;
///   on an edge, not a corner -> a farther edge square if one exists,
///     else the farthest corner (vacating our own king from it first);
///   in a corner -> a farther corner if one exists, else cage.
pub fn entry4(wk: u8, wr: u8, bk: u8, manhattan: bool, corner_first: bool) -> Option<(u8, u8)> {
    let d = |s: u8| -> i32 {
        let (dx, dy) = ((fx(s) - fx(bk)).abs(), (fy(s) - fy(bk)).abs());
        if manhattan { dx + dy } else { dx.max(dy) }
    };
    let mut wm = Vec::new();
    white_moves(wk, wr, bk, &mut wm);
    let reach: Vec<u8> = wm
        .iter()
        .filter(|&&(nk, nr)| nk == wk && rook_safe(nr, bk, nk) && !stalemates(nk, nr, bk))
        .map(|&(_, nr)| nr)
        .collect();
    let here = d(wr);
    let pick = |cands: Vec<u8>| -> Option<u8> {
        // QTIE=sq keeps the old tie-break on the raw square index - board
        // indexing is not a chess rule and made the method answer differently
        // in reflected positions.  Default: break ties toward the centre.
        // (Codex review 1, P2.)
        if std::env::var("QTIE").unwrap_or_default() == "sq" {
            cands.into_iter().max_by_key(|&s| (d(s), s as i32))
        } else {
            // Distance to the centre, in Daniel's formulation (2026-08-16):
            // the Manhattan distance to the NEAREST of d4, d5, e4, e5.
            // Identical ordering to the doubled distance-to-centre-point that
            // was here before - mine = 2*Daniel's + 2 on every square - but this is
            // a quantity a person can count on the board.
            let to_centre = |s: u8| -> i32 {
                let (f, r) = (fx(s), fy(s));
                [(3, 3), (3, 4), (4, 3), (4, 4)]
                    .iter()
                    .map(|&(cf, cr)| (f - cf).abs() + (r - cr).abs())
                    .min()
                    .unwrap()
            };
            {
                // QPICK=wk is Daniel's proposal: forget the black king and the
                // centre, and take the square FURTHEST FROM OUR OWN KING.
                let wk_far = std::env::var("QPICK").unwrap_or_default() == "wk";
                // DANIEL'S TIE-BREAK (2026-08-16): furthest from the black king,
                // then nearest the centre, then THE MOVE ALONG THE RANK rather
                // than along the file.  QPICK=norank drops the last key.
                let rank_first = std::env::var("QPICK").unwrap_or_default() != "norank";
                let mut key = |s: u8| {
                    if wk_far {
                        ((fx(s) - fx(wk)).abs() + (fy(s) - fy(wk)).abs(), 0, 0)
                    } else {
                        (
                            d(s),
                            -to_centre(s),
                            if rank_first && fy(s) == fy(wr) { 1 } else { 0 },
                        )
                    }
                };
                let mut best: Option<((i32, i32, i32), u8)> = None;
                let mut tie = 0usize;
                for c in cands {
                    let k = key(c);
                    match best {
                        Some((b, _)) if k == b => tie += 1,
                        Some((b, _)) if k > b => { best = Some((k, c)); tie = 0; }
                        None => { best = Some((k, c)); tie = 0; }
                        _ => {}
                    }
                }
                if best.is_some() {
                    PICK_FIRES.fetch_add(1, std::sync::atomic::Ordering::Relaxed);
                    if tie > 0 {
                        PICK_TIES.fetch_add(1, std::sync::atomic::Ordering::Relaxed);
                        if std::env::var("QPICKDUMP").is_ok() {
                            eprintln!("TIE {}", fen(wk, wr, bk, true));
                        }
                    }
                }
                best.map(|(_, c)| c)
            }
        }
    };

    if is_corner(wr) {
        return pick(reach.iter().copied().filter(|&s| is_corner(s) && d(s) > here).collect())
            .map(|s| (wk, s));
    }

    if is_edge(wr) {
        if corner_first {
            // head for the farthest corner; only if none is reachable, take a
            // farther edge square
            if let Some(s) = pick(reach.iter().copied().filter(|&s| is_corner(s)).collect()) {
                return Some((wk, s));
            }
            if let Some(s) = pick(
                reach.iter().copied().filter(|&s| is_edge(s) && d(s) > here).collect(),
            ) {
                return Some((wk, s));
            }
        } else {
            // a farther edge square first
            if let Some(s) = pick(
                reach.iter().copied().filter(|&s| is_edge(s) && d(s) > here).collect(),
            ) {
                return Some((wk, s));
            }
            if let Some(s) = pick(reach.iter().copied().filter(|&s| is_corner(s)).collect()) {
                return Some((wk, s));
            }
        }
        // our own king may be sitting in the corner we want: remove it first.
        // QVACATE=0 switches this branch off, so the claim that it decides
        // nothing can be measured rather than argued.  (Codex review 5, P2.)
        let want = if std::env::var("QVACATE").unwrap_or_default() == "0" {
            None
        } else {
        [mk(0, 0), mk(0, 7), mk(7, 0), mk(7, 7)]
            .into_iter()
            .filter(|&cnr| cnr == wk && (fx(cnr) == fx(wr) || fy(cnr) == fy(wr)))
            .max_by_key(|&cnr| d(cnr))
        };
        if let Some(cnr) = want {
            let mut best: Option<(i32, u8)> = None;
            for dy in -1..=1 {
                for dx in -1..=1 {
                    if dx == 0 && dy == 0 {
                        continue;
                    }
                    let (x, y) = (fx(wk) + dx, fy(wk) + dy);
                    if !on(x, y) {
                        continue;
                    }
                    let t = mk(x, y);
                    if t == wr || t == bk || adjacent(t, bk) {
                        continue;
                    }
                    if !rook_safe(wr, bk, t) || stalemates(t, wr, bk) {
                        continue;
                    }
                    // do not step onto the rook's path to that corner
                    let blocks = if fx(cnr) == fx(wr) {
                        fx(t) == fx(wr)
                    } else {
                        fy(t) == fy(wr)
                    };
                    let score = (if blocks { -1 } else { 0 }, t);
                    if best.map_or(true, |(bs, bt)| (score.0, score.1) > (bs, bt)) {
                        best = Some((score.0, t));
                    }
                }
            }
            if let Some((_, t)) = best {
                return Some((t, wr));
            }
        }
        return None;
    }

    // interior rook: run to the farthest edge square along a free line
    pick(reach.iter().copied().filter(|&s| is_edge(s)).collect()).map(|s| (wk, s))
}

/// Claim: black king in a corner, white king diagonally two away, rook
/// anywhere -> White always mates in three.
/// Positions where both knight squares are reachable and they differ in value.
pub fn knightpick_mode() {
    let (wtm, btm) = optimal_dtm();
    let mut shown = 0;
    for i in 0..NPOS {
        let (wk, wr, bk) = unidx(i);
        if !legal_wtm(wk, wr, bk) {
            continue;
        }
        // north cage only, for a readable example
        let (rx, ry) = (fx(wr), fy(wr));
        let (bx, by) = (fx(bk), fy(bk));
        if !(ry < by && fy(wk) < ry && by == ry + 1 && ry >= 1) {
            continue;
        }
        if depth(wr) > 4 {
            continue;
        }
        let left = mk((bx - 1).max(0), ry - 1);
        let right = mk((bx + 1).min(7), ry - 1);
        if bx == 0 || bx == 7 {
            continue; // only one knight square exists
        }
        // both must be legal king moves from here
        let ok = |t: u8| {
            t != wr && t != bk && !adjacent(t, bk) && adjacent(wk, t) && rook_safe(wr, bk, t)
        };
        if !ok(left) || !ok(right) {
            continue;
        }
        let vl = btm[idx(left, wr, bk)];
        let vr = btm[idx(right, wr, bk)];
        if vl < 0 || vr < 0 || (vl - vr).abs() < 6 {
            continue;
        }
        let nearer_rook = if (rx - fx(left)).abs() < (rx - fx(right)).abs() {
            "left"
        } else {
            "right"
        };
        println!(
            "{}   left {} = {} plies, right {} = {} plies, nearer the rook: {}",
            fen(wk, wr, bk, true),
            name(left),
            vl,
            name(right),
            vr,
            nearer_rook
        );
        shown += 1;
        if shown >= 6 {
            break;
        }
    }
    let _ = wtm;
}

pub fn cornermate3_mode(c: Cfg) {
    let (wtm, _btm) = optimal_dtm();
    let (mval, _mwhy, _mlive) = full_solve(c, 7, 7);
    let mut total = 0usize;
    let mut hist = std::collections::BTreeMap::new();
    let (mut worst, mut worst_i) = (-1i16, 0usize);
    for i in 0..NPOS {
        let (wk, wr, bk) = unidx(i);
        if !legal_wtm(wk, wr, bk) {
            continue;
        }
        if !is_corner(bk) {
            continue;
        }
        if (fx(wk) - fx(bk)).abs() != 2 || (fy(wk) - fy(bk)).abs() != 2 {
            continue;
        }
        total += 1;
        let d = wtm[i];
        *hist.entry(d).or_insert(0usize) += 1;
        if d > worst {
            worst = d;
            worst_i = i;
        }
    }
    println!("black king in a corner, white king diagonally two away, rook anywhere:");
    println!("  legal positions with White to move: {total}");
    for (d, n) in &hist {
        println!("    mate in {} white moves: {n}", (d + 1) / 2);
    }
    let (wk, wr, bk) = unidx(worst_i);
    println!(
        "  longest with optimal play: {} white moves  ({})",
        (worst + 1) / 2,
        fen(wk, wr, bk, true)
    );
    // what does Daniel's method itself take from these positions?
    let mut mh = std::collections::BTreeMap::new();
    let (mut mworst, mut mi) = (0i32, 0usize);
    for i in 0..NPOS {
        let (wk, wr, bk) = unidx(i);
        if !legal_wtm(wk, wr, bk) || !is_corner(bk) {
            continue;
        }
        if (fx(wk) - fx(bk)).abs() != 2 || (fy(wk) - fy(bk)).abs() != 2 {
            continue;
        }
        let v = mval[i];
        *mh.entry(v).or_insert(0usize) += 1;
        if v > mworst {
            mworst = v;
            mi = i;
        }
    }
    println!("  the method itself from these positions:");
    for (v, n) in &mh {
        println!("    {v} white moves: {n}");
    }
    let (wk, wr, bk) = unidx(mi);
    println!("    longest: {mworst}  ({})", fen(wk, wr, bk, true));
}

/// Claim: while White's king vacates the corner, Black cannot get at the rook.
pub fn vacate_mode(manhattan: bool) {
    let (mut total, mut fail, mut ex) = (0usize, 0usize, 0usize);
    let mut bm = Vec::new();
    for i in 0..NPOS {
        let (wk, wr, bk) = unidx(i);
        if !legal_wtm(wk, wr, bk) || !is_edge(wr) || is_corner(wr) {
            continue;
        }
        // the corner we want, on the rook's own edge line, occupied by our king
        let corners: Vec<u8> = [mk(0, 0), mk(0, 7), mk(7, 0), mk(7, 7)]
            .into_iter()
            .filter(|&cnr| fx(cnr) == fx(wr) || fy(cnr) == fy(wr))
            .collect();
        let dd = |s: u8| -> i32 {
            let (dx, dy) = ((fx(s) - fx(bk)).abs(), (fy(s) - fy(bk)).abs());
            if manhattan { dx + dy } else { dx.max(dy) }
        };
        let Some(&want) = corners.iter().max_by_key(|&&cnr| dd(cnr)) else {
            continue;
        };
        if want != wk {
            continue;
        }
        total += 1;
        // is there a king move after which, for every Black reply, the rook is
        // still safe and can still reach that corner?
        let mut ok = false;
        for dy in -1..=1 {
            for dx in -1..=1 {
                if dx == 0 && dy == 0 {
                    continue;
                }
                let (x, y) = (fx(wk) + dx, fy(wk) + dy);
                if !on(x, y) {
                    continue;
                }
                let t = mk(x, y);
                if t == wr || t == bk || adjacent(t, bk) || !rook_safe(wr, bk, t) {
                    continue;
                }
                if stalemates(t, wr, bk) {
                    continue;
                }
                black_moves(t, wr, bk, &mut bm);
                if bm.is_empty() {
                    continue;
                }
                let mut good = true;
                for &(nb, cap) in &bm {
                    if cap || !rook_safe(want, nb, t) {
                        good = false;
                        break;
                    }
                    // path from rook to the corner must be clear of both kings
                    let (dxs, dys) = ((fx(want) - fx(wr)).signum(), (fy(want) - fy(wr)).signum());
                    let (mut px, mut py) = (fx(wr) + dxs, fy(wr) + dys);
                    while (px, py) != (fx(want), fy(want)) {
                        let sq = mk(px, py);
                        if sq == t || sq == nb {
                            good = false;
                            break;
                        }
                        px += dxs;
                        py += dys;
                    }
                    if !good {
                        break;
                    }
                }
                if good {
                    ok = true;
                }
            }
        }
        if !ok {
            if fail == 0 {
                ex = i;
            }
            fail += 1;
        }
    }
    println!("rook on its edge, the wanted corner occupied by our own king: {total} positions");
    println!("  no way to vacate and still reach that corner safely: {fail}");
    if fail > 0 {
        let (wk, wr, bk) = unidx(ex);
        println!("    e.g. {}", fen(wk, wr, bk, true));
    }
    // are the exceptions exactly the already-hanging-rook family?
    let (mut hang, mut other, mut oex) = (0usize, 0usize, 0usize);
    for i in 0..NPOS {
        let (wk, wr, bk) = unidx(i);
        if !legal_wtm(wk, wr, bk) || !is_edge(wr) || is_corner(wr) {
            continue;
        }
        let corners: Vec<u8> = [mk(0, 0), mk(0, 7), mk(7, 0), mk(7, 7)]
            .into_iter()
            .filter(|&cnr| fx(cnr) == fx(wr) || fy(cnr) == fy(wr))
            .collect();
        let dd = |s: u8| -> i32 {
            let (dx, dy) = ((fx(s) - fx(bk)).abs(), (fy(s) - fy(bk)).abs());
            if manhattan { dx + dy } else { dx.max(dy) }
        };
        let Some(&want) = corners.iter().max_by_key(|&&cnr| dd(cnr)) else { continue };
        if want != wk {
            continue;
        }
        // recompute the ok flag cheaply: reuse entry4's vacate branch
        let mut ok = false;
        for dy in -1..=1 {
            for dx in -1..=1 {
                if dx == 0 && dy == 0 { continue }
                let (x, y) = (fx(wk) + dx, fy(wk) + dy);
                if !on(x, y) { continue }
                let t = mk(x, y);
                if t == wr || t == bk || adjacent(t, bk) || !rook_safe(wr, bk, t) { continue }
                if stalemates(t, wr, bk) { continue }
                black_moves(t, wr, bk, &mut bm);
                if bm.is_empty() { continue }
                let mut good = true;
                for &(nb, cap) in &bm {
                    if cap || !rook_safe(want, nb, t) { good = false; break }
                    let (dxs, dys) = ((fx(want) - fx(wr)).signum(), (fy(want) - fy(wr)).signum());
                    let (mut px, mut py) = (fx(wr) + dxs, fy(wr) + dys);
                    while (px, py) != (fx(want), fy(want)) {
                        let sq = mk(px, py);
                        if sq == t || sq == nb { good = false; break }
                        px += dxs; py += dys;
                    }
                    if !good { break }
                }
                if good { ok = true }
            }
        }
        if ok { continue }
        if adjacent(wr, bk) && !adjacent(wr, wk) {
            hang += 1;
        } else {
            if other == 0 { oex = i }
            other += 1;
        }
    }
    println!("    of those: {hang} have the rook already hanging, {other} do not");
    if other > 0 {
        let (wk, wr, bk) = unidx(oex);
        println!("      e.g. {}", fen(wk, wr, bk, true));
    }
}

/// Check the three claims about "rook in the corner and no cage available".
pub fn cornerstuck_mode() {
    let mut total = 0usize;
    let (mut c1_fail, mut c2_fail, mut c3_fail, mut c3_any_fail) = (0usize, 0usize, 0usize, 0usize);
    let (mut e1, mut e2, mut e3) = (0usize, 0usize, 0usize);
    let mut worst_cage = 0i32;
    let mut worst_i = 0usize;
    for i in 0..NPOS {
        let (wk, wr, bk) = unidx(i);
        if !legal_wtm(wk, wr, bk) {
            continue;
        }
        let (rx, ry) = (fx(wr), fy(wr));
        if !((rx == 0 || rx == 7) && (ry == 0 || ry == 7)) {
            continue;
        }
        if corner_cage(wk, wr, bk).is_some() {
            continue;
        }
        total += 1;

        // claim 1: our king stands on one of the rook's two lines
        let on_line = fx(wk) == rx || fy(wk) == ry;
        if !on_line {
            if c1_fail == 0 {
                e1 = i;
            }
            c1_fail += 1;
        }

        // claim 2: we can step the king off those lines
        let mut steps = Vec::new();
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
                if d == wr || d == bk || adjacent(d, bk) {
                    continue;
                }
                if x == rx || y == ry {
                    continue; // still on a rook line
                }
                if !rook_safe(wr, bk, d) || stalemates(d, wr, bk) {
                    continue;
                }
                steps.push(d);
            }
        }
        if steps.is_empty() {
            if c2_fail == 0 {
                e2 = i;
            }
            c2_fail += 1;
            continue;
        }

        // claim 3: after ANY such step, and any Black reply, a cage of at most
        // six lines is available
        let mut bm = Vec::new();
        let mut all_ok = true;
        let mut any_ok = false;
        for &d in &steps {
            let mut this_ok = true;
            black_moves(d, wr, bk, &mut bm);
            if bm.is_empty() {
                this_ok = false;
            }
            for &(nb, cap) in &bm {
                if cap {
                    this_ok = false;
                    break;
                }
                match corner_cage(d, wr, nb) {
                    None => {
                        this_ok = false;
                        break;
                    }
                    Some((_, size)) => {
                        if size > 6 {
                            this_ok = false;
                            break;
                        }
                        if size > worst_cage {
                            worst_cage = size;
                            worst_i = i;
                        }
                    }
                }
            }
            if this_ok {
                any_ok = true;
            } else {
                all_ok = false;
            }
        }
        if !all_ok {
            if c3_fail == 0 {
                e3 = i;
            }
            c3_fail += 1;
        }
        if !any_ok {
            c3_any_fail += 1;
        }
    }
    // operational version: is there ANY white move (king or rook) after which
    // every Black reply leaves a cage of at most six lines available?
    let mut op_fail = 0usize;
    let mut op_ex = 0usize;
    let mut op_worst = 0i32;
    let mut wm = Vec::new();
    let mut bm2 = Vec::new();
    for i in 0..NPOS {
        let (wk, wr, bk) = unidx(i);
        if !legal_wtm(wk, wr, bk) {
            continue;
        }
        let (rx, ry) = (fx(wr), fy(wr));
        if !((rx == 0 || rx == 7) && (ry == 0 || ry == 7)) {
            continue;
        }
        if corner_cage(wk, wr, bk).is_some() {
            continue;
        }
        white_moves(wk, wr, bk, &mut wm);
        let mut ok = false;
        for &(nk, nr) in &wm {
            if !rook_safe(nr, bk, nk) || stalemates(nk, nr, bk) {
                continue;
            }
            black_moves(nk, nr, bk, &mut bm2);
            if bm2.is_empty() {
                continue;
            }
            let mut good = true;
            let mut mx = 0;
            for &(nb, cap) in &bm2 {
                if cap {
                    good = false;
                    break;
                }
                match corner_cage(nk, nr, nb) {
                    Some((_, sz)) if sz <= 6 => mx = mx.max(sz),
                    _ => {
                        good = false;
                        break;
                    }
                }
            }
            if good {
                ok = true;
                op_worst = op_worst.max(mx);
                break;
            }
        }
        if !ok {
            if op_fail == 0 {
                op_ex = i;
            }
            op_fail += 1;
        }
    }
    println!(
        "operational: some White move guarantees a <=6 cage next move — {} counterexamples",
        op_fail
    );
    if op_fail > 0 {
        let (wk, wr, bk) = unidx(op_ex);
        println!("    counterexample: {}", fen(wk, wr, bk, true));
    }
    println!("    largest cage forced this way: {op_worst} lines");
    // which simple rule picks a working move?
    let cands: [(&str, fn(u8, u8, u8, u8, u8) -> bool); 4] = [
        ("king steps toward the black king", |wk, _wr, bk, nk, _nr| {
            nk != wk
                && (fx(nk) - fx(bk)).abs().max((fy(nk) - fy(bk)).abs())
                    < (fx(wk) - fx(bk)).abs().max((fy(wk) - fy(bk)).abs())
        }),
        ("king steps off both rook lines", |wk, wr, _bk, nk, _nr| {
            nk != wk && fx(nk) != fx(wr) && fy(nk) != fy(wr)
        }),
        ("king steps off the edge entirely", |wk, _wr, _bk, nk, _nr| {
            nk != wk && fx(nk) != 0 && fx(nk) != 7 && fy(nk) != 0 && fy(nk) != 7
        }),
        ("king steps toward the black king AND off both rook lines",
         |wk, wr, bk, nk, _nr| {
            nk != wk
                && fx(nk) != fx(wr)
                && fy(nk) != fy(wr)
                && (fx(nk) - fx(bk)).abs().max((fy(nk) - fy(bk)).abs())
                    < (fx(wk) - fx(bk)).abs().max((fy(wk) - fy(bk)).abs())
        }),
    ];
    let mut rule_fail = [0usize; 4];
    let mut rule_ex = [0usize; 4];
    for i in 0..NPOS {
        let (wk, wr, bk) = unidx(i);
        if !legal_wtm(wk, wr, bk) {
            continue;
        }
        let (rx, ry) = (fx(wr), fy(wr));
        if !((rx == 0 || rx == 7) && (ry == 0 || ry == 7)) {
            continue;
        }
        if corner_cage(wk, wr, bk).is_some() {
            continue;
        }
        white_moves(wk, wr, bk, &mut wm);
        for (ci, (_, pred)) in cands.iter().enumerate() {
            let mut any = false;
            let mut all_good = true;
            for &(nk, nr) in &wm {
                if !pred(wk, wr, bk, nk, nr) {
                    continue;
                }
                any = true;
                if !rook_safe(nr, bk, nk) || stalemates(nk, nr, bk) {
                    all_good = false;
                    continue;
                }
                black_moves(nk, nr, bk, &mut bm2);
                let mut good = !bm2.is_empty();
                for &(nb, cap) in &bm2 {
                    if cap || !matches!(corner_cage(nk, nr, nb), Some((_, sz)) if sz <= 6) {
                        good = false;
                        break;
                    }
                }
                if !good {
                    all_good = false;
                }
            }
            if !any || !all_good {
                if rule_fail[ci] == 0 {
                    rule_ex[ci] = i;
                }
                rule_fail[ci] += 1;
            }
        }
    }
    println!("candidate rules (every move the rule allows must work):");
    for (ci, (nm, _)) in cands.iter().enumerate() {
        print!("  {:5} counterexamples  {nm}", rule_fail[ci]);
        if rule_fail[ci] > 0 {
            let (wk, wr, bk) = unidx(rule_ex[ci]);
            print!("   e.g. {}", fen(wk, wr, bk, true));
        }
        println!();
    }
    // discriminating positions: some king moves work, others do not
    {
        let mut n = 0usize;
        println!("=== stuck corner: king moves that work vs. king moves that fail ===");
        for i in 0..NPOS {
            let (wk, wr, bk) = unidx(i);
            if !legal_wtm(wk, wr, bk) {
                continue;
            }
            let (rx, ry) = (fx(wr), fy(wr));
            if !((rx == 0 || rx == 7) && (ry == 0 || ry == 7)) {
                continue;
            }
            if corner_cage(wk, wr, bk).is_some() {
                continue;
            }
            white_moves(wk, wr, bk, &mut wm);
            let (mut good, mut bad) = (Vec::new(), Vec::new());
            for &(nk, nr) in &wm {
                if nk == wk {
                    continue; // king moves only
                }
                let mut ok = rook_safe(nr, bk, nk) && !stalemates(nk, nr, bk);
                if ok {
                    black_moves(nk, nr, bk, &mut bm2);
                    ok = !bm2.is_empty();
                    for &(nb, cap) in &bm2 {
                        if cap || !matches!(corner_cage(nk, nr, nb), Some((_, sz)) if sz <= 6) {
                            ok = false;
                            break;
                        }
                    }
                }
                if ok {
                    good.push(name(nk));
                } else {
                    bad.push(name(nk));
                }
            }
            if good.is_empty() || bad.is_empty() {
                continue;
            }
            n += 1;
            println!(
                "{}  |  works: K{}  |  fails: K{}",
                fen(wk, wr, bk, true),
                good.join(" K"),
                bad.join(" K")
            );
        }
        println!("=== {n} discriminating positions ===");
    }

    // show the working moves for a few concrete stuck positions
    for fenstr in [
        "8/8/8/8/8/8/8/RK1k4 w - - 0 1",
        "R7/8/8/8/1k6/8/2K5/8 w - - 0 1",
        "8/8/8/8/8/2K5/4k3/R7 w - - 0 1",
    ] {
        let (wk, wr, bk) = parse_fen(fenstr).unwrap();
        white_moves(wk, wr, bk, &mut wm);
        let mut good = Vec::new();
        for &(nk, nr) in &wm {
            if !rook_safe(nr, bk, nk) || stalemates(nk, nr, bk) {
                continue;
            }
            black_moves(nk, nr, bk, &mut bm2);
            if bm2.is_empty() {
                continue;
            }
            let mut ok = true;
            let mut mx = 0;
            for &(nb, cap) in &bm2 {
                if cap {
                    ok = false;
                    break;
                }
                match corner_cage(nk, nr, nb) {
                    Some((_, sz)) if sz <= 6 => mx = mx.max(sz),
                    _ => {
                        ok = false;
                        break;
                    }
                }
            }
            if ok {
                let mv = if nk != wk {
                    format!("K{}", name(nk))
                } else {
                    format!("R{}", name(nr))
                };
                good.push(format!("{mv}(<={mx})"));
            }
        }
        println!("  {fenstr}\n    moves that force a cage: {}", good.join(" "));
    }
    println!("rook in a corner with no cage available: {total} positions");
    let show = |n: usize, i: usize, msg: &str| {
        if n > 0 {
            let (wk, wr, bk) = unidx(i);
            println!("    counterexample: {}", fen(wk, wr, bk, true));
        }
        let _ = msg;
    };
    println!("  claim 1 — our king is on one of the rook's lines: {} counterexamples", c1_fail);
    show(c1_fail, e1, "");
    println!("  claim 2 — we can step the king off those lines: {} counterexamples", c2_fail);
    show(c2_fail, e2, "");
    println!(
        "  claim 3 — after ANY such step a cage of <=6 follows: {} counterexamples",
        c3_fail
    );
    show(c3_fail, e3, "");
    println!(
        "  claim 3 weakened to SOME step: {} counterexamples",
        c3_any_fail
    );
    println!("  largest cage seen after the king step: {worst_cage} lines");
    let _ = worst_i;
}

/// Check the entry procedure's own claims, exhaustively.
pub fn entry3_mode() {
    let mut no_free_line = 0usize;
    let mut example = 0usize;
    for i in 0..NPOS {
        let (wk, wr, bk) = unidx(i);
        if !legal_wtm(wk, wr, bk) {
            continue;
        }
        let file_free = fx(wk) != fx(wr) && fx(bk) != fx(wr);
        let rank_free = fy(wk) != fy(wr) && fy(bk) != fy(wr);
        if !file_free && !rank_free {
            if no_free_line == 0 {
                example = i;
            }
            no_free_line += 1;
        }
    }
    println!("claim: the rook always has a fully free file or rank");
    println!("  counterexamples among all 175168 legal positions: {no_free_line}");
    if no_free_line > 0 {
        let (wk, wr, bk) = unidx(example);
        println!("  e.g. {}", fen(wk, wr, bk, true));
    }

    // does the corner trip always have a prescribed, safe move?
    let (mut needs, mut undefined, mut ex2) = (0usize, 0usize, 0usize);
    for i in 0..NPOS {
        let (wk, wr, bk) = unidx(i);
        if !legal_wtm(wk, wr, bk) {
            continue;
        }
        let caged = (0..4).any(|o| in_cage(xform(o, wk), xform(o, wr), xform(o, bk), 4));
        if caged {
            continue;
        }
        needs += 1;
        if entry3(wk, wr, bk, false).is_none() {
            if undefined == 0 {
                ex2 = i;
            }
            undefined += 1;
        }
    }
    // classify the undefined ones
    let mut kinds: Vec<(&'static str, usize, usize)> = Vec::new();
    for i in 0..NPOS {
        let (wk, wr, bk) = unidx(i);
        if !legal_wtm(wk, wr, bk) {
            continue;
        }
        if (0..4).any(|o| in_cage(xform(o, wk), xform(o, wr), xform(o, bk), 4)) {
            continue;
        }
        if entry3(wk, wr, bk, false).is_some() {
            continue;
        }
        let (rx, ry) = (fx(wr), fy(wr));
        let in_corner = (rx == 0 || rx == 7) && (ry == 0 || ry == 7);
        let attacked = adjacent(wr, bk) && !adjacent(wr, wk);
        let r = if in_corner {
            "rook already in a corner, but no cage is available yet"
        } else if attacked {
            "the black king is attacking the rook"
        } else {
            "the prescribed square is unsafe or the path is blocked by our king"
        };
        match kinds.iter_mut().find(|x| x.0 == r) {
            Some(e) => e.1 += 1,
            None => kinds.push((r, 1, i)),
        }
    }
    kinds.sort_by_key(|x| std::cmp::Reverse(x.1));
    println!("corner procedure:");
    println!("  positions with no cage yet: {needs}");
    println!(
        "  of those, no prescribed move: {undefined} ({:.2}%)",
        100.0 * undefined as f64 / needs as f64
    );
    let _ = ex2;
    for (r, n, ex) in &kinds {
        let (wk, wr, bk) = unidx(*ex);
        println!("    {n:6}  {r}");
        println!("            e.g. {}", fen(wk, wr, bk, true));
    }
}

/// Where does the dictated description run out?  Classify the undefined states.
pub fn gaps_mode(c: Cfg) {
    let reason = |wk: u8, wr: u8, bk: u8| -> &'static str {
        let (rx, ry) = (fx(wr), fy(wr));
        let (bx, by) = (fx(bk), fy(bk));
        let (wx, wy) = (fx(wk), fy(wk));
        if adjacent(wr, bk) && !adjacent(wr, wk) {
            return "rook attacked, no safe square on the fence";
        }
        if ry < by - 1 {
            return "squeeze unsafe or blocked";
        }
        if wy < by - 2 {
            return "approach step blocked";
        }
        let off = (wx - bx).abs();
        if off == 0 {
            "kings opposite but the check would hang the rook"
        } else if off == 1 {
            "pass: no safe square on the fence"
        } else {
            "follow step blocked"
        }
    };
    let mut counts: Vec<(&'static str, usize, usize)> = Vec::new();
    for i in 0..NPOS {
        let (wk, wr, bk) = unidx(i);
        if !fence_state(wk, wr, bk) || !entry_ok(wk, wr, bk, 4, true, true) {
            continue;
        }
        if daniel2(wk, wr, bk, c).is_some() {
            continue;
        }
        let r = reason(wk, wr, bk);
        match counts.iter_mut().find(|x| x.0 == r) {
            Some(e) => e.1 += 1,
            None => counts.push((r, 1, i)),
        }
    }
    counts.sort_by_key(|x| std::cmp::Reverse(x.1));
    println!("states in the entry set where the description gives no move:");
    for (r, n, ex) in &counts {
        let (wk, wr, bk) = unidx(*ex);
        println!("  {n:5}  {r}\n         e.g. {}", fen(wk, wr, bk, true));
    }
    let tot: usize = counts.iter().map(|x| x.1).sum();
    println!("  total {tot}");
}

/// Classify every position where the complete method has no move.
pub fn fullgaps_mode(c: Cfg) {
    let mut kinds: Vec<(&'static str, usize, usize)> = Vec::new();
    for i in 0..NPOS {
        let (wk, wr, bk) = unidx(i);
        if !legal_wtm(wk, wr, bk) {
            continue;
        }
        if composed(wk, wr, bk, c, 7, 7).is_some() {
            continue;
        }
        let (rx, ry) = (fx(wr), fy(wr));
        let in_corner = (rx == 0 || rx == 7) && (ry == 0 || ry == 7);
        let caged = (0..4).any(|o| {
            let (k, r, b) = (xform(o, wk), xform(o, wr), xform(o, bk));
            fence_state(k, r, b) && fy(k) < fy(r)
        });
        let r = if caged {
            "inside a cage: the manoeuvre has no move"
        } else if in_corner {
            "rook in the corner: no cage exists with our king outside"
        } else if adjacent(wr, bk) && !adjacent(wr, wk) {
            "corner trip: the black king is attacking the rook"
        } else {
            "corner trip: our own king blocks the path or the square is unsafe"
        };
        match kinds.iter_mut().find(|x| x.0 == r) {
            Some(e) => e.1 += 1,
            None => kinds.push((r, 1, i)),
        }
    }
    kinds.sort_by_key(|x| std::cmp::Reverse(x.1));
    let tot: usize = kinds.iter().map(|x| x.1).sum();
    println!("positions where the complete method has no move: {tot}");
    // also list the stalemating positions and the move played
    {
        let mut n = 0;
        for i in 0..NPOS {
            let (wk, wr, bk) = unidx(i);
            if !legal_wtm(wk, wr, bk) {
                continue;
            }
            if let Some((nk, nr)) = composed(wk, wr, bk, c, 7, 7) {
                if stalemates(nk, nr, bk) {
                    let mv = if nk != wk { format!("K{}", name(nk)) } else { format!("R{}", name(nr)) };
                    println!("  STALEMATES: {}  plays {mv}", fen(wk, wr, bk, true));
                    n += 1;
                }
            }
        }
        println!("  stalemating positions: {n}");
    }
    for (r, n, _ex) in &kinds {
        println!("  {n:5}  {r}");
        if *n <= 40 {
            for i in 0..NPOS {
                let (wk, wr, bk) = unidx(i);
                if !legal_wtm(wk, wr, bk) || composed(wk, wr, bk, c, 7, 7).is_some() {
                    continue;
                }
                let (rx, ry) = (fx(wr), fy(wr));
                let in_corner = (rx == 0 || rx == 7) && (ry == 0 || ry == 7);
                let caged = (0..4).any(|o| {
                    let (k, r2, b) = (xform(o, wk), xform(o, wr), xform(o, bk));
                    fence_state(k, r2, b) && fy(k) < fy(r2)
                });
                let rr = if caged {
                    "inside a cage: the manoeuvre has no move"
                } else if in_corner {
                    "rook in the corner: no cage exists with our king outside"
                } else if adjacent(wr, bk) && !adjacent(wr, wk) {
                    "corner trip: the black king is attacking the rook"
                } else {
                    "corner trip: our own king blocks the path or the square is unsafe"
                };
                if rr == *r {
                    println!("         {}", fen(wk, wr, bk, true));
                }
            }
        }
    }
}

/// Read FENs, print the move Daniel's dictated method plays, or why it cannot.
/// Which rule decides this position?  FENs on stdin, one per line; prints the
/// rule that produced the move.  Every `return` in the quarter method is
/// counted, so the attribution is read off the counters rather than guessed.
/// Every mode the binary accepts.  ONE list: the dispatcher, the exclusivity
/// guard and the test all read it, because a partial second copy once let
/// `qrule cornerstuck` run the latter silently.  (Codex review 8, P2; hoisted
/// to module scope for the test in Codex review 9, P2-17.)
pub const MODES: [&str; 40] = [
    "selftest", "entry", "full", "validate", "cmpmean", "phases", "grind",
    "game", "dtm", "ask", "gaps", "entry3", "cornercage", "fullgaps",
    "cornerstuck", "cornerattacked", "vacate", "cornermate3", "knightpick",
    "bylength", "tiecmp", "prefix", "over50", "setup-probe", "cagecmp",
    "stats", "showcase", "waitcheck", "dither", "quarter-setup",
    "quarter-setup2", "quarter-stall", "failpgn", "failfens", "allmoves",
    "rookattack", "qrule", "qrulelabels", "buildid", "modes",
];

/// The single strict reader for the two public raw-input modes, `qrule` and
/// `game`.  Both used to differ: `qrule` grew field checks review by review
/// while `game` still parsed the placement alone and normalised everything
/// else — a Black-to-act record, a nonzero clock or a malformed fullmove field
/// were all answered as a fresh White-to-act position.  One parser, one
/// contract.  (Codex review 9, P2-15.)
///
/// Returns the pieces, or the reason the record is out of the audited domain:
/// legal White-to-act KRK, complete six-field FEN, fresh clock, no rights.
pub fn strict_record(line: &str) -> Result<(u8, u8, u8), String> {
    let Some((wk, wr, bk)) = parse_fen(line) else {
        return Err("PARSE_FAIL".to_string());
    };
    let fields: Vec<&str> = line.split_whitespace().collect();
    if fields.len() != 6 {
        return Err("OUT_OF_SCOPE (not a complete six-field FEN)".to_string());
    }
    if fields[2] != "-" || fields[3] != "-" {
        return Err("OUT_OF_SCOPE (castling or en-passant rights in a KRK record)".to_string());
    }
    match fields[5].parse::<u32>() {
        Ok(n) if n >= 1 => {}
        _ => return Err("OUT_OF_SCOPE (fullmove number not a positive integer)".to_string()),
    }
    if fields[1] != "w" {
        return Err("OUT_OF_SCOPE (not White to act)".to_string());
    }
    if fields[4] != "0" {
        return Err("OUT_OF_SCOPE (halfmove clock not zero)".to_string());
    }
    if !legal_wtm(wk, wr, bk) {
        return Err("OUT_OF_SCOPE (not a legal KRK position, White to act)".to_string());
    }
    Ok((wk, wr, bk))
}

pub fn qrule_mode(c: Cfg, cage_max: i32, cut_max: i32) {
    let mut input = String::new();
    std::io::Read::read_to_string(&mut std::io::stdin(), &mut input).unwrap();
    for line in input.lines() {
        let line = line.trim();
        if line.is_empty() {
            continue;
        }
        let (wk, wr, bk) = match strict_record(line) {
            Ok(t) => t,
            Err(why) => {
                println!("{why} {line}");
                continue;
            }
        };
        let (mv, rule) = if c.quarter {
            let before: Vec<usize> = (0..QN)
                .map(|s| QFIRES[s].load(std::sync::atomic::Ordering::Relaxed))
                .collect();
            let mv = quarter(wk, wr, bk);
            let fired: Vec<&str> = (0..QN)
                .filter(|&s| QFIRES[s].load(std::sync::atomic::Ordering::Relaxed) > before[s])
                .map(|s| QNAMES[s])
                .collect();
            // the LAST rule that fired is the one that returned: an earlier one
            // may have been consulted and found nothing
            (mv, fired.last().copied().unwrap_or(NO_RULE).to_string())
        } else {
            LAST_HRULE.store(usize::MAX, std::sync::atomic::Ordering::Relaxed);
            // the CLI's depth/cut, not a hardcoded pair: qrule must answer for
            // the configuration the audit runs, or its census describes a
            // different method.  (Self-review, 2026-08-17.)
            let mv = composed(wk, wr, bk, c, cage_max, cut_max);
            let id = LAST_HRULE.load(std::sync::atomic::Ordering::Relaxed);
            (mv, hrule_name(id).to_string())
        };
        let fired: Vec<&str> = Vec::new();
        let _ = &fired;
        let m = match mv {
            Some((nk, nr)) if nk != wk => format!("K{}{}", name(wk), name(nk)),
            Some((_, nr)) => format!("R{}{}", name(wr), name(nr)),
            None => "NO MOVE".to_string(),
        };
        // the LAST rule that fired is the one that returned: an earlier one may
        // have been consulted and found nothing
        println!("{:<40} {:<10} {}", rule, m, line);
    }
}

pub fn ask_mode(c: Cfg) {
    let mut input = String::new();
    std::io::Read::read_to_string(&mut std::io::stdin(), &mut input).unwrap();
    for line in input.lines() {
        let line = line.trim();
        if line.is_empty() {
            continue;
        }
        let Some((wk, wr, bk)) = parse_fen(line) else {
            println!("PARSE_FAIL");
            continue;
        };
        let mut best: Option<(i32, usize)> = None;
        for o in 0..4 {
            let (k, r, b) = (xform(o, wk), xform(o, wr), xform(o, bk));
            if in_cage(k, r, b, 7) {
                let sc = (depth(r), o);
                if best.map_or(true, |x| sc < x) {
                    best = Some(sc);
                }
            }
        }
        let _ = best;
        // use the WHOLE method, not just the cage manoeuvre
        match composed(wk, wr, bk, c, 7, 7) {
            None => println!("UNDEFINED"),
            Some((nk, nr)) => {
                if nk != wk {
                    println!("{}{}", name(wk), name(nk));
                } else {
                    println!("{}{}", name(wr), name(nr));
                }
            }
        }
    }
}

/// One complete game at each requested length, against the longest defence.
pub fn bylength_mode(c: Cfg, cage_max: i32, cut_max: i32) {
    let (val, _, live) = full_solve(c, cage_max, cut_max);
    let mut bm = Vec::new();
    for target in [20i32, 30, 40, 50, 60] {
        // prefer a start with the rook and both kings well apart, for looks
        let mut pick: Option<usize> = None;
        for i in 0..NPOS {
            if !live[i] || val[i] != target {
                continue;
            }
            let (wk, wr, bk) = unidx(i);
            let spread = (fx(wk) - fx(bk)).abs().max((fy(wk) - fy(bk)).abs());
            if spread >= 3 && !is_edge(wr) {
                pick = Some(i);
                break;
            }
            if pick.is_none() {
                pick = Some(i);
            }
        }
        let Some(i) = pick else {
            println!("GAME {target} none");
            continue;
        };
        let (mut wk, mut wr, mut bk) = unidx(i);
        println!("GAME {} {}", val[i], fen(wk, wr, bk, true));
        for _ in 0..200 {
            let Some((nk, nr)) = composed(wk, wr, bk, c, cage_max, cut_max) else {
                break;
            };
            if nk != wk {
                println!("M {}{}", name(wk), name(nk));
            } else {
                println!("M {}{}", name(wr), name(nr));
            }
            black_moves(nk, nr, bk, &mut bm);
            if bm.is_empty() {
                break;
            }
            let mut best = -1;
            let mut pickb = bm[0].0;
            for &(d, _) in &bm {
                let v = val[idx(nk, nr, d)];
                let v = if v < 0 { 1 << 29 } else { v };
                if v > best {
                    best = v;
                    pickb = d;
                }
            }
            println!("M {}{}", name(bk), name(pickb));
            wk = nk;
            wr = nr;
            bk = pickb;
        }
        println!("END");
    }
}

/// Where does the waiting-move tie-break cost the most?
pub fn tiecmp_mode(c: Cfg, cage_max: i32, cut_max: i32) {
    let mut a = c;
    a.tie_near_rook = false; // Daniel's rule
    let mut b = c;
    b.tie_near_rook = true; // the alternative
    let (va, _, live) = full_solve(a, cage_max, cut_max);
    let (vb, _, _) = full_solve(b, cage_max, cut_max);
    let mut best: Vec<(i32, usize)> = Vec::new();
    for i in 0..NPOS {
        if !live[i] || va[i] < 0 || vb[i] < 0 {
            continue;
        }
        best.push((va[i] - vb[i], i));
    }
    best.sort_by_key(|x| std::cmp::Reverse(x.0));
    println!("largest cost of Daniel's tie-break (Daniel's moves minus the alternative):");
    for &(d, i) in best.iter().take(6) {
        let (wk, wr, bk) = unidx(i);
        println!(
            "  +{d:2} moves   Daniel's {:2} vs {:2}   {}",
            va[i],
            vb[i],
            fen(wk, wr, bk, true)
        );
    }
}

/// How much could a better ENTRY buy?  Give White k tablebase-optimal moves and
/// then hand over to the method.  That is an upper bound on any entry rule.
pub fn prefix_mode(c: Cfg, cage_max: i32, cut_max: i32) {
    let (val, _, live) = full_solve(c, cage_max, cut_max);
    let mut g: Vec<i32> = (0..NPOS).map(|i| if live[i] { val[i] } else { -1 }).collect();
    let mut wm = Vec::new();
    let mut bm = Vec::new();
    for k in 0..=8 {
        let (mut worst, mut over, mut worst_i) = (0, 0usize, 0usize);
        for i in 0..NPOS {
            if !live[i] || g[i] < 0 {
                continue;
            }
            if g[i] > worst {
                worst = g[i];
                worst_i = i;
            }
            if g[i] > 50 {
                over += 1;
            }
        }
        let (wk, wr, bk) = unidx(worst_i);
        println!(
            "  {k} optimal move(s) then the method:  worst {worst:2}, over fifty {over:5}   ({})",
            fen(wk, wr, bk, true)
        );
        if k == 8 {
            break;
        }
        // one more optimal ply in front
        let mut ng = g.clone();
        for i in 0..NPOS {
            let (wk, wr, bk) = unidx(i);
            if !live[i] {
                continue;
            }
            white_moves(wk, wr, bk, &mut wm);
            let mut best = i32::MAX;
            for &(nk, nr) in &wm {
                black_moves(nk, nr, bk, &mut bm);
                if bm.is_empty() {
                    if rook_hits(nr, bk, nk) {
                        best = best.min(1);
                    }
                    continue;
                }
                let mut worst_reply = 0;
                let mut ok = true;
                for &(d, cap) in &bm {
                    if cap || g[idx(nk, nr, d)] < 0 {
                        ok = false;
                        break;
                    }
                    worst_reply = worst_reply.max(g[idx(nk, nr, d)]);
                }
                if ok {
                    best = best.min(worst_reply + 1);
                }
            }
            if best < i32::MAX {
                ng[i] = best.min(g[i]);
            }
        }
        g = ng;
    }
}

/// What do the over-fifty positions look like?
pub fn over50_mode(c: Cfg, cage_max: i32, cut_max: i32) {
    let (val, _, live) = full_solve(c, cage_max, cut_max);
    let (mut n, mut kcorner, mut kedge, mut caged, mut narrow, mut kin) =
        (0usize, 0usize, 0usize, 0usize, 0usize, 0usize);
    let mut sample = Vec::new();
    for i in 0..NPOS {
        if !live[i] || val[i] <= 50 {
            continue;
        }
        n += 1;
        let (wk, wr, bk) = unidx(i);
        if is_corner(wk) {
            kcorner += 1;
        }
        if is_edge(wk) {
            kedge += 1;
        }
        // is Black already cut off into a strip, and how wide?
        let mut best: Option<(i32, bool)> = None;
        for o in 0..4 {
            let (k, r, b) = (xform(o, wk), xform(o, wr), xform(o, bk));
            if !fence_state(k, r, b) {
                continue;
            }
            let width = depth(r);
            let king_outside = fy(k) < fy(r);
            if best.map_or(true, |(w, _)| width < w) {
                best = Some((width, king_outside));
            }
        }
        if let Some((w, outside)) = best {
            caged += 1;
            if w <= 2 {
                narrow += 1;
            }
            if !outside {
                kin += 1;
            }
        }
        if sample.len() < 6 {
            sample.push(i);
        }
    }
    println!("positions taking more than fifty moves: {n}");
    println!("  our king in a corner:            {kcorner} ({:.0}%)", 100.0 * kcorner as f64 / n as f64);
    println!("  our king on an edge:             {kedge} ({:.0}%)", 100.0 * kedge as f64 / n as f64);
    println!("  Black already cut off:           {caged} ({:.0}%)", 100.0 * caged as f64 / n as f64);
    println!("    of those, strip <= 2 lines:    {narrow}");
    println!("    of those, our king NOT outside:{kin}");
    for i in sample {
        let (wk, wr, bk) = unidx(i);
        println!("  e.g. {}  ({} moves)", fen(wk, wr, bk, true), val[i]);
    }
}

/// Daniel's proposed setup, evaluated from a fixed White placement:
/// tighten at once to the SMALLEST safe cage with our king outside, then play
/// the method.  Reports the maximum distance to mate over every legal square
/// for the black king.
pub fn setup_probe(c: Cfg, cage_max: i32, cut_max: i32, wk: u8, wr: u8) {
    let (val, _, live) = full_solve(c, cage_max, cut_max);
    let mut bm = Vec::new();
    let (mut n, mut worst_m, mut worst_b, mut worst_plain, mut worst_pb) = (0, 0, 0u8, 0, 0u8);
    let mut rows: Vec<(i32, i32, u8, String, i32)> = Vec::new();
    for bk in 0..64u8 {
        if !legal_wtm(wk, wr, bk) {
            continue;
        }
        n += 1;
        let i = idx(wk, wr, bk);
        let plain = if live[i] { val[i] } else { -1 };
        // the cage we already have, if any
        let mut cur = 99;
        for o in 0..4 {
            let (k, r, b) = (xform(o, wk), xform(o, wr), xform(o, bk));
            if fence_state(k, r, b) && fy(k) < fy(r) {
                cur = cur.min(depth(r));
            }
        }
        // Daniel's setup move: only if it makes the cage strictly SMALLER
        let tighten = smallest_cage(wk, wr, bk)
            .filter(|&(_, size, _)| size < cur)
            .map(|(m, size, _)| (m, size));
        let (mv, size, tot) = match tighten {
            None => ("(no gain)".to_string(), cur, plain),
            Some(((nk, nr), size)) => {
                black_moves(nk, nr, bk, &mut bm);
                let mut w = 0;
                let mut ok = !bm.is_empty();
                for &(d, cap) in &bm {
                    if cap || !live[idx(nk, nr, d)] || val[idx(nk, nr, d)] < 0 {
                        ok = false;
                        break;
                    }
                    w = w.max(val[idx(nk, nr, d)]);
                }
                if bm.is_empty() && rook_hits(nr, bk, nk) {
                    (format!("R{}#", name(nr)), size, 1)
                } else if ok {
                    (format!("R{}", name(nr)), size, w + 1)
                } else {
                    ("(unsafe)".to_string(), size, plain)
                }
            }
        };
        if tot > worst_m {
            worst_m = tot;
            worst_b = bk;
        }
        if plain > worst_plain {
            worst_plain = plain;
            worst_pb = bk;
        }
        rows.push((tot, plain, bk, mv, size));
    }
    println!(
        "White king {}, rook {} - {n} legal squares for the black king",
        name(wk),
        name(wr)
    );
    println!(
        "  method as it stands:            worst {worst_plain} moves  (black king on {})",
        name(worst_pb)
    );
    println!(
        "  with your tighten-first setup:  worst {worst_m} moves  (black king on {})",
        name(worst_b)
    );
    rows.sort_by_key(|r| (fy(r.2), fx(r.2)));
    println!("  black square | setup move | cage | moves | method alone");
    for (tot, plain, bk, mv, size) in rows.iter() {
        println!(
            "     {:>3}        {:6}      {}      {:2}        {:2}",
            name(*bk), mv, size, tot, plain
        );
    }
}

/// Evaluate every cage-tightening move available in one position.
pub fn cagecmp_mode(c: Cfg, cage_max: i32, cut_max: i32, wk: u8, wr: u8, bk: u8) {
    let (val, _, live) = full_solve(c, cage_max, cut_max);
    let mut wm = Vec::new();
    let mut bm = Vec::new();
    let i = idx(wk, wr, bk);
    println!("{}   method alone: {} moves", fen(wk, wr, bk, true), val[i]);
    white_moves(wk, wr, bk, &mut wm);
    let mut rows: Vec<(i32, String, i32, &str)> = Vec::new();
    for &(nk, nr) in &wm {
        if nk != wk || !rook_safe(nr, bk, nk) || stalemates(nk, nr, bk) {
            continue;
        }
        let mut best: Option<(i32, bool)> = None;
        for o in 0..4 {
            let (k, r, b) = (xform(o, nk), xform(o, nr), xform(o, bk));
            if fence_state(k, r, b) && fy(k) < fy(r) {
                let key = (depth(r), o >= 2);
                if best.map_or(true, |x| key < x) {
                    best = Some(key);
                }
            }
        }
        let Some((size, is_file)) = best else { continue };
        black_moves(nk, nr, bk, &mut bm);
        let mut w = 0;
        let mut ok = !bm.is_empty();
        for &(d, cap) in &bm {
            if cap || !live[idx(nk, nr, d)] || val[idx(nk, nr, d)] < 0 {
                ok = false;
                break;
            }
            w = w.max(val[idx(nk, nr, d)]);
        }
        if ok {
            rows.push((w + 1, format!("R{}", name(nr)), size, if is_file { "files" } else { "ranks" }));
        }
    }
    rows.sort();
    println!("  every safe caging move, best first:");
    for (tot, mv, size, kind) in rows.iter().take(8) {
        println!("    {mv:5} -> {size} {kind:5}  = {tot} moves");
    }
}

/// How often does the tightening rule fire, and what is the move mix?
pub fn stats_mode(c: Cfg, cage_max: i32, cut_max: i32) {
    let mut no_t = c;
    no_t.tighten = false;
    let (val_no, _, live) = full_solve(no_t, cage_max, cut_max);
    let (val, _, _) = full_solve(c, cage_max, cut_max);
    let (mut caged, mut can_tighten, mut old_long, mut old_long_t) = (0usize, 0usize, 0usize, 0usize);
    let (mut rook, mut king, mut fires) = (0usize, 0usize, 0usize);
    for i in 0..NPOS {
        if !live[i] {
            continue;
        }
        let (wk, wr, bk) = unidx(i);
        let mut cur = 99;
        for o in 0..4 {
            let (k, r, b) = (xform(o, wk), xform(o, wr), xform(o, bk));
            if fence_state(k, r, b) && fy(k) < fy(r) {
                cur = cur.min(depth(r));
            }
        }
        let tight = smallest_cage(wk, wr, bk).filter(|&(_, size, _)| size < cur);
        if cur < 99 {
            caged += 1;
            if tight.is_some() {
                can_tighten += 1;
            }
        }
        if val_no[i] > 50 {
            old_long += 1;
            if tight.is_some() {
                old_long_t += 1;
            }
        }
        if let Some((nk, _)) = composed(wk, wr, bk, c, cage_max, cut_max) {
            if nk == wk {
                rook += 1;
            } else {
                king += 1;
            }
        }
        if tight.is_some() && cur < 99 {
            fires += 1;
        }
    }
    println!("positions where Black is already caged:        {caged}");
    println!("  of those, a strictly smaller cage exists:    {can_tighten} ({:.1}%)",
        100.0 * can_tighten as f64 / caged as f64);
    println!("positions that used to take over fifty moves:  {old_long}");
    println!("  of those, a tightening was available at once:{old_long_t} ({:.1}%)",
        100.0 * old_long_t as f64 / old_long.max(1) as f64);
    println!("move mix over all positions: rook {rook}, king {king}");
    let _ = (fires, val);
}

/// Showcase games: Black need not defend best, only make the game interesting.
pub fn showcase_mode(c: Cfg, cage_max: i32, cut_max: i32) {
    // one greedy Black policy per quantity we want to stretch, plus a random one
    let names = [
        "most distinct squares for the black king",
        "longest total rook travel",
        "most white king moves",
        "most white rook moves",
    ];
    let mut best: Vec<(i32, u8, u8, u8, Vec<(u8, u8)>)> = vec![(-1, 0, 0, 0, Vec::new()); 4];
    let mut bm = Vec::new();
    let mut seed: u64 = 0x2545F4914F6CDD1D;
    for policy in 0..6 {
        for start in 0..NPOS {
            let (swk, swr, sbk) = unidx(start);
            if !legal_wtm(swk, swr, sbk) {
                continue;
            }
            let (mut wk, mut wr, mut bk) = (swk, swr, sbk);
            let mut moves: Vec<(u8, u8)> = Vec::new();
            let mut seen = [false; 64];
            seen[bk as usize] = true;
            let (mut travel, mut kmoves, mut rmoves) = (0i32, 0i32, 0i32);
            let mut ok = false;
            for _ in 0..90 {
                let Some((nk, nr)) = composed(wk, wr, bk, c, cage_max, cut_max) else {
                    break;
                };
                if nk != wk {
                    kmoves += 1;
                } else {
                    rmoves += 1;
                    travel += (fx(nr) - fx(wr)).abs() + (fy(nr) - fy(wr)).abs();
                }
                moves.push((nk, nr));
                black_moves(nk, nr, bk, &mut bm);
                if bm.is_empty() {
                    ok = rook_hits(nr, bk, nk);
                    wk = nk;
                    wr = nr;
                    break;
                }
                // Black's choice
                seed = seed.wrapping_mul(6364136223846793005).wrapping_add(1442695040888963407);
                let r = (seed >> 33) as usize;
                let mut pick = bm[0].0;
                let mut bestk = i32::MIN;
                for (n, &(d, cap)) in bm.iter().enumerate() {
                    if cap {
                        continue;
                    }
                    let score = match policy {
                        0 => {
                            (if seen[d as usize] { 0 } else { 100 })
                                + (fx(d) - fx(nk)).abs().max((fy(d) - fy(nk)).abs())
                        }
                        1 => -((fx(d) - fx(nr)).abs().max((fy(d) - fy(nr)).abs())),
                        2 => (fx(d) - fx(nr)).abs().max((fy(d) - fy(nr)).abs()),
                        3 => -((fx(d) - fx(nr)).abs().max((fy(d) - fy(nr)).abs())) * 2
                            + (fx(d) - fx(nk)).abs().max((fy(d) - fy(nk)).abs()),
                        _ => ((r >> (n * 3)) & 7) as i32,
                    };
                    if score > bestk {
                        bestk = score;
                        pick = d;
                    }
                }
                moves.push((pick, 255)); // marker: Black move to `pick`
                wk = nk;
                wr = nr;
                bk = pick;
                seen[bk as usize] = true;
            }
            if !ok {
                continue;
            }
            let distinct = seen.iter().filter(|&&b| b).count() as i32;
            let vals = [distinct, travel, kmoves, rmoves];
            for m in 0..4 {
                if vals[m] > best[m].0 {
                    best[m] = (vals[m], swk, swr, sbk, moves.clone());
                }
            }
        }
    }
    for m in 0..4 {
        let (v, wk, wr, bk, moves) = &best[m];
        println!("SHOW {} {} {}", m, v, fen(*wk, *wr, *bk, true));
        println!("TITLE {}", names[m]);
        let (mut cwk, mut cwr, mut cbk) = (*wk, *wr, *bk);
        for &(a, b) in moves {
            if b == 255 {
                println!("M {}{}", name(cbk), name(a));
                cbk = a;
            } else {
                if a != cwk {
                    println!("M {}{}", name(cwk), name(a));
                } else {
                    println!("M {}{}", name(cwr), name(b));
                }
                cwk = a;
                cwr = b;
            }
        }
        println!("END");
    }
}

/// Is a rook waiting move always available when Black is caged?
pub fn waitcheck_mode() {
    let (mut caged, mut none, mut only_defended, mut ex) = (0usize, 0usize, 0usize, 0usize);
    for i in 0..NPOS {
        let (wk, wr, bk) = unidx(i);
        if !legal_wtm(wk, wr, bk) {
            continue;
        }
        // any orientation in which Black is cut off with our king outside
        let mut is_caged = false;
        for o in 0..4 {
            let (k, r, b) = (xform(o, wk), xform(o, wr), xform(o, bk));
            if fence_state(k, r, b) && fy(k) < fy(r) {
                is_caged = true;
            }
        }
        if !is_caged {
            continue;
        }
        caged += 1;
        // safe squares along the rook's own lines that keep the same cut
        let mut any = false;
        let mut any_undefended = false;
        let mut wm = Vec::new();
        white_moves(wk, wr, bk, &mut wm);
        for &(nk, nr) in &wm {
            if nk != wk {
                continue;
            }
            // same line, i.e. a genuine waiting move on the fence
            if fx(nr) != fx(wr) && fy(nr) != fy(wr) {
                continue;
            }
            if !rook_safe(nr, bk, nk) || stalemates(nk, nr, bk) {
                continue;
            }
            any = true;
            if !adjacent(nr, bk) {
                any_undefended = true;
            }
        }
        if !any {
            if none == 0 {
                ex = i;
            }
            none += 1;
        } else if !any_undefended {
            only_defended += 1;
        }
    }
    println!("positions with Black caged and our king outside: {caged}");
    println!("  no safe rook waiting move at all:              {none}");
    println!("  only ones our own king has to defend:          {only_defended}");
    if none > 0 {
        let (wk, wr, bk) = unidx(ex);
        println!("  e.g. {}", fen(wk, wr, bk, true));
    }
}

/// How often does White move the rook twice running because Black attacked it?
pub fn dither_mode(c: Cfg, cage_max: i32, cut_max: i32) {
    let (val, _, live) = full_solve(c, cage_max, cut_max);
    let mut bm = Vec::new();
    let (mut games, mut dither, mut moves) = (0usize, 0usize, 0usize);
    for start in 0..NPOS {
        let (mut wk, mut wr, mut bk) = unidx(start);
        if !live[start] || val[start] < 0 {
            continue;
        }
        games += 1;
        let mut prev_rook = false;
        for _ in 0..90 {
            let Some((nk, nr)) = composed(wk, wr, bk, c, cage_max, cut_max) else { break };
            let is_rook = nk == wk;
            moves += 1;
            // rook move forced by an attack, straight after another rook move
            if is_rook && prev_rook && adjacent(wr, bk) {
                dither += 1;
            }
            prev_rook = is_rook;
            black_moves(nk, nr, bk, &mut bm);
            if bm.is_empty() { break }
            let mut best = -1; let mut pick = bm[0].0;
            for &(d, _) in &bm {
                let v = val[idx(nk, nr, d)];
                let v = if v < 0 { 1 << 29 } else { v };
                if v > best { best = v; pick = d }
            }
            wk = nk; wr = nr; bk = pick;
        }
    }
    println!("  games {games}, white moves {moves}, rook chased straight after a rook move: {dither} ({:.2}% of moves)",
        100.0 * dither as f64 / moves as f64);
}

/// Daniel's quarter-board setup, dictated 2026-08-13: does it always work?
/// Target = the square one step along our king's file, nearer the centre.
/// Route = two rook moves; vertical first if both routes are sound.
pub fn quarter_setup2_mode() {
    let (mut n, mut done, mut one, mut two, mut fail) = (0usize, 0usize, 0usize, 0usize, 0usize);
    let mut ex = 0usize;
    let mut byt = [0usize; 4];
    for i in 0..NPOS {
        let (wk, wr, bk) = unidx(i);
        if !legal_wtm(wk, wr, bk) {
            continue;
        }
        n += 1;
        if adjacent(wk, wr) {
            done += 1;
            continue;
        }
        let leg_ok = |from: u8, to: u8| -> bool {
            if to == wk || to == bk {
                return false;
            }
            let (dx, dy) = ((fx(to) - fx(from)).signum(), (fy(to) - fy(from)).signum());
            if dx != 0 && dy != 0 {
                return false;
            }
            let (mut x, mut y) = (fx(from) + dx, fy(from) + dy);
            while (x, y) != (fx(to), fy(to)) {
                let sq = mk(x, y);
                if sq == wk || sq == bk {
                    return false;
                }
                x += dx;
                y += dy;
            }
            rook_safe(to, bk, wk)
        };
        // the four orthogonal neighbours of our king
        let (kx, ky) = (fx(wk), fy(wk));
        let mut targets: Vec<(u8, usize)> = Vec::new(); // (square, kind: 0 file-centre, 1 side, 2 file-other)
        let up = ky + 1;
        let down = ky - 1;
        let centre_first = if !on(kx, up) {
            down
        } else if !on(kx, down) {
            up
        } else if ((up as f64) - 3.5).abs() < ((down as f64) - 3.5).abs() {
            up
        } else {
            down
        };
        if on(kx, centre_first) {
            targets.push((mk(kx, centre_first), 0));
        }
        let mut sides: Vec<u8> = Vec::new();
        for dx in [-1i32, 1] {
            if on(kx + dx, ky) {
                sides.push(mk(kx + dx, ky));
            }
        }
        sides.sort_by_key(|&s| (fx(s) - fx(wr)).abs() + (fy(s) - fy(wr)).abs());
        for s in sides {
            targets.push((s, 1));
        }
        let other = 2 * ky - centre_first;
        if on(kx, other) {
            targets.push((mk(kx, other), 2));
        }
        // 2: one sound move to any protected square, nearest to the rook
        let mut best_one: Option<(i32, u8)> = None;
        for &(t, _) in &targets {
            if (fx(t) == fx(wr) || fy(t) == fy(wr)) && leg_ok(wr, t) {
                let d = (fx(t) - fx(wr)).abs() + (fy(t) - fy(wr)).abs();
                if best_one.map_or(true, |(bd, _)| d < bd) {
                    best_one = Some((d, t));
                }
            }
        }
        if best_one.is_some() {
            one += 1;
            continue;
        }
        // 3: two-move routes, targets in Daniel's order
        let mut got = None;
        for &(t, kind) in &targets {
            let (tx, ty) = (fx(t), fy(t));
            let (rx, ry) = (fx(wr), fy(wr));
            let via_v = mk(rx, ty);
            let via_h = mk(tx, ry);
            if rx != tx && leg_ok(wr, via_v) && leg_ok(via_v, t) {
                got = Some(kind);
                break;
            }
            if ry != ty && leg_ok(wr, via_h) && leg_ok(via_h, t) {
                got = Some(kind);
                break;
            }
        }
        match got {
            Some(k) => {
                two += 1;
                byt[k] += 1;
            }
            None => {
                if fail == 0 {
                    ex = i;
                }
                fail += 1;
            }
        }
    }
    println!("legal positions: {n}");
    println!("  rook already protected:                    {done}");
    println!("  one sound move to a protected square:      {one}");
    println!("  two moves needed, and a route exists:      {two}");
    println!("      via the centre-ward file square:       {}", byt[0]);
    println!("      via a side square:                     {}", byt[1]);
    println!("      via the other file square:             {}", byt[2]);
    println!("  STILL NO ROUTE:                            {fail}");
    if fail > 0 {
        let (wk, wr, bk) = unidx(ex);
        println!("    e.g. {}", fen(wk, wr, bk, true));
    }
}

pub fn quarter_setup_mode() {
    let (mut n, mut occupied, mut none_ok, mut one_ok, mut both_ok, mut already) =
        (0usize, 0usize, 0usize, 0usize, 0usize, 0usize);
    let (mut ex_none, mut ex_occ) = (0usize, 0usize);
    let mut causes: Vec<(String, usize, usize)> = Vec::new();
    for i in 0..NPOS {
        let (wk, wr, bk) = unidx(i);
        if !legal_wtm(wk, wr, bk) {
            continue;
        }
        n += 1;
        // the target: one step along the king's file, toward the middle rank
        let (kx, ky) = (fx(wk), fy(wk));
        let up = ky + 1;
        let down = ky - 1;
        let ty = if !on(kx, up) {
            down
        } else if !on(kx, down) {
            up
        } else if ((up as f64) - 3.5).abs() < ((down as f64) - 3.5).abs() {
            up
        } else {
            down
        };
        let target = mk(kx, ty);
        if target == bk {
            if occupied == 0 {
                ex_occ = i;
            }
            occupied += 1;
            continue;
        }
        if target == wr {
            already += 1;
            continue;
        }
        let (rx, ry) = (fx(wr), fy(wr));
        let (tx, ty2) = (fx(target), fy(target));
        // a route leg is sound if the path is clear, the square is free, and
        // the rook is not capturable there
        let leg_ok = |from: u8, to: u8| -> bool {
            if to == wk || to == bk {
                return false;
            }
            let (dx, dy) = ((fx(to) - fx(from)).signum(), (fy(to) - fy(from)).signum());
            let (mut x, mut y) = (fx(from) + dx, fy(from) + dy);
            while (x, y) != (fx(to), fy(to)) {
                let sq = mk(x, y);
                if sq == wk || sq == bk {
                    return false;
                }
                x += dx;
                y += dy;
            }
            rook_safe(to, bk, wk)
        };
        if rx == tx || ry == ty2 {
            // one move away
            if leg_ok(wr, target) {
                already += 1;
                continue;
            }
        }
        let via_v = mk(rx, ty2); // along the rook's file first
        let via_h = mk(tx, ry); // across the rook's rank first
        let v_ok = rx != tx && leg_ok(wr, via_v) && leg_ok(via_v, target);
        let h_ok = ry != ty2 && leg_ok(wr, via_h) && leg_ok(via_h, target);
        match (v_ok, h_ok) {
            (true, true) => both_ok += 1,
            (true, false) | (false, true) => one_ok += 1,
            (false, false) => {
                if none_ok == 0 {
                    ex_none = i;
                }
                none_ok += 1;
                // why?
                let why = |via: u8, same: bool| -> &'static str {
                    if same {
                        "route degenerate"
                    } else if via == wk || via == bk {
                        "corner square occupied by a king"
                    } else if !leg_ok(wr, via) {
                        "first leg blocked or the rook would hang"
                    } else {
                        "second leg blocked"
                    }
                };
                let a = why(via_v, rx == tx);
                let b = why(via_h, ry == ty2);
                let key = if a == b { a.to_string() } else { format!("{a} / {b}") };
                match causes.iter_mut().find(|c: &&mut (String, usize, usize)| c.0 == key) {
                    Some(c) => c.1 += 1,
                    None => causes.push((key, 1, i)),
                }
            }
        }
    }
    println!("legal positions: {n}");
    println!("  rook already on the target, or one move away and sound: {already}");
    println!("  both L-routes sound:                                   {both_ok}");
    println!("  exactly one route sound:                               {one_ok}");
    println!("  NEITHER route sound:                                   {none_ok}");
    if none_ok > 0 {
        let (wk, wr, bk) = unidx(ex_none);
        println!("    e.g. {}", fen(wk, wr, bk, true));
    }
    causes.sort_by_key(|c| std::cmp::Reverse(c.1));
    for (k, n2, ex) in &causes {
        let (wk, wr, bk) = unidx(*ex);
        println!("      {n2:5}  {k}");
        println!("             e.g. {}", fen(wk, wr, bk, true));
    }
    println!("  black king standing ON the target square:              {occupied}");
    if occupied > 0 {
        let (wk, wr, bk) = unidx(ex_occ);
        println!("    e.g. {}", fen(wk, wr, bk, true));
    }
}

/// For the quarter method: how small is Daniel's box when the game stalls?
pub fn quarter_stall_mode(c: Cfg) {
    let (val, _, live) = full_solve(c, 7, 7);
    let mut hist = std::collections::BTreeMap::new();
    let mut bm = Vec::new();
    for start in 0..NPOS {
        if !live[start] || val[start] >= 0 {
            continue;
        }
        let (mut wk, mut wr, mut bk) = unidx(start);
        let mut seen = std::collections::HashSet::new();
        for _ in 0..200 {
            if !seen.insert((wk, wr, bk)) {
                break;
            }
            let Some((nk, nr)) = composed(wk, wr, bk, c, 7, 7) else { break };
            black_moves(nk, nr, bk, &mut bm);
            if bm.is_empty() { break }
            let mut best = -1; let mut pick = bm[0].0;
            for &(d, _) in &bm {
                let v = val[idx(nk, nr, d)];
                let v = if v < 0 { 1 << 29 } else { v };
                if v > best { best = v; pick = d }
            }
            wk = nk; wr = nr; bk = pick;
        }
        *hist.entry(box_area(wr, bk)).or_insert(0usize) += 1;
    }
    println!("  box size where the game settles into repetition:");
    let tot: usize = hist.values().sum();
    let mut acc = 0;
    for (a, n) in hist.iter().rev().take(8) {
        acc += n;
        println!("    {a:3} squares: {n:6}");
    }
    let _ = (acc, tot);
}

/// Emit failing games automatically: a spread of starts that never mate.
pub fn failing_pgn_mode(c: Cfg, cage_max: i32, cut_max: i32) {
    let (val, _, live) = full_solve(c, cage_max, cut_max);
    let mut picks: Vec<usize> = Vec::new();
    // take failures with varied geometry: black central, edge, corner; rook near/far
    let mut want = [false; 4];
    for i in 0..NPOS {
        if !live[i] || val[i] >= 0 {
            continue;
        }
        let (wk, wr, bk) = unidx(i);
        let kind = if is_corner(bk) {
            0
        } else if is_edge(bk) {
            1
        } else if is_edge(wr) {
            2
        } else {
            3
        };
        if !want[kind] {
            want[kind] = true;
            picks.push(i);
        }
        if picks.len() >= 4 {
            break;
        }
    }
    let mut bm = Vec::new();
    for i in picks {
        let (mut wk, mut wr, mut bk) = unidx(i);
        println!("GAME 0 {}", fen(wk, wr, bk, true));
        let mut seen = std::collections::HashSet::new();
        for _ in 0..60 {
            if !seen.insert((wk, wr, bk)) {
                break;
            }
            let Some((nk, nr)) = composed(wk, wr, bk, c, cage_max, cut_max) else { break };
            if nk != wk {
                println!("M {}{}", name(wk), name(nk));
            } else {
                println!("M {}{}", name(wr), name(nr));
            }
            black_moves(nk, nr, bk, &mut bm);
            if bm.is_empty() {
                break;
            }
            let mut best = -1;
            let mut pick = bm[0].0;
            for &(d, _) in &bm {
                let v = val[idx(nk, nr, d)];
                let v = if v < 0 { 1 << 29 } else { v };
                if v > best {
                    best = v;
                    pick = d;
                }
            }
            println!("M {}{}", name(bk), name(pick));
            wk = nk;
            wr = nr;
            bk = pick;
        }
        println!("END");
    }
}

/// Recognise and play Daniel's corner mate pattern, independent of the
/// general quarter/half-board machinery. `None` if the position does not
/// match any of the pattern's recognised states.
// ------------------------------------------------- the corner mate pattern
//
// Daniel, 2026-09-07: an independent pattern, not part of the quarter
// method's general machinery — recognised and played directly from its own
// geometry, the same way rule 1 (mate in one) already stands apart from the
// rest of the method.  Two shapes, both Daniel's, both verified move-by-move in
// python-chess before this was written:
//
//   [FEN "k7/2R5/2K5/8/8/8/8/8 w - - 0 1"]
//   1. Kb6 Kb8 2. Rc6 Ka8 3. Rc8#
//
//   [FEN "1k6/2R5/2K5/8/8/8/8/8 w - - 0 1"]
//   1. Kb6 Ka8 2. Rc8#
//
// Normalised frame: the corner is a8, the rook already stands on c7 (two
// files in, one rank down) with the king one king-step from b6 (the same
// knight-distance support square the KQK corner pattern uses, dx=1,dy=2 from
// the corner). From there:
//   - if the black king is not yet forced all the way in, the king steps to
//     b6 first;
//   - with the king on b6 and the black king on b8 (forced out of the
//     corner, not yet back in), the rook has to make ONE waiting move first
//     — c7 to c6, staying on the same file, dropping to the king's rank —
//     because c8 is only two files from the corner but adjacent to b8 and
//     UNDEFENDED there (b6 does not defend c8: dx=1,dy=2), so playing it
//     immediately loses the rook to Kxc8. Measured directly, 2026-09-07:
//     [FEN "1k6/2R5/1K6/8/8/8/8/8 w - - 2 2"] -> Rc8 is legal but NOT mate,
//     because Black just takes the rook.
//   - with the black king back at the corner, the rook (wherever the
//     waiting move left it, c6 or — if no waiting move was ever needed —
//     still at c7) delivers mate on c8, now safe: two files from the corner,
//     never adjacent to it.
//
// Covers all 4 corners AND both axes (black confined along the corner's rank
// or its file) via the full 8-element board symmetry — not just the 4
// rotations `xform` already uses elsewhere in this file, since this pattern
// is symmetric under the rank/file transpose too and nothing here should be
// entangled with that shared, method-specific machinery.  Verified at the h1
// corner (both shapes) and at a1 confined along the file, in addition to the
// two a8 games Daniel gave.
pub fn corner_mate_pattern(wk: u8, wr: u8, bk: u8) -> Option<(u8, u8)> {
    let corner = mk(0, 7); // a8 in the normalised frame
    let adj_sq = mk(1, 7); // b8
    let support = mk(1, 5); // b6 — knight-distance from the corner
    let ready = mk(2, 6); // c7 — the rook's starting square for the pattern
    let waiting = mk(2, 5); // c6 — the rook's one waiting-move square
    let mate_sq = mk(2, 7); // c8 — where the rook delivers mate

    for o in 0..8 {
        let (k, r, b) = (inv_xform8(o, wk), inv_xform8(o, wr), inv_xform8(o, bk));
        if b != corner && b != adj_sq {
            continue;
        }
        // Mate: black king back at the corner, our king in support, the
        // rook at either square it could be on by this point (c7 if no
        // waiting move was ever needed, c6 if it was).
        if b == corner && k == support && (r == ready || r == waiting) {
            let dest = xform8(o, mate_sq);
            let mut bm = Vec::new();
            black_moves(wk, dest, bk, &mut bm);
            if bm.is_empty() && rook_hits(dest, bk, wk) {
                return Some((wk, dest));
            }
        }
        // Waiting move: black forced out to the adjacent square, our king
        // already in support, the rook still on its start square.
        if b == adj_sq && k == support && r == ready {
            let dest = xform8(o, waiting);
            if rook_safe(dest, bk, wk) && !stalemates(wk, dest, bk) {
                return Some((wk, dest));
            }
        }
        // Approach: the rook hasn't moved yet and our king is one king-step
        // from the support square (not there yet) — the pattern's only
        // multi-move state, matching both of Daniel's games starting a move
        // before the king reaches b6.
        if r == ready && k != support && adjacent(k, support) {
            let dest = xform8(o, support);
            if !stalemates(dest, wr, bk) {
                return Some((dest, wr));
            }
        }
    }
    None
}

pub fn selftest() {
    let mut n = 0usize;
    for i in 0..NPOS {
        let (wk, wr, bk) = unidx(i);
        if legal_wtm(wk, wr, bk) {
            n += 1;
        }
    }
    println!("legal KRK positions, White to move, rook present = {n}");
    println!("  published reference (docs/kr-methods-exhaustive.md) = 175168");
    // ASSERT, do not merely print beside the reference: this exited 0 even if
    // the root count changed.  (Codex review 6, P2.)
    let mut failures: Vec<String> = Vec::new();
    if n != 175168 {
        failures.push(format!("legal root count {n}, expected 175168"));
    }
    let (wtm, _btm) = optimal_dtm();
    let mut worst = -1i16;
    let mut worst_i = 0;
    let mut unsolved = 0;
    for i in 0..NPOS {
        let (wk, wr, bk) = unidx(i);
        if !legal_wtm(wk, wr, bk) {
            continue;
        }
        if wtm[i] < 0 {
            unsolved += 1;
        } else if wtm[i] > worst {
            worst = wtm[i];
            worst_i = i;
        }
    }
    let (wk, wr, bk) = unidx(worst_i);
    println!(
        "optimal play: unsolved={unsolved} longest={} plies = {} white moves ({})",
        worst,
        (worst + 1) / 2,
        fen(wk, wr, bk, true)
    );
    println!("  published reference: KRK is mate in at most 16 white moves");
    if unsolved != 0 {
        failures.push(format!("{unsolved} legal roots unsolved under optimal play"));
    }
    if worst != 31 {
        failures.push(format!("optimal worst case {worst} plies, expected 31"));
    }
    // the two shipped methods, asserted rather than described
    for (tag, cfg, want_mean, want_worst) in [
        // 16.373 -> 16.322, 2026-09-06: rule 44 (mate in one, ahead of
        // everything) added to the half-board method by Daniel's own
        // instruction.  Worst case unchanged at 33; conversion unchanged at
        // 175,168/175,168 — re-stamped, not silently left stale.
        ("--daniel", daniel_cfg(), 16.322_f64, 33i32),
        ("--quarter", { let mut c = Cfg::default(); c.quarter = true; c }, 21.006, 32),
    ] {
        // 7/7, the configuration the official wrappers force: a regression
        // check must run what the evidence path runs.  (Codex review 7, P2.)
        let (val, _why, live) = full_solve(cfg, 7, 7);
        let (mut tot, mut ok, mut worst_m, mut sum) = (0usize, 0usize, 0i32, 0i64);
        for i in 0..NPOS {
            if !live[i] {
                continue;
            }
            tot += 1;
            if val[i] >= 0 {
                ok += 1;
                sum += val[i] as i64;
                worst_m = worst_m.max(val[i]);
            }
        }
        let mean = sum as f64 / ok as f64;
        println!("  {tag}: {ok}/{tot} mated, mean {mean:.3}, worst {worst_m}");
        if ok != tot {
            failures.push(format!("{tag} converts {ok}/{tot}, expected all"));
        }
        if worst_m != want_worst {
            failures.push(format!("{tag} worst case {worst_m}, expected {want_worst}"));
        }
        if (mean - want_mean).abs() > 0.001 {
            failures.push(format!("{tag} mean {mean:.3}, expected {want_mean:.3}"));
        }
    }
    let illegal = ILLEGAL_OUTPUT.load(std::sync::atomic::Ordering::Relaxed);
    if illegal != 0 {
        failures.push(format!("{illegal} illegal controller outputs"));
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

pub fn trace(start: (u8, u8, u8), c: Cfg, vals: &[i32], full: bool, cage_max: i32, cut_max: i32) {
    let (mut wk, mut wr, mut bk) = start;
    let mut bm = Vec::new();
    println!("trace from {}", fen(wk, wr, bk, true));
    for ply in 0..120 {
        if !full && !fence_state(wk, wr, bk) {
            println!("  [{ply}] not a fence state");
            return;
        }
        let m = if full {
            let cage = (0..4).find(|&o| {
                in_cage(xform(o, wk), xform(o, wr), xform(o, bk), cage_max)
            });
            let tag = match cage {
                None => "SETUP".to_string(),
                Some(o) => {
                    let (k, r, b) = (xform(o, wk), xform(o, wr), xform(o, bk));
                    if depth(r) <= 4 {
                        format!("LOOP:{}(obsolete-labels)", controller_rule(k, r, b, c))
                    } else if convert(k, r, b).is_some() {
                        "RECUT".to_string()
                    } else {
                        format!("DEEP:{}(obsolete-labels)", controller_rule(k, r, b, c))
                    }
                }
            };
            println!("RULE {tag}");
            composed(wk, wr, bk, c, cage_max, cut_max)
        } else {
            controller(wk, wr, bk, c)
        };
        let Some((nk, nr)) = m else {
            println!("  [{ply}] NO MOVE  {}", fen(wk, wr, bk, true));
            return;
        };
        let what = if nk != wk {
            format!("K{}", name(nk))
        } else {
            format!("R{}", name(nr))
        };
        if nk != wk {
            println!("UCI {}{}", name(wk), name(nk));
        } else {
            println!("UCI {}{}", name(wr), name(nr));
        }
        black_moves(nk, nr, bk, &mut bm);
        if bm.is_empty() {
            println!(
                "  {}. {what}{}",
                ply / 2 + 1,
                if rook_hits(nr, bk, nk) { "#" } else { " stalemate" }
            );
            return;
        }
        // black plays the reply that maximises the method's remaining length
        let mut pick = bm[0].0;
        let mut best = -1;
        for &(d, cap) in &bm {
            if cap {
                pick = d;
                break;
            }
            let v = vals[idx(nk, nr, d)];
            let v = if v < 0 { 1 << 29 } else { v };
            if v > best {
                best = v;
                pick = d;
            }
        }
        println!("UCI {}{}", name(bk), name(pick));
        println!("  {}. {what} K{}", ply / 2 + 1, name(pick));
        wk = nk;
        wr = nr;
        bk = pick;
    }
}

pub fn main() {
    let args: Vec<String> = env::args().collect();
    let mut c = Cfg::default();
    let mut max_depth = 4;
    let mut cut_max = 4;
    let mut king_outside = true;
    let mut strict_entry = false;
    let mut do_selftest = false;
    let mut do_entry = false;
    let mut do_full = false;
    // modes are recorded here and run AFTER every flag is parsed, so the
    // result can never depend on argument order (Codex review 1, P1)
    let mut late: Option<&str> = None;
    let mut do_validate = false;
    let mut do_game = false;
    let mut do_dtm = false;
    let mut do_ask = false;
    let mut do_qrule = false;
    let mut do_qrulelabels = false;
    let mut do_buildid = false;
    let mut do_modes = false;
    let mut do_gaps = false;
    let mut do_entry3 = false;
    let mut do_cc = false;
    let mut do_fg = false;
    let mut do_cs = false;
    let mut do_ca = false;
    let mut do_vac = false;
    let mut do_cm3 = false;
    let mut do_kp = false;
    let mut do_bl = false;
    let mut do_tc = false;
    let mut do_pf = false;
    let mut do_o5 = false;
    let mut do_sp = false;
    let mut do_cc2 = false;
    let mut do_st = false;
    let mut do_sh = false;
    let mut do_wc = false;
    let mut do_di = false;
    let mut do_qs = false;
    let mut do_qs2 = false;
    let mut do_qst = false;
    let mut do_fp = false;
    let mut do_ff = false;
    let mut trace_fen: Option<String> = None;
    // PRESETS FIRST, whatever their position on the command line.  `--daniel`
    // and `--repaired` replace the whole configuration, so `--no-manhattan
    // --daniel` silently restored Manhattan while `--daniel --no-manhattan`
    // did not.  (Codex review 2, P2.)
    //
    // The first pass alone did NOT make order irrelevant, because it walked
    // argv in order: `--daniel` replaces the whole configuration while
    // `--repaired` mutates five fields, so whichever came last won.  The action
    // maps were identical either way, but 35,268 of the 175,168 `qrule` records
    // carried a different rule label — an evidence-identity defect invisible to
    // an action-only check.  (Codex review 18, P2-9.)
    //
    // The presets are now DETECTED first and applied in one fixed semantic
    // order — the whole-configuration preset, then the field mutations — so
    // command-line position cannot change the result.
    let want_daniel = args[1..].iter().any(|a| a == "--daniel");
    let want_repaired = args[1..].iter().any(|a| a == "--repaired");
    if want_daniel {
        c = daniel_cfg();
    }
    if want_repaired {
        c.tempo = true;
        c.avoid_stalemate = true;
        c.squeeze = true;
        c.keep_away = true;
        c.king_off_fence = true;
        strict_entry = true;
    }
    for a in &args[1..] {
        match a.as_str() {
            "selftest" => do_selftest = true,
            "entry" => do_entry = true,
            "full" => do_full = true,
            "validate" => do_validate = true,
            "cmpmean" => late = Some("cmpmean"),
            "phases" => late = Some("phases"),
            "grind" => late = Some("grind"),
            "game" => do_game = true,
            "dtm" => do_dtm = true,
            "ask" => do_ask = true,
            "qrule" => do_qrule = true,
            "qrulelabels" => do_qrulelabels = true,
            "buildid" => do_buildid = true,
            "modes" => do_modes = true,
            "gaps" => do_gaps = true,
            "entry3" => do_entry3 = true,
            "cornercage" => do_cc = true,
            "fullgaps" => do_fg = true,
            "cornerstuck" => do_cs = true,
            "cornerattacked" => do_ca = true,
            "vacate" => do_vac = true,
            "cornermate3" => do_cm3 = true,
            "knightpick" => do_kp = true,
            "bylength" => do_bl = true,
            "tiecmp" => do_tc = true,
            "prefix" => do_pf = true,
            "over50" => do_o5 = true,
            "setup-probe" => do_sp = true,
            "cagecmp" => do_cc2 = true,
            "stats" => do_st = true,
            "showcase" => do_sh = true,
            "waitcheck" => do_wc = true,
            "dither" => do_di = true,
            "quarter-setup" => do_qs = true,
            "quarter-setup2" => do_qs2 = true,
            "quarter-stall" => do_qst = true,
            "failpgn" => do_fp = true,
            "failfens" => do_ff = true,
            "allmoves" => late = Some("allmoves"),
            "rookattack" => late = Some("rookattack"),
            "--walk=king" => c.walk = Walk::King,
            "--walk=post" => c.walk = Walk::Post,
            "--evade-always" => c.evade_undefended_only = false,
            "--push-adjacent-only" => c.push_any_distance = false,
            "--king-stays-out" => c.king_may_enter_cage = false,
            "--rook-wait" => c.rook_wait = true,
            "--tempo" => c.tempo = true,
            "--squeeze" => c.squeeze = true,
            "--keep-away" => c.keep_away = true,
            "--protected" => c.protected = true,
            "--recut-tighter" => c.recut_tighter = true,
            "--daniel" => {} // applied in the first pass
            // ablation switches, for provenance review (must follow --daniel)
            "--no-manhattan" => c.manhattan = false,
            "--no-distant-opp" => c.distant_opp = false,
            "--no-corner-first" => c.corner_first = false,
            "--no-herd" => c.herd = false,
            "--no-cage-now" => c.cage_now = false,
            "--no-tighten" => c.tighten = false,
            "--no-q6" => c.q6 = false,
            "--no-entry4" => c.entry4 = false,
            "--daniel2" => c.daniel2 = true,
            "--pass-far" => c.pass_far = true,
            "--approach-straight" => c.approach_straight = true,
            "--q6" => c.q6 = true,
            "--far-corner-first" => c.far_corner_first = true,
            "--manhattan" => c.manhattan = true,
            "--other-corner" => c.other_corner = true,
            "--entry4" => c.entry4 = true,
            "--corner-first" => c.corner_first = true,
            "--edge-mate" => c.edge_mate = true,
            "--mate-first" => c.mate_first = true,
            "--corner-before-cage" => c.corner_before_cage = true,
            "--shifted" => c.shifted = true,
            "--align-last" => c.align_last = true,
            "--pass-between" => c.pass_between = true,
            "--knight-post" => c.knight_post = true,
            "--herd" => c.herd = true,
            "--distant-opp" => c.distant_opp = true,
            "--cage-now" => c.cage_now = true,
            "--tighten" => c.tighten = true,
            "--far-side-at-two" => c.far_side_at_two = true,
            "--far-side-from-two" => c.far_side_from_two = true,
            "--tie-near-rook" => c.tie_near_rook = true,
            "--broad-reach" => c.broad_reach = true,
            "--never-cross" => c.never_cross = true,
            "--quarter" => c.quarter = true,
            "--king-off-fence" => c.king_off_fence = true,
            "--strict-entry" => strict_entry = true,
            "--no-stalemate" => c.avoid_stalemate = true,
            "--repaired" => {} // applied in the first pass
            "--king-anywhere" => king_outside = false,
            "--any-depth" => max_depth = 7,
            _ => {
                if let Some(v) = a.strip_prefix("--pass-threshold=") {
                    c.pass_threshold = v.parse().unwrap();
                } else if let Some(v) = a.strip_prefix("--cut=") {
                    cut_max = v.parse().unwrap();
                } else if let Some(v) = a.strip_prefix("--depth=") {
                    max_depth = v.parse().unwrap();
                } else if let Some(v) = a.strip_prefix("--trace=") {
                    trace_fen = Some(v.to_string());
                } else {
                    eprintln!("unknown arg {a}");
                    std::process::exit(2);
                }
            }
        }
    }
    // Two method flags is a contradiction, not a preference: `--daniel --quarter`
    // silently ran the quarter method and could attach its evidence to the
    // other method's name.  (Codex review 4, P2.)
    if c.quarter && args[1..].iter().any(|a| a == "--daniel") {
        eprintln!("krk_daniel: name ONE method: --daniel or --quarter, not both");
        std::process::exit(2);
    }
    // Incompatible modes were resolved silently by priority, so `selftest full`
    // ran one and could be read as the other.  (Codex review 7, P2.)
    // ONE list, shared with the dispatcher below: a partial second copy let
    // `qrule cornerstuck` run the latter silently.  (Codex review 8, P2.)
    let modes: Vec<&str> = args[1..]
        .iter()
        .map(|a| a.as_str())
        .filter(|a| MODES.contains(a))
        .collect();
    if modes.len() > 1 {
        eprintln!("krk_daniel: name ONE mode, got: {}", modes.join(" "));
        std::process::exit(2);
    }
    match late {
        Some("cmpmean") => { cmpmean_mode(max_depth, cut_max); return; }
        Some("phases") => { phases_mode(max_depth, cut_max); return; }
        Some("grind") => { grind_mode(c, max_depth, cut_max, 6); return; }
        Some("allmoves") => { allmoves_mode(c, max_depth, cut_max); return; }
        Some("rookattack") => { rookattack_mode(c, max_depth, cut_max); return; }
        _ => {}
    }
    if do_selftest {
        selftest();
        return;
    }
    if do_ff {
        failfens_mode(c, max_depth, cut_max);
        return;
    }
    if do_fp {
        failing_pgn_mode(c, max_depth, cut_max);
        return;
    }
    if do_qst {
        quarter_stall_mode(c);
        return;
    }
    if do_qs2 {
        quarter_setup2_mode();
        return;
    }
    if do_qs {
        quarter_setup_mode();
        return;
    }
    if do_di {
        dither_mode(c, max_depth, cut_max);
        return;
    }
    if do_wc {
        waitcheck_mode();
        return;
    }
    if do_sh {
        showcase_mode(c, max_depth, cut_max);
        return;
    }
    if do_st {
        stats_mode(c, max_depth, cut_max);
        return;
    }
    if do_cc2 {
        cagecmp_mode(c, max_depth, cut_max, mk(3, 3), mk(4, 0), mk(5, 1));
        return;
    }
    if do_sp {
        setup_probe(c, max_depth, cut_max, mk(3, 3), mk(4, 4));
        return;
    }
    if do_o5 {
        over50_mode(c, max_depth, cut_max);
        return;
    }
    if do_pf {
        prefix_mode(c, max_depth, cut_max);
        return;
    }
    if do_tc {
        tiecmp_mode(c, max_depth, cut_max);
        return;
    }
    if do_bl {
        bylength_mode(c, max_depth, cut_max);
        return;
    }
    if do_kp {
        knightpick_mode();
        return;
    }
    if do_cm3 {
        cornermate3_mode(c);
        return;
    }
    if do_vac {
        vacate_mode(c.manhattan);
        return;
    }
    if do_ca {
        cornerattacked_mode();
        return;
    }
    if do_cs {
        cornerstuck_mode();
        return;
    }
    if do_fg {
        fullgaps_mode(c);
        return;
    }
    if do_cc {
        corner_cage_mode();
        return;
    }
    if do_entry3 {
        entry3_mode();
        return;
    }
    if do_gaps {
        gaps_mode(c);
        return;
    }
    if do_qrule {
        qrule_mode(c, max_depth, cut_max);
        return;
    }
    if do_qrulelabels {
        qrulelabels_mode(c);
        return;
    }
    if do_buildid {
        println!("{}", build_id());
        return;
    }
    if do_modes {
        // the mode list, for the integration tests that must enumerate it
        // without duplicating it.  (Codex review 14, P2-6.)
        for m in MODES.iter() {
            println!("{m}");
        }
        return;
    }
    if do_ask {
        ask_mode(c);
        return;
    }
    if do_dtm {
        dtm_mode();
        return;
    }
    if do_game {
        game_mode(c, max_depth, cut_max);
        return;
    }
    if do_validate {
        validate(c, max_depth, cut_max, 400);
        return;
    }
    if do_full {
        if let Some(f) = &trace_fen {
            let p = parse_fen(f).expect("bad fen");
            let (val, _, _) = full_solve(c, max_depth, cut_max);
            trace(p, c, &val, true, max_depth, cut_max);
            return;
        }
        full_audit(c, max_depth, cut_max);
        return;
    }
    if do_entry {
        entry_audit(c, max_depth, strict_entry);
        return;
    }
    let a = run_audit(c);
    let tag = format!(
        "walk={} evade={} push={} king={} wait={} tempo={} nostale={} squeeze={} keepaway={} offfence={} depth<={} outside={}",
        if c.walk == Walk::Post { "post" } else { "king" },
        if c.evade_undefended_only {
            "undef"
        } else {
            "always"
        },
        if c.push_any_distance { "any" } else { "adj" },
        if c.king_may_enter_cage { "free" } else { "out" },
        c.rook_wait,
        c.tempo,
        c.avoid_stalemate,
        c.squeeze,
        c.keep_away,
        c.king_off_fence,
        max_depth,
        king_outside
    );
    report(&tag, &a, max_depth, king_outside, strict_entry);
    if let Some(f) = trace_fen {
        let p = parse_fen(&f).expect("bad fen");
        trace(p, c, &a.val, false, max_depth, cut_max);
    }
}

/// A fingerprint of the source this binary was compiled from.
///
/// Label counts and even label CONTENT are interface resemblance, not identity:
/// the previous build published the same 13 quarter labels and passed every
/// test.  This hashes the source text at compile time, so any change to a
/// covered file changes the id, and a test compiled from the same source can
/// demand it.  (Codex review 13, P2-7.)
///
/// The computation and the list of files it covers are `krk_and_kqk::build_id`
/// and `krk_and_kqk::SOURCE_FILES`: the controller stopped being one file on
/// 2026-09-29, when the two methods were split apart.
pub fn build_id() -> String {
    krk_and_kqk::build_id()
}

/// Every label `qrule` can emit for the selected method, one per line.  The
/// PGN wrapper reads this so its record grammar can require a KNOWN label
/// rather than accepting arbitrary text before the action field, which is what
/// let a second no-action token be read as the action.  (Codex review 10, P1-3.)
pub fn qrulelabels_mode(c: Cfg) {
    if c.quarter {
        for n in QNAMES {
            println!("{n}");
        }
    } else {
        for id in 0..HRULE_IDS {
            println!("{}", hrule_name(id));
        }
    }
    // The no-action sentinel is a label `qrule` can emit, so a list advertised
    // as "every label" must contain it.  Omitting it made the PGN wrapper
    // refuse a GENUINE no-action record: the probe answered "(no rule) NO MOVE"
    // and the whitelist did not recognise the label.  (Codex review 14, P1-5.)
    println!("{NO_RULE}");
}

// ---------------------------------------------------------------------------
// Tests.  `cargo test --bin krk_daniel` used to run zero of them, so every
// contract the reviews established lived only in prose or in an ephemeral
// scratch script.  These are the cheap invariants; the expensive exhaustive
// ones stay in `selftest`, and the wrapper attacks in tests/evidence_harness.py.
// (Codex review 9, P2-17.)
// ---------------------------------------------------------------------------
#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn parse_fen_accepts_the_canonical_record() {
        assert_eq!(parse_fen("8/8/8/8/8/8/k7/1RK5 w - - 0 1"),
                   Some((mk(2, 0), mk(1, 0), mk(0, 1))));
    }

    #[test]
    fn parse_fen_rejects_malformed_placements() {
        for bad in [
            "44/8/8/8/8/8/k7/1RK5 w - - 0 1",   // consecutive empty-run digits
            "26/8/8/8/8/8/k7/1RK5 w - - 0 1",   // ditto, different split
            "8/8/8/8/8/8/k7/1RK5/8 w - - 0 1",  // nine ranks
            "8/8/8/8/8/8/k7/1RKK4 w - - 0 1",   // two white kings
            "8/8/8/8/8/8/k7/1RRK4 w - - 0 1",   // two rooks
            "8/8/8/8/8/8/kk6/1RK5 w - - 0 1",   // two black kings
            "8/8/8/8/8/8/k7/1RK4 w - - 0 1",    // rank of seven
            "8/8/8/8/8/8/k7/1RK5Q w - - 0 1",   // a piece outside KRk
            "0/8/8/8/8/8/k7/1RK5 w - - 0 1",    // a zero run
        ] {
            assert!(parse_fen(bad).is_none(), "accepted malformed placement: {bad}");
        }
    }

    #[test]
    fn strict_record_is_the_same_contract_for_both_raw_modes() {
        assert!(strict_record("8/8/8/8/8/8/k7/1RK5 w - - 0 1").is_ok());
        for bad in [
            "8/8/8/8/8/8/k7/1RK5 b - - 0 1",    // Black to act
            "8/8/8/8/8/8/k7/1RK5",              // placement only
            "8/8/8/8/8/8/k7/1RK5 w - - 7 1",    // clock not fresh
            "8/8/8/8/8/8/k7/1RK5 w KQ - 0 1",   // castling rights
            "8/8/8/8/8/8/k7/1RK5 w - e3 0 1",   // en-passant square
            "8/8/8/8/8/8/k7/1RK5 w - - 0 0",    // fullmove zero
            "8/8/8/8/8/8/k7/1RK5 w - - 0 -1",   // fullmove negative
            "8/8/8/8/8/8/k7/1RK5 w - - 0 x",    // fullmove garbage
            "8/8/8/8/8/8/8/kRK5 w - - 0 1",     // kings adjacent: not legal
        ] {
            assert!(strict_record(bad).is_err(), "accepted out-of-scope record: {bad}");
        }
    }

    #[test]
    fn every_tagged_branch_has_a_name() {
        // HN is the count of TIE-INSTRUMENTATION sites (6), not of tagged
        // branches (44).  This looped over 0..HN and checked six of forty-four
        // while its name claimed all of them.  (Codex review 10, P2-21.)
        assert!(HRULE_IDS > HN, "HRULE_IDS must be the branch count, not HN");
        for id in 0..HRULE_IDS {
            let n = hrule_name(id);
            assert!(!n.is_empty(), "branch {id} has an empty name");
            assert!(!n.starts_with("unnamed"), "branch {id} is unnamed");
        }
        // and the id really is out of range beyond that, so the bound is right
        assert!(hrule_name(HRULE_IDS).starts_with("unnamed"),
                "HRULE_IDS is too small: branch {HRULE_IDS} is still named");
        // and the table must be total over exactly the live call sites: id 28
        // is a hole in the numbering and is named as such
        assert!(hrule_name(28).contains("unused"));
    }

    #[test]
    fn the_mode_list_has_no_duplicates() {
        let mut seen = std::collections::HashSet::new();
        for m in MODES.iter() {
            assert!(seen.insert(*m), "duplicate mode in MODES: {m}");
        }
        assert_eq!(seen.len(), MODES.len());
    }

    // The executable-identity tests moved to tests/modes.rs, where Cargo
    // supplies the binary path out of band via CARGO_BIN_EXE_krk_daniel.
    // Locating the executable from CARGO_TARGET_DIR and then asking it to
    // attest to its own identity was candidate self-attestation: an unrelated
    // file hard-coding the public labels and buildid hash passed all nine.
    // (Codex review 14, P2-6.)

    #[test]
    fn cage_size_refuses_the_three_fake_cages() {
        let (a4, b1, b2) = (mk(0, 3), mk(1, 0), mk(1, 1));
        // our own king on the rook's line between it and the black king
        assert_eq!(cage_size(b2, b1, a4), None);
        // the black king sharing the rook's line is not caged by it
        assert_eq!(cage_size(mk(7, 7), mk(1, 0), mk(5, 0)), None);
        // a genuine cage does measure
        assert!(cage_size(mk(2, 0), mk(1, 0), mk(0, 1)).is_some());
    }

    #[test]
    fn the_controller_only_ever_returns_a_legal_move() {
        // a cheap sweep, not the exhaustive audit: every 997th index
        let mut wm = Vec::new();
        let mut checked = 0;
        for i in (0..64 * 64 * 64).step_by(997) {
            let (wk, wr, bk) = (i / 4096, (i / 64) % 64, i % 64);
            let (wk, wr, bk) = (wk as u8, wr as u8, bk as u8);
            if !legal_wtm(wk, wr, bk) {
                continue;
            }
            white_moves(wk, wr, bk, &mut wm);
            for mv in [quarter(wk, wr, bk)] {
                if let Some(mv) = mv {
                    assert!(wm.contains(&mv),
                            "illegal output {mv:?} from {}", fen(wk, wr, bk, true));
                    checked += 1;
                }
            }
        }
        assert!(checked > 100, "the sweep checked only {checked} positions");
    }

    /// Drive `corner_mate_pattern` through a full line and check it produces
    /// EXACTLY the given moves, in order — not just "a legal move each time".
    fn play_pattern(mut wk: u8, mut wr: u8, mut bk: u8, expect: &[(&str, &str, &str)]) {
        for &(want_from, want_to, black_reply) in expect {
            let mv = corner_mate_pattern(wk, wr, bk);
            let (nk, nr) = mv.unwrap_or_else(|| {
                panic!("pattern declined at {}", fen(wk, wr, bk, true))
            });
            let (got_from, got_to) = if nk != wk {
                (name(wk), name(nk))
            } else {
                (name(wr), name(nr))
            };
            assert_eq!((got_from.as_str(), got_to.as_str()), (want_from, want_to),
                       "at {}", fen(wk, wr, bk, true));
            wk = nk;
            wr = nr;
            if !black_reply.is_empty() {
                let file = "abcdefgh".find(black_reply.chars().next().unwrap()).unwrap() as i32;
                let rank = black_reply.chars().nth(1).unwrap().to_digit(10).unwrap() as i32 - 1;
                bk = mk(file, rank);
            }
        }
    }

    #[test]
    fn corner_mate_pattern_reproduces_daniels_two_games() {
        // [FEN "k7/2R5/2K5/8/8/8/8/8 w - - 0 1"]  1. Kb6 Kb8 2. Rc6 Ka8 3. Rc8#
        play_pattern(mk(2, 5), mk(2, 6), mk(0, 7), &[
            ("c6", "b6", "b8"),
            ("c7", "c6", "a8"),
            ("c6", "c8", ""),
        ]);
        // [FEN "1k6/2R5/2K5/8/8/8/8/8 w - - 0 1"]  1. Kb6 Ka8 2. Rc8#
        play_pattern(mk(2, 5), mk(2, 6), mk(1, 7), &[
            ("c6", "b6", "a8"),
            ("c7", "c8", ""),
        ]);
    }

    #[test]
    fn corner_mate_pattern_at_h1_both_shapes() {
        // mirror of both games, rotated to the h1 corner
        play_pattern(mk(5, 2), mk(5, 1), mk(7, 0), &[
            ("f3", "g3", "g1"),
            ("f2", "f3", "h1"),
            ("f3", "f1", ""),
        ]);
        play_pattern(mk(5, 2), mk(5, 1), mk(6, 0), &[
            ("f3", "g3", "h1"),
            ("f2", "f1", ""),
        ]);
    }

    #[test]
    fn corner_mate_pattern_at_a1_confined_along_the_file() {
        // transpose of the a8 games: corner a1, black confined along the
        // FILE (a1/a2) instead of the rank. Verified in python-chess first:
        // [FEN "8/8/8/8/8/1RK5/8/k7 w - - 0 1"] 1. Kc2 Ka2 2. Rc3 Ka1 3. Ra3#
        play_pattern(mk(2, 2), mk(1, 2), mk(0, 0), &[
            ("c3", "c2", "a2"),
            ("b3", "c3", "a1"),
            ("c3", "a3", ""),
        ]);
    }
}
