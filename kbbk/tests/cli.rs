use kbbk::controller::{State, choices};
use kbbk::position::{Position, Turn};
use std::process::Command;

const START: &str = "8/8/8/8/4k3/8/8/2B1KB2 w - - 0 37";
const TIE: &str = "8/6B1/8/8/2K5/6k1/8/7B w - - 0 1";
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
            START.replace("2B1KB2", "2B1K1B1"),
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
    // The longest permitted game from this start takes 26 White moves.
    assert_eq!(plies, 2 * 26 - 1);
    assert!(p.mate());
}

#[test]
fn play_accepts_ties_and_all_black_replies_with_the_correct_clocks() {
    assert_eq!(run(&["play", START], true), run(&["choose", START], true));
    for first in ["g7d4", "h1d5"] {
        assert!(run(&["play", TIE, first], true).lines().count() > 1);
    }
    let black = run(&["play", START, "f1g2"], true);
    let before = "8/8/8/8/4k3/8/6B1/2B1K3 b - - 1 37";
    assert_eq!(
        black.lines().collect::<Vec<_>>(),
        [
            HEADER,
            &format!("{before}\te4d3\t-\t-"),
            &format!("{before}\te4d4\t-\t-"),
            &format!("{before}\te4e5\t-\t-"),
            &format!("{before}\te4f5\t-\t-")
        ]
    );
    for reply in ["e4d3", "e4d4", "e4e5", "e4f5"] {
        let white = run(&["play", START, "f1g2", reply], true);
        assert!(white.lines().nth(1).unwrap().contains(" w - - 2 38\t"));
    }
    // Bb2 is as good an entry as Bg2+. Ba3 misses the long diagonal.
    assert!(run(&["play", START, "c1b2"], true).lines().count() > 1);
    assert!(run(&["play", START, "c1a3"], false).contains("White"));
    assert!(run(&["play", START, "f1g2", "e4f3"], false).contains("Black"));
    run(&["play", START, "Bg2+"], false);
}

#[test]
fn central_check_label_and_forced_reply() {
    const CHECK: &str = "1k1K4/8/2B5/8/3B4/8/8/8 w - - 0 1";
    assert_eq!(
        run(&["choose", CHECK], true).trim(),
        format!("{HEADER}\n{CHECK}\td4e5\t1.7\tCheck from the centre")
    );
    assert!(run(&["play", CHECK, "c6e4"], false).contains("White"));
    let reply = run(&["play", CHECK, "d4e5"], true);
    assert_eq!(reply.lines().count(), 2);
    assert!(reply.trim_end().ends_with("\tb8a7\t-\t-"));
}

#[test]
fn phase_zero_line_returns_both_bishops_to_their_squares() {
    const CORNER: &str = "8/8/8/8/K3B3/8/kB6/8 w - - 0 1";
    assert!(run(&["play", CORNER, "b2c1"], false).contains("White"));
    let line = run(&["line", CORNER], true);
    let rows: Vec<_> = line
        .lines()
        .skip(1)
        .map(|row| row.split_once('\t').unwrap().1)
        .collect();
    assert_eq!(
        rows,
        [
            "b2a3\t0.1\tPlay Ba3",
            "a2a1\t-\t-",
            "e4d5\t0.3\tStep towards a8",
            "a1b1\t-\t-",
            "a4b3\t0.4\tPlay Kb3",
            "b1a1\t-\t-",
            "a3b2\t0.5\tGive the first check",
            "a1b1\t-\t-",
            "d5e4\t0.6\tGive the second check",
        ]
    );
}

#[test]
fn phase_zero_play_keeps_both_replies_after_clearing_b3() {
    const C2: &str = "8/8/8/8/K7/8/kBB5/8 w - - 0 1";
    let mut prefix = vec!["play", C2, "b2a3", "a2a1"];
    assert!(
        run(&prefix, true)
            .trim_end()
            .ends_with("\tc2e4\t0.2\tClear b3 with Be4")
    );
    prefix.extend(["c2e4", "a1a2", "e4d5"]);
    let replies = run(&prefix, true);
    let moves: Vec<_> = replies
        .lines()
        .skip(1)
        .map(|r| r.split('\t').nth(1).unwrap())
        .collect();
    assert_eq!(moves, ["a2a1", "a2b1"]);
    for (reply, king, first, last) in [
        ("a2a1", "a1b1", "d5e4", "a3b2"),
        ("a2b1", "b1a1", "a3b2", "d5e4"),
    ] {
        let mut args = prefix.clone();
        args.extend([reply, "a4b3", king]);
        assert!(run(&args, true).contains(&format!("\t{first}\t0.5\t")));
        args.extend([first, if king == "a1b1" { "b1a1" } else { "a1b1" }]);
        assert!(run(&args, true).contains(&format!(" w - - 10 6\t{last}\t0.6\t")));
        args.push(last);
        assert_eq!(run(&args, true).trim(), HEADER);
    }
}

#[test]
fn play_keeps_the_bishop_order_after_each_black_reply() {
    const PAIR: &str = "8/4k3/8/8/3BBK2/8/8/8 w - - 0 1";
    // The same central pair shifts left or crosses on d5 and e5.
    for (prefix, expected, rule) in [
        ("", "f4f5", "2.1"),
        ("f4f5 e7d6", "f5f6", "2.2"),
        ("f4f5 e7d6 f5f6 d6d7", "d4c5", "2.4(1)"),
        ("f4f5 e7d6 f5f6 d6d7 d4c5 d7d8", "e4d5", "2.4(2)"),
        ("f4f5 e7d6 f5f6 d6d7 d4c5 d7d8 e4d5 d8d7", "f6e5", "3.1"),
        ("f4f5 e7f7", "e4d5", "2.5(1)"),
        ("f4f5 e7f7 e4d5 f7e8", "d4e5", "2.5(2)"),
        ("f4f5 e7e8", "d4e5", "2.5(1)"),
        ("f4f5 e7e8 d4e5 e8f7", "e4d5", "2.5(2)"),
    ] {
        let mut args = vec!["play", PAIR];
        args.extend(prefix.split_whitespace());
        let output = run(&args, true);
        let mut rows = output.lines().skip(1);
        let row = rows.next().unwrap();
        assert!(row.contains(&format!("\t{expected}\t{rule}\t")), "{row}");
        assert!(rows.next().is_none());
    }
}

#[test]
fn play_rejects_the_two_bishop_losses_and_the_stalemate_in_the_example() {
    let mut args = vec!["play", START];
    // After 10...Kd7, starting with Bd5 would allow ...Kd6.
    args.extend(
        "f1g2 e4e5 c1b2 e5f5 b2d4 f5e6 g2e4 e6e7 e1f2 e7e6 f2f3 e6d6 f3f4 d6e6
         f4g5 e6e7 g5f5 e7d6 f5f6 d6d7"
            .split_whitespace(),
    );
    for (wrong, continuation) in [
        ("e4d5", "d4c5 d7d8 e4d5 d8d7 f6e5 d7e8 e5e6 e8d8"),
        // With Black on d8, Bc6 would allow ...Kc7.
        (
            "d5c6",
            "c5b6 d8c8 d5c6 c8b8 e6d6 b8c8 d6c5 c8b8 c5b5 b8c8 b5a6 c8b8 c6d7 b8a8",
        ),
        // Bc7 would stalemate. Bc5 leaves b8 open.
        ("b6c7", "b6c5 a8b8 c5d6 b8a8"),
    ] {
        args.push(wrong);
        assert!(run(&args, false).contains("White"));
        args.pop();
        args.extend(continuation.split_whitespace());
    }
    // White began on move 37 and now makes the 24th move.
    assert!(run(&args, true).contains(" w - - 46 60\td7c6\t4.6(4)\t"));
    args.push("d7c6");
    assert_eq!(run(&args, true).trim(), HEADER);
}

#[test]
fn play_keeps_the_final_manoeuvre_and_stops_at_mate() {
    for (input, rule) in [
        (START, "4.7(5)"),
        ("8/8/8/8/8/1B5k/5B2/7K w - - 0 1", "1.1"),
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
