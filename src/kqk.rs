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
    M1,
    F1,
    C1,
    C2,
    C3,
    C4,
    K1,
    K2,
}

pub const RULES: [Rule; 8] = [
    Rule::M1,
    Rule::F1,
    Rule::C1,
    Rule::C2,
    Rule::C3,
    Rule::C4,
    Rule::K1,
    Rule::K2,
];

impl Rule {
    pub fn label(self) -> &'static str {
        match self {
            Self::M1 => "M1 Mate in one",
            Self::F1 => "F1 Corner finish",
            Self::C1 => "C1 Build a cage",
            Self::C2 => "C2 Hold an L cage",
            Self::C3 => "C3 Leave a non-L cage",
            Self::C4 => "C4 Final cage",
            Self::K1 => "K1 King march",
            Self::K2 => "K2 Knight-post step",
        }
    }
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
        (self.right - self.left + 1) * (self.top - self.bottom + 1)
    }
}

/// The selected instruction and all moves it permits. An empty set is a rule gap.
pub fn rule_moves(king: u8, queen: u8, black: u8) -> (Option<Rule>, Vec<Move>) {
    if !legal_wtm(king, queen, black) {
        return (None, Vec::new());
    }
    let mut legal = Vec::new();
    white_moves(king, queen, black, &mut legal);

    let mates = mate_moves(king, black, &legal);
    if !mates.is_empty() {
        return result(Rule::M1, mates);
    }

    if let Some(band) = target_band(king, queen, black) {
        return result(Rule::F1, finish_moves(king, queen, black, &band, &legal));
    }

    let current = valid_cage(king, queen, black);
    let candidates = cage_moves(king, queen, black, current.is_some(), &legal);
    let mut l_moves: Vec<_> = candidates
        .iter()
        .filter(|candidate| knight_distance(candidate.square, black))
        .map(|candidate| (king, candidate.square))
        .collect();

    if current.is_none() && !candidates.is_empty() {
        return result(
            Rule::C1,
            if l_moves.is_empty() {
                candidates
                    .iter()
                    .map(|candidate| (king, candidate.square))
                    .collect()
            } else {
                l_moves
            },
        );
    }

    // C4 is the stated exception to C2 and takes priority once a cage exists.
    if current.is_some() && corner_scope(black).is_some() {
        let final_moves: Vec<_> = candidates
            .iter()
            .filter(|candidate| corner_pair(king, candidate.square, black).is_some())
            .map(|candidate| (king, candidate.square))
            .collect();
        if !final_moves.is_empty() {
            return result(Rule::C4, final_moves);
        }
    }

    if let Some(cage) = current {
        if knight_distance(queen, black) {
            l_moves.retain(|&(_, next_queen)| {
                same_side(queen, next_queen, black)
                    || valid_cage(king, next_queen, black)
                        .is_some_and(|next| next.size() < cage.size())
            });
        }
        if !l_moves.is_empty() {
            return result(
                if knight_distance(queen, black) {
                    Rule::C2
                } else {
                    Rule::C3
                },
                l_moves,
            );
        }
        if !knight_distance(queen, black) {
            let shrinks: Vec<_> = candidates
                .iter()
                .filter(|candidate| candidate.size < cage.size())
                .map(|candidate| (king, candidate.square))
                .collect();
            if !shrinks.is_empty() {
                return result(Rule::C3, shrinks);
            }
        }
    }

    king_march(king, queen, black, &legal)
}

fn result(rule: Rule, mut moves: Vec<Move>) -> (Option<Rule>, Vec<Move>) {
    moves.sort_unstable();
    moves.dedup();
    (Some(rule), moves)
}

fn mate_moves(king: u8, black: u8, legal: &[Move]) -> Vec<Move> {
    let mates: Vec<_> = legal
        .iter()
        .copied()
        .filter(|&(next_king, next_queen)| {
            let mut replies = Vec::new();
            black_moves(next_king, next_queen, black, &mut replies);
            replies.is_empty() && queen_hits(next_queen, black, next_king)
        })
        .collect();
    let embrace: Vec<_> = mates
        .iter()
        .copied()
        .filter(|&(next_king, next_queen)| {
            next_king == king
                && on_edge(black)
                && adjacent(next_queen, king)
                && manhattan(next_queen, black) == 1
        })
        .collect();
    if embrace.is_empty() { mates } else { embrace }
}

fn valid_cage(king: u8, queen: u8, black: u8) -> Option<Cage> {
    let cage = Cage::new(queen, black)?;
    if cage.contains(king) {
        return None;
    }
    let mut replies = Vec::new();
    black_moves(king, queen, black, &mut replies);
    (!replies.is_empty()).then_some(cage)
}

struct CageMove {
    square: u8,
    size: i32,
}

fn cage_moves(king: u8, queen: u8, black: u8, has_cage: bool, legal: &[Move]) -> Vec<CageMove> {
    let can_cross = on_edge(queen) && knight_distance(queen, black);
    let corner = is_corner(black).then_some(black);
    legal
        .iter()
        .filter_map(|&(next_king, next_queen)| {
            if next_king != king {
                return None;
            }
            if adjacent(next_queen, black) && !adjacent(next_queen, king) {
                return None;
            }
            if has_cage && !can_cross && !same_side(queen, next_queen, black) {
                return None;
            }
            if corner.is_some_and(|corner| knight_distance(next_queen, corner)) {
                return None;
            }
            valid_cage(king, next_queen, black).map(|cage| CageMove {
                square: next_queen,
                size: cage.size(),
            })
        })
        .collect()
}

fn king_march(king: u8, queen: u8, black: u8, legal: &[Move]) -> (Option<Rule>, Vec<Move>) {
    let cage = Cage::new(queen, black).filter(|cage| !cage.contains(king));
    let candidates: Vec<_> = legal
        .iter()
        .copied()
        .filter(|&(next_king, next_queen)| {
            next_queen == queen
                && next_king != king
                && cage.as_ref().is_none_or(|cage| !cage.contains(next_king))
        })
        .collect();
    let closer: Vec<_> = candidates
        .iter()
        .copied()
        .filter(|&(next_king, _)| manhattan(next_king, black) < manhattan(king, black))
        .collect();
    if !closer.is_empty() {
        return result(Rule::K1, closer);
    }
    result(
        Rule::K2,
        candidates
            .into_iter()
            .filter(|&(next_king, _)| knight_distance(next_king, black))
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

fn finish_moves(king: u8, queen: u8, black: u8, band: &[u8], legal: &[Move]) -> Vec<Move> {
    let cage = Cage::new(queen, black);
    let steps: Vec<_> = legal
        .iter()
        .copied()
        .filter(|&(next_king, next_queen)| {
            next_queen == queen
                && next_king != king
                && cage.as_ref().is_none_or(|cage| !cage.contains(next_king))
        })
        .collect();
    let distance = |square| {
        band.iter()
            .map(|&target| chebyshev(square, target))
            .min()
            .unwrap()
    };
    let nearest = steps
        .iter()
        .map(|&(next_king, _)| distance(next_king))
        .min();
    steps
        .into_iter()
        .filter(|&(next_king, _)| Some(distance(next_king)) == nearest)
        .collect()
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
fn corner_scope(black: u8) -> Option<u8> {
    [
        square_at(0, 0),
        square_at(7, 0),
        square_at(0, 7),
        square_at(7, 7),
    ]
    .into_iter()
    .find(|&corner| manhattan(black, corner) <= 1)
}
