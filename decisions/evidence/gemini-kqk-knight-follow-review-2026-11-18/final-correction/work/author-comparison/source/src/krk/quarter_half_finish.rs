//! EXPERIMENT, not adopted (2026-11-06): KRK quarter-board play that switches
//! to the KRK half-board phase two once our king is on the line next to the
//! rook's line, with a half cage between them (rank play: Black beyond the
//! rook's rank, our king on the rank next to it on the other side; file play
//! the same with files). From then on the half-board rules 2.R1–2.R7 (or
//! 2.F1–2.F7) are played unchanged with that direction held.
//!
//! The switch is checked at the start of each ordinary quarter-board turn, not
//! inside a pending two-move manoeuvre, Quick task or phase-five mate.
//! `KRK_QH=E` (diagnostic) also requires Black's king on the edge line.

use crate::core::{file_of, legal_wtm, rank_of};
use crate::krk::{half, quarter};

pub type Move = (u8, u8);

#[derive(Clone, Copy, Debug, PartialEq, Eq, Hash)]
pub struct Play {
    base: quarter::Play,
    half: Option<half::Play>,
}

#[derive(Clone, Copy, Debug)]
pub struct Action {
    pub movement: Move,
    pub label: &'static str,
    next: Play,
}

fn edge_only() -> bool {
    std::env::var("KRK_QH").is_ok_and(|v| v.contains('E'))
}

impl Play {
    pub fn new(king: u8, rook: u8, black: u8) -> Self {
        Self {
            base: quarter::Play::new(king, rook, black),
            half: None,
        }
    }

    pub fn advance(&mut self, action: Action) {
        *self = action.next;
    }

    pub fn moves(&self, king: u8, rook: u8, black: u8) -> Vec<Action> {
        if !legal_wtm(king, rook, black) {
            return Vec::new();
        }
        if let Some(play) = self.half {
            return half_actions(play, king, rook, black);
        }
        if self.base == quarter::Play::ordinary() {
            let mut actions = Vec::new();
            for axis in [half::Axis::Rank, half::Axis::File] {
                if switch_axis(king, rook, black, axis) {
                    actions.extend(half_actions(
                        half::Play::ordinary(Some(axis)),
                        king,
                        rook,
                        black,
                    ));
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
            half: None,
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

fn switch_axis(king: u8, rook: u8, black: u8, axis: half::Axis) -> bool {
    if half::cage(king, rook, black, axis).is_none() {
        return false;
    }
    let line: fn(u8) -> i32 = match axis {
        half::Axis::Rank => rank_of,
        half::Axis::File => file_of,
    };
    (line(king) - line(rook)).abs() == 1 && (!edge_only() || matches!(line(black), 0 | 7))
}

fn half_actions(play: half::Play, king: u8, rook: u8, black: u8) -> Vec<Action> {
    play.moves(king, rook, black)
        .into_iter()
        .map(|action| {
            let mut after = play;
            after.advance(action);
            Action {
                movement: action.movement,
                label: action.rule.label(),
                next: Play {
                    base: quarter::Play::ordinary(),
                    half: Some(after),
                },
            }
        })
        .collect()
}
