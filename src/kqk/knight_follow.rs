//! KQK knight follow: `docs/methods/kqk-knight-follow-method.md#playing-instructions`.
//!
//! The named rules are evaluated in instruction order. A result contains every
//! move permitted by the selected instruction.

use super::geometry::{Cage, FinishSquares, corner_finish_squares, king_steps};
use super::position::{legal_wtm, white_moves};
use crate::board::{adjacent, file_of, is_corner, knight_distance, rank_of, square_at};

pub type Move = (u8, u8);

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Rule {
    M1,
    M2,
    M3,
    M4,
    Z1,
    C1,
    C2,
    C3,
    C4,
    A1,
    A2,
    F1,
    F2,
    F3,
    F4,
    F5,
}

pub const RULES: [Rule; 16] = [
    Rule::Z1,
    Rule::C1,
    Rule::C2,
    Rule::C3,
    Rule::C4,
    Rule::A1,
    Rule::A2,
    Rule::F1,
    Rule::F2,
    Rule::F3,
    Rule::F4,
    Rule::F5,
    Rule::M2,
    Rule::M1,
    Rule::M3,
    Rule::M4,
];

impl Rule {
    pub fn label(self) -> &'static str {
        match self {
            // Phase four since 2026-11-28: the mate (M2) is rule 4.1; the
            // king's walk to the support mating square is rules 4.2 to 4.4.
            Self::M2 => "4.1 Mate",
            Self::M1 => "4.2 Approach along a rank or file",
            Self::M3 => "4.3 Walk around the queen",
            Self::M4 => "4.4 Approach diagonally",
            Self::Z1 => "0.1 Corner mate",
            Self::C1 => "1.1 Build a valid quarter cage",
            Self::C2 => "1.2 Reach the edge",
            Self::C3 => "1.3 Go to a corner",
            Self::C4 => "1.4 Go to another corner",
            Self::A1 => "2.1 Move to knight distance",
            Self::A2 => "2.2 Move to an adjacent rank or file",
            Self::F1 => "3.1 Corner finish",
            Self::F2 => "3.2 Invert from edge rank",
            Self::F3 => "3.3 Invert from edge file",
            Self::F4 => "3.4 Follow",
            Self::F5 => "3.5 Keep the queen in place",
        }
    }
}

#[derive(Clone, Copy, Debug, PartialEq, Eq, Hash)]
pub enum Phase {
    CornerMate,
    BuildCage,
    /// Proceeding to phase two: its entry condition is still to be checked.
    EstablishDistance,
    /// After 2.2: continue with 2.1 unless the queen is at knight distance.
    ContinueDistance,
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
        // Phase zero is checked once, at the start. Phases go forward only.
        let phase = if corner_mate(king, queen, black).is_empty() {
            starting_phase(king, queen, black)
        } else {
            Phase::CornerMate
        };
        Self { phase }
    }

    pub fn moves(&self, king: u8, queen: u8, black: u8) -> Vec<Action> {
        if !legal_wtm(king, queen, black) {
            return Vec::new();
        }
        let mut legal = Vec::new();
        white_moves(king, queen, black, &mut legal);
        if self.phase == Phase::CornerMate {
            return actions(Rule::Z1, corner_mate(king, queen, black), Phase::Mate);
        }
        let phase = match self.phase {
            Phase::BuildCage => starting_phase(king, queen, black),
            phase => phase,
        };
        let phase = match phase {
            // Phase two is entered only without a target cage and with the
            // queen away from knight distance; otherwise proceed to phase three.
            Phase::EstablishDistance if final_squares(king, queen, black).is_some() => Phase::Mate,
            // After 2.2 the phase's entry condition is not rechecked.
            Phase::EstablishDistance | Phase::ContinueDistance if knight_distance(queen, black) => {
                Phase::ReachFinalCage
            }
            phase => phase,
        };
        // Phase three's entry condition: a target cage leads on to phase four.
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
            let (rule, moves) = reach_support(king, queen, squares.support_mating_square, &legal);
            return actions(rule, moves, Phase::Mate);
        }
        let (rule, moves) = match phase {
            Phase::BuildCage => build_cage(king, queen, black, &legal),
            Phase::EstablishDistance | Phase::ContinueDistance => {
                establish_distance(king, queen, black, &legal)
            }
            Phase::ReachFinalCage => reach_final_cage(king, queen, black, &legal),
            Phase::CornerMate | Phase::Mate => return Vec::new(),
        };
        let next_phase = match rule {
            Rule::C1 => Phase::EstablishDistance,
            Rule::A1 => Phase::ReachFinalCage,
            Rule::A2 => Phase::ContinueDistance,
            _ => phase,
        };
        let mut choices = actions(rule, moves, next_phase);
        for action in &mut choices {
            if matches!(rule, Rule::A1 | Rule::F1 | Rule::F4)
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
        Phase::BuildCage
    } else if final_squares(king, queen, black).is_some() {
        Phase::Mate
    } else if knight_distance(queen, black) {
        Phase::ReachFinalCage
    } else {
        Phase::EstablishDistance
    }
}

/// Phase zero: Black's king in a corner, the square diagonally next to it
/// guarded by our king and within the queen's reach. The move is mate.
fn corner_mate(king: u8, queen: u8, black: u8) -> Vec<Move> {
    if !legal_wtm(king, queen, black) || !is_corner(black) {
        return Vec::new();
    }
    let inward = |coordinate: i32| if coordinate == 0 { 1 } else { 6 };
    let square = square_at(inward(file_of(black)), inward(rank_of(black)));
    if !adjacent(king, square) {
        return Vec::new();
    }
    let mut legal = Vec::new();
    white_moves(king, queen, black, &mut legal);
    legal
        .into_iter()
        .filter(|&movement| movement == (king, square))
        .collect()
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
    // 1.2 Reach the edge: the queen is off the edge and moves to any edge
    // square that Black's king does not attack. 1.3 Go to a corner: the queen
    // is on the edge but not in a corner. 1.4 Go to another corner: it is in
    // a corner. The queen's own square is never among its moves.
    let rule = if !is_edge(queen) {
        Rule::C2
    } else if !is_corner(queen) {
        Rule::C3
    } else {
        Rule::C4
    };
    (
        rule,
        legal
            .iter()
            .copied()
            .filter(|&(k, q)| {
                k == king
                    && !adjacent(q, black)
                    && if rule == Rule::C2 {
                        is_edge(q)
                    } else {
                        is_corner(q)
                    }
            })
            .collect(),
    )
}

/// Rank 1, rank 8, the a-file or the h-file.
fn is_edge(square: u8) -> bool {
    matches!(rank_of(square), 0 | 7) || matches!(file_of(square), 0 | 7)
}

fn establish_distance(king: u8, queen: u8, black: u8, legal: &[Move]) -> (Rule, Vec<Move>) {
    let candidates = cage_moves(king, queen, black, false, legal);
    let to_distance = candidates
        .iter()
        .filter(|c| knight_distance(c.square, black))
        .map(|c| (king, c.square))
        .collect::<Vec<_>>();
    if !to_distance.is_empty() {
        return (Rule::A1, to_distance);
    }
    // A2: a rank or file next to Black's king, on a safe square.
    let adjacent_line = candidates
        .iter()
        .filter(|c| {
            guarded_or_not_attacked(king, c.square, black)
                && ((rank_of(c.square) - rank_of(black)).abs() == 1
                    || (file_of(c.square) - file_of(black)).abs() == 1)
        })
        .map(|c| (king, c.square))
        .collect();
    (Rule::A2, adjacent_line)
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
        // F4: also when the queen is already at knight distance.
        return (Rule::F4, queen_moves);
    }
    (Rule::F5, king_steps(king, queen, black, legal))
}

fn destinations(king: u8, candidates: &[CageMove]) -> Vec<Move> {
    candidates
        .iter()
        .map(|candidate| (king, candidate.square))
        .collect()
}

/// Geometric cage: a block with the queen a knight's move from its corner or
/// diagonally next to it is not a cage. Move-specific safety belongs in C1 and A2.
pub fn cage(king: u8, queen: u8, black: u8) -> Option<Cage> {
    let cage = Cage::new(queen, black)?;
    (!cage.contains(king) && !matches!(cage.size(), 4 | 6)).then_some(cage)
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

/// Phase four's king move, rules 4.2 to 4.4, with our king away from the
/// support mating square `target`.
fn reach_support(king: u8, queen: u8, target: u8, legal: &[Move]) -> (Rule, Vec<Move>) {
    let (file, rank) = (file_of(king), rank_of(king));
    let towards = square_at(
        file + (file_of(target) - file).signum(),
        rank + (rank_of(target) - rank).signum(),
    );
    let (rule, steps) = if file == file_of(target) || rank == rank_of(target) {
        // 4.2: one square along the shared line towards the square.
        (Rule::M1, vec![towards])
    } else if is_edge(king)
        && (file_of(queen) - file).abs() == 1
        && (rank_of(queen) - rank).abs() == 1
    {
        // 4.3: one square straight off the edge our king stands on. The rule
        // is marked as allowing exactly one move, so a corner supplies none.
        let mut off = Vec::new();
        if rank == 0 {
            off.push(square_at(file, 1));
        }
        if rank == 7 {
            off.push(square_at(file, 6));
        }
        if file == 0 {
            off.push(square_at(1, rank));
        }
        if file == 7 {
            off.push(square_at(6, rank));
        }
        if off.len() != 1 {
            off.clear();
        }
        (Rule::M3, off)
    } else {
        // 4.4: one square diagonally, closer to the square's rank and file.
        (Rule::M4, vec![towards])
    };
    let moves = legal
        .iter()
        .copied()
        .filter(|&(next_king, next_queen)| next_queen == queen && steps.contains(&next_king))
        .collect();
    (rule, moves)
}

fn same_side(old: u8, new: u8, black: u8) -> bool {
    (file_of(old) - file_of(black)).signum() == (file_of(new) - file_of(black)).signum()
        && (rank_of(old) - rank_of(black)).signum() == (rank_of(new) - rank_of(black)).signum()
}
