//! Query server for krk_daniel --half.
//!
//! It uses the public Play API: Play::new, Play::moves and Play::advance.
//! Memory names are the phase and axis that Play::advance stores. They are
//! not a second move generator.

use std::collections::HashMap;
use std::io::{self, BufRead, Write};

use krk_and_kqk::board::{square_name, Axis};
use krk_and_kqk::core::black_moves;
use krk_and_kqk::krk::half::{Play, Rule};

struct Store {
    plays: Vec<Play>,
    descs: Vec<String>,
    ids: HashMap<Play, u32>,
}

impl Store {
    fn intern(&mut self, play: Play, desc: String) -> u32 {
        if let Some(&id) = self.ids.get(&play) {
            return id;
        }
        let id = self.plays.len() as u32;
        self.ids.insert(play, id);
        self.plays.push(play);
        self.descs.push(desc);
        id
    }
}

fn describe_new(play: Play) -> String {
    if play.in_phase_zero() {
        return "phase=Trap, axis=none".to_string();
    }
    if play == Play::ordinary(None) {
        return "phase=Build, axis=none".to_string();
    }
    if play == Play::ordinary(Some(Axis::Rank)) {
        return "phase=Reduce, axis=rank".to_string();
    }
    if play == Play::ordinary(Some(Axis::File)) {
        return "phase=Reduce, axis=file".to_string();
    }
    if play.axis().is_none() && !play.in_phase_zero() {
        return "phase=Reduce, axis=none".to_string();
    }
    let axis = match play.axis() {
        None => "none",
        Some(Axis::Rank) => "rank",
        Some(Axis::File) => "file",
    };
    format!(
        "phase=unclassified, axis={axis}, zero={}",
        play.in_phase_zero()
    )
}

fn describe_after(rule: Rule, axis: Option<Axis>) -> String {
    let phase = match rule {
        Rule::PushR | Rule::PushF => "PushReply",
        Rule::WaitR | Rule::WaitF => "PushFinish",
        Rule::TrapStep | Rule::TrapStepF => "TrapWait",
        Rule::TrapWait | Rule::TrapWaitF => "TrapMate",
        Rule::B2 | Rule::B3 | Rule::B4 => "Build",
        _ => "Reduce",
    };
    let axis = match axis {
        None => "none",
        Some(Axis::Rank) => "rank",
        Some(Axis::File) => "file",
    };
    format!("phase={phase}, axis={axis}")
}

fn uci(king: u8, rook: u8, next_king: u8, next_rook: u8) -> Option<String> {
    let (from, to) = if next_king != king && next_rook == rook {
        (king, next_king)
    } else if next_rook != rook && next_king == king {
        (rook, next_rook)
    } else {
        return None;
    };
    Some(format!("{}{}", square_name(from), square_name(to)))
}

fn parse_u8(text: &str) -> Option<u8> {
    let value: u16 = text.parse().ok()?;
    if value < 64 {
        Some(value as u8)
    } else {
        None
    }
}

fn main() {
    let stdin = io::stdin();
    let mut out = io::BufWriter::new(io::stdout());
    let mut store = Store {
        plays: Vec::new(),
        descs: Vec::new(),
        ids: HashMap::new(),
    };
    writeln!(out, "READY").unwrap();
    out.flush().unwrap();
    for line in stdin.lock().lines() {
        let line = match line {
            Ok(line) => line,
            Err(error) => {
                writeln!(out, "ERR {error}").unwrap();
                out.flush().unwrap();
                break;
            }
        };
        let parts: Vec<&str> = line.split_whitespace().collect();
        if parts.is_empty() {
            continue;
        }
        match parts[0] {
            "N" if parts.len() == 4 => {
                let Some(king) = parse_u8(parts[1]) else {
                    writeln!(out, "ERR king").unwrap();
                    out.flush().unwrap();
                    continue;
                };
                let Some(rook) = parse_u8(parts[2]) else {
                    writeln!(out, "ERR rook").unwrap();
                    out.flush().unwrap();
                    continue;
                };
                let Some(black) = parse_u8(parts[3]) else {
                    writeln!(out, "ERR black").unwrap();
                    out.flush().unwrap();
                    continue;
                };
                let play = Play::new(king, rook, black);
                let desc = describe_new(play);
                let id = store.intern(play, desc.clone());
                writeln!(out, "{id}\t{}", store.descs[id as usize]).unwrap();
            }
            "M" if parts.len() == 5 => {
                let Ok(id) = parts[1].parse::<usize>() else {
                    writeln!(out, "ERR id").unwrap();
                    out.flush().unwrap();
                    continue;
                };
                let Some(king) = parse_u8(parts[2]) else {
                    writeln!(out, "ERR king").unwrap();
                    out.flush().unwrap();
                    continue;
                };
                let Some(rook) = parse_u8(parts[3]) else {
                    writeln!(out, "ERR rook").unwrap();
                    out.flush().unwrap();
                    continue;
                };
                let Some(black) = parse_u8(parts[4]) else {
                    writeln!(out, "ERR black").unwrap();
                    out.flush().unwrap();
                    continue;
                };
                if id >= store.plays.len() {
                    writeln!(out, "ERR missing-play").unwrap();
                    out.flush().unwrap();
                    continue;
                }
                let play = store.plays[id];
                let mut rows = Vec::new();
                for action in play.moves(king, rook, black) {
                    let (next_king, next_rook) = action.movement;
                    let Some(move_uci) = uci(king, rook, next_king, next_rook) else {
                        writeln!(out, "ERR movement {next_king} {next_rook}").unwrap();
                        out.flush().unwrap();
                        rows.clear();
                        break;
                    };
                    let mut after = play;
                    after.advance(action);
                    let next_desc = describe_after(action.rule, action.next_axis);
                    let next_id = store.intern(after, next_desc);
                    rows.push(format!(
                        "{move_uci}\t{}\t{}\t{next_id}",
                        action.rule.label(),
                        store.descs[next_id as usize]
                    ));
                }
                rows.sort();
                for row in rows {
                    writeln!(out, "{row}").unwrap();
                }
                writeln!(out, "END").unwrap();
            }
            "B" if parts.len() == 4 => {
                let Some(king) = parse_u8(parts[1]) else {
                    writeln!(out, "ERR king").unwrap();
                    out.flush().unwrap();
                    continue;
                };
                let Some(rook) = parse_u8(parts[2]) else {
                    writeln!(out, "ERR rook").unwrap();
                    out.flush().unwrap();
                    continue;
                };
                let Some(black) = parse_u8(parts[3]) else {
                    writeln!(out, "ERR black").unwrap();
                    out.flush().unwrap();
                    continue;
                };
                let mut replies = Vec::new();
                black_moves(king, rook, black, &mut replies);
                let mut names: Vec<String> = replies
                    .into_iter()
                    .map(|(dest, _captured)| format!("{}{}", square_name(black), square_name(dest)))
                    .collect();
                names.sort();
                if names.is_empty() {
                    writeln!(out, "-").unwrap();
                } else {
                    writeln!(out, "{}", names.join(" ")).unwrap();
                }
            }
            "Q" => {
                writeln!(out, "BYE").unwrap();
                out.flush().unwrap();
                break;
            }
            _ => {
                writeln!(out, "ERR command {line}").unwrap();
            }
        }
        out.flush().unwrap();
    }
}
