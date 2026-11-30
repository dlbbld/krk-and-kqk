//! A method selector the program does not have is refused in every position.
//! Before 2026-12-01 an unknown selector after the command was ignored, so
//! `kqk_daniel audit --knight-push` measured Knight Follow.

use std::process::Command;

fn run(program: &str, arguments: &[&str]) -> (bool, String) {
    let output = Command::new(program).args(arguments).output().unwrap();
    (
        output.status.success(),
        String::from_utf8(output.stdout).unwrap(),
    )
}

#[test]
fn unknown_selectors_are_refused_before_and_after_the_command() {
    let queen = env!("CARGO_BIN_EXE_kqk_daniel");
    let rook = env!("CARGO_BIN_EXE_krk_daniel");
    let retired = [
        "--knight-push",
        "--half",
        "--quarter",
        "--half-check",
        "--half-opposition",
    ];
    for command in ["labels", "build-id", "audit", "graph"] {
        for selector in retired {
            for arguments in [[selector, command], [command, selector]] {
                let (success, output) = run(queen, &arguments);
                assert!(!success, "kqk_daniel {arguments:?} must fail");
                assert!(
                    output.is_empty(),
                    "kqk_daniel {arguments:?} printed a result"
                );
            }
        }
        for arguments in [["--knight-follow", command], [command, "--knight-follow"]] {
            let (success, output) = run(rook, &arguments);
            assert!(!success, "krk_daniel {arguments:?} must fail");
            assert!(
                output.is_empty(),
                "krk_daniel {arguments:?} printed a result"
            );
        }
    }
}

#[test]
fn current_selectors_work_in_both_positions() {
    let queen = env!("CARGO_BIN_EXE_kqk_daniel");
    let rook = env!("CARGO_BIN_EXE_krk_daniel");
    let (success, default) = run(queen, &["labels"]);
    assert!(success && default.contains("0.1 Corner mate"));
    for arguments in [["--knight-follow", "labels"], ["labels", "--knight-follow"]] {
        assert_eq!(run(queen, &arguments), (true, default.clone()));
    }
    for selector in ["--half", "--quarter"] {
        let (success, first) = run(rook, &[selector, "labels"]);
        assert!(success && !first.is_empty());
        assert_eq!(run(rook, &["labels", selector]), (true, first));
    }
    let (success, help) = run(queen, &["--help"]);
    assert!(success && help.contains("kqk_daniel"));
}
