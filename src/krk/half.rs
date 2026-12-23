//! Half-board method: `docs/methods/krk-half-board-method.md#playing-instructions`.
//!
//! `Play` remembers the phase, the chosen axis and the step of the phase-zero mate.
//! `allowed_moves` implements phase-one B1â€“B4 and phase-two rules 1â€“7.
//! FR0/FF0 are the experimental rank/file switch, not part of the written instructions.
//! Core play remembers the edge-push reply and the pending refusal mate.
//! Phase two selects the axis before its first rank/file move on the same turn.
//! Rank and file play use the same north-facing frame.

use crate::core::{
    adjacent, corner_frame, file_of, from_corner_frame, from_north_frame, legal_wtm, north_frame,
    on_board, rank_of, rook_safe, square_at, white_moves,
};

use crate::board::is_corner;

pub type Move = (u8, u8);

/// A geometric half-board direction, without method state or rule priority.
#[derive(Clone, Copy, Debug, PartialEq, Eq, Hash, PartialOrd, Ord)]
pub enum Axis {
    Rank,
    File,
}

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Rule {
    TrapStep,
    TrapWait,
    TrapMate,
    TrapStepF,
    TrapWaitF,
    TrapMateF,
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
    PushR,
    PushF,
    WaitR,
    WaitF,
    MateR,
    MateF,
}

impl Rule {
    pub fn label(self) -> &'static str {
        match self {
            Self::TrapStep => "0.2(1) Prepare rook waiting move",
            Self::TrapWait => "0.2(2) Rook waiting move",
            Self::TrapMate => "0.2(3) File mate",
            Self::TrapStepF => "0.1(1) Prepare rook waiting move",
            Self::TrapWaitF => "0.1(2) Rook waiting move",
            Self::TrapMateF => "0.1(3) Rank mate",
            Self::B1 => "1.1 Half cage now",
            Self::B2 => "1.2 Reach the edge",
            Self::B3 => "1.3 Go to a corner",
            Self::B4 => "1.4 Go to another corner",
            Self::FR0 => "2.R0 Switch to file play",
            Self::FF0 => "2.F0 Switch to rank play",
            Self::FR1 => "2.R1 Tighten the rank cage",
            Self::FF1 => "2.F1 Tighten the file cage",
            Self::FR2 => "2.R2 Tightening square attacked",
            Self::FF2 => "2.F2 Tightening square attacked",
            Self::FR3 => "2.R3 Evade rook",
            Self::FF3 => "2.F3 Evade rook",
            Self::FR4 => "2.R4 Check in king opposition",
            Self::FF4 => "2.F4 Check in king opposition",
            Self::FR5 => "2.R6 King approach",
            Self::FF5 => "2.F6 King approach",
            Self::FR6 => "2.R7 Rook waiting move",
            Self::FF6 => "2.F7 Rook waiting move",
            Self::PushR => "2.R5 Check with mate trap",
            Self::PushF => "2.F5 Check with mate trap",
            Self::WaitR => "2.R5(1) Rook waiting move",
            Self::WaitF => "2.F5(1) Rook waiting move",
            Self::MateR => "2.R5(2) File mate",
            Self::MateF => "2.F5(2) Rank mate",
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
    Trap,
    TrapWait,
    TrapMate,
    Build,
    Reduce,
    PushReply,
    PushFinish,
}

impl Play {
    pub fn new(king: u8, rook: u8, black: u8) -> Self {
        if trap_moves(king, rook, black, Phase::Trap, false).is_empty() {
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
        } else {
            // Phase zero comes first, whether or not a half cage exists.
            Self {
                optimized: false,
                axis: None,
                phase: Phase::Trap,
            }
        }
    }

    /// Resume ordinary play without performing startup entry checks.
    /// None resumes at B1; Some(axis) resumes the selected phase-two direction.
    pub fn ordinary(axis: Option<Axis>) -> Self {
        Self {
            axis,
            optimized: false,
            phase: if axis.is_none() {
                Phase::Build
            } else {
                Phase::Reduce
            },
        }
    }
    /// Experiment, not in the written instructions: FR0/FF0 before the ordinary rules on every turn.
    pub fn optimized(king: u8, rook: u8, black: u8) -> Self {
        Self {
            optimized: true,
            ..Self::new(king, rook, black)
        }
    }
    pub fn axis(self) -> Option<Axis> {
        self.axis
    }
    /// The phase-zero mate is in progress.
    pub fn in_phase_zero(self) -> bool {
        matches!(self.phase, Phase::Trap | Phase::TrapWait | Phase::TrapMate)
    }

    pub fn moves(self, king: u8, rook: u8, black: u8) -> Vec<Action> {
        if !legal_wtm(king, rook, black) {
            return Vec::new();
        }
        if matches!(self.phase, Phase::PushReply | Phase::PushFinish) {
            let axis = self.axis.expect("edge push retains its direction");
            if self.phase == Phase::PushFinish || cage(king, rook, black, axis).is_none() {
                return refusal_moves(king, rook, black, axis, self.phase == Phase::PushFinish);
            }
            // Retreat: resume the same direction on the existing reduced cage.
        }
        if self.in_phase_zero() {
            return trap_moves(king, rook, black, self.phase, self.optimized);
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
        self.axis = action.next_axis;
        self.phase = match action.rule {
            Rule::PushR | Rule::PushF => Phase::PushReply,
            Rule::WaitR | Rule::WaitF => Phase::PushFinish,
            Rule::TrapStep | Rule::TrapStepF => Phase::TrapWait,
            Rule::TrapWait | Rule::TrapWaitF => Phase::TrapMate,
            Rule::B2 | Rule::B3 | Rule::B4 => Phase::Build,
            _ => Phase::Reduce,
        };
    }
}

/// Internal open-side depth and north-facing orientation on the requested axis.
/// The written KRK half-board depth includes the rook line and is this value + 1.
/// Keep this shared representation for callers, including experimental variants.
pub fn cage(king: u8, rook: u8, black: u8, axis: Axis) -> Option<(i32, usize)> {
    let orientations = match axis {
        Axis::Rank => [0, 1],
        Axis::File => [2, 3],
    };
    orientations.into_iter().find_map(|orientation| {
        let k = rank_of(north_frame(orientation, king));
        let p = rank_of(north_frame(orientation, rook));
        let b = rank_of(north_frame(orientation, black));
        (k < p && p < b).then_some((7 - p, orientation))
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

/// Phase zero, 0.1/0.2 Stalemate prevention. In the corner frame Black's king starts
/// on a1, our king stands on a3 and the rook on the b-file. Step 1 moves the
/// rook to the c-file, step 2 moves it one square farther from rank 1
/// (back one square at rank 8), step 3 mates on c1. Kings sharing a rank are
/// the same shape mirrored: that case is rule 0.2, kings sharing a file is 0.1.
/// The step is remembered; the shape and the case are read from the board.
fn trap_moves(king: u8, rook: u8, black: u8, step: Phase, legacy_wait: bool) -> Vec<Action> {
    if !legal_wtm(king, rook, black) {
        return Vec::new();
    }
    let (black_square, rook_file, rank_rule, file_rule) = match step {
        Phase::Trap => (square_at(0, 0), 1, Rule::TrapStep, Rule::TrapStepF),
        Phase::TrapWait => (square_at(1, 0), 2, Rule::TrapWait, Rule::TrapWaitF),
        Phase::TrapMate => (square_at(0, 0), 2, Rule::TrapMate, Rule::TrapMateF),
        _ => return Vec::new(),
    };
    let Some(orientation) = (0..8).find(|&o| {
        corner_frame(o, black) == black_square
            && corner_frame(o, king) == square_at(0, 2)
            && file_of(corner_frame(o, rook)) == rook_file
    }) else {
        return Vec::new();
    };
    // Our king never moves: it shares the corner's file (0.1) or rank (0.2).
    let corner = from_corner_frame(orientation, square_at(0, 0));
    let rule = if file_of(king) == file_of(corner) {
        file_rule
    } else {
        rank_rule
    };
    let rank = rank_of(corner_frame(orientation, rook));
    let targets: Vec<u8> = match step {
        Phase::Trap => vec![square_at(2, rank)],
        Phase::TrapWait if legacy_wait => (2..8)
            .filter(|&r| r != rank)
            .map(|r| square_at(2, r))
            .collect(),
        // The axis-switch experiment retains its historical waiting choices.
        Phase::TrapWait => vec![square_at(2, if rank == 7 { 6 } else { rank + 1 })],
        _ => vec![square_at(2, 0)],
    };
    let wanted: Vec<Move> = targets
        .into_iter()
        .map(|target| (king, from_corner_frame(orientation, target)))
        .collect();
    actions(
        legal_moves(king, rook, black)
            .into_iter()
            .filter(|m| wanted.contains(m)),
        rule,
        None,
    )
}

#[derive(Clone, Copy, PartialEq, Eq)]
enum SwitchPolicy {
    Never,
    Optional,
    First,
}

/// Resume at B1 with None, or at FR1/FF1 with a selected direction.
/// Phase zero, initial phase entry and direction selection belong to Play::new and Play::moves.
pub fn allowed_moves(king: u8, rook: u8, black: u8, held: Option<Axis>) -> Vec<Action> {
    allowed_moves_policy(king, rook, black, held, SwitchPolicy::Never)
}

pub fn optimized_moves(king: u8, rook: u8, black: u8, held: Option<Axis>) -> Vec<Action> {
    allowed_moves_policy(king, rook, black, held, SwitchPolicy::First)
}

/// Resume 2.R5/2.F5 Check with mate trap in the held direction: the first
/// manoeuvre move after Black's reply to the check, the second after Black's
/// reply to the first.
pub fn mate_trap_moves(
    king: u8,
    rook: u8,
    black: u8,
    axis: Axis,
    step: u8,
    optimized: bool,
) -> Vec<Action> {
    Play {
        axis: Some(axis),
        optimized,
        phase: if step == 2 {
            Phase::PushReply
        } else {
            Phase::PushFinish
        },
    }
    .moves(king, rook, black)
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
    // B2: from the interior, reach any unattacked edge square.
    let on_edge = |sq| matches!(file_of(sq), 0 | 7) || matches!(rank_of(sq), 0 | 7);
    if !on_edge(rook) {
        let edge_moves: Vec<_> = rook_moves
            .iter()
            .copied()
            .filter(|&(_, next_rook)| on_edge(next_rook) && !adjacent(next_rook, black))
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
    // The existing axis-switch variants retain their pre-edge-push choices.
    chosen.extend(if policy == SwitchPolicy::Never {
        follow_cage(king, rook, black, axis, orientation, &legal)
    } else {
        follow_cage_base(king, rook, black, axis, orientation, &legal)
    });
    chosen
}

fn follow_cage_base(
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

// Rule 2.R5/2.F5 follows tightening, evasion and opposition check.
fn follow_cage(
    king: u8,
    rook: u8,
    black: u8,
    axis: Axis,
    orientation: usize,
    legal: &[Move],
) -> Vec<Action> {
    let ordinary = follow_cage_base(king, rook, black, axis, orientation, legal);
    if !matches!(
        ordinary.first().map(|a| a.rule),
        Some(Rule::FR5 | Rule::FR6 | Rule::FF5 | Rule::FF6)
    ) {
        return ordinary;
    }
    let (k, r, b) = (
        north_frame(orientation, king),
        north_frame(orientation, rook),
        north_frame(orientation, black),
    );
    let flank = (file_of(k) == 2 && file_of(b) <= 1) || (file_of(k) == 5 && file_of(b) >= 6);
    if rank_of(b) == 7 || !flank || rank_of(b) != rank_of(k) + 2 || rank_of(r) + 1 != rank_of(b) {
        return ordinary;
    }
    let movement = (
        king,
        from_north_frame(orientation, square_at(file_of(r), rank_of(b))),
    );
    let checking = actions(
        legal.iter().copied().filter(|&m| m == movement),
        if axis == Axis::Rank {
            Rule::PushR
        } else {
            Rule::PushF
        },
        Some(axis),
    );
    assert_eq!(
        checking.len(),
        1,
        "edge-push condition must supply its exact move"
    );
    checking
}

// Refusal is an explicit two-move routine. No general mating solver/fallback.
fn refusal_moves(king: u8, rook: u8, black: u8, axis: Axis, finish: bool) -> Vec<Action> {
    let orientations: &[usize] = if axis == Axis::Rank { &[0, 1] } else { &[2, 3] };
    let Some(&o) = orientations
        .iter()
        .find(|&&o| rank_of(north_frame(o, king)) < rank_of(north_frame(o, rook)))
    else {
        return Vec::new();
    };
    let (k, r, b) = (
        north_frame(o, king),
        north_frame(o, rook),
        north_frame(o, black),
    );
    let flank = (file_of(k) == 2 && file_of(b) == 0) || (file_of(k) == 5 && file_of(b) == 7);
    if !flank
        || rank_of(r) != rank_of(k) + 2
        || rank_of(b) != rank_of(k) + if finish { 0 } else { 1 }
    {
        return Vec::new(); // No fallback outside the prescribed refusal geometry.
    }
    let target_file = if finish {
        file_of(b)
    } else {
        let far = if file_of(b) == 0 { 7 } else { 0 };
        if file_of(r) == far {
            if far == 0 { 1 } else { 6 }
        } else {
            far
        }
    };
    let movement = (
        king,
        from_north_frame(o, square_at(target_file, rank_of(r))),
    );
    let rule = match (axis, finish) {
        (Axis::Rank, false) => Rule::WaitR,
        (Axis::File, false) => Rule::WaitF,
        (Axis::Rank, true) => Rule::MateR,
        (Axis::File, true) => Rule::MateF,
    };
    actions(
        legal_moves(king, rook, black)
            .into_iter()
            .filter(|&m| m == movement),
        rule,
        Some(axis),
    )
}
