//! Focused replay of illustrated PGNs against the current production controllers.
//! Compile with rustc --edition=2024 and link the current krk_and_kqk library.
//! This tool adds no playing rule.
#![allow(dead_code, unused_imports)]

extern crate krk_and_kqk;
use krk_and_kqk::{board, core, kqk, krk};

use std::io::{self, BufRead};

fn sq(text: &str) -> u8 {
    let b = text.as_bytes();
    assert!(b.len() == 2 && (b'a'..=b'h').contains(&b[0]) && (b'1'..=b'8').contains(&b[1]));
    b[0] - b'a' + 8 * (b[1] - b'1')
}

fn main() {
    println!("source\t{}", krk_and_kqk::build_id());
    let mut games = 0;
    let mut white_moves = 0;
    for line in io::stdin().lock().lines() {
        let line = line.unwrap();
        let fields: Vec<_> = line.split('\t').collect();
        assert_eq!(fields.len(), 4);
        let method = fields[0];
        let queen = method != "half" && method != "quarter";
        let (mut king, mut piece, mut black) =
            board::parse_three(fields[1], if queen { 'Q' } else { 'R' }).unwrap();
        let moves: Vec<_> = fields[2].split(',').collect();
        let rules: Vec<_> = fields[3].split(',').collect();
        assert_eq!(moves.len().div_ceil(2), rules.len());
        let mut half = krk::half::Play::new(king, piece, black);
        let mut quarter = krk::quarter::Play::new(king, piece, black);
        let mut push = kqk::knight_push::Play::new(king, piece, black);
        let mut follow = kqk::knight_follow::Play::new(king, piece, black);
        let mut queen_quarter = kqk::quarter::Play::new(king, piece, black);
        let mut queen_half = kqk::half::Play::new(king, piece, black);
        for (i, text) in moves.iter().enumerate() {
            let from = sq(&text[..2]);
            let to = sq(&text[2..]);
            if i % 2 == 0 {
                let movement = if from == king {
                    (to, piece)
                } else {
                    assert_eq!(from, piece);
                    (king, to)
                };
                let expected = rules[i / 2];
                match method {
                    "half" => {
                        let found = half
                            .moves(king, piece, black)
                            .into_iter()
                            .find(|a| {
                                a.movement == movement
                                    && a.rule.label().split_whitespace().next() == Some(expected)
                            })
                            .unwrap_or_else(|| {
                                panic!("half: move {text} under {expected} is not permitted")
                            });
                        half.advance(found);
                    }
                    "quarter" => {
                        let (rule, allowed) = quarter.rule_moves(king, piece, black);
                        let actual = rule
                            .map(|r| r.label().split_whitespace().next().unwrap())
                            .unwrap_or("Quick");
                        assert_eq!(actual, expected, "quarter: {text}");
                        assert!(
                            allowed.contains(&movement),
                            "quarter: {text} is not permitted"
                        );
                    }
                    "knight-push" => {
                        let found = push
                            .moves(king, piece, black)
                            .into_iter()
                            .find(|a| {
                                a.movement == movement
                                    && a.rule.label().split_whitespace().next() == Some(expected)
                            })
                            .unwrap_or_else(|| {
                                panic!("Knight Push: move {text} under {expected} is not permitted")
                            });
                        push.advance(found);
                    }
                    "knight-follow" => {
                        let found = follow
                            .moves(king, piece, black)
                            .into_iter()
                            .find(|a| {
                                a.movement == movement
                                    && a.rule.label().split_whitespace().next() == Some(expected)
                            })
                            .unwrap_or_else(|| {
                                panic!(
                                    "Knight Follow: move {text} under {expected} is not permitted"
                                )
                            });
                        follow.advance(found);
                    }
                    "queen-quarter" => {
                        let found = queen_quarter
                            .moves(king, piece, black)
                            .into_iter()
                            .find(|a| {
                                a.movement == movement
                                    && a.rule.label().split_whitespace().next() == Some(expected)
                            })
                            .unwrap_or_else(|| {
                                panic!(
                                    "KQK quarter-board: move {text} under {expected} is not permitted"
                                )
                            });
                        queen_quarter.advance(found);
                    }
                    "queen-half" => {
                        let found = queen_half
                            .moves(king, piece, black)
                            .into_iter()
                            .find(|a| {
                                a.movement == movement
                                    && a.rule.label().split_whitespace().next() == Some(expected)
                            })
                            .unwrap_or_else(|| {
                                panic!(
                                    "KQK half-board: move {text} under {expected} is not permitted"
                                )
                            });
                        queen_half.advance(found);
                    }
                    _ => panic!("unknown guide method"),
                }
                (king, piece) = movement;
                white_moves += 1;
            } else {
                assert_eq!(from, black);
                let mut replies = Vec::new();
                if method == "knight-follow" || method == "queen-quarter" || method == "queen-half" {
                    kqk::position::black_moves(king, piece, black, &mut replies);
                } else if queen {
                    kqk::knight_push::position::black_moves(king, piece, black, &mut replies);
                } else {
                    core::black_moves(king, piece, black, &mut replies);
                }
                assert!(replies.contains(&(to, false)), "illegal Black reply {text}");
                black = to;
            }
        }
        games += 1;
    }
    println!(
        "{games} illustrated games; {white_moves} White choices and their rule labels match the current controllers"
    );
}
