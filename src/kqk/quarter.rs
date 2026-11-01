//! Unconnected quarter-board development draft: `docs/methods/kqk-quarter-board-method.md`.
//! `Play` follows phases one to five and each rule's written continuation.
//! No other method's controller is consulted. Where the text supplies no
//! move, the controller supplies none, so the gap shows in the measurement.

use super::geometry::{Cage, FinishSquares, corner_finish_squares, final_squares};
use super::position::{legal_wtm, white_moves};
use crate::board::{adjacent, empty_edge_line, file_of, is_corner, rank_of, square_at};

pub type Move = (u8, u8);

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Rule {
    B1,
    B2,
    B3,
    B4,
    A1,
    R1,
    R2,
    R3,
    R4,
    L1,
    L2,
    L3,
    L4,
    M1,
    M2,
    R5,
    R5Queen,
}

pub const RULES: [Rule; 17] = [
    Rule::B1,
    Rule::B2,
    Rule::B3,
    Rule::B4,
    Rule::A1,
    Rule::R1,
    Rule::R2,
    Rule::R5,
    Rule::R5Queen,
    Rule::R3,
    Rule::R4,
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
            Self::B1 => "1.1 Build with the queen",
            Self::B2 => "1.2 Enter an empty edge line",
            Self::B3 => "1.3 Go to a corner",
            Self::B4 => "1.4 Go to another corner",
            Self::A1 => "2.1 Shrink as much as possible",
            Self::R1 => "3.1 Make the one-line quarter cage",
            Self::R2 => "3.2 Shrink by one square",
            Self::R3 => "3.4 Approach a queen shrink target",
            Self::R4 => "3.5 Keep supporting a queen shrink target",
            Self::L1 => "4.1 Reach the cage lock square",
            Self::L2 => "4.2 Follow along the line",
            Self::L3 => "4.3 Approach the support mating square",
            Self::L4 => "4.4 Temporarily leave the support mating square",
            Self::M1 => "5.1 Reach the support mating square",
            Self::M2 => "5.2 Mate",
            Self::R5 => "3.3 Shrink with king and queen",
            Self::R5Queen => "3.3(2) Restore the quarter cage",
        }
    }
}

/// What the last instruction said to do after Black's reply.
#[derive(Clone, Copy, Debug, PartialEq, Eq, Hash)]
pub enum Next {
    /// "Proceed to phase n": enter the first phase from n whose entry holds.
    Proceed(u8),
    /// "Continue with B1", "R1", "L1" or "M1".
    B1,
    R1,
    L1,
    M,
    /// R1: "proceed to phase five if there is a final cage; otherwise phase four".
    AfterR1,
    /// B1: "proceed to phase four if there is a one-line quarter cage;
    /// otherwise proceed to phase two".
    AfterB1,
    /// B2: proceed to phase two if Black's reply has made a cage; otherwise B1.
    AfterB2,
    /// Rule 3.3: complete the pending queen restoration after the king step.
    RestoreQuarter,
    /// Play has ended in mate.
    Done,
}

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub struct Action {
    pub movement: Move,
    pub rule: Rule,
    pub next: Next,
}

#[derive(Clone, Copy, Debug, PartialEq, Eq, Hash)]
pub struct Play {
    next: Next,
}

impl Play {
    /// "Start with the first phase. Enter a phase if its entry condition holds."
    pub fn new(_king: u8, _queen: u8, _black: u8) -> Self {
        Self {
            next: Next::Proceed(1),
        }
    }
    pub fn next(self) -> Next {
        self.next
    }
    /// A state remembering a given continuation, for inspection and tests.
    pub fn with_next(next: Next) -> Self {
        Self { next }
    }
    pub fn moves(self, king: u8, queen: u8, black: u8) -> Vec<Action> {
        if !legal_wtm(king, queen, black) {
            return Vec::new();
        }
        let (rule, moves, next) = match self.next {
            Next::Proceed(phase) => match (phase..=5).find(|&p| entry(p, king, queen, black)) {
                Some(p) => phase_moves(p, king, queen, black),
                None => return Vec::new(),
            },
            Next::B1 => with_next(phase_one_moves(king, queen, black)),
            Next::R1 => with_next(phase_three_moves(king, queen, black)),
            Next::L1 => with_next(phase_four_moves(king, queen, black)),
            Next::M => with_next(phase_five_moves(king, queen, black)),
            Next::AfterB1 => {
                let (files, ranks) = dimensions(queen, black);
                let one_line = cage(king, queen, black) && (files == 1 || ranks == 1);
                let next = Next::Proceed(if one_line { 4 } else { 2 });
                return Self::with_next(next).moves(king, queen, black);
            }
            Next::AfterB2 => {
                let next = if cage(king, queen, black) {
                    Next::Proceed(2)
                } else {
                    Next::B1
                };
                return Self::with_next(next).moves(king, queen, black);
            }
            Next::AfterR1 => {
                let phase = if phase_five_entry(king, queen, black) {
                    5
                } else {
                    4
                };
                match (phase..=5).find(|&p| entry(p, king, queen, black)) {
                    Some(p) => phase_moves(p, king, queen, black),
                    None => return Vec::new(),
                }
            }
            Next::RestoreQuarter => {
                let mut legal = Vec::new();
                white_moves(king, queen, black, &mut legal);
                return legal
                    .into_iter()
                    .filter(|&(k, q)| {
                        k == king
                            && q != queen
                            && adjacent(king, q)
                            && cage(k, q, black)
                            && same_side(queen, q, black)
                            && (file_of(q) == file_of(queen) || rank_of(q) == rank_of(queen))
                    })
                    .map(|movement| {
                        let (files, ranks) = dimensions(movement.1, black);
                        // As in KRK, determine the continuation after the restoring
                        // piece move, and follow it after Black replies.
                        let next = if files == 1 || ranks == 1 {
                            Next::Proceed(4)
                        } else {
                            Next::R1
                        };
                        Action {
                            movement,
                            rule: Rule::R5Queen,
                            next,
                        }
                    })
                    .collect();
            }
            Next::Done => return Vec::new(),
        };
        moves
            .into_iter()
            .map(|movement| Action {
                movement,
                rule,
                next,
            })
            .collect()
    }
    pub fn advance(&mut self, action: Action) {
        self.next = action.next;
    }
}

/// Phase entry conditions, with White to move.
pub fn entry(phase: u8, king: u8, queen: u8, black: u8) -> bool {
    match phase {
        1 => !cage(king, queen, black),
        2 => cage(king, queen, black) && !phase_two_moves(king, queen, black).is_empty(),
        3 => phase_three_entry(king, queen, black),
        4 => phase_four_entry(king, queen, black),
        5 => phase_five_entry(king, queen, black),
        _ => false,
    }
}

fn phase_moves(phase: u8, king: u8, queen: u8, black: u8) -> (Rule, Vec<Move>, Next) {
    match phase {
        1 => with_next(phase_one_moves(king, queen, black)),
        2 => (
            Rule::A1,
            phase_two_moves(king, queen, black),
            Next::Proceed(3),
        ),
        3 => with_next(phase_three_moves(king, queen, black)),
        4 => with_next(phase_four_moves(king, queen, black)),
        _ => with_next(phase_five_moves(king, queen, black)),
    }
}

/// Each rule's written continuation.
fn with_next((rule, moves): (Rule, Vec<Move>)) -> (Rule, Vec<Move>, Next) {
    let next = match rule {
        Rule::B1 => Next::AfterB1,
        Rule::B2 => Next::AfterB2,
        Rule::B3 | Rule::B4 => Next::B1,
        Rule::A1 => Next::Proceed(3),
        Rule::R1 => Next::AfterR1,
        Rule::R2 | Rule::R3 | Rule::R4 => Next::R1,
        Rule::L1 => Next::Proceed(5),
        Rule::L2 | Rule::L3 | Rule::L4 => Next::L1,
        Rule::M1 => Next::M,
        Rule::M2 => Next::Done,
        Rule::R5 => Next::RestoreQuarter,
        Rule::R5Queen => unreachable!("restoration owns its continuation"),
    };
    (rule, moves, next)
}

pub fn phase_four_entry(king: u8, queen: u8, black: u8) -> bool {
    let (files, ranks) = dimensions(queen, black);
    cage(king, queen, black) && (files == 1 || ranks == 1) && !phase_five_entry(king, queen, black)
}

/// B1-B4. B1 takes any queen move making a cage.
pub fn phase_one_moves(king: u8, queen: u8, black: u8) -> (Rule, Vec<Move>) {
    let mut legal = Vec::new();
    white_moves(king, queen, black, &mut legal);
    let queen_moves: Vec<_> = legal.into_iter().filter(|&(k, _)| k == king).collect();
    let building: Vec<_> = queen_moves
        .iter()
        .copied()
        .filter(|&(k, q)| queen_safe(k, q, black) && cage(k, q, black))
        .collect();
    if !building.is_empty() {
        return (Rule::B1, building);
    }
    if !empty_edge_line(queen, king, black) {
        let edge: Vec<_> = queen_moves
            .iter()
            .copied()
            .filter(|&(_, q)| !adjacent(q, black) && empty_edge_line(q, king, black))
            .collect();
        if !edge.is_empty() {
            return (Rule::B2, edge);
        }
    }
    let corners = queen_moves
        .into_iter()
        .filter(|&(_, q)| is_corner(q) && !adjacent(q, black))
        .collect();
    (if is_corner(queen) { Rule::B4 } else { Rule::B3 }, corners)
}

pub fn dimensions(queen: u8, black: u8) -> (i32, i32) {
    let dimension = |q, b| if b < q { q } else { 7 - q };
    (
        dimension(file_of(queen), file_of(black)),
        dimension(rank_of(queen), rank_of(black)),
    )
}

/// Purely geometric cage; safety is stated in the individual queen-moving rules.
/// A block with the queen a knight's move from its corner (six squares) is not a cage.
pub fn cage(king: u8, queen: u8, black: u8) -> bool {
    Cage::new(queen, black).is_some_and(|c| !c.contains(king) && c.size() != 6)
}

fn queen_safe(king: u8, queen: u8, black: u8) -> bool {
    adjacent(queen, king) || !adjacent(queen, black)
}

pub fn phase_three_entry(king: u8, queen: u8, black: u8) -> bool {
    let (files, ranks) = dimensions(queen, black);
    cage(king, queen, black) && files >= 2 && ranks >= 2
}

fn size(queen: u8, black: u8) -> i32 {
    let (files, ranks) = dimensions(queen, black);
    (files + 1) * (ranks + 1)
}

fn same_side(queen: u8, next: u8, black: u8) -> bool {
    (file_of(queen) - file_of(black)) * (file_of(next) - file_of(black)) > 0
        && (rank_of(queen) - rank_of(black)) * (rank_of(next) - rank_of(black)) > 0
}

fn distance(a: u8, b: u8) -> i32 {
    (file_of(a) - file_of(b))
        .abs()
        .max((rank_of(a) - rank_of(b)).abs())
}

/// A1: every tied minimum inclusive-area cage, including diagonal queen moves.
/// No stalemate filter, minimum-dimension restriction or mating override.
pub fn phase_two_moves(king: u8, queen: u8, black: u8) -> Vec<Move> {
    if !legal_wtm(king, queen, black) || !cage(king, queen, black) {
        return Vec::new();
    }
    let mut legal = Vec::new();
    white_moves(king, queen, black, &mut legal);
    let mut moves: Vec<_> = legal
        .into_iter()
        .filter(|&(k, q)| {
            k == king
                && q != queen
                && same_side(queen, q, black)
                && queen_safe(k, q, black)
                && cage(k, q, black)
                && size(q, black) < size(queen, black)
        })
        .collect();
    if let Some(minimum) = moves.iter().map(|&(_, q)| size(q, black)).min() {
        moves.retain(|&(_, q)| size(q, black) == minimum);
    }
    moves
}

fn shrink_targets(queen: u8, black: u8) -> Vec<u8> {
    let (files, ranks) = dimensions(queen, black);
    let mut targets = Vec::new();
    if files > 1 {
        targets.push((i32::from(queen) + (file_of(black) - file_of(queen)).signum()) as u8);
    }
    if ranks > 1 {
        targets.push((i32::from(queen) + 8 * (rank_of(black) - rank_of(queen)).signum()) as u8);
    }
    targets
}

/// Ordinary king distance to the nearest shrink target for outside king squares.
/// Phase three has both targets; no imagined route or Black-attack filtering is
/// part of this metric. Actual king moves are separately required to be legal.
pub fn target_distances(queen: u8, black: u8) -> [u8; 64] {
    let c = Cage::new(queen, black).expect("target distances require a cage");
    let targets = shrink_targets(queen, black);
    let mut distances = [u8::MAX; 64];
    for square in 0..64 {
        if !c.contains(square) {
            distances[square as usize] = targets
                .iter()
                .map(|&target| distance(square, target) as u8)
                .min()
                .unwrap_or(u8::MAX);
        }
    }
    distances
}

/// First applicable R1, R2, R5, R3 or R4, retaining every tied candidate.
/// R1 exits to line-following or mating. R5 starts the compulsory queen
/// restoration; R2, R3 and R4 restart at R1 after Black replies.
pub fn phase_three_moves(king: u8, queen: u8, black: u8) -> (Rule, Vec<Move>) {
    if !legal_wtm(king, queen, black) || !phase_three_entry(king, queen, black) {
        return (Rule::R2, Vec::new());
    }
    let mut legal = Vec::new();
    white_moves(king, queen, black, &mut legal);
    let mut one_line: Vec<_> = legal
        .into_iter()
        .filter(|&(k, q)| {
            let (files, ranks) = dimensions(q, black);
            k == king
                && q != queen
                && distance(queen, q) == 1
                && queen_safe(k, q, black)
                && cage(k, q, black)
                && (files == 1 || ranks == 1)
        })
        .collect();
    if let Some(minimum) = one_line.iter().map(|&(_, q)| size(q, black)).min() {
        one_line.retain(|&(_, q)| size(q, black) == minimum);
        return (Rule::R1, one_line);
    }
    reduction_moves(king, queen, black)
}

// Rule 3.3: do not step onto a target
// into king opposition when Black is on an edge. Keep the existing support
// instruction if no eligible target step remains. No corner-shape exclusion.
fn edge_opposition(king: u8, black: u8) -> bool {
    let edge = [0, 7].contains(&file_of(black)) || [0, 7].contains(&rank_of(black));
    edge && ((file_of(king) == file_of(black) && (rank_of(king) - rank_of(black)).abs() == 2)
        || (rank_of(king) == rank_of(black) && (file_of(king) - file_of(black)).abs() == 2))
}

/// R2, R5, R3 and R4 within the merged phase. R5 continues with its compulsory
/// queen restoration; the other rules retry R1 after Black replies.
fn reduction_moves(king: u8, queen: u8, black: u8) -> (Rule, Vec<Move>) {
    let mut legal = Vec::new();
    white_moves(king, queen, black, &mut legal);
    let diagonal = square_at(
        file_of(queen) + (file_of(black) - file_of(queen)).signum(),
        rank_of(queen) + (rank_of(black) - rank_of(queen)).signum(),
    );
    let mut shrinking: Vec<_> = legal
        .iter()
        .copied()
        .filter(|&(k, q)| {
            k == king
                && distance(queen, q) == 1
                && (file_of(q) == file_of(queen) || rank_of(q) == rank_of(queen) || q == diagonal)
                && same_side(queen, q, black)
                && queen_safe(k, q, black)
                && cage(k, q, black)
                && size(q, black) < size(queen, black)
        })
        .collect();
    if shrinking.iter().any(|&(_, q)| q == diagonal) {
        shrinking.retain(|&(_, q)| q == diagonal);
    }
    if !shrinking.is_empty() {
        return (Rule::R2, shrinking);
    }
    // Rule 3.3: after the two queen rules, try the king-target manoeuvre
    // before approaching or continuing to support a target.
    let targets = shrink_targets(queen, black);
    let arrivals: Vec<_> = legal
        .iter()
        .copied()
        .filter(|&(k, q)| q == queen && targets.contains(&k) && !edge_opposition(k, black))
        .collect();
    if !arrivals.is_empty() {
        return (Rule::R5, arrivals);
    }
    let c = Cage::new(queen, black).unwrap();
    let distances = target_distances(queen, black);
    let initial = distances[king as usize];
    let targets = shrink_targets(queen, black);
    let rule = if initial > 1 { Rule::R3 } else { Rule::R4 };
    let moves = legal
        .into_iter()
        .filter(|&(k, q)| {
            q == queen
                && k != king
                && !c.contains(k)
                && if initial > 1 {
                    distances[k as usize] < initial
                } else {
                    targets.iter().any(|&t| adjacent(king, t) && adjacent(k, t))
                }
        })
        .collect();
    (rule, moves)
}

/// Finishing row for the current one-line cage. Recomputed while the queen
/// follows the line; the queen and the row stay fixed during phase five.
pub fn line_finish_squares(queen: u8, black: u8) -> Option<FinishSquares> {
    Cage::new(queen, black)?;
    let (files, ranks) = dimensions(queen, black);
    if files != 1 && ranks != 1 {
        return None;
    }
    let corner = square_at(
        if file_of(black) < file_of(queen) {
            0
        } else {
            7
        },
        if rank_of(black) < rank_of(queen) {
            0
        } else {
            7
        },
    );
    Some(corner_finish_squares(corner, ranks == 1))
}

pub fn phase_five_entry(king: u8, queen: u8, black: u8) -> bool {
    final_squares(king, queen, black).is_some()
}

fn not_past_black(queen: u8, next: u8, black: u8) -> bool {
    // L2 also requires retaining a one-line cage, which excludes reaching a Black line.
    (file_of(queen) - file_of(black)) * (file_of(next) - file_of(black)) >= 0
        && (rank_of(queen) - rank_of(black)) * (rank_of(next) - rank_of(black)) >= 0
}

/// L1--L4, including the approved no-passing and closest-available king rules.
/// L1 goes to phase five; L2, L3 and L4 retry L1 after Black's reply.
pub fn phase_four_moves(king: u8, queen: u8, black: u8) -> (Rule, Vec<Move>) {
    if !legal_wtm(king, queen, black)
        || !cage(king, queen, black)
        || phase_five_entry(king, queen, black)
    {
        return (Rule::L1, Vec::new());
    }
    let Some(finish) = line_finish_squares(queen, black) else {
        return (Rule::L1, Vec::new());
    };
    let mut legal = Vec::new();
    white_moves(king, queen, black, &mut legal);
    let lock = finish.cage_lock_square;
    if legal.contains(&(king, lock))
        && (!adjacent(lock, black) || adjacent(lock, king))
        && not_past_black(queen, lock, black)
        && file_of(lock) != file_of(black)
        && rank_of(lock) != rank_of(black)
    {
        return (Rule::L1, vec![(king, lock)]);
    }
    let mut following: Vec<_> = legal
        .iter()
        .copied()
        .filter(|&(k, q)| {
            let (files, ranks) = dimensions(q, black);
            k == king
                && q != queen
                && (file_of(q) == file_of(queen) || rank_of(q) == rank_of(queen))
                && not_past_black(queen, q, black)
                && queen_safe(k, q, black)
                && cage(k, q, black)
                && (files == 1 || ranks == 1)
                && distance(q, lock) < distance(queen, lock)
        })
        .collect();
    if let Some(minimum) = following.iter().map(|&(_, q)| distance(q, lock)).min() {
        following.retain(|&(_, q)| distance(q, lock) == minimum);
        return (Rule::L2, following);
    }
    let c = Cage::new(queen, black).unwrap();
    let mut approaching: Vec<_> = legal
        .into_iter()
        .filter(|&(k, q)| k != king && q == queen && !c.contains(k))
        .collect();
    let support = finish.support_mating_square;
    if king == support {
        approaching.retain(|&(k, _)| distance(k, support) == 1);
        return (Rule::L4, approaching);
    } else if let Some(minimum) = approaching.iter().map(|&(k, _)| distance(k, support)).min() {
        approaching.retain(|&(k, _)| distance(k, support) == minimum);
    }
    (Rule::L3, approaching)
}

/// M1's closest outside king destinations, or M2's fixed queen mate.
pub fn phase_five_moves(king: u8, queen: u8, black: u8) -> (Rule, Vec<Move>) {
    if !legal_wtm(king, queen, black) {
        return (Rule::M2, Vec::new());
    }
    let Some(finish) = final_squares(king, queen, black) else {
        return (Rule::M2, Vec::new());
    };
    let mut legal = Vec::new();
    white_moves(king, queen, black, &mut legal);
    if king == finish.support_mating_square {
        let movement = (king, finish.mating_square);
        return (
            Rule::M2,
            if legal.contains(&movement) {
                vec![movement]
            } else {
                Vec::new()
            },
        );
    }
    let c = Cage::new(queen, black).unwrap();
    let mut approaching: Vec<_> = legal
        .into_iter()
        .filter(|&(k, q)| k != king && q == queen && !c.contains(k))
        .collect();
    if let Some(minimum) = approaching
        .iter()
        .map(|&(k, _)| distance(k, finish.support_mating_square))
        .min()
    {
        approaching.retain(|&(k, _)| distance(k, finish.support_mating_square) == minimum);
    }
    (Rule::M1, approaching)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn r2_rejects_the_guarded_check_onto_a_knight_square_of_the_corner() {
        // Kb5/Qc6 v Ka7: Qb6+ is legal and guarded, but puts the queen a
        // knight's move from a8, so the block is not a cage. Cage safety alone
        // is insufficient.
        let (king, queen, black, next_queen) = (33, 42, 48, 41);
        let mut legal = Vec::new();
        white_moves(king, queen, black, &mut legal);
        assert!(legal.contains(&(king, next_queen)));
        assert!(!cage(king, next_queen, black));
        assert_eq!(dimensions(next_queen, black), (1, 2));
        let (_, moves) = reduction_moves(king, queen, black);
        assert!(!moves.contains(&(king, next_queen)));
    }
}
