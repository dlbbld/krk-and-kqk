//! The starts that were tried. The rule texts are the ones a person reads.
//! "Far corner", "beside", "in place" and "points" are working words of this
//! experiment, not terms of the method.
use crate::board::Move;
use crate::see::*;
use crate::start::{Rule, Start};
use kbbk::position::{Position, bishop_attacks, bit};

/// The bishops that have to move first: off the long diagonal, or next to Black.
pub fn loose(p: &Position, s: u8) -> bool {
    !on(LONG, s) || beside(p.bk, s)
}

// The corner start. Our own king is never mentioned, near and far are judged by
// eye, in a straight line. If both ends of a long diagonal are equally far from
// Black, both are far corners.
const CORNER: Rule = Rule::new(
    "Go to the far corner. Take a bishop that is off its long diagonal, or next to Black; if both are, either one. Move it as near to its far corner as possible: on its long diagonal if it can get there, otherwise on a diagonal beside it, otherwise anywhere.",
    |p, m| loose(p, m.from).then(|| 1000 * line(m.to) + to_far_corner(m.to, p.bk)),
)
.each();
const OCCUPY: Rule = Rule::new(
    "Occupy the centre. Move a bishop to a central square: of all the central squares the two bishops can get to, the one farthest from Black.",
    |p, m| on(CENTRE, m.to).then(|| by_eye(m.to, p.bk)),
);
pub const CORNER_START: [Rule; 2] = [CORNER, OCCUPY];

// The same start as four rules used in order: the bishop that can reach its long
// diagonal goes first.
const TO_LONG: Rule = Rule::new(
    "Long diagonal. Move a bishop that is off its long diagonal, or next to Black, to its long diagonal, as near to its far corner as possible.",
    |p, m| (loose(p, m.from) && line(m.to) == 2).then(|| to_far_corner(m.to, p.bk)),
)
.each();
const TO_BESIDE: Rule = Rule::new(
    "Beside it. Move such a bishop to a diagonal beside its long diagonal, as near to its far corner as possible.",
    |p, m| (loose(p, m.from) && line(m.to) == 1).then(|| to_far_corner(m.to, p.bk)),
)
.each();
const TO_ANYWHERE: Rule = Rule::new("Anywhere. Move such a bishop as near to its far corner as possible.", |p, m| {
    loose(p, m.from).then(|| to_far_corner(m.to, p.bk))
})
.each();

// With our king: "in place" instead of "on its long diagonal", and a diagonal
// beside it counts only if our king leaves the way free.
fn loose_k(p: &Position, s: u8) -> bool {
    !placed(p, s) || beside(p.bk, s)
}
const TO_LONG_K: Rule = Rule::new(
    "Long diagonal. Move a bishop that is not in place, or next to Black, into place on its long diagonal, as near to its far corner as possible.",
    |p, m| (loose_k(p, m.from) && line_with_king(&m.after, m.to) == 2).then(|| to_far_corner(m.to, p.bk)),
)
.each();
const TO_BESIDE_K: Rule = Rule::new(
    "Beside it. Move such a bishop to a diagonal beside its long diagonal, if our king does not stand on that diagonal and the bishop could go on from there into place; as near to its far corner as possible.",
    |p, m| (loose_k(p, m.from) && line_with_king(&m.after, m.to) == 1).then(|| to_far_corner(m.to, p.bk)),
)
.each();
const TO_ANYWHERE_K: Rule = Rule::new("Anywhere. Move such a bishop as near to its far corner as possible.", |p, m| {
    loose_k(p, m.from).then(|| to_far_corner(m.to, p.bk))
})
.each();

// The same, but a bishop our king shuts in is freed before anything else.
const FREE: Rule = Rule::new(
    "Free a shut-in bishop. Move a bishop that our king shuts in as near to the centre as possible.",
    |p, m| (on(LONG, m.from) && !placed(p, m.from)).then(|| -from_middle(m.to)),
)
.each();
const TO_LONG_F: Rule = Rule::new(
    "Long diagonal. Move a bishop that is off its long diagonal, or next to Black, to its long diagonal, where our king does not shut it in, as near to its far corner as possible.",
    |p, m| (loose(p, m.from) && line_with_king(&m.after, m.to) == 2).then(|| to_far_corner(m.to, p.bk)),
)
.each();
const TO_BESIDE_F: Rule = Rule::new(
    "Beside it. Move such a bishop to a diagonal beside its long diagonal, if our king does not stand on that diagonal and the bishop could go on from there to its long diagonal without being shut in; as near to its far corner as possible.",
    |p, m| (loose(p, m.from) && line_with_king(&m.after, m.to) == 1).then(|| to_far_corner(m.to, p.bk)),
)
.each();

// The line-up start: four plain rules, our king not mentioned either.
const DIAGONAL: Rule = Rule::new(
    "Take the long diagonal. Move a bishop that is off its long diagonal, or next to Black, to a square of its long diagonal, as far from Black as possible.",
    |p, m| (loose(p, m.from) && on(LONG, m.to)).then(|| by_eye(m.to, p.bk)),
);
const LINE_UP: Rule = Rule::new(
    "Line up. Move a bishop that is off its long diagonal so that it aims at an empty square of that diagonal which is at least three king steps from Black.",
    |p, m| (!on(LONG, m.from) && aims_at(&m.after, m.to).is_some_and(|e| king_steps(p.bk, e) >= 3)).then_some(0),
);
const NEARER: Rule =
    Rule::new("Come closer. Move a bishop that is off its long diagonal as near to the centre as possible.", |_, m| {
        (!on(LONG, m.from)).then(|| -from_middle(m.to))
    });
pub const LINE_UP_START: [Rule; 4] = [DIAGONAL, LINE_UP, NEARER, OCCUPY];

// The line-up start with three phrases about our king.
const DIAGONAL_K: Rule = Rule::new(
    "Take the long diagonal. Move a bishop that is not in place, or next to Black, into place on its long diagonal, as far from Black as possible.",
    |p, m| ((!placed(p, m.from) || beside(p.bk, m.from)) && placed(p, m.to)).then(|| by_eye(m.to, p.bk)),
);
const LINE_UP_K: Rule = Rule::new(
    "Line up. Move a bishop that is not in place so that it aims at an entry square which is at least three king steps from Black or next to our king.",
    |p, m| (!placed(p, m.from) && safe_entry(p, m)).then_some(0),
);
const NEARER_K: Rule = Rule::new(
    "Come closer. Move a bishop that is not in place as near to the centre as possible, if possible so that it looks at a central square.",
    |p, m| (!placed(p, m.from)).then(|| 1000 * i32::from(looks_at_centre(&m.after, m.to)) - from_middle(m.to)),
);

// Starts that count something.

/// Three points for a bishop on a central square, two for a bishop in place on
/// its long diagonal, one for a bishop that looks at a central square from
/// elsewhere.
fn points(p: &Position) -> i32 {
    [p.dark, p.light]
        .map(|s| {
            if on(CENTRE, s) {
                3
            } else if placed(p, s) {
                2
            } else {
                i32::from(looks_at_centre(p, s))
            }
        })
        .iter()
        .sum()
}

fn most_points(p: &Position, m: &Move) -> i32 {
    1000 * points(&m.after) + by_eye(m.to, p.bk)
}

const MOST_POINTS: Rule = Rule::new(
    "Play the move that leaves the bishops with the most points. If several do, land as far from Black as possible.",
    |p, m| Some(most_points(p, m)),
);
const GAIN_POINTS: Rule = Rule::new(
    "If a move raises the points, play the one with the most points, landing as far from Black as possible.",
    |p, m| (points(&m.after) > points(p)).then(|| most_points(p, m)),
);

/// Central squares the bishops look at or stand on, our king in the way.
fn central_squares(q: &Position) -> i32 {
    let held = |s: u8| (bishop_attacks(s, bit(q.wk)) | bit(s)) & CENTRE & !bit(q.wk);
    (held(q.dark).count_ones() + held(q.light).count_ones()) as i32
}

const BOTH_THERE: Rule = Rule::new(
    "If both bishops are on their long diagonals, move one to a central square, as far from Black as possible.",
    |p, m| (on(LONG, p.dark) && on(LONG, p.light) && on(CENTRE, m.to)).then(|| by_eye(m.to, p.bk)),
);
const MOST_CENTRE: Rule = Rule::new(
    "Move a bishop that is off its long diagonal, or next to Black, so that the bishops look at (or stand on) as many central squares as possible. Of several moves take the one nearest to that bishop's far corner.",
    |p, m| loose(p, m.from).then(|| 1000 * central_squares(&m.after) + to_far_corner(m.to, p.bk)),
);

/// The words the rule texts use.
pub const WORDS: &[&str] = &[
    "Near and far: judged by eye, in a straight line, unless king steps are named.",
    "Far corner: the end of a bishop's long diagonal that is farther from Black. If both are equally far, both count.",
    "Beside it: the two diagonals of the same colour next to the long diagonal.",
    "In place: on its long diagonal, and our king does not shut the bishop off from the centre there.",
    "Entry square: the empty square of its long diagonal that a bishop off it could go to next, if it would be in place there.",
    "Points: three for a bishop on a central square, two for a bishop in place elsewhere, one for a bishop that looks at a central square from elsewhere.",
    "Looks at: only our king can be in the way. A central square our king stands on does not count.",
];

pub fn starts() -> Vec<Start> {
    let start = |name, about, rules: &[Rule]| Start { name, about, rules: rules.to_vec() };
    vec![
        start("corner", "two rules, our king never mentioned, either bishop may go first", &CORNER_START),
        start("corner-in-order", "the corner start as four rules in order", &[TO_LONG, TO_BESIDE, TO_ANYWHERE, OCCUPY]),
        start(
            "corner-king",
            "the same with three phrases about our king",
            &[TO_LONG_K, TO_BESIDE_K, TO_ANYWHERE_K, OCCUPY],
        ),
        start(
            "corner-king-free",
            "with two phrases about our king, and a bishop our king shuts in is freed first",
            &[FREE, TO_LONG_F, TO_BESIDE_F, TO_ANYWHERE, OCCUPY],
        ),
        start("line-up", "four rules, our king never mentioned", &LINE_UP_START),
        start("line-up-king", "the same with three phrases about our king", &[DIAGONAL_K, LINE_UP_K, NEARER_K, OCCUPY]),
        start("points", "one rule, most points", &[MOST_POINTS]),
        start("points-helped", "most points with one helper", &[GAIN_POINTS, LINE_UP_K, MOST_POINTS]),
        start("most-centre", "two rules, most central squares looked at", &[BOTH_THERE, MOST_CENTRE]),
    ]
}
