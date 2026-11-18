//! EXPERIMENT, not adopted (2026-11-06): KRK quarter-board with Daniel's
//! final-rank pattern in place of phases four and five.
//!
//! Phases one to three are the quarter-board method unchanged. When it would
//! enter phase four or five (a one-line quarter cage, king and rook
//! connected), this pattern takes over for the rest of the game.
//! Rank play, in the frame where Black is on the 8th rank, the rook on the 7th
//! and the cage's corner is h8; file play is the same pattern turned.
//!
//! - 4.1 Walk: our king not on the 6th rank: step towards it, guarding the rook.
//! - 4.2 Mate: kings in opposition, rook reaches the 8th rank not next to Black.
//! - 4.3 Mate in three: kings in opposition otherwise. (1) The rook moves
//!   down its file. (2) After Black's reply, the rook mates if Black is in the
//!   corner, otherwise it moves along its rank to the file beyond Black's
//!   king. (3) The rook mates on the 8th rank.
//! - 4.4 Chase: our king one square along the 6th rank, or the rook one square
//!   along the 7th, towards Black's king; afterwards the rook is on our king's
//!   file or the file next to it.
//!
//! `KRK_FR` selects labelled diagnostic variants (letters, combinable); the
//! default is the reading Daniel confirmed.

use crate::core::{black_moves, white_moves};
use crate::core::{corner_frame, file_of, from_corner_frame, legal_wtm, rank_of, square_at};
use crate::krk::quarter;
use std::collections::BTreeSet;

pub type Move = (u8, u8);

#[derive(Clone, Copy, Debug, PartialEq, Eq, PartialOrd, Ord)]
pub enum Rule {
    Base(quarter::Rule),
    Quick,
    Walk,
    Mate,
    Wait,
    CutOff,
    CornerMate,
    FinalMate,
    Chase,
}

impl Rule {
    pub fn label(self) -> &'static str {
        match self {
            Self::Base(rule) => rule.label(),
            Self::Quick => "Quick mating task",
            Self::Walk => "4.1 Walk to the 6th rank",
            Self::Mate => "4.2 Mate",
            Self::Wait => "4.3(1) Mate in three: rook down its file",
            Self::CutOff => "4.3(2) Mate in three: rook beyond Black",
            Self::CornerMate => "4.3(2) Mate in three: mate in the corner",
            Self::FinalMate => "4.3(3) Mate in three: mate",
            Self::Chase => "4.4 Chase",
        }
    }
}

pub const LABELS: [&str; 7] = [
    "4.1 Walk to the 6th rank",
    "4.2 Mate",
    "4.3(1) Mate in three: rook down its file",
    "4.3(2) Mate in three: rook beyond Black",
    "4.3(2) Mate in three: mate in the corner",
    "4.3(3) Mate in three: mate",
    "4.4 Chase",
];

#[derive(Clone, Copy, Debug, PartialEq, Eq, Hash)]
enum Stage {
    Base,
    Pattern,
    Step2,
    Step3,
}

#[derive(Clone, Copy, Debug, PartialEq, Eq, Hash)]
pub struct Play {
    base: quarter::Play,
    stage: Stage,
    orientation: u8,
}

#[derive(Clone, Copy, Debug)]
pub struct Action {
    pub movement: Move,
    pub rule: Rule,
    next: Play,
}

fn variant(letter: char) -> bool {
    std::env::var("KRK_FR").is_ok_and(|v| v.contains(letter))
}

impl Play {
    pub fn new(king: u8, rook: u8, black: u8) -> Self {
        Self {
            base: quarter::Play::new(king, rook, black),
            stage: Stage::Base,
            orientation: 0,
        }
    }

    pub fn advance(&mut self, action: Action) {
        *self = action.next;
    }

    /// Every permitted White move in this state, with the state after it.
    pub fn moves(&self, king: u8, rook: u8, black: u8) -> Vec<Action> {
        if !legal_wtm(king, rook, black) {
            return Vec::new();
        }
        if self.stage == Stage::Base {
            let mut probe = self.base;
            let (rule, moves) = probe.rule_moves(king, rook, black);
            let finishing = matches!(
                rule,
                Some(
                    quarter::Rule::FR1
                        | quarter::Rule::FR2
                        | quarter::Rule::FR3
                        | quarter::Rule::FR4
                        | quarter::Rule::FR5
                        | quarter::Rule::FF1
                        | quarter::Rule::FF2
                        | quarter::Rule::FF3
                        | quarter::Rule::FF4
                        | quarter::Rule::FF5
                        | quarter::Rule::MR1
                        | quarter::Rule::MR2
                        | quarter::Rule::MF1
                        | quarter::Rule::MF2
                        | quarter::Rule::MR2Mate
                        | quarter::Rule::MF2Mate
                )
            );
            if !finishing {
                let next = Self {
                    base: probe,
                    ..*self
                };
                // None is the quarter-board method's Quick mating task.
                let rule = rule.map(Rule::Base).unwrap_or(Rule::Quick);
                return moves
                    .into_iter()
                    .map(|movement| Action {
                        movement,
                        rule,
                        next,
                    })
                    .collect();
            }
            let Some(orientation) = orientation(king, rook, black) else {
                return Vec::new();
            };
            let entered = Self {
                stage: Stage::Pattern,
                orientation,
                ..*self
            };
            return entered.pattern_moves(king, rook, black);
        }
        self.pattern_moves(king, rook, black)
    }

    fn pattern_moves(&self, king: u8, rook: u8, black: u8) -> Vec<Action> {
        let o = self.orientation as usize;
        let to = |s: u8| corner_frame(o, s);
        let back = |s: u8| from_corner_frame(o, s);
        let (k, r, b) = (to(king), to(rook), to(black));
        let (kx, ky, rx, ry, bx) = (file_of(k), rank_of(k), file_of(r), rank_of(r), file_of(b));
        let mut legal = Vec::new();
        white_moves(king, rook, black, &mut legal);
        // Moves written in the frame, kept only when legal.
        let pick = |rule: Rule, stage: Stage, wanted: Vec<(u8, u8)>| -> Vec<Action> {
            let wanted: BTreeSet<Move> = wanted
                .into_iter()
                .map(|(nk, nr)| (back(nk), back(nr)))
                .collect();
            legal
                .iter()
                .copied()
                .filter(|m| wanted.contains(m))
                .map(|movement| Action {
                    movement,
                    rule,
                    next: Self { stage, ..*self },
                })
                .collect()
        };
        let sq = |x: i32, y: i32| -> Option<u8> {
            ((0..8).contains(&x) && (0..8).contains(&y)).then(|| square_at(x, y))
        };
        match self.stage {
            Stage::Step2 => {
                // Black stepped away from the rook. Corner: mate now.
                if bx == 7 {
                    let wanted = sq(rx, 7).map(|s| vec![(k, s)]).unwrap_or_default();
                    return pick(Rule::CornerMate, Stage::Pattern, wanted);
                }
                let wanted = sq(bx + 1, ry).map(|s| vec![(k, s)]).unwrap_or_default();
                return pick(Rule::CutOff, Stage::Step3, wanted);
            }
            Stage::Step3 => {
                let wanted = sq(rx, 7).map(|s| vec![(k, s)]).unwrap_or_default();
                return pick(Rule::FinalMate, Stage::Pattern, wanted);
            }
            _ => {}
        }
        // Diagnostic M: any mate in one first.
        if variant('M') {
            let mates: Vec<_> = legal
                .iter()
                .copied()
                .filter(|&(nk, nr)| mate(nk, nr, black))
                .map(|movement| Action {
                    movement,
                    rule: Rule::Mate,
                    next: Self {
                        stage: Stage::Pattern,
                        ..*self
                    },
                })
                .collect();
            if !mates.is_empty() {
                return mates;
            }
        }
        // 4.1 Walk to the 6th rank (frame rank 5), guarding the rook.
        if ky > 5 {
            let mut wanted = Vec::new();
            for dx in -1..=1 {
                if let Some(s) = sq(kx + dx, ky - 1)
                    && crate::core::adjacent(s, r)
                {
                    wanted.push((s, r));
                }
            }
            return pick(Rule::Walk, Stage::Pattern, wanted);
        }
        // Kings in opposition across the 7th rank.
        if ky == 5 && kx == bx {
            let mates: Vec<_> = (ry + 1..8)
                .filter(|&y| y == 7 && (rx - bx).abs() >= 2)
                .filter_map(|y| sq(rx, y))
                .map(|s| (k, s))
                .collect();
            let mates = pick(Rule::Mate, Stage::Pattern, mates);
            if !mates.is_empty() {
                return mates;
            }
            let lowest = if variant('W') { ry - 1 } else { 0 };
            let mut waits = Vec::new();
            for y in lowest.max(0)..ry {
                if variant('K') && y == ky {
                    continue;
                }
                if let Some(s) = sq(rx, y) {
                    waits.push((k, s));
                }
            }
            return pick(Rule::Wait, Stage::Step2, waits);
        }
        // 4.4 Chase towards Black: our king along the 6th rank or the rook
        // along the 7th, one square, keeping the files at most one apart.
        let dir = (bx - rx).signum();
        let mut wanted = Vec::new();
        if ky == 5
            && let Some(s) = sq(kx + dir, ky)
            && (kx + dir - rx).abs() <= 1
        {
            wanted.push((s, r));
        }
        if let Some(s) = sq(rx + dir, ry)
            && (rx + dir - kx).abs() <= 1
            && !(variant('C') && rx + dir == bx)
        {
            wanted.push((k, s));
        }
        let mut actions = pick(Rule::Chase, Stage::Pattern, wanted);
        if variant('S') {
            actions.retain(|a| !stalemate(a.movement.0, a.movement.1, black));
        }
        actions
    }
}

/// The frame with Black on the 8th rank, the rook on the 7th and Black on the
/// h-side of the rook; transposed for file play.
fn orientation(king: u8, rook: u8, black: u8) -> Option<u8> {
    let _ = king;
    (0..8u8).find(|&o| {
        let (r, b) = (
            corner_frame(o as usize, rook),
            corner_frame(o as usize, black),
        );
        rank_of(b) == 7 && rank_of(r) == 6 && file_of(b) > file_of(r)
    })
}

fn stalemate(king: u8, rook: u8, black: u8) -> bool {
    let mut replies = Vec::new();
    black_moves(king, rook, black, &mut replies);
    replies.is_empty() && !crate::core::rook_hits(rook, black, king)
}

fn mate(king: u8, rook: u8, black: u8) -> bool {
    let mut replies = Vec::new();
    black_moves(king, rook, black, &mut replies);
    replies.is_empty() && crate::core::rook_hits(rook, black, king)
}
