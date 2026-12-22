use kbbk::audit::Audit;
use kbbk::controller::{Rule, State, choices, moved};
use kbbk::position::{NPOS, Position, Turn};
use std::collections::{HashMap, HashSet};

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

fn corner_position(view: impl Fn(&str) -> u8, king: &str, bishop: &str) -> Position {
    let (a, b) = (view("b2"), view(bishop));
    let (dark, light) = if (a % 8 + a / 8) % 2 == 0 {
        (a, b)
    } else {
        (b, a)
    };
    let p = Position {
        wk: view(king),
        dark,
        light,
        bk: view("a2"),
    };
    assert!(p.valid(Turn::White) && !p.drawn());
    p
}

fn phase_zero_line(
    mut p: Position,
    view: impl Fn(&str) -> u8,
    other: &str,
    step: &str,
    reverse: bool,
) {
    let mut line = vec![(Rule::Ba3, "a3", "a1")];
    let home = if other == "c2" {
        line.push((Rule::ClearB3, "e4", "a2"));
        "e4"
    } else {
        other
    };
    // After 3.Bd5+ in the c2 case Black can choose the checking order.
    let (first, last, after_shift, after_king) = if reverse {
        (home, "b2", "a1", "b1")
    } else {
        ("b2", home, "b1", "a1")
    };
    line.extend([
        (Rule::Northwest, step, after_shift),
        (Rule::Kb3, "b3", after_king),
        (Rule::FirstCheck, first, after_shift),
        (Rule::SecondCheck, last, ""),
    ]);
    let mut state = State::default();
    for (rule, to, reply) in line {
        let [c] = choices(p, state)[..] else {
            panic!("expected only {rule:?} at {}", p.fen(Turn::White))
        };
        assert_eq!(c.rule, rule);
        assert_eq!(moved(p, c.after).1, view(to));
        assert_eq!(c.after.wk != p.wk, rule == Rule::Kb3);
        assert!(p.white_moves().any(|q| q == c.after));
        assert!(!c.after.can_capture() && !c.after.stalemate());
        let two_replies = other == "c2" && rule == Rule::Northwest;
        let checking = matches!(rule, Rule::FirstCheck | Rule::SecondCheck);
        assert_eq!(c.after.check(), two_replies || checking);
        if checking {
            let checks: Vec<_> = p
                .white_moves()
                .filter(|q| q.wk == p.wk && q.check())
                .collect();
            assert_eq!(checks, [c.after]);
        }
        assert_eq!(c.after.mate(), rule == Rule::SecondCheck);
        if !reply.is_empty() {
            assert_eq!(
                c.after.black_moves().count(),
                if two_replies { 2 } else { 1 }
            );
            p = c.after.black_moves().find(|q| q.bk == view(reply)).unwrap();
            state = c.next;
        }
    }
}

#[test]
fn phase_zero_checks_both_orders_in_all_eight_views() {
    let mut starts = HashSet::new();
    let mut paths = 0;
    for transpose in [false, true] {
        for origin in [0, 7, 56, 63] {
            let view = |s: &str| {
                let s = square(s);
                origin ^ if transpose { s % 8 * 8 + s / 8 } else { s }
            };
            for king in ["a4", "b4"] {
                for (other, step) in [
                    ("c2", "d5"),
                    ("d3", "c4"),
                    ("e4", "d5"),
                    ("f5", "e6"),
                    ("g6", "f7"),
                    ("h7", "g8"),
                ] {
                    let p = corner_position(view, king, other);
                    assert!(starts.insert(p));
                    phase_zero_line(p, view, other, step, false);
                    paths += 1;
                    if other == "c2" {
                        phase_zero_line(p, view, other, step, true);
                        paths += 1;
                    }
                }
            }
            // With Kc3, b2 is protected and Ba3 would hang. Keep rule 1.5.
            for other in "c2 d3 e4 f5 g6 h7 h1 g2 f3 c6 b7 a8".split_whitespace() {
                let p = corner_position(view, "c3", other);
                let [c] = choices(p, State::default())[..] else {
                    panic!("expected Bc1")
                };
                assert_eq!(c.rule, Rule::Save);
                assert_eq!(moved(p, c.after), (view("b2"), view("c1")));
            }
        }
    }
    assert_eq!((starts.len(), paths), (96, 112));
}

#[test]
fn setup_priorities_and_ties() {
    // Mate comes first. A king on a corner need not clear its diagonal.
    check("8/8/8/8/8/1B5k/5B2/7K", Rule::Mate, "b3e6");
    check("7k/8/8/3K4/8/B7/8/1B6", Rule::Clear, "d5c4 d5c5 d5d6 d5e6");
    // Both placements qualify even though d5 is farther from g3.
    check("8/6B1/8/8/2K5/6k1/8/7B", Rule::Place, "g7d4 h1d5");
    // Either entry is allowed, including the one without check.
    check(JERRY, Rule::Enter, "c1b2 f1g2");
    // Moving the bishop next to Black can include either corner.
    check("8/5K2/8/4B3/4k3/8/8/3B4", Rule::Save, "e5a1 e5h8");
    check("6B1/8/1B6/8/4k3/8/8/K7", Rule::CornerEntry, "b6c5");
    check("2k5/B7/8/2K5/4B3/8/8/8", Rule::Switch, "c5c4");
    check(
        "6B1/8/1B6/8/4k3/8/4K3/8",
        Rule::Reroute,
        "b6c5 b6e3 g8c4 g8e6",
    );
}

#[test]
fn line_up_compares_entry_squares_before_bishop_landings() {
    // Bf7, Be8 and Bg6 land equally far from Black. Their entries d5, c6
    // and e4 are three, four and two king steps away. Prefer d5 over c6
    // within the group at least three steps away.
    check("7B/8/8/7B/6K1/8/2k5/8", Rule::Prepare, "h5f7");
    // With a bishop already on d4 the two central entries tie again.
    check("8/8/8/7B/3B2K1/8/2k5/8", Rule::Prepare, "h5f7 h5g6");
    // Ba4 aims at c6, three steps from f3. Without that option, fall
    // back to a central entry two steps away (Ba2 aiming at d5).
    check("7B/8/8/8/8/5k2/2B5/K7", Rule::Prepare, "c2a4");
    check("7B/8/8/8/8/5k2/8/KB6", Rule::Prepare, "b1a2");
}

#[test]
fn central_check_avoids_stalemate_and_changes_the_target_pair() {
    let board = "1k1K4/8/2B5/8/3B4/8/8/8";
    let p = start(board);
    let be4 = p.white_moves().find(|q| q.light == square("e4")).unwrap();
    assert!(be4.stalemate());
    check(board, Rule::CentralCheck, "d4e5");
    let after = choices(p, State::default())[0].after;
    assert!(after.check());
    let replies: Vec<_> = after.black_moves().collect();
    assert_eq!(replies, [start("3K4/k7/2B5/4B3/8/8/8/8")]);
    check("3K4/k7/2B5/4B3/8/8/8/8", Rule::Place, "c6e4");
}

#[test]
fn blocked_or_attacked_bishops_and_alternate_entry_squares() {
    // Ba3 takes priority in Daniel's original position.
    check("8/8/8/8/K3B3/8/kB6/8", Rule::Ba3, "b2a3");
    // Our own king blocks Ba1, so step off the diagonal first.
    check("8/8/8/8/8/8/1K6/B2k3B", Rule::Clear, "b2b3");
    // Be3 would aim at d4, occupied by our king. Bh2 aims at e5.
    check("8/8/8/8/3K4/8/8/5kBB", Rule::Prepare, "g1h2");
    // Black has the centre but neither bishop is on its long diagonal.
    // Rule 1.7a gives Be3, the rotated Bd6.
    check("8/8/8/3k4/8/8/8/KB4B1", Rule::CornerEntry, "g1e3");
    // The other bishop on h8 allows aiming at a guarded central square.
    // Black occupies one entry square and cannot deny the other next turn.
    for (board, first, line) in [
        ("7B/8/8/3k4/B7/8/8/K7", "a4c2", "Bc2 Be4"),
        ("7B/8/8/8/4k3/8/8/K2B4", "d1b3", "Bb3 Bd5"),
    ] {
        check(board, Rule::Prepare, first);
        assert!(!follow(start(board), State::default(), line).is_empty());
    }
}

const DANIEL: &str = "8/8/8/8/8/4k3/2B4B/K7";

#[test]
fn daniels_corner_king_stays_put_until_the_first_cage() {
    check(DANIEL, Rule::Enter, "h2e5");
    // After 1.Be5 Kf3 the central bishop gives Bb3 (aiming at d5)
    // priority over Ba4, even though c6 is three steps away.
    check("8/8/8/4B3/8/5k2/2B5/K7", Rule::Prepare, "c2b3");
    let attacked = "8/8/8/4B3/4k3/1B6/8/K7";
    check(attacked, Rule::Save, "e5h8");
    // All five replies to 3.Bh8 allow 4.Bd5.
    let replies = follow(start(attacked), State::default(), "Bh8");
    assert_eq!(replies.len(), 5);
    for (p, state) in replies {
        assert!(!follow(p, state, "Bd5").is_empty());
    }
    assert_eq!(
        setup_paths(DANIEL),
        Paths {
            twelve: [0, 0, 0, 38, 4, 131],
            six: [0, 0, 0, 38, 16, 0],
        }
    );
    assert_eq!(Audit::default().line(start(DANIEL)).len(), 28);
}

#[test]
fn ba6_reaches_the_first_cage_in_at_most_seven_moves() {
    let board = "8/8/8/8/8/4k3/4B3/K3B3";
    // Ba6 aims at b7. Bc4 aims at d5, only two steps from e3.
    check(board, Rule::Prepare, "e2a6");
    let replies = follow(start(board), State::default(), "Ba6");
    assert_eq!(replies.len(), 4);
    for (p, state) in replies {
        let moves = choices(p, state);
        assert!(moves.iter().all(|c| c.rule == Rule::Enter));
        let mut entries: Vec<_> = moves.iter().map(|c| name(moved(p, c.after).1)).collect();
        entries.sort_unstable();
        if p.bk == square("d4") {
            assert_eq!(entries, ["b7"]);
        } else {
            assert_eq!(entries, ["b7", "c3"]);
        }
    }
    // After 1...Kd4 2.Bb7, Black can guard c3 or allow immediate entry.
    // From d3 or c4, f6 is exactly three steps away and e5 only two.
    for board in ["8/1B6/8/8/8/3k4/8/K3B3", "8/1B6/8/8/2k5/8/8/K3B3"] {
        check(board, Rule::Prepare, "e1h4");
        assert!(!follow(start(board), State::default(), "Bh4 Bf6").is_empty());
    }
    check("8/1B6/8/4k3/8/8/8/K3B3", Rule::Enter, "e1c3");
    // After 1...Ke4 2.Bb7+ Kd4, f6 is only two steps away.
    // Black is central, so the guarded central entry e5 qualifies.
    check("8/1B6/8/8/3k4/8/8/K3B3", Rule::Prepare, "e1g3");
    // After 3.Bh4 Kc2 4.Bf6 Kc1, the nearer pair takes priority.
    check("8/1B6/5B2/8/8/8/8/K1k5", Rule::CloseNext, "b7e4");
    check("8/8/5B2/8/4B3/8/8/K2k4", Rule::CloseNow, "f6d4");
    // Against 4...Kd2 the twelve-square cage still allows either order.
    check("8/1B6/5B2/8/8/8/3k4/K7", Rule::Place, "b7d5 f6e5");
    check("8/1B6/8/4B3/8/8/2k5/K7", Rule::Place, "b7d5");
    check("8/8/8/3BB3/8/8/8/K1k5", Rule::Approach, "a1a2");
    assert_eq!(
        setup_paths(board),
        Paths {
            twelve: [0, 0, 0, 0, 0, 6_055, 3_769, 0],
            six: [0, 0, 0, 0, 0, 298, 3_952, 2_768],
        }
    );
    assert_eq!(Audit::default().line(start(board)).len(), 29);
}

#[test]
fn bc5_keeps_the_king_still_in_all_eight_views() {
    let mut audit = Audit::default();
    for (board, expected) in [
        ("8/8/8/8/4k3/1B6/8/K5B1", "g1c5"),
        ("8/8/8/8/3k4/6B1/8/1B5K", "b1f5"),
        ("K5B1/8/1B6/4k3/8/8/8/8", "g8c4"),
        ("1B5K/8/6B1/3k4/8/8/8/8", "b8f4"),
        ("8/B7/8/3k4/8/8/2B5/K7", "a7e3"),
        ("8/7B/8/4k3/8/8/5B2/7K", "h7d3"),
        ("K7/2B5/8/8/3k4/8/B7/8", "a2e6"),
        ("7K/5B2/8/8/4k3/8/7B/8", "h2d6"),
    ] {
        check(board, Rule::CornerEntry, expected);
        assert_eq!(
            setup_paths(board),
            Paths {
                twelve: [0, 0, 0, 133, 31, 1_552, 996, 7_736, 0],
                six: [0, 0, 0, 0, 76, 20, 500, 82, 5_700],
            },
            "{board}"
        );
        assert_eq!(audit.line(start(board)).len(), 30, "{board}");
    }
    // After 1.Bc5 Ke5, the ordinary entry rules give Daniel's 2.Ba3.
    check("8/8/8/2B1k3/8/1B6/8/K7", Rule::Prepare, "c5a3");
}

#[test]
fn corner_entry_uses_the_available_square_after_earlier_rules() {
    // The bishop on f7 stays put. The other one can reach only one target.
    check("8/5B2/8/8/4k3/8/8/K5B1", Rule::CornerEntry, "g1c5");
    check("8/5B2/8/8/4k3/8/7B/K7", Rule::CornerEntry, "h2d6");
    // Reflecting Black's square moves the targets to c4 and d3.
    check("8/8/8/4k3/8/1B6/8/K5B1", Rule::CornerEntry, "b3c4");
    // Bg2 takes a long diagonal immediately, ahead of the available Bc5.
    check("8/8/8/8/4k3/8/8/K4BB1", Rule::Enter, "f1g2");
    // Our king is outside the corner. The draft still uses 1.8 here.
    check("8/8/8/8/4k3/1B6/8/1K4B1", Rule::Walk, "b1c2");
}

// Check the pair after Black's reply, independently of the controller.
fn twelve_square_cage(p: Position) -> bool {
    let (x, y) = (p.bk % 8, p.bk / 8);
    x != y
        && x + y != 7
        && p.dark == square(if x + y < 7 { "e5" } else { "d4" })
        && p.light == square(if x < y { "e4" } else { "d5" })
}

fn six_square_cage(p: Position) -> bool {
    let bishops = match (p.bk % 8, p.bk / 8) {
        (2..=5, 0) | (3..=4, 1) => ["d4", "e4"],
        (2..=5, 7) | (3..=4, 6) => ["e5", "d5"],
        (0, 2..=5) | (1, 3..=4) => ["d4", "d5"],
        (7, 2..=5) | (6, 3..=4) => ["e5", "e4"],
        _ => return false,
    };
    [p.dark, p.light] == bishops.map(square)
}

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
struct Paths<const N: usize> {
    twelve: [usize; N],
    six: [usize; N],
}

impl<const N: usize> Paths<N> {
    const EMPTY: Self = Self {
        twelve: [0; N],
        six: [0; N],
    };
}

fn setup_paths<const N: usize>(board: &str) -> Paths<N> {
    paths_to_pair(start(board), &mut HashMap::new())
}

// Count each move order, sharing the continuations of identical boards.
fn paths_to_pair<const N: usize>(p: Position, cache: &mut HashMap<Position, Paths<N>>) -> Paths<N> {
    if let Some(&paths) = cache.get(&p) {
        assert_ne!(paths, Paths::EMPTY, "cycle at {p:?}");
        return paths;
    }
    let mut paths = Paths::EMPTY;
    cache.insert(p, paths);
    let options = choices(p, State::default());
    assert!(!options.is_empty());
    let twelve = twelve_square_cage(p);
    let six = six_square_cage(p);
    assert_eq!(options[0].rule == Rule::Approach, twelve || six, "{p:?}");
    if twelve {
        paths.twelve[0] = 1;
    } else if six {
        paths.six[0] = 1;
    } else {
        for c in options {
            assert_eq!(c.next, State::default());
            assert_eq!(c.after.wk, p.wk, "{p:?}");
            assert!(p.white_moves().any(|q| q == c.after));
            assert!(!c.after.can_capture() && !c.after.stalemate() && !c.after.mate());
            for reply in c.after.black_moves() {
                let child = paths_to_pair(reply, cache);
                for (total, branch) in [
                    (&mut paths.twelve, child.twelve),
                    (&mut paths.six, child.six),
                ] {
                    assert_eq!(branch[N - 1], 0, "pair too late at {p:?}");
                    for (count, more) in total[1..].iter_mut().zip(branch) {
                        *count += more;
                    }
                }
            }
        }
    }
    cache.insert(p, paths);
    paths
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
            let options = choices(p, state);
            if ply >= 8 {
                assert_eq!(options.len(), 1, "{}", p.fen(Turn::White));
            }
            let c = options
                .into_iter()
                .find(|c| moved(p, c.after) == expected)
                .unwrap_or_else(|| panic!("expected {uci} at {}", p.fen(Turn::White)));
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
fn every_legal_cage_entry_in_all_orientations() {
    check_cage_entries(["d4", "e4"], "d6 e6 c7 d7 e7 f7 b8 c8 d8 e8 f8 g8", 654, 23);
    check_cage_entries(["d5", "e5"], "d7 e7 c8 d8 e8 f8", 330, 19);
}

fn check_cage_entries(bishops: [&str; 2], black: &str, expected: usize, limit: usize) {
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
            let [a, b] = bishops.map(square).map(map);
            let (dark, light) = if (a % 8 + a / 8) % 2 == 0 {
                (a, b)
            } else {
                (b, a)
            };
            for wk in 0..64 {
                for bk in black.split_whitespace() {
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
                    assert!(line.len() <= limit, "{}", p.fen(Turn::White));
                }
            }
        }
    }
    assert_eq!(count, 4 * expected);
}

#[test]
fn every_corner_start_uses_only_bishops_before_the_pair() {
    let mut audit = Audit::default();
    let mut cache = HashMap::new();
    let mut starts = 0;
    let mut entries = [0; 2];
    let mut totals = Paths::<9>::EMPTY;
    for i in 0..NPOS {
        let p = Position::from_index(i);
        if !matches!(p.wk, 0 | 7 | 56 | 63)
            || !p.valid(Turn::White)
            || p.drawn()
            || twelve_square_cage(p)
            || six_square_cage(p)
        {
            continue;
        }
        // Every phase-one reply is itself a start with the same corner
        // king. This includes 1.1. A king move giving mate would also fail.
        starts += 1;
        let moves = choices(p, State::default());
        assert!(moves.iter().all(|c| c.after.wk == p.wk), "{p:?}");
        if moves[0].rule != Rule::CornerEntry {
            continue;
        }
        let [entry] = moves[..] else {
            panic!("expected exactly one corner entry at {p:?}");
        };
        let targets = match name(p.bk).as_str() {
            "e4" => ["c5", "d6"],
            "d4" => ["f5", "e6"],
            "e5" => ["c4", "d3"],
            "d5" => ["f4", "e3"],
            _ => panic!("Black outside the centre at {p:?}"),
        }
        .map(square);
        let mut available = p.white_moves().filter(|&q| {
            q.wk == p.wk && targets.contains(&moved(p, q).1) && !q.can_capture() && !q.stalemate()
        });
        assert_eq!(available.next(), Some(entry.after), "{p:?}");
        assert!(available.next().is_none(), "{p:?}");
        let paths = paths_to_pair::<9>(p, &mut cache);
        assert_eq!(paths.twelve[8], 0);
        assert!(paths.six[8] > 0, "{p:?}");
        for n in 0..9 {
            totals.twelve[n] += paths.twelve[n];
            totals.six[n] += paths.six[n];
        }
        assert_eq!(audit.line(p).len(), 30, "{p:?}");
        entries[usize::from(moved(p, entry.after).1 == targets[1])] += 1;
    }
    assert_eq!(starts, 164_232);
    assert_eq!(entries, [384, 384]);
    assert_eq!(
        totals.twelve,
        [0, 0, 0, 66_336, 95_136, 894_496, 5_875_392, 10_293_824, 0]
    );
    assert_eq!(
        totals.six,
        [0, 0, 0, 0, 41_824, 35_712, 579_264, 3_549_184, 7_393_920]
    );
}

#[test]
fn six_square_priority_depends_on_black_and_the_order_of_the_bishops() {
    assert_eq!(Rule::CloseNow.number(), "1.1a");
    assert_eq!(Rule::CloseNext.number(), "1.1b");
    assert_eq!(Rule::TurnPair.number(), "1.1c");
    // After ...Ke6 both bishops would hang on Bd5+. After ...Kf7 Bd5+
    // allows ...Kg6. All four other replies to the e7 position allow Bd5.
    let p = start("8/4k3/8/4B3/4B3/8/1K6/8");
    let mut count = 0;
    let mut audit = Audit::default();
    for q in p.black_moves() {
        let (rule, from, to, length) = match name(q.bk).as_str() {
            "d7" | "d8" | "e8" | "f8" => (Rule::CloseNow, "e4", "d5", 19),
            "e6" | "f7" => (Rule::TurnPair, "e5", "d4", 22),
            _ => panic!("unexpected Black reply at {q:?}"),
        };
        let [c] = choices(q, State::default())[..] else {
            panic!("expected a single move")
        };
        assert_eq!(c.rule, rule);
        assert_eq!(moved(q, c.after), (square(from), square(to)));
        assert_eq!(audit.line(q).len(), length);
        count += 1;
    }
    assert_eq!(count, 6);
    // Here either order keeps Black in the same six squares.
    check("8/8/8/8/8/8/8/KBk3B1", Rule::CloseNext, "b1e4 g1d4");
}

#[test]
fn be4_and_be5_reach_six_in_two_and_mate_by_twenty() {
    let initial = start("8/8/8/8/6k1/8/1K5B/1B6");
    // Reversing the bishops would let Black out with 1...Kf3.
    let be5 = initial
        .white_moves()
        .find(|q| q.dark == square("e5"))
        .unwrap();
    assert!(be5.black_moves().any(|r| r.bk == square("f3")));
    let mut stack = vec![(initial, State::default(), 0)];
    let mut visits = [0; 3];
    let mut mates = [0; 21];
    while let Some((p, state, step)) = stack.pop() {
        assert!(step < 20);
        let [c] = choices(p, state)[..] else {
            panic!("expected one continuation at {p:?}");
        };
        assert!(p.white_moves().any(|q| q == c.after));
        assert!(!c.after.can_capture() && !c.after.stalemate());
        if step <= 2 {
            visits[step] += 1;
            assert_eq!(p.wk, initial.wk);
        }
        if step <= 5 {
            assert_eq!(six_square_cage(p), step >= 2);
            let (rule, to) = match step {
                0 => (Rule::CloseNext, "e4"),
                1 => (Rule::CloseNow, "e5"),
                2 => (Rule::Approach, "c3"),
                3 => (Rule::Approach, "d3"),
                4 => (Rule::Approach, "e3"),
                _ if p.bk == square("g4") => (Rule::KingWait, "e2"),
                _ => (Rule::Lead, "f3"),
            };
            assert_eq!(c.rule, rule);
            assert_eq!(moved(p, c.after).1, square(to));
        }
        if c.after.mate() {
            mates[step + 1] += 1;
        } else {
            stack.extend(c.after.black_moves().map(|q| (q, c.next, step + 1)));
        }
    }
    assert_eq!(visits, [1, 4, 14]);
    assert!(mates[..12].iter().all(|&n| n == 0));
    assert_eq!(mates[12..], [333, 354, 0, 0, 0, 591, 1_333, 902, 236]);
}

#[test]
#[ignore = "full method and board-history audit, run in release mode"]
fn all_starts_all_choices_and_all_replies() {
    let mut audit = Audit::default();
    let r = audit.run();
    assert_eq!((r.starts, r.draws), (2_503_608, 520));
    assert_eq!((r.maximum, r.at_limit, r.sum), (32, 0, 60_768_752));
    assert_eq!((r.white_edges, r.black_edges), (4_001_008, 17_183_800));
    assert_eq!(r.finish_states, 1_280);
    // Different starts can reach the same continuation before the checks.
    assert_eq!(
        &r.by_rule[Rule::Ba3 as usize..=Rule::SecondCheck as usize],
        &[96, 16, 96, 96, 48, 48]
    );
    assert_eq!(r.by_rule[Rule::CloseNow as usize], 29_928);
    assert_eq!(r.by_rule[Rule::CloseNext as usize], 158_168);
    assert_eq!(r.by_rule[Rule::TurnPair as usize], 1_368);
    assert_eq!(r.by_rule[Rule::Save as usize], 52_976);
    assert_eq!(r.by_rule[Rule::CentralCheck as usize], 176);
    assert_eq!(r.by_rule[Rule::CornerEntry as usize], 768);
    assert!(r.by_rule.iter().all(|&n| n > 0));
    assert_eq!(r.by_rule.iter().sum::<usize>(), r.white_edges);
    assert_eq!(audit.line(r.longest).len(), usize::from(r.maximum));
}
