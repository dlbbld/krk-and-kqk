//! Line-protocol oracle around the author's quarter-board controller.
//!
//! Uses only the author's public API: `quarter::Play::new`, `Play::rule_moves`
//! (which mutates the copy it is called on, exactly as the author's
//! measurement does), `core::black_moves`, `core::legal_wtm`.
//! `Play` has private fields, so each distinct `Play` value is interned and
//! referred to by an integer id; its `Debug` text is returned for the record.
//!
//! Requests (one per line, squares a1 = 0 .. h8 = 63):
//!   N k r b      -> "P <id> <debug>"            Play::new(k, r, b)
//!   W id k r b   -> "W <rule> <id'> <moves>"   rule_moves on a copy of play id
//!                   rule = Debug name of Rule, or QUICK for None;
//!                   moves = "nk.nr,nk.nr,..." or "-" when empty
//!   D id         -> "D <debug>"
//!   B k r b      -> "B <sq:c,...>"             black_moves; c = 1 for capture
//!   L k r b      -> "L 0|1"                    legal_wtm
//!   I            -> "I <build_id>"
use krk_and_kqk::core::{black_moves, legal_wtm};
use krk_and_kqk::krk::quarter::Play;
use std::collections::HashMap;
use std::io::{self, BufRead, BufWriter, Write};

struct Table {
    ids: HashMap<Play, usize>,
    plays: Vec<Play>,
}

impl Table {
    fn intern(&mut self, play: Play) -> usize {
        if let Some(&id) = self.ids.get(&play) {
            return id;
        }
        let id = self.plays.len();
        self.ids.insert(play, id);
        self.plays.push(play);
        id
    }
}

fn nums(parts: &[&str]) -> Vec<usize> {
    parts.iter().map(|p| p.parse::<usize>().expect("number")).collect()
}

fn main() {
    let stdin = io::stdin();
    let mut out = BufWriter::new(io::stdout().lock());
    let mut table = Table {
        ids: HashMap::new(),
        plays: Vec::new(),
    };
    let mut line = String::new();
    let mut input = stdin.lock();
    loop {
        line.clear();
        if input.read_line(&mut line).expect("read") == 0 {
            break;
        }
        let parts: Vec<&str> = line.split_whitespace().collect();
        if parts.is_empty() {
            continue;
        }
        match parts[0] {
            "N" => {
                let v = nums(&parts[1..4]);
                let play = Play::new(v[0] as u8, v[1] as u8, v[2] as u8);
                let id = table.intern(play);
                writeln!(out, "P {id} {:?}", play).unwrap();
            }
            "W" => {
                let v = nums(&parts[1..5]);
                let mut play = table.plays[v[0]];
                let (rule, moves) = play.rule_moves(v[1] as u8, v[2] as u8, v[3] as u8);
                let id = table.intern(play);
                let rule = rule.map_or_else(|| "QUICK".to_string(), |r| format!("{r:?}"));
                let moves = if moves.is_empty() {
                    "-".to_string()
                } else {
                    moves
                        .iter()
                        .map(|(k, r)| format!("{k}.{r}"))
                        .collect::<Vec<_>>()
                        .join(",")
                };
                writeln!(out, "W {rule} {id} {moves}").unwrap();
            }
            "D" => {
                let v = nums(&parts[1..2]);
                writeln!(out, "D {:?}", table.plays[v[0]]).unwrap();
            }
            "B" => {
                let v = nums(&parts[1..4]);
                let mut replies = Vec::new();
                black_moves(v[0] as u8, v[1] as u8, v[2] as u8, &mut replies);
                let text = if replies.is_empty() {
                    "-".to_string()
                } else {
                    replies
                        .iter()
                        .map(|(s, c)| format!("{s}:{}", u8::from(*c)))
                        .collect::<Vec<_>>()
                        .join(",")
                };
                writeln!(out, "B {text}").unwrap();
            }
            "L" => {
                let v = nums(&parts[1..4]);
                writeln!(out, "L {}", u8::from(legal_wtm(v[0] as u8, v[1] as u8, v[2] as u8)))
                    .unwrap();
            }
            "I" => writeln!(out, "I {}", krk_and_kqk::build_id()).unwrap(),
            other => panic!("unknown request {other:?}"),
        }
        out.flush().unwrap();
    }
}
