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
//!   krk_multi audit          the half-board method, rank/file ties free
//!   krk_multi audit-shipped  the same fixpoint with one move per position;
//!                            must reproduce the shipped audit exactly
//!   krk_multi worst          FENs on stdin -> "fen | uci" longest lines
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

fn main() {
    let args: Vec<String> = std::env::args().collect();
    match args.get(1).map(|s| s.as_str()) {
        Some("audit") => report("half-board method, rank/file tie free (every choice, longest counts)", true),
        Some("audit-shipped") => report("half-board method, one move per position (self-test)", false),
        Some("worst") => worst_lines(),
        Some("axis-fast") => report_from(
            "rule 2: always take the strictly smaller cross-axis cage",
            solve_axis(args.get(2).expect("need the --no-tighten map"), "fast"),
        ),
        Some("axis-worst") => worst_lines_from(solve_axis(
            args.get(2).expect("need the --no-tighten map"),
            "opt",
        )),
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
