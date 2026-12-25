//! The present phase one, for comparison. As written it is asked from the
//! project's controller; a permitted king move counts as a failure. Without its
//! king rules (1.2, 1.8, 1.9) the remaining rules are repeated here, because the
//! controller gives only the first rule that applies.
use crate::board::{Board, Move, SIZE};
use crate::checker::is_pair;
use crate::see::*;
use crate::start::Rule;
use kbbk::controller::{State, choices};
use kbbk::position::{Position, bishop_attacks, bit};

/// Permitted moves as bits, and the starts in which a king move is permitted.
pub fn as_written(b: &Board) -> (Vec<u32>, u64) {
    let mut mask = vec![0; SIZE];
    let mut king = 0;
    for i in (0..SIZE).filter(|&i| b.white[i] && !b.goal[i] && !b.position(i).drawn()) {
        let all = choices(b.position(i), State::default());
        if all.iter().any(|c| c.after.wk != b.wk) {
            king += b.weight * u64::from(b.start[i]);
        } else {
            mask[i] = all.iter().fold(0, |a, c| a | b.bit_of(i, &c.after));
        }
    }
    (mask, king)
}

/// The two pairs that fit Black's triangle, far and near.
fn far(k: u8) -> u64 {
    let (x, y) = (k % 8, k / 8);
    if x == y || x + y == 7 {
        0
    } else if y > x && x + y > 7 {
        bit(27) | bit(28)
    } else if y > x {
        bit(28) | bit(36)
    } else if x + y < 7 {
        bit(35) | bit(36)
    } else {
        bit(27) | bit(35)
    }
}

/// The near pair where the project's goal test accepts it.
fn near(k: u8) -> u64 {
    let pair = CENTRE & !far(k);
    let square = |a: u8, b: u8| if on(pair, a) { a } else { b };
    let p = Position { wk: 0, dark: square(27, 36), light: square(28, 35), bk: k };
    if far(k) != 0 && is_pair(p) { pair } else { 0 }
}

fn all_in_six(q: &Position) -> bool {
    q.black_moves().all(|r| near(r.bk) == r.bishops())
}

fn can_complete(r: Position, pair: u64) -> bool {
    r.white_moves().any(|q| q.wk == r.wk && q.bishops() == pair && !q.can_capture() && !q.stalemate() && all_in_six(&q))
}

fn yes(ok: bool) -> Option<i32> {
    ok.then_some(0)
}

fn line_up(p: &Position, m: &Move) -> Option<i32> {
    if on(LONG, m.from) || on(LONG, m.to) {
        return None;
    }
    let entry = squares(bishop_attacks(m.to, m.after.occupied()) & LONG & !m.after.occupied()).next()?;
    let (central, n) = (on(CENTRE, entry), king_steps(p.bk, entry));
    let aim = if central { n >= 2 || p.bishops() & LONG != 0 && on(CENTRE, p.bk) } else { n >= 3 };
    let first = p.bishops() & CENTRE == 0 && n >= 3;
    aim.then(|| 100 * (2 * i32::from(first) + i32::from(central)) + distance(m.to, p.bk))
}

/// The eleven bishop rules of the present phase one, in their order.
pub fn bishop_rules() -> Vec<Rule> {
    vec![
        Rule::new("1.1", |_, m| yes(m.after.mate())),
        Rule::new("1.1a", |p, m| yes(near(p.bk) != 0 && m.after.bishops() == near(p.bk) && all_in_six(&m.after))),
        Rule::new("1.1b", |p, m| {
            let n = near(p.bk);
            yes(on(n, m.to)
                && m.after.bishops() != n
                && m.after.black_moves().all(|r| near(r.bk) == n && can_complete(r, n)))
        }),
        Rule::new("1.1c", |p, m| yes(p.bishops() & !CENTRE == 0 && far(p.bk) != 0 && m.after.bishops() == far(p.bk))),
        Rule::new("1.3", |p, m| yes(p.bishops() & !LONG == 0 && on(far(p.bk), m.to))),
        Rule::new("1.4", |_, m| yes(!on(LONG, m.from) && on(LONG, m.to))),
        Rule::new("1.5", |p, m| {
            (on(LONG, m.from) && beside(p.bk, m.from)).then(|| 100 * i32::from(on(LONG, m.to)) + distance(m.to, p.bk))
        }),
        Rule::new("1.6", line_up),
        Rule::new("1.7", |p, m| yes(p.bishops() & !LONG == 0 && on(CENTRE, m.to) && m.after.check())),
        Rule::new("1.7a", |p, m| {
            let turned = m.to ^ (p.bk ^ 28); // Black's king on e4
            yes(matches!(p.wk, 0 | 7 | 56 | 63) && on(CENTRE, p.bk) && !on(LONG, m.from) && matches!(turned, 34 | 43))
        }),
        Rule::new("1.10", |_, m| (!on(LONG, m.from)).then(|| -from_centre(m.to))),
    ]
}
