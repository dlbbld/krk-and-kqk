//! Exhaustive check of the quarter-board document's C2 -> C1 guarantee.
//! Uses legal moves, without the quarter method's selectors or safety filters.
//! Build the release library, then compile this file against that library.
use krk_and_kqk::core::*;

fn quick_shape(wk: u8, bk: u8) -> bool {
    (0..8).any(|o| {
        let (k, b) = (xform8(o, wk), xform8(o, bk));
        (b == mk(0, 0) && [mk(0, 2), mk(1, 2), mk(2, 2), mk(2, 1), mk(2, 0)].contains(&k))
            || (b == mk(1, 0) && [mk(1, 2), mk(2, 2)].contains(&k))
            || (b == mk(0, 1) && [mk(2, 1), mk(2, 2)].contains(&k))
    })
}

fn main() {
    let mut positions = 0usize;
    let mut preparations = 0usize;
    let mut replies = 0usize;
    let mut terminal = 0usize;
    let mut wm = Vec::new();
    let mut second = Vec::new();
    let mut bm = Vec::new();
    let mut after = Vec::new();
    for i in 0..NPOS {
        let (wk, wr, bk) = unidx(i);
        if !legal_wtm(wk, wr, bk) || adjacent(wk, wr) || quick_shape(wk, bk) {
            continue;
        }
        white_moves(wk, wr, bk, &mut wm);
        if wm.iter().any(|&(nk, nr)| nk == wk && adjacent(wk, nr)) {
            continue; // C1 already applies.
        }
        positions += 1;
        let mut available = 0;
        for &(nk, via) in &wm {
            if nk != wk || adjacent(via, bk) {
                continue;
            }
            white_moves(wk, via, bk, &mut second);
            let targets: Vec<u8> = second.iter()
                .filter(|&&(k, t)| k == wk && adjacent(wk, t)
                    && ((fx(via) == fx(wr) && fy(t) == fy(via))
                        || (fy(via) == fy(wr) && fx(t) == fx(via))))
                .map(|&(_, t)| t).collect();
            if targets.is_empty() {
                continue;
            }
            available += 1;
            preparations += 1;
            black_moves(wk, via, bk, &mut bm);
            if bm.is_empty() {
                terminal += 1;
                assert!(rook_hits(via, bk, wk), "C2 stalemates: {}", fen(wk, wr, bk, true));
            }
            for &(d, capture) in &bm {
                replies += 1;
                assert!(!capture, "C2 loses the rook");
                white_moves(wk, via, d, &mut after);
                for &t in &targets {
                    assert!(after.contains(&(wk, t)),
                        "C2 target disappears: {} via {} reply {} target {}",
                        fen(wk, wr, bk, true), name(via), name(d), name(t));
                }
                assert!(after.iter().any(|&(k, t)| k == wk && adjacent(wk, t)),
                    "C1 unavailable after C2");
            }
        }
        assert!(available > 0, "No C2 preparation: {}", fen(wk, wr, bk, true));
    }
    println!("PASS: {positions} positions, {preparations} allowed first moves, {replies} Black replies; {terminal} terminal first moves.");
    println!("Every original protected target remains reachable; C1 always connects on the second White move.");
}
