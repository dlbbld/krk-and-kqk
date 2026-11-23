//! KQK knight follow: `docs/methods/kqk-knight-follow-method.md#playing-instructions`.
//!
//! The named rules are evaluated in instruction order. A result contains every
//! move permitted by the selected instruction.

use super::geometry::{Cage, FinishSquares, corner_finish_squares, king_steps};
use super::position::{legal_wtm, white_moves};
use crate::board::{
    adjacent, empty_edge_line, file_of, is_corner, knight_distance, rank_of, square_at,
};

pub type Move = (u8, u8);

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Rule {
    M1,
    M2,
    C1,
    C2,
    C3,
    A1,
    F1,
    F2,
    F3,
    F4,
    F5,
    F6,
}

pub const RULES: [Rule; 12] = [
    Rule::C1,
    Rule::C2,
    Rule::C3,
    Rule::A1,
    Rule::F1,
    Rule::F2,
    Rule::F3,
    Rule::F4,
    Rule::F5,
    Rule::F6,
    Rule::M1,
    Rule::M2,
];

impl Rule {
    pub fn label(self) -> &'static str {
        match self {
            Self::M1 => "4.1 Reach the support mating square",
            Self::M2 => "4.2 Mate",
            Self::C1 => "1.1 Build a quarter cage",
            Self::C2 => "1.2 Reach a king-free edge line",
            Self::C3 => "1.3 Reach a corner",
            Self::A1 => "2.1 Shrink as much as possible",
            Self::F1 => "3.1 Corner finish",
            Self::F2 => "3.2 Invert from edge rank",
            Self::F3 => "3.3 Invert from edge file",
            Self::F4 => "3.4 Restore knight distance",
            Self::F5 => "3.5 Follow",
            Self::F6 => "3.6 King waiting move",
        }
    }
}

#[derive(Clone, Copy, Debug, PartialEq, Eq, Hash)]
pub enum Phase {
    BuildCage,
    ShrinkCage,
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
            phase: starting_phase(king, queen, black),
        }
    }

    pub fn moves(&self, king: u8, queen: u8, black: u8) -> Vec<Action> {
        if !legal_wtm(king, queen, black) {
            return Vec::new();
        }
        let mut legal = Vec::new();
        white_moves(king, queen, black, &mut legal);
        let phase = match self.phase {
            Phase::BuildCage => starting_phase(king, queen, black),
            Phase::ShrinkCage if shrink_cage(king, queen, black, &legal).is_empty() => {
                Phase::ReachFinalCage
            }
            phase => phase,
        };
        // Phase two may shrink an already final cage. Check mate-phase entry
        // only after that one-shot preparation has been completed or skipped.
        if matches!(phase, Phase::ReachFinalCage | Phase::Mate)
            && let Some(squares) = final_squares(king, queen, black)
        {
            if king == squares.support_mating_square {
                let moves = legal
                    .iter()
                    .copied()
                    .filter(|&(k, q)| k == king && q == squares.mating_square)
                    .collect();
                return actions(Rule::M2, moves, Phase::Mate);
            }
            return actions(
                Rule::M1,
                reach_support(king, queen, black, squares.support_mating_square, &legal),
                Phase::Mate,
            );
        }
        let (rule, moves) = match phase {
            Phase::BuildCage => build_cage(king, queen, black, &legal),
            Phase::ShrinkCage => (Rule::A1, shrink_cage(king, queen, black, &legal)),
            Phase::ReachFinalCage => reach_final_cage(king, queen, black, &legal),
            Phase::Mate => return Vec::new(),
        };
        let next_phase = match rule {
            Rule::C1 => Phase::ShrinkCage,
            Rule::A1 => Phase::ReachFinalCage,
            _ => phase,
        };
        let mut choices = actions(rule, moves, next_phase);
        for action in &mut choices {
            if matches!(rule, Rule::F1 | Rule::F4 | Rule::F5)
                && final_squares(action.movement.0, action.movement.1, black).is_some()
            {
                action.next_phase = Phase::Mate;
            }
        }
        choices
    }

    pub fn advance(&mut self, action: Action) {
        self.phase = action.next_phase;
    }
}

fn starting_phase(king: u8, queen: u8, black: u8) -> Phase {
    if cage(king, queen, black).is_none() {
        return Phase::BuildCage;
    }
    let mut legal = Vec::new();
    white_moves(king, queen, black, &mut legal);
    if !shrink_cage(king, queen, black, &legal).is_empty() {
        Phase::ShrinkCage
    } else if final_squares(king, queen, black).is_some() {
        Phase::Mate
    } else {
        Phase::ReachFinalCage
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

fn shrink_cage(king: u8, queen: u8, black: u8, legal: &[Move]) -> Vec<Move> {
    let Some(here) = cage(king, queen, black) else {
        return Vec::new();
    };
    let candidates = cage_moves(king, queen, black, false, legal)
        .into_iter()
        .filter(|c| {
            guarded_or_not_attacked(king, c.square, black)
                && cage(king, c.square, black).unwrap().size() < here.size()
        })
        .collect::<Vec<_>>();
    let minimum = candidates
        .iter()
        .map(|c| cage(king, c.square, black).unwrap().size())
        .min();
    candidates
        .iter()
        .filter(|c| Some(cage(king, c.square, black).unwrap().size()) == minimum)
        .map(|c| (king, c.square))
        .collect()
}

fn reach_final_cage(king: u8, queen: u8, black: u8, legal: &[Move]) -> (Rule, Vec<Move>) {
    if cage(king, queen, black).is_none() {
        return (Rule::F4, Vec::new());
    }
    if is_corner(black) {
        // F1: move the queen to a cage lock square of Black's corner.
        let locks = [true, false]
            .map(|along_rank| corner_finish_squares(black, along_rank).cage_lock_square);
        let final_moves = legal
            .iter()
            .copied()
            .filter(|&(next_king, next_queen)| next_king == king && locks.contains(&next_queen))
            .collect::<Vec<_>>();
        return (Rule::F1, final_moves);
    }
    if knight_distance(queen, black) {
        if matches!(rank_of(queen), 0 | 7) {
            let moves = legal
                .iter()
                .copied()
                .filter(|&(k, q)| {
                    k == king && file_of(q) == file_of(queen) && knight_distance(q, black)
                })
                .collect();
            return (Rule::F2, moves);
        }
        if matches!(file_of(queen), 0 | 7) {
            let moves = legal
                .iter()
                .copied()
                .filter(|&(k, q)| {
                    k == king && rank_of(q) == rank_of(queen) && knight_distance(q, black)
                })
                .collect();
            return (Rule::F3, moves);
        }
    }
    let queen_moves = cage_moves(king, queen, black, false, legal)
        .iter()
        .filter(|c| knight_distance(c.square, black))
        .map(|c| (king, c.square))
        .collect::<Vec<_>>();
    if !queen_moves.is_empty() {
        // F4 restores knight distance; F5 follows from knight distance.
        let rule = if knight_distance(queen, black) {
            Rule::F5
        } else {
            Rule::F4
        };
        return (rule, queen_moves);
    }
    (Rule::F6, king_steps(king, queen, black, legal))
}

fn destinations(king: u8, candidates: &[CageMove]) -> Vec<Move> {
    candidates
        .iter()
        .map(|candidate| (king, candidate.square))
        .collect()
}

/// Geometric cage: a block with the queen a knight's move from its corner is not a cage.
/// Move-specific safety belongs in C1 and A1.
pub fn cage(king: u8, queen: u8, black: u8) -> Option<Cage> {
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
            cage(king, next_queen, black).map(|_| CageMove { square: next_queen })
        })
        .collect()
}

/// The finishing squares of the target cage. Knight Follow uses one support
/// mating square per corner, two diagonal steps from the corner, for both
/// queen cage lock squares. The frozen quarter-board method keeps the shared
/// table in `geometry`.
pub fn final_squares(king: u8, queen: u8, black: u8) -> Option<FinishSquares> {
    let mut squares = super::geometry::final_squares(king, queen, black)?;
    let (file, rank) = (
        file_of(squares.mating_square),
        rank_of(squares.mating_square),
    );
    let inward = |coordinate: i32| if coordinate == 1 { 1 } else { -1 };
    squares.support_mating_square = square_at(file + inward(file), rank + inward(rank));
    Some(squares)
}

fn reach_support(king: u8, queen: u8, black: u8, target: u8, legal: &[Move]) -> Vec<Move> {
    let Some(cage) = cage(king, queen, black) else {
        return Vec::new();
    };
    let (file, rank) = (file_of(king), rank_of(king));
    let file_step = (file_of(target) - file).signum();
    let rank_step = (rank_of(target) - rank).signum();
    let direct = square_at(file + file_step, rank + rank_step);
    let diagonal_blocked = file_step != 0 && rank_step != 0 && cage.contains(direct);
    legal
        .iter()
        .copied()
        .filter(|&(next_king, next_queen)| {
            next_queen == queen
                && !cage.contains(next_king)
                && if diagonal_blocked {
                    next_king == square_at(file + file_step, rank)
                        || next_king == square_at(file, rank + rank_step)
                } else {
                    next_king == direct
                }
        })
        .collect()
}

fn same_side(old: u8, new: u8, black: u8) -> bool {
    (file_of(old) - file_of(black)).signum() == (file_of(new) - file_of(black)).signum()
        && (rank_of(old) - rank_of(black)).signum() == (rank_of(new) - rank_of(black)).signum()
}
