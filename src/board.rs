//! Material-independent board primitives shared by KRK and KQK.
//!
//! Squares run from a1 = 0 to h8 = 63. Coordinates run from 0 to 7.
//! Piece attacks and legal moves belong to the material modules; playing rules
//! belong to the three method modules.

#[inline]
pub fn file_of(s: u8) -> i32 {
    (s % 8) as i32
}

#[inline]
pub fn rank_of(s: u8) -> i32 {
    (s / 8) as i32
}

#[inline]
pub fn square_at(x: i32, y: i32) -> u8 {
    (y * 8 + x) as u8
}

#[inline]
pub fn on_board(x: i32, y: i32) -> bool {
    (0..8).contains(&x) && (0..8).contains(&y)
}

#[inline]
pub fn adjacent(a: u8, b: u8) -> bool {
    let dx = (file_of(a) - file_of(b)).abs();
    let dy = (rank_of(a) - rank_of(b)).abs();
    dx.max(dy) == 1
}

/// The two squares are a knight's move apart, irrespective of material.
pub fn knight_distance(a: u8, b: u8) -> bool {
    matches!(
        (
            (file_of(a) - file_of(b)).abs(),
            (rank_of(a) - rank_of(b)).abs()
        ),
        (1, 2) | (2, 1)
    )
}

/// A cornered king and the other king on the same edge, one square between.
pub fn corner_opposition(king: u8, black: u8) -> bool {
    is_corner(black)
        && ((file_of(king) == file_of(black) && (rank_of(king) - rank_of(black)).abs() == 2)
            || (rank_of(king) == rank_of(black) && (file_of(king) - file_of(black)).abs() == 2))
}

pub fn fen_three(king: u8, piece_square: u8, piece: u8, black: u8, white_to_move: bool) -> String {
    let mut b = [b'.'; 64];
    b[king as usize] = b'K';
    b[piece_square as usize] = piece;
    b[black as usize] = b'k';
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
    s.push(if white_to_move { 'w' } else { 'b' });
    s.push_str(" - - 0 1");
    s
}

pub fn square_name(s: u8) -> String {
    format!("{}{}", (b'a' + file_of(s) as u8) as char, rank_of(s) + 1)
}

#[inline]
pub fn position_index(king: u8, piece_square: u8, black: u8) -> usize {
    (king as usize) * 4096 + (piece_square as usize) * 64 + black as usize
}

pub fn position_squares(i: usize) -> (u8, u8, u8) {
    ((i / 4096) as u8, ((i / 64) % 64) as u8, (i % 64) as u8)
}

pub const NPOS: usize = 64 * 64 * 64;

/// Parse a plain White-to-move three-piece FEN, with exactly the named material.
pub fn parse_three(fen: &str, white_piece: char) -> Option<(u8, u8, u8)> {
    let fields: Vec<_> = fen.split_whitespace().collect();
    if fields.len() != 6
        || fields[1] != "w"
        || fields[2] != "-"
        || fields[3] != "-"
        || fields[4].parse::<u32>().is_err()
        || fields[5].parse::<u32>().ok()? == 0
    {
        return None;
    }
    let ranks: Vec<_> = fields[0].split('/').collect();
    if ranks.len() != 8 {
        return None;
    }
    let (mut king, mut piece, mut black) = (None, None, None);
    for (index, row) in ranks.into_iter().enumerate() {
        let mut file = 0;
        let mut previous_digit = false;
        for character in row.chars() {
            if let Some(empty) = character.to_digit(10) {
                if !(1..=8).contains(&empty) || previous_digit {
                    return None;
                }
                previous_digit = true;
                file += empty as i32;
            } else {
                if file >= 8 {
                    return None;
                }
                previous_digit = false;
                let square = square_at(file, 7 - index as i32);
                let slot = match character {
                    'K' => &mut king,
                    'k' => &mut black,
                    character if character == white_piece => &mut piece,
                    _ => return None,
                };
                if slot.replace(square).is_some() {
                    return None;
                }
                file += 1;
            }
        }
        if file != 8 {
            return None;
        }
    }
    Some((king?, piece?, black?))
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

/// A geometric half-board direction, without method state or rule priority.
#[derive(Clone, Copy, Debug, PartialEq, Eq, Hash, PartialOrd, Ord)]
pub enum Axis {
    Rank,
    File,
}

/// Depth and north-facing frame when the piece line strictly separates kings.
pub fn half_board_cage(king: u8, piece: u8, black: u8, axis: Axis) -> Option<(i32, usize)> {
    let orientations = match axis {
        Axis::Rank => [0, 1],
        Axis::File => [2, 3],
    };
    orientations.into_iter().find_map(|orientation| {
        let k = rank_of(north_frame(orientation, king));
        let p = rank_of(north_frame(orientation, piece));
        let b = rank_of(north_frame(orientation, black));
        (k < p && p < b).then_some((7 - p, orientation))
    })
}

/// Whether a square is one of the four corners.
pub fn is_corner(square: u8) -> bool {
    matches!(file_of(square), 0 | 7) && matches!(rank_of(square), 0 | 7)
}

/// Whether a square lies on a board-edge line occupied by neither king.
pub fn empty_edge_line(square: u8, king: u8, black: u8) -> bool {
    [0, 7].into_iter().any(|edge| {
        (file_of(square) == edge && file_of(king) != edge && file_of(black) != edge)
            || (rank_of(square) == edge && rank_of(king) != edge && rank_of(black) != edge)
    })
}
