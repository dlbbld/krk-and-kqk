//! All positions with our king on one square, and the searches on them.
//! In this experiment only bishops move, so the game splits by our king's
//! square. Ten squares stand for all 64: every rule tested stays the same when
//! the board is turned or reflected.

use crate::checker;
use kbbk::controller::{Rule as Draft, State, choices};
use kbbk::position::{Position, Turn};

pub const NEVER: u8 = u8::MAX;
pub const SIZE: usize = 1 << 16;

/// One square for each class, and the number of squares in the class.
pub const KINGS: [(u8, u64); 10] =
    [(0, 4), (1, 8), (2, 8), (3, 8), (9, 4), (10, 8), (11, 8), (18, 4), (19, 8), (27, 4)];

const CAPTURE: u8 = 1;
const STALEMATE: u8 = 2;
const MATE: u8 = 4;

#[derive(Clone, Copy)]
pub struct Move {
    pub from: u8,
    pub to: u8,
    pub after: Position,
}

pub struct Board {
    pub wk: u8,
    pub weight: u64,
    /// White to move, legal.
    pub white: Vec<bool>,
    /// A counted start: winning and outside phase zero.
    pub start: Vec<bool>,
    /// A start of phase zero, left out of the count.
    pub zero: Vec<bool>,
    /// The correct central pair stands.
    pub goal: Vec<bool>,
    /// Bishop moves by position: offset, position after the move.
    offset: Vec<u32>,
    next: Vec<u16>,
    flags: Vec<u8>,
    reply_offset: Vec<u32>,
    reply: Vec<u16>,
    back: Vec<Vec<(u16, u8)>>,
    came: Vec<Vec<u16>>,
    /// Fewest bishop moves to the pair or a bishop mate, any bishop move allowed.
    pub free: Vec<u8>,
    /// The same with Black to move.
    pub free_black: Vec<u8>,
}

impl Board {
    pub fn new(wk: u8, weight: u64) -> Self {
        let mut b = Board {
            wk,
            weight,
            white: vec![false; SIZE],
            start: vec![false; SIZE],
            zero: vec![false; SIZE],
            goal: vec![false; SIZE],
            offset: vec![0],
            next: vec![],
            flags: vec![0; SIZE],
            reply_offset: vec![0],
            reply: vec![],
            back: vec![vec![]; SIZE],
            came: vec![vec![]; SIZE],
            free: vec![],
            free_black: vec![],
        };
        for i in 0..SIZE {
            let p = b.position(i);
            if p.valid(Turn::Black) {
                b.flags[i] = CAPTURE * u8::from(p.can_capture())
                    + STALEMATE * u8::from(p.stalemate())
                    + MATE * u8::from(p.mate());
                for q in p.black_moves() {
                    let r = q.index() & 0xffff;
                    b.reply.push(r as u16);
                    b.came[r].push(i as u16);
                }
            }
            b.reply_offset.push(b.reply.len() as u32);
        }
        for i in 0..SIZE {
            let p = b.position(i);
            if p.valid(Turn::White) {
                b.white[i] = true;
                b.goal[i] = checker::is_pair(p);
                b.zero[i] = !b.goal[i] && choices(p, State::default()).first().is_some_and(|c| c.rule == Draft::Ba3);
                b.start[i] = !p.drawn() && !b.zero[i];
                for (m, q) in p.white_moves().filter(|q| q.wk == wk).enumerate() {
                    let j = q.index() & 0xffff;
                    b.next.push(j as u16);
                    b.back[j].push((i as u16, m as u8));
                }
            }
            b.offset.push(b.next.len() as u32);
        }
        (b.free, b.free_black) = b.solve(&b.goal, None, true);
        b
    }

    pub fn position(&self, i: usize) -> Position {
        Position::from_index((self.wk as usize) << 16 | i)
    }

    /// Bishop move number m.
    pub fn step(&self, i: usize, m: usize) -> Move {
        let p = self.position(i);
        let after = self.position(self.next[self.offset[i] as usize + m] as usize);
        let (from, to) = if after.dark != p.dark { (p.dark, after.dark) } else { (p.light, after.light) };
        Move { from, to, after }
    }

    /// The bit of the bishop move that leads to this position.
    pub fn bit_of(&self, i: usize, after: &Position) -> u32 {
        let j = (after.index() & 0xffff) as u16;
        let row = &self.next[self.offset[i] as usize..self.offset[i + 1] as usize];
        1 << row.iter().position(|&n| n == j).unwrap()
    }

    pub fn steps(&self, i: usize, mask: u32) -> impl Iterator<Item = Move> + '_ {
        (0..32).filter(move |m| mask >> m & 1 != 0).map(move |m| self.step(i, m))
    }

    pub fn replies(&self, m: &Move) -> &[u16] {
        let j = m.after.index() & 0xffff;
        &self.reply[self.reply_offset[j] as usize..self.reply_offset[j + 1] as usize]
    }

    /// The backward search of the project's checker on one king square: fewest
    /// White moves that force the goal, choosing among the permitted moves.
    pub fn solve(&self, goal: &[bool], permitted: Option<&[u32]>, mate: bool) -> (Vec<u8>, Vec<u8>) {
        let mut white = vec![NEVER; SIZE];
        let mut black = vec![NEVER; SIZE];
        let mut queue = std::collections::VecDeque::new();
        // A bishop Black can take stays in the count forever.
        let mut waiting: Vec<u8> = (0..SIZE)
            .map(|i| (self.reply_offset[i + 1] - self.reply_offset[i]) as u8 + (self.flags[i] & CAPTURE))
            .collect();
        for i in 0..SIZE {
            if self.white[i] && goal[i] {
                white[i] = 0;
                queue.push_back((true, i, 0u8));
            }
            if mate && self.flags[i] & MATE != 0 {
                black[i] = 0;
                queue.push_back((false, i, 0));
            }
        }
        while let Some((turn, i, d)) = queue.pop_front() {
            if turn {
                for &j in &self.came[i] {
                    let j = j as usize;
                    waiting[j] -= 1;
                    if waiting[j] == 0 {
                        black[j] = d;
                        queue.push_back((false, j, d));
                    }
                }
            } else {
                for &(w, m) in &self.back[i] {
                    let w = w as usize;
                    if white[w] == NEVER && permitted.is_none_or(|p| p[w] >> m & 1 != 0) {
                        white[w] = d + 1;
                        queue.push_back((true, w, d + 1));
                    }
                }
            }
        }
        (white, black)
    }

    /// Every permitted choice against every reply: the longest number of White
    /// moves, or NEVER if a line has no rule, loses a bishop, stalemates or
    /// can return to a position on the way.
    pub fn every(&self, goal: &[bool], permitted: &[u32], mate: bool) -> Vec<u8> {
        const NEW: u8 = 254;
        const OPEN: u8 = 253;
        fn go(b: &Board, goal: &[bool], permitted: &[u32], mate: bool, value: &mut [u8], i: usize) -> u8 {
            match value[i] {
                NEW => {}
                OPEN => return NEVER,
                v => return v,
            }
            if goal[i] {
                value[i] = 0;
                return 0;
            }
            value[i] = OPEN;
            let mut longest = (permitted[i] != 0).then_some(0);
            'all: for q in b.steps(i, permitted[i]) {
                let f = b.flags[q.after.index() & 0xffff];
                if f & (CAPTURE | STALEMATE) != 0 || (f & MATE != 0 && !mate) {
                    longest = None;
                    break;
                }
                for &r in b.replies(&q) {
                    match go(b, goal, permitted, mate, value, r as usize) {
                        NEVER => {
                            longest = None;
                            break 'all;
                        }
                        v => longest = longest.max(Some(v)),
                    }
                }
            }
            value[i] = longest.map_or(NEVER, |v| v + 1);
            value[i]
        }
        let mut value = vec![NEW; SIZE];
        for i in 0..SIZE {
            if self.white[i] {
                go(self, goal, permitted, mate, &mut value, i);
            }
        }
        value
    }
}

/// Run one task per item on a few threads with a deep stack.
pub fn parallel<T: Sync, R: Send>(items: &[T], f: impl Fn(&T) -> R + Sync) -> Vec<R> {
    let next = std::sync::atomic::AtomicUsize::new(0);
    let out: Vec<std::sync::Mutex<Option<R>>> = items.iter().map(|_| std::sync::Mutex::new(None)).collect();
    std::thread::scope(|s| {
        for _ in 0..items.len().min(4) {
            std::thread::Builder::new()
                .stack_size(256 << 20)
                .spawn_scoped(s, || {
                    loop {
                        let i = next.fetch_add(1, std::sync::atomic::Ordering::Relaxed);
                        let Some(item) = items.get(i) else { break };
                        *out[i].lock().unwrap() = Some(f(item));
                    }
                })
                .unwrap();
        }
    });
    out.into_iter().map(|m| m.into_inner().unwrap().unwrap()).collect()
}

pub fn boards() -> Vec<Board> {
    parallel(&KINGS, |&(k, w)| Board::new(k, w))
}
