//! A start is an ordered list of rules. In a position the first rule that gives
//! a safe bishop move is used. Its highest score is permitted, and so is every
//! tie. A rule marked "each" compares a bishop's moves only with each other, so
//! either bishop may be moved.
use crate::board::{Board, Move, NEVER, SIZE, parallel};
use kbbk::position::Position;

pub type Pick = fn(&Position, &Move) -> Option<i32>;

#[derive(Clone, Copy)]
pub struct Rule {
    pub text: &'static str,
    pub pick: Pick,
    pub each: bool,
}

impl Rule {
    pub const fn new(text: &'static str, pick: Pick) -> Rule {
        Rule { text, pick, each: false }
    }
    pub const fn each(self) -> Rule {
        Rule { each: true, ..self }
    }
}

pub struct Start {
    pub name: &'static str,
    pub about: &'static str,
    pub rules: Vec<Rule>,
}

/// Bishop moves that neither leave a bishop to be taken nor stalemate.
pub fn safe(p: &Position) -> Vec<Move> {
    p.white_moves()
        .filter(|q| q.wk == p.wk && !q.can_capture() && !q.stalemate())
        .map(|after| {
            let (from, to) = if after.dark != p.dark { (p.dark, after.dark) } else { (p.light, after.light) };
            Move { from, to, after }
        })
        .collect()
}

/// The rule used and every move it permits.
pub fn choose(p: &Position, rules: &[Rule]) -> Option<(usize, Vec<Move>)> {
    let moves = safe(p);
    rules.iter().enumerate().find_map(|(k, r)| {
        let score: Vec<(Move, i32)> = moves.iter().filter_map(|m| Some((*m, (r.pick)(p, m)?))).collect();
        let best = |m: &Move| score.iter().filter(|(o, _)| !r.each || o.from == m.from).map(|s| s.1).max();
        let kept: Vec<Move> = score.iter().filter(|(m, s)| best(m) == Some(*s)).map(|s| s.0).collect();
        (!kept.is_empty()).then_some((k, kept))
    })
}

/// Permitted moves as bits and the rule used, for all positions of one board.
pub fn permitted(b: &Board, rules: &[Rule]) -> (Vec<u32>, Vec<u8>) {
    permitted_until(b, &b.goal, rules)
}

pub fn permitted_until(b: &Board, goal: &[bool], rules: &[Rule]) -> (Vec<u32>, Vec<u8>) {
    let mut mask = vec![0; SIZE];
    let mut used = vec![u8::MAX; SIZE];
    for i in (0..SIZE).filter(|&i| b.white[i] && !goal[i]) {
        if let Some((k, moves)) = choose(&b.position(i), rules) {
            used[i] = k as u8;
            mask[i] = moves.iter().fold(0, |a, m| a | b.bit_of(i, &m.after));
        }
    }
    (mask, used)
}

#[derive(Default, Clone)]
pub struct Tally {
    pub starts: u64,
    pub possible: u64,
    /// Every permitted choice works against every reply, and the same if an
    /// early bishop mate does not count.
    pub every: u64,
    pub every_pair: u64,
    /// White can succeed by choosing among the permitted moves.
    pub some: u64,
    pub longest: u8,
    /// Starts by the longest number of moves.
    pub route: [u64; 32],
    /// Our king's square, starts, possible, every, longest.
    pub by_king: Vec<(u8, u64, u64, u64, u8)>,
}

pub fn tally(b: &Board, mask: &[u32]) -> Tally {
    let every = b.every(&b.goal, mask, true);
    let strict = b.every(&b.goal, mask, false);
    let (some, _) = b.solve(&b.goal, Some(mask), true);
    let mut t = Tally::default();
    for i in (0..SIZE).filter(|&i| b.start[i]) {
        let add = |v: u8| b.weight * u64::from(v != NEVER);
        t.starts += b.weight;
        t.possible += add(b.free[i]);
        t.every += add(every[i]);
        t.every_pair += add(strict[i]);
        t.some += add(some[i]);
        if every[i] != NEVER {
            t.longest = t.longest.max(every[i]);
            t.route[every[i] as usize] += b.weight;
        }
    }
    t.by_king.push((b.wk, t.starts, t.possible, t.every, t.longest));
    t
}

pub fn sum(rows: Vec<Tally>) -> Tally {
    rows.into_iter().fold(Tally::default(), |mut t, r| {
        t.starts += r.starts;
        t.possible += r.possible;
        t.every += r.every;
        t.every_pair += r.every_pair;
        t.some += r.some;
        t.longest = t.longest.max(r.longest);
        t.route.iter_mut().zip(r.route).for_each(|(a, b)| *a += b);
        t.by_king.extend(r.by_king);
        t
    })
}

pub fn measure(boards: &[Board], rules: &[Rule]) -> Tally {
    sum(parallel(boards, |b| tally(b, &permitted(b, rules).0)))
}
