//! KQK knight push: `docs/methods/kqk-knight-push-method.md#how-to-play`.
//!
//! The named rules are evaluated in instruction order. A result contains every
//! move permitted by the selected instruction.

pub mod geometry;
pub mod position;

pub use self::geometry::FinishSquares;
use self::geometry::{Cage, corner_finish_squares, king_steps};
use self::position::{legal_wtm, white_moves};
use crate::board::{
    adjacent, empty_edge_line, file_of, is_corner, knight_distance, rank_of, square_at,
};

pub type Move = (u8, u8);

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Rule {
    C1,
    C2,
    C3,
    A1,
    FR1,
    FR2,
    FR3,
    FR4,
    FR5,
    FF1,
    FF2,
    FF3,
    FF4,
    FF5,
    L1,
    L2,
    L3,
    L4,
    M1,
    M2,
}

pub const RULES: [Rule; 20] = [
    Rule::C1,
    Rule::C2,
    Rule::C3,
    Rule::A1,
    Rule::FR1,
    Rule::FR2,
    Rule::FR3,
    Rule::FR4,
    Rule::FR5,
    Rule::FF1,
    Rule::FF2,
    Rule::FF3,
    Rule::FF4,
    Rule::FF5,
    Rule::L1,
    Rule::L2,
    Rule::L3,
    Rule::L4,
    Rule::M1,
    Rule::M2,
];

impl Rule {
    pub fn label(self) -> &'static str {
        match self {
            Self::C1 => "1.1 Build a queen quarter cage",
            Self::C2 => "1.2 Reach an empty edge line",
            Self::C3 => "1.3 Reach a corner",
            Self::A1 => "2.1 Shrink as much as possible",
            Self::FR1 => "3.R1 Make the queen one-rank quarter cage",
            Self::FR2 => "3.R2 Reach knight distance",
            Self::FR3 => "3.R3 Invert from an edge file",
            Self::FR4 => "3.R4 Waiting move approach",
            Self::FR5 => "3.R5 Waiting move stay",
            Self::FF1 => "3.F1 Make the queen one-file quarter cage",
            Self::FF2 => "3.F2 Reach knight distance",
            Self::FF3 => "3.F3 Invert from an edge rank",
            Self::FF4 => "3.F4 Waiting move approach",
            Self::FF5 => "3.F5 Waiting move stay",
            Self::L1 => "4.1 Reach the cage lock square",
            Self::L2 => "4.2 Follow along the line",
            Self::L3 => "4.3 Approach the support mating square",
            Self::L4 => "4.4 Temporarily leave the support mating square",
            Self::M1 => "5.1 Reach the support mating square",
            Self::M2 => "5.2 Mate",
        }
    }
}

/// The playing direction chosen in phase three.
#[derive(Clone, Copy, Debug, PartialEq, Eq, Hash)]
pub enum Direction {
    Rank,
    File,
}

#[derive(Clone, Copy, Debug, PartialEq, Eq, Hash)]
pub enum Phase {
    /// Phase one, or the start of the method; C2's continuation rechecks for a cage.
    BuildCage,
    /// C3's "continue with C1": phase one's rules without rechecking its entry.
    ContinueC1,
    /// C1's continuation, resolved after Black's reply: proceed to phase four
    /// if there is a queen one-line quarter cage, otherwise to phase two.
    AfterC1,
    /// Told to proceed to phase two; its entry condition is checked next.
    ShrinkCage,
    /// Told to proceed to phase three; its entry condition is checked next.
    SelectDirection,
    /// Phase three after the selection, keeping the chosen direction.
    Push(Direction),
    /// FR1/FF1's continuation, resolved after Black's reply: 5.1 if there is
    /// a final cage, otherwise 4.1.
    AfterOneLine,
    /// FR2/FF2's nonfinal continuation, resolved after Black's reply: 4.1 if
    /// there is a queen one-line quarter cage, otherwise FR1/FF1.
    AfterReach(Direction),
    /// Phase four, or "continue with 4.1".
    ReachFinalCage,
    /// Phase five.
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

impl Action {
    pub fn next_phase(&self) -> Phase {
        self.next_phase
    }
}

impl Play {
    pub fn new(king: u8, queen: u8, black: u8) -> Self {
        Self {
            phase: Phase::BuildCage,
        }
        .entered(king, queen, black)
    }

    /// Resolve "proceed to phase ..." by checking entry conditions in order.
    fn entered(self, king: u8, queen: u8, black: u8) -> Self {
        let phase = match self.phase {
            Phase::BuildCage => {
                if cage(king, queen, black).is_none() {
                    Phase::BuildCage
                } else {
                    from_phase_two(king, queen, black)
                }
            }
            Phase::ShrinkCage => from_phase_two(king, queen, black),
            Phase::SelectDirection => from_phase_three(king, queen, black),
            Phase::AfterC1 => {
                if one_line_cage(king, queen, black) {
                    from_phase_four(king, queen, black)
                } else {
                    from_phase_two(king, queen, black)
                }
            }
            Phase::AfterOneLine => {
                if final_squares(king, queen, black).is_some() {
                    Phase::Mate
                } else {
                    Phase::ReachFinalCage
                }
            }
            Phase::AfterReach(direction) => {
                if one_line_cage(king, queen, black) {
                    Phase::ReachFinalCage
                } else {
                    Phase::Push(direction)
                }
            }
            phase => phase,
        };
        Self { phase }
    }

    pub fn moves(&self, king: u8, queen: u8, black: u8) -> Vec<Action> {
        if !legal_wtm(king, queen, black) {
            return Vec::new();
        }
        let mut legal = Vec::new();
        white_moves(king, queen, black, &mut legal);
        match self.entered(king, queen, black).phase {
            Phase::BuildCage | Phase::ContinueC1 => {
                let (rule, moves) = build_cage(king, queen, black, &legal);
                let next = match rule {
                    Rule::C1 => Phase::AfterC1,
                    Rule::C3 => Phase::ContinueC1,
                    _ => Phase::BuildCage,
                };
                actions(rule, moves, |_| next)
            }
            Phase::ShrinkCage => actions(Rule::A1, shrink_cage(king, queen, black, &legal), |_| {
                Phase::SelectDirection
            }),
            Phase::SelectDirection => {
                let Some(here) = cage(king, queen, black) else {
                    return Vec::new();
                };
                let mut choices = Vec::new();
                if here.ranks() <= here.files() {
                    choices.extend(push(Direction::Rank, king, queen, black, &legal));
                }
                if here.files() <= here.ranks() {
                    choices.extend(push(Direction::File, king, queen, black, &legal));
                }
                choices
            }
            Phase::Push(direction) => push(direction, king, queen, black, &legal),
            Phase::ReachFinalCage => reach_final_cage(king, queen, black),
            Phase::Mate => mate(king, queen, black, &legal),
            Phase::AfterC1 | Phase::AfterOneLine | Phase::AfterReach(_) => {
                unreachable!("resolved by entered")
            }
        }
    }

    pub fn advance(&mut self, action: Action) {
        self.phase = action.next_phase;
    }
}

/// Proceed to phase two: enter it, or continue with the later phases.
fn from_phase_two(king: u8, queen: u8, black: u8) -> Phase {
    let mut legal = Vec::new();
    white_moves(king, queen, black, &mut legal);
    if cage(king, queen, black).is_some() && !shrink_cage(king, queen, black, &legal).is_empty() {
        Phase::ShrinkCage
    } else {
        from_phase_three(king, queen, black)
    }
}

/// Proceed to phase three: enter it, or continue with the later phases.
fn from_phase_three(king: u8, queen: u8, black: u8) -> Phase {
    if cage(king, queen, black).is_some() && !one_line_cage(king, queen, black) {
        Phase::SelectDirection
    } else {
        from_phase_four(king, queen, black)
    }
}

/// Proceed to phase four: enter it, or continue with phase five.
fn from_phase_four(king: u8, queen: u8, black: u8) -> Phase {
    if one_line_cage(king, queen, black) && final_squares(king, queen, black).is_none() {
        Phase::ReachFinalCage
    } else {
        Phase::Mate
    }
}

/// A queen one-line quarter cage: its squares lie on exactly two ranks or files.
pub fn one_line_cage(king: u8, queen: u8, black: u8) -> bool {
    cage(king, queen, black).is_some_and(|c| c.ranks() == 2 || c.files() == 2)
}

/// Phase four, the same instructions as KQK quarter-board phase four.
fn reach_final_cage(king: u8, queen: u8, black: u8) -> Vec<Action> {
    use crate::kqk::quarter::{Rule as Quarter, phase_four_moves};
    let (rule, moves) = phase_four_moves(king, queen, black);
    let (rule, next) = match rule {
        Quarter::L1 => (Rule::L1, Phase::Mate),
        Quarter::L2 => (Rule::L2, Phase::ReachFinalCage),
        Quarter::L3 => (Rule::L3, Phase::ReachFinalCage),
        Quarter::L4 => (Rule::L4, Phase::ReachFinalCage),
        other => unreachable!("phase four returned {other:?}"),
    };
    actions(rule, moves, |_| next)
}

fn actions(rule: Rule, mut moves: Vec<Move>, next: impl Fn(Move) -> Phase) -> Vec<Action> {
    moves.sort_unstable();
    moves.dedup();
    moves
        .into_iter()
        .map(|movement| Action {
            movement,
            rule,
            next_phase: next(movement),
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
    let cages = queen_moves(king, legal)
        .filter(|&q| cage(king, q, black).is_some() && guarded_or_not_attacked(king, q, black))
        .map(|q| (king, q))
        .collect::<Vec<_>>();
    if !cages.is_empty() {
        return (Rule::C1, cages);
    }
    let empty_edge = |square| empty_edge_line(square, king, black);
    let to_corner = is_corner(queen) || empty_edge(queen);
    (
        if to_corner { Rule::C3 } else { Rule::C2 },
        queen_moves(king, legal)
            .filter(|&q| {
                !adjacent(q, black)
                    && if to_corner {
                        is_corner(q)
                    } else {
                        empty_edge(q)
                    }
            })
            .map(|q| (king, q))
            .collect(),
    )
}

/// A1, and phase two's entry: the smallest smaller cage with the same corner.
fn shrink_cage(king: u8, queen: u8, black: u8, legal: &[Move]) -> Vec<Move> {
    let Some(here) = cage(king, queen, black) else {
        return Vec::new();
    };
    let sizes = queen_moves(king, legal)
        .filter(|&q| guarded_or_not_attacked(king, q, black))
        .filter_map(|q| {
            let next = cage(king, q, black)?;
            (next.corner() == here.corner() && next.size() < here.size())
                .then_some((q, next.size()))
        })
        .collect::<Vec<_>>();
    let minimum = sizes.iter().map(|&(_, size)| size).min();
    sizes
        .into_iter()
        .filter(|&(_, size)| Some(size) == minimum)
        .map(|(q, _)| (king, q))
        .collect()
}

/// Phase three's rank or file instructions, in order.
fn push(direction: Direction, king: u8, queen: u8, black: u8, legal: &[Move]) -> Vec<Action> {
    let Some(here) = cage(king, queen, black) else {
        return Vec::new();
    };
    let rank_play = direction == Direction::Rank;
    let [one_line, reach, invert, approach, stay] = if rank_play {
        [Rule::FR1, Rule::FR2, Rule::FR3, Rule::FR4, Rule::FR5]
    } else {
        [Rule::FF1, Rule::FF2, Rule::FF3, Rule::FF4, Rule::FF5]
    };
    let span = |cage: &Cage| {
        if rank_play {
            cage.ranks()
        } else {
            cage.files()
        }
    };
    let stay_here = |_| Phase::Push(direction);

    // FR1/FF1: one queen square to the smallest one-rank/one-file cage,
    // matching the held playing direction.
    if span(&here) != 2 {
        let made = queen_moves(king, legal)
            .filter(|&q| adjacent(q, queen) && guarded_or_not_attacked(king, q, black))
            .filter_map(|q| {
                let next = cage(king, q, black)?;
                (span(&next) == 2).then_some((q, next.size()))
            })
            .collect::<Vec<_>>();
        if let Some(smallest) = made.iter().map(|&(_, size)| size).min() {
            let moves = made
                .into_iter()
                .filter(|&(_, size)| size == smallest)
                .map(|(q, _)| (king, q))
                .collect();
            return actions(one_line, moves, |_| Phase::AfterOneLine);
        }
    }

    // FR2/FF2: knight distance, same corner, span reduced or unchanged.
    let reached = queen_moves(king, legal)
        .filter(|&q| {
            knight_distance(q, black)
                && cage(king, q, black).is_some_and(|next| {
                    next.corner() == here.corner() && span(&next) <= span(&here)
                })
        })
        .map(|q| (king, q))
        .collect::<Vec<_>>();
    if !reached.is_empty() {
        return actions(reach, reached, |(k, q)| {
            if final_squares(k, q, black).is_some() {
                Phase::Mate
            } else {
                Phase::AfterReach(direction)
            }
        });
    }

    // FR3/FF3: from an edge file (edge rank), along the queen's rank (file).
    let on_edge = matches!(
        if rank_play {
            file_of(queen)
        } else {
            rank_of(queen)
        },
        0 | 7
    );
    if on_edge && knight_distance(queen, black) {
        let line = |square| {
            if rank_play {
                rank_of(square)
            } else {
                file_of(square)
            }
        };
        let inverted = queen_moves(king, legal)
            .filter(|&q| line(q) == line(queen) && knight_distance(q, black))
            .map(|q| (king, q))
            .collect::<Vec<_>>();
        if !inverted.is_empty() {
            return actions(invert, inverted, stay_here);
        }
    }

    // FR4/FF4 and FR5/FF5: our king outside the cage, around the waiting move target.
    let steps = king_steps(king, queen, black, legal);
    if let Some(target) = waiting_move_target(queen, &here)
        && king != target
    {
        let closer = steps
            .iter()
            .copied()
            .filter(|&(k, _)| chebyshev(k, target) < chebyshev(king, target))
            .collect::<Vec<_>>();
        if !closer.is_empty() {
            return actions(approach, closer, stay_here);
        }
    }
    let beside = steps
        .into_iter()
        .filter(|&(k, _)| adjacent(k, queen))
        .collect();
    actions(stay, beside, stay_here)
}

fn mate(king: u8, queen: u8, black: u8, legal: &[Move]) -> Vec<Action> {
    let Some(squares) = final_squares(king, queen, black) else {
        return Vec::new();
    };
    if king == squares.support_mating_square {
        let moves = queen_moves(king, legal)
            .filter(|&q| q == squares.mating_square)
            .map(|q| (king, q))
            .collect();
        return actions(Rule::M2, moves, |_| Phase::Mate);
    }
    actions(
        Rule::M1,
        reach_support(king, queen, black, squares.support_mating_square, legal),
        |_| Phase::Mate,
    )
}

/// Geometric cage: a block with the queen a knight's move from its corner is not a cage.
/// Move-specific safety belongs in C1 and A1.
pub fn cage(king: u8, queen: u8, black: u8) -> Option<Cage> {
    let cage = Cage::new(queen, black)?;
    (!cage.contains(king) && cage.size() != 6).then_some(cage)
}

/// The square diagonally next to the queen opposite the diagonal square in the cage.
pub fn waiting_move_target(queen: u8, cage: &Cage) -> Option<u8> {
    let corner = cage.corner();
    let file = file_of(queen) - (file_of(corner) - file_of(queen)).signum();
    let rank = rank_of(queen) - (rank_of(corner) - rank_of(queen)).signum();
    ((0..8).contains(&file) && (0..8).contains(&rank)).then(|| square_at(file, rank))
}

/// The final cage: a queen quarter cage with the queen on a cage lock square
/// of its corner, with that corner's finishing squares.
pub fn final_squares(king: u8, queen: u8, black: u8) -> Option<FinishSquares> {
    let corner = cage(king, queen, black)?.corner();
    [true, false]
        .map(|along_rank| corner_finish_squares(corner, along_rank))
        .into_iter()
        .find(|squares| squares.cage_lock_square == queen)
}

fn queen_moves(king: u8, legal: &[Move]) -> impl Iterator<Item = u8> + '_ {
    legal
        .iter()
        .filter(move |&&(k, _)| k == king)
        .map(|&(_, q)| q)
}

fn guarded_or_not_attacked(king: u8, queen: u8, black: u8) -> bool {
    adjacent(king, queen) || !adjacent(black, queen)
}

fn reach_support(king: u8, queen: u8, black: u8, target: u8, legal: &[Move]) -> Vec<Move> {
    let steps = king_steps(king, queen, black, legal);
    let minimum = steps.iter().map(|&(k, _)| chebyshev(k, target)).min();
    steps
        .into_iter()
        .filter(|&(k, _)| Some(chebyshev(k, target)) == minimum)
        .collect()
}

fn chebyshev(a: u8, b: u8) -> i32 {
    (file_of(a) - file_of(b))
        .abs()
        .max((rank_of(a) - rank_of(b)).abs())
}
