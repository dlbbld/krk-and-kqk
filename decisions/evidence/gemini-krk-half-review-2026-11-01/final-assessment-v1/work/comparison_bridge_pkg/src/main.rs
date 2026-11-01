use krk_and_kqk::board;
use krk_and_kqk::core;
use krk_and_kqk::krk::half::{self, Axis, Play};

fn main() {
    let args: Vec<String> = std::env::args().collect();
    if args.len() < 2 || args[1] == "help" {
        println!("comparison-bridge: query individual positions or verify state transitions");
        println!("usage: comparison-bridge probe <fen> [none|rank|file]");
        println!("       comparison-bridge build-id");
        return;
    }
    if args[1] == "build-id" {
        println!("{}", krk_and_kqk::build_id());
        return;
    }
    if args[1] == "probe" && args.len() >= 3 {
        let fen = &args[2];
        let axis = match args.get(3).map(String::as_str) {
            Some("rank") => Some(Axis::Rank),
            Some("file") => Some(Axis::File),
            _ => None,
        };
        if let Some((king, rook, black)) = core::parse_fen(fen) {
            let play = Play::ordinary(axis);
            let moves = play.moves(king, rook, black);
            for action in moves {
                let (next_king, next_rook) = action.movement;
                let (from, to) = if next_king != king { (king, next_king) } else { (rook, next_rook) };
                println!("{}|{}{}|{}|{:?}",
                    fen,
                    board::square_name(from),
                    board::square_name(to),
                    action.rule.label(),
                    action.next_axis
                );
            }
        } else {
            eprintln!("Invalid FEN: {fen}");
            std::process::exit(1);
        }
    }
}
