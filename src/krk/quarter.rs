//! Quarter-board method: `docs/methods/krk-quarter-board-method.md#playing-instructions`.
//!
//! Ordinary play selects C, B, R, F or M from the position. Quick owns a complete
//! explicit mating sequence, started by corner opposition in C1/B1 (no phase zero since 2026-10-27).
//! `Play` remembers Quick, the pending rook step of R2 and the pending second step of MR2/MF2;
//! `rule_moves` inspects an ordinary turn without that state.

use crate::core::{
    adjacent, corner_frame, file_of, from_corner_frame, legal_wtm, rank_of, square_at, white_moves,
};
use std::collections::BTreeSet;

pub type Move = (u8, u8);

#[derive(Clone, Copy, Debug, PartialEq, Eq, PartialOrd, Ord)]
pub enum Rule {
    C1,
    C2,
    C3,
    C4,
    B1,
    B2,
    B4,
    R1,
    R2,
    R2Rook,
    R3,
    R4,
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
    MR1,
    MR2,
    MR2Mate,
    MF1,
    MF2,
    MF2Mate,
}

pub const RULES: [Rule; 28] = [
    Rule::C1,
    Rule::C2,
    Rule::C3,
    Rule::C4,
    Rule::B1,
    Rule::B2,
    Rule::B4,
    Rule::R1,
    Rule::R2,
    Rule::R2Rook,
    // Document order: 3.3 Approach (R4), then 3.4 King waiting move (R3).
    Rule::R4,
    Rule::R3,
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
    Rule::MR1,
    Rule::MR2,
    Rule::MR2Mate,
    Rule::MF1,
    Rule::MF2,
    Rule::MF2Mate,
];

impl Rule {
    pub fn label(self) -> &'static str {
        match self {
            Self::C1 => "1.1 Rare corner start",
            Self::C2 => "1.2 Connect with a valid quarter cage",
            Self::C3 => "1.3 Connect",
            Self::C4 => "1.4 Prepare the connection",
            Self::B1 => "2.1 Rare corner start",
            Self::B2 => "2.2 Build a valid quarter cage",
            Self::B4 => "2.3 Step the rook off the shared line",
            Self::R1 => "3.1 Shrink",
            Self::R2 => "3.2(1) King to shrink target",
            Self::R2Rook => "3.2(2) Shrink with rook",
            // Document order since 2026-11-29: the approach (R4) is rule 3.3
            // and is checked first; the king waiting move (R3) is rule 3.4.
            Self::R3 => "3.4 King waiting move",
            Self::R4 => "3.3 Approach",
            // 4.R1/4.F1 is one shrink rule since 2026-11-14: reaching the final
            // rook target (FR1/FF1) and approaching it (FR2/FF2) share its label.
            Self::FR1 | Self::FR2 => "4.R1 Approach or reach the rook cage lock square",
            Self::FR3 => "4.R2 Build the target cage",
            Self::FR4 => "4.R3 King backward step to force shrinking",
            Self::FR5 => "4.R4 Approach the king cage lock square",
            Self::FF1 | Self::FF2 => "4.F1 Approach or reach the rook cage lock square",
            Self::FF3 => "4.F2 Build the target cage",
            Self::FF4 => "4.F3 King backward step to force shrinking",
            Self::FF5 => "4.F4 Approach the king cage lock square",
            Self::MR1 => "5.R1 Mate",
            Self::MR2 => "5.R2(1) Rook waiting move",
            Self::MR2Mate => "5.R2(2) Rank mate",
            Self::MF1 => "5.F1 Mate",
            Self::MF2 => "5.F2(1) Rook waiting move",
            Self::MF2Mate => "5.F2(2) File mate",
        }
    }
}

/// Game state for mating tasks, R2's rook step and the second step of MR2/MF2.
#[derive(Clone, Copy, Debug, PartialEq, Eq, Hash)]
pub struct Play {
    quick_task: bool,
    quick_remaining: u8,
    r2_rook_pending: bool,
    finish_pending: bool,
    /// The running rare corner start mate was started by 2.1, not by 1.1. Only its
    /// step labels use this; the prescribed moves do not depend on it.
    quick_from_b1: bool,
}

/// Public labels of the rare corner start mate's moves, in document order. The
/// number names the rule that started the task and the step in its list.
/// A connected rook is always on the kings' line or next to it, so 2.1 never
/// reaches the task's single mating move.
pub const TASK_LABELS_C1: [&str; 6] = [
    "1.1(1) Prepare rook waiting move",
    "1.1(2) Rook waiting move",
    "1.1(3) Rank mate",
    "1.1(3) File mate",
    "1.1(1) Rank mate",
    "1.1(1) File mate",
];
pub const TASK_LABELS_B1: [&str; 4] = [
    "2.1(1) Prepare rook waiting move",
    "2.1(2) Rook waiting move",
    "2.1(3) Rank mate",
    "2.1(3) File mate",
];

/// Label of one task move. `step` is 1 to 3; a first move with the rook away
/// from the kings' line and its neighbour is the single mating move.
fn task_label(from_b1: bool, step: u8, king: u8, rook: u8) -> &'static str {
    // Kings sharing a file: the rook mates on Black's king's rank.
    let rank_mate = matches!(file_of(king), 0 | 7);
    let near = if rank_mate {
        (file_of(rook) - file_of(king)).abs() <= 1
    } else {
        (rank_of(rook) - rank_of(king)).abs() <= 1
    };
    match (from_b1, step, near, rank_mate) {
        (false, 1, true, _) => "1.1(1) Prepare rook waiting move",
        (false, 1, false, true) => "1.1(1) Rank mate",
        (false, 1, false, false) => "1.1(1) File mate",
        (false, 2, _, _) => "1.1(2) Rook waiting move",
        (false, _, _, true) => "1.1(3) Rank mate",
        (false, _, _, false) => "1.1(3) File mate",
        (true, 1, true, _) => "2.1(1) Prepare rook waiting move",
        (true, 1, false, true) => "2.1(1) Rank mate",
        (true, 1, false, false) => "2.1(1) File mate",
        (true, 2, _, _) => "2.1(2) Rook waiting move",
        (true, _, _, true) => "2.1(3) Rank mate",
        (true, _, _, false) => "2.1(3) File mate",
    }
}

impl Play {
    /// The method has no phase zero since 2026-10-27; play starts ordinarily.
    pub fn new(_king: u8, _rook: u8, _black: u8) -> Self {
        Self::ordinary()
    }
    pub fn ordinary() -> Self {
        Self {
            quick_task: false,
            quick_remaining: 0,
            r2_rook_pending: false,
            finish_pending: false,
            quick_from_b1: false,
        }
    }
    /// `rule_moves` together with the public label of the selected moves.
    /// Call once per White turn instead of `rule_moves`.
    pub fn labelled_moves(
        &mut self,
        king: u8,
        rook: u8,
        black: u8,
    ) -> (Option<Rule>, &'static str, Vec<Move>) {
        let before = *self;
        let (rule, moves) = self.rule_moves(king, rook, black);
        let label = match rule {
            Some(Rule::C1 | Rule::B1) => task_label(self.quick_from_b1, 1, king, rook),
            Some(rule) => rule.label(),
            None if before.quick_task => task_label(
                before.quick_from_b1,
                4 - before.quick_remaining.clamp(1, 2),
                king,
                rook,
            ),
            None => "no rule",
        };
        (rule, label, moves)
    }
    pub fn quick_active(&self) -> bool {
        self.quick_task
    }
    pub fn quick_remaining(&self) -> u8 {
        self.quick_remaining
    }
    pub fn moves(&mut self, king: u8, rook: u8, black: u8) -> Vec<Move> {
        self.rule_moves(king, rook, black).1
    }

    /// Call once per White turn. R2's pending rook step precedes phase selection.
    /// None identifies an already active Quick task; other moves name a rule.
    pub fn rule_moves(&mut self, king: u8, rook: u8, black: u8) -> (Option<Rule>, Vec<Move>) {
        if !legal_wtm(king, rook, black) {
            return (None, Vec::new());
        }
        if self.quick_task {
            let moves = corner_mate_moves(king, rook, black, self.quick_remaining);
            self.quick_remaining = self.quick_remaining.saturating_sub(1);
            return (None, moves);
        }
        if self.r2_rook_pending {
            self.r2_rook_pending = false;
            let corner = corner_beyond_black(rook, black);
            let mut legal = Vec::new();
            white_moves(king, rook, black, &mut legal);
            return result(
                Rule::R2Rook,
                legal.into_iter().filter(|&(next_king, next_rook)| {
                    next_king == king
                        && adjacent(king, next_rook)
                        && cage_size(king, next_rook, black).is_some()
                        && corner.is_some()
                        && corner_beyond_black(next_rook, black) == corner
                }),
            );
        }
        if self.finish_pending {
            self.finish_pending = false;
            let mut legal = Vec::new();
            white_moves(king, rook, black, &mut legal);
            return finish_moves(king, rook, black, &legal, true).unwrap_or((None, Vec::new()));
        }
        let result = rule_moves(king, rook, black);
        if matches!(result.0, Some(Rule::C1 | Rule::B1)) {
            self.quick_task = true;
            self.quick_remaining = 2;
            self.quick_from_b1 = result.0 == Some(Rule::B1);
        } else if result.0 == Some(Rule::R2) {
            self.r2_rook_pending = true;
        } else if matches!(result.0, Some(Rule::MR2 | Rule::MF2)) {
            self.finish_pending = true;
        }
        result
    }
}

/// The deciding instruction and its full move set. No later-phase fallback fills a gap.
pub fn rule_moves(king: u8, rook: u8, black: u8) -> (Option<Rule>, Vec<Move>) {
    if !legal_wtm(king, rook, black) {
        return (None, Vec::new());
    }
    let mut legal = Vec::new();
    white_moves(king, rook, black, &mut legal);
    if !adjacent(king, rook) {
        return connect_moves(king, rook, black, &legal);
    }
    // The final cage permits entry to M; a post-wait mate needs Play's memory.
    if let Some(finish) = finish_moves(king, rook, black, &legal, false) {
        return finish;
    }
    let Some(size) = cage_size(king, rook, black) else {
        return build_moves(king, rook, black, &legal);
    };
    let width = if file_of(black) < file_of(rook) {
        file_of(rook)
    } else {
        7 - file_of(rook)
    };
    let height = if rank_of(black) < rank_of(rook) {
        rank_of(rook)
    } else {
        7 - rank_of(rook)
    };
    if width > 1 && height > 1 {
        let shrinks = rook_shrinks(king, rook, black, size, &legal);
        if !shrinks.is_empty() {
            return result(Rule::R1, shrinks);
        }
        return reduce_king_moves(king, rook, black, &legal);
    }
    push_moves(king, rook, black, height == 1, &legal)
}

fn connect_moves(king: u8, rook: u8, black: u8, legal: &[Move]) -> (Option<Rule>, Vec<Move>) {
    if connect_corner_check(king, rook, black) {
        return result(Rule::C1, corner_mate_moves(king, rook, black, 3));
    }
    let guarded: Vec<_> = legal
        .iter()
        .copied()
        .filter(|&(next_king, next_rook)| next_king == king && adjacent(king, next_rook))
        .collect();
    if !guarded.is_empty() {
        let cages: Vec<_> = guarded
            .iter()
            .copied()
            .filter(|&(next_king, next_rook)| cage_size(next_king, next_rook, black).is_some())
            .collect();
        return if cages.is_empty() {
            result(Rule::C3, guarded)
        } else {
            result(Rule::C2, cages)
        };
    }
    result(
        Rule::C4,
        legal.iter().copied().filter(|&(next_king, next_rook)| {
            next_king == king
                && !adjacent(next_rook, black)
                && ((file_of(next_rook) - file_of(king)).abs() <= 1
                    || (rank_of(next_rook) - rank_of(king)).abs() <= 1)
        }),
    )
}

fn build_moves(king: u8, rook: u8, black: u8, legal: &[Move]) -> (Option<Rule>, Vec<Move>) {
    if build_corner_check(king, rook, black) {
        return result(Rule::B1, corner_mate_moves(king, rook, black, 3));
    }
    let rook_cages: Vec<_> = legal
        .iter()
        .copied()
        .filter(|&(next_king, next_rook)| {
            next_king == king
                && adjacent(next_king, next_rook)
                && cage_size(next_king, next_rook, black).is_some()
        })
        .collect();
    if !rook_cages.is_empty() {
        return result(Rule::B2, rook_cages);
    }
    result(
        Rule::B4,
        legal.iter().copied().filter(|&(next_king, next_rook)| {
            next_king == king
                && ((rank_of(king) == rank_of(rook)
                    && file_of(next_rook) == file_of(rook)
                    && (rank_of(next_rook) - rank_of(rook)).abs() == 1)
                    || (file_of(king) == file_of(rook)
                        && rank_of(next_rook) == rank_of(rook)
                        && (file_of(next_rook) - file_of(rook)).abs() == 1))
        }),
    )
}

/// The corner on Black's side of both rook lines, independently of our king.
fn corner_beyond_black(rook: u8, black: u8) -> Option<u8> {
    let (rx, ry) = (file_of(rook), rank_of(rook));
    let (bx, by) = (file_of(black), rank_of(black));
    if rx == bx || ry == by {
        return None;
    }
    Some(square_at(
        if bx < rx { 0 } else { 7 },
        if by < ry { 0 } else { 7 },
    ))
}

/// Membership includes the rook's bordering rank, file and square.
pub fn cage_rectangle_contains(square: u8, rook: u8, black: u8) -> bool {
    if file_of(black) == file_of(rook) || rank_of(black) == rank_of(rook) {
        return false;
    }
    let (left, right) = if file_of(black) < file_of(rook) {
        (0, file_of(rook))
    } else {
        (file_of(rook), 7)
    };
    let (bottom, top) = if rank_of(black) < rank_of(rook) {
        (0, rank_of(rook))
    } else {
        (rank_of(rook), 7)
    };
    (left..=right).contains(&file_of(square)) && (bottom..=top).contains(&rank_of(square))
}

/// Count every square of the geometric cage, including its rook boundaries.
/// Guarding is a condition of the individual playing rules.
pub fn cage_size(king: u8, rook: u8, black: u8) -> Option<i32> {
    if file_of(black) == file_of(rook)
        || rank_of(black) == rank_of(rook)
        || cage_rectangle_contains(king, rook, black)
    {
        return None;
    }
    let width = if file_of(black) < file_of(rook) {
        file_of(rook)
    } else {
        7 - file_of(rook)
    };
    let height = if rank_of(black) < rank_of(rook) {
        rank_of(rook)
    } else {
        7 - rank_of(rook)
    };
    let size = (width + 1) * (height + 1);
    // A two-by-two block (rook diagonally next to the corner) is not a rook
    // quarter cage: with the rook guarded, Black in the corner is stalemated.
    (size != 4).then_some(size)
}

fn king_distance(a: u8, b: u8) -> i32 {
    (file_of(a) - file_of(b))
        .abs()
        .max((rank_of(a) - rank_of(b)).abs())
}

fn result(rule: Rule, moves: impl IntoIterator<Item = Move>) -> (Option<Rule>, Vec<Move>) {
    (
        Some(rule),
        moves
            .into_iter()
            .collect::<BTreeSet<_>>()
            .into_iter()
            .collect(),
    )
}

fn smallest_cages(moves: &[Move], black: u8) -> Vec<Move> {
    let smallest = moves
        .iter()
        .filter_map(|&(next_king, next_rook)| cage_size(next_king, next_rook, black))
        .min();
    moves
        .iter()
        .copied()
        .filter(|&(next_king, next_rook)| cage_size(next_king, next_rook, black) == smallest)
        .collect()
}

pub fn build_corner_check(king: u8, rook: u8, black: u8) -> bool {
    legal_wtm(king, rook, black)
        && adjacent(king, rook)
        && cage_size(king, rook, black).is_none()
        && corner_opposition_shape(king, rook, black)
}

pub fn connect_corner_check(king: u8, rook: u8, black: u8) -> bool {
    !adjacent(king, rook) && corner_opposition_shape(king, rook, black)
}

pub fn ordinary_corner_check(king: u8, rook: u8, black: u8) -> bool {
    connect_corner_check(king, rook, black) || build_corner_check(king, rook, black)
}

fn rook_shrinks(king: u8, rook: u8, black: u8, size: i32, legal: &[Move]) -> Vec<Move> {
    let shrinks: Vec<_> = legal
        .iter()
        .copied()
        .filter(|&(next_king, next_rook)| {
            next_king == king
                && adjacent(king, next_rook)
                && cage_size(king, next_rook, black).is_some_and(|area| area < size)
                && (file_of(rook) - file_of(black)) * (file_of(next_rook) - file_of(black)) > 0
                && (rank_of(rook) - rank_of(black)) * (rank_of(next_rook) - rank_of(black)) > 0
        })
        .collect();
    if shrinks.is_empty() {
        shrinks
    } else {
        smallest_cages(&shrinks, black)
    }
}

fn reduce_king_moves(king: u8, rook: u8, black: u8, legal: &[Move]) -> (Option<Rule>, Vec<Move>) {
    let shrink_targets = [
        square_at(
            file_of(rook),
            rank_of(rook) + (rank_of(black) - rank_of(rook)).signum(),
        ),
        square_at(
            file_of(rook) + (file_of(black) - file_of(rook)).signum(),
            rank_of(rook),
        ),
    ];
    let arrival = shrink_targets
        .iter()
        .map(|&target| (target, rook))
        .filter(|movement| legal.contains(movement))
        .collect::<Vec<_>>();
    if !arrival.is_empty() {
        return result(Rule::R2, arrival);
    }
    let king_steps: Vec<_> = legal
        .iter()
        .copied()
        .filter(|&(next_king, next_rook)| next_king != king && next_rook == rook)
        .collect();
    // 3.3 Approach: our king is at king distance two from both king shrink
    // targets. It moves along its rank onto the rook's file, or along its
    // file onto the rook's rank.
    if shrink_targets
        .iter()
        .all(|&target| king_distance(king, target) == 2)
    {
        return result(
            Rule::R4,
            king_steps.into_iter().filter(|&(next_king, _)| {
                (rank_of(next_king) == rank_of(king) && file_of(next_king) == file_of(rook))
                    || (file_of(next_king) == file_of(king) && rank_of(next_king) == rank_of(rook))
            }),
        );
    }
    // 3.4 King waiting move: out of opposition to the square next to the
    // rook, otherwise into opposition.
    let in_opposition = opposition(king, black);
    result(
        Rule::R3,
        king_steps.into_iter().filter(|&(next_king, _)| {
            if in_opposition {
                adjacent(next_king, rook) && !opposition(next_king, black)
            } else {
                opposition(next_king, black)
            }
        }),
    )
}

/// The kings share a rank or file with one square between them.
fn opposition(king: u8, black: u8) -> bool {
    matches!(
        (
            (file_of(king) - file_of(black)).abs(),
            (rank_of(king) - rank_of(black)).abs()
        ),
        (0, 2) | (2, 0)
    )
}

fn push_moves(
    king: u8,
    rook: u8,
    black: u8,
    rank: bool,
    legal: &[Move],
) -> (Option<Rule>, Vec<Move>) {
    let corner = square_at(
        if file_of(black) < file_of(rook) { 0 } else { 7 },
        if rank_of(black) < rank_of(rook) { 0 } else { 7 },
    );
    let dx = if file_of(corner) == 0 { 1 } else { -1 };
    let dy = if rank_of(corner) == 0 { 1 } else { -1 };
    let final_rook_target = square_at(
        file_of(corner) + dx * if rank { 2 } else { 1 },
        rank_of(corner) + dy * if rank { 1 } else { 2 },
    );
    let final_king_target = square_at(
        file_of(corner) + dx * if rank { 1 } else { 2 },
        rank_of(corner) + dy * if rank { 2 } else { 1 },
    );
    let direction = if rank {
        (file_of(black) - file_of(rook)).signum()
    } else {
        (rank_of(black) - rank_of(rook)).signum()
    };
    // Corner of the cage after a rook move: Black's side of the rook on both axes.
    let corner_after = |next_rook: u8| {
        square_at(
            if file_of(black) < file_of(next_rook) {
                0
            } else {
                7
            },
            if rank_of(black) < rank_of(next_rook) {
                0
            } else {
                7
            },
        )
    };
    // A rook move along the cage's line to a guarded square that keeps a
    // one-line cage with the same corner.
    let along_line_keeping_cage = |next_king: u8, next_rook: u8| {
        next_king == king
            && adjacent(king, next_rook)
            && if rank {
                rank_of(next_rook) == rank_of(rook)
            } else {
                file_of(next_rook) == file_of(rook)
            }
            && cage_size(king, next_rook, black).is_some()
            && corner_after(next_rook) == corner
    };
    let line_position = |square: u8| {
        if rank {
            file_of(square)
        } else {
            rank_of(square)
        }
    };
    if rook != final_rook_target {
        let reach: Vec<_> = legal
            .iter()
            .copied()
            .filter(|&(next_king, next_rook)| {
                next_rook == final_rook_target && along_line_keeping_cage(next_king, next_rook)
            })
            .collect();
        if !reach.is_empty() {
            return result(if rank { Rule::FR1 } else { Rule::FF1 }, reach);
        }
        let approach: Vec<_> = legal
            .iter()
            .copied()
            .filter(|&(next_king, next_rook)| {
                (line_position(next_rook) - line_position(rook)) * direction > 0
                    && (line_position(final_rook_target) - line_position(next_rook)) * direction > 0
                    && along_line_keeping_cage(next_king, next_rook)
            })
            .collect();
        let nearest = approach
            .iter()
            .map(|&(_, next_rook)| {
                (line_position(final_rook_target) - line_position(next_rook)).abs()
            })
            .min();
        if nearest.is_some() {
            return result(
                if rank { Rule::FR2 } else { Rule::FF2 },
                approach.into_iter().filter(|&(_, next_rook)| {
                    Some((line_position(final_rook_target) - line_position(next_rook)).abs())
                        == nearest
                }),
            );
        }
    }
    if rook == final_rook_target {
        let step = (final_king_target, rook);
        if legal.contains(&step) {
            return result(if rank { Rule::FR3 } else { Rule::FF3 }, [step]);
        }
    }
    // Kings across the edge: in rank play they share a file, in file play a rank.
    let opposition = if rank {
        file_of(king) == file_of(black) && (rank_of(king) - rank_of(black)).abs() == 2
    } else {
        rank_of(king) == rank_of(black) && (file_of(king) - file_of(black)).abs() == 2
    };
    if opposition {
        let onto_rook_line: Vec<_> = legal
            .iter()
            .copied()
            .filter(|&(next_king, next_rook)| {
                next_rook == rook
                    && next_king != king
                    && adjacent(next_king, rook)
                    && if rank {
                        file_of(next_king) == file_of(rook)
                    } else {
                        rank_of(next_king) == rank_of(rook)
                    }
            })
            .collect();
        if !onto_rook_line.is_empty() {
            return result(if rank { Rule::FR4 } else { Rule::FF4 }, onto_rook_line);
        }
    }
    let rule = if rank { Rule::FR5 } else { Rule::FF5 };
    if king == final_king_target {
        // Quick owns this one-square confinement; ordinary play cannot create it.
        return result(rule, Vec::new());
    }

    let candidates: Vec<_> = legal
        .iter()
        .copied()
        .filter(|&(next_king, next_rook)| {
            next_rook == rook
                && next_king != king
                && adjacent(next_king, rook)
                && !cage_rectangle_contains(next_king, rook, black)
        })
        .collect();
    let nearest = candidates
        .iter()
        .map(|&(next_king, _)| king_distance(next_king, final_king_target))
        .min();
    result(
        rule,
        candidates
            .into_iter()
            .filter(|&(next_king, _)| Some(king_distance(next_king, final_king_target)) == nearest),
    )
}

fn finish_moves(
    king: u8,
    rook: u8,
    black: u8,
    legal: &[Move],
    after_wait: bool,
) -> Option<(Option<Rule>, Vec<Move>)> {
    for orientation in 0..8 {
        let (king_in_frame, rook_in_frame, black_in_frame) = (
            corner_frame(orientation, king),
            corner_frame(orientation, rook),
            corner_frame(orientation, black),
        );
        if king_in_frame != square_at(1, 2) {
            continue;
        }
        let continuation =
            after_wait && rook_in_frame == square_at(2, 2) && black_in_frame == square_at(0, 0);
        let final_cage = rook_in_frame == square_at(2, 1)
            && (black_in_frame == square_at(0, 0) || black_in_frame == square_at(1, 0));
        if !continuation && !final_cage {
            continue;
        }
        let rank = rank_of(from_corner_frame(orientation, square_at(0, 0)))
            == rank_of(from_corner_frame(orientation, square_at(1, 0)));
        let (rule, to) = if continuation {
            (
                if rank { Rule::MR2Mate } else { Rule::MF2Mate },
                square_at(2, 0),
            )
        } else if black_in_frame == square_at(0, 0) {
            (if rank { Rule::MR1 } else { Rule::MF1 }, square_at(2, 0))
        } else {
            (if rank { Rule::MR2 } else { Rule::MF2 }, square_at(2, 2))
        };
        let movement = (king, from_corner_frame(orientation, to));
        return Some(result(
            rule,
            legal.iter().copied().filter(|&m| m == movement),
        ));
    }
    None
}

#[derive(Clone, Copy, Debug, PartialEq, Eq, PartialOrd, Ord)]
/// Historical phase-zero pictures retained for geometry diagnostics only.
pub enum QuickRule {
    CornerOpposition,
    DiagonalOrKnightPost,
    BesideCorner,
}
impl QuickRule {
    pub fn label(self) -> &'static str {
        match self {
            Self::CornerOpposition => "corner opposition",
            Self::DiagonalOrKnightPost => "diagonal or knight post",
            Self::BesideCorner => "beside the corner",
        }
    }
}
pub fn corner_opposition_shape(king: u8, rook: u8, black: u8) -> bool {
    legal_wtm(king, rook, black)
        && (0..8).any(|o| {
            corner_frame(o, black) == square_at(0, 0) && corner_frame(o, king) == square_at(0, 2)
        })
}

/// Historical phase-zero geometry classifier; not an entry rule of current play.
pub fn quick_rule(king: u8, rook: u8, black: u8) -> Option<QuickRule> {
    if !legal_wtm(king, rook, black) {
        return None;
    }
    if corner_opposition_shape(king, rook, black) {
        return Some(QuickRule::CornerOpposition);
    }
    for orientation in 0..8 {
        let (king_in_frame, black_in_frame) = (
            corner_frame(orientation, king),
            corner_frame(orientation, black),
        );
        if black_in_frame == square_at(0, 0)
            && matches!(
                (file_of(king_in_frame), rank_of(king_in_frame)),
                (1, 2) | (2, 2) | (2, 1)
            )
        {
            return Some(QuickRule::DiagonalOrKnightPost);
        }
        if black_in_frame == square_at(1, 0)
            && matches!(
                (file_of(king_in_frame), rank_of(king_in_frame)),
                (1, 2) | (2, 2)
            )
        {
            return Some(QuickRule::BesideCorner);
        }
    }
    None
}

pub fn quick_shape(king: u8, rook: u8, black: u8) -> bool {
    quick_rule(king, rook, black).is_some()
}

/// One prescribed rook move of the rare corner start mate.
/// Step 3 enters the task, step 2 is its waiting move, step 1 mates.
/// The step counter is sequence memory, not a search depth or mating budget.
pub fn corner_mate_moves(king: u8, rook: u8, black: u8, step: u8) -> Vec<Move> {
    if !legal_wtm(king, rook, black) || !(1..=3).contains(&step) {
        return Vec::new();
    }
    if step == 3 && !corner_opposition_shape(king, rook, black) {
        return Vec::new();
    }
    let on_file = matches!(file_of(king), 0 | 7);
    let next_rook = if on_file {
        match step {
            3 if (file_of(rook) - file_of(king)).abs() <= 1 => {
                square_at(if file_of(king) == 0 { 2 } else { 5 }, rank_of(rook))
            }
            2 => {
                let away = if rank_of(black) == 0 { 1 } else { -1 };
                let rank = rank_of(rook) + away;
                square_at(
                    file_of(rook),
                    if (0..8).contains(&rank) {
                        rank
                    } else {
                        rank_of(rook) - away
                    },
                )
            }
            _ => square_at(file_of(rook), rank_of(black)),
        }
    } else {
        match step {
            3 if (rank_of(rook) - rank_of(king)).abs() <= 1 => {
                square_at(file_of(rook), if rank_of(king) == 0 { 2 } else { 5 })
            }
            2 => {
                let away = if file_of(black) == 0 { 1 } else { -1 };
                let file = file_of(rook) + away;
                square_at(
                    if (0..8).contains(&file) {
                        file
                    } else {
                        file_of(rook) - away
                    },
                    rank_of(rook),
                )
            }
            _ => square_at(file_of(black), rank_of(rook)),
        }
    };
    let mut legal = Vec::new();
    white_moves(king, rook, black, &mut legal);
    legal
        .into_iter()
        .filter(|&m| m == (king, next_rook))
        .collect()
}
