//! Command-line access to the standalone KBBK development method.

use kbbk::audit::Audit;
use kbbk::controller::{Choice, Rule, State, choices, moved};
use kbbk::position::{Position, Turn};

const HEADER: &str = "fen\tmove\trule\tname";
const HELP: &str = "KBBK development method
  kbbk_daniel choose \"FEN\"         All permitted first moves
  kbbk_daniel play \"FEN\" [uci ...] All next moves after the given moves
  kbbk_daniel line \"FEN\"           One longest permitted game from this start
  kbbk_daniel longest              One longest game across all winning starts
  kbbk_daniel audit                All permitted White choices and legal replies
  kbbk_daniel build-id             Runtime source identity

Supply one quoted six-field FEN with White to move and halfmove clock zero.
The first four commands print tab-separated rows with the FEN before each
move, the move in UCI notation, and the White rule number and name.
For play, give the original FEN followed by one argument per move, starting
with White. Black may make any legal reply. Checkmate gives just the header.";

/// Position stores placement only. In KBBK no move in a winning line resets the clock.
fn fen(p: Position, turn: Turn, ply: usize, fullmove: u64) -> String {
    let fresh = p.fen(turn);
    let prefix = fresh.strip_suffix(" 0 1").unwrap();
    format!("{prefix} {ply} {fullmove}")
}

fn start(input: &str) -> Result<(Position, u64), &'static str> {
    let Some((p, Turn::White)) = Position::parse(input) else {
        return Err("expected a legal White-to-move KBBK FEN with opposite-colour bishops");
    };
    let fullmove = input
        .split_whitespace()
        .next_back()
        .unwrap()
        .parse()
        .unwrap();
    if input != fen(p, Turn::White, 0, fullmove) {
        return Err("expected a canonical six-field FEN with halfmove clock zero");
    }
    if p.drawn() {
        return Err("drawn KBBK start, White cannot force mate");
    }
    Ok((p, fullmove))
}

fn uci(from: u8, to: u8) -> String {
    let square = |s: u8| format!("{}{}", char::from(b'a' + s % 8), s / 8 + 1);
    square(from) + &square(to)
}

fn print_choice(fen: &str, p: Position, choice: Choice) {
    let (from, to) = moved(p, choice.after);
    let movement = uci(from, to);
    let (rule, name) = choice.label();
    println!("{fen}\t{movement}\t{rule}\t{name}");
}

/// Replay from the original start to retain the view and pending manoeuvre.
fn play(input: &str, prefix: &[String]) -> Result<(), &'static str> {
    let (mut p, first) = start(input)?;
    let mut state = State::default();
    let mut turn = Turn::White;
    for token in prefix {
        match turn {
            Turn::White => {
                let choice = choices(p, state)
                    .into_iter()
                    .find(|choice| {
                        let (from, to) = moved(p, choice.after);
                        uci(from, to) == *token
                    })
                    .ok_or("White move is not permitted by the method")?;
                p = choice.after;
                state = choice.next;
                turn = Turn::Black;
            }
            Turn::Black => {
                if p.mate() {
                    return Err("move after checkmate");
                }
                p = p
                    .black_moves()
                    .find(|next| uci(p.bk, next.bk) == *token)
                    .ok_or("illegal Black reply")?;
                turn = Turn::White;
            }
        }
    }
    let ply = prefix.len();
    let current = fen(p, turn, ply, first + (ply / 2) as u64);
    println!("{HEADER}");
    match turn {
        Turn::White => {
            for choice in choices(p, state) {
                print_choice(&current, p, choice);
            }
        }
        Turn::Black => {
            for reply in p.black_moves() {
                let movement = uci(p.bk, reply.bk);
                println!("{current}\t{movement}\t-\t-");
            }
        }
    }
    Ok(())
}

fn print_line(audit: &mut Audit, mut p: Position, first: u64) {
    let line = audit.line(p);
    println!("{HEADER}");
    for (index, (choice, reply)) in line.into_iter().enumerate() {
        let fullmove = first + index as u64;
        let white = fen(p, Turn::White, index * 2, fullmove);
        print_choice(&white, p, choice);
        if let Some(next) = reply {
            let black = fen(choice.after, Turn::Black, index * 2 + 1, fullmove);
            let movement = uci(choice.after.bk, next.bk);
            println!("{black}\t{movement}\t-\t-");
            p = next;
        }
    }
}

fn run() -> Result<(), &'static str> {
    let args: Vec<_> = std::env::args().skip(1).collect();
    match args.as_slice() {
        [] => println!("{HELP}"),
        [cmd] if matches!(cmd.as_str(), "help" | "--help" | "-h") => println!("{HELP}"),
        [cmd] if cmd == "build-id" => println!("{}", kbbk::build_id()),
        [cmd, input, prefix @ ..] if cmd == "play" => play(input, prefix)?,
        [cmd, input] if cmd == "choose" => {
            let (p, _) = start(input)?;
            let moves = choices(p, State::default());
            if moves.is_empty() {
                return Err("no permitted move for a winning start");
            }
            println!("{HEADER}");
            for choice in moves {
                print_choice(input, p, choice);
            }
        }
        [cmd, input] if cmd == "line" => {
            let (p, first) = start(input)?;
            print_line(&mut Audit::default(), p, first);
        }
        [cmd] if cmd == "longest" => {
            let mut audit = Audit::default();
            let start = audit.run().longest;
            print_line(&mut audit, start, 1);
        }
        [cmd] if cmd == "audit" => {
            let report = Audit::default().run();
            println!("source\t{}", kbbk::build_id());
            println!("starts\t{}", report.starts);
            println!("draws\t{}", report.draws);
            println!("maximum\t{}", report.maximum);
            println!("mean\t{:.6}", report.sum as f64 / report.starts as f64);
            println!("at_limit\t{}", report.at_limit);
            println!("sum\t{}", report.sum);
            println!("white_edges\t{}", report.white_edges);
            println!("black_edges\t{}", report.black_edges);
            println!("finish_states\t{}", report.finish_states);
            println!("longest\t{}", report.longest.fen(Turn::White));
            for &rule in Rule::ALL {
                let count = report.by_rule[rule as usize];
                println!("rule\t{}\t{count}\t{}", rule.number(), rule.name());
            }
        }
        _ => return Err("invalid arguments, see kbbk_daniel --help"),
    }
    Ok(())
}

fn main() {
    if let Err(error) = run() {
        eprintln!("kbbk_daniel: {error}");
        std::process::exit(2);
    }
}
