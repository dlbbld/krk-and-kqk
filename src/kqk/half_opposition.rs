//! EXPERIMENT (2026-11-02, not adopted): Daniel's opposition method for the
//! KQK half-board. Phase one is the adopted phase one. Phase two has only
//! three rules, checked in order (rank play; file play is the mirror):
//!   2.R1 Check: the queen gives a safe check, staying between the kings, so
//!        that Black must step back to the next rank further away (switch L:
//!        instead (a) a check on Black's rank with every square next to Black
//!        on the rank below covered, or (b) a check along the queen's rank next
//!        to Black on a square our king guards);
//!        Never from a knight's move of a corner with Black in or next to
//!        that corner (agreed 2026-11-03).
//!   2.R2 Tighten the half cage: the adopted 2.R1;
//!   2.R5 Queen to knight distance at the edge (added 2026-11-02, before
//!        the king approach): with Black on an edge file (switch A: also
//!        on the edge rank beyond the queen's rank), the queen moves to
//!        a square at knight distance from Black, keeping the cage, without
//!        stalemate (switch N turns it off);
//!   2.R3 King approach: with Black on the rank next to the queen's rank, our
//!        king steps towards the opposition square (Black's file, the rank
//!        behind the queen's rank) or, with Black on an edge, towards a
//!        square at knight distance from Black on that rank.
//!   2.R6 King waiting move (added 2026-11-02, tried first): Black on an
//!        edge file next to the queen's rank, the queen at knight distance on
//!        its rank: our king steps to the king target, or from the target one
//!        square along its rank towards Black (switch V turns it off).
//!   2.R7 Inversion (added 2026-11-03, after 2.R5): the queen on an edge
//!        file at knight distance from Black moves inwards along its rank to
//!        knight distance on the other side (switch J turns it off).
//!   2.R8 Queen to the other side (added 2026-11-03, before the king
//!        approach): unless Black's king is between our king and queen by
//!        file, or on our king's file, the queen moves along its rank to the
//!        other side of Black's king, nearest square not next to Black
//!        (switch M turns it off).
//! Switches in KQK_OPP: O = always the opposition square, E = either kind of
//! target square anywhere, L = the looser check, P = check only with the
//! kings in opposition, N = without 2.R5, H = also check from a
//! corner's knight square, F = the adopted rules when
//! none of the three applies, C = add the adopted 2.R2 crossing as 2.R4. No other rule exists: a position where none
//! applies has no move and counts as a failure.

use super::position::{black_moves, legal_wtm, queen_hits, white_moves};
pub use crate::board::Axis;
use crate::board::{
    adjacent, file_of, from_north_frame, half_board_cage, knight_distance, north_frame, rank_of,
    square_at,
};
use crate::board::{empty_edge_line as empty_edge, is_corner};

pub type Move = (u8, u8);

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Rule {
    B1,
    B2,
    B3,
    B4,
    FR1,
    FR2,
    FR3,
    FR4,
    FR5,
    FR6,
    FR7,
    FR8,
    FF1,
    FF2,
    FF3,
    FF4,
    FF5,
    FF6,
    FF7,
    FF8,
}

pub const RULES: [Rule; 20] = [
    Rule::B1,
    Rule::B2,
    Rule::B3,
    Rule::B4,
    Rule::FR1,
    Rule::FR2,
    Rule::FR3,
    Rule::FR4,
    Rule::FR5,
    Rule::FR6,
    Rule::FR7,
    Rule::FR8,
    Rule::FF1,
    Rule::FF2,
    Rule::FF3,
    Rule::FF4,
    Rule::FF5,
    Rule::FF6,
    Rule::FF7,
    Rule::FF8,
];

impl Rule {
    pub fn label(self) -> &'static str {
        match self {
            Self::B1 => "1.1 Half cage now",
            Self::B2 => "1.2 Enter an empty edge line",
            Self::B3 => "1.3 Go to a corner",
            Self::B4 => "1.4 Go to another corner",
            Self::FR1 => "2.R1 Check (experiment)",
            Self::FR2 => "2.R2 Tighten the half cage (experiment)",
            Self::FR3 => "2.R3 King approach (experiment)",
            Self::FF1 => "2.F1 Check (experiment)",
            Self::FF2 => "2.F2 Tighten the half cage (experiment)",
            Self::FF3 => "2.F3 King approach (experiment)",
            Self::FR4 => "2.R4 Crossing (C) or adopted rules (F) (experiment)",
            Self::FF4 => "2.F4 Crossing (C) or adopted rules (F) (experiment)",
            Self::FR5 => "2.R5 Queen to knight distance at the edge (experiment)",
            Self::FF5 => "2.F5 Queen to knight distance at the edge (experiment)",
            Self::FR6 => "2.R6 King waiting move (experiment)",
            Self::FF6 => "2.F6 King waiting move (experiment)",
            Self::FR7 => "2.R7 Inversion (experiment)",
            Self::FF7 => "2.F7 Inversion (experiment)",
            Self::FR8 => "2.R8 Queen to the other side (experiment)",
            Self::FF8 => "2.F8 Queen to the other side (experiment)",
        }
    }
}

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub struct Action {
    pub movement: Move,
    pub rule: Rule,
    pub next_axis: Option<Axis>,
    next_phase: Phase,
}

#[derive(Clone, Copy, Debug, PartialEq, Eq, Hash)]
enum Phase {
    /// Phase one entered with a half cage present, because the queen is a
    /// knight's move from a corner with Black's king in or next to it.
    Build,
    Ordinary,
    /// B1 proceeds to phase two after Black replies; select the axis before its first move.
    AfterBuild,
}

/// The half-board axis and the continuation of the last instruction.
#[derive(Clone, Copy, Debug, PartialEq, Eq, Hash)]
pub struct Play {
    axis: Option<Axis>,
    phase: Phase,
}

impl Play {
    pub fn new(king: u8, queen: u8, black: u8) -> Self {
        let rank = cage(king, queen, black, Axis::Rank).is_some();
        let file = cage(king, queen, black, Axis::File).is_some();
        let build = knight_trap(queen, black);
        Self {
            phase: if build { Phase::Build } else { Phase::Ordinary },
            axis: match (rank, file) {
                _ if build => None,
                (true, false) => Some(Axis::Rank),
                (false, true) => Some(Axis::File),
                _ => None,
            },
        }
    }

    pub fn ordinary(axis: Option<Axis>) -> Self {
        Self {
            axis,
            phase: Phase::Ordinary,
        }
    }
    pub fn axis(self) -> Option<Axis> {
        self.axis
    }

    pub fn moves(self, king: u8, queen: u8, black: u8) -> Vec<Action> {
        if !legal_wtm(king, queen, black) {
            return Vec::new();
        }
        if self.phase == Phase::Build {
            let mut legal = Vec::new();
            white_moves(king, queen, black, &mut legal);
            return prepare(king, queen, black, &legal);
        }
        allowed_moves(king, queen, black, self.axis)
    }

    pub fn advance(&mut self, action: Action) {
        self.axis = action.next_axis;
        self.phase = action.next_phase;
    }
}

/// A queen rank or file cage. It excludes Black's king in a corner with the
/// queen at knight distance: Black would have no legal move (stalemate).
pub fn cage(king: u8, queen: u8, black: u8, axis: Axis) -> Option<(i32, usize)> {
    if corner_knight(queen, black) {
        return None;
    }
    half_board_cage(king, queen, black, axis)
}

/// Ordinary half-board rules. Startup belongs to Play; B1 defers axis selection.
pub fn allowed_moves(king: u8, queen: u8, black: u8, held: Option<Axis>) -> Vec<Action> {
    if !legal_wtm(king, queen, black) {
        return Vec::new();
    }
    let mut legal = Vec::new();
    white_moves(king, queen, black, &mut legal);
    let axes: Vec<_> = [Axis::Rank, Axis::File]
        .into_iter()
        .filter(|&a| cage(king, queen, black, a).is_some())
        .collect();
    if axes.is_empty() {
        let Some(axis) = held else {
            return prepare(king, queen, black, &legal);
        };
        // Phase two continues although Black's reply left no queen rank or file
        // cage (Black in a corner, queen at knight distance): there is nothing to
        // tighten, so only the checks and the king approach can apply.
        return half_board_cage(king, queen, black, axis).map_or(
            Vec::new(),
            |(depth, orientation)| {
                play_cage(
                    king,
                    queen,
                    black,
                    axis,
                    (depth, orientation),
                    &legal,
                    false,
                )
            },
        );
    }
    let mut result = Vec::new();
    for axis in held.map_or(axes, |axis| vec![axis]) {
        if let Some((depth, orientation)) = cage(king, queen, black, axis) {
            result.extend(play_cage(
                king,
                queen,
                black,
                axis,
                (depth, orientation),
                &legal,
                true,
            ));
        }
    }
    result
}

fn actions(
    moves: impl IntoIterator<Item = Move>,
    rule: Rule,
    next_axis: Option<Axis>,
) -> Vec<Action> {
    moves
        .into_iter()
        .map(|movement| Action {
            movement,
            rule,
            next_axis,
            next_phase: if rule == Rule::B1 {
                Phase::AfterBuild
            } else {
                Phase::Ordinary
            },
        })
        .collect()
}

fn prepare(king: u8, queen: u8, black: u8, legal: &[Move]) -> Vec<Action> {
    let queens: Vec<_> = legal.iter().copied().filter(|&(k, _)| k == king).collect();
    let safe: Vec<_> = queens
        .iter()
        .copied()
        .filter(|&(_, q)| (!adjacent(q, black) || adjacent(q, king)) && !knight_trap(q, black))
        .collect();
    let mut smallest = Vec::new();
    for axis in [Axis::Rank, Axis::File] {
        if let Some(minimum) = safe
            .iter()
            .filter_map(|&(_, q)| cage(king, q, black, axis).map(|c| c.0))
            .min()
        {
            for &m in &safe {
                if cage(king, m.1, black, axis).map(|c| c.0) == Some(minimum)
                    && !smallest.contains(&m)
                {
                    smallest.push(m);
                }
            }
        }
    }
    if !smallest.is_empty() {
        return actions(smallest, Rule::B1, None);
    }
    if !empty_edge(queen, king, black) {
        let edge_moves: Vec<_> = queens
            .iter()
            .copied()
            .filter(|&(_, q)| empty_edge(q, king, black) && !adjacent(q, black))
            .collect();
        if !edge_moves.is_empty() {
            return actions(edge_moves, Rule::B2, None);
        }
    }
    actions(
        queens
            .into_iter()
            .filter(|&(_, q)| is_corner(q) && !adjacent(q, black)),
        if is_corner(queen) { Rule::B4 } else { Rule::B3 },
        None,
    )
}

fn rule(axis: Axis, number: u8) -> Rule {
    match (axis, number) {
        (Axis::Rank, 1) => Rule::FR1,
        (Axis::File, 1) => Rule::FF1,
        (Axis::Rank, 2) => Rule::FR2,
        (Axis::File, 2) => Rule::FF2,
        (Axis::Rank, 3) => Rule::FR3,
        (Axis::File, 3) => Rule::FF3,
        (Axis::Rank, 5) => Rule::FR5,
        (Axis::File, 5) => Rule::FF5,
        (Axis::Rank, 6) => Rule::FR6,
        (Axis::File, 6) => Rule::FF6,
        (Axis::Rank, 7) => Rule::FR7,
        (Axis::File, 7) => Rule::FF7,
        (Axis::Rank, 8) => Rule::FR8,
        (Axis::File, 8) => Rule::FF8,
        (Axis::Rank, _) => Rule::FR4,
        (Axis::File, _) => Rule::FF4,
    }
}

fn play_cage(
    king: u8,
    queen: u8,
    black: u8,
    axis: Axis,
    (depth, orientation): (i32, usize),
    legal: &[Move],
    caged: bool,
) -> Vec<Action> {
    let (k, q, b) = (
        north_frame(orientation, king),
        north_frame(orientation, queen),
        north_frame(orientation, black),
    );
    let back = |s| from_north_frame(orientation, s);
    let next_rank = rank_of(b) == rank_of(q) + 1;
    // 2.R6 King waiting move (Daniel, 2026-11-02), tried first: Black on an
    // edge file, on the rank next to the queen's rank, and the queen at
    // knight distance from Black on its rank. On the king target (knight
    // distance from Black, on the rank behind the queen's rank) our king
    // steps one square along that rank towards Black; otherwise it steps
    // towards the target. Switch V turns it off.
    if !switch('V')
        && next_rank
        && rank_of(q) >= 1
        && matches!(file_of(b), 0 | 7)
        && (file_of(q) - file_of(b)).abs() == 2
    {
        let target = square_at(if file_of(b) == 0 { 1 } else { 6 }, rank_of(q) - 1);
        let goal = if k == target {
            square_at(file_of(b), rank_of(q) - 1)
        } else {
            target
        };
        let step = (
            back(square_at(
                file_of(k) + (file_of(goal) - file_of(k)).signum(),
                rank_of(k) + (rank_of(goal) - rank_of(k)).signum(),
            )),
            queen,
        );
        let mut replies = Vec::new();
        black_moves(step.0, queen, black, &mut replies);
        if legal.contains(&step) && !replies.is_empty() {
            return actions([step], rule(axis, 6), Some(axis));
        }
    }
    // 2.R5 Queen to knight distance at the edge (Daniel, 2026-11-02): with
    // Black on an edge line, the queen moves to a square at knight distance
    // from Black, keeping the cage, without stalemate, never a knight's move
    // from a corner with Black in or next to it (switch Q allows that). Switch N turns it off;
    // switch K tries it before the check.
    // Switch X: only with Black on the line next to the queen's line.
    // Switch Y: only with our king at knight distance from Black or in opposition.
    // Only with Black on an edge file (Daniel, 2026-11-03); switch A also
    // uses it with Black on the edge rank beyond the queen's rank.
    let edge = (matches!(file_of(b), 0 | 7) || (rank_of(b) == 7 && switch('A')))
        && (next_rank || !switch('X'))
        && (!switch('Y')
            || knight_distance(k, b)
            || (file_of(k) == file_of(b) && rank_of(k) + 2 == rank_of(b)));
    let knight_moves = || -> Vec<Move> {
        let mut replies = Vec::new();
        legal
            .iter()
            .copied()
            .filter(|&(m, q)| {
                m == king
                    && knight_distance(north_frame(orientation, q), b)
                    && (switch('Q') || !knight_trap(q, black))
                    && cage(king, q, black, axis)
                        .is_some_and(|c| c.0 <= depth && c.1 == orientation)
                    && {
                        black_moves(king, q, black, &mut replies);
                        !replies.is_empty()
                    }
            })
            .collect()
    };
    if edge && !switch('N') && switch('K') {
        let knight = knight_moves();
        if !knight.is_empty() {
            return actions(knight, rule(axis, 5), Some(axis));
        }
    }
    // 2.R1 Check.
    let checks: Vec<Move> = legal
        .iter()
        .copied()
        .filter(|&(m, _)| m == king)
        .filter(|&(_, destination)| {
            let s = north_frame(orientation, destination);
            if (adjacent(s, b) && !adjacent(s, k)) || !queen_hits(s, b, k) {
                return false;
            }
            // Never check from a knight's move of a corner with Black in or
            // next to that corner (agreed by Daniel, 2026-11-03); switch H
            // allows it.
            if !switch('H') && knight_trap(destination, black) {
                return false;
            }
            // Switch P: check only with the kings in opposition (our king on
            // Black's file, two ranks behind Black).
            if switch('P') && !(file_of(k) == file_of(b) && rank_of(k) + 2 == rank_of(b)) {
                return false;
            }
            // (a) On Black's rank: the squares next to Black on the rank below are covered.
            let onto = rank_of(s) == rank_of(b)
                && (-1..=1)
                    .map(|d| file_of(b) + d)
                    .filter(|f| (0..8).contains(f))
                    .map(|f| square_at(f, rank_of(b) - 1))
                    .all(|t| adjacent(t, k) || queen_hits(s, t, k));
            // (b) Along the queen's rank, next to Black, guarded by our king.
            let guarded = next_rank && rank_of(s) == rank_of(q) && adjacent(s, b) && adjacent(s, k);
            if switch('L') {
                return onto || guarded;
            }
            // Black must step back: every reply goes to the next rank further
            // from the queen's rank, and the queen stays between.
            rank_of(q) <= rank_of(s)
                && rank_of(s) <= rank_of(b)
                && (0..64u8)
                    .filter(|&t| {
                        adjacent(t, b) && !adjacent(t, k) && t != s && !queen_hits(s, t, k)
                    })
                    .all(|t| rank_of(t) == rank_of(b) + 1)
        })
        .collect();
    if !checks.is_empty() {
        return actions(checks, rule(axis, 1), Some(axis));
    }
    // 2.R2 Tighten the half cage (the adopted 2.R1).
    let tightening: Vec<_> = legal
        .iter()
        .copied()
        .filter(|&(m, q)| {
            caged
                && m == king
                && !adjacent(q, black)
                && cage(king, q, black, axis).is_some_and(|c| c.0 < depth)
        })
        .collect();
    if let Some(minimum) = tightening
        .iter()
        .filter_map(|&(_, q)| cage(king, q, black, axis).map(|c| c.0))
        .min()
    {
        let mut best: Vec<_> = tightening
            .into_iter()
            .filter(|&(_, q)| cage(king, q, black, axis).map(|c| c.0) == Some(minimum))
            .collect();
        if best.iter().any(|&(_, q)| knight_distance(q, black)) {
            best.retain(|&(_, q)| knight_distance(q, black));
        }
        return actions(best, rule(axis, 2), Some(axis));
    }
    // Switch C: the adopted 2.R2 crossing, when one square forward along the
    // queen's file is next to Black: cross Black's file to knight distance.
    if switch('C')
        && caged
        && (file_of(b) - file_of(q)).abs() == 1
        && rank_of(q) + 1 < rank_of(b)
        && adjacent(square_at(file_of(q), rank_of(q) + 1), b)
    {
        let crossing = (
            king,
            back(square_at(
                (2 * file_of(b) - file_of(q)).clamp(0, 7),
                rank_of(q),
            )),
        );
        if legal.contains(&crossing) {
            return actions([crossing], rule(axis, 4), Some(axis));
        }
    }
    // Switch F: when none of the three rules supplies a move, use the
    // adopted KQK half-board rules for the held direction.
    let fallback = || -> Vec<Action> {
        if !switch('F') {
            return Vec::new();
        }
        let adopted: Vec<Move> = crate::kqk::half::allowed_moves(king, queen, black, Some(axis))
            .into_iter()
            .map(|a| a.movement)
            .collect();
        actions(adopted, rule(axis, 4), Some(axis))
    };
    if edge && !switch('N') && !switch('K') {
        let knight = knight_moves();
        if !knight.is_empty() {
            return actions(knight, rule(axis, 5), Some(axis));
        }
    }
    // 2.R7 Inversion (Daniel, 2026-11-03): the queen stands on an edge file
    // and Black is at knight distance from it; the queen moves along its rank
    // inwards to the square at knight distance from Black on the other side.
    // Switch J turns it off.
    if !switch('J') && matches!(file_of(q), 0 | 7) && knight_distance(q, b) {
        let to = 2 * file_of(b) - file_of(q);
        if (0..8).contains(&to) {
            let inversion = (king, back(square_at(to, rank_of(q))));
            let mut replies = Vec::new();
            black_moves(king, inversion.1, black, &mut replies);
            if legal.contains(&inversion) && !replies.is_empty() {
                return actions([inversion], rule(axis, 7), Some(axis));
            }
        }
    }
    // 2.R8 Queen to the other side (Daniel, 2026-11-03), after the inversion
    // and before the king approach, with Black on the rank next to the
    // queen's rank. Compare files only. Unless Black's king is between our
    // king and the queen, or on our king's file, the queen moves along its
    // rank to the other side of Black's king, to the nearest square there not
    // next to Black. Switch M turns the rule off. Switch B adds Daniel's
    // first case 1 (Black between: the queen approaches to the nearest square
    // not next to Black), which loops together with case 2; switch D keeps
    // only case 1.
    if !switch('M') && next_rank {
        let (fk, fq, fb) = (file_of(k), file_of(q), file_of(b));
        let side = (fq - fb).signum();
        if side != 0 {
            let between = (fk.min(fq) < fb && fb < fk.max(fq)) || fb == fk;
            let to = if between {
                fb + 2 * side
            } else {
                fb - 2 * side
            };
            let wanted = if between {
                switch('B') || switch('D')
            } else {
                !switch('D')
            };
            if wanted && (0..8).contains(&to) && to != fq {
                let shift = (king, back(square_at(to, rank_of(q))));
                let mut replies = Vec::new();
                black_moves(king, shift.1, black, &mut replies);
                if legal.contains(&shift) && !replies.is_empty() {
                    return actions([shift], rule(axis, 8), Some(axis));
                }
            }
        }
    }
    // 2.R3 King approach.
    if !next_rank {
        return fallback();
    }
    let offsets: &[i32] = if switch('O') {
        &[0]
    } else if switch('E') {
        &[-1, 0, 1]
    } else if edge {
        &[-1, 1]
    } else {
        &[0]
    };
    let targets: Vec<u8> = offsets
        .iter()
        .map(|d| file_of(b) + d)
        .filter(|f| (0..8).contains(f))
        .map(|f| square_at(f, rank_of(q) - 1))
        .collect();
    if targets.contains(&k) {
        return fallback();
    }
    let distance = |t: u8| {
        (file_of(t) - file_of(k))
            .abs()
            .max((rank_of(t) - rank_of(k)).abs())
    };
    let nearest = targets.iter().map(|&t| distance(t)).min().unwrap_or(0);
    let mut steps = Vec::new();
    for &t in targets.iter().filter(|&&t| distance(t) == nearest) {
        let step = (
            back(square_at(
                file_of(k) + (file_of(t) - file_of(k)).signum(),
                rank_of(k) + (rank_of(t) - rank_of(k)).signum(),
            )),
            queen,
        );
        if legal.contains(&step) && !steps.contains(&step) {
            steps.push(step);
        }
    }
    if steps.is_empty() {
        return fallback();
    }
    actions(steps, rule(axis, 3), Some(axis))
}

/// The queen is a knight's move from a corner, and Black's king is in that
/// corner or at king distance one from it: phase one's extra entry and B1's
/// excluded destinations.
fn knight_trap(queen: u8, black: u8) -> bool {
    [0, 7, 56, 63]
        .into_iter()
        .any(|c| (black == c || adjacent(black, c)) && knight_distance(queen, c))
}

fn corner_knight(queen: u8, black: u8) -> bool {
    is_corner(black) && knight_distance(queen, black)
}

fn switch(letter: char) -> bool {
    static SWITCHES: std::sync::OnceLock<String> = std::sync::OnceLock::new();
    SWITCHES
        .get_or_init(|| std::env::var("KQK_OPP").unwrap_or_default())
        .contains(letter)
}
