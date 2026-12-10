use super::*;

// Exercise the FEN reader, method dispatcher and move returned to the GUI.
// Run with cargo test --release --bins -- --ignored all_endgame_positions
#[test]
#[ignore = "exhaustive endgame coverage"]
fn all_endgame_positions() {
    let method = match env!("CARGO_BIN_NAME") {
        "krk_half_uci" => Method::Half,
        "krk_quarter_uci" => Method::Quarter,
        "kqk_knight_follow_uci" => Method::KnightFollow,
        _ => unreachable!(),
    };
    let mut solver = Solver {
        method,
        cache: HashMap::new(),
    };
    let piece = if method.queen() { b'Q' } else { b'R' };
    let mut verified = 0;
    for index in 0..64 * 64 * 64 {
        let (king, heavy, lone) = board::position_squares(index);
        if !core::legal_btm(king, heavy, lone) {
            continue;
        }
        let fen = board::fen_three(king, heavy, piece, lone, true);
        let placement = fen.split_whitespace().next().unwrap();
        let reversed: String = placement
            .chars()
            .map(|c| {
                if c.is_ascii_lowercase() {
                    c.to_ascii_uppercase()
                } else {
                    c.to_ascii_lowercase()
                }
            })
            .collect();
        for defender_turn in [false, true] {
            let legal_attacker = if method.queen() {
                kqk::position::legal_wtm
            } else {
                core::legal_wtm
            };
            if !defender_turn && !legal_attacker(king, heavy, lone) {
                continue;
            }
            for black_attacks in [false, true] {
                let placement = if black_attacks { &reversed } else { placement };
                let turn = if black_attacks ^ defender_turn {
                    "b"
                } else {
                    "w"
                };
                let mut rights = vec!["-"];
                if !method.queen() {
                    match (black_attacks, king, heavy) {
                        (false, 4, 0) => rights.push("Q"),
                        (false, 4, 7) => rights.push("K"),
                        (true, 60, 56) => rights.push("q"),
                        (true, 60, 63) => rights.push("k"),
                        _ => (),
                    }
                }
                for right in rights {
                    let fields = ["fen", placement, turn, right, "-", "0", "1"];
                    let position = ChessBoard::from_fen(&fields[1..].join(" "), false).unwrap();
                    let game = Game::read(method, &fields).unwrap();
                    match game.best(&mut solver, &[]) {
                        Some((mv, _)) => {
                            let mv = parse_uci_move(&position, &notation(mv)).unwrap();
                            assert!(position.is_legal(mv), "{position}: {mv}");
                        }
                        None => assert!(!position.generate_moves(|_| true), "{position}"),
                    }
                    verified += 1;
                }
            }
        }
    }
    println!("{}: {verified} positions", method.name());
}
