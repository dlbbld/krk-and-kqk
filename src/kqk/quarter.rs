//! Unconnected quarter-board development draft: `docs/methods/kqk-quarter-board-method.md`.
//! `Play` follows phases zero to five and each rule's written continuation.
//! No other method's controller is consulted. Where the text supplies no
//! move, the controller supplies none, so the gap shows in the measurement.

use super::geometry::{Cage, FinishSquares, corner_finish_squares, final_squares};
use super::position::{legal_wtm, mate_moves, white_moves};
use crate::board::{
    adjacent, corner_opposition, empty_edge_line, file_of, is_corner, knight_distance, rank_of,
    square_at,
};

pub type Move = (u8, u8);

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Rule {
    ZA1,
    ZB1,
    ZB2,
    ZB3,
    ZB4,
    ZB5,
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
    M1,
    M2,
}

pub const RULES: [Rule; 20] = [
    Rule::ZA1,
    Rule::ZB1,
    Rule::ZB2,
    Rule::ZB3,
    Rule::ZB4,
    Rule::ZB5,
    Rule::B1,
    Rule::B2,
    Rule::B3,
    Rule::B4,
    Rule::A1,
    Rule::R1,
    Rule::R2,
    Rule::R3,
    Rule::R4,
    Rule::L1,
    Rule::L2,
    Rule::L3,
    Rule::M1,
    Rule::M2,
];

impl Rule {
    pub fn label(self) -> &'static str {
        match self {
            Self::ZA1 => "ZA1 Corner opposition mate",
            Self::ZB1 => "ZB1 Shift the queen",
            Self::ZB2 => "ZB2 Leave the blocked line",
            Self::ZB3 => "ZB3 Complete the corner cage",
            Self::ZB4 => "ZB4 Reach the support mating square",
            Self::ZB5 => "ZB5 Mate",
            Self::B1 => "B1 Build with the queen",
            Self::B2 => "B2 Enter an empty edge line",
            Self::B3 => "B3 Go to a corner",
            Self::B4 => "B4 Go to another corner",
            Self::A1 => "A1 Shrink as much as possible",
            Self::R1 => "R1 Make the one-line cage",
            Self::R2 => "R2 Shrink by one square",
            Self::R3 => "R3 Approach a queen shrink target",
            Self::R4 => "R4 Keep supporting a queen shrink target",
            Self::L1 => "L1 Reach the cage lock square",
            Self::L2 => "L2 Follow along the line",
            Self::L3 => "L3 Approach the support mating square",
            Self::M1 => "M1 Reach the support mating square",
            Self::M2 => "M2 Mate",
        }
    }
}

/// What the last instruction said to do after Black's reply.
#[derive(Clone, Copy, Debug, PartialEq, Eq, Hash)]
pub enum Next {
    /// "Proceed to phase n": enter the first phase from n whose entry holds.
    Proceed(u8),
    /// ZB2's "continue with ZB3", remembering the original corner.
    ZB3 {
        corner: u8,
    },
    /// Phase zero B: continue with ZB4, falling through to ZB5 if already supported.
    ZBMate,
    /// "Continue with B1", "R1", "L1" or "M1".
    B1,
    R1,
    L1,
    M,
    /// R1: "proceed to phase five if there is a final cage; otherwise phase four".
    AfterR1,
    /// B2: proceed to phase two if Black's reply has made a cage; otherwise B1.
    AfterB2,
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
    /// "Start with phase zero. Enter a phase if its entry condition holds."
    pub fn new(_king: u8, _queen: u8, _black: u8) -> Self {
        Self {
            next: Next::Proceed(0),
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
            Next::ZB3 { corner } => complete_corner(corner, king, queen, black),
            Next::ZBMate => corner_mate(king, queen, black),
            Next::B1 => with_next(phase_one_moves(king, queen, black)),
            Next::R1 => with_next(phase_three_moves(king, queen, black)),
            Next::L1 => with_next(phase_four_moves(king, queen, black)),
            Next::M => with_next(phase_five_moves(king, queen, black)),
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
        0 => phase_zero_entry(king, queen, black),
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
        0 => corner_start(king, queen, black),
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
        Rule::B1 => Next::Proceed(2),
        Rule::B2 => Next::AfterB2,
        Rule::B3 | Rule::B4 => Next::B1,
        Rule::A1 => Next::Proceed(3),
        Rule::R1 => Next::AfterR1,
        Rule::R2 | Rule::R3 | Rule::R4 => Next::R1,
        Rule::L1 => Next::Proceed(5),
        Rule::L2 | Rule::L3 => Next::L1,
        Rule::M1 => Next::M,
        Rule::ZA1 | Rule::ZB5 | Rule::M2 => Next::Done,
        Rule::ZB1 | Rule::ZB3 | Rule::ZB4 => Next::ZBMate,
        Rule::ZB2 => unreachable!("ZB2 is chosen by corner_start"),
    };
    (rule, moves, next)
}

pub fn phase_zero_entry(king: u8, queen: u8, black: u8) -> bool {
    is_corner(black) && (corner_opposition(king, black) || knight_distance(queen, black))
}

pub fn phase_four_entry(king: u8, queen: u8, black: u8) -> bool {
    let (files, ranks) = dimensions(queen, black);
    cage(king, queen, black) && (files == 1 || ranks == 1) && !phase_five_entry(king, queen, black)
}

/// The square `(f, r)` steps inward from `corner`.
fn from_corner(corner: u8, f: i32, r: i32) -> u8 {
    let df = if file_of(corner) == 0 { 1 } else { -1 };
    let dr = if rank_of(corner) == 0 { 1 } else { -1 };
    square_at(file_of(corner) + df * f, rank_of(corner) + dr * r)
}

/// Scan phase zero A, then zero B; Black's square is the original corner.
fn corner_start(king: u8, queen: u8, black: u8) -> (Rule, Vec<Move>, Next) {
    let mut legal = Vec::new();
    white_moves(king, queen, black, &mut legal);
    if corner_opposition(king, black) {
        let mates = mate_moves(black, &legal);
        if !mates.is_empty() {
            return (Rule::ZA1, mates, Next::Done);
        }
    }
    let corner = black;
    // The queen's knight square, its cage lock square and that square's edge neighbour.
    let (lock, neighbour) = if queen == from_corner(corner, 2, 1) {
        (from_corner(corner, 3, 1), from_corner(corner, 3, 0))
    } else if queen == from_corner(corner, 1, 2) {
        (from_corner(corner, 1, 3), from_corner(corner, 0, 3))
    } else {
        return (Rule::ZB1, Vec::new(), Next::Done);
    };
    if king != lock && king != neighbour {
        let shift = (king, lock);
        let moves = if legal.contains(&shift) {
            vec![shift]
        } else {
            Vec::new()
        };
        return (Rule::ZB1, moves, Next::ZBMate);
    }
    // ZB2: perpendicular to ZB1's direction, away from the nearer edge: c6 for a8.
    let step = (king, from_corner(corner, 2, 2));
    let moves = if legal.contains(&step) {
        vec![step]
    } else {
        Vec::new()
    };
    (Rule::ZB2, moves, Next::ZB3 { corner })
}

/// ZB3: diagonally to the other cage lock square.
fn complete_corner(corner: u8, king: u8, queen: u8, black: u8) -> (Rule, Vec<Move>, Next) {
    let destination = if king == from_corner(corner, 3, 1) || king == from_corner(corner, 3, 0) {
        from_corner(corner, 1, 3)
    } else if king == from_corner(corner, 1, 3) || king == from_corner(corner, 0, 3) {
        from_corner(corner, 3, 1)
    } else {
        return (Rule::ZB3, Vec::new(), Next::ZBMate);
    };
    let mut legal = Vec::new();
    white_moves(king, queen, black, &mut legal);
    let step = (king, destination);
    let moves = if legal.contains(&step) {
        vec![step]
    } else {
        Vec::new()
    };
    (Rule::ZB3, moves, Next::ZBMate)
}

/// The startup phase's ZB4/ZB5 finish uses the same moves as ordinary M1/M2,
/// with its own continuation and labels, and no fresh phase-entry check.
fn corner_mate(king: u8, queen: u8, black: u8) -> (Rule, Vec<Move>, Next) {
    let (rule, moves) = phase_five_moves(king, queen, black);
    match rule {
        Rule::M1 => (Rule::ZB4, moves, Next::ZBMate),
        Rule::M2 => (Rule::ZB5, moves, Next::Done),
        _ => unreachable!("phase_five_moves supplies only M1/M2"),
    }
}

/// B1-B4. B1 takes any queen move making a cage, excluding the forbidden ones.
pub fn phase_one_moves(king: u8, queen: u8, black: u8) -> (Rule, Vec<Move>) {
    let mut legal = Vec::new();
    white_moves(king, queen, black, &mut legal);
    let queen_moves: Vec<_> = legal.into_iter().filter(|&(k, _)| k == king).collect();
    let building: Vec<_> = queen_moves
        .iter()
        .copied()
        .filter(|&(k, q)| {
            let (files, ranks) = dimensions(q, black);
            queen_safe(k, q, black) && cage(k, q, black) && files * ranks != 2
        })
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
/// Forbidden cages are a separate rule restriction, not part of this definition.
pub fn cage(king: u8, queen: u8, black: u8) -> bool {
    Cage::new(queen, black).is_some_and(|c| !c.contains(king))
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
            let (files, ranks) = dimensions(q, black);
            k == king
                && q != queen
                && same_side(queen, q, black)
                && queen_safe(k, q, black)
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
                && distance(queen, q) == 1
                && queen_safe(k, q, black)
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
                && queen_safe(k, q, black)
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
    // L2 also requires retaining a one-line cage, which excludes reaching a Black line.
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
