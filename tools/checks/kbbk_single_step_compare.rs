//! Built in a temporary directory by kbbk_single_step.py. Both versions
//! must use the same board code. Compare successors, including every tie.
#![allow(dead_code)]
#[path = "adopted/kbbk/src/controller.rs"]
mod adopted;
#[path = "adopted/kbbk/src/position.rs"]
mod position;
#[path = "trial/kbbk/src/controller.rs"]
mod trial;

use position::{NPOS, Position, Turn};
use std::collections::HashSet;

#[derive(Default)]
struct Comparison {
    seen: HashSet<(Position, trial::State, adopted::State)>,
    white: usize,
    black: usize,
}

impl Comparison {
    fn compare(&mut self, p: Position, a: trial::State, b: adopted::State) {
        let original = trial::choices(p, a);
        let current = adopted::choices(p, b);
        assert_eq!(original.len(), current.len(), "{p:?}");
        assert!(!original.is_empty());
        for (x, y) in original.iter().zip(current) {
            assert_eq!(x.after, y.after, "{p:?}");
            assert_eq!(x.label(), y.label(), "{p:?}");
            self.white += 1;
            let setup = x.next == trial::State::default();
            assert_eq!(setup, y.next == adopted::State::default());
            for r in x.after.black_moves() {
                self.black += 1;
                // The outer loop visits every setup position as a fresh start.
                // In the finish, pair the two histories after the same moves.
                assert!(r.valid(Turn::White) && !r.drawn());
                if !setup && self.seen.insert((r, x.next, y.next)) {
                    self.compare(r, x.next, y.next);
                }
            }
        }
    }
}

fn main() {
    let mut check = Comparison::default();
    let mut starts = 0;
    for i in 0..NPOS {
        let p = Position::from_index(i);
        if p.valid(Turn::White) && !p.drawn() {
            starts += 1;
            check.compare(p, trial::State::default(), adopted::State::default());
        }
    }
    assert_eq!(
        (starts, check.white, check.black),
        (2_503_608, 3_631_960, 16_057_904)
    );
    println!(
        "All {starts} starts agree on {} choices and {} replies.",
        check.white, check.black
    );
}
