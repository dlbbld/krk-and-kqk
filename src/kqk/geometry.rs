//! Shared KQK rectangle and final-confinement mechanics; no playing priorities.
use super::position::black_moves;
use crate::board::{adjacent, file_of, is_corner, rank_of, square_at};
type Move = (u8, u8);
pub struct Cage {
    left: i32,
    right: i32,
    bottom: i32,
    top: i32,
    queen_file: i32,
    queen_rank: i32,
}

impl Cage {
    pub fn new(queen: u8, black: u8) -> Option<Self> {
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

    pub fn contains(&self, square: u8) -> bool {
        let (file, rank) = (file_of(square), rank_of(square));
        let interior =
            (self.left..=self.right).contains(&file) && (self.bottom..=self.top).contains(&rank);
        let file_wall = file == self.queen_file && (self.bottom..=self.top).contains(&rank);
        let rank_wall = rank == self.queen_rank && (self.left..=self.right).contains(&file);
        interior || file_wall || rank_wall || square == square_at(self.queen_file, self.queen_rank)
    }

    pub fn size(&self) -> i32 {
        (self.right - self.left + 1) * (self.top - self.bottom + 1)
    }
}

pub fn valid_cage(king: u8, queen: u8, black: u8) -> Option<Cage> {
    let cage = Cage::new(queen, black)?;
    if cage.contains(king) || (adjacent(queen, black) && !adjacent(queen, king)) {
        return None;
    }
    (cage.size() > 2).then_some(cage)
}

pub fn king_steps(king: u8, queen: u8, black: u8, legal: &[Move]) -> Vec<Move> {
    let cage = Cage::new(queen, black);
    legal
        .iter()
        .copied()
        .filter(|&(k, q)| {
            q == queen && k != king && cage.as_ref().is_some_and(|cage| !cage.contains(k))
        })
        .collect()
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

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub struct FinishSquares {
    pub cage_lock_square: u8,
    pub support_mating_square: u8,
    pub mating_square: u8,
}

/// Reflect the three finishing squares from a corner; no playing priorities.
pub fn corner_finish_squares(corner: u8, along_rank: bool) -> FinishSquares {
    let (file, rank) = (file_of(corner), rank_of(corner));
    let df = if file == 0 { 1 } else { -1 };
    let dr = if rank == 0 { 1 } else { -1 };
    let at = |f, r| square_at(file + df * f, rank + dr * r);
    FinishSquares {
        cage_lock_square: if along_rank { at(3, 1) } else { at(1, 3) },
        support_mating_square: if along_rank { at(1, 2) } else { at(2, 1) },
        mating_square: at(1, 1),
    }
}

pub fn final_squares(king: u8, queen: u8, black: u8) -> Option<FinishSquares> {
    valid_cage(king, queen, black)?;
    let (corner, other) = corner_pair(king, queen, black)?;
    Some(corner_finish_squares(
        corner,
        rank_of(corner) == rank_of(other),
    ))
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

fn manhattan(a: u8, b: u8) -> i32 {
    (file_of(a) - file_of(b)).abs() + (rank_of(a) - rank_of(b)).abs()
}

#[cfg(test)]
mod tests {
    use super::Cage;

    #[test]
    fn cage_size_counts_interior_squares_including_black() {
        for queen in 0..64 {
            for black in 0..64 {
                if let Some(cage) = Cage::new(queen, black) {
                    let squares = (0..64)
                        .filter(|&square| {
                            cage.contains(square)
                                && super::file_of(square) != cage.queen_file
                                && super::rank_of(square) != cage.queen_rank
                        })
                        .count();
                    assert!(cage.contains(black));
                    assert_eq!(cage.size(), squares as i32);
                }
            }
        }
    }
}
