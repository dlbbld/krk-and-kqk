//! KQK method: `docs/kqk-cage-knight-method.md`.
//! Move selection is independent of the KRK core and both rook methods.

pub use crate::board::{NPOS, adjacent, fx, fy, idx, mk, name, on, unidx};
pub mod instrumentation;
pub mod position;
pub use instrumentation::*;
pub use position::*;

/// Rectangle dimensions excluding the queen's rank and file.
/// Returns None when the kings or queen leave a boundary open.
pub fn cage_dims_q(wk: u8, wq: u8, bk: u8) -> Option<(i32, i32)> {
    if fx(bk) == fx(wq) || fy(bk) == fy(wq) {
        return None;
    }
    let (qx, qy) = (fx(wq), fy(wq));
    let (bx, by) = (fx(bk), fy(bk));
    let (fl, fh) = if bx < qx { (0, qx - 1) } else { (qx + 1, 7) };
    let (rl, rh) = if by < qy { (0, qy - 1) } else { (qy + 1, 7) };
    if fx(wk) >= fl && fx(wk) <= fh && fy(wk) >= rl && fy(wk) <= rh {
        return None;
    }
    if (fx(wk) == qx && fy(wk) >= rl && fy(wk) <= rh)
        || (fy(wk) == qy && fx(wk) >= fl && fx(wk) <= fh)
    {
        return None;
    }
    Some((fh - fl + 1, rh - rl + 1))
}

pub fn cage_size_q(wk: u8, wq: u8, bk: u8) -> Option<i32> {
    cage_dims_q(wk, wq, bk).map(|(f, r)| f * r)
}

#[doc(hidden)]
#[inline]
pub fn is_knight_dist(a: u8, b: u8) -> bool {
    let dx = (fx(a) - fx(b)).abs();
    let dy = (fy(a) - fy(b)).abs();
    (dx == 1 && dy == 2) || (dx == 2 && dy == 1)
}

#[doc(hidden)]
#[inline]
pub fn manhattan(a: u8, b: u8) -> i32 {
    (fx(a) - fx(b)).abs() + (fy(a) - fy(b)).abs()
}

#[doc(hidden)]
#[inline]

pub fn queen_protected_or_not_adjacent(sq: u8, bk: u8, wk: u8) -> bool {
    if !QUEEN_SAFETY_ON.load(std::sync::atomic::Ordering::Relaxed) {
        return true;
    }
    !adjacent(sq, bk) || adjacent(sq, wk)
}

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
            continue;
        }
        black_moves(nk, nq, bk, &mut bm);
        if bm.is_empty() && queen_hits(nq, bk, nk) {
            out.push((nk, nq));
        }
    }
    out
}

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

#[doc(hidden)]
pub fn queen_cage_candidates(
    wk: u8,
    bk: u8,
    wm: &[(u8, u8)],
    cur_cage: Option<i32>,
) -> Vec<(bool, i32, u8)> {
    let mut out = Vec::new();
    for &(nk, nq) in wm {
        if nk != wk {
            continue;
        }

        if !queen_protected_or_not_adjacent(nq, bk, wk) {
            continue;
        }

        let _ = cur_cage;
        if let Some(cage) = cage_size_q(wk, nq, bk) {
            out.push((is_knight_dist(nq, bk), cage, nq));
        }
    }
    out
}

#[doc(hidden)]
pub fn best_cage_move(wk: u8, wq: u8, bk: u8, cands: &[(bool, i32, u8)]) -> Option<(u8, u8)> {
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

    let mut any: Vec<(i32, u8)> = Vec::new();
    for &(nk, nq) in wm {
        if nk != wk {
            continue;
        }
        any.push((manhattan(wq, nq), nq));
    }
    any.into_iter()
        .min_by_key(|&(d, sq)| (d, sq))
        .map(|(_, nq)| (wk, nq))
}

#[doc(hidden)]
pub fn corner_pair_confinement(wk: u8, wq: u8, bk: u8) -> Option<(u8, u8)> {
    let mut bm = Vec::new();
    black_moves(wk, wq, bk, &mut bm);
    if bm.len() != 1 || bm[0].1 {
        return None;
    }
    let other = bm[0].0;
    let mut bm2 = Vec::new();
    black_moves(wk, wq, other, &mut bm2);
    if bm2.len() != 1 || bm2[0].1 || bm2[0].0 != bk {
        return None;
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

#[doc(hidden)]
pub fn king_target_band(wk: u8, wq: u8, bk: u8) -> Option<Vec<u8>> {
    let (c, o) = corner_pair_confinement(wk, wq, bk)?;
    let (cx, cy) = (fx(c), fy(c));
    let (ox, oy) = (fx(o), fy(o));
    let targets = if cx == ox {
        let perp = if cx == 0 { 2 } else { -2 };
        let conf = 2 * (oy - cy).signum();
        vec![
            mk(cx + perp, cy),
            mk(ox + perp, oy),
            mk(cx + perp, cy + conf),
        ]
    } else {
        let perp = if cy == 0 { 2 } else { -2 };
        let conf = 2 * (ox - cx).signum();
        vec![
            mk(cx, cy + perp),
            mk(ox, oy + perp),
            mk(cx + conf, cy + perp),
        ]
    };
    Some(targets.into_iter().filter(|&t| on(fx(t), fy(t))).collect())
}

/// Shortest king-path distances to the target band, excluding the queen's square.
/// Paths may detour instead of decreasing geometric distance at every step.
#[doc(hidden)]
pub fn dist_to_band(wq: u8, _bk: u8, band: &[u8]) -> [i32; 64] {
    use std::collections::VecDeque;
    let mut dist = [-1i32; 64];
    let mut q = VecDeque::new();
    for &t in band {
        if t as usize == wq as usize {
            continue;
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

#[doc(hidden)]
pub fn king_target_band_march(wk: u8, wq: u8, bk: u8, wm: &[(u8, u8)]) -> Option<(u8, u8)> {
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

    if KING_CAGE_BAN.load(std::sync::atomic::Ordering::Relaxed) {
        if outside.is_empty() && !inside.is_empty() {
            N_KING_INSIDE_BANNED.fetch_add(1, std::sync::atomic::Ordering::Relaxed);
        }
        return outside
            .into_iter()
            .min_by_key(|&(d, sq)| (d, sq))
            .map(|(_, nk)| (nk, wq));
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

#[doc(hidden)]
#[inline]
pub fn chebyshev(a: u8, b: u8) -> i32 {
    (fx(a) - fx(b)).abs().max((fy(a) - fy(b)).abs())
}

#[doc(hidden)]
pub fn same_side(old_wq: u8, new_wq: u8, bk: u8) -> bool {
    (fx(new_wq) - fx(bk)).signum() == (fx(old_wq) - fx(bk)).signum()
        && (fy(new_wq) - fy(bk)).signum() == (fy(old_wq) - fy(bk)).signum()
}

#[doc(hidden)]
#[inline]

pub fn corner_scope(bk: u8) -> Option<u8> {
    for &c in &[0u8, 7, 56, 63] {
        if (fx(bk) - fx(c)).abs() + (fy(bk) - fy(c)).abs() <= 1 {
            return Some(c);
        }
    }
    None
}

#[doc(hidden)]
pub fn corner_barred(corner: u8) -> [u8; 2] {
    let mut out = [64u8; 2];
    let mut n = 0;
    for (df, dr) in [
        (1, 2),
        (2, 1),
        (-1, 2),
        (-2, 1),
        (1, -2),
        (2, -1),
        (-1, -2),
        (-2, -1),
    ] {
        let (nf, nr) = (fx(corner) + df, fy(corner) + dr);
        if on(nf, nr) && n < 2 {
            out[n] = mk(nf, nr);
            n += 1;
        }
    }
    out
}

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

/// Complete permitted move set for the current KQK method.
/// The selected instruction is recorded by `rule_last`.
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
            all_cands
                .into_iter()
                .filter(|&(_, _, sq)| !barred.contains(&sq))
                .collect()
        }
    };
    let progress_cands: Vec<(bool, i32, u8)> = match cur_cage {
        None => all_cands.clone(),
        Some(cs) => all_cands
            .iter()
            .copied()
            .filter(|&(kd, cage, _)| kd || cage < cs)
            .collect(),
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

    if cur_cage.is_none() && L_ESTABLISH_MULTI.load(Relaxed) && !progress_cands.is_empty() {
        let l_moves: Vec<(u8, u8)> = progress_cands
            .iter()
            .filter(|&&(kd, _, _)| kd)
            .map(|&(_, _, sq)| (wk, sq))
            .collect();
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
        rule_set(if in_l_cage {
            KQK_RULES[3]
        } else {
            KQK_RULES[4]
        });
        return vec![mv];
    }
    if let Some(mv) = king_march(wk, wq, bk, &wm) {
        return vec![mv];
    }
    Vec::new()
}

#[doc(hidden)]
pub fn edge_cross_allowed(wq: u8, bk: u8) -> bool {
    on_edge(wq)
        && (!EDGE_CROSS_NEEDS_L.load(std::sync::atomic::Ordering::Relaxed)
            || is_knight_dist(wq, bk))
}

#[doc(hidden)]
pub fn on_edge(sq: u8) -> bool {
    fx(sq) == 0 || fx(sq) == 7 || fy(sq) == 0 || fy(sq) == 7
}

#[doc(hidden)]
pub fn in_cage_q(sq: u8, wk: u8, wq: u8, bk: u8) -> bool {
    if cage_size_q(wk, wq, bk).is_none() {
        return false;
    }
    let (qx, qy) = (fx(wq), fy(wq));
    let (bx, by) = (fx(bk), fy(bk));
    let (fl, fh) = if bx < qx { (0, qx - 1) } else { (qx + 1, 7) };
    let (rl, rh) = if by < qy { (0, qy - 1) } else { (qy + 1, 7) };

    let on_wall = (fx(sq) == qx && fy(sq) >= rl && fy(sq) <= rh)
        || (fy(sq) == qy && fx(sq) >= fl && fx(sq) <= fh);
    let inside = (fx(sq) >= fl && fx(sq) <= fh && fy(sq) >= rl && fy(sq) <= rh) || on_wall;
    if inside {
        N_IN_CAGE_EXCLUDED.fetch_add(1, std::sync::atomic::Ordering::Relaxed);
    }
    inside
}

#[doc(hidden)]
pub fn king_march(wk: u8, wq: u8, bk: u8, wm: &[(u8, u8)]) -> Option<(u8, u8)> {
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
    if let Some((_, nk)) = outside.into_iter().min_by_key(|&(d, sq)| (d, sq)) {
        rule_set(KQK_RULES[6]);
        return Some((nk, wq));
    }

    if !KING_CAGE_BAN.load(std::sync::atomic::Ordering::Relaxed) {
        if let Some((_, nk)) = inside.into_iter().min_by_key(|&(d, sq)| (d, sq)) {
            N_KING_INSIDE_FALLBACK.fetch_add(1, std::sync::atomic::Ordering::Relaxed);
            return Some((nk, wq));
        }
    } else if !inside.is_empty() {
        N_KING_INSIDE_BANNED.fetch_add(1, std::sync::atomic::Ordering::Relaxed);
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
    if KING_CAGE_BAN.load(std::sync::atomic::Ordering::Relaxed) {
        if !kd_outside.is_empty() {
            rule_set(KQK_RULES[7]);
        }
        return kd_outside.into_iter().min().map(|nk| (nk, wq));
    }
    kd_outside
        .into_iter()
        .min()
        .or_else(|| kd_inside.into_iter().min())
        .map(|nk| (nk, wq))
}

fn king_chebyshev_no_cage(wk: u8, wq: u8, bk: u8, wm: &[(u8, u8)]) -> Option<(u8, u8)> {
    let mut cands: Vec<(i32, u8)> = Vec::new();
    for &(nk, nq) in wm {
        if nq != wq {
            continue;
        }
        if in_cage_q(nk, wk, wq, bk) {
            continue;
        }
        cands.push((chebyshev(nk, bk), nk));
    }
    cands
        .into_iter()
        .min_by_key(|&(d, sq)| (d, sq))
        .map(|(_, nk)| (nk, wq))
}

fn king_approach_kd_from_queen(wk: u8, wq: u8, bk: u8, wm: &[(u8, u8)]) -> Option<(u8, u8)> {
    let mut outside: Vec<(i32, u8)> = Vec::new();
    let mut inside: Vec<(i32, u8)> = Vec::new();
    for &(nk, nq) in wm {
        if nq != wq {
            continue;
        }
        if !is_knight_dist(nk, wq) {
            continue;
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

fn opposition_check(wk: u8, wq: u8, bk: u8, wm: &[(u8, u8)]) -> Option<(u8, u8)> {
    let target = if fx(wk) == fx(bk) && (fy(wk) - fy(bk)).abs() == 2 {
        mk(fx(wq), fy(bk))
    } else if fy(wk) == fy(bk) && (fx(wk) - fx(bk)).abs() == 2 {
        mk(fx(bk), fy(wq))
    } else {
        return None;
    };
    for &(nk, nq) in wm {
        if nk != wk || nq != target {
            continue;
        }
        if !queen_hits(nq, bk, wk) {
            continue;
        }
        return Some((nk, nq));
    }
    None
}

/// Deterministic selector used by the game-output commands.
pub fn daniel_kqk(wk: u8, wq: u8, bk: u8) -> Option<(u8, u8)> {
    use std::sync::atomic::Ordering::Relaxed;
    if let Some(mv) = mate_in_one_q(wk, wq, bk) {
        N_MATE1.fetch_add(1, Relaxed);
        return Some(mv);
    }
    let mut wm = Vec::new();
    white_moves(wk, wq, bk, &mut wm);

    if let Some(mv) = king_target_band_march(wk, wq, bk, &wm) {
        N_CORNER_BAND_MARCH.fetch_add(1, Relaxed);
        return Some(mv);
    }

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

    let _ = king_chebyshev_no_cage;
    let raw_cands = queen_cage_candidates(wk, bk, &wm, cur_cage);
    let _ = cur_dims;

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
            all_cands
                .into_iter()
                .filter(|&(_, _, sq)| !barred.contains(&sq))
                .collect()
        }
    };
    let progress_cands: Vec<(bool, i32, u8)> = match cur_cage {
        None => all_cands.clone(),
        Some(cs) => all_cands
            .iter()
            .copied()
            .filter(|&(kd, cage, _)| kd || cage < cs)
            .collect(),
    };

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

    let _ = (opposition_check, king_approach_kd_from_queen);

    if let Some(mv) = king_march(wk, wq, bk, &wm) {
        if manhattan(mv.0, bk) < manhattan(wk, bk) {
            N_KING_MANHATTAN.fetch_add(1, Relaxed);
        } else {
            N_KING_KNIGHT_FALLBACK.fetch_add(1, Relaxed);
        }
        return Some(mv);
    }

    let _ = queen_to_side;

    let _ = &all_cands;

    None
}
