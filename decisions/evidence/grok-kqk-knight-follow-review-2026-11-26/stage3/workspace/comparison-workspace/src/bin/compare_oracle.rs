//! Comparison harness for the author knight-follow controller.
//!
//! This binary does not modify `knight_follow`. It calls the public `Play`
//! API and writes the move table and the author's own all-choice lengths.

use krk_and_kqk::board::{self, square_name};
use krk_and_kqk::kqk::{knight_follow, position};
use knight_follow::{Phase, Play, Rule};
use std::collections::{HashMap, VecDeque};
// HashMap is the reachable-state index. The move table is streamed to disk.
use std::env;
use std::fs::File;
use std::io::{BufWriter, Write};
use std::process::exit;

const PHASES: [Phase; 6] = [
    Phase::CornerMate,
    Phase::BuildCage,
    Phase::EstablishDistance,
    Phase::ContinueDistance,
    Phase::ReachFinalCage,
    Phase::Mate,
];

fn phase_index(phase: Phase) -> u8 {
    PHASES.iter().position(|&item| item == phase).unwrap() as u8
}

fn phase_name(phase: Phase) -> &'static str {
    match phase {
        Phase::CornerMate => "CornerMate",
        Phase::BuildCage => "BuildCage",
        Phase::EstablishDistance => "EstablishDistance",
        Phase::ContinueDistance => "ContinueDistance",
        Phase::ReachFinalCage => "ReachFinalCage",
        Phase::Mate => "Mate",
    }
}

fn rule_id(rule: Rule) -> &'static str {
    match rule {
        Rule::Z1 => "0.1",
        Rule::C1 => "1.1",
        Rule::C2 => "1.2",
        Rule::C3 => "1.3",
        Rule::A1 => "2.1",
        Rule::A2 => "2.2",
        Rule::F1 => "3.1",
        Rule::F2 => "3.2",
        Rule::F3 => "3.3",
        Rule::F4 => "3.4",
        Rule::F5 => "3.5",
        Rule::M1 => "4.1",
        Rule::M2 => "4.2",
    }
}

fn uci(king: u8, queen: u8, next_king: u8, next_queen: u8) -> String {
    let (from, to) = if next_king != king {
        (king, next_king)
    } else {
        (queen, next_queen)
    };
    format!("{}{}", square_name(from), square_name(to))
}

#[derive(Clone, Copy, PartialEq, Eq, Hash)]
struct State {
    king: u8,
    queen: u8,
    black: u8,
    phase: Phase,
}

struct Choice {
    next_king: u8,
    next_queen: u8,
    rule: &'static str,
    uci: String,
    next_phase: Phase,
}

fn choices(state: State) -> Vec<Choice> {
    let play = Play {
        phase: state.phase,
    };
    let mut out = Vec::new();
    for action in play.moves(state.king, state.queen, state.black) {
        let (next_king, next_queen) = action.movement;
        let rule = rule_id(action.rule);
        let text = uci(state.king, state.queen, next_king, next_queen);
        let mut after = play;
        after.advance(action);
        out.push(Choice {
            next_king,
            next_queen,
            rule,
            uci: text,
            next_phase: after.phase,
        });
    }
    out
}

fn dump(dir: &str) -> std::io::Result<()> {
    std::fs::create_dir_all(dir)?;
    let moves_path = format!("{dir}/author-moves.tsv");
    let black_path = format!("{dir}/author-black.tsv");
    let roots_path = format!("{dir}/author-roots.tsv");
    let summary_path = format!("{dir}/author-graph-summary.txt");

    let mut moves_out = BufWriter::new(File::create(&moves_path)?);
    let mut legal_starts = Vec::new();
    for king in 0..64u8 {
        for queen in 0..64u8 {
            if queen == king {
                continue;
            }
            for black in 0..64u8 {
                if black == king || black == queen {
                    continue;
                }
                if !position::legal_wtm(king, queen, black) {
                    continue;
                }
                legal_starts.push((king, queen, black));
                for phase in PHASES {
                    let state = State {
                        king,
                        queen,
                        black,
                        phase,
                    };
                    let found = choices(state);
                    write!(
                        moves_out,
                        "{king}\t{queen}\t{black}\t{}\t{}",
                        phase_index(phase),
                        phase_name(phase)
                    )?;
                    if found.is_empty() {
                        writeln!(moves_out, "\t-")?;
                    } else {
                        write!(moves_out, "\t")?;
                        for (index, choice) in found.iter().enumerate() {
                            if index > 0 {
                                write!(moves_out, ",")?;
                            }
                            write!(
                                moves_out,
                                "{}:{}:{}",
                                choice.uci,
                                choice.rule,
                                phase_index(choice.next_phase)
                            )?;
                        }
                        writeln!(moves_out)?;
                    }
                }
            }
        }
    }
    moves_out.flush()?;
    eprintln!(
        "author moves {} legal starts x 6 phases",
        legal_starts.len()
    );

    let mut black_out = BufWriter::new(File::create(&black_path)?);
    let mut black_rows = 0usize;
    let mut replies = Vec::new();
    for king in 0..64u8 {
        for queen in 0..64u8 {
            if queen == king {
                continue;
            }
            for black in 0..64u8 {
                if black == king || black == queen || board::adjacent(king, black) {
                    continue;
                }
                position::black_moves(king, queen, black, &mut replies);
                write!(black_out, "{king}\t{queen}\t{black}\t")?;
                for (index, &(dest, capture)) in replies.iter().enumerate() {
                    if index > 0 {
                        write!(black_out, ",")?;
                    }
                    write!(black_out, "{dest}:{}", u8::from(capture))?;
                }
                let checking = u8::from(position::queen_hits(queen, black, king));
                writeln!(black_out, "\t{checking}")?;
                black_rows += 1;
            }
        }
    }
    black_out.flush()?;
    eprintln!("author black rows {black_rows}");

    // Reachable graph and all-choice lengths, matching kqk_daniel's measurement:
    // a node is won only after every successor is won; cycles stay unresolved.
    #[derive(Clone)]
    struct Node {
        state: State,
        failed: bool,
        kids: Vec<usize>,
    }
    let mut nodes: Vec<Node> = Vec::new();
    let mut indices: HashMap<State, usize> = HashMap::new();
    let mut roots: Vec<usize> = Vec::new();

    fn intern(
        nodes: &mut Vec<Node>,
        indices: &mut HashMap<State, usize>,
        state: State,
    ) -> usize {
        if let Some(&index) = indices.get(&state) {
            return index;
        }
        let index = nodes.len();
        indices.insert(state, index);
        nodes.push(Node {
            state,
            failed: false,
            kids: Vec::new(),
        });
        index
    }

    for &(king, queen, black) in &legal_starts {
        let phase = Play::new(king, queen, black).phase;
        let root = intern(
            &mut nodes,
            &mut indices,
            State {
                king,
                queen,
                black,
                phase,
            },
        );
        roots.push(root);
    }
    let mut cursor = 0;
    while cursor < nodes.len() {
        let state = nodes[cursor].state;
        let allowed = choices(state);
        let legal = {
            let mut list = Vec::new();
            position::white_moves(state.king, state.queen, state.black, &mut list);
            list
        };
        let mut failed = allowed.is_empty();
        let mut kids = Vec::new();
        for choice in &allowed {
            let movement = (choice.next_king, choice.next_queen);
            if !legal.contains(&movement) {
                failed = true;
                continue;
            }
            position::black_moves(choice.next_king, choice.next_queen, state.black, &mut replies);
            if replies.is_empty() {
                if !position::queen_hits(choice.next_queen, state.black, choice.next_king) {
                    failed = true;
                }
                continue;
            }
            for &(black, capture) in &replies {
                if capture {
                    failed = true;
                    continue;
                }
                let child = intern(
                    &mut nodes,
                    &mut indices,
                    State {
                        king: choice.next_king,
                        queen: choice.next_queen,
                        black,
                        phase: choice.next_phase,
                    },
                );
                kids.push(child);
            }
        }
        nodes[cursor].failed = failed;
        nodes[cursor].kids = kids;
        cursor += 1;
    }

    let count = nodes.len();
    let mut values: Vec<Option<usize>> = vec![None; count];
    let mut parents: Vec<Vec<usize>> = vec![Vec::new(); count];
    let mut remaining = vec![0usize; count];
    let mut longest_child = vec![0usize; count];
    let mut ready = VecDeque::new();
    for (parent, node) in nodes.iter().enumerate() {
        for &child in &node.kids {
            parents[child].push(parent);
            remaining[parent] += 1;
        }
        if !node.failed && remaining[parent] == 0 {
            values[parent] = Some(1);
            ready.push_back(parent);
        }
    }
    while let Some(child) = ready.pop_front() {
        let value = values[child].unwrap();
        for &parent in &parents[child] {
            remaining[parent] -= 1;
            longest_child[parent] = longest_child[parent].max(value);
            if remaining[parent] == 0 && !nodes[parent].failed {
                values[parent] = Some(longest_child[parent] + 1);
                ready.push_back(parent);
            }
        }
    }

    let mut converted = 0usize;
    let mut sum = 0usize;
    let mut longest = 0usize;
    let mut worst: Option<usize> = None;
    let mut roots_out = BufWriter::new(File::create(&roots_path)?);
    for &root in &roots {
        let state = nodes[root].state;
        let value = values[root];
        if let Some(value) = value {
            converted += 1;
            sum += value;
            if value > longest {
                longest = value;
                worst = Some(root);
            }
        }
        writeln!(
            roots_out,
            "{}\t{}\t{}\t{}\t{}\t{}",
            state.king,
            state.queen,
            state.black,
            phase_index(state.phase),
            phase_name(state.phase),
            value.map_or_else(|| "-".into(), |value| value.to_string())
        )?;
    }
    roots_out.flush()?;
    let worst_fen = worst.map(|index| {
        let state = nodes[index].state;
        position::fen(state.king, state.queen, state.black, true)
    });
    let summary = format!(
        "legal_starts\t{}\nconverted\t{converted}\nstates\t{count}\nsum_L\t{sum}\nmax_L\t{longest}\nfailing_starts\t{}\nlongest_start\t{}\n",
        roots.len(),
        roots.len() - converted,
        worst_fen.unwrap_or_else(|| "-".into())
    );
    std::fs::write(&summary_path, &summary)?;
    eprint!("{summary}");
    eprintln!("wrote {moves_path}");
    eprintln!("wrote {black_path}");
    eprintln!("wrote {roots_path}");
    Ok(())
}

fn main() {
    let mut args = env::args().skip(1);
    let command = args.next().unwrap_or_else(|| "help".into());
    let result = match command.as_str() {
        "dump" => {
            let dir = args.next().unwrap_or_else(|| "author-dump".into());
            dump(&dir)
        }
        _ => {
            eprintln!("usage: compare_oracle dump DIRECTORY");
            exit(2);
        }
    };
    if let Err(error) = result {
        eprintln!("compare_oracle: {error}");
        exit(1);
    }
}
