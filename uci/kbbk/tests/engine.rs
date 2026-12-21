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
    let start = "8/8/8/8/8/8/8/K1k1B2B w - - 0 1";
    let after_corner = format!("position fen {start} moves h1b7 c1d1");
    let output = session(&format!(
        "uci\nisready\nucinewgame\nposition fen {start}\ngo\n\
         position fen {start} moves h1b7\ngo\n\
         {after_corner}\ngo\ngo searchmoves e1a5\n\
         {after_corner} e1h4\ngo\ngo searchmoves d1d2"
    ));
    assert!(output.lines().any(|line| line == "uciok"));
    assert!(output.lines().any(|line| line == "readyok"));
    assert_eq!(
        answers(&output),
        ["h1b7", "c1d1", "e1h4", "e1a5", "d1c2", "d1d2"]
    );
    for score in [
        "38 pv h1b7",
        "-37 pv c1d1",
        "37 pv e1h4",
        "29 pv e1a5",
        "-36 pv d1c2",
        "-27 pv d1d2",
    ] {
        assert!(
            output.contains(&format!("info score mate {score}")),
            "{output}"
        );
    }
}

#[test]
fn black_bishops_reflect_ranks_and_infinite_search_waits_for_stop() {
    let start = "k2Kb3/8/8/8/8/8/1b6/8 b - - 0 1";
    let output = session(&format!(
        "position fen {start}\ngo infinite\nisready\nstop\nstop\n\
         position fen {start} moves e8h5\ngo"
    ));
    assert_eq!(answers(&output), ["e8h5", "d8c7"]);
    assert!(output.find("readyok").unwrap() < output.find("bestmove").unwrap());
}

#[test]
fn both_colours_remember_the_second_bishop_move_only_with_the_played_history() {
    // The first check forces the king back to the corner. With the move
    // list we finish rule 5.6. A bare FEN of the same board starts phase one.
    let white = "8/8/8/3B4/2KB4/8/8/2k5 w - - 0 1 moves \
                 d5e4 c1d2 e4d3 d2c1 d4c3 c1d1 c4b3 d1c1 \
                 d3e2 c1b1 c3d2 b1a1 b3a3 a1b1 e2d3 b1a1";
    let black = "2K5/8/8/2kb4/3b4/8/8/8 b - - 0 1 moves \
                 d4e5 c8d7 e5d6 d7c8 d5c6 c8d8 c5b6 d8c8 \
                 d6e7 c8b8 c6d7 b8a8 b6a6 a8b8 e7d6 b8a8";
    let output = session(&format!(
        "position fen {white}\ngo\n\
         position fen 8/8/8/8/8/K2B4/3B4/k7 w - - 16 9\ngo\n\
         position fen {black}\ngo\n\
         position fen K7/3b4/k2b4/8/8/8/8/8 b - - 16 9\ngo"
    ));
    assert_eq!(answers(&output), ["d2c3", "a3b4", "d7c6", "a6b5"]);
    assert!(output.contains("info score mate 1 pv d2c3"));
    assert!(output.contains("info score mate 1 pv d7c6"));
    assert!(!output.contains("Off-method move."));
}

#[test]
fn an_off_method_move_restarts_play_after_the_reply() {
    let prefix = "position fen 8/8/8/3B4/2KB4/8/8/2k5 w - - 0 1 moves \
                  d5e4 c1d2 e4d3 d2c1 d4c3 c1d1 c4b3 d1c1";
    // Playing Bb4 instead of Be2 sends us back to phase one after ...Kd1.
    let output = session(&format!(
        "{prefix}\ngo\n{prefix} c3b4\ngo\n{prefix} c3b4 c1d1\ngo"
    ));
    assert_eq!(answers(&output), ["d3e2", "c1d1", "b3c4"]);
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
