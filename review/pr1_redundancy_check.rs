//! Does startup Q1 own every size-one cage eligible for the one-line phase?
//! Also checks every possible Black predecessor, independently of method choices.
use krk_and_kqk::core::*;
use krk_and_kqk::quarter::cage_after;
use std::collections::BTreeSet;

// The only ordinary rook rules able to give a non-mating check are C1's
// no-cage fallback and B3. Every cage-making/shrinking move requires a real
// cage after it, which excludes a Black king on either rook line. C2 forbids
// the attacked destination here. F's rook destinations are checked separately.
fn permits_checking_rook_move(wk: u8, wr: u8, bk: u8, to: u8) -> bool {
    if krk_and_kqk::quarter::rook_target_reached(wk, wr, bk) == Some((wk, to)) {
        return true;
    }
    let mut moves = Vec::new();
    white_moves(wk, wr, bk, &mut moves);
    if !moves.contains(&(wk, to)) { return false; }
    if !adjacent(wk, wr) {
        let protected: Vec<_> = moves.iter().copied()
            .filter(|&(k, r)| k == wk && adjacent(wk, r)).collect();
        return protected.contains(&(wk, to))
            && !protected.iter().any(|&(k, r)| cage_after(k, r, bk).is_some());
    }
    if cage_after(wk, wr, bk).is_some() { return false; }
    let rook_can_cage = moves.iter().any(|&(k, r)| k == wk && adjacent(wk, r)
        && cage_after(k, r, bk).is_some());
    let king_can_cage = moves.iter().any(|&(k, r)| r == wr && k != wk && adjacent(k, wr)
        && cage_after(k, wr, bk).is_some());
    if rook_can_cage || king_can_cage { return false; }
    (fy(wk) == fy(wr) && fx(to) == fx(wr) && (fy(to) - fy(wr)).abs() == 1)
        || (fx(wk) == fx(wr) && fy(to) == fy(wr) && (fx(to) - fx(wr)).abs() == 1)
}

fn quick_shape(wk: u8, bk: u8) -> bool {
    (0..8).any(|o| {
        let (k, b) = (xform8(o, wk), xform8(o, bk));
        (b == mk(0, 0) && [mk(0, 2), mk(1, 2), mk(2, 2), mk(2, 1), mk(2, 0)].contains(&k))
            || (b == mk(1, 0) && [mk(1, 2), mk(2, 2)].contains(&k))
            || (b == mk(0, 1) && [mk(2, 1), mk(2, 2)].contains(&k))
    })
}

fn main() {
    let mut total = 0usize;
    let mut connected = 0usize;
    let mut unconnected = 0usize;
    let mut predecessors = 0usize;
    let mut connected_predecessors = BTreeSet::new();
    let mut replies = Vec::new();
    for i in 0..NPOS {
        let (wk, wr, bk) = unidx(i);
        if !legal_wtm(wk, wr, bk) || cage_after(wk, wr, bk) != Some(1) {
            continue;
        }
        total += 1;
        if adjacent(wk, wr) {
            connected += 1;
            assert!(quick_shape(wk, bk), "Connected size-one root outside Q1: {}", fen(wk, wr, bk, true));
            black_moves(wk, wr, bk, &mut replies);
            assert!(replies.is_empty() && !rook_hits(wr, bk, wk));
        } else {
            unconnected += 1;
        }
        // A Black king's previous square must be adjacent to the current corner.
        // Admit every legal Black-to-move predecessor, including Black in check.
        for previous in 0..64u8 {
            if !adjacent(previous, bk) || !legal_btm(wk, wr, previous) { continue; }
            black_moves(wk, wr, previous, &mut replies);
            let reaches = replies.contains(&(bk, false));
            predecessors += reaches as usize;
            if reaches && adjacent(wk, wr) {
                connected_predecessors.insert((wk, wr, previous));
            }
        }
    }
    let mut permitted = 0usize;
    let mut legal_white_predecessors = 0usize;
    for &(wk, to, bk) in &connected_predecessors {
        assert!(rook_hits(to, bk, wk));
        for old in 0..64u8 {
            if !legal_wtm(wk, old, bk) { continue; }
            let mut moves = Vec::new();
            white_moves(wk, old, bk, &mut moves);
            if !moves.contains(&(wk, to)) { continue; }
            legal_white_predecessors += 1;
            if permits_checking_rook_move(wk, old, bk, to) {
                permitted += 1;
                println!("COUNTEREXAMPLE: {} rook destination {}", fen(wk, old, bk, true), name(to));
            }
        }
    }
    assert_eq!((total, connected, unconnected), (240, 20, 220));
    assert_eq!(connected_predecessors.len(), 24);
    assert_eq!(permitted, 0);
    println!("PASS: {total} board-legal White-to-move size-one placements.");
    println!("{connected} connected placements eligible for P: all owned by Q1.");
    println!("{unconnected} unconnected placements: connection phase C applies first.");
    println!("{predecessors} legal Black predecessors over ALL size-one placements, including escapes from check.");
    println!("{} checking Black predecessors of connected size-one cages; {legal_white_predecessors} legal White moves can create them, but {permitted} are allowed by the ordinary instructions.", connected_predecessors.len());
}
