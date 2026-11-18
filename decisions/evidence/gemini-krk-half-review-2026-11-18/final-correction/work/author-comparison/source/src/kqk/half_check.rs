//! EXPERIMENT (2026-11-01, not adopted): the KQK half-board method with
//! Daniel's check push ideas added to phase two. Phase one is unchanged.
//! Switches in KQK_CHECK (letters, default "P"):
//!   P  2.R7/2.F7 check push: queen two files from Black onto Black's rank,
//!      when the squares Black could step back to are all covered;
//!   K  2.R1/2.F1 tightening prefers squares at knight distance from Black;
//!   W  2.R8/2.F8 queen to knight distance along its line, before king approach;
//!   w  2.R8/2.F8 the same queen move, but only in place of the 2.R6/2.F6 wait;
//!   F  with W or w: only when every Black reply then allows a check push
//!      or leaves the next rank (a look-ahead test, not yet a player rule);
//!   G  with W: the board pattern behind F (see pattern());
//!   O  2.R5/2.F5 king approach aims at the opposition square instead.
//! The controller owns its priorities and held axis. Chess legality and board
//! geometry are shared mechanics; no other method controller is consulted.

use super::position::{legal_wtm, queen_hits, white_moves};
pub use crate::board::Axis;
use crate::board::{
    adjacent, file_of, from_north_frame, half_board_cage, knight_distance, north_frame, rank_of,
    square_at,
};
use crate::board::{empty_edge_line as empty_edge, is_corner};

pub type Move = (u8, u8);

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Rule {
    B1,
    B2,
    B3,
    B4,
    FR1,
    FR2,
    FR3,
    FR4,
    FR5,
    FR6,
    FR7,
    FR8,
    FF1,
    FF2,
    FF3,
    FF4,
    FF5,
    FF6,
    FF7,
    FF8,
}

pub const RULES: [Rule; 20] = [
    Rule::B1,
    Rule::B2,
    Rule::B3,
    Rule::B4,
    Rule::FR1,
    Rule::FR2,
    Rule::FR3,
    Rule::FR4,
    Rule::FR5,
    Rule::FR6,
    Rule::FR7,
    Rule::FR8,
    Rule::FF1,
    Rule::FF2,
    Rule::FF3,
    Rule::FF4,
    Rule::FF5,
    Rule::FF6,
    Rule::FF7,
    Rule::FF8,
];

impl Rule {
    pub fn label(self) -> &'static str {
        match self {
            Self::B1 => "1.1 Half cage now",
            Self::B2 => "1.2 Enter an empty edge line",
            Self::B3 => "1.3 Go to a corner",
            Self::B4 => "1.4 Go to another corner",
            Self::FR1 => "2.R1 Tighten the half cage",
            Self::FR2 => "2.R2 Tightening square attacked",
            Self::FR3 => "2.R3 Diagonal check",
            Self::FR4 => "2.R4 Straight check",
            Self::FR5 => "2.R5 King approach",
            Self::FR6 => "2.R6 Wait",
            Self::FR7 => "2.R7 Check push (experiment)",
            Self::FR8 => "2.R8 Queen to knight distance (experiment)",
            Self::FF1 => "2.F1 Tighten the half cage",
            Self::FF2 => "2.F2 Tightening square attacked",
            Self::FF3 => "2.F3 Diagonal check",
            Self::FF4 => "2.F4 Straight check",
            Self::FF5 => "2.F5 King approach",
            Self::FF6 => "2.F6 Wait",
            Self::FF7 => "2.F7 Check push (experiment)",
            Self::FF8 => "2.F8 Queen to knight distance (experiment)",
        }
    }
}

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub struct Action {
    pub movement: Move,
    pub rule: Rule,
    pub next_axis: Option<Axis>,
    next_phase: Phase,
}

#[derive(Clone, Copy, Debug, PartialEq, Eq, Hash)]
enum Phase {
    /// Phase one entered with a half cage present, because the queen is a
    /// knight's move from a corner with Black's king in or next to it.
    Build,
    Ordinary,
    /// B1 proceeds to phase two after Black replies; select the axis before its first move.
    AfterBuild,
}

/// The half-board axis and the continuation of the last instruction.
#[derive(Clone, Copy, Debug, PartialEq, Eq, Hash)]
pub struct Play {
    axis: Option<Axis>,
    phase: Phase,
}

impl Play {
    pub fn new(king: u8, queen: u8, black: u8) -> Self {
        let rank = cage(king, queen, black, Axis::Rank).is_some();
        let file = cage(king, queen, black, Axis::File).is_some();
        let build = knight_trap(queen, black);
        Self {
            phase: if build { Phase::Build } else { Phase::Ordinary },
            axis: match (rank, file) {
                _ if build => None,
                (true, false) => Some(Axis::Rank),
                (false, true) => Some(Axis::File),
                _ => None,
            },
        }
    }

    pub fn ordinary(axis: Option<Axis>) -> Self {
        Self {
            axis,
            phase: Phase::Ordinary,
        }
    }
    pub fn axis(self) -> Option<Axis> {
        self.axis
    }

    pub fn moves(self, king: u8, queen: u8, black: u8) -> Vec<Action> {
        if !legal_wtm(king, queen, black) {
            return Vec::new();
        }
        if self.phase == Phase::Build {
            let mut legal = Vec::new();
            white_moves(king, queen, black, &mut legal);
            return prepare(king, queen, black, &legal);
        }
        allowed_moves(king, queen, black, self.axis)
    }

    pub fn advance(&mut self, action: Action) {
        self.axis = action.next_axis;
        self.phase = action.next_phase;
    }
}

/// A queen rank or file cage. It excludes Black's king in a corner with the
/// queen at knight distance: Black would have no legal move (stalemate).
pub fn cage(king: u8, queen: u8, black: u8, axis: Axis) -> Option<(i32, usize)> {
    if corner_knight(queen, black) {
        return None;
    }
    half_board_cage(king, queen, black, axis)
}

/// Ordinary half-board rules. Startup belongs to Play; B1 defers axis selection.
pub fn allowed_moves(king: u8, queen: u8, black: u8, held: Option<Axis>) -> Vec<Action> {
    if !legal_wtm(king, queen, black) {
        return Vec::new();
    }
    let mut legal = Vec::new();
    white_moves(king, queen, black, &mut legal);
    let axes: Vec<_> = [Axis::Rank, Axis::File]
        .into_iter()
        .filter(|&a| cage(king, queen, black, a).is_some())
        .collect();
    if axes.is_empty() {
        let Some(axis) = held else {
            return prepare(king, queen, black, &legal);
        };
        // Phase two continues although Black's reply left no queen rank or file
        // cage (Black in a corner, queen at knight distance): there is nothing to
        // tighten, so FR1/FR2 do not apply and FR3-FR6 are checked as written.
        return half_board_cage(king, queen, black, axis).map_or(
            Vec::new(),
            |(depth, orientation)| {
                play_cage(
                    king,
                    queen,
                    black,
                    axis,
                    (depth, orientation),
                    &legal,
                    false,
                )
            },
        );
    }
    let mut result = Vec::new();
    for axis in held.map_or(axes, |axis| vec![axis]) {
        if let Some((depth, orientation)) = cage(king, queen, black, axis) {
            result.extend(play_cage(
                king,
                queen,
                black,
                axis,
                (depth, orientation),
                &legal,
                true,
            ));
        }
    }
    result
}

fn actions(
    moves: impl IntoIterator<Item = Move>,
    rule: Rule,
    next_axis: Option<Axis>,
) -> Vec<Action> {
    moves
        .into_iter()
        .map(|movement| Action {
            movement,
            rule,
            next_axis,
            next_phase: if rule == Rule::B1 {
                Phase::AfterBuild
            } else {
                Phase::Ordinary
            },
        })
        .collect()
}

fn prepare(king: u8, queen: u8, black: u8, legal: &[Move]) -> Vec<Action> {
    let queens: Vec<_> = legal.iter().copied().filter(|&(k, _)| k == king).collect();
    let safe: Vec<_> = queens
        .iter()
        .copied()
        .filter(|&(_, q)| (!adjacent(q, black) || adjacent(q, king)) && !knight_trap(q, black))
        .collect();
    let mut smallest = Vec::new();
    for axis in [Axis::Rank, Axis::File] {
        if let Some(minimum) = safe
            .iter()
            .filter_map(|&(_, q)| cage(king, q, black, axis).map(|c| c.0))
            .min()
        {
            for &m in &safe {
                if cage(king, m.1, black, axis).map(|c| c.0) == Some(minimum)
                    && !smallest.contains(&m)
                {
                    smallest.push(m);
                }
            }
        }
    }
    if !smallest.is_empty() {
        return actions(smallest, Rule::B1, None);
    }
    if !empty_edge(queen, king, black) {
        let edge_moves: Vec<_> = queens
            .iter()
            .copied()
            .filter(|&(_, q)| empty_edge(q, king, black) && !adjacent(q, black))
            .collect();
        if !edge_moves.is_empty() {
            return actions(edge_moves, Rule::B2, None);
        }
    }
    actions(
        queens
            .into_iter()
            .filter(|&(_, q)| is_corner(q) && !adjacent(q, black)),
        if is_corner(queen) { Rule::B4 } else { Rule::B3 },
        None,
    )
}

fn rule(axis: Axis, number: u8) -> Rule {
    match (axis, number) {
        (Axis::Rank, 1) => Rule::FR1,
        (Axis::File, 1) => Rule::FF1,
        (Axis::Rank, 2) => Rule::FR2,
        (Axis::File, 2) => Rule::FF2,
        (Axis::Rank, 3) => Rule::FR3,
        (Axis::File, 3) => Rule::FF3,
        (Axis::Rank, 4) => Rule::FR4,
        (Axis::Rank, 5) => Rule::FR5,
        (Axis::File, 4) => Rule::FF4,
        (Axis::File, 5) => Rule::FF5,
        (Axis::Rank, 6) => Rule::FR6,
        (Axis::File, 6) => Rule::FF6,
        (Axis::Rank, 7) => Rule::FR7,
        (Axis::File, 7) => Rule::FF7,
        (Axis::Rank, 8) => Rule::FR8,
        (Axis::File, 8) => Rule::FF8,
        _ => unreachable!("unknown half-board rule"),
    }
}

fn play_cage(
    king: u8,
    queen: u8,
    black: u8,
    axis: Axis,
    (depth, orientation): (i32, usize),
    legal: &[Move],
    caged: bool,
) -> Vec<Action> {
    let tightening: Vec<_> = legal
        .iter()
        .copied()
        .filter(|&(k, q)| {
            caged
                && k == king
                && !adjacent(q, black)
                && cage(king, q, black, axis).is_some_and(|c| c.0 < depth)
        })
        .collect();
    if let Some(minimum) = tightening
        .iter()
        .filter_map(|&(_, q)| cage(king, q, black, axis).map(|c| c.0))
        .min()
    {
        let mut best: Vec<_> = tightening
            .into_iter()
            .filter(|&(_, q)| cage(king, q, black, axis).map(|c| c.0) == Some(minimum))
            .collect();
        if switch('K') && best.iter().any(|&(_, q)| knight_distance(q, black)) {
            best.retain(|&(_, q)| knight_distance(q, black));
        }
        return actions(best, rule(axis, 1), Some(axis));
    }
    let (k, q, b) = (
        north_frame(orientation, king),
        north_frame(orientation, queen),
        north_frame(orientation, black),
    );
    let back = |s| from_north_frame(orientation, s);
    let far = if file_of(b) <= 3 { 7 } else { 0 };
    // 2.R2: cross Black's file to the other square at knight distance from
    // Black on the queen's rank.
    let crossing_file = 2 * file_of(b) - file_of(q);
    let crossing = (king, back(square_at(crossing_file.clamp(0, 7), rank_of(q))));
    let crossing_applies = (file_of(b) - file_of(q)).abs() == 1;
    // 2.R6: with Black's file between the queen's and our king's files, or our
    // king's file between the queen's and Black's files, move the queen to the
    // file next to Black's, on our king's side; not to a square a knight's
    // move from a corner when Black is in or next to that corner.
    let between = |a: i32, m: i32, c: i32| a.min(c) < m && m < a.max(c);
    let toward_king = (file_of(k) - file_of(b)).signum();
    let close_square = square_at(file_of(b) + toward_king, rank_of(q));
    // If the square next to Black's file is a knight's move from a corner with
    // Black in or next to that corner, go one file further instead.
    let further_file = file_of(b) + 2 * toward_king;
    let wait_square = if knight_trap(close_square, b) {
        (0..8)
            .contains(&further_file)
            .then(|| square_at(further_file, rank_of(q)))
    } else {
        Some(close_square)
    };
    let close_wait_applies = (between(file_of(q), file_of(b), file_of(k))
        || between(file_of(q), file_of(k), file_of(b)))
        && wait_square.is_some_and(|s| s != q);
    let advance_attacked =
        rank_of(q) + 1 < rank_of(b) && adjacent(square_at(file_of(q), rank_of(q) + 1), b);
    let opposition = file_of(k) == file_of(b) && rank_of(b) - rank_of(k) == 2;
    let target = if switch('O') {
        square_at(file_of(b), rank_of(q) - 1)
    } else {
        square_at(
            file_of(b) + if file_of(b) <= 3 { 1 } else { -1 },
            rank_of(q) - 1,
        )
    };
    let approach = (
        back(square_at(
            file_of(k) + (file_of(target) - file_of(k)).signum(),
            rank_of(k) + (rank_of(target) - rank_of(k)).signum(),
        )),
        queen,
    );
    let waiting_file = if file_of(q) == far {
        if far == 0 { 1 } else { 6 }
    } else {
        far
    };
    let special_check = opposition
        && [0, 7, 56, 63].into_iter().any(|c| {
            (file_of(b) - file_of(c)).abs() + (rank_of(b) - rank_of(c)).abs() == 1
                && (file_of(q) - file_of(c)).abs() == (rank_of(q) - rank_of(c)).abs()
        });
    let checking_file = if special_check {
        file_of(q) + (file_of(q) - file_of(b)).signum()
    } else {
        file_of(q)
    };
    let candidates = [
        (2, caged && advance_attacked && crossing_applies, crossing),
        (
            3,
            special_check,
            (king, back(square_at(checking_file, rank_of(b)))),
        ),
        (
            4,
            opposition,
            (king, back(square_at(file_of(q), rank_of(b)))),
        ),
        // The king approach square is defined only when Black is on the rank
        // next to the queen's rank.
        (5, k != target && rank_of(b) == rank_of(q) + 1, approach),
        (
            6,
            close_wait_applies,
            (king, back(wait_square.unwrap_or(q))),
        ),
        (6, true, (king, back(square_at(waiting_file, rank_of(q))))),
    ];
    let next_rank = rank_of(b) == rank_of(q) + 1;
    // 2.R7 check push: the queen goes onto Black's rank two files from Black.
    // Every square next to Black on the queen's current rank must then be
    // covered by the queen or guarded by our king.
    let push: Vec<Move> = if switch('P') && next_rank {
        [-2, 2]
            .into_iter()
            .map(|d| file_of(b) + d)
            .filter(|f| (0..8).contains(f))
            .map(|f| square_at(f, rank_of(b)))
            // The 1.1 corner exclusion: not a knight's move from a corner
            // with Black in or next to that corner.
            .filter(|&s| !knight_trap(s, b))
            .filter(|&s| {
                (-1..=1)
                    .map(|d| file_of(b) + d)
                    .filter(|f| (0..8).contains(f))
                    .map(|f| square_at(f, rank_of(q)))
                    .all(|t| t == k || adjacent(t, k) || queen_hits(s, t, k))
            })
            .map(|s| (king, back(s)))
            .filter(|m| legal.contains(m))
            .collect()
    } else {
        Vec::new()
    };
    // 2.R8 queen to knight distance along its rank, not next to a corner trap.
    let knight_wait: Vec<Move> =
        if (switch('W') || switch('w')) && next_rank && !knight_distance(q, b) {
            [-2, 2]
                .into_iter()
                .map(|d| file_of(b) + d)
                .filter(|f| (0..8).contains(f))
                .map(|f| square_at(f, rank_of(q)))
                .filter(|&s| !knight_trap(s, b))
                .filter(|&s| !switch('F') || forcing(k, s, b))
                .filter(|&s| !switch('G') || pattern(k, s, b))
                .map(|s| (king, back(s)))
                .filter(|m| legal.contains(m))
                .collect()
        } else {
            Vec::new()
        };
    for (number, applies, movement) in candidates {
        if number == 5 {
            if !push.is_empty() {
                return actions(push, rule(axis, 7), Some(axis));
            }
            if switch('W') && !knight_wait.is_empty() {
                return actions(knight_wait, rule(axis, 8), Some(axis));
            }
        }
        if number == 6 && switch('w') && !knight_wait.is_empty() {
            return actions(knight_wait, rule(axis, 8), Some(axis));
        }
        if applies && legal.contains(&movement) {
            return actions([movement], rule(axis, number), Some(axis));
        }
    }
    Vec::new()
}

/// The queen is a knight's move from a corner, and Black's king is in that
/// corner or at king distance one from it: phase one's extra entry and B1's
/// excluded destinations.
fn knight_trap(queen: u8, black: u8) -> bool {
    [0, 7, 56, 63]
        .into_iter()
        .any(|c| (black == c || adjacent(black, c)) && knight_distance(queen, c))
}

fn corner_knight(queen: u8, black: u8) -> bool {
    is_corner(black) && knight_distance(queen, black)
}

fn switch(letter: char) -> bool {
    static SWITCHES: std::sync::OnceLock<String> = std::sync::OnceLock::new();
    SWITCHES
        .get_or_init(|| std::env::var("KQK_CHECK").unwrap_or_else(|_| "P".into()))
        .contains(letter)
}

/// North frame: the check push squares for queen q against Black on the next
/// rank, ignoring whether the queen can reach them.
fn push_targets(k: u8, q: u8, b: u8) -> Vec<u8> {
    if rank_of(b) != rank_of(q) + 1 {
        return Vec::new();
    }
    [-2, 2]
        .into_iter()
        .map(|d| file_of(b) + d)
        .filter(|f| (0..8).contains(f))
        .map(|f| square_at(f, rank_of(b)))
        .filter(|&s| !knight_trap(s, b))
        .filter(|&s| {
            (-1..=1)
                .map(|d| file_of(b) + d)
                .filter(|f| (0..8).contains(f))
                .map(|f| square_at(f, rank_of(q)))
                .all(|t| t == k || adjacent(t, k) || queen_hits(s, t, k))
        })
        .collect()
}

/// EXPERIMENT F (look-ahead, not a player rule yet): after the queen goes to
/// s, every Black reply either leaves the next rank or allows a check push.
fn forcing(k: u8, s: u8, b: u8) -> bool {
    let replies: Vec<u8> = (0..64u8)
        .filter(|&t| adjacent(t, b) && !adjacent(t, k) && t != s && !queen_hits(s, t, k))
        .collect();
    !replies.is_empty()
        && replies.iter().all(|&t| {
            rank_of(t) > rank_of(s) + 1
                || push_targets(k, s, t)
                    .into_iter()
                    .any(|p| adjacent(p, s) && p != k)
        })
}

/// EXPERIMENT G: the board pattern found behind F. North frame, queen going
/// to s on the rank next to Black's. Either Black is on an edge file and not
/// on the far edge rank, or our king is on the rank behind the queen's rank,
/// one or two files from Black's file on the side away from s.
fn pattern(k: u8, s: u8, b: u8) -> bool {
    let away = (file_of(b) - file_of(s)).signum();
    let dx = (file_of(k) - file_of(b)) * away;
    (matches!(file_of(b), 0 | 7) && rank_of(b) < 7)
        || (rank_of(k) == rank_of(s) - 1 && (1..=2).contains(&dx))
}
