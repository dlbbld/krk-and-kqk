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
        "50 pv h1b7",
        "-49 pv c1d1",
        "49 pv e1h4",
        "41 pv e1a5",
        "-48 pv d1c2",
        "-39 pv d1d2",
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
fn a_pending_slide_survives_a_reply_and_an_off_method_move_restarts_play() {
    let prefix = "position fen 8/8/8/3B4/2KB4/8/8/2k5 w - - 0 1 moves \
                  d5e4 c1d2 e4d3 d2c1 d4c3 c1d1 c4b3 d1c1 c3b4 c1d1";
    // Kc3 follows the bishop into the square it vacated. Undoing the
    // bishop step with Bc3 instead sends us back to phase one after ...Kc1.
    let output = session(&format!(
        "{prefix}\ngo\n{prefix} b4c3\ngo\n{prefix} b4c3 d1c1\ngo"
    ));
    assert_eq!(answers(&output), ["b3c3", "d1c1", "b3c4"]);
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
