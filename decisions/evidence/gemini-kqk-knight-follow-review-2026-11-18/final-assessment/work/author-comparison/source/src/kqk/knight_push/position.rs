//! KQK attacks, legal positions, move generation and FEN conversion.
use crate::board::{adjacent, file_of, on_board, rank_of, square_at};

pub fn queen_hits(queen: u8, target: u8, blocker: u8) -> bool {
    if queen == target {
        return false;
    }
    let (qx, qy) = (file_of(queen), rank_of(queen));
    let (tx, ty) = (file_of(target), rank_of(target));
    let (dx, dy) = (tx - qx, ty - qy);
    if dx != 0 && dy != 0 && dx.abs() != dy.abs() {
        return false;
    }
    let (sx, sy) = (dx.signum(), dy.signum());
    let steps = dx.abs().max(dy.abs());
    let (bxr, byr) = (file_of(blocker), rank_of(blocker));
    for i in 1..steps {
        if qx + sx * i == bxr && qy + sy * i == byr {
            return false;
        }
    }
    true
}

/// Distinct squares, separated kings, and Black not already in check.
pub fn legal_wtm(king: u8, queen: u8, black: u8) -> bool {
    if king >= 64 || queen >= 64 || black >= 64 {
        return false;
    }
    king != queen
        && king != black
        && queen != black
        && !adjacent(king, black)
        && !queen_hits(queen, black, king)
}

pub fn legal_btm(king: u8, queen: u8, black: u8) -> bool {
    if king >= 64 || queen >= 64 || black >= 64 {
        return false;
    }
    king != queen && king != black && queen != black && !adjacent(king, black)
}

pub fn white_moves(king: u8, queen: u8, black: u8, out: &mut Vec<(u8, u8)>) {
    out.clear();
    for dy in -1..=1 {
        for dx in -1..=1 {
            if dx == 0 && dy == 0 {
                continue;
            }
            let (x, y) = (file_of(king) + dx, rank_of(king) + dy);
            if !on_board(x, y) {
                continue;
            }
            let d = square_at(x, y);
            if d == queen || d == black || adjacent(d, black) {
                continue;
            }
            out.push((d, queen));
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
        let (mut x, mut y) = (file_of(queen) + dx, rank_of(queen) + dy);
        while on_board(x, y) {
            let d = square_at(x, y);
            if d == king || d == black {
                break;
            }
            out.push((king, d));
            x += dx;
            y += dy;
        }
    }
}

/// Legal Black replies; the boolean marks a queen capture.
pub fn black_moves(king: u8, queen: u8, black: u8, out: &mut Vec<(u8, bool)>) {
    out.clear();
    for dy in -1..=1 {
        for dx in -1..=1 {
            if dx == 0 && dy == 0 {
                continue;
            }
            let (x, y) = (file_of(black) + dx, rank_of(black) + dy);
            if !on_board(x, y) {
                continue;
            }
            let d = square_at(x, y);
            if d == king || adjacent(d, king) {
                continue;
            }
            if d == queen {
                out.push((d, true));
                continue;
            }
            if queen_hits(queen, d, king) {
                continue;
            }
            out.push((d, false));
        }
    }
}

/// All immediately mating choices among the supplied legal White moves.
pub fn mate_moves(black: u8, legal: &[(u8, u8)]) -> Vec<(u8, u8)> {
    legal
        .iter()
        .copied()
        .filter(|&(next_king, next_queen)| {
            let mut replies = Vec::new();
            black_moves(next_king, next_queen, black, &mut replies);
            replies.is_empty() && queen_hits(next_queen, black, next_king)
        })
        .collect()
}

pub fn fen(king: u8, queen: u8, black: u8, white_to_move: bool) -> String {
    crate::board::fen_three(king, queen, b'Q', black, white_to_move)
}

pub fn parse_fen(fen: &str) -> Option<(u8, u8, u8)> {
    crate::board::parse_three(fen, 'Q')
}
