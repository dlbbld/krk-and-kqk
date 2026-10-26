//! Development method: `docs/methods/kqk-half-board-method.md#instructions`.
//! The controller owns its priorities and held axis. Chess legality and board
//! geometry are shared mechanics; no other method controller is consulted.

use super::geometry::corner_finish_squares;
use super::position::{legal_wtm, mate_moves, white_moves};
pub use crate::board::Axis;
use crate::board::{
    adjacent, corner_opposition, file_of, from_north_frame, half_board_cage, knight_distance,
    north_frame, rank_of, square_at,
};
use crate::board::{empty_edge_line as empty_edge, is_corner};

pub type Move = (u8, u8);

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Rule {
    ZA1,
    ZB1,
    ZB2,
    ZB3,
    ZB4,
    ZB5,
    ZB6,
    ZB7,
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
    FF1,
    FF2,
    FF3,
    FF4,
    FF5,
    FF6,
}

pub const RULES: [Rule; 24] = [
    Rule::ZA1,
    Rule::ZB1,
    Rule::ZB2,
    Rule::ZB3,
    Rule::ZB4,
    Rule::ZB5,
    Rule::ZB6,
    Rule::ZB7,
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
    Rule::FF1,
    Rule::FF2,
    Rule::FF3,
    Rule::FF4,
    Rule::FF5,
    Rule::FF6,
];

impl Rule {
    pub fn label(self) -> &'static str {
        match self {
            Self::ZA1 => "ZA1 Corner opposition mate",
            Self::ZB1 => "ZB1 Create the final cage at once",
            Self::ZB2 => "ZB2 Prepare the queen",
            Self::ZB3 => "ZB3 Create the final cage after the queen step",
            Self::ZB4 => "ZB4 Prepare with the king",
            Self::ZB5 => "ZB5 Create the final cage after the king step",
            Self::ZB6 => "ZB6 Reach the support mating square",
            Self::ZB7 => "ZB7 Mate",
            Self::B1 => "B1 Half cage now",
            Self::B2 => "B2 Enter an empty edge line",
            Self::B3 => "B3 Go to a corner",
            Self::B4 => "B4 Go to another corner",
            Self::FR1 => "FR1 Tighten the half cage",
            Self::FR2 => "FR2 Half-cage tightening square attacked",
            Self::FR3 => "FR3 Diagonal check",
            Self::FR4 => "FR4 Straight check",
            Self::FR5 => "FR5 King approach",
            Self::FR6 => "FR6 Wait",
            Self::FF1 => "FF1 Tighten the half cage",
            Self::FF2 => "FF2 Half-cage tightening square attacked",
            Self::FF3 => "FF3 Diagonal check",
            Self::FF4 => "FF4 Straight check",
            Self::FF5 => "FF5 King approach",
            Self::FF6 => "FF6 Wait",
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
    Start,
    Ordinary,
    /// B1 proceeds to phase two after Black replies; select the axis before its first move.
    AfterBuild,
    /// After ZB2: ZB3, otherwise ZB4.
    PrepareCorner {
        corner: u8,
    },
    /// After ZB4: ZB5.
    AfterKingStep {
        corner: u8,
    },
    Finish {
        corner: u8,
        rank: bool,
    },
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
        Self {
            phase: if corner_opposition(king, black) || corner_knight(queen, black) {
                Phase::Start
            } else {
                Phase::Ordinary
            },
            axis: match (rank, file) {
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
        match self.phase {
            Phase::Start => {
                if corner_opposition(king, black) || corner_knight(queen, black) {
                    return start_corner(king, queen, black);
                }
            }
            Phase::PrepareCorner { corner } => {
                return prepare_corner(king, queen, black, corner);
            }
            Phase::AfterKingStep { corner } => {
                return create_final_cage(king, queen, black, corner, Rule::ZB5);
            }
            Phase::Finish { corner, rank } => {
                return finish_corner(king, queen, black, corner, rank);
            }
            _ => {}
        }
        allowed_moves(king, queen, black, self.axis)
    }

    pub fn advance(&mut self, action: Action) {
        self.axis = action.next_axis;
        self.phase = action.next_phase;
    }
}

pub fn cage(king: u8, queen: u8, black: u8, axis: Axis) -> Option<(i32, usize)> {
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
        return if held.is_none() {
            prepare(king, queen, black, &legal)
        } else {
            Vec::new()
        };
    }
    let mut result = Vec::new();
    for axis in held.map_or(axes, |axis| vec![axis]) {
        if let Some((depth, orientation)) = cage(king, queen, black, axis) {
            result.extend(play_cage(
                king,
                queen,
                black,
                axis,
                depth,
                orientation,
                &legal,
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
        .filter(|&(_, q)| {
            (!adjacent(q, black) || adjacent(q, king))
                && !corner_knight(q, black)
                && ![0, 7, 56, 63]
                    .into_iter()
                    .any(|c| adjacent(black, c) && knight_distance(q, c))
        })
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
        _ => unreachable!("unknown half-board rule"),
    }
}

fn play_cage(
    king: u8,
    queen: u8,
    black: u8,
    axis: Axis,
    depth: i32,
    orientation: usize,
    legal: &[Move],
) -> Vec<Action> {
    let tightening: Vec<_> = legal
        .iter()
        .copied()
        .filter(|&(k, q)| {
            k == king
                && !adjacent(q, black)
                && !corner_knight(q, black)
                && cage(king, q, black, axis).is_some_and(|c| c.0 < depth)
        })
        .collect();
    if let Some(minimum) = tightening
        .iter()
        .filter_map(|&(_, q)| cage(king, q, black, axis).map(|c| c.0))
        .min()
    {
        return actions(
            tightening
                .into_iter()
                .filter(|&(_, q)| cage(king, q, black, axis).map(|c| c.0) == Some(minimum)),
            rule(axis, 1),
            Some(axis),
        );
    }
    let (k, q, b) = (
        north_frame(orientation, king),
        north_frame(orientation, queen),
        north_frame(orientation, black),
    );
    let back = |s| from_north_frame(orientation, s);
    let far = if file_of(b) <= 3 { 7 } else { 0 };
    let along_end = (king, back(square_at(far, rank_of(q))));
    let advance_attacked =
        rank_of(q) + 1 < rank_of(b) && adjacent(square_at(file_of(q), rank_of(q) + 1), b);
    let opposition = file_of(k) == file_of(b) && rank_of(b) - rank_of(k) == 2;
    let target = square_at(
        file_of(b) + if file_of(b) <= 3 { 1 } else { -1 },
        rank_of(q) - 1,
    );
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
        (2, advance_attacked, along_end),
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
        (5, k != target, approach),
        (6, true, (king, back(square_at(waiting_file, rank_of(q))))),
    ];
    for (number, applies, movement) in candidates {
        if applies && legal.contains(&movement) {
            return actions([movement], rule(axis, number), Some(axis));
        }
    }
    Vec::new()
}

fn corner_knight(queen: u8, black: u8) -> bool {
    is_corner(black) && knight_distance(queen, black)
}

/// Reflect corner-relative coordinates, without borrowing another controller.
fn from_corner(corner: u8, x: i32, y: i32) -> u8 {
    square_at(
        file_of(corner) + if file_of(corner) == 0 { x } else { -x },
        rank_of(corner) + if rank_of(corner) == 0 { y } else { -y },
    )
}

fn outside_corner_rectangle(king: u8, queen: u8, corner: u8) -> bool {
    (file_of(king) - file_of(queen)) * (file_of(corner) - file_of(queen)) < 0
        || (rank_of(king) - rank_of(queen)) * (rank_of(corner) - rank_of(queen)) < 0
}

/// The final corner rectangle, independent of the ordinary half-board cages.
fn final_corner_cage(king: u8, queen: u8, black: u8, corner: u8) -> bool {
    [true, false]
        .into_iter()
        .any(|rank| corner_finish_squares(corner, rank).cage_lock_square == queen)
        && outside_corner_rectangle(king, queen, corner)
        && !outside_corner_rectangle(black, queen, corner)
        && file_of(black) != file_of(queen)
        && rank_of(black) != rank_of(queen)
}

fn create_final_cage(king: u8, queen: u8, black: u8, corner: u8, rule: Rule) -> Vec<Action> {
    let mut legal = Vec::new();
    white_moves(king, queen, black, &mut legal);
    let mut result = Vec::new();
    for rank in [true, false] {
        let destination = corner_finish_squares(corner, rank).cage_lock_square;
        if legal.contains(&(king, destination))
            && final_corner_cage(king, destination, black, corner)
        {
            let mut choice = actions([(king, destination)], rule, None);
            choice[0].next_phase = Phase::Finish { corner, rank };
            result.extend(choice);
        }
    }
    result
}

fn start_corner(king: u8, queen: u8, black: u8) -> Vec<Action> {
    let mut legal = Vec::new();
    white_moves(king, queen, black, &mut legal);
    if corner_opposition(king, black) {
        return actions(mate_moves(black, &legal), Rule::ZA1, None);
    }
    let shift = create_final_cage(king, queen, black, black, Rule::ZB1);
    if !shift.is_empty() {
        return shift;
    }
    let movement = (king, from_corner(black, 2, 2));
    let mut result = actions(
        legal.into_iter().filter(|&m| m == movement),
        Rule::ZB2,
        None,
    );
    for action in &mut result {
        action.next_phase = Phase::PrepareCorner { corner: black };
    }
    result
}

fn prepare_corner(king: u8, queen: u8, black: u8, corner: u8) -> Vec<Action> {
    let queen_moves = create_final_cage(king, queen, black, corner, Rule::ZB3);
    if !queen_moves.is_empty() {
        return queen_moves;
    }
    let mut legal = Vec::new();
    white_moves(king, queen, black, &mut legal);
    let king_moves = legal.into_iter().filter(|&(k, q)| {
        q == queen
            && ((file_of(k) == file_of(king)
                && (rank_of(k) - rank_of(queen)).abs() < (rank_of(king) - rank_of(queen)).abs())
                || (rank_of(k) == rank_of(king)
                    && (file_of(k) - file_of(queen)).abs()
                        < (file_of(king) - file_of(queen)).abs()))
    });
    let mut result = actions(king_moves, Rule::ZB4, None);
    for action in &mut result {
        action.next_phase = Phase::AfterKingStep { corner };
    }
    result
}

fn finish_corner(king: u8, queen: u8, black: u8, corner: u8, rank: bool) -> Vec<Action> {
    let squares = corner_finish_squares(corner, rank);
    let target = squares.support_mating_square;
    let mut legal = Vec::new();
    white_moves(king, queen, black, &mut legal);
    let mut result = if king == target {
        let movement = (king, squares.mating_square);
        actions(
            legal.into_iter().filter(|&m| m == movement),
            Rule::ZB7,
            None,
        )
    } else {
        let candidates: Vec<_> = legal
            .into_iter()
            .filter(|&(k, q)| k != king && q == queen && outside_corner_rectangle(k, queen, corner))
            .collect();
        let distance = |k| {
            (file_of(k) - file_of(target))
                .abs()
                .max((rank_of(k) - rank_of(target)).abs())
        };
        let Some(minimum) = candidates.iter().map(|m| distance(m.0)).min() else {
            return Vec::new();
        };
        actions(
            candidates.into_iter().filter(|m| distance(m.0) == minimum),
            Rule::ZB6,
            None,
        )
    };
    for action in &mut result {
        action.next_phase = Phase::Finish { corner, rank };
    }
    result
}
