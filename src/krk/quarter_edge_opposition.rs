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
//! `KRK_EO` letters select labelled diagnostic variants.

use crate::core::{black_moves, rook_hits, white_moves};
use crate::core::{corner_frame, file_of, from_corner_frame, legal_wtm, rank_of, square_at};
use crate::krk::quarter;
use std::collections::BTreeSet;

pub type Move = (u8, u8);

#[derive(Clone, Copy, Debug, PartialEq, Eq, Hash)]
pub struct Play {
    base: quarter::Play,
    orientation: Option<u8>,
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

fn variant(letter: char) -> bool {
    std::env::var("KRK_EO").is_ok_and(|v| v.contains(letter))
}

impl Play {
    pub fn new(king: u8, rook: u8, black: u8) -> Self {
        Self {
            base: quarter::Play::new(king, rook, black),
            orientation: None,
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
            return pattern(o, king, rook, black);
        }
        if self.base == quarter::Play::ordinary() && quarter::cage_size(king, rook, black).is_some()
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
        let mut probe = self.base;
        let (rule, moves) = probe.rule_moves(king, rook, black);
        let label = rule.map(|r| r.label()).unwrap_or("Quick mating task");
        let next = Self {
            base: probe,
            orientation: None,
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
