//! The two plain starts with one thing changed at a time: a rule left out,
//! another order, another wording, another reading. Shows what each part is
//! worth and which words a player may take loosely.
use crate::board::Move;
use crate::see::*;
use crate::start::{Pick, Rule, safe};
use crate::starts::{CORNER_START, LINE_UP_START, loose};
use kbbk::position::{Position, bishop_attacks};

type Change = (&'static str, Vec<Rule>);

fn new(pick: Pick) -> Rule {
    Rule::new("", pick)
}

/// Like to_far_corner, but if both corners are equally far the player may choose
/// one freely and then go as near to that one as possible.
fn either_corner(p: &Position, m: &Move) -> i32 {
    let ends = ends(m.to);
    if by_eye(ends[0], p.bk) != by_eye(ends[1], p.bk) {
        return to_far_corner(m.to, p.bk);
    }
    let others: Vec<Move> = safe(p).into_iter().filter(|o| o.from == m.from && line(o.to) == line(m.to)).collect();
    let nearest = |e: u8| others.iter().all(|o| by_eye(o.to, e) >= by_eye(m.to, e));
    i32::from(ends.into_iter().any(nearest))
}

/// Rule 1 with another way to count near and far.
fn corner_by(apart: fn(u8, u8) -> i32, p: &Position, m: &Move) -> Option<i32> {
    let ends = ends(m.to);
    let far = ends.map(|e| apart(e, p.bk)).into_iter().max().unwrap();
    let nearest = ends.into_iter().filter(|&e| apart(e, p.bk) == far).map(|e| -apart(m.to, e)).max().unwrap();
    loose(p, m.from).then(|| 1000 * line(m.to) + nearest)
}

/// Rule 2 in the words of the method: a square of the far pair if possible, and
/// of several squares the one at the greatest distance in files plus ranks.
fn far_pair_first(p: &Position, m: &Move) -> Option<i32> {
    on(CENTRE, m.to).then(|| 100 * i32::from(far_pair(p.bk, m.to)) + distance(m.to, p.bk))
}

pub fn corner() -> Vec<Change> {
    let [first, centre] = CORNER_START;
    let with = |pick| vec![new(pick).each(), centre];
    let steps = |p: &Position, m: &Move| on(CENTRE, m.to).then(|| king_steps(m.to, p.bk));
    vec![
        ("none", CORNER_START.to_vec()),
        (
            "the bishop that can reach its long diagonal goes first, then one that can get beside it",
            vec![
                new(|p, m| (loose(p, m.from) && line(m.to) == 2).then(|| to_far_corner(m.to, p.bk))).each(),
                new(|p, m| (loose(p, m.from) && line(m.to) == 1).then(|| to_far_corner(m.to, p.bk))).each(),
                first,
                centre,
            ],
        ),
        ("both bishops are compared, the best move of all", vec![new(first.pick), centre]),
        (
            "the bishop next to Black goes first",
            vec![
                new(|p, m| beside(p.bk, m.from).then(|| 1000 * line(m.to) + to_far_corner(m.to, p.bk))).each(),
                first,
                centre,
            ],
        ),
        (
            "next to Black is not mentioned",
            with(|p, m| (!on(LONG, m.from)).then(|| 1000 * line(m.to) + to_far_corner(m.to, p.bk))),
        ),
        (
            "next to Black, but not from a central square",
            with(|p, m| {
                (!on(LONG, m.from) || beside(p.bk, m.from) && !on(CENTRE, m.from))
                    .then(|| 1000 * line(m.to) + to_far_corner(m.to, p.bk))
            }),
        ),
        (
            "nothing about the diagonal beside it",
            with(|p, m| loose(p, m.from).then(|| 1000 * i32::from(line(m.to) == 2) + to_far_corner(m.to, p.bk))),
        ),
        (
            "beside it, but nowhere else",
            with(|p, m| (loose(p, m.from) && line(m.to) > 0).then(|| 1000 * line(m.to) + to_far_corner(m.to, p.bk))),
        ),
        ("only the corner, no diagonals", with(|p, m| loose(p, m.from).then(|| to_far_corner(m.to, p.bk)))),
        (
            "both corners equally far: the player may choose one freely",
            with(|p, m| loose(p, m.from).then(|| 1000 * line(m.to) + either_corner(p, m))),
        ),
        (
            "as far from Black as possible instead of the corner",
            with(|p, m| loose(p, m.from).then(|| 1000 * line(m.to) + by_eye(m.to, p.bk))),
        ),
        ("any square of the diagonal, no corner", with(|p, m| loose(p, m.from).then(|| line(m.to)))),
        (
            "as near to the centre as possible instead of the corner",
            with(|p, m| loose(p, m.from).then(|| 1000 * line(m.to) - from_middle(m.to))),
        ),
        ("rule 2: any central square", vec![first, new(|_, m| on(CENTRE, m.to).then_some(0))]),
        ("rule 2: files plus ranks", vec![first, new(|p, m| on(CENTRE, m.to).then(|| distance(m.to, p.bk)))]),
        ("rule 2: a square of the far pair first, then files plus ranks", vec![first, new(far_pair_first)]),
        ("rule 1: files plus ranks", with(|p, m| corner_by(distance, p, m))),
        (
            "rule 1: files plus ranks, rule 2: a square of the far pair first, then files plus ranks",
            vec![new(|p, m| corner_by(distance, p, m)).each(), new(far_pair_first)],
        ),
        ("rule 1: king steps", with(|p, m| corner_by(king_steps, p, m))),
        ("rule 2: king steps", vec![first, new(steps)]),
        ("both rules: king steps", vec![new(|p, m| corner_by(king_steps, p, m)).each(), new(steps)]),
        ("rule 2: each bishop its own farther central square", vec![first, centre.each()]),
        ("rule 2 first", vec![centre, first]),
    ]
}

pub fn line_up() -> Vec<Change> {
    let r = LINE_UP_START;
    let only = |order: &[usize]| order.iter().map(|k| r[k - 1]).collect::<Vec<Rule>>();
    let with = |k: usize, pick| {
        let mut rules = r.to_vec();
        rules[k - 1] = new(pick);
        rules
    };
    vec![
        ("none", r.to_vec()),
        ("without rule 1", only(&[2, 3, 4])),
        ("without rule 2", only(&[1, 3, 4])),
        ("without rule 3", only(&[1, 2, 4])),
        ("without rule 4", only(&[1, 2, 3])),
        ("rule 2 first", only(&[2, 1, 3, 4])),
        ("rule 4 first", only(&[4, 1, 2, 3])),
        ("rule 3 before rule 2", only(&[1, 3, 2, 4])),
        ("rule 4 before rule 2", only(&[1, 4, 2, 3])),
        ("rule 4 before rule 3", only(&[1, 2, 4, 3])),
        ("rule 1: any square of the diagonal", with(1, |p, m| (loose(p, m.from) && on(LONG, m.to)).then_some(0))),
        (
            "rule 1: as near to the centre as possible",
            with(1, |p, m| (loose(p, m.from) && on(LONG, m.to)).then(|| -from_middle(m.to))),
        ),
        (
            "rule 1: only a bishop off its long diagonal",
            with(1, |p, m| (!on(LONG, m.from) && on(LONG, m.to)).then(|| by_eye(m.to, p.bk))),
        ),
        (
            "rule 1: files plus ranks",
            with(1, |p, m| (loose(p, m.from) && on(LONG, m.to)).then(|| distance(m.to, p.bk))),
        ),
        (
            "rule 2: any empty square of the diagonal",
            with(2, |_, m| (!on(LONG, m.from) && aims_at(&m.after, m.to).is_some()).then_some(0)),
        ),
        (
            "rule 2: at least two king steps (not next to Black)",
            with(2, |p, m| {
                (!on(LONG, m.from) && aims_at(&m.after, m.to).is_some_and(|e| king_steps(p.bk, e) >= 2)).then_some(0)
            }),
        ),
        (
            "rule 2: at least four king steps",
            with(2, |p, m| {
                (!on(LONG, m.from) && aims_at(&m.after, m.to).is_some_and(|e| king_steps(p.bk, e) >= 4)).then_some(0)
            }),
        ),
        (
            "rule 2: of several squares the nearest to the centre",
            with(2, |p, m| {
                (!on(LONG, m.from) && aims_at(&m.after, m.to).is_some_and(|e| king_steps(p.bk, e) >= 3))
                    .then(|| -from_middle(m.to))
            }),
        ),
        ("rule 3: any move of that bishop", with(3, |_, m| (!on(LONG, m.from)).then_some(0))),
        (
            "rule 3: where the bishop attacks the most squares",
            with(3, |_, m| (!on(LONG, m.from)).then(|| bishop_attacks(m.to, m.after.occupied()).count_ones() as i32)),
        ),
        ("rule 4: any central square", with(4, |_, m| on(CENTRE, m.to).then_some(0))),
        ("rule 4: files plus ranks", with(4, |p, m| on(CENTRE, m.to).then(|| distance(m.to, p.bk)))),
    ]
}
