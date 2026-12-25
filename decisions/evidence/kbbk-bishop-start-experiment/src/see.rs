//! What a player can see on the board. There is no list of special squares.
use crate::board::Move;
use kbbk::position::{Position, bishop_attacks, bit, king_attacks};

/// The two long diagonals and the four central squares.
pub const LONG: u64 = 0x8142_2418_1824_4281;
pub const CENTRE: u64 = 0x0000_0018_1800_0000;

pub fn on(set: u64, s: u8) -> bool {
    set & bit(s) != 0
}

pub fn squares(set: u64) -> impl Iterator<Item = u8> {
    (0..64).filter(move |s| set >> s & 1 != 0)
}

pub fn beside(a: u8, b: u8) -> bool {
    on(king_attacks(a), b)
}

fn apart(a: u8, b: u8) -> (i32, i32) {
    ((a % 8).abs_diff(b % 8) as i32, (a / 8).abs_diff(b / 8) as i32)
}

/// Files plus ranks: the distance the method document uses.
pub fn distance(a: u8, b: u8) -> i32 {
    let (x, y) = apart(a, b);
    x + y
}

pub fn king_steps(a: u8, b: u8) -> i32 {
    let (x, y) = apart(a, b);
    x.max(y)
}

/// Distance in a straight line, as the eye sees it, squared.
pub fn by_eye(a: u8, b: u8) -> i32 {
    let (x, y) = apart(a, b);
    x * x + y * y
}

/// A square of the far pair of Black's triangle: one of the two central squares
/// farthest from Black. There is no far pair with Black on a long diagonal.
pub fn far_pair(bk: u8, s: u8) -> bool {
    let farther = squares(CENTRE).filter(|&c| by_eye(c, bk) > by_eye(s, bk)).count();
    on(CENTRE, s) && !on(LONG, bk) && farther < 2
}

/// Distance from the middle point of the board by eye.
pub fn from_middle(s: u8) -> i32 {
    let (x, y) = (2 * i32::from(s % 8) - 7, 2 * i32::from(s / 8) - 7);
    x * x + y * y
}

/// Files plus ranks to the nearest central square.
pub fn from_centre(s: u8) -> i32 {
    squares(CENTRE).map(|c| distance(s, c)).min().unwrap()
}

/// Where our king stands: on the two outer rings of the board, on the third
/// ring, or on a central square.
pub const ZONES: [&str; 3] = ["on the two outer rings", "on the third ring", "in the centre"];
pub fn zone(wk: u8) -> usize {
    match from_centre_ring(wk) {
        0 => 2,
        1 => 1,
        _ => 0,
    }
}

fn from_centre_ring(s: u8) -> i32 {
    squares(CENTRE).map(|c| king_steps(s, c)).min().unwrap()
}

/// The long diagonal of the bishop's colour.
fn diagonal(s: u8) -> u64 {
    squares(LONG).filter(|t| (t % 8 + t / 8) % 2 == (s % 8 + s / 8) % 2).fold(0, |a, t| a | bit(t))
}

/// 2 on the long diagonal of its colour, 1 on one of the two diagonals of the
/// same colour beside it, 0 elsewhere.
pub fn line(s: u8) -> i32 {
    let (f, r) = (i32::from(s % 8), i32::from(s / 8));
    let off = if (f + r) % 2 == 0 { f - r } else { f + r - 7 };
    2 - (off.abs() / 2).min(2)
}

/// The two ends of the long diagonal of the colour of s.
pub fn ends(s: u8) -> [u8; 2] {
    if (s % 8 + s / 8).is_multiple_of(2) { [0, 63] } else { [7, 56] }
}

/// The far corner of a bishop is the end of its long diagonal that is farther
/// from Black by eye; if both are equally far, both count. The value is higher
/// the nearer the square is to it.
pub fn to_far_corner(s: u8, bk: u8) -> i32 {
    let far = ends(s).map(|e| by_eye(e, bk)).into_iter().max().unwrap();
    ends(s).into_iter().filter(|&e| by_eye(e, bk) == far).map(|e| -by_eye(s, e)).max().unwrap()
}

/// "In place": on its long diagonal, our king not between it and the centre.
pub fn placed(p: &Position, s: u8) -> bool {
    on(CENTRE, s) || on(LONG, s) && bishop_attacks(s, bit(p.wk)) & CENTRE & diagonal(s) & !bit(p.wk) != 0
}

pub fn both_placed(p: &Position) -> bool {
    placed(p, p.dark) && placed(p, p.light)
}

/// The empty square of its long diagonal that a bishop on s could step onto
/// next. A bishop off its long diagonal has at most one.
pub fn aims_at(q: &Position, s: u8) -> Option<u8> {
    if on(LONG, s) {
        return None;
    }
    squares(bishop_attacks(s, q.occupied()) & diagonal(s) & !q.occupied()).next()
}

/// The same square if the bishop would be in place there.
pub fn entry(q: &Position, s: u8) -> Option<u8> {
    aims_at(q, s).filter(|&e| placed(q, e))
}

/// The same diagonal parallel to the long one.
fn same_line(a: u8, b: u8) -> bool {
    let off = |s: u8| {
        let (f, r) = (i32::from(s % 8), i32::from(s / 8));
        if (f + r) % 2 == 0 { (0, f - r) } else { (1, f + r - 7) }
    };
    off(a) == off(b)
}

/// The value of line() with our king: the long diagonal counts only in place;
/// a diagonal beside it only if our king does not stand on it and the bishop
/// can go on from there into place.
pub fn line_with_king(q: &Position, s: u8) -> i32 {
    match line(s) {
        2 => 2 * i32::from(placed(q, s)),
        1 => i32::from(!same_line(q.wk, s) && entry(q, s).is_some()),
        _ => 0,
    }
}

/// Black cannot attack the entry square with the next step, or our king guards it.
pub fn safe_entry(p: &Position, m: &Move) -> bool {
    entry(&m.after, m.to).is_some_and(|e| king_steps(p.bk, e) >= 3 || beside(p.wk, e))
}

/// A bishop on s looks at a central square our king neither hides nor fills.
pub fn looks_at_centre(p: &Position, s: u8) -> bool {
    bishop_attacks(s, bit(p.wk)) & CENTRE & !bit(p.wk) != 0
}
