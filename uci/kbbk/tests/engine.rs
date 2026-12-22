//! Exercise the standalone trainer over its actual UCI pipes.

use std::io::Write;
use std::process::{Command, Stdio};

fn session(commands: &str) -> String {
    let mut child = Command::new(env!("CARGO_BIN_EXE_kbbk_uci"))
        .stdin(Stdio::piped())
        .stdout(Stdio::piped())
        .spawn()
        .unwrap();
    writeln!(child.stdin.take().unwrap(), "{commands}\nquit").unwrap();
    let output = child.wait_with_output().unwrap();
    assert!(output.status.success());
    String::from_utf8(output.stdout).unwrap()
}

fn answers(output: &str) -> Vec<&str> {
    output
        .lines()
        .filter_map(|s| s.strip_prefix("bestmove "))
        .collect()
}

#[test]
fn both_sides_maximise_the_delay_unless_searchmoves_restricts_them() {
    // Both entries on the long diagonals are permitted. Bb2 takes one
    // move longer than Bg2, and Black can shorten play by choosing Kg4.
    let start = "8/8/8/5k2/8/8/8/K1B2B2 w - - 0 1";
    let output = session(&format!(
        "uci\nisready\nucinewgame\nposition fen {start}\ngo\ngo searchmoves f1g2\n\
         position fen {start} moves c1b2\ngo\ngo searchmoves f5g4"
    ));
    assert!(output.lines().any(|line| line == "uciok"));
    assert!(output.lines().any(|line| line == "readyok"));
    assert_eq!(answers(&output), ["c1b2", "f1g2", "f5e4", "f5g4"]);
    for score in ["27 pv c1b2", "26 pv f1g2", "-26 pv f5e4", "-25 pv f5g4"] {
        assert!(
            output.contains(&format!("info score mate {score}")),
            "{output}"
        );
    }
}

#[test]
fn black_bishops_reflect_ranks_and_infinite_search_waits_for_stop() {
    let start = "2b1kb2/8/8/4K3/8/8/8/8 b - - 0 1";
    let output = session(&format!(
        "position fen {start}\ngo infinite\nisready\nstop\nstop\n\
         position fen {start} moves f8g7\ngo"
    ));
    assert_eq!(answers(&output), ["c8b7", "e5d5"]);
    assert!(!output.contains("Off-method move."));
    assert!(output.find("readyok").unwrap() < output.find("bestmove").unwrap());
}

#[test]
fn both_colours_finish_the_shift_only_with_the_played_history() {
    // After Kf6 Kd7 Bc5 Kd8, finish the shift with Bd5 (rule 2.4).
    // A bare FEN of the same board starts again by clearing a long diagonal.
    let white = "8/8/3k4/5K2/3BB3/8/8/8 w - - 0 1 moves f5f6 d6d7 d4c5 d7d8";
    let black = "8/8/8/3bb3/5k2/3K4/8/8 b - - 0 1 moves f4f3 d3d2 d5c4 d2d1";
    let output = session(&format!(
        "position fen {white}\ngo\n\
         position fen 3k4/8/5K2/2B5/4B3/8/8/8 w - - 4 3\ngo\n\
         position fen {black}\ngo\n\
         position fen 8/8/8/4b3/2b5/5k2/8/3K4 b - - 4 3\ngo"
    ));
    assert_eq!(answers(&output), ["e4d5", "f6e6", "e5d4", "f3e3"]);
    assert!(output.contains("info score mate 15 pv e4d5"));
    assert!(output.contains("info score mate 15 pv e5d4"));
    assert!(!output.contains("Off-method move."));
}

#[test]
fn an_off_method_move_restarts_play_after_the_reply() {
    let prefix = "position fen 8/8/3k4/5K2/3BB3/8/8/8 w - - 0 1 moves f5f6 d6d7";
    // Kf5 instead of Bc5 cancels the shift. After ...Kd6 we must step up again.
    let output = session(&format!(
        "{prefix}\ngo\n{prefix} f6f5\ngo\n{prefix} f6f5 d7d6\ngo"
    ));
    assert_eq!(answers(&output), ["d4c5", "d7d6", "f5f6"]);
    assert_eq!(output.matches("Off-method move.").count(), 2);
}

#[test]
fn a_capture_draws_and_terminal_or_invalid_positions_do_not_reuse_a_move() {
    let output = session(
        "position fen 8/8/8/8/8/8/1B2BK2/k7 b - - 1 1\ngo\n\
         position fen 8/8/8/8/8/8/1B2BK2/k7 b - - 1 1 moves a1b2\ngo\n\
         position fen 8/8/8/8/2B5/2B5/2K5/k7 b - - 1 1\ngo\n\
         position fen 8/8/8/8/2B5/8/2KB4/k7 b - - 1 1\ngo\n\
         position fen 8/8/8/8/8/8/2KB1B2/k7 w - - 0 1\ngo",
    );
    assert_eq!(answers(&output), ["a1b2", "0000", "0000", "0000", "0000"]);
}
