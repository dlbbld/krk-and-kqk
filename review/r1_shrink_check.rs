//! Exhaustive check of how far a protected rook can shrink in quarter-board R1.
use krk_and_kqk::core::*;
use krk_and_kqk::quarter::cage_size;

fn main() {
    let mut positions = 0usize;
    let mut counts = [0usize; 3];
    let mut two_step_positions = 0usize;
    let mut wm = Vec::new();
    for i in 0..NPOS {
        let (wk, wr, bk) = unidx(i);
        if !legal_wtm(wk, wr, bk) || !adjacent(wk, wr) {
            continue;
        }
        let Some(size) = cage_size(wk, wr, bk) else { continue };
        let width = if fx(bk) < fx(wr) { fx(wr) } else { 7 - fx(wr) };
        let height = if fy(bk) < fy(wr) { fy(wr) } else { 7 - fy(wr) };
        if width <= 1 || height <= 1 {
            continue;
        }
        positions += 1;
        white_moves(wk, wr, bk, &mut wm);
        let mut has_two = false;
        for &(nk, nr) in &wm {
            if nk != wk || !adjacent(wk, nr) {
                continue;
            }
            let Some(next) = cage_size(wk, nr, bk) else { continue };
            if next >= size {
                continue;
            }
            let distance = (fx(nr) - fx(wr)).abs().max((fy(nr) - fy(wr)).abs()) as usize;
            assert!(distance <= 2, "Shrink exceeds two: {}", fen(wk, wr, bk, true));
            counts[distance] += 1;
            has_two |= distance == 2;
        }
        two_step_positions += has_two as usize;
    }
    assert!(counts[2] > 0);
    let (wk, wr, bk) = (mk(4, 4), mk(3, 3), mk(7, 1));
    let nr = mk(5, 3);
    white_moves(wk, wr, bk, &mut wm);
    assert!(wm.contains(&(wk, nr)) && adjacent(wk, wr) && adjacent(wk, nr));
    assert_eq!(cage_size(wk, wr, bk), Some(12));
    assert_eq!(cage_size(wk, nr, bk), Some(6));
    println!("PASS: {positions} connected R-phase positions; one-square shrinks {}, two-square shrinks {}; {two_step_positions} positions offer a two-square shrink; none exceeds two.", counts[1], counts[2]);
    println!("Witness: {} cage 12 -> 6, rook {} -> {}, protected at both ends.", fen(wk, wr, bk, true), name(wr), name(nr));

    // A two-square shrink reached through the mandatory smallest-cage C1.
    // Initially the pieces are unconnected and no cage exists.
    let (wk, start, bk) = (mk(4, 4), mk(3, 7), mk(7, 1));
    let connected = mk(3, 3);
    let reply = mk(6, 1);
    assert!(!adjacent(wk, start) && cage_size(wk, start, bk).is_none());
    white_moves(wk, start, bk, &mut wm);
    let protected: Vec<_> = wm.iter().copied()
        .filter(|&(k, r)| k == wk && adjacent(wk, r)).collect();
    assert!(protected.contains(&(wk, connected)));
    let smallest = protected.iter().filter_map(|&(k, r)| cage_size(k, r, bk)).min();
    assert_eq!(smallest, Some(12));
    assert_eq!(cage_size(wk, connected, bk), smallest);
    let mut bm = Vec::new();
    black_moves(wk, connected, bk, &mut bm);
    assert!(bm.contains(&(reply, false)));
    white_moves(wk, connected, reply, &mut wm);
    assert!(wm.contains(&(wk, mk(5, 3))));
    assert!(adjacent(wk, mk(5, 3)));
    assert_eq!(cage_size(wk, mk(5, 3), reply), Some(6));
    assert!(wm.contains(&(wk, mk(4, 3))));
    assert_eq!(cage_size(wk, mk(4, 3), reply), Some(9));
    println!("METHOD EXAMPLE: {} | d8d4 h2g2 d4f4 | example stops after the two-square shrink", fen(wk, start, bk, true));

    // Test the narrower predecessor question independently of the closing selector:
    // can a legal king move from a position with NO R1 shrink create a two-square
    // R1 shrink? Require a real multi-line cage before and after Black's reply.
    let is_r = |k: u8, r: u8, b: u8| {
        adjacent(k, r) && cage_size(k, r, b).is_some()
            && (if fx(b) < fx(r) { fx(r) } else { 7 - fx(r) }) > 1
            && (if fy(b) < fy(r) { fy(r) } else { 7 - fy(r) }) > 1
    };
    let shrinks = |k: u8, r: u8, b: u8, moves: &mut Vec<(u8, u8)>| {
        let size = cage_size(k, r, b).unwrap();
        white_moves(k, r, b, moves);
        moves.iter().filter_map(|&(nk, nr)| {
            if nk != k || !adjacent(k, nr) || cage_size(k, nr, b).map_or(true, |v| v >= size) {
                None
            } else {
                Some((fx(nr) - fx(r)).abs().max((fy(nr) - fy(r)).abs()))
            }
        }).collect::<Vec<_>>()
    };
    let mut before = Vec::new();
    let mut later = Vec::new();
    let mut newly_two = 0usize;
    for i in 0..NPOS {
        let (k, r, b) = unidx(i);
        if !legal_wtm(k, r, b) || !is_r(k, r, b) || !shrinks(k, r, b, &mut before).is_empty() {
            continue;
        }
        white_moves(k, r, b, &mut wm);
        for &(nk, nr) in &wm {
            if nk == k || nr != r || !is_r(nk, r, b) { continue; }
            black_moves(nk, r, b, &mut bm);
            for &(d, capture) in &bm {
                if capture || !is_r(nk, r, d) { continue; }
                if shrinks(nk, r, d, &mut later).contains(&2) {
                    newly_two += 1;
                }
            }
        }
    }
    println!("No-shrink R-phase positions -> cage-preserving king step -> Black reply -> two-square shrink: {newly_two} transitions.");
}
