//! EXPERIMENT, not adopted (2026-11-11): KRK quarter-board with rank play or
//! file play fixed for phase three.
//!
//! Daniel's proposal: the player decides for rank play or file play and from
//! then on always uses one king shrink target: in rank play the one on the
//! rook's rank, in file play the one on the rook's file. If the rook is on an
//! edge line when phase three first starts, the position decides and the
//! decision is kept: on an edge file our king cannot reach the target on the
//! rook's file, so it is rank play; on an edge rank it is file play. His
//! example: White Ka5, Ra6 v Black Kb7, rank play (target b6).
//!
//! Reading (confirmed for the table of targets; the rest is literal):
//! 3.1 is unchanged. 3.2 and 3.3 use only the chosen target. 3.4 is unchanged
//! (either orthogonal step that guards the rook). Everything outside phase
//! three is the quarter-board method unchanged.
//!
//! `KRK_FP` letters select labelled diagnostic variants. r / f: where the
//! player may choose, always rank play / always file play. Not agreed, for
//! 3.4: n: any guarded king step nearer to the target. w: the king walks
//! round the rook the shortest way to a square at king distance one from the
//! target, over squares next to the rook that Black does not attack. o: as w
//! with orthogonal steps only.

use crate::core::{adjacent, file_of, legal_wtm, rank_of, square_at, white_moves};
use crate::krk::quarter::{self, cage_size};

pub type Move = (u8, u8);

#[derive(Clone, Copy, Debug, PartialEq, Eq, Hash)]
enum Axis {
    Rank,
    File,
}

#[derive(Clone, Copy, Debug, PartialEq, Eq, Hash)]
pub struct Play {
    base: quarter::Play,
    axis: Option<Axis>,
    restore_pending: bool,
}

#[derive(Clone, Copy, Debug)]
pub struct Action {
    pub movement: Move,
    pub label: &'static str,
    next: Play,
}

fn variant(letter: char) -> bool {
    std::env::var("KRK_FP").is_ok_and(|v| v.contains(letter))
}

impl Play {
    pub fn new(king: u8, rook: u8, black: u8) -> Self {
        Self {
            base: quarter::Play::new(king, rook, black),
            axis: None,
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
        let ordinary = Self {
            base: quarter::Play::ordinary(),
            restore_pending: false,
            ..*self
        };
        if self.restore_pending {
            return restore(king, rook, black)
                .into_iter()
                .map(|movement| Action {
                    movement,
                    label: "3.2(2) Restore the quarter cage",
                    next: ordinary,
                })
                .collect();
        }
        let mut probe = self.base;
        let (rule, moves) = probe.rule_moves(king, rook, black);
        let phase_three = self.base == quarter::Play::ordinary()
            && matches!(
                rule,
                Some(quarter::Rule::R1 | quarter::Rule::R2 | quarter::Rule::R3 | quarter::Rule::R4)
            );
        if !phase_three || rule == Some(quarter::Rule::R1) {
            // The position decides when phase three first starts with the
            // rook on an edge line.
            let axis = if phase_three {
                self.axis.or(forced(rook))
            } else {
                self.axis
            };
            let label = rule.map(|r| r.label()).unwrap_or("Quick mating task");
            let next = Self {
                base: probe,
                axis,
                restore_pending: false,
            };
            return moves
                .into_iter()
                .map(|movement| Action {
                    movement,
                    label,
                    next,
                })
                .collect();
        }
        let axes = match self.axis.or(forced(rook)) {
            Some(axis) => vec![axis],
            None if variant('r') => vec![Axis::Rank],
            None if variant('f') => vec![Axis::File],
            None => vec![Axis::Rank, Axis::File],
        };
        let mut actions = Vec::new();
        for axis in axes {
            let (label, moves, pending) = king_rules(king, rook, black, axis);
            actions.extend(moves.into_iter().map(|movement| Action {
                movement,
                label,
                next: Self {
                    axis: Some(axis),
                    restore_pending: pending,
                    ..ordinary
                },
            }));
        }
        actions
    }
}

/// On an edge file only the target on the rook's rank can be reached: rank
/// play. On an edge rank only the target on the rook's file: file play.
fn forced(rook: u8) -> Option<Axis> {
    if matches!(file_of(rook), 0 | 7) {
        Some(Axis::Rank)
    } else if matches!(rank_of(rook), 0 | 7) {
        Some(Axis::File)
    } else {
        None
    }
}

fn distance(a: u8, b: u8) -> i32 {
    (file_of(a) - file_of(b))
        .abs()
        .max((rank_of(a) - rank_of(b)).abs())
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

/// 3.2(2): the guarded rook move that restores the quarter cage at the corner
/// on Black's side of both rook lines.
fn restore(king: u8, rook: u8, black: u8) -> Vec<Move> {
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

/// 3.2–3.4 with the one king shrink target of the chosen play. Returns the
/// label, the moves and whether the 3.2 rook step follows.
fn king_rules(king: u8, rook: u8, black: u8, axis: Axis) -> (&'static str, Vec<Move>, bool) {
    let mut legal = Vec::new();
    white_moves(king, rook, black, &mut legal);
    let sx = (file_of(black) - file_of(rook)).signum();
    let sy = (rank_of(black) - rank_of(rook)).signum();
    let target = match axis {
        Axis::Rank => square_at(file_of(rook) + sx, rank_of(rook)),
        Axis::File => square_at(file_of(rook), rank_of(rook) + sy),
    };
    if legal.contains(&(target, rook)) {
        return ("3.2 Shrink with king and rook", vec![(target, rook)], true);
    }
    let guarded: Vec<_> = legal
        .iter()
        .copied()
        .filter(|&(nk, nr)| nk != king && nr == rook && adjacent(nk, rook))
        .collect();
    if distance(king, target) == 1 && adjacent(target, black) {
        let moves = guarded
            .into_iter()
            .filter(|&(nk, _)| distance(nk, target) == 1)
            .collect();
        return ("3.3 Move aside", moves, false);
    }
    // Diagnostic w (o: orthogonal steps only): the king walks round the rook,
    // over squares next to the rook that Black does not attack, the shortest
    // way to a square at king distance one from the target.
    if variant('w') || variant('o') {
        let free = |s: u8| s != rook && adjacent(s, rook) && !adjacent(s, black);
        let step = |a: u8, c: u8| {
            distance(a, c) == 1
                && (!variant('o') || file_of(a) == file_of(c) || rank_of(a) == rank_of(c))
        };
        let walk = |from: u8| -> i32 {
            let mut seen = vec![from];
            let mut front = vec![from];
            let mut steps = 0;
            while !front.is_empty() {
                if front.iter().any(|&s| distance(s, target) <= 1) {
                    return steps;
                }
                let mut next = Vec::new();
                for &a in &front {
                    for c in 0..64u8 {
                        if step(a, c) && free(c) && !seen.contains(&c) {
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
        let here = walk(king);
        let moves = guarded
            .into_iter()
            .filter(|&(nk, _)| step(king, nk) && walk(nk) < here)
            .collect();
        return ("3.4 Approach", moves, false);
    }
    // Diagnostic n: any guarded king step that is nearer to the target, in
    // place of the orthogonal step.
    let moves = guarded
        .into_iter()
        .filter(|&(nk, _)| {
            if variant('n') {
                distance(nk, target) < distance(king, target)
            } else {
                file_of(nk) == file_of(king) || rank_of(nk) == rank_of(king)
            }
        })
        .collect();
    ("3.4 Approach", moves, false)
}
