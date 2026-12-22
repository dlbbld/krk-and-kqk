//! Check the fixed-king KBBK setup objective from the repository root.
//! cargo build --release --locked --manifest-path kbbk/Cargo.toml
//! rustc -O --edition 2024 --extern kbbk=kbbk/target/release/libkbbk.rlib tools/checks/kbbk_bishops_only.rs -o kbbk/target/bishops_only
//! Run kbbk/target/bishops_only. A failed objective returns exit status 1.

use kbbk::controller::{Rule, State, choices, moved};
use kbbk::position::{NPOS, Position, Turn, bit, king_attacks};
use std::collections::{BTreeMap, VecDeque};
use std::process::ExitCode;

// Test at the start of a White turn. The far pair fits the whole triangle.
// The near pair fits only its outer six squares. White's king may be inside.
fn pair(p: Position) -> bool {
    let (x, y) = (p.bk % 8, p.bk / 8);
    let (a, b, six) = if x == y || x + y == 7 {
        return false;
    } else if y > x && x + y > 7 {
        (27, 28, matches!(p.bk, 51 | 52 | 58..=61)) // d4 e4, d7 e7 c8-f8
    } else if y > x {
        (28, 36, matches!(p.bk, 16 | 24 | 32 | 40 | 25 | 33)) // e4 e5, a3-a6 b4 b5
    } else if x + y < 7 {
        (35, 36, matches!(p.bk, 2..=5 | 11 | 12)) // d5 e5, c1-f1 d2 e2
    } else {
        (27, 35, matches!(p.bk, 23 | 31 | 39 | 47 | 30 | 38)) // d4 d5, h3-h6 g4 g5
    };
    // A half-turn exchanges the far and near pairs.
    p.bishops() == bit(a) | bit(b) || (six && p.bishops() == bit(63 - a) | bit(63 - b))
}

const NEVER: u32 = u32::MAX;

// Compute the least set forcing the goal. Mark a Black position only when
// every reply succeeds. Captures stay in the pending count forever.
// At White nodes require one successful bishop move, or all permitted moves
// for the universal check. A permitted king move can never be discharged.
// Unmarked positions include cycles Black can maintain indefinitely. The
// queue processes each side in increasing distance, counting White moves.
fn solve(mate: bool, permitted: Option<&[u64]>, all: Option<&[u8]>) -> Vec<u32> {
    let mut distance = vec![NEVER; NPOS];
    let mut replies = vec![0u8; NPOS];
    let mut needed = all.map(<[u8]>::to_vec).unwrap_or_else(|| vec![1; NPOS]);
    let mut queue = VecDeque::new();
    for i in 0..NPOS {
        let p = Position::from_index(i);
        if !p.valid(Turn::Black) {
            continue;
        }
        replies[i] = p.black_targets().count_ones() as u8;
        if pair(p) && !p.check() {
            distance[i] = 0;
            queue.push_back((Turn::White, p, 0));
        } else if mate && p.mate() {
            queue.push_back((Turn::Black, p, 0));
        }
    }
    while let Some((turn, p, d)) = queue.pop_front() {
        if turn == Turn::White {
            let mut from = king_attacks(p.bk) & !p.occupied() & !king_attacks(p.wk);
            while from != 0 {
                let q = Position {
                    bk: from.trailing_zeros() as u8,
                    ..p
                };
                from &= from - 1;
                replies[q.index()] -= 1;
                if replies[q.index()] == 0 {
                    queue.push_back((Turn::Black, q, d));
                }
            }
        } else {
            // Reverse a bishop slide. Its predecessor must be legal for White.
            for q in p.white_moves().filter(|q| q.wk == p.wk && !q.check()) {
                let i = q.index();
                if distance[i] != NEVER {
                    continue;
                }
                let to = if p.dark != q.dark { p.dark } else { p.light };
                if permitted.is_some_and(|mask| mask[i] & bit(to) == 0) {
                    continue;
                }
                needed[i] -= 1;
                if needed[i] == 0 {
                    distance[i] = d + 1;
                    queue.push_back((Turn::White, q, d + 1));
                }
            }
        }
    }
    distance
}

fn notation(p: Position, q: Position) -> String {
    let (a, b) = moved(p, q);
    let square = |s: u8| format!("{}{}", char::from(b'a' + s % 8), s / 8 + 1);
    square(a) + &square(b)
}

// Give one shortest first move for a missed bishop-only solution.
fn witness(p: Position, distance: &[u32], mate: bool) -> String {
    let next = distance[p.index()] - 1;
    let q = p
        .white_moves()
        .find(|q| {
            q.wk == p.wk
                && !q.can_capture()
                && !q.stalemate()
                && (mate || !q.mate())
                && q.black_moves().all(|r| distance[r.index()] <= next)
        })
        .unwrap();
    notation(p, q)
}

fn main() -> ExitCode {
    println!("source\t{}", kbbk::build_id());
    let mut starts = Vec::new();
    let mut zero = 0;
    let mut king = BTreeMap::new();
    let mut bishop_mates = 0;
    let mut permitted = vec![0u64; NPOS];
    let mut counts = vec![0u8; NPOS];
    for i in 0..NPOS {
        let p = Position::from_index(i);
        if !p.valid(Turn::White) || p.drawn() {
            continue;
        }
        if !pair(p) {
            let moves = choices(p, State::default());
            if moves.first().is_some_and(|c| c.rule == Rule::Ba3) {
                assert_eq!(moves.len(), 1);
                zero += 1;
                continue;
            }
            if moves.iter().any(|c| c.after.wk == p.wk && c.after.mate()) {
                bishop_mates += 1;
            }
            counts[i] = moves.len().try_into().unwrap();
            // Before the cage, phase one is memoryless. The landing square
            // identifies a bishop move since the bishops have opposite colours.
            for (j, c) in moves.iter().enumerate() {
                assert_eq!(
                    c.next,
                    State::default(),
                    "unexpected setup state at {}",
                    p.fen(Turn::White)
                );
                assert!(p.white_moves().any(|q| q == c.after));
                if c.after.wk != p.wk {
                    let row = king.entry(c.rule.number()).or_insert((0, 0, p, c.after));
                    if moves[..j]
                        .iter()
                        .all(|m| m.rule != c.rule || m.after.wk == p.wk)
                    {
                        row.0 += 1;
                    }
                    row.1 += 1;
                } else {
                    let to = bit(moved(p, c.after).1);
                    assert_eq!(permitted[i] & to, 0);
                    permitted[i] |= to;
                }
            }
        }
        starts.push(i);
    }
    assert_eq!((zero, starts.len()), (96, 2_503_512));
    println!("excluded_phase_zero\t{zero}\nstarts\t{}", starts.len());
    println!("permitted_bishop_mate_in_one\t{bishop_mates}");
    for (rule, (positions, moves, p, q)) in &king {
        println!(
            "king\t{rule}\tstarts {positions}\tmoves {moves}\t{}\t{}",
            p.fen(Turn::White),
            notation(*p, *q)
        );
    }

    let mut pass = king.is_empty();
    let mut corners = 0;
    let mut paired = 0;
    for &i in &starts {
        let p = Position::from_index(i);
        corners += usize::from(matches!(p.wk, 0 | 7 | 56 | 63));
        paired += usize::from(pair(p));
    }
    println!("already_paired\t{paired}\ncorner_king_starts\t{corners}");
    let mut strict = (0, 0, 0);
    for (goal, mate) in [("pair", false), ("pair_or_bishop_mate", true)] {
        let free = solve(mate, None, None);
        let some = solve(mate, Some(&permitted), None);
        let all = solve(mate, Some(&permitted), Some(&counts));
        let (mut possible, mut any, mut every, mut max) = (0, 0, 0, 0);
        let mut corner_failures = 0;
        let mut examples = BTreeMap::new();
        for &i in &starts {
            assert!(free[i] <= some[i] && some[i] <= all[i]);
            if free[i] != NEVER {
                possible += 1;
                max = max.max(free[i]);
            }
            any += usize::from(some[i] != NEVER);
            every += usize::from(all[i] != NEVER);
            if all[i] != NEVER {
                continue;
            }
            let p = Position::from_index(i);
            corner_failures += usize::from(matches!(p.wk, 0 | 7 | 56 | 63));
            let category = if free[i] == NEVER {
                if matches!(p.wk, 27 | 28 | 35 | 36) {
                    "impossible_centre"
                } else if matches!(p.wk, 9 | 14 | 49 | 54) && p.bishops() & bit(p.wk ^ 9) != 0 {
                    "impossible_trapped_corner_bishop"
                } else if p.white_moves().any(|q| q.wk == p.wk && q.mate()) {
                    "impossible_pair_but_bishop_mate_in_one"
                } else {
                    "impossible_other"
                }
            } else if some[i] == NEVER {
                "missed"
            } else {
                "tie"
            };
            let row = examples.entry(category).or_insert((0, p));
            row.0 += 1;
        }
        println!("{goal}\tunrestricted {possible}\tmaximum {max}\tsome {any}\tall {every}");
        println!("{goal}\tcorner_king_failures {corner_failures}");
        println!(
            "{goal}\timpossible {}\tmissed {}\tunsafe_ties {}\ttotal_failures {}",
            starts.len() - possible,
            possible - any,
            any - every,
            starts.len() - every
        );
        for (label, (count, p)) in examples {
            let moves = choices(p, State::default())
                .into_iter()
                .map(|c| format!("{} {}", c.rule.number(), notation(p, c.after)))
                .collect::<Vec<_>>();
            print!(
                "{goal}\t{label}\t{count}\t{}\t{}",
                p.fen(Turn::White),
                moves.join(", ")
            );
            if label == "missed" {
                print!("\tbishop solution starts {}", witness(p, &free, mate));
            }
            println!();
        }
        if mate {
            println!(
                "additional_starts_with_early_mate\tunrestricted {}\tsome {}\tall {}",
                possible - strict.0,
                any - strict.1,
                every - strict.2
            );
        } else {
            strict = (possible, any, every);
        }
        pass &= every == starts.len();
    }
    if pass {
        println!("PASS");
        ExitCode::SUCCESS
    } else {
        println!("FAIL");
        ExitCode::FAILURE
    }
}
