//! KQK attacks, legal positions, move generation and FEN conversion.
use crate::board::{adjacent, fx, fy, mk, on};

pub fn queen_hits(q: u8, t: u8, blocker: u8) -> bool {
    if q == t {
        return false;
    }
    let (qx, qy) = (fx(q), fy(q));
    let (tx, ty) = (fx(t), fy(t));
    let (dx, dy) = (tx - qx, ty - qy);
    if dx != 0 && dy != 0 && dx.abs() != dy.abs() {
        return false;
    }
    let (sx, sy) = (dx.signum(), dy.signum());
    let steps = dx.abs().max(dy.abs());
    let (bxr, byr) = (fx(blocker), fy(blocker));
    for i in 1..steps {
        if qx + sx * i == bxr && qy + sy * i == byr {
            return false;
        }
    }
    true
}

/// Distinct squares, separated kings, and Black not already in check.
pub fn legal_wtm(wk: u8, wq: u8, bk: u8) -> bool {
    wk != wq && wk != bk && wq != bk && !adjacent(wk, bk) && !queen_hits(wq, bk, wk)
}

pub fn legal_btm(wk: u8, wq: u8, bk: u8) -> bool {
    wk != wq && wk != bk && wq != bk && !adjacent(wk, bk)
}

pub fn white_moves(wk: u8, wq: u8, bk: u8, out: &mut Vec<(u8, u8)>) {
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
            if d == wq || d == bk || adjacent(d, bk) {
                continue;
            }
            out.push((d, wq));
        }
    }
    for (dx, dy) in [
        (1, 0),
        (-1, 0),
        (0, 1),
        (0, -1),
        (1, 1),
        (1, -1),
        (-1, 1),
        (-1, -1),
    ] {
        let (mut x, mut y) = (fx(wq) + dx, fy(wq) + dy);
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

/// Legal Black replies; the boolean marks a queen capture.
pub fn black_moves(wk: u8, wq: u8, bk: u8, out: &mut Vec<(u8, bool)>) {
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
            if d == wq {
                out.push((d, true));
                continue;
            }
            if queen_hits(wq, d, wk) {
                continue;
            }
            out.push((d, false));
        }
    }
}

pub fn fen(wk: u8, wq: u8, bk: u8, wtm: bool) -> String {
    crate::board::fen_three(wk, wq, b'Q', bk, wtm)
}

pub fn parse_fen(s: &str) -> Option<(u8, u8, u8)> {
    let board = s.split_whitespace().next()?;
    let mut wk = None;
    let mut wq = None;
    let mut bk = None;
    let mut rank = 7i32;
    let mut file = 0i32;
    for row in board.split('/') {
        file = 0;
        for c in row.chars() {
            if let Some(d) = c.to_digit(10) {
                file += d as i32;
            } else {
                let sq = mk(file, rank);
                match c {
                    'K' => wk = Some(sq),
                    'Q' => wq = Some(sq),
                    'k' => bk = Some(sq),
                    _ => {}
                }
                file += 1;
            }
        }
        rank -= 1;
    }
    let _ = file;
    Some((wk?, wq?, bk?))
}
