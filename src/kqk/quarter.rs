//! INCOMPLETE development draft: docs/methods/kqk-quarter-board-method.md.
//! Known move gaps and stalemate choices; not a verified playing method.
//! No other method's controller is consulted; no general stalemate filter.
use super::geometry::{Cage, king_steps, target_band};
use super::position::{legal_wtm, mate_moves, white_moves};
use crate::board::{
    adjacent, corner_opposition, file_of, is_corner, knight_distance, rank_of, square_at,
};
pub type Move = (u8, u8);

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Rule {
    Z1,
    Z2,
    Z3,
    Z4,
    Z5,
    C2,
    C3,
    C4,
    B2,
    B3,
    B4,
    R1,
    R2,
    R3,
    R5,
    FR1,
    FR2,
    FR3,
    FF1,
    FF2,
    FF3,
    T1,
    T2,
    T3,
    M1,
}
pub const RULES: [Rule; 25] = [
    Rule::Z1,
    Rule::Z2,
    Rule::Z3,
    Rule::Z4,
    Rule::Z5,
    Rule::C2,
    Rule::C3,
    Rule::C4,
    Rule::B2,
    Rule::B3,
    Rule::B4,
    Rule::R1,
    Rule::R2,
    Rule::R3,
    Rule::R5,
    Rule::FR1,
    Rule::FR2,
    Rule::FR3,
    Rule::FF1,
    Rule::FF2,
    Rule::FF3,
    Rule::T1,
    Rule::T2,
    Rule::T3,
    Rule::M1,
];
impl Rule {
    pub fn label(self) -> &'static str {
        match self {
            Self::Z1 => "Z1 Corner opposition mate",
            Self::Z2 => "Z2 Shift the queen",
            Self::Z3 => "Z3 Leave the blocked line",
            Self::Z4 => "Z4 Complete the corner cage",
            Self::Z5 => "Z5 Leave the wall",
            Self::C2 => "C2 Build the cage",
            Self::C3 => "C3 Connect",
            Self::C4 => "C4 Prepare the connection",
            Self::B2 => "B2 Build with the queen",
            Self::B3 => "B3 Build with the king",
            Self::B4 => "B4 Step off the shared line",
            Self::R1 => "R1 Shrink",
            Self::R2 => "R2 Restore the cage",
            Self::R3 => "R3 Reach a shrink target",
            Self::R5 => "R5 Approach",
            Self::FR1 => "FR1 Shrink along the rank",
            Self::FR2 => "FR2 Connect the king",
            Self::FR3 => "FR3 Approach the guide",
            Self::FF1 => "FF1 Shrink along the file",
            Self::FF2 => "FF2 Connect the king",
            Self::FF3 => "FF3 Approach the guide",
            Self::T1 => "T1 Reach the target band",
            Self::T2 => "T2 Reduce target band distance",
            Self::T3 => "T3 Keep target band distance",
            Self::M1 => "M1 Mate in one",
        }
    }
}

#[derive(Clone, Copy, Debug, PartialEq, Eq, Hash)]
enum Phase {
    Connect,
    Build,
    Reduce,
    Restore,
    AfterConnect,
    AfterCage,
    FinalBuild,
    Finish,
    CornerStart,
    OtherPost { corner: u8, rank: bool },
    CornerEntry { corner: u8, rank: bool },
}
#[derive(Clone, Copy, Debug, PartialEq, Eq, Hash)]
pub struct Play {
    phase: Phase,
}
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub struct Action {
    pub movement: Move,
    pub rule: Rule,
    next_phase: Phase,
}

impl Play {
    pub fn new(k: u8, q: u8, b: u8) -> Self {
        Self {
            phase: if corner_entry(k, q, b) {
                Phase::CornerStart
            } else {
                initial(k, q, b)
            },
        }
    }
    pub fn advance(&mut self, a: Action) {
        self.phase = a.next_phase;
    }
    pub fn moves(self, k: u8, q: u8, b: u8) -> Vec<Action> {
        if !legal_wtm(k, q, b) {
            return Vec::new();
        }
        let mut legal = Vec::new();
        white_moves(k, q, b, &mut legal);
        let phase = match self.phase {
            Phase::AfterConnect => {
                if guarded_cage(k, q, b) {
                    after_cage(k, q, b)
                } else {
                    Phase::Build
                }
            }
            Phase::AfterCage => after_cage(k, q, b),
            p => p,
        };
        match phase {
            Phase::CornerStart => corner_start(k, q, b, &legal),
            Phase::OtherPost { corner, rank } => one(
                (
                    k,
                    at(corner, if rank { 1 } else { 3 }, if rank { 3 } else { 1 }),
                ),
                Rule::Z4,
                Phase::CornerEntry {
                    corner,
                    rank: !rank,
                },
                &legal,
            ),
            Phase::CornerEntry { corner, rank } => {
                if target_band(k, q, b).is_some() {
                    finish(k, q, b, &legal)
                } else {
                    one(
                        (
                            at(corner, if rank { 4 } else { 0 }, if rank { 0 } else { 4 }),
                            q,
                        ),
                        Rule::Z5,
                        Phase::Finish,
                        &legal,
                    )
                }
            }
            Phase::Connect => {
                if corner_entry(k, q, b) {
                    corner_start(k, q, b, &legal)
                } else {
                    connect(k, q, b, &legal)
                }
            }
            Phase::Build => {
                if corner_entry(k, q, b) {
                    corner_start(k, q, b, &legal)
                } else {
                    build(k, q, b, &legal)
                }
            }
            Phase::Reduce => reduce(k, q, b, false, &legal),
            Phase::Restore => reduce(k, q, b, true, &legal),
            Phase::FinalBuild => final_build(k, q, b, &legal),
            Phase::Finish => finish(k, q, b, &legal),
            Phase::AfterConnect | Phase::AfterCage => unreachable!(),
        }
    }
}
fn actions(moves: impl IntoIterator<Item = Move>, rule: Rule, next_phase: Phase) -> Vec<Action> {
    moves
        .into_iter()
        .map(|movement| Action {
            movement,
            rule,
            next_phase,
        })
        .collect()
}
fn one(m: Move, r: Rule, p: Phase, legal: &[Move]) -> Vec<Action> {
    actions(legal.iter().copied().filter(|&a| a == m), r, p)
}
fn initial(k: u8, q: u8, b: u8) -> Phase {
    if target_band(k, q, b).is_some() {
        Phase::Finish
    } else if !adjacent(k, q) {
        Phase::Connect
    } else if !guarded_cage(k, q, b) {
        Phase::Build
    } else {
        after_cage(k, q, b)
    }
}
fn after_cage(k: u8, q: u8, b: u8) -> Phase {
    if target_band(k, q, b).is_some() {
        Phase::Finish
    } else if dims(q, b).0.min(dims(q, b).1) == 1 {
        Phase::FinalBuild
    } else {
        Phase::Reduce
    }
}
fn guarded_cage(k: u8, q: u8, b: u8) -> bool {
    adjacent(k, q) && Cage::new(q, b).is_some_and(|c| !c.contains(k))
}
fn dims(q: u8, b: u8) -> (i32, i32) {
    (
        if file_of(b) < file_of(q) {
            file_of(q)
        } else {
            7 - file_of(q)
        },
        if rank_of(b) < rank_of(q) {
            rank_of(q)
        } else {
            7 - rank_of(q)
        },
    )
}
fn area(q: u8, b: u8) -> i32 {
    let (w, h) = dims(q, b);
    w * h
}
fn size(q: u8, b: u8) -> i32 {
    let (w, h) = dims(q, b);
    (w + 1) * (h + 1)
}
fn distance(a: u8, b: u8) -> i32 {
    (file_of(a) - file_of(b))
        .abs()
        .max((rank_of(a) - rank_of(b)).abs())
}
fn edge(b: u8) -> bool {
    matches!(file_of(b), 0 | 7) || matches!(rank_of(b), 0 | 7)
}
fn opposition(k: u8, b: u8) -> bool {
    (file_of(k) == file_of(b) && (rank_of(k) - rank_of(b)).abs() == 2)
        || (rank_of(k) == rank_of(b) && (file_of(k) - file_of(b)).abs() == 2)
}
fn corner_entry(k: u8, q: u8, b: u8) -> bool {
    corner_opposition(k, b) || (is_corner(b) && knight_distance(q, b))
}
fn safe_connection(k: u8, q: u8, b: u8) -> bool {
    !(knight_distance(q, b) && (is_corner(b) || (edge(b) && opposition(k, b))))
}
fn useful_cage(k: u8, q: u8, b: u8) -> bool {
    guarded_cage(k, q, b) && area(q, b) != 2
}
fn same_side(old: u8, new: u8, b: u8) -> bool {
    (file_of(old) - file_of(b)) * (file_of(new) - file_of(b)) > 0
        && (rank_of(old) - rank_of(b)) * (rank_of(new) - rank_of(b)) > 0
}
fn corner(q: u8, b: u8) -> u8 {
    square_at(
        if file_of(b) < file_of(q) { 0 } else { 7 },
        if rank_of(b) < rank_of(q) { 0 } else { 7 },
    )
}
fn at(c: u8, x: i32, y: i32) -> u8 {
    square_at(
        file_of(c) + if file_of(c) == 0 { x } else { -x },
        rank_of(c) + if rank_of(c) == 0 { y } else { -y },
    )
}
fn corner_start(k: u8, q: u8, b: u8, legal: &[Move]) -> Vec<Action> {
    if corner_opposition(k, b) {
        return actions(mate_moves(b, legal), Rule::Z1, Phase::Finish);
    }
    let rank = (rank_of(q) - rank_of(b)).abs() == 1;
    let post = at(b, if rank { 3 } else { 1 }, if rank { 1 } else { 3 });
    if post != k {
        one(
            (k, post),
            Rule::Z2,
            Phase::CornerEntry { corner: b, rank },
            legal,
        )
    } else {
        one(
            (k, at(b, 2, 2)),
            Rule::Z3,
            Phase::OtherPost { corner: b, rank },
            legal,
        )
    }
}
fn connect(k: u8, q: u8, b: u8, legal: &[Move]) -> Vec<Action> {
    let guarded: Vec<_> = legal
        .iter()
        .copied()
        .filter(|&(nk, nq)| {
            nk == k
                && adjacent(k, nq)
                && safe_connection(k, nq, b)
                && (!guarded_cage(k, nq, b) || area(nq, b) != 2)
        })
        .collect();
    let cages: Vec<_> = guarded
        .iter()
        .copied()
        .filter(|&(_, nq)| useful_cage(k, nq, b))
        .collect();
    if !cages.is_empty() {
        return actions(cages, Rule::C2, Phase::AfterCage);
    }
    if !guarded.is_empty() {
        return actions(guarded, Rule::C3, Phase::AfterConnect);
    }
    let mut preparations = Vec::new();
    for &(nk, via) in legal {
        if nk != k
            || adjacent(via, b)
            || !safe_connection(k, via, b)
            || (guarded_cage(k, via, b) && area(via, b) == 2)
        {
            continue;
        }
        let mut second = Vec::new();
        white_moves(k, via, b, &mut second);
        if second.into_iter().any(|(sk, t)| {
            sk == k
                && adjacent(k, t)
                && ((file_of(via) == file_of(q)
                    && rank_of(t) == rank_of(via)
                    && file_of(t) != file_of(via))
                    || (rank_of(via) == rank_of(q)
                        && file_of(t) == file_of(via)
                        && rank_of(t) != rank_of(via)))
        }) {
            preparations.push((k, via));
        }
    }
    actions(preparations, Rule::C4, Phase::Connect)
}
fn build(k: u8, q: u8, b: u8, legal: &[Move]) -> Vec<Action> {
    let queens: Vec<_> = legal
        .iter()
        .copied()
        .filter(|&(nk, nq)| nk == k && useful_cage(k, nq, b))
        .collect();
    if !queens.is_empty() {
        return actions(queens, Rule::B2, Phase::AfterCage);
    }
    let kings: Vec<_> = legal
        .iter()
        .copied()
        .filter(|&(nk, nq)| nq == q && nk != k && useful_cage(nk, q, b))
        .collect();
    if !kings.is_empty() {
        return actions(kings, Rule::B3, Phase::AfterCage);
    }
    actions(
        legal.iter().copied().filter(|&(nk, nq)| {
            nk == k
                && adjacent(k, nq)
                && safe_connection(k, nq, b)
                && (!guarded_cage(k, nq, b) || area(nq, b) != 2)
                && distance(q, nq) == 1
                && ((file_of(k) == file_of(q) && rank_of(nq) == rank_of(q))
                    || (rank_of(k) == rank_of(q) && file_of(nq) == file_of(q)))
        }),
        Rule::B4,
        Phase::AfterConnect,
    )
}
fn reduce(k: u8, q: u8, b: u8, restore: bool, legal: &[Move]) -> Vec<Action> {
    if restore {
        return actions(
            legal
                .iter()
                .copied()
                .filter(|&(nk, nq)| nk == k && guarded_cage(k, nq, b) && area(nq, b) > 2),
            Rule::R2,
            Phase::AfterCage,
        );
    }
    let queens: Vec<_> = legal
        .iter()
        .copied()
        .filter(|&(nk, nq)| {
            nk == k
                && Cage::new(nq, b).is_some_and(|c| !c.contains(k))
                && (!adjacent(nq, b) || adjacent(nq, k))
                && same_side(q, nq, b)
                && area(nq, b) > 2
        })
        .collect();
    let lines: Vec<_> = queens
        .iter()
        .copied()
        .filter(|&(_, nq)| dims(nq, b).0.min(dims(nq, b).1) == 1)
        .collect();
    let final_moves: Vec<_> = lines
        .iter()
        .copied()
        .filter(|&(_, nq)| area(nq, b) == 3)
        .collect();
    if dims(q, b).0.min(dims(q, b).1) == 2 && !final_moves.is_empty() {
        return actions(final_moves, Rule::R1, Phase::AfterCage);
    }
    if dims(q, b).0.min(dims(q, b).1) == 2 && !lines.is_empty() {
        return actions(lines, Rule::R1, Phase::AfterCage);
    }
    let shrinks: Vec<_> = queens
        .into_iter()
        .filter(|&(_, nq)| adjacent(k, nq) && size(nq, b) < size(q, b))
        .collect();
    if let Some(min) = shrinks.iter().map(|&(_, nq)| size(nq, b)).min() {
        let mut result = actions(
            shrinks.into_iter().filter(|&(_, nq)| size(nq, b) == min),
            Rule::R1,
            Phase::Reduce,
        );
        for action in &mut result {
            let (width, height) = dims(action.movement.1, b);
            if width.min(height) == 1 {
                action.next_phase = Phase::AfterCage;
            }
        }
        return result;
    }
    let targets = [
        square_at(file_of(q), rank_of(q) + (rank_of(b) - rank_of(q)).signum()),
        square_at(file_of(q) + (file_of(b) - file_of(q)).signum(), rank_of(q)),
    ];
    let forbidden = edge(b) && knight_distance(q, b) && dims(q, b).0.min(dims(q, b).1) == 2;
    let kings: Vec<_> = legal
        .iter()
        .copied()
        .filter(|&(nk, nq)| nq == q && nk != k && !(forbidden && targets.contains(&nk)))
        .collect();
    let arrivals: Vec<_> = kings
        .iter()
        .copied()
        .filter(|&(nk, _)| targets.contains(&nk))
        .collect();
    if !arrivals.is_empty() {
        return actions(arrivals, Rule::R3, Phase::Restore);
    }
    actions(
        kings.into_iter().filter(|&(nk, _)| {
            adjacent(nk, q) && (file_of(nk) == file_of(k) || rank_of(nk) == rank_of(k))
        }),
        Rule::R5,
        Phase::Reduce,
    )
}
fn final_build(k: u8, q: u8, b: u8, legal: &[Move]) -> Vec<Action> {
    if target_band(k, q, b).is_some() {
        return finish(k, q, b, legal);
    }
    let rank = dims(q, b).1 == 1;
    let c = corner(q, b);
    let post = at(c, if rank { 3 } else { 1 }, if rank { 1 } else { 3 });
    let guide = at(c, 2, 2);
    let sr = if rank { Rule::FR1 } else { Rule::FF1 };
    let shrinks: Vec<_> = legal
        .iter()
        .copied()
        .filter(|&(nk, nq)| {
            nk == k
                && Cage::new(nq, b).is_some_and(|g| !g.contains(k))
                && (!adjacent(nq, b) || adjacent(nq, k))
                && (adjacent(k, nq) || nq == post)
                && if rank {
                    rank_of(nq) == rank_of(q)
                        && (file_of(nq) - file_of(q)) * (file_of(c) - file_of(q)) > 0
                        && (file_of(nq) - file_of(post)) * (file_of(q) - file_of(c)) >= 0
                } else {
                    file_of(nq) == file_of(q)
                        && (rank_of(nq) - rank_of(q)) * (rank_of(c) - rank_of(q)) > 0
                        && (rank_of(nq) - rank_of(post)) * (rank_of(q) - rank_of(c)) >= 0
                }
        })
        .collect();
    if let Some(min) = shrinks.iter().map(|&(_, nq)| size(nq, b)).min() {
        return actions(
            shrinks.into_iter().filter(|&(_, nq)| size(nq, b) == min),
            sr,
            Phase::AfterCage,
        );
    }
    let connected = adjacent(k, q);
    let steps: Vec<_> = king_steps(k, q, b, legal)
        .into_iter()
        .filter(|&(nk, _)| !connected || adjacent(nk, q))
        .collect();
    let target = if connected { guide } else { q };
    let min = steps.iter().map(|&(nk, _)| distance(nk, target)).min();
    let r = match (rank, connected) {
        (true, false) => Rule::FR2,
        (false, false) => Rule::FF2,
        (true, true) => Rule::FR3,
        (false, true) => Rule::FF3,
    };
    actions(
        steps
            .into_iter()
            .filter(|&(nk, _)| Some(distance(nk, target)) == min),
        r,
        Phase::FinalBuild,
    )
}
fn finish(k: u8, q: u8, b: u8, legal: &[Move]) -> Vec<Action> {
    let Some(band) = target_band(k, q, b) else {
        return Vec::new();
    };
    if band.contains(&k) {
        return actions(mate_moves(b, legal), Rule::M1, Phase::Finish);
    }
    let steps = king_steps(k, q, b, legal);
    let on: Vec<_> = steps
        .iter()
        .copied()
        .filter(|&(nk, _)| band.contains(&nk))
        .collect();
    if !on.is_empty() {
        return actions(on, Rule::T1, Phase::Finish);
    }
    let d = |s| band.iter().map(|&t| distance(s, t)).min().unwrap();
    let closer: Vec<_> = steps
        .iter()
        .copied()
        .filter(|&(nk, _)| d(nk) < d(k))
        .collect();
    if !closer.is_empty() {
        return actions(closer, Rule::T2, Phase::Finish);
    }
    actions(
        steps.into_iter().filter(|&(nk, _)| d(nk) == d(k)),
        Rule::T3,
        Phase::Finish,
    )
}
