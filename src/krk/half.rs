//! Half-board method: `docs/methods/krk-half-board-method.md#how-to-play`.
//!
//! `Play` remembers the phase, chosen axis and direct B0-to-B1 continuation. `allowed_moves`
//! implements phase-one B0–B4 and phase-two FR1–FR6/FF1–FF6, with optional FR0/FF0, returning every choice.
//! Phase two selects the axis before its first rank/file move on the same turn.
//! Rank and file play use the same north-facing frame.

use crate::core::{
    adjacent, corner_frame, file_of, from_corner_frame, from_north_frame, legal_wtm, north_frame,
    on_board, rank_of, rook_safe, square_at, white_moves,
};

pub type Move = (u8, u8);

pub use crate::board::Axis;
use crate::board::{empty_edge_line as empty_edge, is_corner};

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Rule {
    B0,
    B1,
    B2,
    B3,
    B4,
    FR0,
    FR1,
    FR2,
    FR3,
    FR4,
    FR5,
    FR6,
    FF0,
    FF1,
    FF2,
    FF3,
    FF4,
    FF5,
    FF6,
}

impl Rule {
    pub fn label(self) -> &'static str {
        match self {
            Self::B0 => "1.0 Stalemate trap",
            Self::B1 => "1.1 Rook half cage now",
            Self::B2 => "1.2 Enter an empty edge line",
            Self::B3 => "1.3 Go to a corner",
            Self::B4 => "1.4 Go to another corner",
            Self::FR0 => "2.R0 Optional switch",
            Self::FF0 => "2.F0 Optional switch",
            Self::FR1 => "2.R1 Tighten the rook half cage",
            Self::FF1 => "2.F1 Tighten the rook half cage",
            Self::FR2 => "2.R2 Tightening square attacked",
            Self::FF2 => "2.F2 Tightening square attacked",
            Self::FR3 => "2.R3 Evade rook",
            Self::FF3 => "2.F3 Evade rook",
            Self::FR4 => "2.R4 Check",
            Self::FF4 => "2.F4 Check",
            Self::FR5 => "2.R5 King approach",
            Self::FF5 => "2.F5 King approach",
            Self::FR6 => "2.R6 Wait",
            Self::FF6 => "2.F6 Wait",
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
    optimized: bool,
    phase: Phase,
}

#[derive(Clone, Copy, Debug, PartialEq, Eq, Hash)]
enum Phase {
    Build,
    BuildFromB1,
    Reduce,
}

impl Play {
    pub fn new(king: u8, rook: u8, black: u8) -> Self {
        Self {
            optimized: false,
            axis: sole_axis(king, rook, black),
            phase: if cage(king, rook, black, Axis::Rank).is_none()
                && cage(king, rook, black, Axis::File).is_none()
            {
                Phase::Build
            } else {
                Phase::Reduce
            },
        }
    }

    /// Resume ordinary play without performing startup entry checks.
    /// None resumes at B1; Some(axis) resumes the selected phase-two direction.
    pub fn ordinary(axis: Option<Axis>) -> Self {
        Self {
            axis,
            optimized: false,
            phase: if axis.is_none() {
                Phase::BuildFromB1
            } else {
                Phase::Reduce
            },
        }
    }
    /// Include FR0/FF0 before the ordinary rules on every turn.
    pub fn optimized(king: u8, rook: u8, black: u8) -> Self {
        Self {
            optimized: true,
            ..Self::new(king, rook, black)
        }
    }
    pub fn axis(self) -> Option<Axis> {
        self.axis
    }

    pub fn moves(self, king: u8, rook: u8, black: u8) -> Vec<Action> {
        if !legal_wtm(king, rook, black) {
            return Vec::new();
        }
        if self.phase == Phase::Build
            && let Some(orientation) = stalemate_trap_orientation(king, rook, black)
        {
            let rank = rank_of(corner_frame(orientation, rook));
            let movement = (king, from_corner_frame(orientation, square_at(7, rank)));
            return actions(
                legal_moves(king, rook, black)
                    .into_iter()
                    .filter(|&m| m == movement),
                Rule::B0,
                None,
            );
        }
        if matches!(self.phase, Phase::Build | Phase::BuildFromB1) {
            return prepare(king, rook, black);
        }
        reduce_moves_policy(
            king,
            rook,
            black,
            self.axis,
            if self.optimized {
                SwitchPolicy::First
            } else {
                SwitchPolicy::Never
            },
        )
    }

    pub fn advance(&mut self, action: Action) {
        self.axis = action.next_axis;
        self.phase = match action.rule {
            Rule::B0 => Phase::BuildFromB1,
            Rule::B2 | Rule::B3 | Rule::B4 => Phase::BuildFromB1,
            _ => Phase::Reduce,
        };
    }
}

/// Cage depth and its north-facing orientation on the requested axis.
pub fn cage(king: u8, rook: u8, black: u8, axis: Axis) -> Option<(i32, usize)> {
    crate::board::half_board_cage(king, rook, black, axis)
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

pub fn stalemate_trap_shape(king: u8, rook: u8, black: u8) -> bool {
    stalemate_trap_orientation(king, rook, black).is_some()
}

fn stalemate_trap_orientation(king: u8, rook: u8, black: u8) -> Option<usize> {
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

#[derive(Clone, Copy, PartialEq, Eq)]
enum SwitchPolicy {
    Never,
    Optional,
    First,
}

/// Resume at B1 with None, or at FR1/FF1 with a selected direction.
/// Initial phase entry and direction selection belong to Play::new and Play::moves.
pub fn allowed_moves(king: u8, rook: u8, black: u8, held: Option<Axis>) -> Vec<Action> {
    allowed_moves_policy(king, rook, black, held, SwitchPolicy::Never)
}

pub fn optimized_moves(king: u8, rook: u8, black: u8, held: Option<Axis>) -> Vec<Action> {
    allowed_moves_policy(king, rook, black, held, SwitchPolicy::First)
}

/// Preserve the freely declined switches of the historical one-strip experiment.
pub fn allowed_moves_with_switches(
    king: u8,
    rook: u8,
    black: u8,
    held: Option<Axis>,
) -> Vec<Action> {
    allowed_moves_policy(king, rook, black, held, SwitchPolicy::Optional)
}

fn allowed_moves_policy(
    king: u8,
    rook: u8,
    black: u8,
    held: Option<Axis>,
    policy: SwitchPolicy,
) -> Vec<Action> {
    if !legal_wtm(king, rook, black) {
        return Vec::new();
    }
    if held.is_none() {
        return Play::ordinary(None).moves(king, rook, black);
    }
    reduce_moves_policy(king, rook, black, held, policy)
}

/// Phase two never re-enters phase one or repeats selection of a held direction.
fn reduce_moves_policy(
    king: u8,
    rook: u8,
    black: u8,
    held: Option<Axis>,
    policy: SwitchPolicy,
) -> Vec<Action> {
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
            for action in play_cage(king, rook, black, axis, depth, orientation, policy) {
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
    // B1 does not choose the axis for the next turn.
    if !cages.is_empty() {
        return actions(cages, Rule::B1, None);
    }
    // B2 requires an available unattacked move to an empty edge line.
    if !empty_edge(rook, king, black) {
        let edge_moves: Vec<_> = rook_moves
            .iter()
            .copied()
            .filter(|&(_, next_rook)| {
                empty_edge(next_rook, king, black) && !adjacent(next_rook, black)
            })
            .collect();
        if !edge_moves.is_empty() {
            return actions(edge_moves, Rule::B2, None);
        }
    }
    // B3 goes to a corner; B4 goes to another corner.
    actions(
        rook_moves
            .into_iter()
            .filter(|&(_, next_rook)| is_corner(next_rook) && !adjacent(next_rook, black)),
        if is_corner(rook) { Rule::B4 } else { Rule::B3 },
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
    policy: SwitchPolicy,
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

    if policy != SwitchPolicy::Never {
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
            .filter_map(|&(_, next_rook)| {
                cage(king, next_rook, black, other).map(|(depth, _)| depth)
            })
            .min()
        {
            let switching = actions(
                switches.into_iter().filter(|&(_, next_rook)| {
                    cage(king, next_rook, black, other).map(|(depth, _)| depth) == Some(smallest)
                }),
                if axis == Axis::Rank {
                    Rule::FR0
                } else {
                    Rule::FF0
                },
                Some(other),
            );
            if policy == SwitchPolicy::First {
                return switching;
            }
            chosen.extend(switching);
        }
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
    let edge = if file_of(black_in_frame) <= 3 { 7 } else { 0 };
    let waiting_file = if file_of(rook_in_frame) == edge {
        if edge == 0 { 1 } else { 6 }
    } else {
        edge
    };
    let movement = (king, back(square_at(waiting_file, rank_of(rook_in_frame))));
    actions(
        legal.iter().copied().filter(|&m| m == movement),
        cage_rule(axis, 6),
        Some(axis),
    )
}
