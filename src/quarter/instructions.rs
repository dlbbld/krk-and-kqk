//! The current ordinary instructions, C -> B -> R -> P -> F.
//! Quick owns the starting task; the Q1 check first in C and B may start
//! the same complete mating task during ordinary play.
use crate::core::*;
use super::{cage_after, cage_rectangle_contains};
use std::collections::BTreeSet;

pub type Move = (u8, u8);

#[derive(Clone, Copy, Debug, PartialEq, Eq, PartialOrd, Ord)]
pub enum Rule { CC, C1, C2, BC, B1, B2, B3, R1, R2, PR1, PR2, PF1, PF2, FR1, FR2, FF1, FF2 }

impl Rule {
    pub fn label(self) -> &'static str {
        match self {
            Self::C1 => "C1 Connect directly", Self::C2 => "C2 Prepare the connection",
            Self::CC => "C Q1 opposition check", Self::BC => "B Q1 opposition check",
            Self::B1 => "B1 Build with the rook", Self::B2 => "B2 Build with the king",
            Self::B3 => "B3 Step the rook off the shared line",
            Self::R1 => "R1 Shrink", Self::R2 => "R2 Enable the next shrink",
            Self::PR1 => "PR1 Shrink along the rank", Self::PR2 => "PR2 Position the king",
            Self::PF1 => "PF1 Shrink along the file", Self::PF2 => "PF2 Position the king",
            Self::FR1 => "FR1 Mate", Self::FR2 => "FR2 Wait for the corner",
            Self::FF1 => "FF1 Mate", Self::FF2 => "FF2 Wait for the corner",
        }
    }
    // Keep the historical counter slots available to the older diagnostics.
    pub fn slot(self) -> usize {
        match self {
            Self::C1 => 0, Self::C2 => 1, Self::B1 => 2, Self::B2 => 9, Self::B3 => 10,
            Self::CC => 6, Self::BC => 4,
            Self::R1 => 3, Self::R2 => 5,
            Self::PR1 | Self::PR2 | Self::PF1 | Self::PF2 => 11,
            Self::FR1 | Self::FR2 | Self::FF1 | Self::FF2 => 7,
        }
    }
}

pub const RULES: [Rule; 17] = [Rule::CC, Rule::C1, Rule::C2, Rule::BC, Rule::B1, Rule::B2, Rule::B3,
    Rule::R1, Rule::R2, Rule::PR1, Rule::PR2, Rule::PF1, Rule::PF2,
    Rule::FR1, Rule::FR2, Rule::FF1, Rule::FF2];

fn king_distance(a: u8, b: u8) -> i32 {
    (fx(a) - fx(b)).abs().max((fy(a) - fy(b)).abs())
}
fn orthogonal_distance(a: u8, b: u8) -> i32 {
    (fx(a) - fx(b)).abs() + (fy(a) - fy(b)).abs()
}
fn result(rule: Rule, moves: impl IntoIterator<Item = Move>) -> (Option<Rule>, Vec<Move>) {
    (Some(rule), moves.into_iter().collect::<BTreeSet<_>>().into_iter().collect())
}
fn smallest_cages(moves: &[Move], bk: u8) -> Vec<Move> {
    let smallest = moves.iter().filter_map(|&(k, r)| cage_after(k, r, bk)).min();
    moves.iter().copied().filter(|&(k, r)| cage_after(k, r, bk) == smallest).collect()
}

/// B's limited entry check: connected pieces, no cage, Black in a corner,
/// our king two squares from that corner along either edge. No rook filter.
pub fn build_corner_check(wk: u8, wr: u8, bk: u8) -> bool {
    legal_wtm(wk, wr, bk) && adjacent(wk, wr) && cage_after(wk, wr, bk).is_none()
        && super::q1_opposition_shape(wk, wr, bk)
}

/// C's Q1 check applies before attempting to connect the pieces.
pub fn connect_corner_check(wk: u8, wr: u8, bk: u8) -> bool {
    !adjacent(wk, wr) && super::q1_opposition_shape(wk, wr, bk)
}

/// A complete Q1 task can start only in C or B during ordinary play.
pub fn ordinary_corner_check(wk: u8, wr: u8, bk: u8) -> bool {
    connect_corner_check(wk, wr, bk) || build_corner_check(wk, wr, bk)
}

/// A game driver: checks Quick once at startup and remembers a complete corner
/// task started by Quick, C or B. The entry geometry is not tested during that task.
pub struct QuarterPlay { corner_task: bool }

impl QuarterPlay {
    pub fn new(wk: u8, wr: u8, bk: u8) -> Self {
        Self { corner_task: super::corner_mate_shape(wk, wr, bk) }
    }

    pub fn corner_task_active(&self) -> bool { self.corner_task }

    pub fn moves(&mut self, wk: u8, wr: u8, bk: u8) -> Vec<Move> {
        if self.corner_task { return super::corner_mate_moves(wk, wr, bk); }
        let (rule, moves) = quarter_rule_moves(wk, wr, bk);
        if matches!(rule, Some(Rule::CC | Rule::BC)) { self.corner_task = true; }
        moves
    }
}

/// The rule that applies and EVERY move it permits. A named rule with an empty
/// set is an instruction gap, not permission to fall back to a later phase.
pub fn quarter_rule_moves(wk: u8, wr: u8, bk: u8) -> (Option<Rule>, Vec<Move>) {
    if !legal_wtm(wk, wr, bk) { return (None, Vec::new()); }
    let mut legal = Vec::new();
    white_moves(wk, wr, bk, &mut legal);

    // C owns every unconnected ordinary position, regardless of cage geometry.
    if !adjacent(wk, wr) {
        if connect_corner_check(wk, wr, bk) {
            return result(Rule::CC, super::corner_mate_moves(wk, wr, bk));
        }
        let protected: Vec<_> = legal.iter().copied()
            .filter(|&(k, r)| k == wk && adjacent(wk, r)).collect();
        if !protected.is_empty() {
            let cages: Vec<_> = protected.iter().copied()
                .filter(|&(k, r)| cage_after(k, r, bk).is_some()).collect();
            return result(Rule::C1, if cages.is_empty() { protected } else { smallest_cages(&cages, bk) });
        }
        let mut preparations = Vec::new();
        for &(k, via) in &legal {
            if k != wk || adjacent(via, bk) { continue; }
            let mut second = Vec::new();
            white_moves(wk, via, bk, &mut second);
            if second.iter().any(|&(nk, target)| {
                nk == wk && adjacent(wk, target)
                    && ((fx(via) == fx(wr) && fy(target) == fy(via) && fx(target) != fx(via))
                        || (fy(via) == fy(wr) && fx(target) == fx(via) && fy(target) != fy(via)))
            }) { preparations.push((wk, via)); }
        }
        return result(Rule::C2, preparations);
    }

    // F's only continuation after its waiting move overrides phase selection.
    // Its initial shape requires both P goals, including the king target.
    if let Some(finish) = finish_moves(wk, wr, bk, &legal) { return finish; }

    let Some(size) = cage_after(wk, wr, bk) else {
        if build_corner_check(wk, wr, bk) {
            return result(Rule::BC, super::corner_mate_moves(wk, wr, bk));
        }
        let rook_cages: Vec<_> = legal.iter().copied().filter(|&(k, r)| {
            k == wk && adjacent(wk, r) && cage_after(k, r, bk).is_some()
        }).collect();
        if !rook_cages.is_empty() { return result(Rule::B1, rook_cages); }
        let king_cages: Vec<_> = legal.iter().copied().filter(|&(k, r)| {
            r == wr && k != wk && adjacent(k, wr) && cage_after(k, wr, bk).is_some()
        }).collect();
        if !king_cages.is_empty() { return result(Rule::B2, smallest_cages(&king_cages, bk)); }
        return result(Rule::B3, legal.iter().copied().filter(|&(k, r)| {
            k == wk && ((fy(wk) == fy(wr) && fx(r) == fx(wr) && (fy(r) - fy(wr)).abs() == 1)
                || (fx(wk) == fx(wr) && fy(r) == fy(wr) && (fx(r) - fx(wr)).abs() == 1))
        }));
    };

    let width = if fx(bk) < fx(wr) { fx(wr) } else { 7 - fx(wr) };
    let height = if fy(bk) < fy(wr) { fy(wr) } else { 7 - fy(wr) };
    if width > 1 && height > 1 {
        let shrinks: Vec<_> = legal.iter().copied().filter(|&(k, r)| {
            k == wk && adjacent(wk, r) && cage_after(k, r, bk).is_some_and(|a| a < size)
        }).collect();
        if !shrinks.is_empty() { return result(Rule::R1, shrinks); }
        return reduce_king_moves(wk, wr, bk, &legal);
    }
    push_moves(wk, wr, bk, size, height == 1, &legal)
}

fn reduce_king_moves(wk: u8, wr: u8, bk: u8, legal: &[Move]) -> (Option<Rule>, Vec<Move>) {
    let targets = [mk(fx(wr), fy(wr) + (fy(bk) - fy(wr)).signum()),
        mk(fx(wr) + (fx(bk) - fx(wr)).signum(), fy(wr))];
    let nearer = targets.iter().map(|&t| king_distance(wk, t)).min().unwrap();
    let protected: Vec<_> = legal.iter().copied()
        .filter(|&(k, r)| k != wk && r == wr && adjacent(k, wr)).collect();
    let mut moves = Vec::new();
    for target in targets {
        if king_distance(wk, target) != nearer { continue; }
        let diagonal = (fx(wk) - fx(target)).abs() == 1 && (fy(wk) - fy(target)).abs() == 1;
        if diagonal && adjacent(target, bk) {
            moves.extend(protected.iter().copied().filter(|&(k, _)|
                orthogonal_distance(wk, k) == 1 && orthogonal_distance(k, target) == 1));
        } else if let Some(nearest) = protected.iter().map(|&(k, _)| king_distance(k, target)).min() {
            moves.extend(protected.iter().copied().filter(|&(k, _)| king_distance(k, target) == nearest));
        }
    }
    result(Rule::R2, moves)
}

fn push_moves(wk: u8, wr: u8, bk: u8, size: i32, rank: bool, legal: &[Move]) -> (Option<Rule>, Vec<Move>) {
    let direction = if rank { (fx(bk) - fx(wr)).signum() } else { (fy(bk) - fy(wr)).signum() };
    let shrinks: Vec<_> = legal.iter().copied().filter(|&(k, r)| {
        if k != wk || !adjacent(wk, r) { return false; }
        let along = if rank {
            fy(r) == fy(wr) && (fx(r) - fx(wr)) * direction > 0
                && (fx(bk) - fx(r)).signum() == direction
        } else {
            fx(r) == fx(wr) && (fy(r) - fy(wr)) * direction > 0
                && (fy(bk) - fy(r)).signum() == direction
        };
        along && cage_after(wk, r, bk).is_some_and(|a| a >= 2 && a < size)
    }).collect();
    if !shrinks.is_empty() {
        return result(if rank { Rule::PR1 } else { Rule::PF1 }, smallest_cages(&shrinks, bk));
    }
    let corner = mk(if fx(bk) < fx(wr) { 0 } else { 7 }, if fy(bk) < fy(wr) { 0 } else { 7 });
    let dx = if fx(corner) == 0 { 1 } else { -1 };
    let dy = if fy(corner) == 0 { 1 } else { -1 };
    let target = mk(fx(corner) + dx * if rank { 1 } else { 2 }, fy(corner) + dy * if rank { 2 } else { 1 });
    let rule = if rank { Rule::PR2 } else { Rule::PF2 };
    if wk == target { return result(rule, Vec::new()); }
    // Daniel, 2026-10-03: nearest legal step by king distance, retaining ALL
    // ties, keeping our king outside the complete cage and the rook protected.
    let candidates: Vec<_> = legal.iter().copied().filter(|&(k, r)| {
        r == wr && k != wk && adjacent(k, wr) && !cage_rectangle_contains(k, wr, bk)
    }).collect();
    let nearest = candidates.iter().map(|&(k, _)| king_distance(k, target)).min();
    result(rule, candidates.into_iter().filter(|&(k, _)| Some(king_distance(k, target)) == nearest))
}

fn finish_moves(wk: u8, wr: u8, bk: u8, legal: &[Move]) -> Option<(Option<Rule>, Vec<Move>)> {
    for o in 0..8 {
        let (k, r, b) = (xform8(o, wk), xform8(o, wr), xform8(o, bk));
        if k != mk(1, 2) { continue; }
        let continuation = r == mk(2, 2) && b == mk(0, 0);
        let last_cage = r == mk(2, 1) && (b == mk(0, 0) || b == mk(1, 0));
        if !continuation && !last_cage { continue; }
        let rank = fy(inv_xform8(o, mk(0, 0))) == fy(inv_xform8(o, mk(1, 0)));
        let (rule, to) = if b == mk(0, 0) {
            (if rank { Rule::FR1 } else { Rule::FF1 }, mk(2, 0))
        } else {
            (if rank { Rule::FR2 } else { Rule::FF2 }, mk(2, 2))
        };
        let mv = (wk, inv_xform8(o, to));
        return Some(result(rule, legal.iter().copied().filter(|&m| m == mv)));
    }
    None
}
