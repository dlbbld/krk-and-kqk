//! Exact solvers, measurements and game-output tools for KQK.
use crate::variants::*;
use krk_and_kqk::kqk::*;

pub fn optimal_dtm() -> (Vec<i16>, Vec<i16>) {
    let mut wtm = vec![-1i16; NPOS];
    let mut btm = vec![-1i16; NPOS];
    let mut wm = Vec::with_capacity(32);
    let mut bm = Vec::with_capacity(8);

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
    println!(
        "branch tallies (a position may be visited more than once across the fixpoint's passes, so these are relative, not a census):"
    );
    println!("  mate in one:              {}", N_MATE1.load(Relaxed));
    println!(
        "  corner-target-band march: {}",
        N_CORNER_BAND_MARCH.load(Relaxed)
    );
    println!(
        "  king, cage+KD already set (retired):{}",
        N_KING_CHEBYSHEV_NO_QUEEN.load(Relaxed)
    );
    println!(
        "  invalid cage, treated as none:{}",
        N_INVALID_CAGE.load(Relaxed)
    );
    println!(
        "  corner rule, confine to two:{}",
        N_CORNER_CONFINE.load(Relaxed)
    );
    println!("  cage move, file-reduce, KD:{}", N_CAGE_KD.load(Relaxed));
    println!(
        "  cage move, file-reduce, plain:{}",
        N_CAGE_PLAIN.load(Relaxed)
    );
    println!(
        "  queen KD, rank-reduce (files const):{}",
        N_QUEEN_KNIGHT_REPOSITION.load(Relaxed)
    );
    println!(
        "  king approach, KD from queen (plateau):{}",
        N_KING_APPROACH_KD_FROM_QUEEN.load(Relaxed)
    );
    println!(
        "  opposition check (plateau):{}",
        N_OPPOSITION_CHECK.load(Relaxed)
    );
    println!(
        "  king march (Manhattan):   {}",
        N_KING_MANHATTAN.load(Relaxed)
    );
    println!(
        "  king march (knight post): {}",
        N_KING_KNIGHT_FALLBACK.load(Relaxed)
    );
    println!("  queen to the side:        {}", N_SIDE_SETUP.load(Relaxed));
    println!(
        "  waiting move:             {}",
        N_WAITING_MOVE.load(Relaxed)
    );
}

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
                continue;
            };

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

pub fn corner_pair_target_reached(wk: u8, wq: u8, bk: u8) -> bool {
    mate_in_one_q(wk, wq, bk).is_some() || corner_pair_confinement(wk, wq, bk).is_some()
}

pub fn queen_only_kd_move(wk: u8, wq: u8, bk: u8, require_kd_even_first: bool) -> Option<(u8, u8)> {
    let mut wm = Vec::new();
    white_moves(wk, wq, bk, &mut wm);
    let cur_cage = cage_size_q(wk, wq, bk);
    let mut best: Option<(i32, u8)> = None;
    for &(nk, nq) in &wm {
        if nk != wk {
            continue;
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
            btm[i] = if queen_hits(wq, bk, wk) { 0 } else { -2 };
        }
    }
    let mut iter_n = 0u32;
    loop {
        iter_n += 1;
        let mut changed = false;
        for i in 0..NPOS {
            let (wk, wq, bk) = unidx(i);
            if !legal_wtm(wk, wq, bk) || wtm[i] != -1 {
                continue;
            }
            let Some((nk, nq)) = queen_only_kd_move(wk, wq, bk, require_kd_even_first) else {
                wtm[i] = -2;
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
            eprintln!(
                "iter {iter_n}: changed={changed} wtm unresolved={w_unresolved} btm unresolved={b_unresolved}"
            );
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

pub fn queen_only_any_cage_moves(wk: u8, wq: u8, bk: u8) -> Vec<u8> {
    let mut wm = Vec::new();
    white_moves(wk, wq, bk, &mut wm);
    let mut kd_moves = Vec::new();
    let mut any_moves = Vec::new();
    for &(nk, nq) in &wm {
        if nk != wk {
            continue;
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

pub fn queen_only_l_distance_shrink_or_any(wk: u8, wq: u8, bk: u8) -> Vec<u8> {
    let mut wm = Vec::new();
    white_moves(wk, wq, bk, &mut wm);
    let cur_cage = cage_size_q(wk, wq, bk);
    let already_kd = is_knight_dist(wq, bk);
    let mut kd_moves = Vec::new();
    let mut any_moves = Vec::new();
    for &(nk, nq) in &wm {
        if nk != wk {
            continue;
        }
        let Some(cage) = cage_size_q(wk, nq, bk) else {
            continue;
        };
        let kd = is_knight_dist(nq, bk);
        if !already_kd {
            if kd {
                kd_moves.push(nq);
            } else {
                any_moves.push(nq);
            }
        } else if let Some(cs) = cur_cage {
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
            uci.push(format!(
                "{}{}",
                name(if nk != wk { wk } else { wq }),
                name(if nk != wk { nk } else { nq })
            ));
            let mut bm = Vec::new();
            black_moves(nk, nq, bk, &mut bm);
            if bm.is_empty() {
                break;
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
                continue;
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
    println!(
        "  unresolved (some allowed choice never converges): {}",
        tot - ok
    );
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
    println!(
        "  unresolved (stuck / policy declined / cycle): {}",
        tot - ok
    );
}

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
                if nk != ck {
                    format!("K{}", name(nk))
                } else {
                    format!("Q{}", name(nq))
                },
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

pub fn explain(wk: u8, wq: u8, bk: u8) {
    println!("position: {}", fen(wk, wq, bk, true));
    let raw_cage = cage_size_q(wk, wq, bk);

    let mut bm0 = Vec::new();
    black_moves(wk, wq, bk, &mut bm0);
    let cur_cage = if raw_cage.is_some() && bm0.is_empty() {
        None
    } else {
        raw_cage
    };
    if raw_cage.is_some() && bm0.is_empty() {
        println!(
            "current cage: {raw_cage:?} -- INVALID (the black king has no square), counts as none"
        );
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
    println!(
        "policy chooses: {:?}",
        daniel_kqk(wk, wq, bk).map(|(nk, nq)| {
            if nk != wk {
                format!("K{}", name(nk))
            } else {
                format!("Q{}", name(nq))
            }
        })
    );
}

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
    println!(
        "mate-in-one roots: {one} with exactly one mating square, {tied} with more than one (a real tie)"
    );
}

pub fn best_moves(wk: u8, wq: u8, bk: u8) {
    println!("computing exact DTM (whole table, ~1s)...");
    let (wtm, btm) = optimal_dtm();
    let v = wtm[idx(wk, wq, bk)];
    println!(
        "position {}: optimal DTM = {v} plies",
        fen(wk, wq, bk, true)
    );
    let mut wm = Vec::new();
    white_moves(wk, wq, bk, &mut wm);
    let mut scored: Vec<(i16, u8, u8)> = Vec::new();
    for &(nk, nq) in &wm {
        let bv = btm[idx(nk, nq, bk)];
        scored.push((bv, nk, nq));
    }
    scored.sort();
    for (bv, nk, nq) in scored {
        let mv = if nk != wk {
            format!("K{}", name(nk))
        } else {
            format!("Q{}", name(nq))
        };
        let mark = if bv >= 0 && bv + 1 == v {
            " <= OPTIMAL"
        } else {
            ""
        };
        println!("  {mv:6} -> btm={bv}{mark}");
    }
}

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
            uci.push(format!(
                "{}{}",
                name(from),
                name(if nk != wk { nk } else { nq })
            ));
            let mut bm = Vec::new();
            black_moves(nk, nq, bk, &mut bm);
            if bm.is_empty() {
                break;
            }

            let mut worst_reply = bm[0].0;
            let mut worst_val = -2i32;
            for &(d, cap) in &bm {
                if cap {
                    worst_reply = d;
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
            uci.push(format!(
                "{}{}",
                name(from),
                name(if nk != wk { nk } else { nq })
            ));
            let mut bm = Vec::new();
            black_moves(nk, nq, bk, &mut bm);
            if bm.is_empty() {
                break;
            }
            let mut worst_reply = bm[0].0;
            let mut worst_val = -2i32;
            for &(d, cap) in &bm {
                if cap {
                    worst_reply = d;
                    break;
                }
                let v = val[idx(nk, nq, d)];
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

pub fn trace_unresolved_uci(
    policy: impl Fn(u8, u8, u8) -> Option<(u8, u8)>,
    n: usize,
    max_steps: usize,
) {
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
                break;
            };
            let from = if nk != ck { ck } else { cq };
            uci.push(format!(
                "{}{}",
                name(from),
                name(if nk != ck { nk } else { nq })
            ));
            let mut bm = Vec::new();
            black_moves(nk, nq, cb, &mut bm);
            if bm.is_empty() {
                break;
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
        println!(
            "{} | {} | {}",
            root_fen,
            uci.join(" "),
            if closed { "CYCLE" } else { "OPEN" }
        );
    }
}
