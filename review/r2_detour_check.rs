//! Exhaustive local checks of the quarter-board R2 detour and target guarantees.
//! Uses the full-boundary cage definition, legal moves and protected destinations.
use krk_and_kqk::core::*;
use krk_and_kqk::quarter::cage_after;

fn cheb(a: u8, b: u8) -> i32 {
    (fx(a) - fx(b)).abs().max((fy(a) - fy(b)).abs())
}
fn manh(a: u8, b: u8) -> i32 {
    (fx(a) - fx(b)).abs() + (fy(a) - fy(b)).abs()
}
fn can_make_smaller(k: u8, r: u8, b: u8, size: i32) -> bool {
    let mut moves = Vec::new();
    white_moves(k, r, b, &mut moves);
    moves.iter().any(|&(nk, nr)| nk == k && adjacent(k, nr)
        && cage_after(k, nr, b).is_some_and(|a| a < size))
}
fn check_target(k: u8, r: u8, b: u8, size: i32) -> usize {
    let mut replies = Vec::new();
    black_moves(k, r, b, &mut replies);
    assert!(!replies.is_empty(), "Target step ends the game: {}", fen(k, r, b, false));
    for &(d, capture) in &replies {
        assert!(!capture);
        assert!(can_make_smaller(k, r, d, size),
            "No smaller cage after target: {} reply {}", fen(k, r, b, false), name(d));
    }
    replies.len()
}
fn main() {
    let mut positions = 0usize;
    let mut detours = 0usize;
    let mut detour_replies = 0usize;
    let mut target_steps = 0usize;
    let mut target_replies = 0usize;
    let mut wm = Vec::new();
    let mut bm = Vec::new();
    let mut next = Vec::new();
    for i in 0..NPOS {
        let (wk, wr, bk) = unidx(i);
        if !legal_wtm(wk, wr, bk) || !adjacent(wk, wr) { continue; }
        let Some(size) = cage_after(wk, wr, bk) else { continue };
        let width = if fx(bk) < fx(wr) { fx(wr) } else { 7 - fx(wr) };
        let height = if fy(bk) < fy(wr) { fy(wr) } else { 7 - fy(wr) };
        if width <= 1 || height <= 1 || can_make_smaller(wk, wr, bk, size) { continue; }
        positions += 1;
        white_moves(wk, wr, bk, &mut wm);
        let targets = [mk(fx(wr), fy(wr) + (fy(bk) - fy(wr)).signum()),
                       mk(fx(wr) + (fx(bk) - fx(wr)).signum(), fy(wr))];
        let nearest = targets.iter().map(|&t| cheb(wk, t)).min().unwrap();
        for target in targets {
            if cheb(wk, target) != nearest { continue; }
            if wm.contains(&(target, wr)) {
                target_steps += 1;
                target_replies += check_target(target, wr, bk, size);
            }
            let diagonal = (fx(wk) - fx(target)).abs() == 1
                && (fy(wk) - fy(target)).abs() == 1;
            if !diagonal || !adjacent(target, bk) { continue; }
            let choices: Vec<u8> = wm.iter().filter_map(|&(nk, nr)| {
                (nr == wr && nk != wk && adjacent(nk, wr)
                    && manh(wk, nk) == 1 && manh(nk, target) == 1).then_some(nk)
            }).collect();
            assert_eq!(choices.len(), 1, "Detour is not unique: {} target {}", fen(wk, wr, bk, true), name(target));
            for nk in choices {
                detours += 1;
                black_moves(nk, wr, bk, &mut bm);
                assert!(!bm.is_empty());
                for &(d, capture) in &bm {
                    assert!(!capture);
                    detour_replies += 1;
                    white_moves(nk, wr, d, &mut next);
                    let shrink = can_make_smaller(nk, wr, d, size);
                    let enter = next.contains(&(target, wr));
                    assert!(shrink || enter,
                        "Neither shrink nor target: {} detour {} reply {} target {}",
                        fen(wk, wr, bk, true), name(nk), name(d), name(target));
                    if enter && !shrink {
                        target_steps += 1;
                        target_replies += check_target(target, wr, d, size);
                    }
                }
            }
        }
    }
    println!("PASS: {positions} R2 positions with no protected shrink.");
    println!("{detours} blocked-diagonal detours; {detour_replies} Black replies all permit a shrink or target entry.");
    println!("{target_steps} target entries; {target_replies} Black replies all permit a protected rook move making a smaller cage.");
}
