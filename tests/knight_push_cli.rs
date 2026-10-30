//! Knight Push has its own selector and command interface.
use std::process::Command;

#[test]
fn knight_push_selector_exposes_its_rules_and_moves() {
    let labels = Command::new(env!("CARGO_BIN_EXE_kqk_daniel"))
        .args(["--knight-push", "labels"])
        .output()
        .unwrap();
    assert!(labels.status.success());
    let text = String::from_utf8(labels.stdout).unwrap();
    assert_eq!(text.lines().count(), 20);
    assert!(text.contains("4.1 Reach the cage lock square"));
    assert!(text.contains("5.2 Mate"));
    assert!(text.contains("3.R3 Invert from an edge file"));
    assert!(text.contains("3.F3 Invert from an edge rank"));

    let moves = Command::new(env!("CARGO_BIN_EXE_kqk_daniel"))
        .args(["--knight-push", "moves", "8/8/8/8/3k4/8/8/KQ6 w - - 0 1"])
        .output()
        .unwrap();
    assert!(moves.status.success());
    let text = String::from_utf8(moves.stdout).unwrap();
    assert!(text.contains("b1b3"));
    assert!(text.contains("b1c2"));
    assert_eq!(text.matches("2.1 Shrink as much as possible").count(), 2);
}

#[test]
fn knight_push_and_knight_approach_are_distinct_selections() {
    let output = Command::new(env!("CARGO_BIN_EXE_kqk_daniel"))
        .args(["--knight-push", "--knight-approach", "labels"])
        .output()
        .unwrap();
    assert_eq!(output.status.code(), Some(2));
    assert!(
        String::from_utf8(output.stderr)
            .unwrap()
            .contains("select one method")
    );
}
