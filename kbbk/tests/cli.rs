use kbbk::controller::{State, choices};
use kbbk::position::{Position, Turn};
use std::process::Command;

const START: &str = "8/8/8/8/8/8/2KBB3/k7 w - - 0 37";
const TIE: &str = "7k/8/8/8/8/8/3K4/1BB5 w - - 0 1";
const HEADER: &str = "fen\tmove\trule\tname";

fn run(args: &[&str], success: bool) -> String {
    let output = Command::new(env!("CARGO_BIN_EXE_kbbk_daniel"))
        .args(args)
        .output()
        .unwrap();
    assert_eq!(output.status.success(), success, "{args:?} {output:?}");
    let stdout = String::from_utf8(output.stdout).unwrap();
    let stderr = String::from_utf8(output.stderr).unwrap();
    if success {
        assert!(stderr.is_empty());
        stdout
    } else {
        assert!(stdout.is_empty());
        assert!(!stderr.is_empty());
        stderr
    }
}

fn movement(before: Position, after: Position) -> String {
    let changes = [
        (before.wk, after.wk),
        (before.dark, after.dark),
        (before.light, after.light),
        (before.bk, after.bk),
    ];
    let square = |s: u8| format!("{}{}", char::from(b'a' + s % 8), s / 8 + 1);
    let (from, to) = changes.into_iter().find(|(a, b)| a != b).unwrap();
    square(from) + &square(to)
}

#[test]
fn help_identity_and_argument_checks() {
    assert!(run(&["--help"], true).contains("kbbk_daniel"));
    assert_eq!(run(&["build-id"], true).trim(), kbbk::build_id());
    for cmd in ["choose", "play", "line", "unknown"] {
        run(&[cmd], false);
    }
    for cmd in ["build-id", "longest", "audit", "unknown"] {
        run(&[cmd, START], false);
    }
}

#[test]
fn refuse_noncanonical_and_drawn_starts_without_printing_a_game() {
    for cmd in ["choose", "play", "line"] {
        for fen in [
            START.replace(" w ", " b "),
            START.replace("0 37", "1 37"),
            START.replace("0 37", "0 037"),
            START.replace(" w ", "  w "),
            START.replace("2KBB3", "2KB1B2"),
        ] {
            run(&[cmd, &fen], false);
        }
        for drawn in [
            "8/8/8/8/8/8/B7/k1K1B3 w - - 0 1",
            "8/8/8/8/8/1BK5/8/Bk6 w - - 0 1",
        ] {
            assert!(run(&[cmd, drawn], false).contains("drawn"));
        }
    }
}

#[test]
fn choose_lists_each_opening_alternative_with_its_label() {
    let mut saw_tie = false;
    for input in [START, TIE] {
        let p = Position::parse(input).unwrap().0;
        let mut expected = vec![HEADER.to_string()];
        for choice in choices(p, State::default()) {
            let (rule, name) = choice.label();
            expected.push(format!(
                "{input}\t{}\t{rule}\t{name}",
                movement(p, choice.after)
            ));
        }
        assert!(expected.len() > 1);
        saw_tie |= expected.len() > 2;
        assert_eq!(
            run(&["choose", input], true).lines().collect::<Vec<_>>(),
            expected
        );
    }
    assert!(saw_tie);
}

#[test]
fn line_replays_to_mate_with_counters_and_black_rows() {
    let output = run(&["line", START], true);
    let mut rows = output.lines();
    assert_eq!(rows.next(), Some(HEADER));
    let mut p = Position::parse(START).unwrap().0;
    let mut state = State::default();
    let mut plies = 0;
    for (ply, row) in rows.enumerate() {
        let fields: Vec<_> = row.split('\t').collect();
        assert_eq!(fields.len(), 4);
        let white = ply % 2 == 0;
        let turn = if white { Turn::White } else { Turn::Black };
        assert_eq!(Position::parse(fields[0]), Some((p, turn)));
        assert!(fields[0].ends_with(&format!(" - - {ply} {}", 37 + ply / 2)));
        let played = |next: &Position| movement(p, *next) == fields[1];
        p = if white {
            let after = p.white_moves().find(played).unwrap();
            let choice = choices(p, state)
                .into_iter()
                .find(|c| c.after == after)
                .unwrap();
            let (rule, name) = choice.label();
            assert_eq!(&fields[2..], [rule.as_str(), name]);
            state = choice.next;
            after
        } else {
            assert_eq!(&fields[2..], ["-", "-"]);
            assert!(!p.can_capture());
            p.black_moves().find(played).unwrap()
        };
        plies += 1;
    }
    assert!((3..=75).contains(&plies) && plies % 2 == 1);
    assert!(p.mate());
}

#[test]
fn play_accepts_ties_and_all_black_replies_with_the_correct_clocks() {
    assert_eq!(run(&["play", START], true), run(&["choose", START], true));
    for first in ["d2d3", "d2e3"] {
        assert!(run(&["play", TIE, first], true).lines().count() > 1);
    }
    let black = run(&["play", START, "c2d3"], true);
    let before = "8/8/8/8/8/3K4/3BB3/k7 b - - 1 37";
    assert_eq!(
        black.lines().collect::<Vec<_>>(),
        [
            HEADER,
            &format!("{before}\ta1b1\t-\t-"),
            &format!("{before}\ta1a2\t-\t-"),
            &format!("{before}\ta1b2\t-\t-")
        ]
    );
    for reply in ["a1b1", "a1a2", "a1b2"] {
        let white = run(&["play", START, "c2d3", reply], true);
        assert!(white.lines().nth(1).unwrap().contains(" w - - 2 38\t"));
    }
    // Bd2-e3 is legal chess but does not follow the first applicable rule.
    assert!(run(&["play", START, "d2e3"], false).contains("White"));
    assert!(run(&["play", START, "c2d3", "a1c2"], false).contains("Black"));
    run(&["play", START, "Kc3"], false);
}

#[test]
fn advance_uses_the_current_black_square_and_remembers_the_unplayed_bishop() {
    const PAIR: &str = "8/4k3/8/4B3/4BK2/8/8/8 w - - 0 1";
    // 1.Bd4 puts the king on f4 with our bishops on d4 and e4.
    for (replies, expected, rule) in [
        ("e7d7", "f4f5", "4.1"),
        ("e7d7 f4f5 d7d6", "f5f6", "4.2"),
        ("e7d7 f4f5 d7d6 f5f6 d6c7", "d4c5", "4.3"),
        (
            "e7d7 f4f5 d7d6 f5f6 d6c7 d4c5 c7d7 e4d5 d7c7",
            "f6e5",
            "4.5",
        ),
        // Black on f7 means the right bishop starts. Our king can block f5.
        ("e7f7", "e4f5", "4.3"),
        ("e7e8 f4f5 e8f7", "e4d5", "4.3"),
        // With f5 guarded, skip the king. After ...Ke7 even the original
        // board has returned, but the other bishop must still advance.
        ("e7e6", "d4e5", "4.3"),
        ("e7e6 d4e5 e6e7", "e4d5", "4.4"),
        ("e7e6 d4e5 e6f7", "e4f5", "4.4"),
    ] {
        let mut args = vec!["play", PAIR, "e5d4"];
        args.extend(replies.split_whitespace());
        let output = run(&args, true);
        let mut rows = output.lines().skip(1);
        let row = rows.next().unwrap();
        assert!(row.contains(&format!("\t{expected}\t{rule}\t")), "{row}");
        assert!(rows.next().is_none());
    }
}

#[test]
fn direct_corner_line_mates_on_move_31() {
    // Replay to 27...Kb8 to keep the board view and the pending phase.
    let mut args = vec!["play", "8/8/8/8/8/8/8/K1k1B2B w - - 0 1"];
    args.extend(
        "h1b7 c1d1 e1h4 d1c2 a1a2 c2c3 a2a3 c3c4 a3a4 c4c5 b7a6 c5b6
         a6f1 b6c5 f1e2 c5d4 a4b4 d4e3 e2a6 e3e4 b4c4 e4e5 h4f2 e5d6
         f2d4 d6c6 a6b5 c6d6 b5a4 d6c7 c4c5 c7b7 a4c6 b7a6 c6d5 a6a7
         c5c4 a7b8 d5e4 b8c7 d4c5 c7d7 e4d5 d7c7 c4b5 c7b8 c5b6 b8c8
         d5c6 c8b8 b5a6 b8c8 b6a5 c8b8"
            .split_whitespace(),
    );
    // All three Black replies are forced.
    for (movement, rule) in [
        ("c6d7", "5.3"),
        ("b8a8", "-"),
        ("a5b4", "5.4"),
        ("a8b8", "-"),
        ("b4d6", "5.6(1)"),
        ("b8a8", "-"),
        ("d7c6", "5.6(2)"),
    ] {
        let output = run(&args, true);
        let rows: Vec<_> = output.lines().skip(1).collect();
        assert_eq!(rows.len(), 1);
        assert!(rows[0].contains(&format!("\t{movement}\t{rule}\t")));
        if movement == "d7c6" {
            assert!(rows[0].contains(" w - - 60 31\t"));
        }
        args.push(movement);
    }
    assert_eq!(run(&args, true).trim(), HEADER);
}

#[test]
fn play_keeps_the_final_manoeuvre_and_stops_at_mate() {
    for (input, rule) in [
        (START, "5.6(2)"),
        ("6k1/8/8/4B3/4BK2/8/8/8 w - - 0 1", "5.7"),
    ] {
        let game = run(&["line", input], true);
        let mut moves: Vec<_> = game.lines().skip(1).collect();
        let last = moves.pop().unwrap();
        assert_eq!(last.split('\t').nth(2), Some(rule));
        let mut args = vec!["play", input];
        args.extend(moves.iter().map(|row| row.split('\t').nth(1).unwrap()));
        assert_eq!(run(&args, true).lines().collect::<Vec<_>>(), [HEADER, last]);
        args.push(last.split('\t').nth(1).unwrap());
        assert_eq!(run(&args, true).trim(), HEADER);
        args.push("a1a2");
        assert!(run(&args, false).contains("after checkmate"));
    }
}
