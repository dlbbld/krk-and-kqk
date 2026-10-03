//! Work performed by KQK command-line modes.
#![allow(unused_variables)]
use crate::build_id;
use crate::measurements::*;
use crate::variants::*;
use krk_and_kqk::kqk::*;

pub fn command_selftest(args: &[String], mode: &str) {
    selftest();
}

pub fn command_king_first_manhattan_then_chebyshev_scan(args: &[String], mode: &str) {
    let mut roots = 0usize;
    let mut king_choices_checked = 0usize;
    let mut all_ok = true;
    let mut counter_shown = 0usize;
    for i in 0..NPOS {
        let (wk, wq, bk) = unidx(i);
        if !legal_wtm(wk, wq, bk)
            || cage_size_q(wk, wq, bk).is_some()
            || mate_in_one_q(wk, wq, bk).is_some()
        {
            continue;
        }
        let mut wm = Vec::new();
        white_moves(wk, wq, bk, &mut wm);
        let has_queen_cage_now = wm
            .iter()
            .any(|&(nk, nq)| nk == wk && cage_size_q(wk, nq, bk).is_some());
        if has_queen_cage_now {
            continue;
        }
        roots += 1;
        let king_moves: Vec<u8> = wm
            .iter()
            .filter(|&&(nk, nq)| nk != wk && nq == wq)
            .map(|&(nk, _)| nk)
            .collect();
        let best_man = king_moves
            .iter()
            .map(|&nk| manhattan(nk, bk))
            .min()
            .unwrap();
        let man_tied: Vec<u8> = king_moves
            .iter()
            .copied()
            .filter(|&nk| manhattan(nk, bk) == best_man)
            .collect();
        let best_cheb = man_tied.iter().map(|&nk| chebyshev(nk, bk)).min().unwrap();
        for &nk in man_tied
            .iter()
            .filter(|&&nk| chebyshev(nk, bk) == best_cheb)
        {
            king_choices_checked += 1;
            let mut bm = Vec::new();
            black_moves(nk, wq, bk, &mut bm);
            for &(bk2, _cap) in &bm {
                if mate_in_one_q(nk, wq, bk2).is_some() {
                    continue;
                }
                let mut wm2 = Vec::new();
                white_moves(nk, wq, bk2, &mut wm2);
                let queen_cage_now = wm2
                    .iter()
                    .any(|&(nk2, nq2)| nk2 == nk && cage_size_q(nk, nq2, bk2).is_some());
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

pub fn command_king_first_manhattan_scan(args: &[String], mode: &str) {
    let mut roots = 0usize;
    let mut king_choices_checked = 0usize;
    let mut all_ok = true;
    let mut counter_shown = 0usize;
    for i in 0..NPOS {
        let (wk, wq, bk) = unidx(i);
        if !legal_wtm(wk, wq, bk)
            || cage_size_q(wk, wq, bk).is_some()
            || mate_in_one_q(wk, wq, bk).is_some()
        {
            continue;
        }
        let mut wm = Vec::new();
        white_moves(wk, wq, bk, &mut wm);
        let has_queen_cage_now = wm
            .iter()
            .any(|&(nk, nq)| nk == wk && cage_size_q(wk, nq, bk).is_some());
        if has_queen_cage_now {
            continue;
        }
        roots += 1;
        let king_moves: Vec<u8> = wm
            .iter()
            .filter(|&&(nk, nq)| nk != wk && nq == wq)
            .map(|&(nk, _)| nk)
            .collect();
        let best_man = king_moves
            .iter()
            .map(|&nk| manhattan(nk, bk))
            .min()
            .unwrap();
        for &nk in king_moves
            .iter()
            .filter(|&&nk| manhattan(nk, bk) == best_man)
        {
            king_choices_checked += 1;
            let mut bm = Vec::new();
            black_moves(nk, wq, bk, &mut bm);
            for &(bk2, _cap) in &bm {
                if mate_in_one_q(nk, wq, bk2).is_some() {
                    continue;
                }
                let mut wm2 = Vec::new();
                white_moves(nk, wq, bk2, &mut wm2);
                let queen_cage_now = wm2
                    .iter()
                    .any(|&(nk2, nq2)| nk2 == nk && cage_size_q(nk, nq2, bk2).is_some());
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

pub fn command_king_first_chebyshev_scan(args: &[String], mode: &str) {
    let mut roots = 0usize;
    let mut king_choices_checked = 0usize;
    let mut all_ok = true;
    let mut counter_shown = 0usize;
    for i in 0..NPOS {
        let (wk, wq, bk) = unidx(i);
        if !legal_wtm(wk, wq, bk) || cage_size_q(wk, wq, bk).is_some() {
            continue;
        }

        if mate_in_one_q(wk, wq, bk).is_some() {
            continue;
        }
        let mut wm = Vec::new();
        white_moves(wk, wq, bk, &mut wm);
        let has_queen_cage_now = wm
            .iter()
            .any(|&(nk, nq)| nk == wk && cage_size_q(wk, nq, bk).is_some());
        if has_queen_cage_now {
            continue;
        }
        roots += 1;
        let king_moves: Vec<u8> = wm
            .iter()
            .filter(|&&(nk, nq)| nk != wk && nq == wq)
            .map(|&(nk, _)| nk)
            .collect();
        let best_cheb = king_moves
            .iter()
            .map(|&nk| chebyshev(nk, bk))
            .min()
            .unwrap();
        for &nk in king_moves
            .iter()
            .filter(|&&nk| chebyshev(nk, bk) == best_cheb)
        {
            king_choices_checked += 1;
            let mut bm = Vec::new();
            black_moves(nk, wq, bk, &mut bm);
            for &(bk2, _cap) in &bm {
                if mate_in_one_q(nk, wq, bk2).is_some() {
                    continue;
                }
                let mut wm2 = Vec::new();
                white_moves(nk, wq, bk2, &mut wm2);
                let queen_cage_now = wm2
                    .iter()
                    .any(|&(nk2, nq2)| nk2 == nk && cage_size_q(nk, nq2, bk2).is_some());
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
        if all_ok {
            "ALWAYS a queen cage move next".to_string()
        } else {
            format!("{counter_shown}+ counter-examples shown above")
        }
    );
}

pub fn command_no_cage_first_move_scan(args: &[String], mode: &str) {
    let mut no_cage_total = 0usize;
    let mut has_queen_cage_move = 0usize;
    let mut counter_examples = 0usize;
    for i in 0..NPOS {
        let (wk, wq, bk) = unidx(i);
        if !legal_wtm(wk, wq, bk) {
            continue;
        }
        if cage_size_q(wk, wq, bk).is_some() {
            continue;
        }
        no_cage_total += 1;
        let mut wm = Vec::new();
        white_moves(wk, wq, bk, &mut wm);
        let can_create = wm
            .iter()
            .any(|&(nk, nq)| nk == wk && cage_size_q(wk, nq, bk).is_some());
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

pub fn command_queen_only_l_shrink_multi_census(args: &[String], mode: &str) {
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

pub fn command_queen_only_kd_confine_census(args: &[String], mode: &str) {
    for (label, require_kd_even_first) in [
        ("STRICT (first move also knight-distance)", true),
        ("RELAXED (first cage-forming move exempt)", false),
    ] {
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
    println!(
        "== NO SIZE COMPARISON AT ALL (multi-valued: every qualifying move must itself succeed) =="
    );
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
    println!(
        "  {unresolved} unresolved (should be 0 -- a real cycle would be a bug in this scan itself)"
    );
}

pub fn command_queen_only_any_cage_worst_trace(args: &[String], mode: &str) {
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

        let nq = moves
            .iter()
            .copied()
            .max_by_key(|&sq| {
                let mut bm = Vec::new();
                black_moves(wk, sq, bk, &mut bm);
                if bm.is_empty() {
                    2
                } else {
                    let mut interesting = 0i32;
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
                    -interesting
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

pub fn command_queen_only_l_shrink_unresolved_sample(args: &[String], mode: &str) {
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

pub fn command_queen_only_l_shrink_dfs_cycle_find(args: &[String], mode: &str) {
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
            return None;
        }
        if depth >= max_depth {
            return None;
        }
        let key = (wq, bk);
        if path.contains(&(wk, wq, bk)) {
            return Some(trail.clone());
        }
        let moves = queen_only_l_distance_shrink_or_any(wk, wq, bk);
        if moves.is_empty() {
            return None;
        }
        path.push((wk, wq, bk));
        for &nq in &moves {
            let mut bm = Vec::new();
            black_moves(wk, nq, bk, &mut bm);
            if bm.is_empty() {
                continue;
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
        None => println!(
            "no cycle found within depth {max_depth} (either it always succeeds, or the cycle is longer/needs a different branch)"
        ),
    }
}

pub fn command_queen_only_l_shrink_worst_trace(args: &[String], mode: &str) {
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

pub fn command_queen_only_any_cage_unresolved_sample(args: &[String], mode: &str) {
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

pub fn command_edge_orthogonal_reflection_check(args: &[String], mode: &str) {
    let mut in_scope = 0usize;
    let mut king_blocks = 0usize;
    let mut off_board = 0usize;
    let mut not_kd = 0usize;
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

        let (qx, qy) = (fx(wq), fy(wq));
        let (bx, by) = (fx(bk), fy(bk));
        let (rx, ry) = if qx == 0 || qx == 7 {
            (2 * bx - qx, qy)
        } else {
            (qx, 2 * by - qy)
        };
        in_scope += 1;
        if !on(rx, ry) {
            off_board += 1;
            if shown < 10 {
                println!(
                    "{} -> reflection is OFF BOARD ({rx},{ry})",
                    fen(wk, wq, bk, true)
                );
                shown += 1;
            }
            continue;
        }
        let refl = mk(rx, ry);
        if !is_knight_dist(refl, bk) {
            not_kd += 1;
            if shown < 10 {
                println!(
                    "{} -> reflection {} is NOT knight-distance (unexpected!)",
                    fen(wk, wq, bk, true),
                    name(refl)
                );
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

pub fn command_edge_inward_already_l_check(args: &[String], mode: &str) {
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
            continue;
        };
        if !is_knight_dist(wq, bk) {
            continue;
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
            continue;
        }
        positions_checked += 1;
        if crossing_kd.len() > 1 {
            multiple_crossing += 1;
            let sizes: std::collections::BTreeSet<i32> =
                crossing_kd.iter().map(|&(c, _)| c).collect();
            if sizes.len() > 1 {
                multi_different_sizes += 1;
                if shown_diff < 5 {
                    let mut sorted = crossing_kd.clone();
                    sorted.sort();
                    println!(
                        "{} | current cage={cur_cage} | crossing candidates (cage,sq): {:?}  <- DIFFER",
                        fen(wk, wq, bk, true),
                        sorted
                            .iter()
                            .map(|&(c, sq)| (c, name(sq)))
                            .collect::<Vec<_>>()
                    );
                    shown_diff += 1;
                }
            } else {
                multi_tied_sizes += 1;
                if shown_tied < 5 {
                    println!(
                        "{} | current cage={cur_cage} | crossing candidates (cage,sq): {:?}  <- TIE",
                        fen(wk, wq, bk, true),
                        crossing_kd
                            .iter()
                            .map(|&(c, sq)| (c, name(sq)))
                            .collect::<Vec<_>>()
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

pub fn command_edge_inward_vs_smallest_cage_check(args: &[String], mode: &str) {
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
            continue;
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
            continue;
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

pub fn command_initial_cage_tie_by_ranks_check(args: &[String], mode: &str) {
    let mut positions_with_tie = 0usize;
    let mut resolved_by_ranks = 0usize;
    let mut not_resolved = 0usize;
    let mut shown = 0usize;
    for i in 0..NPOS {
        let (wk, wq, bk) = unidx(i);
        if !legal_wtm(wk, wq, bk) || cage_size_q(wk, wq, bk).is_some() {
            continue;
        }
        let mut wm = Vec::new();
        white_moves(wk, wq, bk, &mut wm);
        let mut cands: Vec<(i32, u8)> = Vec::new();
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
        let tied: Vec<u8> = cands
            .iter()
            .filter(|&&(c, _)| c == best_cage)
            .map(|&(_, sq)| sq)
            .collect();
        if tied.len() < 2 {
            continue;
        }
        positions_with_tie += 1;
        let ranks: Vec<(i32, u8)> = tied
            .iter()
            .map(|&sq| (cage_dims_q(wk, sq, bk).unwrap().1, sq))
            .collect();
        let best_ranks = ranks.iter().map(|&(r, _)| r).min().unwrap();
        let by_ranks: Vec<u8> = ranks
            .iter()
            .filter(|&&(r, _)| r == best_ranks)
            .map(|&(_, sq)| sq)
            .collect();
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

pub fn command_queen_move_tie_census(args: &[String], mode: &str) {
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

        let kd_group: Vec<(bool, i32, u8)> = progress_cands
            .iter()
            .copied()
            .filter(|&(kd, _, _)| kd)
            .collect();
        let group = if !kd_group.is_empty() {
            &kd_group
        } else {
            &progress_cands
        };
        if group.is_empty() {
            neither += 1;
            continue;
        }
        let full_key: Vec<(i32, bool, u8)> = group
            .iter()
            .map(|&(_, cage, sq)| (cage, !same_side(wq, sq, bk), sq))
            .collect();
        let best = full_key.iter().map(|&(c, s, _)| (c, s)).min().unwrap();
        let tied: Vec<u8> = full_key
            .iter()
            .filter(|&&(c, s, _)| (c, s) == best)
            .map(|&(_, _, sq)| sq)
            .collect();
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

pub fn command_kd_tie_scan(args: &[String], mode: &str) {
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
            continue;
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
                kd_same_side
                    .iter()
                    .map(|&(c, sq)| (c, name(sq)))
                    .collect::<Vec<_>>()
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

pub fn command_central_lengths(args: &[String], mode: &str) {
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

pub fn command_find_by_length(args: &[String], mode: &str) {
    let n: i32 = args
        .get(2)
        .expect("need a white-move count")
        .parse()
        .unwrap();
    let want_plies = 2 * n - 1;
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

pub fn command_l_from_plain_cage_check(args: &[String], mode: &str) {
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
            continue;
        };
        if is_knight_dist(wq, bk) {
            continue;
        }
        if mate_in_one_q(wk, wq, bk).is_some() {
            continue;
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
    let (mut shipped_total, mut shipped_ok, mut shipped_ok_ship) = (0usize, 0usize, 0usize);
    let mut fb_shown = 0usize;
    for i in 0..NPOS {
        let (wk, wq, bk) = unidx(i);
        if !legal_wtm(wk, wq, bk) {
            continue;
        }
        if cage_size_q(wk, wq, bk).is_some() {
            continue;
        }
        if mate_in_one_q(wk, wq, bk).is_some() {
            continue;
        }
        let mut wm = Vec::new();
        white_moves(wk, wq, bk, &mut wm);
        let cands = queen_cage_candidates(wk, bk, &wm, None);
        if cands.is_empty() || cands.iter().any(|&(k, _, _)| k) {
            continue;
        }
        fb_pos += 1;

        let shipped_pick = best_cage_move(wk, wq, bk, &cands).map(|(_, nq)| nq);
        for &(_, _, nq) in &cands {
            pairs += 1;
            let mut bm = Vec::new();
            black_moves(wk, nq, bk, &mut bm);
            let (mut all_any, mut all_ss, mut all_ship) = (true, true, true);
            for &(nbk, _) in &bm {
                if mate_in_one_q(wk, nq, nbk).is_some() {
                    continue;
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
                if !kd2.iter().any(|&s| same_side(nq, s, nbk) || on_edge(nq)) {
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
        println!("the ONE plain cage move the shipped policy actually plays: {shipped_total}");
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

pub fn command_stalemate_check(args: &[String], mode: &str) {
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
    println!(
        "  ...of those, the black king already had no reply\n     before White moved (White must GIVE it a square): {already_stuck}"
    );
    println!("positions where no rule produces a move:           {no_move}");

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

pub fn command_final_cage_pref_check(args: &[String], mode: &str) {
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
            continue;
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

pub fn command_queen_capture_check(args: &[String], mode: &str) {
    let mut scanned = 0usize;
    let mut capturable = 0usize;
    let mut kd = 0usize;
    let mut guarded = 0usize;
    let mut not_adjacent = 0usize;
    let mut shown = 0usize;

    for i in 0..NPOS {
        let (wk, wq, bk) = unidx(i);
        if !legal_wtm(wk, wq, bk) {
            continue;
        }
        scanned += 1;
        if let Some((nk, nq)) = daniel_kqk(wk, wq, bk) {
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
        let Some((nk, nq)) = daniel_kqk(wk, wq, bk) else {
            continue;
        };
        if with != Some((nk, nq)) {
            differs += 1;
        }
        if adjacent(nq, bk) && !adjacent(nq, nk) {
            would += 1;
            if shown2 < 6 {
                println!(
                    "  WOULD BE TAKEABLE: {} plays Q{}",
                    fen(wk, wq, bk, true),
                    name(nq)
                );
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

pub fn command_audit(args: &[String], mode: &str) {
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

pub fn command_audit_rev_band(args: &[String], mode: &str) {
    audit_method("daniel_kqk_rev_band", daniel_kqk_rev_band);
}

pub fn command_audit_rev_cage(args: &[String], mode: &str) {
    audit_method("daniel_kqk_rev_cage", daniel_kqk_rev_cage);
}

pub fn command_audit_rev_march(args: &[String], mode: &str) {
    audit_method("daniel_kqk_rev_march", daniel_kqk_rev_march);
}

pub fn command_audit_all_ties(args: &[String], mode: &str) {
    audit_method_multi("daniel_kqk_allowed_all_ties", daniel_kqk_allowed_all_ties);
}

pub fn command_audit_no_cage_any_size(args: &[String], mode: &str) {
    audit_method_multi(
        "daniel_kqk_allowed_no_cage_any_size",
        daniel_kqk_allowed_no_cage_any_size,
    );
}

pub fn command_audit_kd_only(args: &[String], mode: &str) {
    audit_method("daniel_kqk_kd_only", daniel_kqk_kd_only);
}

pub fn command_audit_no_kd_pref(args: &[String], mode: &str) {
    audit_method("daniel_kqk_no_kd_pref", daniel_kqk_no_kd_pref);
}

pub fn command_audit_centre_tb(args: &[String], mode: &str) {
    audit_method("daniel_kqk_centre_tb", daniel_kqk_centre_tb);
}

pub fn command_audit_simplest(args: &[String], mode: &str) {
    audit_method("daniel_kqk_simplest", daniel_kqk_simplest);
}

pub fn command_audit_mate1_tie(args: &[String], mode: &str) {
    audit_method_multi("daniel_kqk_allowed", daniel_kqk_allowed);
}

pub fn command_find_unresolved_v2(args: &[String], mode: &str) {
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
        let mvname = if nk != wk {
            format!("K{}", name(nk))
        } else {
            format!("Q{}", name(nq))
        };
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

pub fn command_audit_v2(args: &[String], mode: &str) {
    N_IN_CAGE_EXCLUDED.store(0, std::sync::atomic::Ordering::Relaxed);
    audit_method_multi("daniel_kqk_allowed_v2", daniel_kqk_allowed_v2);
    println!(
        "  king-never-enters-cage actually excluded a candidate: {} times",
        N_IN_CAGE_EXCLUDED.load(std::sync::atomic::Ordering::Relaxed)
    );
}

pub fn command_audit_l_establish(args: &[String], mode: &str) {
    if std::env::var("KQK_L_MULTI").as_deref() == Ok("0") {
        L_ESTABLISH_MULTI.store(false, std::sync::atomic::Ordering::Relaxed);
        println!("(L_ESTABLISH_MULTI off: must reproduce the shipped audit)");
    }
    audit_method_multi(
        "daniel_kqk_allowed_l_establish",
        daniel_kqk_allowed_l_establish,
    );
}

pub fn command_worst_l_establish(args: &[String], mode: &str) {
    trace_worst_over_choices(daniel_kqk_allowed_l_establish);
}

pub fn command_rule(args: &[String], mode: &str) {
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
        let label = if allowed.is_empty() {
            "(no rule)"
        } else {
            rule_last()
        };
        let names: Vec<String> = allowed
            .iter()
            .map(|&(nk, nq)| {
                if nk != wk {
                    format!("K{}", name(nk))
                } else {
                    format!("Q{}", name(nq))
                }
            })
            .collect();
        println!("{label:<26} {:<22} {line}", names.join(" "));
    }
}

pub fn command_rules(args: &[String], mode: &str) {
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
        let label = if allowed.is_empty() {
            "(no rule)"
        } else {
            rule_last()
        };
        *hist.entry(label).or_insert(0) += 1;
        example
            .entry(label)
            .or_insert_with(|| fen(wk, wq, bk, true));
    }
    println!("positions: {n}");
    for (label, count) in &hist {
        println!("  {label:<26} {count:>7}   e.g. {}", example[label]);
    }
    let total: usize = hist.values().sum();
    println!("  {:<26} {total:>7}", "TOTAL");
}

pub fn command_values(args: &[String], mode: &str) {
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

pub fn command_allmoves(args: &[String], mode: &str) {
    let mut n = 0usize;
    for i in 0..NPOS {
        let (wk, wq, bk) = unidx(i);
        if !legal_wtm(wk, wq, bk) {
            continue;
        }
        n += 1;
        let mut mv: Vec<String> = daniel_kqk_allowed_l_establish(wk, wq, bk)
            .iter()
            .map(|&(nk, nq)| {
                if nk != wk {
                    format!("K{}", name(nk))
                } else {
                    format!("Q{}", name(nq))
                }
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

pub fn command_allowed_l_establish(args: &[String], mode: &str) {
    let f = args.get(2).expect("need a FEN argument");
    let (wk, wq, bk) = parse_fen(f).expect("bad FEN");
    let names: Vec<String> = daniel_kqk_allowed_l_establish(wk, wq, bk)
        .iter()
        .map(|&(nk, nq)| {
            if nk != wk {
                format!("K{}", name(nk))
            } else {
                format!("Q{}", name(nq))
            }
        })
        .collect();
    println!("{}", names.join(" "));
}

pub fn command_worst_kd_establish(args: &[String], mode: &str) {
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

pub fn command_audit_kd_establish(args: &[String], mode: &str) {
    audit_method_multi(
        "daniel_kqk_allowed_kd_establish",
        daniel_kqk_allowed_kd_establish,
    );
}

pub fn command_trace_fails(args: &[String], mode: &str) {
    trace_unresolved(daniel_kqk, 5, 40);
}

pub fn command_trace_fails_uci(args: &[String], mode: &str) {
    trace_unresolved_uci(daniel_kqk, 3, 60);
}

pub fn command_explain(args: &[String], mode: &str) {
    let f = args.get(2).expect("need a FEN argument");
    let (wk, wq, bk) = parse_fen(f).expect("bad FEN");
    explain(wk, wq, bk);
}

pub fn command_game(args: &[String], mode: &str) {
    game_mode();
}

pub fn command_game_worst(args: &[String], mode: &str) {
    game_mode_worst();
}

pub fn command_band(args: &[String], mode: &str) {
    let f = args.get(2).expect("need a FEN argument");
    let (wk, wq, bk) = parse_fen(f).expect("bad FEN");
    match king_target_band(wk, wq, bk) {
        Some(band) => {
            let names: Vec<String> = band.iter().map(|&s| name(s)).collect();
            println!(
                "confined at {}: target band = {}",
                fen(wk, wq, bk, true),
                names.join(", ")
            );
        }
        None => println!(
            "{}: confinement pattern does not apply here",
            fen(wk, wq, bk, true)
        ),
    }
}

pub fn command_mates(args: &[String], mode: &str) {
    let f = args.get(2).expect("need a FEN argument");
    let (wk, wq, bk) = parse_fen(f).expect("bad FEN");
    let squares = mate_in_one_all(wk, wq, bk);
    let names: Vec<String> = squares.iter().map(|&s| name(s)).collect();
    println!("{}  mates: {}", fen(wk, wq, bk, true), names.join(", "));
}

pub fn command_deadly_embrace_tally(args: &[String], mode: &str) {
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

pub fn command_mate1_survey(args: &[String], mode: &str) {
    let n = args.get(2).and_then(|s| s.parse().ok()).unwrap_or(15);
    mate1_survey(n);
}

pub fn command_bestmoves(args: &[String], mode: &str) {
    let f = args.get(2).expect("need a FEN argument");
    let (wk, wq, bk) = parse_fen(f).expect("bad FEN");
    best_moves(wk, wq, bk);
}

pub fn command_build(args: &[String], mode: &str) {
    println!("{}", build_id());
}

pub fn command_unknown(args: &[String], mode: &str) {
    eprintln!("unknown mode: {mode}");
    std::process::exit(2);
}
