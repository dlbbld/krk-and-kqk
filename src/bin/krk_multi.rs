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

fn report(name: &str, multi: bool) {
    let (val, _, live, cps) = solve(multi);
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
}

fn worst_lines() {
    let (val, acts, _, _) = solve(true);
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

fn main() {
    let args: Vec<String> = std::env::args().collect();
    match args.get(1).map(|s| s.as_str()) {
        Some("audit") => report("half-board method, rank/file tie free (every choice, longest counts)", true),
        Some("audit-shipped") => report("half-board method, one move per position (self-test)", false),
        Some("worst") => worst_lines(),
        _ => {
            eprintln!("usage: krk_multi audit | audit-shipped | worst < fens");
            std::process::exit(2);
        }
    }
}
