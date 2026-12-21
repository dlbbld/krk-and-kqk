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
    let start = "8/1B6/8/8/8/8/8/K2kB3 w - - 0 1";
    let output = session(&format!(
        "uci\nisready\nucinewgame\nposition fen {start}\ngo\ngo searchmoves e1a5\n\
         position fen {start} moves e1h4\ngo\ngo searchmoves d1d2"
    ));
    assert!(output.lines().any(|line| line == "uciok"));
    assert!(output.lines().any(|line| line == "readyok"));
    assert_eq!(answers(&output), ["e1h4", "e1a5", "d1c2", "d1d2"]);
    for score in ["47 pv e1h4", "39 pv e1a5", "-46 pv d1c2", "-37 pv d1d2"] {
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
fn a_pending_manoeuvre_survives_a_reply_and_an_off_method_move_restarts_play() {
    let prefix = "position fen 8/8/8/8/3BB3/3K4/8/1k6 w - - 0 1 moves d3d2 b1a2";
    // The next prescribed move is Kd1. After Kd3 instead, ...Kb1 returns
    // to the original board and White starts the manoeuvre again.
    let output = session(&format!(
        "{prefix}\ngo\n{prefix} d2d3\ngo\n{prefix} d2d3 a2b1\ngo"
    ));
    assert_eq!(answers(&output), ["d2d1", "a2b1", "d3d2"]);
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
