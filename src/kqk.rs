//! KQK method: `docs/kqk-cage-knight-method.md#the-rules`.
//!
//! The named rules are evaluated in instruction order. A result contains every
//! move permitted by the selected instruction.

pub mod position;
use crate::board::{adjacent, file_of, rank_of, square_at};
use position::{black_moves, legal_wtm, queen_hits, white_moves};

pub type Move = (u8, u8);

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Rule {
    Q1,
    M1,
    F1,
    F2,
    F3,
    C1,
    C2,
    C3,
    L1,
    L2,
    L3,
    L4,
    H1,
    H2,
    H3,
    H4,
}

pub const RULES: [Rule; 16] = [
    Rule::Q1,
    Rule::M1,
    Rule::F1,
    Rule::F2,
    Rule::F3,
    Rule::C1,
    Rule::C2,
    Rule::C3,
    Rule::L1,
    Rule::L2,
    Rule::L3,
    Rule::L4,
    Rule::H1,
    Rule::H2,
    Rule::H3,
    Rule::H4,
];

impl Rule {
    pub fn label(self) -> &'static str {
        match self {
            Self::Q1 => "Q1 Mate in at most two moves",
            Self::M1 => "M1 Mate in one",
            Self::F1 => "F1 Reach the target band",
            Self::F2 => "F2 Reduce target-band distance",
            Self::F3 => "F3 Keep target-band distance",
            Self::C1 => "C1 Build a cage",
            Self::C2 => "C2 Empty edge line",
            Self::C3 => "C3 Safe corner",
            Self::L1 => "L1 Make an L cage",
            Self::L2 => "L2 Shrink the cage",
            Self::L3 => "L3 Reduce king distance",
            Self::L4 => "L4 Keep king distance",
            Self::H1 => "H1 Edge to interior L cage",
            Self::H2 => "H2 Make an L cage or the final cage",
            Self::H3 => "H3 King march",
            Self::H4 => "H4 Keep king distance",
        }
    }
}

#[derive(Clone, Copy, Debug, PartialEq, Eq, Hash)]
pub enum Phase {
    Quick(u8),
    BuildCage,
    ReachLCage,
    HoldLCage,
    ReachBand,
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
                Phase::Quick(2)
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
        if let Phase::Quick(remaining) = self.phase {
            let next_phase = if remaining == 2 {
                Phase::Quick(1)
            } else {
                Phase::Mate
            };
            return actions(Rule::Q1, quick_moves(black, remaining, &legal), next_phase);
        }
        let band = target_band(king, queen, black);
        if self.phase == Phase::Mate || band.as_ref().is_some_and(|band| band.contains(&king)) {
            return actions(Rule::M1, mate_moves(black, &legal), Phase::Mate);
        }
        if let Some(band) = band {
            let (rule, moves) = reach_band(king, queen, black, &band, &legal);
            let mut choices = actions(rule, moves, Phase::ReachBand);
            for action in &mut choices {
                if band.contains(&action.movement.0) {
                    action.next_phase = Phase::Mate;
                }
            }
            return choices;
        }
        let phase = match self.phase {
            Phase::BuildCage => starting_phase(king, queen, black),
            Phase::ReachLCage if knight_distance(queen, black) => Phase::HoldLCage,
            phase => phase,
        };
        let (rule, moves) = match phase {
            Phase::BuildCage => build_cage(king, queen, black, &legal),
            Phase::ReachLCage => reach_l_cage(king, queen, black, &legal),
            Phase::HoldLCage => hold_l_cage(king, queen, black, &legal),
            Phase::Quick(_) | Phase::ReachBand | Phase::Mate => return Vec::new(),
        };
        let next_phase = match rule {
            Rule::L1 => Phase::HoldLCage,
            _ => phase,
        };
        let mut choices = actions(rule, moves, next_phase);
        if rule == Rule::C1 {
            for action in &mut choices {
                action.next_phase = starting_phase(action.movement.0, action.movement.1, black);
            }
        } else if phase == Phase::HoldLCage {
            for action in &mut choices {
                if let Some(band) = target_band(action.movement.0, action.movement.1, black) {
                    action.next_phase = if band.contains(&action.movement.0) {
                        Phase::Mate
                    } else {
                        Phase::ReachBand
                    };
                }
            }
        }
        choices
    }

    /// Record completion before Black replies; Black can leave knight distance.
    pub fn advance(&mut self, action: Action) {
        self.phase = action.next_phase;
    }
}

fn starting_phase(king: u8, queen: u8, black: u8) -> Phase {
    if let Some(band) = target_band(king, queen, black) {
        if band.contains(&king) {
            Phase::Mate
        } else {
            Phase::ReachBand
        }
    } else if valid_cage(king, queen, black).is_none() {
        Phase::BuildCage
    } else if knight_distance(queen, black) {
        Phase::HoldLCage
    } else {
        Phase::ReachLCage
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

struct Cage {
    left: i32,
    right: i32,
    bottom: i32,
    top: i32,
    queen_file: i32,
    queen_rank: i32,
}

impl Cage {
    fn new(queen: u8, black: u8) -> Option<Self> {
        let (queen_file, queen_rank) = (file_of(queen), rank_of(queen));
        if queen_file == file_of(black) || queen_rank == rank_of(black) {
            return None;
        }
        let (left, right) = if file_of(black) < queen_file {
            (0, queen_file - 1)
        } else {
            (queen_file + 1, 7)
        };
        let (bottom, top) = if rank_of(black) < queen_rank {
            (0, queen_rank - 1)
        } else {
            (queen_rank + 1, 7)
        };
        Some(Self {
            left,
            right,
            bottom,
            top,
            queen_file,
            queen_rank,
        })
    }

    fn contains(&self, square: u8) -> bool {
        let (file, rank) = (file_of(square), rank_of(square));
        let interior =
            (self.left..=self.right).contains(&file) && (self.bottom..=self.top).contains(&rank);
        let file_wall = file == self.queen_file && (self.bottom..=self.top).contains(&rank);
        let rank_wall = rank == self.queen_rank && (self.left..=self.right).contains(&file);
        interior || file_wall || rank_wall || square == square_at(self.queen_file, self.queen_rank)
    }

    fn size(&self) -> i32 {
        (self.right - self.left + 2) * (self.top - self.bottom + 2)
    }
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
    let cages = cage_moves(king, queen, black, true, legal);
    if !cages.is_empty() {
        return (Rule::C1, destinations(king, &cages));
    }
    let empty_edge = |square| {
        [0, 7].into_iter().any(|edge| {
            (file_of(square) == edge && file_of(king) != edge && file_of(black) != edge)
                || (rank_of(square) == edge && rank_of(king) != edge && rank_of(black) != edge)
        })
    };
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

fn reach_l_cage(king: u8, queen: u8, black: u8, legal: &[Move]) -> (Rule, Vec<Move>) {
    let Some(cage) = valid_cage(king, queen, black) else {
        return (Rule::L1, Vec::new());
    };
    let candidates = cage_moves(king, queen, black, false, legal);
    let l_moves = candidates
        .iter()
        .filter(|c| knight_distance(c.square, black))
        .map(|c| (king, c.square))
        .collect::<Vec<_>>();
    if !l_moves.is_empty() {
        return (Rule::L1, l_moves);
    }
    let shrinks = candidates
        .iter()
        .filter(|c| c.size < cage.size())
        .map(|c| (king, c.square))
        .collect::<Vec<_>>();
    if !shrinks.is_empty() {
        return (Rule::L2, shrinks);
    }
    let steps = king_steps(king, queen, black, legal);
    let closer = steps
        .iter()
        .copied()
        .filter(|&(k, _)| chebyshev(k, black) < chebyshev(king, black))
        .collect::<Vec<_>>();
    if !closer.is_empty() {
        return (Rule::L3, closer);
    }
    (
        Rule::L4,
        steps
            .into_iter()
            .filter(|&(k, _)| chebyshev(k, black) == chebyshev(king, black))
            .collect(),
    )
}

fn hold_l_cage(king: u8, queen: u8, black: u8, legal: &[Move]) -> (Rule, Vec<Move>) {
    if valid_cage(king, queen, black).is_none() {
        return (Rule::H2, Vec::new());
    }
    if on_edge(queen) {
        let inward = cage_moves(king, queen, black, true, legal)
            .into_iter()
            .filter(|c| {
                !on_edge(c.square)
                    && knight_distance(c.square, black)
                    && (file_of(c.square) == file_of(queen) || rank_of(c.square) == rank_of(queen))
            })
            .map(|c| (king, c.square))
            .collect::<Vec<_>>();
        if !inward.is_empty() {
            return (Rule::H1, inward);
        }
    }
    let candidates = cage_moves(king, queen, black, false, legal);
    let queen_moves = candidates
        .iter()
        .filter(|c| {
            knight_distance(c.square, black) || corner_pair(king, c.square, black).is_some()
        })
        .map(|c| (king, c.square))
        .collect::<Vec<_>>();
    if !queen_moves.is_empty() {
        return (Rule::H2, queen_moves);
    }
    king_march(king, queen, black, legal)
}

fn destinations(king: u8, candidates: &[CageMove]) -> Vec<Move> {
    candidates
        .iter()
        .map(|candidate| (king, candidate.square))
        .collect()
}

fn mate_moves(black: u8, legal: &[Move]) -> Vec<Move> {
    legal
        .iter()
        .copied()
        .filter(|&(next_king, next_queen)| {
            let mut replies = Vec::new();
            black_moves(next_king, next_queen, black, &mut replies);
            replies.is_empty() && queen_hits(next_queen, black, next_king)
        })
        .collect()
}

fn corner_opposition(king: u8, black: u8) -> bool {
    is_corner(black)
        && ((file_of(king) == file_of(black) && (rank_of(king) - rank_of(black)).abs() == 2)
            || (rank_of(king) == rank_of(black) && (file_of(king) - file_of(black)).abs() == 2))
}

/// Every choice completing Q1 within its remaining one or two White moves.
fn quick_moves(black: u8, remaining: u8, legal: &[Move]) -> Vec<Move> {
    if remaining == 1 {
        return mate_moves(black, legal);
    }
    if remaining != 2 {
        return Vec::new();
    }
    legal
        .iter()
        .copied()
        .filter(|&(king, queen)| {
            let mut replies = Vec::new();
            black_moves(king, queen, black, &mut replies);
            if replies.is_empty() {
                return queen_hits(queen, black, king);
            }
            replies.into_iter().all(|(reply, capture)| {
                if capture {
                    return false;
                }
                let mut followups = Vec::new();
                white_moves(king, queen, reply, &mut followups);
                !mate_moves(reply, &followups).is_empty()
            })
        })
        .collect()
}

fn valid_cage(king: u8, queen: u8, black: u8) -> Option<Cage> {
    let cage = Cage::new(queen, black)?;
    if cage.contains(king) {
        return None;
    }
    let available = (0..64)
        .filter(|&square| {
            square != queen
                && cage.contains(square)
                && !adjacent(king, square)
                && !queen_hits(queen, square, king)
        })
        .take(2)
        .count();
    (available >= 2).then_some(cage)
}

struct CageMove {
    square: u8,
    size: i32,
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
            if adjacent(next_queen, black) && !adjacent(next_queen, king) {
                return None;
            }
            if !allow_crossing && !same_side(queen, next_queen, black) {
                return None;
            }
            valid_cage(king, next_queen, black).map(|cage| CageMove {
                square: next_queen,
                size: cage.size(),
            })
        })
        .collect()
}

fn king_steps(king: u8, queen: u8, black: u8, legal: &[Move]) -> Vec<Move> {
    let cage = Cage::new(queen, black);
    legal
        .iter()
        .copied()
        .filter(|&(k, q)| {
            q == queen && k != king && cage.as_ref().is_some_and(|cage| !cage.contains(k))
        })
        .collect()
}

fn king_march(king: u8, queen: u8, black: u8, legal: &[Move]) -> (Rule, Vec<Move>) {
    let candidates = king_steps(king, queen, black, legal);
    let closer = candidates
        .iter()
        .copied()
        .filter(|&(k, _)| manhattan(k, black) < manhattan(king, black))
        .collect::<Vec<_>>();
    if !closer.is_empty() {
        return (Rule::H3, closer);
    }
    (
        Rule::H4,
        candidates
            .into_iter()
            .filter(|&(k, _)| chebyshev(k, black) == chebyshev(king, black))
            .collect(),
    )
}

/// Corner and neighbouring edge square, when they are Black's two-square confinement.
fn corner_pair(king: u8, queen: u8, black: u8) -> Option<(u8, u8)> {
    let mut replies = Vec::new();
    black_moves(king, queen, black, &mut replies);
    if replies.len() != 1 || replies[0].1 {
        return None;
    }
    let other = replies[0].0;
    if manhattan(black, other) != 1 {
        return None;
    }
    let mut return_moves = Vec::new();
    black_moves(king, queen, other, &mut return_moves);
    if return_moves != vec![(black, false)] {
        return None;
    }
    if is_corner(black) {
        Some((black, other))
    } else if is_corner(other) {
        Some((other, black))
    } else {
        None
    }
}

pub fn target_band(king: u8, queen: u8, black: u8) -> Option<Vec<u8>> {
    valid_cage(king, queen, black)?;
    let (corner, other) = corner_pair(king, queen, black)?;
    let (file, rank) = (file_of(corner), rank_of(corner));
    let inward_file = if file == 0 { 1 } else { -1 };
    let inward_rank = if rank == 0 { 1 } else { -1 };
    Some(if file_of(corner) == file_of(other) {
        vec![
            square_at(file + 2 * inward_file, rank),
            square_at(file + 2 * inward_file, rank_of(other)),
            square_at(file + 2 * inward_file, rank + 2 * inward_rank),
        ]
    } else {
        vec![
            square_at(file, rank + 2 * inward_rank),
            square_at(file_of(other), rank + 2 * inward_rank),
            square_at(file + 2 * inward_file, rank + 2 * inward_rank),
        ]
    })
}

fn reach_band(king: u8, queen: u8, black: u8, band: &[u8], legal: &[Move]) -> (Rule, Vec<Move>) {
    let steps = king_steps(king, queen, black, legal);
    let on_band = steps
        .iter()
        .copied()
        .filter(|&(k, _)| band.contains(&k))
        .collect::<Vec<_>>();
    if !on_band.is_empty() {
        return (Rule::F1, on_band);
    }
    let distance = |k| {
        band.iter()
            .map(|&target| chebyshev(k, target))
            .min()
            .unwrap()
    };
    let current = distance(king);
    let closer = steps
        .iter()
        .copied()
        .filter(|&(k, _)| distance(k) < current)
        .collect::<Vec<_>>();
    if !closer.is_empty() {
        return (Rule::F2, closer);
    }
    (
        Rule::F3,
        steps
            .into_iter()
            .filter(|&(k, _)| distance(k) == current)
            .collect(),
    )
}

fn knight_distance(a: u8, b: u8) -> bool {
    matches!(
        (
            (file_of(a) - file_of(b)).abs(),
            (rank_of(a) - rank_of(b)).abs()
        ),
        (1, 2) | (2, 1)
    )
}
fn manhattan(a: u8, b: u8) -> i32 {
    (file_of(a) - file_of(b)).abs() + (rank_of(a) - rank_of(b)).abs()
}
fn chebyshev(a: u8, b: u8) -> i32 {
    (file_of(a) - file_of(b))
        .abs()
        .max((rank_of(a) - rank_of(b)).abs())
}
fn on_edge(square: u8) -> bool {
    matches!(file_of(square), 0 | 7) || matches!(rank_of(square), 0 | 7)
}
fn is_corner(square: u8) -> bool {
    matches!(file_of(square), 0 | 7) && matches!(rank_of(square), 0 | 7)
}
fn same_side(old: u8, new: u8, black: u8) -> bool {
    (file_of(old) - file_of(black)).signum() == (file_of(new) - file_of(black)).signum()
        && (rank_of(old) - rank_of(black)).signum() == (rank_of(new) - rank_of(black)).signum()
}
#[cfg(test)]
mod tests {
    use super::Cage;

    #[test]
    fn cage_size_counts_every_square_including_the_walls() {
        for queen in 0..64 {
            for black in 0..64 {
                if let Some(cage) = Cage::new(queen, black) {
                    let squares = (0..64).filter(|&square| cage.contains(square)).count();
                    assert_eq!(cage.size(), squares as i32);
                }
            }
        }
    }
}
