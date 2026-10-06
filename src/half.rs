//! Half-board method: `docs/krk-half-board-method.md#how-to-play`.
//!
//! `Play` remembers the chosen axis and the startup Q1 sequence. `allowed_moves`
//! implements P1–P3 and CR1–CR6/CF1–CF6, returning every permitted choice.
//! Rank and file play use the same north-facing frame.

use crate::core::{
    adjacent, corner_frame, file_of, from_corner_frame, from_north_frame, legal_wtm, north_frame,
    on_board, rank_of, rook_safe, square_at, white_moves,
};

pub type Move = (u8, u8);

#[derive(Clone, Copy, Debug, PartialEq, Eq, Hash, PartialOrd, Ord)]
pub enum Axis {
    Rank,
    File,
}

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Rule {
    Q1,
    P1,
    P2,
    P3,
    CR1,
    CR2,
    CR3,
    CR4,
    CR5,
    CR6,
    CF1,
    CF2,
    CF3,
    CF4,
    CF5,
    CF6,
}

impl Rule {
    pub fn label(self) -> &'static str {
        match self {
            Self::Q1 => "Q1 Corner mate",
            Self::P1 => "P1 Enter an edge line",
            Self::P2 => "P2 Go to a corner",
            Self::P3 => "P3 Cage now",
            Self::CR1 => "CR1 Tighten cage",
            Self::CF1 => "CF1 Tighten cage",
            Self::CR2 => "CR2 Tighten cage square attacked",
            Self::CF2 => "CF2 Tighten cage square attacked",
            Self::CR3 => "CR3 Evade rook",
            Self::CF3 => "CF3 Evade rook",
            Self::CR4 => "CR4 Check",
            Self::CF4 => "CF4 Check",
            Self::CR5 => "CR5 King approach",
            Self::CF5 => "CF5 King approach",
            Self::CR6 => "CR6 Wait",
            Self::CF6 => "CF6 Wait",
        }
    }
}

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub struct Action {
    pub movement: Move,
    pub rule: Rule,
    pub next_axis: Option<Axis>,
}

/// Complete game state. Advance it with the selected action before Black replies.
#[derive(Clone, Copy, Debug, PartialEq, Eq, Hash)]
pub struct Play {
    axis: Option<Axis>,
    quick: Option<(usize, u8)>,
}

impl Play {
    pub fn new(king: u8, rook: u8, black: u8) -> Self {
        Self {
            axis: sole_axis(king, rook, black),
            quick: quick_orientation(king, rook, black).map(|o| (o, 0)),
        }
    }

    /// Start ordinary play on a stated axis, without performing the startup check.
    pub fn ordinary(axis: Option<Axis>) -> Self {
        Self { axis, quick: None }
    }
    pub fn axis(self) -> Option<Axis> {
        self.axis
    }
    pub fn quick_active(self) -> bool {
        self.quick.is_some()
    }

    pub fn moves(self, king: u8, rook: u8, black: u8) -> Vec<Action> {
        if !legal_wtm(king, rook, black) {
            return Vec::new();
        }
        if let Some((orientation, step)) = self.quick {
            return quick_move(king, rook, black, orientation, step)
                .into_iter()
                .map(|movement| Action {
                    movement,
                    rule: Rule::Q1,
                    next_axis: None,
                })
                .collect();
        }
        allowed_moves(king, rook, black, self.axis)
    }

    pub fn advance(&mut self, action: Action) {
        if let Some((orientation, step)) = self.quick {
            self.quick = (step < 2).then_some((orientation, step + 1));
        }
        self.axis = action.next_axis;
    }
}

/// Cage depth and its north-facing orientation on the requested axis.
pub fn cage(king: u8, rook: u8, black: u8, axis: Axis) -> Option<(i32, usize)> {
    let orientations = match axis {
        Axis::Rank => [0, 1],
        Axis::File => [2, 3],
    };
    orientations.into_iter().find_map(|orientation| {
        let (king_in_frame, rook_in_frame, black_in_frame) = (
            north_frame(orientation, king),
            north_frame(orientation, rook),
            north_frame(orientation, black),
        );
        (rank_of(king_in_frame) < rank_of(rook_in_frame)
            && rank_of(rook_in_frame) < rank_of(black_in_frame))
        .then_some((7 - rank_of(rook_in_frame), orientation))
    })
}

fn sole_axis(king: u8, rook: u8, black: u8) -> Option<Axis> {
    match (
        cage(king, rook, black, Axis::Rank),
        cage(king, rook, black, Axis::File),
    ) {
        (Some(_), None) => Some(Axis::Rank),
        (None, Some(_)) => Some(Axis::File),
        _ => None,
    }
}

pub fn quick_shape(king: u8, rook: u8, black: u8) -> bool {
    quick_orientation(king, rook, black).is_some()
}

fn quick_orientation(king: u8, rook: u8, black: u8) -> Option<usize> {
    if !legal_wtm(king, rook, black) {
        return None;
    }
    (0..8).find(|&o| {
        let (king_in_frame, rook_in_frame, black_in_frame) = (
            corner_frame(o, king),
            corner_frame(o, rook),
            corner_frame(o, black),
        );
        black_in_frame == square_at(0, 0)
            && king_in_frame == square_at(0, 2)
            && file_of(rook_in_frame) == 1
    })
}

fn quick_move(king: u8, rook: u8, black: u8, orientation: usize, step: u8) -> Option<Move> {
    let rank = rank_of(corner_frame(orientation, rook));
    let target = match step {
        0 => square_at(2, rank),
        1 => square_at(2, if rank < 7 { rank + 1 } else { rank - 1 }),
        2 => square_at(2, 0),
        _ => return None,
    };
    let movement = (king, from_corner_frame(orientation, target));
    legal_moves(king, rook, black)
        .contains(&movement)
        .then_some(movement)
}

pub fn allowed_moves(king: u8, rook: u8, black: u8, held: Option<Axis>) -> Vec<Action> {
    if !legal_wtm(king, rook, black) {
        return Vec::new();
    }
    let rank = cage(king, rook, black, Axis::Rank);
    let file = cage(king, rook, black, Axis::File);
    if rank.is_none() && file.is_none() {
        return prepare(king, rook, black);
    }
    let axes: Vec<_> = match held {
        Some(axis) => vec![axis],
        None => [Axis::Rank, Axis::File]
            .into_iter()
            .filter(|&axis| cage(king, rook, black, axis).is_some())
            .collect(),
    };
    let mut actions = Vec::new();
    for axis in axes {
        if let Some((depth, orientation)) = cage(king, rook, black, axis) {
            for action in play_cage(king, rook, black, axis, depth, orientation) {
                if !actions.contains(&action) {
                    actions.push(action);
                }
            }
        }
    }
    actions
}

fn legal_moves(king: u8, rook: u8, black: u8) -> Vec<Move> {
    let mut moves = Vec::new();
    white_moves(king, rook, black, &mut moves);
    moves
}

fn is_corner(square: u8) -> bool {
    matches!(file_of(square), 0 | 7) && matches!(rank_of(square), 0 | 7)
}

fn empty_edge(square: u8, king: u8, black: u8) -> bool {
    [0, 7].into_iter().any(|edge| {
        (rank_of(square) == edge && rank_of(king) != edge && rank_of(black) != edge)
            || (file_of(square) == edge && file_of(king) != edge && file_of(black) != edge)
    })
}

fn prepare(king: u8, rook: u8, black: u8) -> Vec<Action> {
    let rook_moves: Vec<_> = legal_moves(king, rook, black)
        .into_iter()
        .filter(|&(next_king, _)| next_king == king)
        .collect();
    let safe: Vec<_> = rook_moves
        .iter()
        .copied()
        .filter(|&(_, next_rook)| rook_safe(next_rook, black, king))
        .collect();
    let mut cages = Vec::new();
    for axis in [Axis::Rank, Axis::File] {
        let smallest = safe
            .iter()
            .filter_map(|&(_, next_rook)| {
                cage(king, next_rook, black, axis).map(|(depth, _)| depth)
            })
            .min();
        if let Some(smallest) = smallest {
            for &movement in &safe {
                if cage(king, movement.1, black, axis).map(|(depth, _)| depth) == Some(smallest)
                    && !cages.contains(&movement)
                {
                    cages.push(movement);
                }
            }
        }
    }
    // P3 does not choose the axis for the next turn.
    if !cages.is_empty() {
        return actions(cages, Rule::P3, None);
    }
    if is_corner(rook) || empty_edge(rook, king, black) {
        return actions(
            rook_moves
                .into_iter()
                .filter(|&(_, next_rook)| is_corner(next_rook) && !adjacent(next_rook, black)),
            Rule::P2,
            None,
        );
    }
    actions(
        rook_moves.into_iter().filter(|&(_, next_rook)| {
            empty_edge(next_rook, king, black) && !adjacent(next_rook, black)
        }),
        Rule::P1,
        None,
    )
}

fn actions(moves: impl IntoIterator<Item = Move>, rule: Rule, axis: Option<Axis>) -> Vec<Action> {
    moves
        .into_iter()
        .map(|movement| Action {
            movement,
            rule,
            next_axis: axis,
        })
        .collect()
}

fn cage_rule(axis: Axis, number: u8) -> Rule {
    match (axis, number) {
        (Axis::Rank, 1) => Rule::CR1,
        (Axis::File, 1) => Rule::CF1,
        (Axis::Rank, 2) => Rule::CR2,
        (Axis::File, 2) => Rule::CF2,
        (Axis::Rank, 3) => Rule::CR3,
        (Axis::File, 3) => Rule::CF3,
        (Axis::Rank, 4) => Rule::CR4,
        (Axis::File, 4) => Rule::CF4,
        (Axis::Rank, 5) => Rule::CR5,
        (Axis::File, 5) => Rule::CF5,
        (Axis::Rank, 6) => Rule::CR6,
        (Axis::File, 6) => Rule::CF6,
        _ => unreachable!("cage rules are numbered 1 through 6"),
    }
}

fn play_cage(
    king: u8,
    rook: u8,
    black: u8,
    axis: Axis,
    depth: i32,
    orientation: usize,
) -> Vec<Action> {
    let legal = legal_moves(king, rook, black);
    let rook_moves: Vec<_> = legal
        .iter()
        .copied()
        .filter(|&(next_king, _)| next_king == king)
        .collect();
    let same: Vec<_> = rook_moves
        .iter()
        .copied()
        .filter(|&(_, next_rook)| {
            !adjacent(next_rook, black)
                && cage(king, next_rook, black, axis)
                    .is_some_and(|(candidate_depth, _)| candidate_depth < depth)
        })
        .collect();
    let same_depth = same
        .iter()
        .filter_map(|&(_, next_rook)| cage(king, next_rook, black, axis).map(|(depth, _)| depth))
        .min()
        .unwrap_or(depth);
    let mut chosen = actions(
        same.into_iter().filter(|&(_, next_rook)| {
            cage(king, next_rook, black, axis).map(|(depth, _)| depth) == Some(same_depth)
        }),
        cage_rule(axis, 1),
        Some(axis),
    );

    let other = match axis {
        Axis::Rank => Axis::File,
        Axis::File => Axis::Rank,
    };
    let other_depth = cage(king, rook, black, other).map(|(depth, _)| depth);
    let switches: Vec<_> = rook_moves
        .iter()
        .copied()
        .filter(|&(_, next_rook)| {
            rook_safe(next_rook, black, king)
                && cage(king, next_rook, black, other).is_some_and(|(depth, _)| {
                    depth < same_depth && other_depth.is_none_or(|current| depth < current)
                })
        })
        .collect();
    if let Some(smallest) = switches
        .iter()
        .filter_map(|&(_, next_rook)| cage(king, next_rook, black, other).map(|(depth, _)| depth))
        .min()
    {
        chosen.extend(actions(
            switches.into_iter().filter(|&(_, next_rook)| {
                cage(king, next_rook, black, other).map(|(depth, _)| depth) == Some(smallest)
            }),
            cage_rule(axis, 1),
            Some(other),
        ));
    }
    // A switch stays optional even when same-axis tightening is impossible.
    if chosen.iter().any(|action| action.next_axis == Some(axis)) {
        return chosen;
    }
    chosen.extend(follow_cage(king, rook, black, axis, orientation, &legal));
    chosen
}

fn follow_cage(
    king: u8,
    rook: u8,
    black: u8,
    axis: Axis,
    orientation: usize,
    legal: &[Move],
) -> Vec<Action> {
    let (king_in_frame, rook_in_frame, black_in_frame) = (
        north_frame(orientation, king),
        north_frame(orientation, rook),
        north_frame(orientation, black),
    );
    let back = |square| from_north_frame(orientation, square);
    let along: Vec<_> = legal
        .iter()
        .copied()
        .filter(|&(next_king, next_rook)| {
            next_king == king
                && rank_of(north_frame(orientation, next_rook)) == rank_of(rook_in_frame)
        })
        .collect();
    let far_end = if file_of(black_in_frame) <= 3 { 7 } else { 0 };
    let advance = square_at(file_of(rook_in_frame), rank_of(rook_in_frame) + 1);
    let advance_tightens = on_board(file_of(rook_in_frame), rank_of(rook_in_frame) + 1)
        && rank_of(rook_in_frame) + 1 < rank_of(black_in_frame)
        && advance != king_in_frame
        && advance != black_in_frame;
    if advance_tightens && adjacent(advance, black_in_frame) {
        return actions(
            along
                .into_iter()
                .filter(|&(_, next_rook)| file_of(north_frame(orientation, next_rook)) == far_end),
            cage_rule(axis, 2),
            Some(axis),
        );
    }
    if adjacent(rook_in_frame, black_in_frame) {
        return actions(
            along
                .into_iter()
                .filter(|&(_, next_rook)| file_of(north_frame(orientation, next_rook)) == far_end),
            cage_rule(axis, 3),
            Some(axis),
        );
    }
    if file_of(king_in_frame) == file_of(black_in_frame)
        && rank_of(black_in_frame) - rank_of(king_in_frame) == 2
        && rank_of(king_in_frame) < rank_of(rook_in_frame)
        && rank_of(rook_in_frame) < rank_of(black_in_frame)
    {
        let movement = (
            king,
            back(square_at(file_of(rook_in_frame), rank_of(black_in_frame))),
        );
        return actions(
            legal.iter().copied().filter(|&m| m == movement),
            cage_rule(axis, 4),
            Some(axis),
        );
    }
    let target = square_at(
        file_of(black_in_frame) + if file_of(black_in_frame) <= 3 { 1 } else { -1 },
        rank_of(rook_in_frame) - 1,
    );
    if king_in_frame != target {
        let step = square_at(
            file_of(king_in_frame) + (file_of(target) - file_of(king_in_frame)).signum(),
            rank_of(king_in_frame) + (rank_of(target) - rank_of(king_in_frame)).signum(),
        );
        let movement = (back(step), rook);
        return actions(
            legal.iter().copied().filter(|&m| m == movement),
            cage_rule(axis, 5),
            Some(axis),
        );
    }
    let king_between = (file_of(rook_in_frame) < file_of(king_in_frame)
        && file_of(king_in_frame) < file_of(black_in_frame))
        || (file_of(black_in_frame) < file_of(king_in_frame)
            && file_of(king_in_frame) < file_of(rook_in_frame));
    let waiting: Vec<_> = along
        .into_iter()
        .filter(|&(_, next_rook)| {
            !king_between
                || (file_of(north_frame(orientation, next_rook)) - file_of(black_in_frame)).signum()
                    == (file_of(rook_in_frame) - file_of(black_in_frame)).signum()
        })
        .collect();
    let farthest = waiting
        .iter()
        .map(|&(_, next_rook)| {
            (file_of(north_frame(orientation, next_rook)) - file_of(black_in_frame)).abs()
        })
        .max();
    actions(
        waiting.into_iter().filter(|&(_, next_rook)| {
            Some((file_of(north_frame(orientation, next_rook)) - file_of(black_in_frame)).abs())
                == farthest
        }),
        cage_rule(axis, 6),
        Some(axis),
    )
}
