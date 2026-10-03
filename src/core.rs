//! KRK attacks, legal moves, notation and board transformations.
//! Method rules live in `half` and `quarter`. Squares use a1 = 0 through h8 = 63.

pub use crate::board::{
    NPOS, adjacent, file_of, on_board, position_index, position_squares, rank_of, square_at,
    square_name,
};

pub fn rook_hits(rook: u8, target: u8, blocker: u8) -> bool {
    if rook == target {
        return false;
    }
    if file_of(rook) == file_of(target) {
        let (lo, hi) = (
            rank_of(rook).min(rank_of(target)),
            rank_of(rook).max(rank_of(target)),
        );
        if file_of(blocker) == file_of(rook) && rank_of(blocker) > lo && rank_of(blocker) < hi {
            return false;
        }
        true
    } else if rank_of(rook) == rank_of(target) {
        let (lo, hi) = (
            file_of(rook).min(file_of(target)),
            file_of(rook).max(file_of(target)),
        );
        if rank_of(blocker) == rank_of(rook) && file_of(blocker) > lo && file_of(blocker) < hi {
            return false;
        }
        true
    } else {
        false
    }
}

pub fn legal_wtm(king: u8, rook: u8, black: u8) -> bool {
    if king >= 64 || rook >= 64 || black >= 64 {
        return false;
    }
    king != rook
        && king != black
        && rook != black
        && !adjacent(king, black)
        && !rook_hits(rook, black, king)
}

pub fn legal_btm(king: u8, rook: u8, black: u8) -> bool {
    if king >= 64 || rook >= 64 || black >= 64 {
        return false;
    }
    king != rook && king != black && rook != black && !adjacent(king, black)
}

pub fn white_moves(king: u8, rook: u8, black: u8, out: &mut Vec<(u8, u8)>) {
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
            if d == rook || d == black || adjacent(d, black) {
                continue;
            }
            out.push((d, rook));
        }
    }
    for (dx, dy) in [(1, 0), (-1, 0), (0, 1), (0, -1)] {
        let (mut x, mut y) = (file_of(rook) + dx, rank_of(rook) + dy);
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

pub fn black_moves(king: u8, rook: u8, black: u8, out: &mut Vec<(u8, bool)>) {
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
            if d == rook {
                out.push((d, true));

                continue;
            }
            if rook_hits(rook, d, king) {
                continue;
            }
            out.push((d, false));
        }
    }
}

pub fn fen(king: u8, rook: u8, black: u8, white_to_move: bool) -> String {
    crate::board::fen_three(king, rook, b'R', black, white_to_move)
}

#[inline]

pub fn rook_safe(sq: u8, black: u8, king: u8) -> bool {
    !adjacent(sq, black) || adjacent(sq, king)
}

pub fn north_frame(o: usize, s: u8) -> u8 {
    let (x, y) = (file_of(s), rank_of(s));
    match o {
        0 => square_at(x, y),
        1 => square_at(x, 7 - y),
        2 => square_at(y, x),
        _ => square_at(y, 7 - x),
    }
}

/// Undo one of the four rank/file normalisations used by half-board play.
pub fn from_north_frame(orientation: usize, square: u8) -> u8 {
    let (file, rank) = (file_of(square), rank_of(square));
    match orientation {
        0 => square_at(file, rank),
        1 => square_at(file, 7 - rank),
        2 => square_at(rank, file),
        3 => square_at(7 - rank, file),
        _ => unreachable!("north frames are numbered 0 through 3"),
    }
}

pub fn corner_frame(o: usize, s: u8) -> u8 {
    let (x, y) = (file_of(s), rank_of(s));
    match o {
        0 => square_at(x, y),
        1 => square_at(x, 7 - y),
        2 => square_at(7 - x, y),
        3 => square_at(7 - x, 7 - y),
        4 => square_at(y, x),
        5 => square_at(y, 7 - x),
        6 => square_at(7 - y, x),
        _ => square_at(7 - y, 7 - x),
    }
}

/// Quarter turns 5 and 6 are mutual inverses; the other symmetries undo themselves.
pub fn from_corner_frame(orientation: usize, square: u8) -> u8 {
    corner_frame(
        match orientation {
            5 => 6,
            6 => 5,
            other => other,
        },
        square,
    )
}

pub fn parse_fen(fen: &str) -> Option<(u8, u8, u8)> {
    crate::board::parse_three(fen, 'R')
}
