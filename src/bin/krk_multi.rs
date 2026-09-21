//! Multi-valued measurement of the KRK half-board method.
//!
//! Daniel, 2026-09-15: "Remove the tiebreak that we prefer ranks over files.
//! The choice is free. And now we need to measure, like in the king, queen
//! against king." Where rule 2 (tighten) finds a rank fence and a file fence of
//! the same smallest size, both are the method; every allowed choice must mate
//! against every defence, and the longest line is the result.
//!
//! This binary does NOT edit `krk_daniel.rs`. It compiles that file unchanged
//! as a module, so the shipped method, its action-map digest, its source id and
//! every golden file that authenticates it stay exactly as they are. The only
//! change of behaviour is in the allowed-move set below.
//!
//!   krk_multi audit <map>    THE METHOD: rule 2's cross-axis switch optional,
//!                            rule 3's four line ends free
//!   krk_multi audit-shipped  the same fixpoint with one move per position;
//!                            must reproduce the shipped audit exactly
//!   krk_multi worst <map>    FENs on stdin -> "fen | uci" longest lines
//!   krk_multi axis-same <map>   rule 2 may only shrink WITHIN the axis it
//!                               already holds; never switches rank<->file
//!   krk_multi axis-free <map>   both are allowed - shrink within the axis, or
//!                               switch to the smaller cage on the other axis
//!
//! <map> is the fallback action map for "tighten disabled", produced by
//!   krk_daniel --daniel --depth=7 --cut=7 --no-tighten allmoves

#![allow(dead_code, unused)]

#[path = "krk_daniel.rs"]
#[allow(dead_code, unused, unused_imports)]
mod krk;

use krk::*;
use std::sync::atomic::Ordering::Relaxed;

const UNKNOWN: i32 = -1;
const FAIL: i32 = -2;
const DEPTH: i32 = 7; // --depth=7, as krk_pgn.py runs the half-board method
const CUT: i32 = 7; // --cut=7

/// Rule 2's candidates with the tie-break removed: every rook move reaching the
/// smallest cage, a rank fence or a file fence alike. Same filters as
/// `smallest_cage` (rook safe, no stalemate, our king outside the fence).
fn smallest_cage_all(wk: u8, wr: u8, bk: u8) -> Vec<(u8, u8)> {
    let mut wm = Vec::new();
    white_moves(wk, wr, bk, &mut wm);
    let mut best = i32::MAX;
    let mut out: Vec<(u8, u8)> = Vec::new();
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
            if size < best {
                best = size;
                out.clear();
            }
            if size == best && !out.contains(&(nk, nr)) {
                out.push((nk, nr));
            }
        }
    }
    out
}

/// The axis and depth of the cage the method is currently holding: the same
/// (depth, is_file, orientation) key `composed` itself minimises over.
fn current_cage(wk: u8, wr: u8, bk: u8) -> Option<(i32, bool)> {
    let mut best: Option<(i32, usize, usize)> = None;
    for o in 0..4 {
        let (k, r, b) = (xform(o, wk), xform(o, wr), xform(o, bk));
        if fence_state(k, r, b) && fy(k) < fy(r) {
            let sc = (depth(r), (o >= 2) as usize, o);
            if best.map_or(true, |x| sc < x) {
                best = Some(sc);
            }
        }
    }
    best.map(|(d, f, _)| (d, f == 1))
}

/// Smallest strictly-shrinking cage move ON A GIVEN AXIS only.
fn shrink_same_axis(wk: u8, wr: u8, bk: u8, want_file: bool, cur: i32) -> Option<(u8, u8)> {
    let mut wm = Vec::new();
    white_moves(wk, wr, bk, &mut wm);
    let mut best: Option<((i32, usize), (u8, u8))> = None;
    for &(nk, nr) in &wm {
        if nk != wk || !rook_safe(nr, bk, nk) || stalemates(nk, nr, bk) {
            continue;
        }
        for o in 0..4 {
            let (k, r, b) = (xform(o, nk), xform(o, nr), xform(o, bk));
            if !fence_state(k, r, b) || fy(k) >= fy(r) || ((o >= 2) != want_file) {
                continue;
            }
            let size = depth(r);
            if size >= cur {
                continue;
            }
            let key = (size, o);
            if best.map_or(true, |(b, _)| key < b) {
                best = Some((key, (nk, nr)));
            }
        }
    }
    best.map(|(_, m)| m)
}

fn allowed(wk: u8, wr: u8, bk: u8, c: Cfg, multi: bool) -> Vec<(u8, u8)> {
    LAST_HRULE.store(usize::MAX, Relaxed);
    let Some(m) = composed(wk, wr, bk, c, DEPTH, CUT) else {
        return Vec::new();
    };
    if multi && LAST_HRULE.load(Relaxed) == 27 {
        let all = smallest_cage_all(wk, wr, bk);
        assert!(
            all.contains(&m),
            "tighten move {:?} not among the smallest cages at {}",
            m,
            fen(wk, wr, bk, true)
        );
        return all;
    }
    vec![m]
}

/// Value of one White action given the current table: Some(n) white moves to
/// mate, Some(FAIL), or None while a reply is still unknown.
fn action_value(val: &[i32], wk: u8, wr: u8, bk: u8, a: (u8, u8)) -> Option<i32> {
    let (nk, nr) = a;
    let mut legal = Vec::new();
    white_moves(wk, wr, bk, &mut legal);
    if !legal.contains(&a) {
        return Some(FAIL);
    }
    let mut bm = Vec::new();
    black_moves(nk, nr, bk, &mut bm);
    if bm.is_empty() {
        return Some(if rook_hits(nr, bk, nk) { 1 } else { FAIL });
    }
    if bm.iter().any(|&(_, cap)| cap) {
        return Some(FAIL);
    }
    let mut worst = 0;
    for &(d, _) in &bm {
        let v = val[idx(nk, nr, d)];
        if v == FAIL {
            return Some(FAIL);
        }
        if v == UNKNOWN {
            return None;
        }
        worst = worst.max(v);
    }
    Some(worst + 1)
}

fn sq_of(t: &str) -> u8 {
    let b = t.as_bytes();
    ((b[1] - b'1') * 8 + (b[0] - b'a')) as u8
}

/// The "tighten disabled" action map, from
/// `krk_daniel --daniel --depth=7 --cut=7 --no-tighten allmoves`: what the
/// method plays at a position when rule 2 does not act.
fn load_fallback(path: &str) -> Vec<Option<(u8, u8)>> {
    let text = std::fs::read_to_string(path).expect("cannot read the fallback map");
    let mut out = vec![None; 64 * 64 * 64];
    for line in text.lines() {
        let mut it = line.split_whitespace();
        let (Some(i), Some(mv)) = (it.next(), it.next()) else { continue };
        let i: usize = i.parse().expect("bad index");
        if mv == "NONE" || mv == "ILLEGAL" {
            continue;
        }
        let (from, to) = (sq_of(&mv[0..2]), sq_of(&mv[2..4]));
        let (wk, wr, _) = unidx(i);
        out[i] = Some(if from == wk { (to, wr) } else { (wk, to) });
    }
    out
}

/// Daniel, 2026-09-17: today rule 2 switches from a rank cage to a file cage
/// (or back) whenever the other axis offers fewer lines. `free` keeps both the
/// same-axis shrink and that switch as allowed moves; otherwise the method may
/// only shrink within the axis it already holds, and where it cannot, it plays
/// what it would play with rule 2 not acting at all.
fn allowed_axis(
    wk: u8,
    wr: u8,
    bk: u8,
    c: Cfg,
    fb: &[Option<(u8, u8)>],
    mode: &str,
) -> Vec<(u8, u8)> {
    LAST_HRULE.store(usize::MAX, Relaxed);
    let Some(m) = composed(wk, wr, bk, c, DEPTH, CUT) else {
        return Vec::new();
    };
    if LAST_HRULE.load(Relaxed) != 27 {
        return vec![m];
    }
    let Some((cur, is_file)) = current_cage(wk, wr, bk) else {
        return vec![m];
    };
    // Daniel, 2026-09-17: the cross-axis cage is on offer ONLY when it is
    // strictly smaller than what the axis already held can give. Equal size
    // means the same-axis cage must be taken; the 2026-09-15 "rank/file tie is
    // free" ruling is withdrawn.
    let same = shrink_same_axis(wk, wr, bk, is_file, cur);
    let cross = shrink_same_axis(wk, wr, bk, !is_file, cur);
    let size = |mv: Option<(u8, u8)>, want_file: bool| -> i32 {
        let Some((nk, nr)) = mv else { return i32::MAX };
        let mut best = i32::MAX;
        for o in 0..4 {
            let (k, r, b) = (xform(o, nk), xform(o, nr), xform(o, bk));
            if fence_state(k, r, b) && fy(k) < fy(r) && ((o >= 2) == want_file) {
                best = best.min(depth(r));
            }
        }
        best
    };
    let cross_is_smaller = size(cross, !is_file) < size(same, is_file);
    match mode {
        // never switch: only the axis already held; if it offers nothing, rule
        // 2 does not act and the method plays on
        "same" => match same {
            Some(sm) => vec![sm],
            None => fb[idx(wk, wr, bk)].map_or(Vec::new(), |x| vec![x]),
        },
        // always take the strictly smaller cross-axis cage when there is one
        "fast" => match (same, cross) {
            (Some(sm), Some(cr)) => vec![if cross_is_smaller { cr } else { sm }],
            (Some(sm), None) => vec![sm],
            (None, Some(cr)) => vec![cr],
            (None, None) => fb[idx(wk, wr, bk)].map_or(Vec::new(), |x| vec![x]),
        },
        // the switch is optional: take the strictly smaller cross-axis cage or
        // stay; with nothing on the current axis, take it or decline it
        _ => match (same, cross) {
            (Some(sm), Some(cr)) if cross_is_smaller && cr != sm => vec![sm, cr],
            (Some(sm), _) => vec![sm],
            (None, Some(cr)) => {
                let mut v = vec![cr];
                if let Some(x) = fb[idx(wk, wr, bk)] {
                    if x != cr {
                        v.push(x);
                    }
                }
                v
            }
            (None, None) => fb[idx(wk, wr, bk)].map_or(Vec::new(), |x| vec![x]),
        },
    }
}

/// The method as ruled: rule 2's cross-axis switch optional, rule 3's entry
/// line free. Every allowed choice must mate.
fn solve_all_free(path: &str) -> (Vec<i32>, Vec<Vec<(u8, u8)>>, Vec<bool>, usize) {
    let c = daniel_cfg();
    let fb = load_fallback(path);
    let n = 64 * 64 * 64;
    let mut acts: Vec<Vec<(u8, u8)>> = vec![Vec::new(); n];
    let mut live = vec![false; n];
    for i in 0..n {
        let (wk, wr, bk) = unidx(i);
        if !legal_wtm(wk, wr, bk) {
            continue;
        }
        live[i] = true;
        LAST_HRULE.store(usize::MAX, Relaxed);
        let Some(m) = composed(wk, wr, bk, c, DEPTH, CUT) else { continue };
        let rule = LAST_HRULE.load(Relaxed);
        acts[i] = if rule == 27 {
            allowed_axis(wk, wr, bk, c, &fb, "opt")
        } else if rule == 32 || rule == 37 || rule == 42 {
            let v = entry_line_ends(wk, wr, bk);
            if v.is_empty() { vec![m] } else { v }
        } else {
            vec![m]
        };
    }
    solve_acts(acts, live)
}

/// Daniel's entry rule, 2026-09-17: with no cage, the rook goes to one of the
/// four ends of the lines it stands on - its own file's rank-1 and rank-8
/// squares, and its own rank's a-file and h-file squares - provided the square
/// is reachable, cannot be captured there, and does not stalemate. At most four
/// targets, and the choice among them is free.
/// Our king must not step into the cage (the shipped rule), tested on a
/// candidate square without disturbing the current one.
fn in_cage_probe(sq: u8, wk: u8, wr: u8, bk: u8) -> bool {
    let _ = wk;
    current_cage(sq, wr, bk).is_none() && current_cage(wk, wr, bk).is_some()
}

fn entry_line_ends(wk: u8, wr: u8, bk: u8) -> Vec<(u8, u8)> {
    let mut wm = Vec::new();
    white_moves(wk, wr, bk, &mut wm);
    // Daniel, 2026-09-17, rule 3 in two parts:
    //   - with the rook NOT yet on an empty edge line, it goes onto one - rank
    //     1, rank 8, the a-file or the h-file - the line being empty of both
    //     kings. Any square on such a line, free choice.
    //   - with the rook ALREADY on an empty edge line and no cage available, it
    //     goes to a corner. Free choice among the safe corners.
    let empty_rank = |r: i32| fy(wk) != r && fy(bk) != r;
    let empty_file = |f: i32| fx(wk) != f && fx(bk) != f;
    let on_empty_line = |s: u8| {
        (fy(s) == 0 && empty_rank(0))
            || (fy(s) == 7 && empty_rank(7))
            || (fx(s) == 0 && empty_file(0))
            || (fx(s) == 7 && empty_file(7))
    };
    let usable = |nk: u8, nr: u8| {
        nk == wk && nr != wr && rook_safe(nr, bk, nk) && !stalemates(nk, nr, bk)
    };
    let mut out = Vec::new();
    if is_corner(wr) || on_empty_line(wr) {
        // On a corner, or already on an empty edge line, with no cage
        // available: go to a corner. From a corner that means another corner,
        // and one is always reachable and safe (measured: 332 positions in
        // scope, 0 without one).
        for &(nk, nr) in &wm {
            if usable(nk, nr) && is_corner(nr) && !out.contains(&(wk, nr)) {
                out.push((wk, nr));
            }
        }
    } else {
        for &(nk, nr) in &wm {
            if usable(nk, nr) && on_empty_line(nr) && !out.contains(&(wk, nr)) {
                out.push((wk, nr));
            }
        }
    }
    out
}

/// The Entry rule's candidate squares (rule 3): every rook move to an edge that
/// is safe and does not stalemate, in the same branch shape `entry4` uses. The
/// branch actually taken is identified by which set contains the move the
/// method played, since Cfg's corner_first flag is private to that module.
fn entry_candidates(wk: u8, wr: u8, bk: u8, played: (u8, u8)) -> Vec<(u8, u8)> {
    if played.0 != wk {
        return vec![played]; // the king-move fallback, not an edge choice
    }
    let man = |s: u8| (fx(s) - fx(bk)).abs() + (fy(s) - fy(bk)).abs();
    let here = man(wr);
    let mut wm = Vec::new();
    white_moves(wk, wr, bk, &mut wm);
    let reach: Vec<u8> = wm
        .iter()
        .filter(|&&(nk, nr)| nk == wk && rook_safe(nr, bk, nk) && !stalemates(nk, nr, bk))
        .map(|&(_, nr)| nr)
        .collect();
    let set = |f: &dyn Fn(u8) -> bool| -> Vec<u8> {
        reach.iter().copied().filter(|&s| f(s)).collect()
    };
    let cands: Vec<u8> = if is_corner(wr) {
        set(&|s| is_corner(s) && man(s) > here)
    } else if is_edge(wr) {
        let a = set(&|s| is_corner(s));
        let b = set(&|s| is_edge(s) && man(s) > here);
        let (ina, inb) = (a.contains(&played.1), b.contains(&played.1));
        match (ina, inb) {
            (true, true) => {
                let mut v = a.clone();
                for x in b {
                    if !v.contains(&x) {
                        v.push(x);
                    }
                }
                v
            }
            (true, false) => a,
            (false, true) => b,
            (false, false) => vec![played.1],
        }
    } else {
        set(&|s| is_edge(s))
    };
    if !cands.contains(&played.1) {
        return vec![played];
    }
    cands.into_iter().map(|s| (wk, s)).collect()
}

fn solve_acts(acts: Vec<Vec<(u8, u8)>>, live: Vec<bool>) -> (Vec<i32>, Vec<Vec<(u8, u8)>>, Vec<bool>, usize) {
    let n = acts.len();
    let mut val = vec![UNKNOWN; n];
    let cps = acts.iter().filter(|a| a.len() > 1).count();
    for i in 0..n {
        if live[i] && acts[i].is_empty() {
            val[i] = FAIL;
        }
    }
    loop {
        let mut changed = false;
        for i in 0..n {
            if !live[i] || val[i] != UNKNOWN {
                continue;
            }
            let (wk, wr, bk) = unidx(i);
            let (mut best, mut pending, mut failed) = (0, false, false);
            for &a in &acts[i] {
                match action_value(&val, wk, wr, bk, a) {
                    Some(FAIL) => {
                        failed = true;
                        break;
                    }
                    Some(v) => best = best.max(v),
                    None => pending = true,
                }
            }
            if failed {
                val[i] = FAIL;
                changed = true;
            } else if !pending {
                val[i] = best;
                changed = true;
            }
        }
        if !changed {
            break;
        }
    }
    for i in 0..n {
        if live[i] && val[i] == UNKNOWN {
            val[i] = FAIL;
        }
    }
    (val, acts, live, cps)
}

fn solve_axis(path: &str, mode: &str) -> (Vec<i32>, Vec<Vec<(u8, u8)>>, Vec<bool>, usize) {
    let c = daniel_cfg();
    let fb = load_fallback(path);
    let n = 64 * 64 * 64;
    let mut acts: Vec<Vec<(u8, u8)>> = vec![Vec::new(); n];
    let mut live = vec![false; n];
    for i in 0..n {
        let (wk, wr, bk) = unidx(i);
        if !legal_wtm(wk, wr, bk) {
            continue;
        }
        live[i] = true;
        acts[i] = allowed_axis(wk, wr, bk, c, &fb, mode);
    }
    solve_acts(acts, live)
}

fn solve(multi: bool) -> (Vec<i32>, Vec<Vec<(u8, u8)>>, Vec<bool>, usize) {
    let c = daniel_cfg();
    let n = 64 * 64 * 64;
    let mut acts: Vec<Vec<(u8, u8)>> = vec![Vec::new(); n];
    let mut live = vec![false; n];
    let mut val = vec![UNKNOWN; n];
    let mut choice_points = 0usize;
    for i in 0..n {
        let (wk, wr, bk) = unidx(i);
        if !legal_wtm(wk, wr, bk) {
            continue;
        }
        live[i] = true;
        acts[i] = allowed(wk, wr, bk, c, multi);
        if acts[i].len() > 1 {
            choice_points += 1;
        }
        if acts[i].is_empty() {
            val[i] = FAIL;
        }
    }
    loop {
        let mut changed = false;
        for i in 0..n {
            if !live[i] || val[i] != UNKNOWN {
                continue;
            }
            let (wk, wr, bk) = unidx(i);
            let mut best = 0;
            let mut pending = false;
            let mut failed = false;
            for &a in &acts[i] {
                match action_value(&val, wk, wr, bk, a) {
                    Some(FAIL) => {
                        failed = true;
                        break;
                    }
                    Some(v) => best = best.max(v),
                    None => pending = true,
                }
            }
            if failed {
                val[i] = FAIL;
                changed = true;
            } else if !pending {
                val[i] = best;
                changed = true;
            }
        }
        if !changed {
            break;
        }
    }
    for i in 0..n {
        if live[i] && val[i] == UNKNOWN {
            val[i] = FAIL; // a cycle under some allowed choice
        }
    }
    (val, acts, live, choice_points)
}

fn report_from(name: &str, solved: (Vec<i32>, Vec<Vec<(u8, u8)>>, Vec<bool>, usize)) {
    let (val, _, live, cps) = solved;
    let (mut total, mut mated, mut sum, mut worst, mut worst_i) = (0usize, 0usize, 0i64, 0, 0usize);
    for i in 0..val.len() {
        if !live[i] {
            continue;
        }
        total += 1;
        if val[i] > 0 {
            mated += 1;
            sum += val[i] as i64;
            if val[i] > worst {
                worst = val[i];
                worst_i = i;
            }
        }
    }
    let (wk, wr, bk) = unidx(worst_i);
    println!("== {name} ==");
    println!(
        "  {mated}/{total} mated ({:.4}%), mean {:.3} white moves, worst {worst} ({})",
        100.0 * mated as f64 / total as f64,
        sum as f64 / mated.max(1) as f64,
        fen(wk, wr, bk, true)
    );
    println!("  unresolved (some allowed choice fails or cycles): {}", total - mated);
    println!("  positions offering more than one move: {cps}");
    if mated < total {
        let mut shown = 0;
        for i in 0..val.len() {
            if live[i] && val[i] <= 0 && shown < 6 {
                let (wk, wr, bk) = unidx(i);
                println!("    unresolved: {}", fen(wk, wr, bk, true));
                shown += 1;
            }
        }
    }
}

fn report(name: &str, multi: bool) {
    report_from(name, solve(multi));
}

fn worst_lines_from(solved: (Vec<i32>, Vec<Vec<(u8, u8)>>, Vec<bool>, usize)) {
    let (val, acts, _, _) = solved;
    let mut input = String::new();
    std::io::Read::read_to_string(&mut std::io::stdin(), &mut input).unwrap();
    for line in input.lines() {
        let line = line.trim();
        if line.is_empty() {
            continue;
        }
        let Some((mut wk, mut wr, mut bk)) = parse_fen(line) else {
            eprintln!("bad FEN: {line}");
            continue;
        };
        let mut uci: Vec<String> = Vec::new();
        for _ in 0..200 {
            let i = idx(wk, wr, bk);
            let Some(&(nk, nr)) = acts[i]
                .iter()
                .max_by_key(|&&a| action_value(&val, wk, wr, bk, a).unwrap_or(i32::MIN))
            else {
                break;
            };
            let (from, to) = if nk != wk { (wk, nk) } else { (wr, nr) };
            uci.push(format!("{}{}", name(from), name(to)));
            let mut bm = Vec::new();
            black_moves(nk, nr, bk, &mut bm);
            if bm.is_empty() {
                break;
            }
            let &(reply, _) = bm.iter().max_by_key(|&&(d, _)| val[idx(nk, nr, d)]).unwrap();
            uci.push(format!("{}{}", name(bk), name(reply)));
            wk = nk;
            wr = nr;
            bk = reply;
        }
        println!("{} | {}", line, uci.join(" "));
    }
}

fn worst_lines() {
    worst_lines_from(solve(true));
}

/// How many White moves until a cage exists, playing the shipped method, with
/// the black king delaying as long as it can. 0 where a cage is already there.
fn cage_time() -> (Vec<i32>, Vec<bool>) {
    let c = daniel_cfg();
    let n = 64 * 64 * 64;
    let mut val = vec![UNKNOWN; n];
    let mut live = vec![false; n];
    let mut mv: Vec<Option<(u8, u8)>> = vec![None; n];
    for i in 0..n {
        let (wk, wr, bk) = unidx(i);
        if !legal_wtm(wk, wr, bk) {
            continue;
        }
        live[i] = true;
        if current_cage(wk, wr, bk).is_some() {
            val[i] = 0;
            continue;
        }
        LAST_HRULE.store(usize::MAX, Relaxed);
        match composed(wk, wr, bk, c, DEPTH, CUT) {
            None => val[i] = FAIL,
            Some((nk, nr)) => {
                mv[i] = Some((nk, nr));
                if current_cage(nk, nr, bk).is_some() {
                    val[i] = 1;
                }
            }
        }
    }
    loop {
        let mut changed = false;
        for i in 0..n {
            if !live[i] || val[i] != UNKNOWN {
                continue;
            }
            let (_, _, bk) = unidx(i);
            let Some((nk, nr)) = mv[i] else { continue };
            let mut bm = Vec::new();
            black_moves(nk, nr, bk, &mut bm);
            if bm.is_empty() {
                val[i] = FAIL; // mate or stalemate before any cage
                changed = true;
                continue;
            }
            let (mut worst, mut pending) = (0, false);
            for &(d, cap) in &bm {
                if cap {
                    worst = FAIL;
                    break;
                }
                let v = val[idx(nk, nr, d)];
                if v == UNKNOWN {
                    pending = true;
                    break;
                }
                worst = worst.max(v);
            }
            if worst == FAIL {
                val[i] = FAIL;
                changed = true;
            } else if !pending {
                val[i] = worst + 1;
                changed = true;
            }
        }
        if !changed {
            break;
        }
    }
    (val, live)
}

/// Time to the first cage under the ruled method: White may pick any allowed
/// move, the black king delays as long as it can, and the worst case counts.
fn cage_time_free(path: &str) -> (Vec<i32>, Vec<Vec<(u8, u8)>>, Vec<bool>) {
    let (_v, acts, live, _c) = solve_all_free(path);
    let n = acts.len();
    let mut val = vec![UNKNOWN; n];
    for i in 0..n {
        if !live[i] {
            continue;
        }
        let (wk, wr, bk) = unidx(i);
        if current_cage(wk, wr, bk).is_some() {
            val[i] = 0;
        } else if acts[i].is_empty() {
            val[i] = FAIL;
        }
    }
    loop {
        let mut changed = false;
        for i in 0..n {
            if !live[i] || val[i] != UNKNOWN {
                continue;
            }
            let (_, _, bk) = unidx(i);
            let (mut worst, mut pending, mut bad) = (0, false, false);
            for &(nk, nr) in &acts[i] {
                if current_cage(nk, nr, bk).is_some() {
                    worst = worst.max(1);
                    continue;
                }
                let mut bm = Vec::new();
                black_moves(nk, nr, bk, &mut bm);
                if bm.is_empty() || bm.iter().any(|&(_, cap)| cap) {
                    bad = true; // mate, stalemate or the rook lost before a cage
                    break;
                }
                let mut w = 0;
                for &(d, _) in &bm {
                    let v = val[idx(nk, nr, d)];
                    if v == UNKNOWN {
                        pending = true;
                        break;
                    }
                    if v == FAIL {
                        bad = true;
                        break;
                    }
                    w = w.max(v);
                }
                if pending || bad {
                    break;
                }
                worst = worst.max(w + 1);
            }
            if bad {
                val[i] = FAIL;
                changed = true;
            } else if !pending {
                val[i] = worst;
                changed = true;
            }
        }
        if !changed {
            break;
        }
    }
    (val, acts, live)
}

fn main() {
    let args: Vec<String> = std::env::args().collect();
    match args.get(1).map(|s| s.as_str()) {
        Some("audit") => report_from(
            "THE METHOD: rule 2's cross-axis switch optional, rule 3's four line ends free",
            solve_all_free(args.get(2).expect("need the --no-tighten map")),
        ),
        Some("audit-shipped") => report("half-board method, one move per position (self-test)", false),
        Some("worst") => {
            let (val, acts, _, _) = solve_all_free(args.get(2).expect("need the --no-tighten map"));
            worst_lines_from((val, acts, vec![], 0));
        }
        Some("axis-fast") => report_from(
            "rule 2: always take the strictly smaller cross-axis cage",
            solve_axis(args.get(2).expect("need the --no-tighten map"), "fast"),
        ),
        Some("axis-worst") => worst_lines_from(solve_axis(
            args.get(2).expect("need the --no-tighten map"),
            "opt",
        )),
        Some("cage-time-free") => {
            let (val, _acts, live) = cage_time_free(args.get(2).expect("need the map"));
            let mut hist = std::collections::BTreeMap::new();
            let (mut worst, mut fails) = (0, 0usize);
            let mut examples: std::collections::BTreeMap<i32, Vec<String>> = Default::default();
            for i in 0..val.len() {
                if !live[i] {
                    continue;
                }
                if val[i] == FAIL || val[i] == UNKNOWN {
                    fails += 1;
                    continue;
                }
                *hist.entry(val[i]).or_insert(0usize) += 1;
                worst = worst.max(val[i]);
                let (wk, wr, bk) = unidx(i);
                let e = examples.entry(val[i]).or_default();
                if e.len() < 6 {
                    e.push(fen(wk, wr, bk, true));
                }
            }
            println!("longest wait for the first cage: {worst} white moves");
            println!("distribution: {hist:?}");
            println!("no cage ever (mate first): {fails}");
            if let Ok(w) = std::env::var("CAGEDUMP") {
                let want: i32 = w.parse().unwrap_or(0);
                for i in 0..val.len() {
                    if live[i] && val[i] == want {
                        let (wk, wr, bk) = unidx(i);
                        println!("DUMP {}", fen(wk, wr, bk, true));
                    }
                }
            }
            for (k, v) in examples.iter().rev() {
                println!("  {k} moves, e.g.: {}", v.join(" | "));
            }
        }
        Some("cage-game") => {
            // Phase 1: delay the first cage as long as the rules allow.
            // Phase 2: from there, the slowest allowed line to mate.
            let path = args.get(2).expect("need the map");
            let (cval, acts, _live) = cage_time_free(path);
            let (mval, _a2, _l2, _c2) = solve_all_free(path);
            let mut input = String::new();
            std::io::Read::read_to_string(&mut std::io::stdin(), &mut input).unwrap();
            for line in input.lines() {
                let line = line.trim();
                if line.is_empty() {
                    continue;
                }
                let Some((mut wk, mut wr, mut bk)) = parse_fen(line) else { continue };
                let mut uci: Vec<String> = Vec::new();
                let mut caged = current_cage(wk, wr, bk).is_some();
                for _ in 0..300 {
                    let i = idx(wk, wr, bk);
                    let pick = if !caged {
                        acts[i].iter().copied().max_by_key(|&(nk, nr)| {
                            if current_cage(nk, nr, bk).is_some() {
                                1
                            } else {
                                let mut bm = Vec::new();
                                black_moves(nk, nr, bk, &mut bm);
                                2 + bm.iter().map(|&(d, _)| cval[idx(nk, nr, d)]).max().unwrap_or(0)
                            }
                        })
                    } else {
                        acts[i]
                            .iter()
                            .copied()
                            .max_by_key(|&a| action_value(&mval, wk, wr, bk, a).unwrap_or(i32::MIN))
                    };
                    let Some((nk, nr)) = pick else { break };
                    let (from, to) = if nk != wk { (wk, nk) } else { (wr, nr) };
                    uci.push(format!("{}{}", name(from), name(to)));
                    if !caged && current_cage(nk, nr, bk).is_some() {
                        caged = true;
                    }
                    let mut bm = Vec::new();
                    black_moves(nk, nr, bk, &mut bm);
                    if bm.is_empty() {
                        break;
                    }
                    let &(reply, _) = if caged {
                        bm.iter().max_by_key(|&&(d, _)| mval[idx(nk, nr, d)]).unwrap()
                    } else {
                        bm.iter().max_by_key(|&&(d, _)| cval[idx(nk, nr, d)]).unwrap()
                    };
                    uci.push(format!("{}{}", name(bk), name(reply)));
                    wk = nk;
                    wr = nr;
                    bk = reply;
                }
                println!("{} | {}", line, uci.join(" "));
            }
        }
        Some("all-worst") => { // same as `worst`, kept as an alias
            let (val, acts, _, _) = solve_all_free(args.get(2).expect("need the --no-tighten map"));
            worst_lines_from((val, acts, vec![], 0));
        }
        Some("entry-ends-probe") => {
            let (wk, wr, bk) = parse_fen(args.get(2).expect("need a FEN")).expect("bad FEN");
            let v = entry_line_ends(wk, wr, bk);
            println!(
                "line ends allowed: {}",
                if v.is_empty() {
                    "(none)".to_string()
                } else {
                    v.iter().map(|&(_, s)| format!("R{}", name(s))).collect::<Vec<_>>().join(" ")
                }
            );
        }
        Some("cage-tree") => {
            // Every line the method can play from a FEN until the first cage:
            // every allowed White move, every legal Black reply. One line per
            // leaf, as uci moves.
            let (_v, acts, _l, _c) = solve_all_free(args.get(2).expect("need the map"));
            let (wk, wr, bk) = parse_fen(args.get(3).expect("need a FEN")).expect("bad FEN");
            fn walk(acts: &[Vec<(u8, u8)>], wk: u8, wr: u8, bk: u8, path: &mut Vec<String>, out: &mut Vec<String>, depth: usize) {
                if depth > 12 {
                    out.push(format!("{} (depth cap)", path.join(" ")));
                    return;
                }
                for &(nk, nr) in &acts[idx(wk, wr, bk)] {
                    let (from, to) = if nk != wk { (wk, nk) } else { (wr, nr) };
                    path.push(format!("{}{}", name(from), name(to)));
                    let mut bm = Vec::new();
                    black_moves(nk, nr, bk, &mut bm);
                    if current_cage(nk, nr, bk).is_some() || bm.is_empty() {
                        out.push(path.join(" "));
                    } else {
                        for &(d, _) in &bm {
                            path.push(format!("{}{}", name(bk), name(d)));
                            walk(acts, nk, nr, d, path, out, depth + 1);
                            path.pop();
                        }
                    }
                    path.pop();
                }
            }
            let mut out = Vec::new();
            let mut path = Vec::new();
            if current_cage(wk, wr, bk).is_some() {
                println!("(already caged)");
            } else {
                walk(&acts, wk, wr, bk, &mut path, &mut out, 0);
            }
            for l in &out {
                println!("{l}");
            }
        }
        Some("rule-census") => {
            // Which labelled rule decides each position in the shipped method,
            // and whether it moves the king or the rook.
            let c = daniel_cfg();
            let n = 64 * 64 * 64;
            let mut hist: std::collections::BTreeMap<usize, (usize, usize)> = Default::default();
            for i in 0..n {
                let (wk, wr, bk) = unidx(i);
                if !legal_wtm(wk, wr, bk) {
                    continue;
                }
                LAST_HRULE.store(usize::MAX, Relaxed);
                let Some((nk, _nr)) = composed(wk, wr, bk, c, DEPTH, CUT) else { continue };
                let e = hist.entry(LAST_HRULE.load(Relaxed)).or_insert((0, 0));
                if nk != wk { e.0 += 1 } else { e.1 += 1 }
            }
            println!("{:<4} {:>9} {:>9}  rule", "id", "king", "rook");
            for (id, (k, r)) in hist {
                println!("{id:<4} {k:>9} {r:>9}  {}", hrule_name(id));
            }
        }
        Some("king-l") => {
            // Daniel's king rule, 2026-09-19: forget the knight square towards
            // the centre. Our king simply takes up ANY knight distance from the
            // black king; once it is there, the rook makes a waiting move along
            // its fence instead of the king walking further.
            let c = daniel_cfg();
            let fb = load_fallback(args.get(2).expect("need the map"));
            let n = 64 * 64 * 64;
            let mut acts: Vec<Vec<(u8, u8)>> = vec![Vec::new(); n];
            let mut live = vec![false; n];
            let (mut fired, mut no_wait) = (0usize, 0usize);
            for i in 0..n {
                let (wk, wr, bk) = unidx(i);
                if !legal_wtm(wk, wr, bk) {
                    continue;
                }
                live[i] = true;
                LAST_HRULE.store(usize::MAX, Relaxed);
                let Some(m) = composed(wk, wr, bk, c, DEPTH, CUT) else { continue };
                let rule = LAST_HRULE.load(Relaxed);
                acts[i] = if rule == 27 {
                    allowed_axis(wk, wr, bk, c, &fb, "opt")
                } else if rule == 32 || rule == 37 || rule == 42 {
                    let v = entry_line_ends(wk, wr, bk);
                    if v.is_empty() { vec![m] } else { v }
                } else if rule == 9 || rule == 10 || rule == 11 {
                    fired += 1;
                    let mut wm = Vec::new();
                    white_moves(wk, wr, bk, &mut wm);
                    let knight = |a: u8, b: u8| {
                        let (dx, dy) = ((fx(a) - fx(b)).abs(), (fy(a) - fy(b)).abs());
                        (dx == 1 && dy == 2) || (dx == 2 && dy == 1)
                    };
                    let safe_after = |nk: u8, nr: u8| {
                        rook_safe(nr, bk, nk) && !stalemates(nk, nr, bk)
                    };
                    // Progress first: a king step to a knight-distance square
                    // CLOSER to the black king. Only when there is none may the
                    // rook wait - otherwise White shuffles forever.
                    let cur_md = (fx(wk) - fx(bk)).abs() + (fy(wk) - fy(bk)).abs();
                    let closer: Vec<(u8, u8)> = wm
                        .iter()
                        .copied()
                        .filter(|&(nk, nr)| {
                            nk != wk
                                && knight(nk, bk)
                                && (fx(nk) - fx(bk)).abs() + (fy(nk) - fy(bk)).abs() < cur_md
                                && safe_after(nk, nr)
                                && !in_cage_probe(nk, wk, wr, bk)
                        })
                        .collect();
                    if knight(wk, bk) && !closer.is_empty() {
                        closer
                    } else if knight(wk, bk) {
                        // already at knight distance: rook waiting move along
                        // the fence it stands on, keeping the cage
                        let mut v: Vec<(u8, u8)> = wm
                            .iter()
                            .copied()
                            .filter(|&(nk, nr)| {
                                nk == wk
                                    && fy(nr) == fy(wr)
                                    && safe_after(nk, nr)
                                    && current_cage(nk, nr, bk).is_some()
                            })
                            .collect();
                        if v.is_empty() {
                            no_wait += 1;
                            v = vec![m];
                        }
                        v
                    } else {
                        // not yet: king steps that reach knight distance
                        let v: Vec<(u8, u8)> = wm
                            .iter()
                            .copied()
                            .filter(|&(nk, nr)| {
                                nk != wk && knight(nk, bk) && safe_after(nk, nr)
                                    && !in_cage_probe(nk, wk, wr, bk)
                            })
                            .collect();
                        if v.is_empty() {
                            // otherwise close in by Manhattan distance
                            let cur = (fx(wk) - fx(bk)).abs() + (fy(wk) - fy(bk)).abs();
                            let v2: Vec<(u8, u8)> = wm
                                .iter()
                                .copied()
                                .filter(|&(nk, nr)| {
                                    nk != wk
                                        && (fx(nk) - fx(bk)).abs() + (fy(nk) - fy(bk)).abs() < cur
                                        && safe_after(nk, nr)
                                })
                                .collect();
                            if v2.is_empty() { vec![m] } else { v2 }
                        } else {
                            v
                        }
                    }
                } else {
                    vec![m]
                };
            }
            println!("king/pass tiers reached: {fired}; at knight distance with no waiting move: {no_wait}");
            report_from("Daniel's king rule: any knight distance, then a rook waiting move", solve_acts(acts, live));
        }
        Some("most-king") => {
            // The traced line with the most WHITE KING moves.
            let (val, acts, live, _c) = solve_all_free(args.get(2).expect("need the map"));
            let (mut best, mut best_root, mut best_line, mut best_total) =
                (0i32, 0usize, String::new(), 0i32);
            for i in 0..acts.len() {
                if !live[i] || val[i] <= 0 {
                    continue;
                }
                let (mut wk, mut wr, mut bk) = unidx(i);
                let (mut kmoves, mut total) = (0i32, 0i32);
                let mut uci: Vec<String> = Vec::new();
                for _ in 0..200 {
                    let j = idx(wk, wr, bk);
                    let Some(&(nk, nr)) = acts[j]
                        .iter()
                        .max_by_key(|&&a| action_value(&val, wk, wr, bk, a).unwrap_or(i32::MIN))
                    else {
                        break;
                    };
                    total += 1;
                    if nk != wk {
                        kmoves += 1;
                    }
                    let (from, to) = if nk != wk { (wk, nk) } else { (wr, nr) };
                    uci.push(format!("{}{}", name(from), name(to)));
                    let mut bm = Vec::new();
                    black_moves(nk, nr, bk, &mut bm);
                    if bm.is_empty() {
                        break;
                    }
                    let &(reply, _) = bm.iter().max_by_key(|&&(d, _)| val[idx(nk, nr, d)]).unwrap();
                    uci.push(format!("{}{}", name(bk), name(reply)));
                    wk = nk;
                    wr = nr;
                    bk = reply;
                }
                if kmoves > best {
                    best = kmoves;
                    best_root = i;
                    best_line = uci.join(" ");
                    best_total = total;
                }
            }
            let (wk, wr, bk) = unidx(best_root);
            println!("most white king moves: {best} of {best_total} white moves");
            println!("{} | {}", fen(wk, wr, bk, true), best_line);
        }
        Some("most-travel") => {
            // Total distance the rook travels along the traced line. Two
            // counts: the plain distance between squares, and Daniel's count
            // (a1 to a5 is five), which adds one per rook move.
            let (val, acts, live, _c) = solve_all_free(args.get(2).expect("need the map"));
            let (mut bd, mut bd_root, mut bd_line) = (0i32, 0usize, String::new());
            let (mut bi, mut bi_root, mut bi_line, mut bi_d, mut bi_n) =
                (0i32, 0usize, String::new(), 0i32, 0i32);
            for i in 0..acts.len() {
                if !live[i] || val[i] <= 0 {
                    continue;
                }
                let (mut wk, mut wr, mut bk) = unidx(i);
                let (mut dist, mut rmoves) = (0i32, 0i32);
                let mut uci: Vec<String> = Vec::new();
                for _ in 0..200 {
                    let j = idx(wk, wr, bk);
                    let Some(&(nk, nr)) = acts[j]
                        .iter()
                        .max_by_key(|&&a| action_value(&val, wk, wr, bk, a).unwrap_or(i32::MIN))
                    else {
                        break;
                    };
                    if nk == wk {
                        dist += (fx(nr) - fx(wr)).abs() + (fy(nr) - fy(wr)).abs();
                        rmoves += 1;
                    }
                    let (from, to) = if nk != wk { (wk, nk) } else { (wr, nr) };
                    uci.push(format!("{}{}", name(from), name(to)));
                    let mut bm = Vec::new();
                    black_moves(nk, nr, bk, &mut bm);
                    if bm.is_empty() {
                        break;
                    }
                    let &(reply, _) = bm.iter().max_by_key(|&&(d, _)| val[idx(nk, nr, d)]).unwrap();
                    uci.push(format!("{}{}", name(bk), name(reply)));
                    wk = nk;
                    wr = nr;
                    bk = reply;
                }
                if dist > bd {
                    bd = dist;
                    bd_root = i;
                    bd_line = uci.join(" ");
                }
                if dist + rmoves > bi {
                    bi = dist + rmoves;
                    bi_root = i;
                    bi_line = uci.join(" ");
                    bi_d = dist;
                    bi_n = rmoves;
                }
            }
            let (wk, wr, bk) = unidx(bd_root);
            println!("max plain distance: {bd}");
            println!("{} | {}", fen(wk, wr, bk, true), bd_line);
            let (wk2, wr2, bk2) = unidx(bi_root);
            println!("max counting-the-start-square (distance {bi_d} + {bi_n} rook moves = {bi}):");
            println!("{} | {}", fen(wk2, wr2, bk2, true), bi_line);
        }
        Some("most-squares") => {
            // For every legal root, trace the same line `worst` traces (White
            // takes the slowest allowed move, Black holds out longest) and
            // count the DISTINCT squares the black king stands on.
            let (val, acts, live, _c) = solve_all_free(args.get(2).expect("need the map"));
            let (mut best, mut best_root, mut best_line) = (0usize, 0usize, String::new());
            for i in 0..acts.len() {
                if !live[i] || val[i] <= 0 {
                    continue;
                }
                let (mut wk, mut wr, mut bk) = unidx(i);
                let mut seen = [false; 64];
                seen[bk as usize] = true;
                let mut count = 1usize;
                let mut uci: Vec<String> = Vec::new();
                for _ in 0..200 {
                    let j = idx(wk, wr, bk);
                    let Some(&(nk, nr)) = acts[j]
                        .iter()
                        .max_by_key(|&&a| action_value(&val, wk, wr, bk, a).unwrap_or(i32::MIN))
                    else {
                        break;
                    };
                    let (from, to) = if nk != wk { (wk, nk) } else { (wr, nr) };
                    uci.push(format!("{}{}", name(from), name(to)));
                    let mut bm = Vec::new();
                    black_moves(nk, nr, bk, &mut bm);
                    if bm.is_empty() {
                        break;
                    }
                    let &(reply, _) = bm.iter().max_by_key(|&&(d, _)| val[idx(nk, nr, d)]).unwrap();
                    uci.push(format!("{}{}", name(bk), name(reply)));
                    if !seen[reply as usize] {
                        seen[reply as usize] = true;
                        count += 1;
                    }
                    wk = nk;
                    wr = nr;
                    bk = reply;
                }
                if count > best {
                    best = count;
                    best_root = i;
                    best_line = uci.join(" ");
                }
            }
            let (wk, wr, bk) = unidx(best_root);
            println!("most distinct black-king squares: {best}");
            println!("{} | {}", fen(wk, wr, bk, true), best_line);
        }
        Some("corner-count") => {
            // Rook on a corner, no cage, no cage move: how many corners does
            // the rule leave to choose from?
            let n = 64 * 64 * 64;
            let mut hist = std::collections::BTreeMap::new();
            let mut ex: std::collections::BTreeMap<usize, String> = Default::default();
            for i in 0..n {
                let (wk, wr, bk) = unidx(i);
                if !legal_wtm(wk, wr, bk) || !is_corner(wr) || current_cage(wk, wr, bk).is_some() {
                    continue;
                }
                let mut wm = Vec::new();
                white_moves(wk, wr, bk, &mut wm);
                if wm.iter().any(|&(nk, nr)| {
                    let mut bm = Vec::new();
                    black_moves(nk, nr, bk, &mut bm);
                    bm.is_empty() && rook_hits(nr, bk, nk)
                }) {
                    continue;
                }
                if wm.iter().any(|&(nk, nr)| {
                    nk == wk && rook_safe(nr, bk, nk) && !stalemates(nk, nr, bk)
                        && current_cage(nk, nr, bk).is_some()
                }) {
                    continue;
                }
                let k = entry_line_ends(wk, wr, bk).len();
                *hist.entry(k).or_insert(0usize) += 1;
                ex.entry(k).or_insert_with(|| fen(wk, wr, bk, true));
            }
            println!("corners on offer -> positions: {hist:?}");
            for (k, v) in &ex {
                println!("  {k}: e.g. {v}");
            }
        }
        Some("corner-clause") => {
            // Positions where the rook is on a corner but NEITHER of that
            // corner's lines is empty: the only ones the explicit
            // corner-to-corner clause can change.
            let n = 64 * 64 * 64;
            let (mut hit, mut shown) = (0usize, 0usize);
            for i in 0..n {
                let (wk, wr, bk) = unidx(i);
                if !legal_wtm(wk, wr, bk) || !is_corner(wr) || current_cage(wk, wr, bk).is_some() {
                    continue;
                }
                let empty_rank = |r: i32| fy(wk) != r && fy(bk) != r;
                let empty_file = |f: i32| fx(wk) != f && fx(bk) != f;
                let on_empty = (fy(wr) == 0 && empty_rank(0))
                    || (fy(wr) == 7 && empty_rank(7))
                    || (fx(wr) == 0 && empty_file(0))
                    || (fx(wr) == 7 && empty_file(7));
                if on_empty {
                    continue;
                }
                hit += 1;
                if shown < 6 {
                    println!("  rook on a corner, neither line empty: {}", fen(wk, wr, bk, true));
                    shown += 1;
                }
            }
            println!("such positions: {hit}");
        }
        Some("corner2corner") => {
            // Daniel's claim: with the rook ON a corner, no cage and no cage
            // move available, another corner is always reachable and safe.
            let n = 64 * 64 * 64;
            let (mut scope, mut none_ok, mut shown) = (0usize, 0usize, 0usize);
            for i in 0..n {
                let (wk, wr, bk) = unidx(i);
                if !legal_wtm(wk, wr, bk) || !is_corner(wr) || current_cage(wk, wr, bk).is_some() {
                    continue;
                }
                let mut wm = Vec::new();
                white_moves(wk, wr, bk, &mut wm);
                if wm.iter().any(|&(nk, nr)| {
                    let mut bm = Vec::new();
                    black_moves(nk, nr, bk, &mut bm);
                    bm.is_empty() && rook_hits(nr, bk, nk)
                }) {
                    continue; // mate in one
                }
                let can_cage = wm.iter().any(|&(nk, nr)| {
                    nk == wk
                        && rook_safe(nr, bk, nk)
                        && !stalemates(nk, nr, bk)
                        && current_cage(nk, nr, bk).is_some()
                });
                if can_cage {
                    continue;
                }
                scope += 1;
                let ok = wm.iter().any(|&(nk, nr)| {
                    nk == wk
                        && is_corner(nr)
                        && nr != wr
                        && rook_safe(nr, bk, nk)
                        && !stalemates(nk, nr, bk)
                });
                if !ok {
                    none_ok += 1;
                    if shown < 8 {
                        println!("  no safe other corner: {}", fen(wk, wr, bk, true));
                        shown += 1;
                    }
                }
            }
            println!("rook on a corner, no cage, no cage move, no mate: {scope}");
            println!("  with NO safe move to another corner:            {none_ok}");
        }
        Some("corner-check") => {
            // Daniel, 2026-09-17: with the rook already on an empty rank or
            // file and no cage available, the rook goes to a corner. Is a
            // corner always reachable, safe and non-stalemating?
            let n = 64 * 64 * 64;
            let (mut scope, mut none_corner, mut shown) = (0usize, 0usize, 0usize);
            for i in 0..n {
                let (wk, wr, bk) = unidx(i);
                if !legal_wtm(wk, wr, bk) || current_cage(wk, wr, bk).is_some() {
                    continue;
                }
                let mut wm = Vec::new();
                white_moves(wk, wr, bk, &mut wm);
                // mate in one: out of scope
                if wm.iter().any(|&(nk, nr)| {
                    let mut bm = Vec::new();
                    black_moves(nk, nr, bk, &mut bm);
                    bm.is_empty() && rook_hits(nr, bk, nk)
                }) {
                    continue;
                }
                // the rook stands on an empty edge line
                let empty_rank = |r: i32| fy(wk) != r && fy(bk) != r;
                let empty_file = |f: i32| fx(wk) != f && fx(bk) != f;
                let on_empty_line = (fy(wr) == 0 && empty_rank(0))
                    || (fy(wr) == 7 && empty_rank(7))
                    || (fx(wr) == 0 && empty_file(0))
                    || (fx(wr) == 7 && empty_file(7));
                if !on_empty_line {
                    continue;
                }
                // no cage can be established this move
                let can_cage = wm.iter().any(|&(nk, nr)| {
                    nk == wk
                        && rook_safe(nr, bk, nk)
                        && !stalemates(nk, nr, bk)
                        && current_cage(nk, nr, bk).is_some()
                });
                if can_cage {
                    continue;
                }
                scope += 1;
                let corner_ok = wm.iter().any(|&(nk, nr)| {
                    nk == wk
                        && is_corner(nr)
                        && rook_safe(nr, bk, nk)
                        && !stalemates(nk, nr, bk)
                });
                if !corner_ok {
                    none_corner += 1;
                    if shown < 8 {
                        println!("  no safe corner: {}", fen(wk, wr, bk, true));
                        shown += 1;
                    }
                }
            }
            println!("rook on an empty line, no cage, no cage move, no mate: {scope}");
            println!("  of those with NO safe corner move:                   {none_corner}");
        }
        Some("entry-lines") => {
            // With no cage, is at least one of the four line ends available,
            // the target line being empty of both kings?
            let c = daniel_cfg();
            let n = 64 * 64 * 64;
            let (mut nocage, mut none_avail, mut rule3, mut rule3_none) = (0usize, 0usize, 0usize, 0usize);
            let mut shown = 0;
            for i in 0..n {
                let (wk, wr, bk) = unidx(i);
                if !legal_wtm(wk, wr, bk) || current_cage(wk, wr, bk).is_some() {
                    continue;
                }
                // exclude positions where White has mate in one
                let mut wm0 = Vec::new();
                white_moves(wk, wr, bk, &mut wm0);
                let mate_now = wm0.iter().any(|&(nk, nr)| {
                    let mut bm = Vec::new();
                    black_moves(nk, nr, bk, &mut bm);
                    bm.is_empty() && rook_hits(nr, bk, nk)
                });
                if mate_now {
                    continue;
                }
                nocage += 1;
                let avail = !entry_line_ends(wk, wr, bk).is_empty();
                if !avail {
                    none_avail += 1;
                    if std::env::var("NOENTRYDUMP").is_ok() {
                        println!("NOENTRY {}", fen(wk, wr, bk, true));
                    }
                }
                LAST_HRULE.store(usize::MAX, Relaxed);
                let m = composed(wk, wr, bk, c, DEPTH, CUT);
                let r = LAST_HRULE.load(Relaxed);
                if m.is_some() && (r == 32 || r == 37 || r == 42) {
                    rule3 += 1;
                    if !avail {
                        rule3_none += 1;
                        if shown < 8 {
                            println!("  rule 3 fires but no empty line end: {}", fen(wk, wr, bk, true));
                            shown += 1;
                        }
                    }
                }
            }
            println!("positions with no cage and no mate in one:     {nocage}");
            println!("  no empty-line end available at all:           {none_avail}");
            println!("  of those, ones where rule 3 actually fires:   {rule3_none}  (rule 3 fires in {rule3})");
        }
        Some("entry-probe") => {
            let (wk, wr, bk) = parse_fen(args.get(2).expect("need a FEN")).expect("bad FEN");
            let c = daniel_cfg();
            LAST_HRULE.store(usize::MAX, Relaxed);
            let m = composed(wk, wr, bk, c, DEPTH, CUT).expect("no move");
            println!("rule id: {}", LAST_HRULE.load(Relaxed));
            println!("played:  R{}", name(m.1));
            let v = entry_candidates(wk, wr, bk, m);
            println!(
                "allowed: {}",
                v.iter().map(|&(_, s)| format!("R{}", name(s))).collect::<Vec<_>>().join(" ")
            );
        }
        Some("entry-free") => {
            // Daniel, 2026-09-17: is the choice of WHICH free edge line the
            // rook enters on free as well? Allowed = every edge square the
            // Entry rule could pick; every allowed choice must mate.
            let c = daniel_cfg();
            let n = 64 * 64 * 64;
            let mut acts: Vec<Vec<(u8, u8)>> = vec![Vec::new(); n];
            let mut live = vec![false; n];
            for i in 0..n {
                let (wk, wr, bk) = unidx(i);
                if !legal_wtm(wk, wr, bk) {
                    continue;
                }
                live[i] = true;
                LAST_HRULE.store(usize::MAX, Relaxed);
                let Some(m) = composed(wk, wr, bk, c, DEPTH, CUT) else { continue };
                let rule = LAST_HRULE.load(Relaxed);
                acts[i] = if rule == 32 || rule == 37 || rule == 42 {
                    entry_candidates(wk, wr, bk, m)
                } else {
                    vec![m]
                };
            }
            report_from("rule 3 (entry): every edge line allowed", solve_acts(acts, live));
        }
        Some("cage-worst") => {
            // FENs on stdin: the method's moves with the black king delaying the
            // first cage as long as it can, stopping the moment a cage exists.
            let (val, _live) = cage_time();
            let c = daniel_cfg();
            let mut input = String::new();
            std::io::Read::read_to_string(&mut std::io::stdin(), &mut input).unwrap();
            for line in input.lines() {
                let line = line.trim();
                if line.is_empty() {
                    continue;
                }
                let Some((mut wk, mut wr, mut bk)) = parse_fen(line) else { continue };
                let mut uci: Vec<String> = Vec::new();
                for _ in 0..20 {
                    if current_cage(wk, wr, bk).is_some() {
                        break;
                    }
                    let Some((nk, nr)) = composed(wk, wr, bk, c, DEPTH, CUT) else { break };
                    let (from, to) = if nk != wk { (wk, nk) } else { (wr, nr) };
                    uci.push(format!("{}{}", name(from), name(to)));
                    if current_cage(nk, nr, bk).is_some() {
                        wk = nk;
                        wr = nr;
                        break;
                    }
                    let mut bm = Vec::new();
                    black_moves(nk, nr, bk, &mut bm);
                    if bm.is_empty() {
                        break;
                    }
                    let &(reply, _) = bm.iter().max_by_key(|&&(d, _)| val[idx(nk, nr, d)]).unwrap();
                    uci.push(format!("{}{}", name(bk), name(reply)));
                    wk = nk;
                    wr = nr;
                    bk = reply;
                }
                println!("{} | {}", line, uci.join(" "));
            }
        }
        Some("cage-time") => {
            let (val, live) = cage_time();
            let (mut n0, mut worst, mut wi, mut fails) = (0usize, 0, 0usize, 0usize);
            let mut hist = std::collections::BTreeMap::new();
            for i in 0..val.len() {
                if !live[i] {
                    continue;
                }
                if val[i] == 0 {
                    n0 += 1;
                }
                if val[i] == FAIL || val[i] == UNKNOWN {
                    fails += 1;
                    continue;
                }
                *hist.entry(val[i]).or_insert(0usize) += 1;
                if val[i] > worst {
                    worst = val[i];
                    wi = i;
                }
            }
            let (wk, wr, bk) = unidx(wi);
            println!("positions that already have a cage: {n0}");
            println!("longest wait for the first cage:    {worst} white moves");
            println!("  worst position: {}", fen(wk, wr, bk, true));
            println!("  no cage ever (mate first, or the rook is lost): {fails}");
            println!("  distribution: {hist:?}");
        }
        Some("axis-cmp") => {
            // Can the "optional" player always copy the "never switch" player?
            // Only where the never-switch move is itself among the optional
            // allowed moves. Count where it is not, and why.
            let fb = load_fallback(args.get(2).expect("need the --no-tighten map"));
            let c = daniel_cfg();
            let n = 64 * 64 * 64;
            let (mut tighten_pos, mut no_same_axis, mut copyable, mut not_copyable) = (0, 0, 0, 0);
            let mut shown = 0;
            for i in 0..n {
                let (wk, wr, bk) = unidx(i);
                if !legal_wtm(wk, wr, bk) {
                    continue;
                }
                LAST_HRULE.store(usize::MAX, Relaxed);
                let Some(_m) = composed(wk, wr, bk, c, DEPTH, CUT) else { continue };
                if LAST_HRULE.load(Relaxed) != 27 {
                    continue;
                }
                tighten_pos += 1;
                let same = current_cage(wk, wr, bk)
                    .and_then(|(cur, isf)| shrink_same_axis(wk, wr, bk, isf, cur));
                if same.is_none() {
                    no_same_axis += 1;
                }
                let ns = allowed_axis(wk, wr, bk, c, &fb, "same");
                let fr = allowed_axis(wk, wr, bk, c, &fb, "opt");
                if ns.iter().all(|a| fr.contains(a)) {
                    copyable += 1;
                } else {
                    not_copyable += 1;
                    if shown < 4 {
                        println!("  not copyable: {}", fen(wk, wr, bk, true));
                        shown += 1;
                    }
                }
            }
            println!("positions where rule 2 fires:                  {tighten_pos}");
            println!("  of those, no same-axis shrink exists:        {no_same_axis}");
            println!("  never-switch move IS among the optional set: {copyable}");
            println!("  never-switch move is NOT available there:    {not_copyable}");
        }
        Some("axis-probe") => {
            let fb = load_fallback(args.get(2).expect("need the --no-tighten map"));
            let (wk, wr, bk) = parse_fen(args.get(3).expect("need a FEN")).expect("bad FEN");
            let c = daniel_cfg();
            let show = |v: Vec<(u8, u8)>| -> String {
                v.iter()
                    .map(|&(nk, nr)| if nk != wk { format!("K{}", name(nk)) } else { format!("R{}", name(nr)) })
                    .collect::<Vec<_>>()
                    .join(" ")
            };
            println!("current cage (depth, is_file): {:?}", current_cage(wk, wr, bk));
            println!("shipped:   {}", show(allowed(wk, wr, bk, c, false)));
            println!("axis-same: {}", show(allowed_axis(wk, wr, bk, c, &fb, "same")));
            println!("axis-fast: {}", show(allowed_axis(wk, wr, bk, c, &fb, "fast")));
            println!("axis-opt:  {}", show(allowed_axis(wk, wr, bk, c, &fb, "opt")));
        }
        Some("axis-same") => report_from(
            "rule 2 shrinks only within the axis it already holds",
            solve_axis(args.get(2).expect("need the --no-tighten map"), "same"),
        ),
        Some("axis-free") => report_from(
            "rule 2: same-axis shrink or the cross-axis smaller cage, both allowed",
            solve_axis(args.get(2).expect("need the --no-tighten map"), "opt"),
        ),
        _ => {
            eprintln!("usage: krk_multi audit | audit-shipped | worst < fens | axis-same <map> | axis-free <map>");
            std::process::exit(2);
        }
    }
}
