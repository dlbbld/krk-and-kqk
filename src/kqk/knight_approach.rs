//! KQK knight approach: `docs/methods/kqk-knight-approach-method.md#instructions`.
//!
//! The named rules are evaluated in instruction order. A result contains every
//! move permitted by the selected instruction.

pub use super::geometry::final_squares;
use super::geometry::{Cage, corner_finish_squares, king_steps};
use super::position::{legal_wtm, mate_moves, white_moves};
use crate::board::{
    adjacent, corner_opposition, empty_edge_line, file_of, is_corner, knight_distance, rank_of,
};

pub type Move = (u8, u8);

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Rule {
    ZA1,
    ZB1,
    M1,
    M2,
    C1,
    C2,
    C3,
    K1,
    K2,
    K3,
    F1,
    F2,
    F3,
    F4,
}

pub const RULES: [Rule; 14] = [
    Rule::ZA1,
    Rule::ZB1,
    Rule::M1,
    Rule::M2,
    Rule::C1,
    Rule::C2,
    Rule::C3,
    Rule::K1,
    Rule::K2,
    Rule::K3,
    Rule::F1,
    Rule::F2,
    Rule::F3,
    Rule::F4,
];

impl Rule {
    pub fn label(self) -> &'static str {
        match self {
            Self::ZA1 => "ZA1 Corner opposition mate",
            Self::ZB1 => "ZB1 Guarded corner mate",
            Self::M1 => "M1 Reach the support mating square",
            Self::M2 => "M2 Move to the mating square",
            Self::C1 => "C1 Build a cage",
            Self::C2 => "C2 Empty edge line",
            Self::C3 => "C3 Safe corner",
            Self::K1 => "K1 Bring the queen to knight distance",
            Self::K2 => "K2 Reposition the queen",
            Self::K3 => "K3 Create the final cage",
            Self::F1 => "F1 Corner finish",
            Self::F2 => "F2 Invert",
            Self::F3 => "F3 Follow",
            Self::F4 => "F4 King march",
        }
    }
}

#[derive(Clone, Copy, Debug, PartialEq, Eq, Hash)]
pub enum Phase {
    Quick,
    QuickKnightMate,
    BuildCage,
    ReachKnightDistance,
    /// Continue directly with K1 after K2; do not recheck phase entry.
    ContinuePreparation,
    ReachFinalCage,
    Mate,
}

#[derive(Clone, Copy, Debug, PartialEq, Eq, Hash)]
pub struct Play {
    pub phase: Phase,
}

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub struct Action {
    pub movement: Move,
    pub rule: Rule,
    next_phase: Phase,
}

impl Play {
    pub fn new(king: u8, queen: u8, black: u8) -> Self {
        Self {
            phase: if corner_opposition(king, black) {
                Phase::Quick
            } else if corner_knight_mate(king, queen, black).is_some() {
                Phase::QuickKnightMate
            } else {
                starting_phase(king, queen, black)
            },
        }
    }

    /// Every choice of the first applicable instruction in the current phase.
    pub fn moves(&self, king: u8, queen: u8, black: u8) -> Vec<Action> {
        if !legal_wtm(king, queen, black) {
            return Vec::new();
        }
        let mut legal = Vec::new();
        white_moves(king, queen, black, &mut legal);
        if self.phase == Phase::Quick {
            return actions(Rule::ZA1, mate_moves(black, &legal), Phase::Mate);
        }
        if self.phase == Phase::QuickKnightMate {
            let Some(target) = corner_knight_mate(king, queen, black) else {
                return Vec::new();
            };
            let moves = legal
                .iter()
                .copied()
                .filter(|&(k, q)| k == king && q == target)
                .collect();
            return actions(Rule::ZB1, moves, Phase::Mate);
        }
        if let Some(squares) = final_squares(king, queen, black) {
            if king == squares.support_mating_square {
                let moves = legal
                    .iter()
                    .copied()
                    .filter(|&(k, q)| k == king && q == squares.mating_square)
                    .collect();
                return actions(Rule::M2, moves, Phase::Mate);
            }
            let moves = reach_support(king, queen, black, squares.support_mating_square, &legal);
            return actions(Rule::M1, moves, Phase::Mate);
        }
        let phase = match self.phase {
            Phase::BuildCage => starting_phase(king, queen, black),
            Phase::ReachKnightDistance if knight_distance(queen, black) => Phase::ReachFinalCage,
            phase => phase,
        };
        let (rule, moves) = match phase {
            Phase::BuildCage => build_cage(king, queen, black, &legal),
            Phase::ReachKnightDistance | Phase::ContinuePreparation => {
                reach_knight_distance(king, queen, black, &legal)
            }
            Phase::ReachFinalCage => reach_final_cage(king, queen, black, &legal),
            Phase::Quick | Phase::QuickKnightMate | Phase::Mate => return Vec::new(),
        };
        let next_phase = match rule {
            Rule::C1 => Phase::ReachKnightDistance,
            Rule::K1 => Phase::ReachFinalCage,
            Rule::K2 => Phase::ContinuePreparation,
            _ => phase,
        };
        let mut choices = actions(rule, moves, next_phase);
        for action in &mut choices {
            if final_squares(action.movement.0, action.movement.1, black).is_some() {
                action.next_phase = Phase::Mate;
            }
        }
        choices
    }

    /// Remember the next phase entry or direct rule continuation after Black replies.
    pub fn advance(&mut self, action: Action) {
        self.phase = action.next_phase;
    }
}

fn corner_knight_mate(king: u8, queen: u8, black: u8) -> Option<u8> {
    if !is_corner(black) || !knight_distance(queen, black) {
        return None;
    }
    let target = corner_finish_squares(black, true).mating_square;
    adjacent(king, target).then_some(target)
}

fn starting_phase(king: u8, queen: u8, black: u8) -> Phase {
    if final_squares(king, queen, black).is_some() {
        Phase::Mate
    } else if cage_excluding_forbidden(king, queen, black).is_none() {
        Phase::BuildCage
    } else if knight_distance(queen, black) {
        Phase::ReachFinalCage
    } else {
        Phase::ReachKnightDistance
    }
}

fn actions(rule: Rule, mut moves: Vec<Move>, next_phase: Phase) -> Vec<Action> {
    moves.sort_unstable();
    moves.dedup();
    moves
        .into_iter()
        .map(|movement| Action {
            movement,
            rule,
            next_phase,
        })
        .collect()
}

/// Inspect a starting position. Use `Play` to continue a game.
pub fn rule_moves(king: u8, queen: u8, black: u8) -> (Option<Rule>, Vec<Move>) {
    let choices = Play::new(king, queen, black).moves(king, queen, black);
    (
        choices.first().map(|choice| choice.rule),
        choices.into_iter().map(|choice| choice.movement).collect(),
    )
}

fn build_cage(king: u8, queen: u8, black: u8, legal: &[Move]) -> (Rule, Vec<Move>) {
    let cages = cage_moves(king, queen, black, true, legal)
        .into_iter()
        .filter(|candidate| guarded_or_not_attacked(king, candidate.square, black))
        .collect::<Vec<_>>();
    if !cages.is_empty() {
        return (Rule::C1, destinations(king, &cages));
    }
    let empty_edge = |square| empty_edge_line(square, king, black);
    let to_corner = is_corner(queen) || empty_edge(queen);
    (
        if to_corner { Rule::C3 } else { Rule::C2 },
        legal
            .iter()
            .copied()
            .filter(|&(k, q)| {
                k == king
                    && !adjacent(q, black)
                    && if to_corner {
                        is_corner(q)
                    } else {
                        empty_edge(q)
                    }
            })
            .collect(),
    )
}

fn reach_knight_distance(king: u8, queen: u8, black: u8, legal: &[Move]) -> (Rule, Vec<Move>) {
    if cage_excluding_forbidden(king, queen, black).is_none() {
        return (Rule::K1, Vec::new());
    }
    let candidates = cage_moves(king, queen, black, false, legal);
    let knight_moves = candidates
        .iter()
        .filter(|c| knight_distance(c.square, black))
        .map(|c| (king, c.square))
        .collect::<Vec<_>>();
    if !knight_moves.is_empty() {
        return (Rule::K1, knight_moves);
    }
    if !adjacent_wall(queen, black) {
        return (
            Rule::K2,
            candidates
                .into_iter()
                .filter(|c| {
                    adjacent_wall(c.square, black) && guarded_or_not_attacked(king, c.square, black)
                })
                .map(|c| (king, c.square))
                .collect(),
        );
    }
    (
        Rule::K3,
        legal
            .iter()
            .copied()
            .filter(|&(k, q)| k == king && final_squares(k, q, black).is_some())
            .collect(),
    )
}

fn reach_final_cage(king: u8, queen: u8, black: u8, legal: &[Move]) -> (Rule, Vec<Move>) {
    if cage_excluding_forbidden(king, queen, black).is_none() {
        return (Rule::F3, Vec::new());
    }
    if is_corner(black) {
        let current_edge_distance = edge_distance(queen);
        let final_moves = legal
            .iter()
            .copied()
            .filter(|&(next_king, next_queen)| {
                next_king == king
                    && manhattan(queen, next_queen) == 1
                    && edge_distance(next_queen) < current_edge_distance
                    && cage_excluding_forbidden(king, next_queen, black).is_some()
            })
            .collect::<Vec<_>>();
        return (Rule::F1, final_moves);
    }
    if on_edge(queen) && knight_distance(queen, black) {
        let inward = cage_moves(king, queen, black, true, legal)
            .into_iter()
            .filter(|c| {
                !on_edge(c.square)
                    && knight_distance(c.square, black)
                    && (file_of(c.square) == file_of(queen) || rank_of(c.square) == rank_of(queen))
            })
            .map(|c| (king, c.square))
            .collect::<Vec<_>>();
        return (Rule::F2, inward);
    }
    let queen_moves = cage_moves(king, queen, black, false, legal)
        .iter()
        .filter(|c| knight_distance(c.square, black))
        .map(|c| (king, c.square))
        .collect::<Vec<_>>();
    if !queen_moves.is_empty() {
        return (Rule::F3, queen_moves);
    }
    (Rule::F4, king_steps(king, queen, black, legal))
}

fn destinations(king: u8, candidates: &[CageMove]) -> Vec<Move> {
    candidates
        .iter()
        .map(|candidate| (king, candidate.square))
        .collect()
}

/// Geometric cage excluding six squares; move-specific safety belongs in C1 and K2.
pub fn cage_excluding_forbidden(king: u8, queen: u8, black: u8) -> Option<Cage> {
    let cage = Cage::new(queen, black)?;
    (!cage.contains(king) && cage.size() != 6).then_some(cage)
}

fn guarded_or_not_attacked(king: u8, queen: u8, black: u8) -> bool {
    adjacent(king, queen) || !adjacent(black, queen)
}

struct CageMove {
    square: u8,
}

fn cage_moves(
    king: u8,
    queen: u8,
    black: u8,
    allow_crossing: bool,
    legal: &[Move],
) -> Vec<CageMove> {
    legal
        .iter()
        .filter_map(|&(next_king, next_queen)| {
            if next_king != king {
                return None;
            }
            if !allow_crossing && !same_side(queen, next_queen, black) {
                return None;
            }
            cage_excluding_forbidden(king, next_queen, black)
                .map(|_| CageMove { square: next_queen })
        })
        .collect()
}

fn reach_support(king: u8, queen: u8, black: u8, target: u8, legal: &[Move]) -> Vec<Move> {
    let steps = king_steps(king, queen, black, legal);
    let minimum = steps.iter().map(|&(k, _)| chebyshev(k, target)).min();
    steps
        .into_iter()
        .filter(|&(k, _)| Some(chebyshev(k, target)) == minimum)
        .collect()
}

fn adjacent_wall(queen: u8, black: u8) -> bool {
    (file_of(queen) - file_of(black)).abs() == 1 || (rank_of(queen) - rank_of(black)).abs() == 1
}
fn manhattan(a: u8, b: u8) -> i32 {
    (file_of(a) - file_of(b)).abs() + (rank_of(a) - rank_of(b)).abs()
}
fn chebyshev(a: u8, b: u8) -> i32 {
    (file_of(a) - file_of(b))
        .abs()
        .max((rank_of(a) - rank_of(b)).abs())
}
fn edge_distance(square: u8) -> i32 {
    let (file, rank) = (file_of(square), rank_of(square));
    file.min(7 - file).min(rank).min(7 - rank)
}

fn on_edge(square: u8) -> bool {
    matches!(file_of(square), 0 | 7) || matches!(rank_of(square), 0 | 7)
}

fn same_side(old: u8, new: u8, black: u8) -> bool {
    (file_of(old) - file_of(black)).signum() == (file_of(new) - file_of(black)).signum()
        && (rank_of(old) - rank_of(black)).signum() == (rank_of(new) - rank_of(black)).signum()
}
