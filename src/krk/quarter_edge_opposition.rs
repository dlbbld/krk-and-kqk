//! EXPERIMENT, not adopted (2026-11-07): KRK quarter-board with Daniel's
//! edge-opposition finish.
//!
//! His game, rank play, White Kc4, Rc5 v Black Kd6, White to move:
//! 1.Kd4 Kd7 2.Kd5 Ke7 3.Rc6 Kd7 4.Kc5 Kd8 5.Kd6 Ke8 6.Ke6 Kd8 7.Rc5 Ke8
//! 8.Rc8#, with 6...Kf8 7.Kf6 Ke8 8.Rd6 Kf8 9.Rd8#, 7...Kg8 8.Kg6 Kf8 9.Re6
//! Kg8 10.Re8# and 8...Kh8 9.Rc8#.
//!
//! The quarter-board method is played until, at the start of an ordinary
//! turn, Black's king stands on the edge rank of the quarter cage and the rook
//! is on the third rank from that edge (Black on the 8th, rook on the 6th).
//! From then on, in the frame with Black on the 8th rank and the rook on the
//! a-side, White to move, first applicable:
//!
//! - E.1 Mate: a rook move that mates.
//! - E.2 Cut: our king on the 6th rank and Black's king one file nearer the
//!   rook than our king: the rook moves along its rank to the file next to
//!   Black's king on the rook's side; if it already stands there, one square
//!   down its file.
//! - E.3 Opposition: our king steps towards the square two ranks below
//!   Black's king (the opposition square).
//!
//! `KRK_EO` letters select labelled diagnostic variants. T: phase three never
//! shrinks to one line. R (with T): in a cage two lines deep only the king
//! shrink target on the rook's barrier line is used, and the rook stays.

use crate::core::{black_moves, rook_hits, white_moves};
use crate::core::{corner_frame, file_of, from_corner_frame, legal_wtm, rank_of, square_at};
use crate::krk::quarter;
use std::collections::BTreeSet;

pub type Move = (u8, u8);

#[derive(Clone, Copy, Debug, PartialEq, Eq, Hash)]
pub struct Play {
    base: quarter::Play,
    orientation: Option<u8>,
    restore_pending: bool,
}

#[derive(Clone, Copy, Debug)]
pub struct Action {
    pub movement: Move,
    pub label: &'static str,
    next: Play,
}

const MATE: &str = "E.1 Mate";
const CUT: &str = "E.2 Cut";
const OPPOSITION: &str = "E.3 Opposition";
const WAIT: &str = "E.O Opposition: rook waits";
const BEYOND: &str = "E.O Rook beyond Black";

fn in_frame_move(o: u8, k: u8, r: u8) -> Move {
    (
        from_corner_frame(o as usize, k),
        from_corner_frame(o as usize, r),
    )
}

fn variant(letter: char) -> bool {
    std::env::var("KRK_EO").is_ok_and(|v| v.contains(letter))
}

impl Play {
    pub fn new(king: u8, rook: u8, black: u8) -> Self {
        Self {
            base: quarter::Play::new(king, rook, black),
            orientation: None,
            restore_pending: false,
        }
    }

    pub fn advance(&mut self, action: Action) {
        *self = action.next;
    }

    pub fn moves(&self, king: u8, rook: u8, black: u8) -> Vec<Action> {
        if !legal_wtm(king, rook, black) {
            return Vec::new();
        }
        if let Some(o) = self.orientation {
            let actions = pattern(o, king, rook, black);
            // Diagnostic B: Black has left the edge rank, phase three resumes.
            if !(variant('B') && actions.is_empty()) {
                return actions;
            }
            return Self::default_state().moves(king, rook, black);
        }
        if !self.restore_pending
            && self.base == quarter::Play::ordinary()
            && quarter::cage_size(king, rook, black).is_some()
        {
            let mut actions = Vec::new();
            for o in 0..8u8 {
                let (r, b) = (
                    corner_frame(o as usize, rook),
                    corner_frame(o as usize, black),
                );
                let near = !variant('N') || {
                    let k = corner_frame(o as usize, king);
                    (file_of(k) - file_of(b)).abs().max((rank_of(k) - 5).abs()) <= 1
                };
                let corner = variant('C') && file_of(b) == 7;
                if rank_of(b) == 7 && rank_of(r) == 5 && file_of(b) > file_of(r) && near && !corner
                {
                    actions.extend(pattern(o, king, rook, black));
                }
            }
            if !actions.is_empty() {
                return actions;
            }
        }
        if self.restore_pending {
            return two_line::restore(king, rook, black)
                .into_iter()
                .map(|movement| Action {
                    movement,
                    label: "3.2(2) Restore the quarter cage",
                    next: Self::default_state(),
                })
                .collect();
        }
        let mut probe = self.base;
        let (rule, moves) = probe.rule_moves(king, rook, black);
        if variant('T')
            && self.base == quarter::Play::ordinary()
            && matches!(
                rule,
                Some(quarter::Rule::R1 | quarter::Rule::R2 | quarter::Rule::R3 | quarter::Rule::R4)
            )
        {
            let corner_cage = variant('Q') && two_line::two_by_two(rook, black);
            if !corner_cage {
                let (label, moves, pending) = two_line::phase_three(king, rook, black);
                return moves
                    .into_iter()
                    .map(|movement| Action {
                        movement,
                        label,
                        next: Self {
                            restore_pending: pending,
                            ..Self::default_state()
                        },
                    })
                    .collect();
            }
        }
        let label = rule.map(|r| r.label()).unwrap_or("Quick mating task");
        let next = Self {
            base: probe,
            orientation: None,
            restore_pending: false,
        };
        moves
            .into_iter()
            .map(|movement| Action {
                movement,
                label,
                next,
            })
            .collect()
    }
}

impl Play {
    fn default_state() -> Self {
        Self {
            base: quarter::Play::ordinary(),
            orientation: None,
            restore_pending: false,
        }
    }
}

/// Diagnostic T: phase three never shrinks the cage to one rank or one file.
mod two_line {
    use super::Move;
    use crate::core::{adjacent, file_of, rank_of, square_at, white_moves};
    use crate::krk::quarter::cage_size;

    fn dims(rook: u8, black: u8) -> (i32, i32) {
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
        (width, height)
    }

    fn corner(rook: u8, black: u8) -> Option<u8> {
        if file_of(rook) == file_of(black) || rank_of(rook) == rank_of(black) {
            return None;
        }
        Some(square_at(
            if file_of(black) < file_of(rook) { 0 } else { 7 },
            if rank_of(black) < rank_of(rook) { 0 } else { 7 },
        ))
    }

    fn distance(a: u8, b: u8) -> i32 {
        (file_of(a) - file_of(b))
            .abs()
            .max((rank_of(a) - rank_of(b)).abs())
    }

    /// Diagnostic Q: a cage two lines by two lines.
    pub fn two_by_two(rook: u8, black: u8) -> bool {
        dims(rook, black) == (2, 2)
    }

    pub fn restore(king: u8, rook: u8, black: u8) -> Vec<Move> {
        let mut legal = Vec::new();
        white_moves(king, rook, black, &mut legal);
        let wanted = corner(rook, black);
        legal
            .into_iter()
            .filter(|&(nk, nr)| {
                nk == king
                    && adjacent(king, nr)
                    && cage_size(king, nr, black).is_some()
                    && wanted.is_some()
                    && corner(nr, black) == wanted
            })
            .collect()
    }

    /// 3.1–3.4 with every one-line result removed. Returns the label, the
    /// moves and whether the 3.2 rook step follows.
    pub fn phase_three(king: u8, rook: u8, black: u8) -> (&'static str, Vec<Move>, bool) {
        let mut legal = Vec::new();
        white_moves(king, rook, black, &mut legal);
        let size = cage_size(king, rook, black).unwrap_or(0);
        let (width, height) = dims(rook, black);
        let shrinks: Vec<_> = legal
            .iter()
            .copied()
            .filter(|&(nk, nr)| {
                let (w, h) = dims(nr, black);
                nk == king
                    && adjacent(king, nr)
                    && cage_size(king, nr, black).is_some_and(|a| a < size)
                    && (file_of(rook) - file_of(black)) * (file_of(nr) - file_of(black)) > 0
                    && (rank_of(rook) - rank_of(black)) * (rank_of(nr) - rank_of(black)) > 0
                    && w >= 2
                    && h >= 2
            })
            .collect();
        // Diagnostic S (Daniel's 2.Kc6): no rook shrink in a cage two lines deep.
        let no_shrink = super::variant('S') && super::variant('R') && (height == 2 || width == 2);
        let shrinks = if no_shrink { Vec::new() } else { shrinks };
        if let Some(best) = shrinks
            .iter()
            .filter_map(|&(nk, nr)| cage_size(nk, nr, black))
            .min()
        {
            let moves = shrinks
                .into_iter()
                .filter(|&(nk, nr)| cage_size(nk, nr, black) == Some(best))
                .collect();
            return ("3.1 Shrink", moves, false);
        }
        let sx = (file_of(black) - file_of(rook)).signum();
        let sy = (rank_of(black) - rank_of(rook)).signum();
        // The rank target shrinks the height, the file target the width.
        let rank_target = square_at(file_of(rook) + sx, rank_of(rook));
        let file_target = square_at(file_of(rook), rank_of(rook) + sy);
        let mut targets = Vec::new();
        // Line targets: in a cage two lines deep (diagnostic R), the king
        // goes onto the target on the rook's barrier line and the rook stays.
        let mut line_targets = Vec::new();
        if super::variant('R') && (height == 2 || width == 2) {
            if height == 2 {
                line_targets.push(rank_target);
            }
            if width == 2 {
                line_targets.push(file_target);
            }
            targets.extend(line_targets.iter().copied());
        } else {
            if height >= 3 {
                targets.push(rank_target);
            }
            if width >= 3 {
                targets.push(file_target);
            }
        }
        let arrival: Vec<_> = targets
            .iter()
            .map(|&t| (t, rook))
            .filter(|m| legal.contains(m))
            .collect();
        if !arrival.is_empty() {
            if !line_targets.is_empty() {
                return ("3.2 Two lines: king onto the target", arrival, false);
            }
            return ("3.2 Shrink with king and rook", arrival, true);
        }
        let guarded: Vec<_> = legal
            .iter()
            .copied()
            .filter(|&(nk, nr)| nk != king && nr == rook && adjacent(nk, rook))
            .collect();
        let blocked: Vec<_> = targets
            .iter()
            .copied()
            .filter(|&t| distance(king, t) == 1 && adjacent(t, black))
            .collect();
        if !blocked.is_empty() {
            let moves = guarded
                .into_iter()
                .filter(|&(nk, _)| blocked.iter().any(|&t| distance(nk, t) == 1))
                .collect();
            return ("3.3 Move aside", moves, false);
        }
        if super::variant('A') && !line_targets.is_empty() {
            // Diagnostic A (Daniel's 1.Kb5): step towards the line target,
            // keeping the rook guarded.
            // Walking distance round the rook, over squares next to it and
            // not next to Black's king.
            let walk = |from: u8, to: u8| -> i32 {
                let mut seen = vec![from];
                let mut front = vec![from];
                let mut steps = 0;
                while !front.is_empty() {
                    if front.contains(&to) {
                        return steps;
                    }
                    let mut next = Vec::new();
                    for &a in &front {
                        for b in 0..64u8 {
                            if distance(a, b) == 1
                                && b != rook
                                && ((adjacent(b, rook) && distance(b, black) > 1) || b == to)
                                && !seen.contains(&b)
                            {
                                seen.push(b);
                                next.push(b);
                            }
                        }
                    }
                    front = next;
                    steps += 1;
                }
                99
            };
            let near = |s: u8| line_targets.iter().map(|&t| walk(s, t)).min().unwrap_or(99);
            let best = guarded.iter().map(|&(nk, _)| near(nk)).min();
            let moves = guarded
                .into_iter()
                .filter(|&(nk, _)| Some(near(nk)) == best && near(nk) < near(king))
                .collect();
            return ("3.4 Approach", moves, false);
        }
        let moves = guarded
            .into_iter()
            .filter(|&(nk, _)| file_of(nk) == file_of(king) || rank_of(nk) == rank_of(king))
            .collect();
        ("3.4 Approach", moves, false)
    }
}

fn mate(king: u8, rook: u8, black: u8) -> bool {
    let mut replies = Vec::new();
    black_moves(king, rook, black, &mut replies);
    replies.is_empty() && rook_hits(rook, black, king)
}

fn pattern(o: u8, king: u8, rook: u8, black: u8) -> Vec<Action> {
    let to = |s: u8| corner_frame(o as usize, s);
    let back = |s: u8| from_corner_frame(o as usize, s);
    let (k, r, b) = (to(king), to(rook), to(black));
    let (kx, ky, rx, ry, bx, by) = (
        file_of(k),
        rank_of(k),
        file_of(r),
        rank_of(r),
        file_of(b),
        rank_of(b),
    );
    let mut legal = Vec::new();
    white_moves(king, rook, black, &mut legal);
    let next = Play {
        base: quarter::Play::ordinary(),
        orientation: Some(o),
        restore_pending: false,
    };
    let act = |label: &'static str, moves: Vec<Move>| -> Vec<Action> {
        moves
            .into_iter()
            .map(|movement| Action {
                movement,
                label,
                next,
            })
            .collect()
    };
    let mates: Vec<_> = legal
        .iter()
        .copied()
        .filter(|&(nk, nr)| nk == king && mate(nk, nr, black))
        .collect();
    if !mates.is_empty() {
        return act(MATE, mates);
    }
    if by != 7 {
        // Black has left the edge rank: the pattern has no rule.
        return Vec::new();
    }
    if variant('O') && ky == 5 && kx == bx {
        // Diagnostic O (Daniel's 3.Rb5): kings in opposition, no mate: the
        // rook waits one square down its file.
        let wanted: BTreeSet<Move> = (ry > 0)
            .then(|| in_frame_move(o, k, square_at(rx, ry - 1)))
            .into_iter()
            .collect();
        return act(
            WAIT,
            legal
                .iter()
                .copied()
                .filter(|m| wanted.contains(m))
                .collect(),
        );
    }
    if variant('O') && ky == 5 && bx == kx + 1 && bx < 7 {
        // Diagnostic O (Daniel's 4.Re5): Black one file beyond our king: the
        // rook moves along its rank to the file beyond Black's king.
        let wanted: BTreeSet<Move> = [in_frame_move(o, k, square_at(bx + 1, ry))].into();
        return act(
            BEYOND,
            legal
                .iter()
                .copied()
                .filter(|m| wanted.contains(m))
                .collect(),
        );
    }
    let in_frame = |nk: u8, nr: u8| (back(nk), back(nr));
    if ky == 5 && bx == kx - 1 {
        let target = if rx == bx - 1 {
            (ry > 0).then(|| square_at(rx, ry - 1))
        } else {
            Some(square_at(bx - 1, ry))
        };
        let wanted: BTreeSet<Move> = target.map(|t| in_frame(k, t)).into_iter().collect();
        return act(
            CUT,
            legal
                .iter()
                .copied()
                .filter(|m| wanted.contains(m))
                .collect(),
        );
    }
    let goal = square_at(bx, 5);
    let dist = |s: u8| {
        (file_of(s) - file_of(goal))
            .abs()
            .max((rank_of(s) - rank_of(goal)).abs())
    };
    let steps: Vec<Move> = legal
        .iter()
        .copied()
        .filter(|&(nk, nr)| nr == rook && dist(to(nk)) < dist(k))
        .collect();
    let best = steps.iter().map(|&(nk, _)| dist(to(nk))).min();
    let steps = steps
        .into_iter()
        .filter(|&(nk, _)| Some(dist(to(nk))) == best)
        .collect::<Vec<_>>();
    act(OPPOSITION, steps)
}
