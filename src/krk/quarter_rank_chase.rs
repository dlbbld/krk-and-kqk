//! EXPERIMENT, not adopted (2026-11-07): KRK quarter-board with Daniel's
//! last-rank chase in place of phases four and five.
//!
//! His game, rank play, White Ka6, Rb6 v Black Kc8, White to move: 1.Rb7 Kd8
//! 2.Ka7 Kc8 3.Ka8 Kd8 4.Kb8 Ke8 5.Kc8 Kf8 6.Kd8 Kg8 7.Ke8 Kh8 8.Kf7 Kh7
//! 9.Rb6 Kh8 10.Rh6#, with 2...Ke8 3.Kb8 Kd8 4.Ra7 Ke8 5.Kc8. With the rook
//! on the edge file, White Ka6, Ra7 v Black Kb8: 1.Kb6 Kc8 2.Rb7 Kd8 3.Ka7.
//!
//! Phases one to three are the quarter-board method unchanged. When it would
//! enter phase four or five (a one-line quarter cage), this pattern takes over.
//! Rank play, in the frame with Black on the 8th rank, the rook on the 7th and
//! Black on the h-side of the rook; file play is the same pattern turned.
//! White to move, first applicable:
//!
//! - C.1 Behind: our king is not on the 8th rank: it walks round the rook, on
//!   the side away from Black, onto the 8th rank, keeping the rook guarded.
//!   If it cannot (rook on the edge file), the rook steps onto the next file
//!   when our king guards that square and the step gives no check; otherwise
//!   our king steps to the other square next to both the rook and that square.
//! - C.2 Corner: Black in the corner, our king three squares away on the 8th
//!   rank: the king steps diagonally to the 7th rank towards Black. After
//!   Black's reply the rook moves one square down its file, then mates along
//!   its rank.
//! - C.3 Chase: our king steps along the 8th rank towards Black, if it does not
//!   then stand next to Black's king.
//! - C.4 Wait: otherwise, the rook moves along the 7th rank away from Black,
//!   any distance; on the edge file, one square back.
//!
//! In every rule, no move that stalemates (S), and a rule without a possible
//! move gives way to the next (F); Daniel agreed to both on 2026-11-07.

use crate::core::{adjacent, black_moves, white_moves};
use crate::core::{corner_frame, file_of, from_corner_frame, legal_wtm, rank_of, square_at};
use crate::krk::quarter;
use std::collections::BTreeSet;

pub type Move = (u8, u8);

#[derive(Clone, Copy, Debug, PartialEq, Eq, Hash)]
enum Stage {
    Base,
    Pattern,
    RookDown,
    RookMate,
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
    pub label: &'static str,
    next: Play,
}

pub const LABELS: [&str; 7] = [
    "C.1 Behind: king round the rook",
    "C.1 Behind: rook onto the king's file",
    "C.2(1) Corner: king to the 7th rank",
    "C.2(2) Corner: rook down its file",
    "C.2(3) Corner: mate",
    "C.3 Chase",
    "C.4 Wait",
];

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

    pub fn moves(&self, king: u8, rook: u8, black: u8) -> Vec<Action> {
        if !legal_wtm(king, rook, black) {
            return Vec::new();
        }
        if self.stage != Stage::Base {
            return self.pattern_moves(king, rook, black);
        }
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
            let label = rule.map(|r| r.label()).unwrap_or("Quick mating task");
            return moves
                .into_iter()
                .map(|movement| Action {
                    movement,
                    label,
                    next,
                })
                .collect();
        }
        let Some(orientation) = (0..8u8).find(|&o| {
            let (r, b) = (
                corner_frame(o as usize, rook),
                corner_frame(o as usize, black),
            );
            rank_of(b) == 7 && rank_of(r) == 6 && file_of(b) > file_of(r)
        }) else {
            return Vec::new();
        };
        Self {
            stage: Stage::Pattern,
            orientation,
            ..*self
        }
        .pattern_moves(king, rook, black)
    }

    fn pattern_moves(&self, king: u8, rook: u8, black: u8) -> Vec<Action> {
        let o = self.orientation as usize;
        let to = |s: u8| corner_frame(o, s);
        let back = |s: u8| from_corner_frame(o, s);
        let (k, r, b) = (to(king), to(rook), to(black));
        let (kx, ky, rx, ry, bx) = (file_of(k), rank_of(k), file_of(r), rank_of(r), file_of(b));
        let mut legal = Vec::new();
        white_moves(king, rook, black, &mut legal);
        let sq = |x: i32, y: i32| -> Option<u8> {
            ((0..8).contains(&x) && (0..8).contains(&y)).then(|| square_at(x, y))
        };
        // Moves written in the frame, kept only when legal.
        let pick = |label: &'static str, stage: Stage, wanted: Vec<(u8, u8)>| -> Vec<Action> {
            let wanted: BTreeSet<Move> = wanted
                .into_iter()
                .map(|(nk, nr)| (back(nk), back(nr)))
                .collect();
            legal
                .iter()
                .copied()
                .filter(|m| wanted.contains(m))
                .filter(|&(nk, nr)| !stalemate(nk, nr, black))
                .map(|movement| Action {
                    movement,
                    label,
                    next: Self { stage, ..*self },
                })
                .collect()
        };
        match self.stage {
            Stage::RookDown => {
                let wanted = sq(rx, ry - 1).map(|s| vec![(k, s)]).unwrap_or_default();
                return pick(LABELS[3], Stage::RookMate, wanted);
            }
            Stage::RookMate => {
                let wanted = sq(7, ry).map(|s| vec![(k, s)]).unwrap_or_default();
                return pick(LABELS[4], Stage::Pattern, wanted);
            }
            _ => {}
        }
        let dist = |a: u8, c: u8| {
            (file_of(a) - file_of(c))
                .abs()
                .max((rank_of(a) - rank_of(c)).abs())
        };
        // Diagnostic M: mate in one first. Diagnostic X (Daniel's 1.Rc3 Ka1
        // 2.Ra3#): also a move after which Black has exactly one reply and
        // the rook then mates.
        if variant('M') || variant('X') {
            let mates: Vec<Move> = legal
                .iter()
                .copied()
                .filter(|&(nk, nr)| mate(nk, nr, black))
                .collect();
            let (label, chosen) = if !mates.is_empty() {
                ("C.0 Mate", mates)
            } else if variant('X') {
                let forcing = legal
                    .iter()
                    .copied()
                    .filter(|&(nk, nr)| {
                        let mut replies = Vec::new();
                        black_moves(nk, nr, black, &mut replies);
                        replies.len() == 1 && !replies[0].1 && {
                            let reply = replies[0].0;
                            let mut next = Vec::new();
                            white_moves(nk, nr, reply, &mut next);
                            next.iter().any(|&(mk, mr)| mk == nk && mate(mk, mr, reply))
                        }
                    })
                    .collect();
                ("C.0 Mate in two", forcing)
            } else {
                ("", Vec::new())
            };
            if !chosen.is_empty() {
                return chosen
                    .into_iter()
                    .map(|movement| Action {
                        movement,
                        label,
                        next: Self {
                            stage: Stage::Pattern,
                            ..*self
                        },
                    })
                    .collect();
            }
        }
        // C.1 Behind.
        if ky != 7 {
            // Walking squares: next to the rook, not next to Black's king, and
            // not on the 7th rank on Black's side of the rook.
            let walkable = |s: u8| {
                s != r && adjacent(s, r) && dist(s, b) > 1 && !(rank_of(s) == 6 && file_of(s) > rx)
            };
            let goal = |s: u8| rank_of(s) == 7 && walkable(s);
            let walk = |from: u8| -> i32 {
                let mut seen = vec![from];
                let mut front = vec![from];
                let mut steps = 0;
                while !front.is_empty() {
                    if front.iter().any(|&s| goal(s)) {
                        return steps;
                    }
                    let mut next = Vec::new();
                    for &a in &front {
                        for c in 0..64u8 {
                            if dist(a, c) == 1 && walkable(c) && !seen.contains(&c) {
                                seen.push(c);
                                next.push(c);
                            }
                        }
                    }
                    front = next;
                    steps += 1;
                }
                99
            };
            let here = walk(k);
            let steps: Vec<_> = (0..64u8)
                .filter(|&s| dist(s, k) == 1 && walkable(s) && walk(s) < here)
                .collect();
            let best = steps.iter().map(|&s| walk(s)).min();
            if best.is_some() {
                let wanted = steps
                    .into_iter()
                    .filter(|&s| Some(walk(s)) == best)
                    .map(|s| (s, r))
                    .collect();
                return pick(LABELS[0], Stage::Pattern, wanted);
            }
            // The rook is on the edge file: it steps onto the next file when
            // our king guards that square and the step gives no check;
            // otherwise our king steps to the other square next to both.
            let Some(step) = sq(rx + 1, ry) else {
                return Vec::new();
            };
            if dist(k, step) == 1 && !crate::core::rook_hits(back(step), black, king) {
                return pick(LABELS[1], Stage::Pattern, vec![(k, step)]);
            }
            let wanted = (0..64u8)
                .filter(|&s| s != k && dist(s, k) == 1 && adjacent(s, r) && adjacent(s, step))
                .map(|s| (s, r))
                .collect();
            return pick(LABELS[0], Stage::Pattern, wanted);
        }
        // C.2 Corner.
        if bx == 7 && kx == 4 {
            let wanted = sq(5, 6).map(|s| vec![(s, r)]).unwrap_or_default();
            let actions = pick(LABELS[2], Stage::RookDown, wanted);
            if !actions.is_empty() {
                return actions;
            }
        }
        // C.3 Chase.
        if kx < bx && bx - (kx + 1) >= 2 {
            let wanted = sq(kx + 1, 7).map(|s| vec![(s, r)]).unwrap_or_default();
            let actions = pick(LABELS[5], Stage::Pattern, wanted);
            if !actions.is_empty() {
                return actions;
            }
        }
        // C.4 Wait.
        let wanted = if rx > 0 {
            (0..rx).map(|x| (k, square_at(x, ry))).collect()
        } else {
            vec![(k, square_at(1, ry))]
        };
        pick(LABELS[6], Stage::Pattern, wanted)
    }
}

/// `KRK_RC` letters select labelled diagnostic variants.
fn variant(letter: char) -> bool {
    std::env::var("KRK_RC").is_ok_and(|v| v.contains(letter))
}

fn mate(king: u8, rook: u8, black: u8) -> bool {
    let mut replies = Vec::new();
    black_moves(king, rook, black, &mut replies);
    replies.is_empty() && crate::core::rook_hits(rook, black, king)
}

fn stalemate(king: u8, rook: u8, black: u8) -> bool {
    let mut replies = Vec::new();
    black_moves(king, rook, black, &mut replies);
    replies.is_empty() && !crate::core::rook_hits(rook, black, king)
}
