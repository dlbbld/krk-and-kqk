//! Dump the frozen author knight-follow policy. Does not modify that source.
//! One record per legal White-to-move placement and stored phase, plus Black replies.

use krk_and_kqk::kqk::knight_follow::{Phase, Play};
use krk_and_kqk::kqk::position::{black_moves, legal_btm, legal_wtm};
use std::env;
use std::fs::File;
use std::io::{BufWriter, Write};

fn phase_name(phase: Phase) -> &'static str {
    match phase {
        Phase::BuildCage => "BuildCage",
        Phase::ShrinkCage => "ShrinkCage",
        Phase::ReachFinalCage => "ReachFinalCage",
        Phase::Mate => "Mate",
    }
}

fn rule_id(rule: krk_and_kqk::kqk::knight_follow::Rule) -> &'static str {
    rule.label().split_whitespace().next().unwrap()
}

fn pack(king: u8, queen: u8, black: u8) -> u32 {
    king as u32 | ((queen as u32) << 6) | ((black as u32) << 12)
}

fn main() {
    let path = env::args().nth(1).expect("output path");
    let file = File::create(&path).unwrap_or_else(|error| panic!("{path}: {error}"));
    let mut out = BufWriter::new(file);
    writeln!(out, "BUILD {}", krk_and_kqk::build_id()).unwrap();

    let phases = [
        Phase::BuildCage,
        Phase::ShrinkCage,
        Phase::ReachFinalCage,
        Phase::Mate,
    ];
    let mut wtm = 0u32;
    let mut btm = 0u32;
    for king in 0..64u8 {
        for queen in 0..64u8 {
            for black in 0..64u8 {
                if legal_wtm(king, queen, black) {
                    wtm += 1;
                    let id = pack(king, queen, black);
                    let start = Play::new(king, queen, black);
                    writeln!(out, "I {id} {}", phase_name(start.phase)).unwrap();
                    for phase in phases {
                        let base = Play { phase };
                        let actions = base.moves(king, queen, black);
                        writeln!(out, "W {id} {} {}", phase_name(phase), actions.len()).unwrap();
                        for action in actions {
                            let mut after = base;
                            after.advance(action);
                            let (next_king, next_queen) = action.movement;
                            let (from, to) = if next_king != king {
                                (king, next_king)
                            } else {
                                (queen, next_queen)
                            };
                            writeln!(
                                out,
                                "M {from} {to} {} {}",
                                rule_id(action.rule),
                                phase_name(after.phase)
                            )
                            .unwrap();
                        }
                    }
                }
                if legal_btm(king, queen, black) {
                    btm += 1;
                    let id = pack(king, queen, black);
                    let mut replies = Vec::new();
                    black_moves(king, queen, black, &mut replies);
                    writeln!(out, "B {id} {}", replies.len()).unwrap();
                    for (square, capture) in replies {
                        writeln!(out, "R {square} {}", u8::from(capture)).unwrap();
                    }
                }
            }
        }
    }
    writeln!(out, "END {wtm} {btm}").unwrap();
    out.flush().unwrap();
    eprintln!("author policy dump WTM {wtm} BTM {btm}");
}
