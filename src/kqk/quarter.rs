//! Unconnected quarter-board development draft: phases two through five.
//! No other method's controller is consulted. Startup/building are not implemented.
//! An empty A1 move set skips phase two; an empty R move set is a real gap.

use super::geometry::{Cage, FinishSquares, corner_finish_squares, final_squares};
use super::position::{legal_wtm, white_moves};
use crate::board::{adjacent, file_of, rank_of, square_at};
use std::collections::VecDeque;

pub type Move = (u8, u8);

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Rule {
    A1,
    R1,
    R2,
    R3,
    R4,
    L1,
    L2,
    L3,
    M1,
    M2,
}

pub fn dimensions(queen: u8, black: u8) -> (i32, i32) {
    let dimension = |q, b| if b < q { q } else { 7 - q };
    (
        dimension(file_of(queen), file_of(black)),
        dimension(rank_of(queen), rank_of(black)),
    )
}

/// Geometric cage, including the post-White-move queen protection condition.
/// Forbidden cages are a separate rule restriction, not part of this definition.
pub fn cage(king: u8, queen: u8, black: u8) -> bool {
    Cage::new(queen, black)
        .is_some_and(|c| !c.contains(king) && (!adjacent(queen, black) || adjacent(queen, king)))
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
            let (files, ranks) = dimensions(q, black);
            k == king
                && q != queen
                && same_side(queen, q, black)
                && cage(k, q, black)
                && files * ranks != 2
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

/// Shortest geometric route to the nearest target, outside the entire cage
/// until the target endpoint. It does not remove temporary Black attacks from
/// the distance metric; actual king moves are separately required to be legal.
pub fn target_distances(queen: u8, black: u8) -> [u8; 64] {
    let c = Cage::new(queen, black).expect("target distances require a cage");
    let targets = shrink_targets(queen, black);
    let mut distances = [u8::MAX; 64];
    let mut pending = VecDeque::new();
    for square in 0..64 {
        if !c.contains(square) && targets.iter().any(|&t| adjacent(square, t)) {
            distances[square as usize] = 1;
            pending.push_back(square);
        }
    }
    while let Some(square) = pending.pop_front() {
        for previous in 0..64 {
            if !c.contains(previous)
                && adjacent(previous, square)
                && distances[previous as usize] == u8::MAX
            {
                distances[previous as usize] = distances[square as usize] + 1;
                pending.push_back(previous);
            }
        }
    }
    distances
}

/// First applicable R1--R4, with every tied candidate retained.
/// R1 exits to line-following or mating; all other rules restart at R1.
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
                && cage(k, q, black)
                && (files == 1 || ranks == 1)
                && files * ranks != 2
        })
        .collect();
    if let Some(minimum) = one_line.iter().map(|&(_, q)| size(q, black)).min() {
        one_line.retain(|&(_, q)| size(q, black) == minimum);
        return (Rule::R1, one_line);
    }
    reduction_moves(king, queen, black)
}

/// R2--R4 within the merged phase. The caller retries R1 after Black replies.
fn reduction_moves(king: u8, queen: u8, black: u8) -> (Rule, Vec<Move>) {
    let mut legal = Vec::new();
    white_moves(king, queen, black, &mut legal);
    let shrinking: Vec<_> = legal
        .iter()
        .copied()
        .filter(|&(k, q)| {
            let (files, ranks) = dimensions(q, black);
            k == king
                && distance(queen, q) == 1
                && (file_of(q) == file_of(queen) || rank_of(q) == rank_of(queen))
                && same_side(queen, q, black)
                && cage(k, q, black)
                && files * ranks != 2
                && size(q, black) < size(queen, black)
        })
        .collect();
    if !shrinking.is_empty() {
        return (Rule::R2, shrinking);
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
    // Landing on Black's line is allowed (and can mate); going past it is not.
    (file_of(queen) - file_of(black)) * (file_of(next) - file_of(black)) >= 0
        && (rank_of(queen) - rank_of(black)) * (rank_of(next) - rank_of(black)) >= 0
}

/// L1--L3, including the approved no-passing and closest-available king rules.
/// L1 goes to phase five; L2 and L3 retry L1 after Black's reply.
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
                && cage(k, q, black)
                && (files == 1 || ranks == 1)
                && files * ranks != 2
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
    } else if let Some(minimum) = approaching.iter().map(|&(k, _)| distance(k, support)).min() {
        approaching.retain(|&(k, _)| distance(k, support) == minimum);
    }
    (Rule::L3, approaching)
}

/// M1's fixed queen move or every tied closest outside king destination in M2.
pub fn phase_five_moves(king: u8, queen: u8, black: u8) -> (Rule, Vec<Move>) {
    if !legal_wtm(king, queen, black) {
        return (Rule::M1, Vec::new());
    }
    let Some(finish) = final_squares(king, queen, black) else {
        return (Rule::M1, Vec::new());
    };
    let mut legal = Vec::new();
    white_moves(king, queen, black, &mut legal);
    if king == finish.support_mating_square {
        let movement = (king, finish.mating_square);
        return (
            Rule::M1,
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
    (Rule::M2, approaching)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn r2_rejects_the_guarded_check_that_builds_a_forbidden_cage() {
        // Kb5/Qc6 v Ka7: Qb6+ is legal and guarded, but forces Ka8
        // into the forbidden two-square cage. Cage safety alone is insufficient.
        let (king, queen, black, next_queen) = (33, 42, 48, 41);
        let mut legal = Vec::new();
        white_moves(king, queen, black, &mut legal);
        assert!(legal.contains(&(king, next_queen)));
        assert!(cage(king, next_queen, black));
        assert_eq!(dimensions(next_queen, black), (1, 2));
        let (_, moves) = reduction_moves(king, queen, black);
        assert!(!moves.contains(&(king, next_queen)));
    }
}
