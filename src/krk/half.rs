//! Half-board method: `docs/methods/krk-half-board-method.md#how-to-play`.
//!
//! `Play` remembers the phase, chosen axis and startup ZA1/ZB1 sequence. `allowed_moves`
//! implements phase-one B1–B4 and phase-two FR1–FR6/FF1–FF6, with optional FR0/FF0, returning every choice.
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
    ZA1,
    ZB1,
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
            Self::ZA1 => "ZA1 Corner mate: kings sharing a rank",
            Self::ZB1 => "ZB1 Corner mate: kings sharing a file",
            Self::B1 => "B1 Rook half cage now",
            Self::B2 => "B2 Enter an empty edge line",
            Self::B3 => "B3 Go to a corner",
            Self::B4 => "B4 Go to another corner",
            Self::FR0 => "FR0 Optional switch",
            Self::FF0 => "FF0 Optional switch",
            Self::FR1 => "FR1 Tighten the rook half cage",
            Self::FF1 => "FF1 Tighten the rook half cage",
            Self::FR2 => "FR2 Tightening square attacked",
            Self::FF2 => "FF2 Tightening square attacked",
            Self::FR3 => "FR3 Evade rook",
            Self::FF3 => "FF3 Evade rook",
            Self::FR4 => "FR4 Check",
            Self::FF4 => "FF4 Check",
            Self::FR5 => "FR5 King approach",
            Self::FF5 => "FF5 King approach",
            Self::FR6 => "FR6 Wait",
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

/// Complete game state. Advance it with the selected action before Black replies.
#[derive(Clone, Copy, Debug, PartialEq, Eq, Hash)]
pub struct Play {
    axis: Option<Axis>,
    quick: Option<(usize, u8)>,
    optimized: bool,
    phase: Phase,
}

#[derive(Clone, Copy, Debug, PartialEq, Eq, Hash)]
enum Phase {
    Build,
    Reduce,
}

impl Play {
    pub fn new(king: u8, rook: u8, black: u8) -> Self {
        Self {
            optimized: false,
            axis: sole_axis(king, rook, black),
            quick: quick_orientation(king, rook, black).map(|o| (o, 0)),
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
            quick: None,
            optimized: false,
            phase: if axis.is_none() {
                Phase::Build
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
                    rule: if rank_of(from_corner_frame(orientation, square_at(0, 0)))
                        == rank_of(from_corner_frame(orientation, square_at(0, 2)))
                    {
                        Rule::ZA1
                    } else {
                        Rule::ZB1
                    },
                    next_axis: None,
                })
                .collect();
        }
        if self.phase == Phase::Build {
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
        if let Some((orientation, step)) = self.quick {
            self.quick = (step < 2).then_some((orientation, step + 1));
        }
        self.axis = action.next_axis;
        self.phase = match action.rule {
            Rule::B2 | Rule::B3 | Rule::B4 => Phase::Build,
            Rule::ZA1 | Rule::ZB1 => self.phase,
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
        return prepare(king, rook, black);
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
