//! Knight Push has its own selector and retains the copied command interface.
use std::process::Command;

#[test]
fn knight_push_selector_exposes_its_rules_and_moves() {
    let labels = Command::new(env!("CARGO_BIN_EXE_kqk_daniel"))
        .args(["--knight-push", "labels"])
        .output()
        .unwrap();
    assert!(labels.status.success());
    let text = String::from_utf8(labels.stdout).unwrap();
    assert_eq!(text.lines().count(), 13);
    assert!(text.contains("F2 Invert from edge rank"));
    assert!(text.contains("F3 Invert from edge file"));

    let moves = Command::new(env!("CARGO_BIN_EXE_kqk_daniel"))
        .args(["--knight-push", "moves", "8/8/8/8/3k4/8/8/KQ6 w - - 0 1"])
        .output()
        .unwrap();
    assert!(moves.status.success());
    let text = String::from_utf8(moves.stdout).unwrap();
    assert!(text.contains("b1b3"));
    assert!(text.contains("b1c2"));
    assert_eq!(
        text.matches("K1 Bring the queen to knight distance")
            .count(),
        2
    );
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
