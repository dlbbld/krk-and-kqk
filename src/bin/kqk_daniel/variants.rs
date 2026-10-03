//! Alternative policies used only by diagnostic commands.
use krk_and_kqk::kqk::*;

pub fn is_stalemate_after(nk: u8, nq: u8, bk: u8) -> bool {
    let mut bm = Vec::with_capacity(8);
    black_moves(nk, nq, bk, &mut bm);
    bm.is_empty() && !queen_hits(nq, bk, nk)
}

pub fn best_cage_move_rev(wk: u8, wq: u8, bk: u8, cands: &[(bool, i32, u8)]) -> Option<(u8, u8)> {
    let key = |sq: u8, cage: i32| (cage, !same_side(wq, sq, bk), std::cmp::Reverse(sq));
    let best_kd = cands
        .iter()
        .filter(|&&(kd, _, _)| kd)
        .min_by_key(|&&(_, cage, sq)| key(sq, cage));
    let best_any = cands.iter().min_by_key(|&&(_, cage, sq)| key(sq, cage));
    let pick = best_kd.or(best_any);
    pick.map(|&(_, _, nq)| (wk, nq))
}

pub fn king_march_multi(wk: u8, wq: u8, bk: u8, wm: &[(u8, u8)]) -> Vec<(u8, u8)> {
    if let Some(band) = king_target_band(wk, wq, bk) {
        if band.contains(&wk) {
            return Vec::new();
        }
        let dist = dist_to_band(wq, bk, &band);
        let here = dist[wk as usize];
        if here < 0 {
            return Vec::new();
        }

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

pub fn king_target_band_march_rev(wk: u8, wq: u8, bk: u8, wm: &[(u8, u8)]) -> Option<(u8, u8)> {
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
        .or_else(|| {
            inside
                .into_iter()
                .min_by_key(|&(d, sq)| (d, std::cmp::Reverse(sq)))
        })
        .map(|(_, nk)| (nk, wq))
}

pub fn king_march_rev(wk: u8, wq: u8, bk: u8, wm: &[(u8, u8)]) -> Option<(u8, u8)> {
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
    if let Some((_, nk)) = outside
        .into_iter()
        .min_by_key(|&(d, sq)| (d, std::cmp::Reverse(sq)))
    {
        return Some((nk, wq));
    }
    if let Some((_, nk)) = inside
        .into_iter()
        .min_by_key(|&(d, sq)| (d, std::cmp::Reverse(sq)))
    {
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
    kd_outside
        .into_iter()
        .max()
        .or_else(|| kd_inside.into_iter().max())
        .map(|nk| (nk, wq))
}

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
        Some(_) => raw_cands
            .into_iter()
            .filter(|&(_, _, sq)| on_edge(wq) || same_side(wq, sq, bk))
            .collect(),
    };
    let already_l = cur_cage.is_some() && is_knight_dist(wq, bk);
    if !already_l {
        let kd_moves: Vec<(u8, u8)> = all_cands
            .iter()
            .filter(|&&(kd, _, _)| kd)
            .map(|&(_, _, sq)| (wk, sq))
            .collect();

        let kd_moves = if on_edge(wq) {
            let inside: Vec<(u8, u8)> = kd_moves
                .iter()
                .copied()
                .filter(|&(_, sq)| !on_edge(sq))
                .collect();
            if !inside.is_empty() { inside } else { kd_moves }
        } else {
            kd_moves
        };
        if !kd_moves.is_empty() {
            return kd_moves;
        }
    }
    let progress_cands: Vec<(bool, i32, u8)> = match cur_cage {
        None => all_cands.clone(),
        Some(cs) => all_cands
            .iter()
            .copied()
            .filter(|&(kd, cage, _)| kd || cage < cs)
            .collect(),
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

pub fn daniel_kqk_allowed_no_cage_any_size(wk: u8, wq: u8, bk: u8) -> Vec<(u8, u8)> {
    if let Some(mv) = mate_in_one_q(wk, wq, bk) {
        return vec![mv];
    }
    let mut wm = Vec::new();
    white_moves(wk, wq, bk, &mut wm);
    if let Some(mv) = king_target_band_march(wk, wq, bk, &wm) {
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
        None => raw_cands.clone(),
        Some(_) => raw_cands
            .into_iter()
            .filter(|&(_, _, sq)| edge_cross_allowed(wq, bk) || same_side(wq, sq, bk))
            .collect(),
    };
    let all_cands: Vec<(bool, i32, u8)> = match corner_scope(bk) {
        None => all_cands,
        Some(c) => {
            let barred = corner_barred(c);
            all_cands
                .into_iter()
                .filter(|&(_, _, sq)| !barred.contains(&sq))
                .collect()
        }
    };
    if cur_cage.is_none() {
        let kd_group: Vec<(u8, u8)> = all_cands
            .iter()
            .copied()
            .filter(|&(kd, _, _)| kd)
            .map(|(_, _, sq)| (wk, sq))
            .collect();
        if !kd_group.is_empty() {
            return kd_group;
        }
        if !all_cands.is_empty() {
            return all_cands.iter().map(|&(_, _, sq)| (wk, sq)).collect();
        }
    } else {
        let cs = cur_cage.unwrap();
        let in_l_cage = is_knight_dist(wq, bk);
        let progress_cands: Vec<(bool, i32, u8)> = all_cands
            .iter()
            .copied()
            .filter(|&(kd, cage, _)| kd || cage < cs)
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

    Vec::new()
}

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
        Some(_) => raw_cands
            .into_iter()
            .filter(|&(_, _, sq)| on_edge(wq) || same_side(wq, sq, bk))
            .collect(),
    };
    let progress_cands: Vec<(bool, i32, u8)> = match cur_cage {
        None => all_cands.clone(),
        Some(cs) => all_cands
            .iter()
            .copied()
            .filter(|&(kd, cage, _)| kd || cage < cs)
            .collect(),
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
        Some(_) => raw_cands
            .into_iter()
            .filter(|&(_, _, sq)| on_edge(wq) || same_side(wq, sq, bk))
            .collect(),
    };
    let progress_cands: Vec<(bool, i32, u8)> = match cur_cage {
        None => all_cands.clone(),
        Some(cs) => all_cands
            .iter()
            .copied()
            .filter(|&(kd, cage, _)| kd || cage < cs)
            .collect(),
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
        Some(_) => raw_cands
            .into_iter()
            .filter(|&(_, _, sq)| on_edge(wq) || same_side(wq, sq, bk))
            .collect(),
    };
    let progress_cands: Vec<(bool, i32, u8)> = match cur_cage {
        None => all_cands.clone(),
        Some(cs) => all_cands
            .iter()
            .copied()
            .filter(|&(kd, cage, _)| kd || cage < cs)
            .collect(),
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

pub fn daniel_kqk_allowed_all_ties(wk: u8, wq: u8, bk: u8) -> Vec<(u8, u8)> {
    let mates = mate_in_one_all(wk, wq, bk);
    if !mates.is_empty() {
        return mates.into_iter().map(|nq| (wk, nq)).collect();
    }
    let mut wm = Vec::new();
    white_moves(wk, wq, bk, &mut wm);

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
                let group = if !outside.is_empty() {
                    &outside
                } else {
                    &inside
                };
                if !group.is_empty() {
                    let best = group.iter().map(|&(d, _)| d).min().unwrap();
                    return group
                        .iter()
                        .filter(|&&(d, _)| d == best)
                        .map(|&(_, nk)| (nk, wq))
                        .collect();
                }
            }
        }
    }
    let cur_cage = cage_size_q(wk, wq, bk);
    let raw_cands = queen_cage_candidates(wk, bk, &wm, cur_cage);
    let all_cands: Vec<(bool, i32, u8)> = match cur_cage {
        None => raw_cands,
        Some(_) => raw_cands
            .into_iter()
            .filter(|&(_, _, sq)| on_edge(wq) || same_side(wq, sq, bk))
            .collect(),
    };
    let progress_cands: Vec<(bool, i32, u8)> = match cur_cage {
        None => all_cands.clone(),
        Some(cs) => all_cands
            .iter()
            .copied()
            .filter(|&(kd, cage, _)| kd || cage < cs)
            .collect(),
    };

    let cage_ties = |cands: &[(bool, i32, u8)]| -> Vec<(u8, u8)> {
        let kd_group: Vec<(i32, u8)> = cands
            .iter()
            .copied()
            .filter(|&(kd, _, _)| kd)
            .map(|(_, c, s)| (c, s))
            .collect();
        let group = if !kd_group.is_empty() {
            kd_group
        } else {
            cands.iter().copied().map(|(_, c, s)| (c, s)).collect()
        };
        if group.is_empty() {
            return Vec::new();
        }
        let best = group.iter().map(|&(c, _)| c).min().unwrap();
        group
            .iter()
            .filter(|&&(c, _)| c == best)
            .map(|&(_, sq)| (wk, sq))
            .collect()
    };
    let ties = cage_ties(&progress_cands);
    if !ties.is_empty() {
        return ties;
    }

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
    let m_group = if !m_outside.is_empty() {
        &m_outside
    } else {
        &m_inside
    };
    if !m_group.is_empty() {
        let best = m_group.iter().map(|&(d, _)| d).min().unwrap();
        return m_group
            .iter()
            .filter(|&&(d, _)| d == best)
            .map(|&(_, nk)| (nk, wq))
            .collect();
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
    let kd_group = if !kd_outside.is_empty() {
        &kd_outside
    } else {
        &kd_inside
    };
    if !kd_group.is_empty() {
        return kd_group.iter().map(|&nk| (nk, wq)).collect();
    }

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
        Some(cs) => all_cands
            .iter()
            .copied()
            .filter(|&(_, cage, _)| cage < cs)
            .collect(),
    };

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

pub fn best_cage_move_centre_tb(wk: u8, cands: &[(bool, i32, u8)]) -> Option<(u8, u8)> {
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
        Some(cs) => all_cands
            .iter()
            .copied()
            .filter(|&(_, cage, _)| cage < cs)
            .collect(),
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
        Some(cs) => all_cands
            .iter()
            .copied()
            .filter(|&(_, cage, _)| cage < cs)
            .collect(),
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

pub fn mate_in_one_allowed(wk: u8, wq: u8, bk: u8) -> Vec<(u8, u8)> {
    let embrace = deadly_embrace_mate(wk, wq, bk);
    if !embrace.is_empty() {
        return embrace;
    }
    mate_in_one_all(wk, wq, bk)
        .into_iter()
        .map(|nq| (wk, nq))
        .collect()
}

pub fn daniel_kqk_allowed(wk: u8, wq: u8, bk: u8) -> Vec<(u8, u8)> {
    let mates = mate_in_one_allowed(wk, wq, bk);
    if !mates.is_empty() {
        return mates;
    }
    daniel_kqk(wk, wq, bk).into_iter().collect()
}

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
        Some(cs) => all_cands
            .iter()
            .copied()
            .filter(|&(_, cage, _)| cage < cs)
            .collect(),
    };
    if let Some(mv) = best_cage_move(wk, wq, bk, &shrink_cands) {
        return vec![mv];
    }

    let kd_reposition: Vec<(bool, i32, u8)> =
        all_cands.iter().copied().filter(|&(kd, _, _)| kd).collect();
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

pub fn mate_in_one_all(wk: u8, wq: u8, bk: u8) -> Vec<u8> {
    let mut wm = Vec::new();
    white_moves(wk, wq, bk, &mut wm);
    let mut bm = Vec::new();
    let mut out = Vec::new();
    for &(nk, nq) in &wm {
        if nk != wk {
            continue;
        }
        black_moves(nk, nq, bk, &mut bm);
        if bm.is_empty() && queen_hits(nq, bk, nk) {
            out.push(nq);
        }
    }
    out
}
