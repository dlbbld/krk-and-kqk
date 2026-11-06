//! EXPERIMENT, not adopted (2026-11-06): KRK quarter-board with Daniel's
//! forced-opposition mate added before every ordinary quarter-board turn.
//!
//! Pattern (Daniel's example, rank play): White Kd5, Rc6 v Black Kd8, White
//! to move: 1.Ke6 Ke8 2.Rc8#. Reading: if our king can move so that Black's
//! king has exactly one legal move, and after that move the rook can mate,
//! play that king move; after Black's reply, mate with the rook.
//! Checked at the start of each ordinary turn, not inside 3.2, the Quick task
//! or 5.R2/5.F2.

use crate::core::{black_moves, legal_wtm, rook_hits, white_moves};
use crate::krk::quarter;

pub type Move = (u8, u8);

#[derive(Clone, Copy, Debug, PartialEq, Eq, Hash)]
pub struct Play {
    base: quarter::Play,
    mate_next: bool,
}

#[derive(Clone, Copy, Debug)]
pub struct Action {
    pub movement: Move,
    pub label: &'static str,
    next: Play,
}

const SET_UP: &str = "X.1 Forced opposition: king move";
const MATE: &str = "X.2 Forced opposition: mate";

impl Play {
    pub fn new(king: u8, rook: u8, black: u8) -> Self {
        Self {
            base: quarter::Play::new(king, rook, black),
            mate_next: false,
        }
    }

    pub fn advance(&mut self, action: Action) {
        *self = action.next;
    }

    pub fn moves(&self, king: u8, rook: u8, black: u8) -> Vec<Action> {
        if !legal_wtm(king, rook, black) {
            return Vec::new();
        }
        let ordinary = Self {
            base: quarter::Play::ordinary(),
            mate_next: false,
        };
        if self.mate_next {
            return rook_mates(king, rook, black)
                .into_iter()
                .map(|movement| Action {
                    movement,
                    label: MATE,
                    next: ordinary,
                })
                .collect();
        }
        if self.base == quarter::Play::ordinary() {
            let set_up = forcing_king_moves(king, rook, black);
            if !set_up.is_empty() {
                return set_up
                    .into_iter()
                    .map(|movement| Action {
                        movement,
                        label: SET_UP,
                        next: Self {
                            mate_next: true,
                            ..ordinary
                        },
                    })
                    .collect();
            }
        }
        let mut probe = self.base;
        let (rule, moves) = probe.rule_moves(king, rook, black);
        let label = rule.map(|r| r.label()).unwrap_or("Quick mating task");
        let next = Self {
            base: probe,
            mate_next: false,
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

/// Rook moves that mate at once.
pub fn rook_mates(king: u8, rook: u8, black: u8) -> Vec<Move> {
    let mut legal = Vec::new();
    white_moves(king, rook, black, &mut legal);
    legal
        .into_iter()
        .filter(|&(next_king, next_rook)| {
            next_king == king && next_rook != rook && mate(king, next_rook, black)
        })
        .collect()
}

/// King moves after which Black has exactly one move and the rook then mates.
pub fn forcing_king_moves(king: u8, rook: u8, black: u8) -> Vec<Move> {
    let mut legal = Vec::new();
    white_moves(king, rook, black, &mut legal);
    legal
        .into_iter()
        .filter(|&(next_king, next_rook)| {
            if next_rook != rook || next_king == king {
                return false;
            }
            let mut replies = Vec::new();
            black_moves(next_king, rook, black, &mut replies);
            replies.len() == 1
                && !replies[0].1
                && !rook_mates(next_king, rook, replies[0].0).is_empty()
        })
        .collect()
}
