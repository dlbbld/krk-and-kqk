use kbbk::audit::Audit;
use kbbk::controller::{Rule, State, choices, moved};
use kbbk::position::{Position, Turn};
use std::collections::HashSet;

fn start(board: &str) -> Position {
    Position::parse(&format!("{board} w - - 0 1")).unwrap().0
}

fn name(s: u8) -> String {
    format!("{}{}", char::from(b'a' + s % 8), s / 8 + 1)
}

fn square(s: &str) -> u8 {
    let [file, rank] = *s.as_bytes() else {
        panic!("invalid square {s}")
    };
    (rank - b'1') * 8 + (file - b'a')
}

fn check(board: &str, rule: Rule, expected: &str) {
    let p = start(board);
    let moves = choices(p, State::default());
    assert!(moves.iter().all(|c| c.rule == rule), "{board} {moves:?}");
    let mut pairs = moves
        .iter()
        .map(|c| {
            let (from, to) = moved(p, c.after);
            name(from) + &name(to)
        })
        .collect::<Vec<_>>();
    pairs.sort_unstable();
    assert_eq!(pairs.join(" "), expected, "{board}");
}

#[test]
fn setup_priorities_and_ties() {
    // A mate outranks clearing h1. Otherwise step off a long diagonal first.
    check("8/8/8/8/8/1B5k/5B2/7K", Rule::Mate, "b3e6");
    check("7k/8/8/3K4/8/B7/8/1B6", Rule::Clear, "d5c4 d5c5 d5d6 d5e6");
    // Both bishops can occupy their targets. d5 is farther from g3 than d4.
    check("8/6B1/8/8/2K5/6k1/8/7B", Rule::Place, "h1d5");
    // Bg2+ gives check. Bb2 reaches its diagonal farther from Black.
    check("8/8/8/8/4k3/8/8/2B1KB2", Rule::Enter, "f1g2");
    // Moving the bishop next to Black can include either corner.
    check("8/5K2/8/4B3/4k3/8/8/3B4", Rule::Save, "e5a1 e5h8");
    check("8/8/8/7B/3B2K1/8/2k5/8", Rule::Prepare, "h5e8 h5f7");
    // Bd5 would stalemate. Both king moves tie.
    check("8/8/8/4B3/8/8/8/1k1K3B", Rule::Wait, "d1d2 d1e2");
    check("8/8/8/3B2K1/8/3k4/8/4B3", Rule::Walk, "g5f4 g5f5");
    check("2k5/B7/8/2K5/4B3/8/8/8", Rule::Switch, "c5c4");
    check(
        "6B1/8/1B6/8/4k3/8/4K3/8",
        Rule::Reroute,
        "b6c5 b6e3 g8c4 g8e6",
    );
}

#[test]
fn king_walk_excludes_stalemate_and_opening_a_diagonal() {
    // Kf5 would let Black out to h7. From e5 there are two equally close steps.
    check("6k1/8/8/8/3BBK2/8/8/8", Rule::Approach, "f4g5");
    check("6k1/8/8/4K3/3BB3/8/8/8", Rule::Approach, "e5d5 e5f4");
    // Ke7 would stalemate. A fresh start on f6 still calls for the walk.
    check("4K1k1/8/8/8/3BB3/8/8/8", Rule::Approach, "e8d7");
    check("3k4/8/5K2/8/3BB3/8/8/8", Rule::Approach, "f6f5");
}

// After 3...Ke6 the pair is horizontal. The nine-move prefix includes
// the waiting step to g5. Keep the controller state across each reply.
const JERRY: &str = "8/8/8/8/4k3/8/8/2B1KB2";
const APPROACH: &str = "f1g2 e4e5 c1b2 e5f5 b2d4 f5e6 g2e4 e6e7
    e1f2 e7e6 f2f3 e6d6 f3f4 d6e6 f4g5 e6e7 g5f5";

fn replay(sequence: &str) -> (Position, State) {
    let mut p = start(JERRY);
    let mut state = State::default();
    for (ply, uci) in sequence.split_whitespace().enumerate() {
        let expected = (square(&uci[..2]), square(&uci[2..]));
        if ply % 2 == 0 {
            let [c] = choices(p, state)[..] else {
                panic!("expected only {uci} at {}", p.fen(Turn::White))
            };
            assert_eq!(moved(p, c.after), expected, "{}", p.fen(Turn::White));
            assert!(p.white_moves().any(|q| q == c.after));
            assert!(!c.after.can_capture() && !c.after.stalemate());
            p = c.after;
            state = c.next;
        } else {
            p = p.black_moves().find(|q| (p.bk, q.bk) == expected).unwrap();
        }
    }
    (p, state)
}

#[test]
fn black_decides_the_central_pair_and_the_first_shift() {
    let (p, _) = replay("f1g2 e4e5 c1b2 e5f5 b2d4 f5f4 g2d5");
    assert_eq!((p.dark, p.light), (square("d4"), square("d5")));
    // The extra 9...Kf7 defence needs a central cross starting with check.
    let (p, state) = replay(&format!("{APPROACH} e7f7"));
    let [first] = choices(p, state)[..] else {
        panic!("expected Bd5+ only")
    };
    assert_eq!(first.rule, Rule::Cross);
    assert_eq!(moved(p, first.after), (square("e4"), square("d5")));
    assert!(first.after.check());
    for reply in first.after.black_moves() {
        let [second] = choices(reply, first.next)[..] else {
            panic!("expected Be5 only")
        };
        assert_eq!(moved(reply, second.after), (square("d4"), square("e5")));
    }
}

#[test]
fn all_three_mates_from_jerrys_example() {
    let lift = "e7d6 f5f6 d6d7 d4c5 d7d8 e4d5 d8d7 f6e5 d7e8 e5e6 e8d8 c5b6";
    let right = "d8e8 d5c6 e8f8 e6f6 f8g8 f6g6";
    for (moves, finish) in [
        (21, format!("{right} g8f8 b6c5 f8g8 c6d5 g8h8 c5d4")),
        (21, format!("{right} g8h8 b6c5 h8g8 c6d5 g8h8 c5d4")),
        (
            24,
            "d8c8 d5c6 c8b8 e6d6 b8c8 d6c5 c8b8 c5b5 b8c8 b5a6 c8b8
            c6d7 b8a8 b6c5 a8b8 c5d6 b8a8 d7c6"
                .to_string(),
        ),
    ] {
        let game = format!("{APPROACH} {lift} {finish}");
        assert_eq!(game.split_whitespace().count(), 2 * moves - 1);
        assert!(replay(&game).0.mate());
    }
}

// A fixed sequence of White moves must work against every legal reply.
// Return the positions after Black's last reply, retaining the active script.
fn follow(p: Position, state: State, script: &str) -> HashSet<(Position, State)> {
    let mut current = HashSet::from([(p, state)]);
    let mut tokens = script.split_whitespace().peekable();
    while let Some(token) = tokens.next() {
        let mut next = HashSet::new();
        for (p, state) in current {
            let [c] = choices(p, state)[..] else {
                panic!("expected only {token} at {p:?}")
            };
            let piece = if p.wk == c.after.wk { 'B' } else { 'K' };
            let target = name(moved(p, c.after).1);
            assert_eq!(format!("{piece}{target}"), token, "{}", p.fen(Turn::White));
            assert!(!c.after.stalemate() && !c.after.can_capture());
            if tokens.peek().is_some() {
                assert!(!c.after.mate(), "early mate on {token}");
            }
            next.extend(c.after.black_moves().map(|q| (q, c.next)));
        }
        current = next;
    }
    current
}

fn cage(wk: u8, bk: u8) -> Position {
    Position {
        wk,
        dark: square("d4"),
        light: square("e4"),
        bk,
    }
}

#[test]
fn all_first_shifts_six_square_exits_and_finishes() {
    let mut six = HashSet::new();
    for (wk, black, script) in [
        ("f5", "d6", "Kf6 Bc5 Bd5"),
        ("f5", "c7 d7 b8 c8 d8", "Bc5 Bd5"),
        ("f5", "e7 e8", "Be5 Bd5"),
        ("f5", "f7 f8", "Bd5 Be5"),
        ("f5", "g8", "Kg5 Bd5 Be5"),
        ("g5", "f7 f8", "Bd5 Be5"),
        ("g5", "g8", "Be5 Bd5"),
    ] {
        for bk in black.split_whitespace() {
            let p = cage(square(wk), square(bk));
            assert!(p.valid(Turn::White));
            six.extend(follow(p, State::default(), script));
        }
    }
    let mut entries = HashSet::new();
    for (p, state) in six {
        let central = p.dark == square("e5");
        assert_eq!(p.light, square("d5"));
        assert!(central || p.dark == square("c5"));
        let black = name(p.bk);
        let king = match (central, black.as_str()) {
            (false, "d7") => "Ke5 Ke6",
            (false, "c7" | "b8" | "c8" | "d8" | "e8") => "Ke6",
            (true, "e7") if p.wk == square("f5") => "Kg5 Kf6",
            (true, "e7") => "Kf5 Kf6",
            (true, "d7" | "c8" | "d8" | "e8" | "f8") => "Kf6",
            _ => panic!("outside the six squares at {p:?}"),
        };
        for (q, next) in follow(p, state, king) {
            let lift = match (central, name(q.bk).as_str()) {
                (false, "c7") => "Ke7 Bb6 Bc6",
                (false, "e8") => "Bc6 Bb6",
                (false, _) => "Bb6 Bc6",
                (true, "d7") => "Kf7 Bc6 Bd6",
                (true, "f8") => "Bd6 Bc6",
                (true, _) => "Bc6 Bd6",
            };
            entries.extend(follow(q, next, lift));
        }
    }
    assert_eq!(entries.len(), 10);
    for (p, state) in entries {
        let script = match (name(p.wk).as_str(), name(p.bk).as_str()) {
            ("e6", "f8") => "Kf6 Kg6 Bc5 Bd5 Bd4",
            ("f6", "g8") => "Kg6 Bc5 Bd5 Bd4",
            ("e6" | "e7", "b8") => "Kd6 Kc5 Kb5 Ka6 Bd7 Bc5 Bd6 Bc6",
            ("e6" | "e7", "c8") => "Kd6 Kc5 Kb5 Ka5 Ka6 Bd7 Bc5 Bd6 Bc6",
            ("f6" | "f7", "c8") => "Ke6 Kd5 Kc5 Kb6 Be7 Bd7 Ka6 Bd6 Bc6",
            ("f6" | "f7", "d8") => "Ke6 Kd5 Kc5 Kb5 Kb6 Be7 Bd7 Ka6 Bd6 Bc6",
            _ => panic!("unexpected finish at {p:?}"),
        };
        assert!(follow(p, state, script).is_empty(), "missing mate at {p:?}");
    }
}

#[test]
fn every_legal_twelve_square_entry_in_all_orientations() {
    let mut audit = Audit::default();
    let mut count = 0;
    // All king squares include the horizontal reflections. Varying the
    // transpose and rank order puts Black in each of the four triangles.
    for transpose in [false, true] {
        for origin in [0, 56] {
            let map = |s: u8| {
                if transpose {
                    (s ^ origin) % 8 * 8 + (s ^ origin) / 8
                } else {
                    s ^ origin
                }
            };
            let (a, b) = (map(square("d4")), map(square("e4")));
            let (dark, light) = if (a % 8 + a / 8) % 2 == 0 {
                (a, b)
            } else {
                (b, a)
            };
            for wk in 0..64 {
                for bk in "d6 e6 c7 d7 e7 f7 b8 c8 d8 e8 f8 g8".split_whitespace() {
                    let p = Position {
                        wk: map(wk),
                        dark,
                        light,
                        bk: map(square(bk)),
                    };
                    if !p.valid(Turn::White) {
                        continue;
                    }
                    count += 1;
                    let line = audit.line(p);
                    assert!(line.last().unwrap().0.after.mate());
                    assert!(line.len() <= 23, "{}", p.fen(Turn::White));
                }
            }
        }
    }
    assert_eq!(count, 4 * 654);
}

#[test]
#[ignore = "full method and board-history audit, run in release mode"]
fn all_starts_all_choices_and_all_replies() {
    let mut audit = Audit::default();
    let r = audit.run();
    assert_eq!((r.starts, r.draws), (2_503_608, 520));
    assert_eq!((r.maximum, r.at_limit, r.sum), (33, 0, 61_863_432));
    assert_eq!((r.white_edges, r.black_edges), (3_258_152, 14_069_736));
    assert_eq!(r.finish_states, 976);
    assert!(r.by_rule.iter().all(|&n| n > 0));
    assert_eq!(r.by_rule.iter().sum::<usize>(), r.white_edges);
    assert_eq!(audit.line(r.longest).len(), usize::from(r.maximum));
}
