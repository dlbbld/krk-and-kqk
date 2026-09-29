//! Board geometry, legality, move generation, FEN and naming, position
//! indexing and the exact DTM table.
//!
//! **No rule of either method lives here.**  Daniel's instruction of
//! 2026-09-28 is that the half-board method and the quarter-board method share
//! no method code; this module is what they are allowed to share instead.  The
//! test for admitting something here is whether it would still be written the
//! same way if only one of the two methods existed — a square's file, whether
//! a rook move is legal, what the black king can reply.  A rule about where to
//! put the rook is not that, however small.
//!
//! Everything is computed in a normalised "north" frame: the rook holds a
//! horizontal fence on rank `wr.y`, the black king lives on ranks above it.
//! The four real orientations are dihedral images of this frame.
//!
//! `mate_in_one` is here rather than in either method because neither method
//! has a mate-in-one rule: the half-board method's was ruled out on
//! 2026-09-26 and the quarter method's on 2026-09-28, each replaced by a mate
//! the method's own geometry states.  What is left is a search that only the
//! measured alternatives (`QMATE1=1`, the shipped binary's rule 44) consult,
//! and it belongs to neither method's vocabulary.
//!
//! `rook_safe` is the other borderline admission, and it is here for the same
//! reason: "the rook may not be TAKEN" is a property of a square, ratified by
//! Daniel on 2026-08-16, that both methods read and neither decides.  What
//! each method then does with an unsafe square is its own rule, and that part
//! is not here.

#[inline]
pub fn fx(s: u8) -> i32 {
    (s % 8) as i32
}
#[inline]
pub fn fy(s: u8) -> i32 {
    (s / 8) as i32
}
#[inline]
pub fn mk(x: i32, y: i32) -> u8 {
    (y * 8 + x) as u8
}
#[inline]
pub fn on(x: i32, y: i32) -> bool {
    (0..8).contains(&x) && (0..8).contains(&y)
}
#[inline]
pub fn adjacent(a: u8, b: u8) -> bool {
    let dx = (fx(a) - fx(b)).abs();
    let dy = (fy(a) - fy(b)).abs();
    dx.max(dy) == 1
}

/// Does the rook on `r` attack `t`, with the white king as the only blocker?
pub fn rook_hits(r: u8, t: u8, blocker: u8) -> bool {
    if r == t {
        return false;
    }
    if fx(r) == fx(t) {
        let (lo, hi) = (fy(r).min(fy(t)), fy(r).max(fy(t)));
        if fx(blocker) == fx(r) && fy(blocker) > lo && fy(blocker) < hi {
            return false;
        }
        true
    } else if fy(r) == fy(t) {
        let (lo, hi) = (fx(r).min(fx(t)), fx(r).max(fx(t)));
        if fy(blocker) == fy(r) && fx(blocker) > lo && fx(blocker) < hi {
            return false;
        }
        true
    } else {
        false
    }
}

/// Legal with White to move: distinct squares, kings apart, Black not in check.
pub fn legal_wtm(wk: u8, wr: u8, bk: u8) -> bool {
    wk != wr && wk != bk && wr != bk && !adjacent(wk, bk) && !rook_hits(wr, bk, wk)
}

/// Legal with Black to move (White has just moved; Black may be in check).
pub fn legal_btm(wk: u8, wr: u8, bk: u8) -> bool {
    wk != wr && wk != bk && wr != bk && !adjacent(wk, bk)
}

pub fn white_moves(wk: u8, wr: u8, bk: u8, out: &mut Vec<(u8, u8)>) {
    out.clear();
    for dy in -1..=1 {
        for dx in -1..=1 {
            if dx == 0 && dy == 0 {
                continue;
            }
            let (x, y) = (fx(wk) + dx, fy(wk) + dy);
            if !on(x, y) {
                continue;
            }
            let d = mk(x, y);
            if d == wr || d == bk || adjacent(d, bk) {
                continue;
            }
            out.push((d, wr));
        }
    }
    for (dx, dy) in [(1, 0), (-1, 0), (0, 1), (0, -1)] {
        let (mut x, mut y) = (fx(wr) + dx, fy(wr) + dy);
        while on(x, y) {
            let d = mk(x, y);
            if d == wk || d == bk {
                break;
            }
            out.push((wk, d));
            x += dx;
            y += dy;
        }
    }
}

/// Black replies. `true` in the tuple marks a capture of the rook.
pub fn black_moves(wk: u8, wr: u8, bk: u8, out: &mut Vec<(u8, bool)>) {
    out.clear();
    for dy in -1..=1 {
        for dx in -1..=1 {
            if dx == 0 && dy == 0 {
                continue;
            }
            let (x, y) = (fx(bk) + dx, fy(bk) + dy);
            if !on(x, y) {
                continue;
            }
            let d = mk(x, y);
            if d == wk || adjacent(d, wk) {
                continue;
            }
            if d == wr {
                out.push((d, true)); // rook is undefended here by construction
                continue;
            }
            if rook_hits(wr, d, wk) {
                continue;
            }
            out.push((d, false));
        }
    }
}

pub fn fen(wk: u8, wr: u8, bk: u8, wtm: bool) -> String {
    let mut b = [b'.'; 64];
    b[wk as usize] = b'K';
    b[wr as usize] = b'R';
    b[bk as usize] = b'k';
    let mut s = String::new();
    for rank in (0..8).rev() {
        let mut empty = 0;
        for file in 0..8 {
            let c = b[rank * 8 + file];
            if c == b'.' {
                empty += 1;
            } else {
                if empty > 0 {
                    s.push_str(&empty.to_string());
                    empty = 0;
                }
                s.push(c as char);
            }
        }
        if empty > 0 {
            s.push_str(&empty.to_string());
        }
        if rank > 0 {
            s.push('/');
        }
    }
    s.push(' ');
    s.push(if wtm { 'w' } else { 'b' });
    s.push_str(" - - 0 1");
    s
}

pub fn name(s: u8) -> String {
    format!("{}{}", (b'a' + fx(s) as u8) as char, fy(s) + 1)
}

#[inline]
pub fn idx(wk: u8, wr: u8, bk: u8) -> usize {
    (wk as usize) * 4096 + (wr as usize) * 64 + bk as usize
}
pub fn unidx(i: usize) -> (u8, u8, u8) {
    ((i / 4096) as u8, ((i / 64) % 64) as u8, (i % 64) as u8)
}

pub const NPOS: usize = 64 * 64 * 64;

// ------------------------------------------------------------- self-test: DTM

/// Optimal-play DTM over all of KRK, purely as an engine self-check.
/// `wtm[i]` / `btm[i]` hold plies to mate, -1 unknown.
pub fn optimal_dtm() -> (Vec<i16>, Vec<i16>) {
    let mut wtm = vec![-1i16; NPOS];
    let mut btm = vec![-1i16; NPOS];
    let mut wm = Vec::with_capacity(32);
    let mut bm = Vec::with_capacity(8);

    // Terminal: Black to move, no move, in check -> mate (0 plies).
    for i in 0..NPOS {
        let (wk, wr, bk) = unidx(i);
        if !legal_btm(wk, wr, bk) {
            continue;
        }
        black_moves(wk, wr, bk, &mut bm);
        if bm.is_empty() {
            btm[i] = if rook_hits(wr, bk, wk) { 0 } else { -2 }; // -2: stalemate
        }
    }
    loop {
        let mut changed = false;
        // White to move: win if some move reaches a known-won BTM node.
        for i in 0..NPOS {
            let (wk, wr, bk) = unidx(i);
            if !legal_wtm(wk, wr, bk) || wtm[i] >= 0 {
                continue;
            }
            white_moves(wk, wr, bk, &mut wm);
            let mut best = i16::MAX;
            for &(nk, nr) in &wm {
                let v = btm[idx(nk, nr, bk)];
                if v >= 0 && v + 1 < best {
                    best = v + 1;
                }
            }
            if best != i16::MAX {
                wtm[i] = best;
                changed = true;
            }
        }
        // Black to move: value = 1 + max over replies, needs all replies known.
        for i in 0..NPOS {
            let (wk, wr, bk) = unidx(i);
            if !legal_btm(wk, wr, bk) || btm[i] != -1 {
                continue;
            }
            black_moves(wk, wr, bk, &mut bm);
            let mut worst = -1i16;
            let mut all = true;
            for &(d, cap) in &bm {
                if cap {
                    all = false;
                    break;
                }
                let v = wtm[idx(wk, wr, d)];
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

/// Would this white move leave Black without a legal move and not in check?
pub fn stalemates(nk: u8, nr: u8, bk: u8) -> bool {
    let mut bm = Vec::with_capacity(8);
    black_moves(nk, nr, bk, &mut bm);
    bm.is_empty() && !rook_hits(nr, bk, nk)
}

/// The rook is safe on `sq` against a black king on `bk`, given white king `wk`.
#[inline]
/// "Safe" means the rook cannot be TAKEN: either the black king is not next to
/// the square, or our own king defends it.  RATIFIED BY DANIEL 2026-08-16:
/// "shipped as 'cannot be taken': that's what I want".  The rook is therefore allowed onto
/// a square the black king attacks: in [FEN "8/8/8/7k/R7/5K2/8/8 w - - 22 11"]
/// the square g4 is attacked from h5 and defended from f3, so the rook may
/// stand there.  (Position only - for the line, feed the FEN to
/// tools/krk_pgn.py, which generates and checks it.)  QSAFE=untouched tests the stricter reading - never move
/// to a square the black king attacks at all.
pub fn rook_safe(sq: u8, bk: u8, wk: u8) -> bool {
    if std::env::var("QSAFE").unwrap_or_default() == "untouched" {
        return !adjacent(sq, bk);
    }
    !adjacent(sq, bk) || adjacent(sq, wk)
}

/// The four cage orientations as dihedral maps into the normalised north frame.
pub fn xform(o: usize, s: u8) -> u8 {
    let (x, y) = (fx(s), fy(s));
    match o {
        0 => mk(x, y),
        1 => mk(x, 7 - y),
        2 => mk(y, x),
        _ => mk(y, 7 - x),
    }
}

pub fn inv_xform(o: usize, s: u8) -> u8 {
    for t in 0..64u8 {
        if xform(o, t) == s {
            return t;
        }
    }
    unreachable!()
}

/// Is there a mate in one for White here?
pub fn mate_in_one(wk: u8, wr: u8, bk: u8) -> bool {
    let mut wm = Vec::new();
    white_moves(wk, wr, bk, &mut wm);
    let mut bm = Vec::new();
    for &(nk, nr) in &wm {
        black_moves(nk, nr, bk, &mut bm);
        if bm.is_empty() && rook_hits(nr, bk, nk) {
            return true;
        }
    }
    false
}

#[inline]
pub fn is_edge(s: u8) -> bool {
    fx(s) == 0 || fx(s) == 7 || fy(s) == 0 || fy(s) == 7
}
#[inline]
pub fn is_corner(s: u8) -> bool {
    (fx(s) == 0 || fx(s) == 7) && (fy(s) == 0 || fy(s) == 7)
}

// The full 8-element board symmetry, transpose included, as against the four
// rotations `xform` above.  It is here rather than with its one caller because
// it is a property of the board: the caller, `corner_mate_pattern` in
// src/bin/krk_daniel.rs, is what needs the transpose, and the narrative of
// Daniel's pattern travels with it.
pub fn xform8(o: usize, s: u8) -> u8 {
    let (x, y) = (fx(s), fy(s));
    match o {
        0 => mk(x, y),
        1 => mk(x, 7 - y),
        2 => mk(7 - x, y),
        3 => mk(7 - x, 7 - y),
        4 => mk(y, x),
        5 => mk(y, 7 - x),
        6 => mk(7 - y, x),
        _ => mk(7 - y, 7 - x),
    }
}

pub fn inv_xform8(o: usize, s: u8) -> u8 {
    for t in 0..64u8 {
        if xform8(o, t) == s {
            return t;
        }
    }
    unreachable!()
}

pub fn parse_fen(s: &str) -> Option<(u8, u8, u8)> {
    // Exactly one white king, one white rook and one black king, on a board of
    // eight ranks of eight files.  This used to keep the LAST occurrence of each
    // piece and validate no geometry, so a duplicate king, an extra rook or a
    // malformed rank were answered as if they were in scope.
    // (Codex review 7, P2.)
    let board = s.split_whitespace().next()?;
    let ranks: Vec<&str> = board.split('/').collect();
    if ranks.len() != 8 {
        return None;
    }
    let (mut wk, mut wr, mut bk) = (None, None, None);
    for (ri, row) in ranks.iter().enumerate() {
        let y = 7 - ri as i32;
        let mut x = 0i32;
        // FEN forbids consecutive empty-run digits: "8" is the empty rank and
        // "44" or "26" are not, even though they sum to eight.  Accepting them
        // meant three different encodings of one rank all got an ordinary
        // answer.  (Codex review 9, P2-15.)
        let mut prev_digit = false;
        for ch in row.chars() {
            if let Some(d) = ch.to_digit(10) {
                if d == 0 || prev_digit {
                    return None;
                }
                prev_digit = true;
                x += d as i32;
                continue;
            }
            prev_digit = false;
            if x > 7 {
                return None;
            }
            let sq = mk(x, y);
            match ch {
                'K' => {
                    if wk.is_some() {
                        return None;
                    }
                    wk = Some(sq)
                }
                'R' => {
                    if wr.is_some() {
                        return None;
                    }
                    wr = Some(sq)
                }
                'k' => {
                    if bk.is_some() {
                        return None;
                    }
                    bk = Some(sq)
                }
                _ => return None,
            }
            x += 1;
        }
        if x != 8 {
            return None;
        }
    }
    Some((wk?, wr?, bk?))
}
