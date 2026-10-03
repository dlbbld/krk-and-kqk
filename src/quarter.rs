//! Quarter-board method: `docs/krk-quarter-board-method.md`.
//! Current ordinary move sets and task-aware play are in `instructions`.
//! `quarter` selects one representative ordinary move; complete measurements
//! use `krk_multi quarter-free`. Diagnostic selectors here are separate from
//! the current instructions. Only the KRK core is shared with other methods.

use crate::core::*;

mod instructions;
pub use instructions::{Rule, RULES, QuarterPlay, build_corner_check, connect_corner_check, ordinary_corner_check, quarter_rule_moves};

/// One representative ordinary move. Use `QuarterPlay` for a complete game.
pub fn quarter(wk: u8, wr: u8, bk: u8) -> Option<(u8, u8)> {
    allowed_clear();
    let (rule, moves) = quarter_rule_moves(wk, wr, bk);
    let rule = rule?;
    let candidates: Vec<_> = moves.into_iter().map(|mv| ((), mv)).collect();
    qbest(rule.slot(), (wk, wr, bk), &candidates)
}

pub static SHRINK_DECISIONS: std::sync::atomic::AtomicUsize =
    std::sync::atomic::AtomicUsize::new(0);
pub static SHRINK_SEPARATES: std::sync::atomic::AtomicUsize =
    std::sync::atomic::AtomicUsize::new(0);

pub static SHRINK_NARROWS: std::sync::atomic::AtomicUsize =
    std::sync::atomic::AtomicUsize::new(0);

pub static SETUPNEAR_DECISIONS: std::sync::atomic::AtomicUsize =
    std::sync::atomic::AtomicUsize::new(0);
pub static SETUPNEAR_SEPARATES: std::sync::atomic::AtomicUsize =
    std::sync::atomic::AtomicUsize::new(0);

pub static CLOSE_DECISIONS: std::sync::atomic::AtomicUsize =
    std::sync::atomic::AtomicUsize::new(0);
pub static CLOSE_MANH_DECIDES: std::sync::atomic::AtomicUsize =
    std::sync::atomic::AtomicUsize::new(0);
pub static CLOSE_NO_OPP: std::sync::atomic::AtomicUsize =
    std::sync::atomic::AtomicUsize::new(0);

pub const QN: usize = 12;
pub static QFIRES: [std::sync::atomic::AtomicUsize; QN] =
    [const { std::sync::atomic::AtomicUsize::new(0) }; QN];
pub static QTIES: [std::sync::atomic::AtomicUsize; QN] =
    [const { std::sync::atomic::AtomicUsize::new(0) }; QN];
pub static QNAMES: [&str; QN] = [
    "2  setup: the protected square",
    "2p setup: the preparation move",
    "3  cage creation",
    "4  shrink",
    "6  rook one line from an edge, black king beyond it: come orthogonal",
    "7  close in",
    "9  waiting move",
    "F  finish: the rook target square is reached",
    "C  corner mate: the startup check",
    "3k cage creation by a king move",
    "3o no cage either way: the rook steps one square orthogonal",
    "P  push the black king along the line",
];

/// Diagnostic selector tie key; not used by the current ordinary instructions.
pub fn qtb(from: u8, to: u8) -> (i32, i32) {

    let to_centre = if std::env::var("QCENTRETB").unwrap_or_default() != "1" {
        0
    } else {
        let (f, r) = (fx(to), fy(to));
        [(3, 3), (3, 4), (4, 3), (4, 4)]
            .iter()
            .map(|&(cf, cr)| (f - cf).abs() + (r - cr).abs())
            .min()
            .unwrap()
    };
    let along_rank = if std::env::var("QRANK").unwrap_or_default() == "0" || fy(to) == fy(from) {
        0
    } else {
        1
    };
    (to_centre, along_rank)
}

pub mod allowed {
    use std::cell::RefCell;
    thread_local! {
        pub static SINK: RefCell<(usize, Vec<(u8, u8)>)> = RefCell::new((usize::MAX, Vec::new()));
    }
}

/// Clear the thread-local compatibility move set before probing a selector.
pub fn allowed_clear() {
    allowed::SINK.with(|s| {
        let mut s = s.borrow_mut();
        s.0 = usize::MAX;
        s.1.clear();
    });
}

/// Last recorded rule slot and move set on this thread.
pub fn allowed_set() -> (usize, Vec<(u8, u8)>) {
    allowed::SINK.with(|s| {
        let s = s.borrow();
        (s.0, s.1.clone())
    })
}

/// Record all candidates with the best key, then return their first representative.
pub fn qbest<K: Ord + Copy>(
    slot: usize,
    pos: (u8, u8, u8),
    cands: &[(K, (u8, u8))],
) -> Option<(u8, u8)> {
    let mut best: Option<(K, (u8, u8))> = None;
    let mut ties = 0usize;
    for &(k, mv) in cands {
        match best {
            Some((b, _)) if k == b => ties += 1,
            Some((b, _)) if k < b => {
                best = Some((k, mv));
                ties = 0;
            }
            None => {
                best = Some((k, mv));
                ties = 0;
            }
            _ => {}
        }
    }
    if let Some((bk, _)) = best {

        allowed::SINK.with(|s| {
            let mut s = s.borrow_mut();
            s.0 = slot;
            s.1.clear();
            for &(k, mv) in cands {
                if k == bk {
                    s.1.push(mv);
                }
            }
        });
    }
    if best.is_some() {
        QFIRES[slot].fetch_add(1, std::sync::atomic::Ordering::Relaxed);
        if ties > 0 {
            QTIES[slot].fetch_add(1, std::sync::atomic::Ordering::Relaxed);
            if std::env::var("QTIEDUMP").map(|v| v == slot.to_string()).unwrap_or(false) {
                eprintln!("TIE {}", fen(pos.0, pos.1, pos.2, true));
            }
        }
    }
    best.map(|(_, mv)| mv)
}

/// Geometric box size without testing whether either rook boundary is blocked.
pub fn box_area(wr: u8, bk: u8) -> i32 {
    let (rx, ry) = (fx(wr), fy(wr));
    let (bx, by) = (fx(bk), fy(bk));
    let files = if bx < rx {
        rx
    } else if bx > rx {
        7 - rx
    } else {
        8
    };
    let ranks = if by < ry {
        ry
    } else if by > ry {
        7 - ry
    } else {
        8
    };
    files * ranks
}

/// Diagnostic box measure controlled by `QBOX`.
pub fn box_area_k(wk: u8, wr: u8, bk: u8) -> i32 {

    let blind = box_area(wr, bk);
    if std::env::var("QBOX").unwrap_or_default() != "1" || !blocks_rook(wk, wr, bk) {
        return blind;
    }
    let (rx, ry) = (fx(wr), fy(wr));
    let (bx, by) = (fx(bk), fy(bk));
    let files = if bx < rx { rx } else if bx > rx { 7 - rx } else { 8 };
    let ranks = if by < ry { ry } else if by > ry { 7 - ry } else { 8 };

    if fy(wk) == fy(wr) {
        files * 8
    } else {
        8 * ranks
    }
}

fn leg(from: u8, to: u8, wk: u8, bk: u8) -> bool {
    if to == wk || to == bk || from == to {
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
    q_rook_safe(to, bk, wk)
}

/// Diagnostic two-move connection selector.
pub fn quarter_setup(wk: u8, wr: u8, bk: u8) -> Option<(u8, u8)> {
    let (kx, ky) = (fx(wk), fy(wk));

    let mut targets: Vec<u8> = Vec::new();
    for dy in [-1i32, 0, 1] {
        for dx in [-1i32, 0, 1] {
            if (dx, dy) == (0, 0) || !on(kx + dx, ky + dy) {
                continue;
            }
            targets.push(mk(kx + dx, ky + dy));
        }
    }
    let mut route: Vec<((), (u8, u8))> = Vec::new();
    for &t in &targets {

        for via in [mk(fx(wr), fy(t)), mk(fx(t), fy(wr))] {
            if via == wr || via == t {
                continue;
            }

            if adjacent(via, bk) {
                continue;
            }
            if leg(wr, via, wk, bk) && leg(via, t, wk, bk) {
                route.push(((), (wk, via)));
            }
        }
    }
    qbest(1, (wk, wr, bk), &route)
}

fn blocks_rook(k: u8, r: u8, b: u8) -> bool {
    if fy(k) == fy(r) && fy(k) != fy(b) {
        let (a, c) = (fx(r), fx(b));
        return fx(k) > a.min(c) && fx(k) < a.max(c);
    }
    if fx(k) == fx(r) && fx(k) != fx(b) {
        let (a, c) = (fy(r), fy(b));
        return fy(k) > a.min(c) && fy(k) < a.max(c);
    }
    false
}

fn guarded(_nk: u8, _wr: u8, _bk: u8) -> bool {
    true
}

pub fn advance_ok(wk: u8, nr: u8, bk: u8) -> bool {
    if adjacent(wk, nr) {
        return true;
    }
    match std::env::var("QADVANCE").ok().and_then(|v| v.parse::<i32>().ok()) {
        Some(k) => (fx(nr) - fx(bk)).abs().max((fy(nr) - fy(bk)).abs()) >= k,
        None => false,
    }
}

pub fn cage_exists(wk: u8, wr: u8, bk: u8) -> bool {
    cage_after(wk, wr, bk).is_some()
}

/// Membership includes the rook walls and square, independently of our king.
pub fn cage_rectangle_contains(sq: u8, wr: u8, bk: u8) -> bool {
    if fx(bk) == fx(wr) || fy(bk) == fy(wr) { return false; }
    let (fl, fh) = if fx(bk) < fx(wr) { (0, fx(wr)) } else { (fx(wr), 7) };
    let (rl, rh) = if fy(bk) < fy(wr) { (0, fy(wr)) } else { (fy(wr), 7) };
    (fl..=fh).contains(&fx(sq)) && (rl..=rh).contains(&fy(sq))
}

/// Current cage size, excluding its walls; None if a king opens a boundary.
pub fn cage_after(k: u8, wr: u8, bk: u8) -> Option<i32> {
    if fx(bk) == fx(wr) || fy(bk) == fy(wr) {
        return None;
    }
    let (rx, ry) = (fx(wr), fy(wr));
    let (bx, by) = (fx(bk), fy(bk));
    let (fl, fh) = if bx < rx { (0, rx - 1) } else { (rx + 1, 7) };
    let (rl, rh) = if by < ry { (0, ry - 1) } else { (ry + 1, 7) };
    if fx(k) >= fl && fx(k) <= fh && fy(k) >= rl && fy(k) <= rh {
        return None;
    }
    if (fx(k) == rx && fy(k) >= rl && fy(k) <= rh)
        || (fy(k) == ry && fx(k) >= fl && fx(k) <= fh)
    {
        return None;
    }
    Some((fh - fl + 1) * (rh - rl + 1))
}

pub fn in_rook_cage(sq: u8, wk: u8, wr: u8, bk: u8) -> bool {
    cage_after(wk, wr, bk).is_some() && cage_rectangle_contains(sq, wr, bk)
}

/// Diagnostic cage predicate; current rules use `cage_after` throughout.
pub fn cage_size(wk: u8, wr: u8, bk: u8) -> Option<i32> {
    cage_after(wk, wr, bk)
}

/// Diagnostic connection selector with configurable cage keys.
pub fn quarter_setup_improved(wk: u8, wr: u8, bk: u8) -> Option<(u8, u8)> {
    if std::env::var("QSETUPCAGE").unwrap_or_default() != "0" {
        let mut wm = Vec::new();
        white_moves(wk, wr, bk, &mut wm);
        let mut cands: Vec<((i32, (i32, i32, i32), (i32, i32)), (u8, u8))> = Vec::new();
        let mut danielkeys: Vec<((i32, i32, i32), i32)> = Vec::new();
        for &(nk, nr) in &wm {
            if nk != wk || !adjacent(wk, nr) || !q_rook_safe(nr, bk, nk) {
                continue;
            }
            if q_stalemates(nk, nr, bk) {
                continue;
            }

            let measure = if std::env::var("QSETUPCAGE").unwrap_or_default() != "loose" {
                cage_size(nk, nr, bk).unwrap_or(999)
            } else {
                box_area_k(nk, nr, bk)
            };

            let (cf, cr) = ((2 * fx(nr) - 7).abs(), (2 * fy(nr) - 7).abs());
            let near = (fx(nr) - fx(wr)).abs() + (fy(nr) - fy(wr)).abs();

            let near = if std::env::var("QSETUPNEAR").unwrap_or_default() == "0" { 0 } else { near };
            let centre = match std::env::var("QCENTRE").unwrap_or_default().as_str() {
                "0" => (0, 0, near),
                "rank" => (cr, cf, near),
                _ => (cr + cf, 0, near),
            };
            let key = (measure, centre, qtb(wr, nr));
            cands.push((key, (wk, nr)));
            danielkeys.push(((measure, centre.0, centre.1), near));
        }
        if !cands.is_empty() {
            use std::sync::atomic::Ordering::Relaxed;
            SETUPNEAR_DECISIONS.fetch_add(1, Relaxed);

            let best = danielkeys.iter().map(|&(d, _)| d).min().unwrap();
            let tied: Vec<i32> = danielkeys.iter().filter(|&&(d, _)| d == best)
                .map(|&(_, n)| n).collect();
            if tied.len() > 1 && tied.iter().any(|&n| n != tied[0]) {
                SETUPNEAR_SEPARATES.fetch_add(1, Relaxed);
            }
        }
        if let Some(mv) = qbest(0, (wk, wr, bk), &cands) {
            return Some(mv);
        }
    }
    quarter_setup(wk, wr, bk)
}

fn q_stalemates(_nk: u8, _nr: u8, _bk: u8) -> bool {
    false
}

fn q_rook_safe(_sq: u8, _bk: u8, _wk: u8) -> bool {
    true
}

/// Diagnostic finish selector. Current FR/FF rules are in `instructions`.
pub fn rook_target_reached(wk: u8, wr: u8, bk: u8) -> Option<(u8, u8)> {
    let (c2, a1, b1, b3, c1, c3) =
        (mk(2, 1), mk(0, 0), mk(1, 0), mk(1, 2), mk(2, 0), mk(2, 2));

    if !adjacent(wk, wr) {
        return None;
    }
    for o in 0..8 {
        let (k, r, b) = (xform8(o, wk), xform8(o, wr), xform8(o, bk));

        if (r != c2 && r != c3) || (b != a1 && b != b1) {
            continue;
        }

        if r == c3 && (k != b3 || b != a1) {
            continue;
        }

        if r == c3 && k != b3 {
            continue;
        }
        if k == a1 || k == b1 {
            continue;
        }
        let mut wm = Vec::new();
        white_moves(wk, wr, bk, &mut wm);
        if k == b3 {

            let mate = inv_xform8(o, c1);
            if wm.contains(&(wk, mate)) {
                let mut bm = Vec::new();
                black_moves(wk, mate, bk, &mut bm);
                if bm.is_empty() && rook_hits(mate, bk, wk) {
                    return qbest(7, (wk, wr, bk), &[((), (wk, mate))]);
                }
            }
            let up = inv_xform8(o, c3);
            if r == c2 && wm.contains(&(wk, up)) {
                return qbest(7, (wk, wr, bk), &[((), (wk, up))]);
            }
            return None;
        }

        let target = inv_xform8(o, b3);
        let cheb = |s: u8| (fx(s) - fx(target)).abs().max((fy(s) - fy(target)).abs());
        let manh = |s: u8| (fx(s) - fx(target)).abs() + (fy(s) - fy(target)).abs();
        let mut cands: Vec<((i32, i32, (i32, i32)), (u8, u8))> = Vec::new();
        for &(nk, nr) in &wm {
            if nk == wk || nr != wr {
                continue;
            }
            if !rook_safe(wr, bk, nk) {
                continue;
            }

            if fy(xform8(o, nk)) == 0 {
                continue;
            }
            cands.push(((cheb(nk), manh(nk), qtb(wk, nk)), (nk, wr)));
        }
        return qbest(7, (wk, wr, bk), &cands);
    }
    None
}

/// Start a Quick task when its entry shape applies; return one representative move.
pub fn corner_mate(wk: u8, wr: u8, bk: u8) -> Option<(u8, u8)> {
    if !corner_mate_shape(wk, wr, bk) { return None; }
    corner_mate_step(wk, wr, bk)
}

#[derive(Clone, Copy, Debug, PartialEq, Eq, PartialOrd, Ord)]
pub enum QuickRule { Q1, Q2, Q3 }

impl QuickRule {
    pub fn label(self) -> &'static str {
        match self { Self::Q1 => "Q1", Self::Q2 => "Q2", Self::Q3 => "Q3" }
    }
}

/// Legal Q1 entry geometry, independently of the mating search.
pub fn q1_opposition_shape(wk: u8, wr: u8, bk: u8) -> bool {
    legal_wtm(wk, wr, bk) && (0..8).any(|o|
        xform8(o, bk) == mk(0, 0) && xform8(o, wk) == mk(0, 2))
}

/// Classify the legal Quick entry shapes across all corner and edge orientations.
pub fn quick_rule(wk: u8, wr: u8, bk: u8) -> Option<QuickRule> {
    if !legal_wtm(wk, wr, bk) { return None; }
    if q1_opposition_shape(wk, wr, bk) { return Some(QuickRule::Q1); }
    for o in 0..8 {
        let (k, b) = (xform8(o, wk), xform8(o, bk));
        if b == mk(0, 0) && matches!((fx(k), fy(k)), (1, 2) | (2, 2) | (2, 1)) {
            return Some(QuickRule::Q2);
        }
        if b == mk(1, 0) && matches!((fx(k), fy(k)), (1, 2) | (2, 2)) {
            return Some(QuickRule::Q3);
        }
    }
    None
}

/// Full Quick entry union for startup. Ordinary C/B repeat only Q1.
pub fn corner_mate_shape(wk: u8, wr: u8, bk: u8) -> bool {
    quick_rule(wk, wr, bk).is_some()
}

/// One task move, without rechecking its entry geometry.
pub fn corner_mate_step(wk: u8, wr: u8, bk: u8) -> Option<(u8, u8)> {
    corner_mate_moves(wk, wr, bk).first().copied()
}

/// Every first move of the shortest forced mate within three White moves.
pub fn corner_mate_moves(wk: u8, wr: u8, bk: u8) -> Vec<(u8, u8)> {
    if !legal_wtm(wk, wr, bk) {
        return Vec::new();
    }
    let mut wm = Vec::new();
    white_moves(wk, wr, bk, &mut wm);
    for n in 1..=3 {
        let moves: Vec<_> = wm.iter().copied()
            .filter(|&(nk, nr)| move_forces_mate(nk, nr, bk, n))
            .collect();
        if !moves.is_empty() {
            return moves;
        }
    }
    Vec::new()
}

fn move_forces_mate(nk: u8, nr: u8, bk: u8, n: i32) -> bool {
    let mut bm = Vec::new();
    black_moves(nk, nr, bk, &mut bm);
    if bm.is_empty() {
        return rook_hits(nr, bk, nk);
    }
    n > 1 && bm.iter().all(|&(d, cap)| {
        !cap && forced_mate_in(nk, nr, d, n - 1).is_some()
    })
}

fn forced_mate_in(wk: u8, wr: u8, bk: u8, n: i32) -> Option<(u8, u8)> {
    if n <= 0 {
        return None;
    }
    let mut wm = Vec::new();
    white_moves(wk, wr, bk, &mut wm);
    for &(nk, nr) in &wm {
        if move_forces_mate(nk, nr, bk, n) {
            return Some((nk, nr));
        }
    }
    None
}

pub fn cage_by_king(wk: u8, wr: u8, bk: u8) -> Option<(u8, u8)> {
    if cage_size(wk, wr, bk).is_some() {
        return None;
    }
    let mut wm = Vec::new();
    white_moves(wk, wr, bk, &mut wm);
    let mut cands: Vec<((i32, (i32, i32)), (u8, u8))> = Vec::new();
    for &(nk, nr) in &wm {
        if nk == wk || nr != wr {
            continue;
        }
        if !adjacent(nk, wr) {
            continue;
        }
        if let Some(a) = cage_after(nk, wr, bk) {
            cands.push(((a, qtb(wk, nk)), (nk, wr)));
        }
    }
    qbest(9, (wk, wr, bk), &cands)
}

pub fn rook_orthogonal_step(wk: u8, wr: u8, bk: u8) -> Option<(u8, u8)> {
    if cage_size(wk, wr, bk).is_some() {
        return None;
    }
    if !adjacent(wk, wr) {
        return None;
    }
    let same_rank = fy(wk) == fy(wr);
    let same_file = fx(wk) == fx(wr);
    if !(same_rank || same_file) {
        return None;
    }
    let mut wm = Vec::new();
    white_moves(wk, wr, bk, &mut wm);
    let mut cands: Vec<((), (u8, u8))> = Vec::new();
    for &(nk, nr) in &wm {
        if nk != wk || nr == wr {
            continue;
        }
        let one_perpendicular = if same_rank {
            fx(nr) == fx(wr) && (fy(nr) - fy(wr)).abs() == 1
        } else {
            fy(nr) == fy(wr) && (fx(nr) - fx(wr)).abs() == 1
        };
        if one_perpendicular {
            cands.push(((), (wk, nr)));
        }
    }
    qbest(10, (wk, wr, bk), &cands)
}

pub fn push_along_line(wk: u8, wr: u8, bk: u8) -> Option<(u8, u8)> {
    if cage_size(wk, wr, bk).is_none() {
        return None;
    }
    let mut wm = Vec::new();
    white_moves(wk, wr, bk, &mut wm);
    for o in 0..8 {
        let (r, b) = (xform8(o, wr), xform8(o, bk));

        if fy(b) != 0 || fy(r) != 1 || fx(b) <= fx(r) {
            continue;
        }

        if fx(r) == 6 && fx(r) >= 1 {
            for &(nk, nr) in &wm {
                if nk != wk || nr == wr {
                    continue;
                }
                let t = xform8(o, nr);
                if fy(t) == 1 && fx(t) == fx(r) - 1 {
                    return qbest(11, (wk, wr, bk), &[((), (wk, nr))]);
                }
            }
        }

        let cap = 5.min(fx(b) - 1);
        let mut best: Option<(i32, (u8, u8))> = None;
        for &(nk, nr) in &wm {
            if nk != wk || nr == wr || !adjacent(wk, nr) {
                continue;
            }
            let t = xform8(o, nr);
            if fy(t) != 1 || fx(t) <= fx(r) || fx(t) > cap {
                continue;
            }
            if best.map_or(true, |(f, _)| fx(t) > f) {
                best = Some((fx(t), (wk, nr)));
            }
        }
        if let Some((_, mv)) = best {
            return qbest(11, (wk, wr, bk), &[((), mv)]);
        }

        if !on(fx(r) + 1, fy(r) + 1) {
            return None;
        }
        let goal = inv_xform8(o, mk(fx(r) + 1, fy(r) + 1));
        if wk == goal {
            return None;
        }
        let cheb = |s: u8| (fx(s) - fx(goal)).abs().max((fy(s) - fy(goal)).abs());
        let manh = |s: u8| (fx(s) - fx(goal)).abs() + (fy(s) - fy(goal)).abs();
        let mut cands: Vec<((i32, i32, (i32, i32)), (u8, u8))> = Vec::new();
        for &(nk, nr) in &wm {
            if nk == wk || nr != wr {
                continue;
            }
            if !adjacent(nk, wr) {
                continue;
            }

            if fy(xform8(o, nk)) == 0 {
                continue;
            }
            cands.push(((cheb(nk), manh(nk), qtb(wk, nk)), (nk, wr)));
        }
        return qbest(11, (wk, wr, bk), &cands);
    }
    None
}

/// Diagnostic selector with configurable gates and tie keys; not the current method.
pub fn quarter_legacy(wk: u8, wr: u8, bk: u8) -> Option<(u8, u8)> {

    if let Some(mv) = rook_target_reached(wk, wr, bk) {
        return Some(mv);
    }

    if let Some(mv) = push_along_line(wk, wr, bk) {
        return Some(mv);
    }
    let mut wm = Vec::new();
    white_moves(wk, wr, bk, &mut wm);
    let mut bm = Vec::new();

    let setup_skip: i32 = std::env::var("QSETUP").ok().and_then(|v| v.parse().ok()).unwrap_or(0);
    if !adjacent(wk, wr)
        && !(setup_skip > 0

            && cage_size(wk, wr, bk).map_or(false, |a| a <= setup_skip)
            && q_rook_safe(wr, bk, wk))
    {
        return quarter_setup_improved(wk, wr, bk);
    }

    let (rx0, ry0) = (fx(wr), fy(wr));
    let (bx0, by0) = (fx(bk), fy(bk));
    let (flo, fhi) = if bx0 < rx0 { (0, rx0 - 1) } else { (rx0 + 1, 7) };
    let (rlo, rhi) = if by0 < ry0 { (0, ry0 - 1) } else { (ry0 + 1, 7) };

    let off_his_line = |_s: u8| -> bool { true };

    if std::env::var("QCREATE").unwrap_or_default() != "0" && cage_size(wk, wr, bk).is_none() {
        let mut cands: Vec<((i32, (i32, i32)), (u8, u8))> = Vec::new();
        for &(nk, nr) in &wm {
            if nk != wk || !advance_ok(wk, nr, bk) || !q_rook_safe(nr, bk, nk) {
                continue;
            }
            if q_stalemates(nk, nr, bk) {
                continue;
            }
            if let Some(a) = cage_size(nk, nr, bk) {

                let a = if std::env::var("QCREATETIE").unwrap_or_default() == "0" { 0 } else { a };
                cands.push(((a, qtb(wr, nr)), (wk, nr)));
            }
        }
        if let Some(mv) = qbest(2, (wk, wr, bk), &cands) {
            return Some(mv);
        }
    }

    if let Some(mv) = cage_by_king(wk, wr, bk) {
        return Some(mv);
    }

    if let Some(mv) = rook_orthogonal_step(wk, wr, bk) {
        return Some(mv);
    }

    let his_measure = std::env::var("QSHRINK").unwrap_or_default() == "cage";
    let cur = if his_measure {
        cage_size(wk, wr, bk).unwrap_or_else(|| box_area_k(wk, wr, bk))
    } else {
        box_area_k(wk, wr, bk)
    };
    let mut shrinks: Vec<((i32, (i32, i32)), (u8, u8))> = Vec::new();
    for &(nk, nr) in &wm {
        if nk != wk || !advance_ok(wk, nr, bk) || !q_rook_safe(nr, bk, nk) {
            continue;
        }
        if q_stalemates(nk, nr, bk) {
            continue;
        }

        if rook_hits(nr, bk, nk) && std::env::var("QCHECKRULE").unwrap_or_default() == "1" {
            continue;
        }

        let a = if rook_hits(nr, bk, nk)
            && std::env::var("QCHECKRULE").unwrap_or_default() == "1"
        {
            black_moves(nk, nr, bk, &mut bm);
            bm.iter().map(|&(d, _)| box_area_k(nk, nr, d)).max().unwrap_or(64)
        } else if his_measure {
            cage_size(nk, nr, bk).unwrap_or(999)
        } else {
            box_area_k(nk, nr, bk)
        };

        if std::env::var("QCAGE").unwrap_or_default() == "strict"
            && !(cage_exists(wk, wr, bk) && cage_exists(nk, nr, bk))
        {
            continue;
        }
        if a < cur {

            let a = if std::env::var("QSHRINKTIE").unwrap_or_default() == "0" { 0 } else { a };
            shrinks.push(((a, qtb(wr, nr)), (wk, nr)));
        }
    }
    if !shrinks.is_empty() {
        use std::sync::atomic::Ordering::Relaxed;
        SHRINK_DECISIONS.fetch_add(1, Relaxed);

        let best_tb = shrinks.iter().map(|&((_, tb), _)| tb).min().unwrap();
        let tied: Vec<i32> = shrinks.iter().filter(|&&((_, tb), _)| tb == best_tb)
            .map(|&((a, _), _)| a).collect();
        if tied.len() > 1 && tied.iter().any(|&a| a != tied[0]) {
            SHRINK_SEPARATES.fetch_add(1, Relaxed);
        }
        let sizes: Vec<i32> = shrinks.iter().map(|&((a, _), _)| a).collect();
        if sizes.len() > 1 && sizes.iter().any(|&a| a != sizes[0]) {
            SHRINK_NARROWS.fetch_add(1, Relaxed);
        }
    }
    if let Some(mv) = qbest(3, (wk, wr, bk), &shrinks) {
        return Some(mv);
    }

    let qconfine = {
        let v = std::env::var("QCONFINE").unwrap_or_default();
        if v.is_empty() { "cageonly".to_string() } else if v == "widened" { String::new() } else { v }
    };
    let inside_daniels_rule = cage_size(wk, wr, bk).is_some();
    if qconfine != "0"
        && qconfine != "off"
        && !(qconfine == "cageonly" && !inside_daniels_rule)
        && (flo == fhi || rlo == rhi)
    {
        let goal = if rlo == rhi {

            let step = if fy(wr) > rlo { 1 } else { -1 };
            let gy = fy(wr) + step;
            if on(fx(bk), gy) { Some(mk(fx(bk), gy)) } else { None }
        } else {
            let step = if fx(wr) > flo { 1 } else { -1 };
            let gx = fx(wr) + step;
            if on(gx, fy(bk)) { Some(mk(gx, fy(bk))) } else { None }
        };
        if let Some(goal) = goal {
            if wk != goal {
                let md = |s: u8| (fx(s) - fx(goal)).abs() + (fy(s) - fy(goal)).abs();
                let here = md(wk);
                let mut cands: Vec<((i32, (i32, i32)), (u8, u8))> = Vec::new();
                for &(nk, nr) in &wm {
                    if nk == wk || !q_rook_safe(nr, bk, nk) || q_stalemates(nk, nr, bk) {
                        continue;
                    }
                    if !off_his_line(nk) || !guarded(nk, wr, bk) {
                        continue;
                    }
                    let d = md(nk);
                    if d < here {
                        cands.push(((d, qtb(wk, nk)), (nk, wr)));
                    }
                }
                if let Some(mv) = qbest(4, (wk, wr, bk), &cands) {
                    return Some(mv);
                }
            }
        }
    }

    if std::env::var("QCONFINE").unwrap_or_default() == "0"
        && std::env::var("QOFFLINE").unwrap_or_default() != "0"
        && (flo == fhi || rlo == rhi)
        && !off_his_line(wk)
    {
        let mut cands: Vec<((i32, i32, (i32, i32)), (u8, u8))> = Vec::new();
        for &(nk, nr) in &wm {
            if nk == wk || nr != wr || !q_rook_safe(wr, bk, nk) || q_stalemates(nk, wr, bk) {
                continue;
            }
            if !off_his_line(nk) || !guarded(nk, wr, bk) {
                continue;
            }
            let d = (fx(nk) - fx(bk)).abs().max((fy(nk) - fy(bk)).abs());
            let m = (fx(nk) - fx(bk)).abs() + (fy(nk) - fy(bk)).abs();
            cands.push(((d, m, qtb(wk, nk)), (nk, wr)));
        }
        if let Some(mv) = qbest(4, (wk, wr, bk), &cands) {
            return Some(mv);
        }
    }

    let dist = |s: u8| (fx(s) - fx(bk)).abs().max((fy(s) - fy(bk)).abs());
    let here = dist(wk);

    let is_opp = |s: u8| -> bool {
        let (dx, dy) = ((fx(s) - fx(bk)).abs(), (fy(s) - fy(bk)).abs());
        (dx == 0 && dy == 2) || (dy == 0 && dx == 2)
    };

    let on_box_line =
        |s: u8| (fx(s) >= flo && fx(s) <= fhi) || (fy(s) >= rlo && fy(s) <= rhi);

    let squeeze_sq = if bx0 < rx0 || bx0 > rx0 {
        mk(bx0, ry0)
    } else {
        mk(rx0, by0)
    };
    let mut bestk: Option<((i32, bool, bool, bool), u8)> = None;
    let mut cands2: Vec<((i32, i32, i32, i32, i32, (i32, i32)), (u8, u8))> = Vec::new();
    for &(nk, nr) in &wm {
        if nk == wk || !q_rook_safe(nr, bk, nk) || q_stalemates(nk, nr, bk) {
            continue;
        }

        if !rook_safe(wr, bk, nk) {
            continue;
        }
        let d = dist(nk);

        if d > here && std::env::var("QNEARER").unwrap_or_default() == "1" {
            continue;
        }

        if !off_his_line(nk) || !guarded(nk, wr, bk) {
            continue;
        }

        let manh = (fx(nk) - fx(bk)).abs() + (fy(nk) - fy(bk)).abs();

        let makes_cage = if std::env::var("QCAGEMAKE").unwrap_or_default() == "1"
            && cage_after(wk, wr, bk).is_none()
        {
            cage_after(nk, wr, bk).is_none() as i32
        } else {
            0
        };

        let key2 = match std::env::var("QORD").unwrap_or_default().as_str() {
            "manh" => (d, manh, 0, 0, 0),
            "manhopp" => (d, manh, !is_opp(nk) as i32, 0, 0),
            "oppmanh" => (d, !is_opp(nk) as i32, manh, 0, 0),
            "manhbox" => (d, manh, on_box_line(nk) as i32, !is_opp(nk) as i32, 0),
            "manhsq" => (d, manh, !adjacent(nk, squeeze_sq) as i32, !is_opp(nk) as i32, 0),

            "danielonly" | "danielraw" => (d, !is_opp(nk) as i32, 0, 0, 0),

            "" | "manhonly" | "manhpure" => (makes_cage, manh, 0, 0, 0),
            _ => (0, 0, 0, 0, 0),
        };
        let tb = if matches!(std::env::var("QORD").unwrap_or_default().as_str(),
                             "danielraw" | "manhpure") {
            (0, 0)
        } else {
            qtb(wk, nk)
        };
        cands2.push(((key2.0, key2.1, key2.2, key2.3, key2.4, tb), (nk, wr)));
        let key = match std::env::var("QORD").unwrap_or_default().as_str() {
            "sq" => (d, !adjacent(nk, squeeze_sq), on_box_line(nk), !is_opp(nk)),
            "opp" => (d, !is_opp(nk), on_box_line(nk), !adjacent(nk, squeeze_sq)),
            "sqopp" => (d, !adjacent(nk, squeeze_sq), !is_opp(nk), on_box_line(nk)),
            "oppbox" => (d, !is_opp(nk), !adjacent(nk, squeeze_sq), on_box_line(nk)),
            _ => (d, on_box_line(nk), !adjacent(nk, squeeze_sq), !is_opp(nk)),
        };
        if bestk.map_or(true, |(bk2, _)| key < bk2) {
            bestk = Some((key, nk));
        }
    }

    let baseline_key = std::env::var("QORD").map(|v| v.is_empty() || v == "manh")
        .unwrap_or(true);
    if !cands2.is_empty() && baseline_key {
        let dmin = cands2.iter().map(|(k, _)| k.0).min().unwrap();
        let at_d: Vec<_> = cands2.iter().filter(|(k, _)| k.0 == dmin).collect();
        CLOSE_DECISIONS.fetch_add(1, std::sync::atomic::Ordering::Relaxed);
        let mmin = at_d.iter().map(|(k, _)| k.1).min().unwrap();
        if at_d.iter().any(|(k, _)| k.1 != mmin) {
            CLOSE_MANH_DECIDES.fetch_add(1, std::sync::atomic::Ordering::Relaxed);
        }
        if !at_d.iter().any(|(_, mv)| is_opp(mv.0)) {
            CLOSE_NO_OPP.fetch_add(1, std::sync::atomic::Ordering::Relaxed);
        }
    }
    let ord = std::env::var("QORD").unwrap_or_default();
    let use2 = ord.is_empty() || ord.starts_with("manh") || ord.starts_with("oppmanh")
        || ord.starts_with("daniel");
    let bestk = if use2 {
        qbest(5, (wk, wr, bk), &cands2).map(|(nk, _)| ((dist(nk), false, false, false), nk))
    } else {
        bestk
    };
    if let Some(((d, _, _, _), nk)) = bestk {
        if d < here {
            return Some((nk, wr));
        }

        let mut forcing = false;

        if std::env::var("QGATE").unwrap_or_default() != "size" {
            for &(nk2, nr2) in &wm {
                if nk2 != wk || !q_rook_safe(nr2, bk, nk2) || q_stalemates(nk2, nr2, bk) {
                    continue;
                }
                black_moves(nk2, nr2, bk, &mut bm);
                if !bm.is_empty() && bm.iter().all(|&(d, _)| mate_in_one(nk2, nr2, d)) {
                    forcing = true;
                }
            }
        } else {
            let force_gate: i32 =
                std::env::var("QFORCE").ok().and_then(|v| v.parse().ok()).unwrap_or(2);
            let gate_val = if std::env::var("QFORCEM").unwrap_or_default() == "cage" {
                cage_size(wk, wr, bk).unwrap_or(999)
            } else {
                box_area_k(wk, wr, bk)
            };
            if gate_val <= force_gate {
                for &(nk2, nr2) in &wm {
                    if nk2 != wk || !adjacent(wk, nr2) || !q_rook_safe(nr2, bk, nk2) {
                        continue;
                    }
                    if q_stalemates(nk2, nr2, bk) {
                        continue;
                    }
                    black_moves(nk2, nr2, bk, &mut bm);
                    if bm.len() <= 1 {
                        forcing = true;
                    }
                }
            }
        }
        if !forcing {
            return Some((nk, wr));
        }
    }

    let mut cands: Vec<((i32, usize, i32, i32, (i32, i32)), (u8, u8))> = Vec::new();
    for &(nk, nr) in &wm {
        if nk != wk || !q_rook_safe(nr, bk, nk) || q_stalemates(nk, nr, bk) {
            continue;
        }
        black_moves(nk, nr, bk, &mut bm);

        let wtie = std::env::var("QWTIE").unwrap_or_default();
        let quiet = if wtie == "check" { rook_hits(nr, bk, nk) as i32 } else { 0 };
        let boxv = if wtie == "box" {
            0
        } else if wtie == "cage" {
            cage_size(wk, nr, bk).unwrap_or(999)
        } else {
            box_area_k(nk, nr, bk)
        };

        let forces_mate = !bm.is_empty() && bm.iter().all(|&(d, _)| mate_in_one(wk, nr, d));
        cands.push(((!forces_mate as i32, bm.len(), quiet, boxv, qtb(wr, nr)), (wk, nr)));
    }
    if std::env::var("QWAITSEL").unwrap_or_default() == "all" {
        for c in cands.iter_mut() {
            c.0 .0 = 0;
        }
    }

    if std::env::var("QWAITSEL").unwrap_or_default() == "strict" {
        cands.retain(|c| c.0 .0 == 0);
    }
    if std::env::var("QWAIT").unwrap_or_default() != "0" {
        if let Some(mv) = qbest(6, (wk, wr, bk), &cands) {
            return Some(mv);
        }
    }
    None
}
