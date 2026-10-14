//! Development method: `docs/methods/kqk-half-board-method.md#instructions`.
//! The controller owns its priorities and held axis. Chess legality and board
//! geometry are shared mechanics; no other method controller is consulted.

use super::position::{black_moves, legal_wtm, queen_hits, white_moves};
pub use crate::board::Axis;
use crate::board::{
    adjacent, file_of, from_north_frame, half_board_cage, north_frame, rank_of, square_at,
};
use crate::board::{empty_edge_line as empty_edge, is_corner};

pub type Move = (u8, u8);

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Rule {
    B1,
    B2,
    B3,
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

pub const RULES: [Rule; 15] = [
    Rule::B1,
    Rule::B2,
    Rule::B3,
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
            Self::B1 => "B1 Cage now",
            Self::B2 => "B2 Enter an edge line",
            Self::B3 => "B3 Go to a corner",
            Self::FR1 => "FR1 Tighten cage",
            Self::FR2 => "FR2 Tighten cage square attacked",
            Self::FR3 => "FR3 Evade queen",
            Self::FR4 => "FR4 Check",
            Self::FR5 => "FR5 King approach",
            Self::FR6 => "FR6 Wait",
            Self::FF1 => "FF1 Tighten cage",
            Self::FF2 => "FF2 Tighten cage square attacked",
            Self::FF3 => "FF3 Evade queen",
            Self::FF4 => "FF4 Check",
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
}

/// None means preparation or the still-free S3 choice. B1 leaves selection open.
#[derive(Clone, Copy, Debug, PartialEq, Eq, Hash)]
pub struct Play {
    axis: Option<Axis>,
}

impl Play {
    pub fn new(king: u8, queen: u8, black: u8) -> Self {
        let rank = cage(king, queen, black, Axis::Rank).is_some();
        let file = cage(king, queen, black, Axis::File).is_some();
        Self {
            axis: match (rank, file) {
                (true, false) => Some(Axis::Rank),
                (false, true) => Some(Axis::File),
                _ => None,
            },
        }
    }

    pub fn ordinary(axis: Option<Axis>) -> Self {
        Self { axis }
    }
    pub fn axis(self) -> Option<Axis> {
        self.axis
    }

    pub fn moves(self, king: u8, queen: u8, black: u8) -> Vec<Action> {
        allowed_moves(king, queen, black, self.axis)
    }

    pub fn advance(&mut self, action: Action) {
        self.axis = action.next_axis;
    }
}

pub fn cage(king: u8, queen: u8, black: u8, axis: Axis) -> Option<(i32, usize)> {
    half_board_cage(king, queen, black, axis)
}

/// Every choice of the first rule supplying a nonstalemating candidate per axis.
pub fn allowed_moves(king: u8, queen: u8, black: u8, held: Option<Axis>) -> Vec<Action> {
    if !legal_wtm(king, queen, black) {
        return Vec::new();
    }
    let mut legal = Vec::new();
    white_moves(king, queen, black, &mut legal);
    // The global instruction applies before minimisation and rule selection.
    legal.retain(|&(k, q)| !stalemate(k, q, black));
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

fn stalemate(king: u8, queen: u8, black: u8) -> bool {
    if queen_hits(queen, black, king) {
        return false;
    }
    let mut replies = Vec::new();
    black_moves(king, queen, black, &mut replies);
    replies.is_empty()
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
        })
        .collect()
}

fn prepare(king: u8, queen: u8, black: u8, legal: &[Move]) -> Vec<Action> {
    let queens: Vec<_> = legal.iter().copied().filter(|&(k, _)| k == king).collect();
    let safe: Vec<_> = queens
        .iter()
        .copied()
        .filter(|&(_, q)| !adjacent(q, black) || adjacent(q, king))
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
    let to_corner = is_corner(queen) || empty_edge(queen, king, black);
    actions(
        queens.into_iter().filter(|&(_, q)| {
            !adjacent(q, black)
                && if to_corner {
                    is_corner(q)
                } else {
                    empty_edge(q, king, black)
                }
        }),
        if to_corner { Rule::B3 } else { Rule::B2 },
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
        (Axis::File, 4) => Rule::FF4,
        (Axis::Rank, 5) => Rule::FR5,
        (Axis::File, 5) => Rule::FF5,
        (Axis::Rank, 6) => Rule::FR6,
        (Axis::File, 6) => Rule::FF6,
        _ => unreachable!("half-board rules are numbered 1 through 6"),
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
    let candidates = [
        (2, advance_attacked, along_end),
        (3, adjacent(q, b), along_end),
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
