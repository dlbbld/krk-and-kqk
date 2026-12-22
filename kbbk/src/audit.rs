//! Exhaustive, longest-permitted-line checker. No minimisation over White's
//! choices. Each White move costs one, regardless of the length of a script.

use crate::controller::{Choice, Rule, State, choices};
use crate::position::{NPOS, Position, Turn};
use std::collections::HashMap;

const VISITING: u8 = u8::MAX;

pub struct Report {
    pub starts: usize,
    pub draws: usize,
    pub at_limit: usize,
    pub longest: Position,
    pub maximum: u8,
    pub sum: u64,
    pub white_edges: usize,
    pub black_edges: usize,
    pub finish_states: usize,
    pub by_rule: Vec<usize>,
}

pub struct Audit {
    setup: Vec<u8>,
    finish: HashMap<(Position, State), u8>,
    white_edges: usize,
    black_edges: usize,
    by_rule: Vec<usize>,
    entries: Vec<Position>,
}

impl Default for Audit {
    fn default() -> Self {
        Self {
            entries: vec![],
            setup: vec![0; NPOS],
            finish: HashMap::new(),
            white_edges: 0,
            black_edges: 0,
            by_rule: vec![0; Rule::ALL.len()],
        }
    }
}

impl Audit {
    fn value(&self, p: Position, state: State) -> u8 {
        if state == State::default() {
            self.setup[p.index()]
        } else {
            *self.finish.get(&(p, state)).unwrap_or(&0)
        }
    }
    fn mark(&mut self, p: Position, state: State, d: u8) {
        if state == State::default() {
            self.setup[p.index()] = d;
        } else {
            self.finish.insert((p, state), d);
        }
    }

    fn depth(&mut self, p: Position, state: State) -> u8 {
        let known = self.value(p, state);
        assert_ne!(known, VISITING, "cycle at {} {state:?}", p.fen(Turn::White));
        if known != 0 {
            return known;
        }
        assert!(p.valid(Turn::White) && !p.drawn());
        self.mark(p, state, VISITING);
        let moves = choices(p, state);
        assert!(
            !moves.is_empty(),
            "no move at {} {state:?}",
            p.fen(Turn::White)
        );
        let mut longest = 0;
        for c in moves {
            let q = c.after;
            if state == State::default() && c.next != state {
                self.entries.push(p);
            }
            assert!(p.white_moves().any(|m| m == q));
            assert!(
                !q.can_capture() && !q.stalemate() && !q.trap(),
                "draw at {} {c:?}",
                q.fen(Turn::Black)
            );
            self.white_edges += 1;
            self.by_rule[c.rule as usize] += 1;
            let mut d = 0;
            for r in q.black_moves() {
                self.black_edges += 1;
                d = d.max(self.depth(r, c.next));
            }
            assert_eq!(d == 0, q.mate());
            longest = longest.max(d + 1);
        }
        assert!(
            longest <= 50,
            "{longest} White moves at {}",
            p.fen(Turn::White)
        );
        self.mark(p, state, longest);
        longest
    }

    /// Every legal White position is either a drawn start or a method entry.
    /// A complete run also checks that different continuation states cannot
    /// cause a third occurrence of the same board with the same side to move.
    pub fn run(&mut self) -> Report {
        let mut starts = 0;
        let mut draws = 0;
        let mut maximum = 0;
        let mut longest = Position::from_index(0);
        let mut sum = 0;
        let mut at_limit = 0;
        for i in 0..NPOS {
            let p = Position::from_index(i);
            if !p.valid(Turn::White) {
                continue;
            }
            if p.drawn() {
                assert!(p.white_moves().all(|q| q.can_capture() || q.stalemate()));
                draws += 1;
                continue;
            }
            starts += 1;
            let d = self.depth(p, State::default());
            sum += u64::from(d);
            at_limit += usize::from(d == 50);
            if d > maximum {
                maximum = d;
                longest = p;
            }
        }
        assert_eq!((starts, draws), (2_503_608, 520));
        self.history();
        Report {
            starts,
            draws,
            at_limit,
            maximum,
            longest,
            sum,
            white_edges: self.white_edges,
            black_edges: self.black_edges,
            finish_states: self.finish.len(),
            by_rule: self.by_rule.clone(),
        }
    }

    /// Setup and the walk towards c5/f5 are memoryless. Acyclicity rules
    /// out repeats there. After the first scripted move, forbid every
    /// Black-to-move repeat. A White board may occur twice in the script
    /// only if the same board would start a script on a fresh start, so
    /// it cannot also occur earlier. Count the entry on every path.
    fn history(&self) {
        for (p, t) in self
            .finish
            .keys()
            .copied()
            .chain(self.entries.iter().map(|&p| (p, State::default())))
        {
            let mut seen = std::collections::HashSet::new();
            let mut stack = vec![(p, t, 0u8)];
            let mut first = None;
            while let Some((q, state, count)) = stack.pop() {
                if !seen.insert((q, state, count)) {
                    continue;
                }
                let visits = count + u8::from(q == p);
                assert!(visits <= 2, "third White occurrence in finish");
                if q == p && visits == 2 {
                    assert!(
                        choices(p, State::default())
                            .iter()
                            .all(|c| c.next != State::default()),
                        "also possible in setup"
                    );
                }
                let choices = choices(q, state);
                assert_eq!(choices.len(), 1);
                let c = choices[0];
                if let Some(black) = first {
                    assert_ne!(c.after, black, "repeated Black board in finish");
                } else {
                    first = Some(c.after);
                }
                assert_ne!(c.next, State::default());
                stack.extend(c.after.black_moves().map(|r| (r, c.next, visits)));
            }
        }
    }

    /// Recover a witness using only edges attaining the computed maximum.
    pub fn line(&mut self, mut p: Position) -> Vec<(Choice, Option<Position>)> {
        let mut state = State::default();
        let mut remaining = self.depth(p, state);
        let mut moves = Vec::new();
        while remaining > 0 {
            remaining -= 1;
            let (choice, reply) = choices(p, state)
                .into_iter()
                .find_map(|c| {
                    if remaining == 0 {
                        return c.after.mate().then_some((c, None));
                    }
                    c.after
                        .black_moves()
                        .find(|&r| self.value(r, c.next) == remaining)
                        .map(|r| (c, Some(r)))
                })
                .expect("missing longest-line witness");
            moves.push((choice, reply));
            if let Some(r) = reply {
                p = r;
                state = choice.next;
            }
        }
        moves
    }
}
