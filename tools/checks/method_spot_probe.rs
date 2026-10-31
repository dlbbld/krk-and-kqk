//! Bounded inspection adapter. No Measurement, graph construction or new rules.
//! Input: method<TAB>king,piece,black<TAB>action-index/black-square,...
//! Every path is replayed from its root through the production Play interface.
extern crate krk_and_kqk;
use krk_and_kqk::{kqk, krk};
use std::io::{self, BufRead, Write};

#[derive(Clone, Copy, Debug)]
enum State {
    RHalf(krk::half::Play),
    RQuarter(krk::quarter::Play),
    QHalf(kqk::half::Play),
    QQuarter(kqk::quarter::Play),
    Follow(kqk::knight_follow::Play),
    Push(kqk::knight_push::Play),
}
type Choice = ((u8, u8), String, State);

impl State {
    fn new(method: &str, k: u8, p: u8, b: u8) -> Self {
        match method {
            "krk-half" => Self::RHalf(krk::half::Play::new(k, p, b)),
            "krk-half-optimized" => Self::RHalf(krk::half::Play::optimized(k, p, b)),
            "krk-quarter" => Self::RQuarter(krk::quarter::Play::new(k, p, b)),
            "kqk-half" => Self::QHalf(kqk::half::Play::new(k, p, b)),
            "kqk-quarter" => Self::QQuarter(kqk::quarter::Play::new(k, p, b)),
            "kqk-knight-follow" => Self::Follow(kqk::knight_follow::Play::new(k, p, b)),
            "kqk-knight-push" => Self::Push(kqk::knight_push::Play::new(k, p, b)),
            _ => panic!("unknown method"),
        }
    }
    fn choices(self, k: u8, p: u8, b: u8) -> Vec<Choice> {
        macro_rules! actions {
            ($play:ident, $variant:ident) => {
                $play
                    .moves(k, p, b)
                    .into_iter()
                    .map(|a| {
                        let mut next = $play;
                        next.advance(a);
                        (
                            a.movement,
                            a.rule.label().split_whitespace().next().unwrap().into(),
                            Self::$variant(next),
                        )
                    })
                    .collect()
            };
        }
        match self {
            Self::RHalf(play) => actions!(play, RHalf),
            Self::QHalf(play) => actions!(play, QHalf),
            Self::QQuarter(play) => actions!(play, QQuarter),
            Self::Follow(play) => actions!(play, Follow),
            Self::Push(play) => actions!(play, Push),
            Self::RQuarter(mut play) => {
                let (rule, moves) = play.rule_moves(k, p, b);
                let label = rule
                    .map(|r| r.label().split_whitespace().next().unwrap())
                    .unwrap_or("Quick");
                moves
                    .into_iter()
                    .map(|m| (m, label.into(), Self::RQuarter(play)))
                    .collect()
            }
        }
    }
}

fn main() {
    println!("source\t{}", krk_and_kqk::build_id());
    io::stdout().flush().unwrap();
    for line in io::stdin().lock().lines() {
        let line = line.unwrap();
        let fields: Vec<_> = line.split('\t').collect();
        assert_eq!(fields.len(), 3);
        let root: Vec<u8> = fields[1].split(',').map(|s| s.parse().unwrap()).collect();
        let (mut k, mut p, mut b) = (root[0], root[1], root[2]);
        let mut state = State::new(fields[0], k, p, b);
        for turn in fields[2].split(',').filter(|s| !s.is_empty()) {
            let (index, black) = turn.split_once('/').unwrap();
            let choices = state.choices(k, p, b);
            let (movement, _, next) = &choices[index.parse::<usize>().unwrap()];
            (k, p) = *movement;
            state = *next;
            let reply: u8 = black.parse().unwrap();
            let mut replies = Vec::new();
            if fields[0].starts_with("kqk") {
                kqk::position::black_moves(k, p, b, &mut replies);
            } else {
                krk_and_kqk::core::black_moves(k, p, b, &mut replies);
            }
            assert!(
                replies.contains(&(reply, false)),
                "illegal or capturing reply"
            );
            b = reply;
        }
        let choices = state.choices(k, p, b);
        println!(
            "{}\t{}",
            choices.len(),
            choices
                .iter()
                .map(|((nk, np), rule, next)| format!("{rule}:{nk}:{np}:{next:?}"))
                .collect::<Vec<_>>()
                .join(";")
        );
        io::stdout().flush().unwrap();
    }
}
