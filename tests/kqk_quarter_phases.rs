//! KQK quarter-board phases zero and one and the written continuations.
use krk_and_kqk::kqk::position::legal_wtm;
use krk_and_kqk::kqk::quarter::{Next, Play, Rule};
use std::collections::BTreeSet;

fn sq(name: &str) -> u8 {
    let b = name.as_bytes();
    (b[0] - b'a') + 8 * (b[1] - b'1')
}

/// The rule, the destinations of the moving piece and the shared continuation.
fn play(next: Next, king: &str, queen: &str, black: &str) -> (Rule, BTreeSet<u8>, Next) {
    let (k, q, b) = (sq(king), sq(queen), sq(black));
    let mut state = Play::new(k, q, b);
    if next != Next::Proceed(1) {
        // Reach the remembered continuation through the public API.
        state = Play::with_next(next);
    }
    let actions = state.moves(k, q, b);
    assert!(
        !actions.is_empty(),
        "no move at K{king} Q{queen} v K{black}"
    );
    let rule = actions[0].rule;
    let next = actions[0].next;
    assert!(actions.iter().all(|a| a.rule == rule && a.next == next));
    let targets = actions
        .iter()
        .map(|a| {
            if a.movement.0 != k {
                a.movement.0
            } else {
                a.movement.1
            }
        })
        .collect();
    (rule, targets, next)
}

fn squares(names: &[&str]) -> BTreeSet<u8> {
    names.iter().map(|n| sq(n)).collect()
}

#[test]
fn corner_opposition_start_uses_phase_one() {
    // Phase zero was removed on 2026-10-27.
    let (rule, targets, _) = play(Next::Proceed(1), "a6", "c1", "a8");
    assert_eq!(rule, Rule::B3);
    assert_eq!(targets, squares(&["a1", "h1"]));
}

#[test]
fn knight_square_corner_starts_build_a_cage_in_phase_one() {
    // Phase zero B is removed: with the queen a knight's move from Black's
    // corner and no corner opposition, phase one builds the queen quarter cage.
    for king in ["a1", "d7", "d8"] {
        let (rule, _, next) = play(Next::Proceed(1), king, "c7", "a8");
        assert_eq!(rule, Rule::B1);
        assert_eq!(next, Next::AfterB1);
    }
}

#[test]
fn rule_1_1_proceeds_to_phase_four_with_a_one_line_cage() {
    // Daniel's example (2026-10-30): Kb2/Qa1 against Kd8, 1.Qa7 Kc8. The cage
    // is already one-rank, so phase two is not considered: phase four's 4.3
    // brings our king towards the support mating square g6.
    let (rule, targets, next) = play(Next::Proceed(1), "b2", "a1", "d8");
    assert_eq!((rule, next), (Rule::B1, Next::AfterB1));
    assert!(targets.contains(&sq("a7")));
    let (rule, targets, _) = play(Next::AfterB1, "b2", "a7", "c8");
    assert_eq!(rule, Rule::L3);
    assert_eq!(targets, squares(&["c2", "c3"]));
}

#[test]
fn rule_1_1_proceeds_to_phase_two_without_a_one_line_cage() {
    // Qa5 against Kd7 spans four ranks; Qb6 makes a smaller cage.
    let (rule, _, next) = play(Next::AfterB1, "b2", "a5", "d7");
    assert_eq!((rule, next), (Rule::A1, Next::Proceed(3)));
}

#[test]
fn phase_one_enters_an_edge_line_then_a_corner() {
    let (rule, targets, next) = play(Next::Proceed(1), "c4", "g4", "a4");
    assert_eq!(rule, Rule::B2);
    assert_eq!(
        targets,
        squares(&["c8", "d1", "g1", "g8", "h3", "h4", "h5"])
    );
    assert_eq!(next, Next::AfterB2);
    let (rule, targets, next) = play(Next::AfterB2, "c4", "h4", "a3");
    assert_eq!(
        (rule, targets, next),
        (Rule::B3, squares(&["h1", "h8"]), Next::B1)
    );
}

#[test]
fn corner_preparation_uses_b4_in_every_orientation() {
    for orientation in 0..8 {
        let t = |name: &str| krk_and_kqk::core::corner_frame(orientation, sq(name));
        let (king, queen, black) = (t("b1"), t("a1"), t("d2"));
        assert!(legal_wtm(king, queen, black));
        let actions = Play::new(king, queen, black).moves(king, queen, black);
        assert_eq!(actions.len(), 2);
        assert!(
            actions
                .iter()
                .all(|a| a.rule == Rule::B4 && a.next == Next::B1)
        );
        let targets: BTreeSet<_> = actions.iter().map(|a| a.movement.1).collect();
        assert_eq!(targets, BTreeSet::from([t("a8"), t("h8")]));
    }
}

#[test]
fn b2_goes_to_phase_two_when_blacks_reply_creates_a_cage() {
    // Kb1/Qd7 v Kc3: B2 Qh3 Kb4 makes a cage. Skip the old B1 slide.
    let (rule, _, next) = play(Next::Proceed(1), "b1", "d7", "c3");
    assert_eq!((rule, next), (Rule::B2, Next::AfterB2));
    let expected = Play::with_next(Next::Proceed(2)).moves(sq("b1"), sq("h3"), sq("b4"));
    assert!(!expected.is_empty());
    assert_eq!(
        Play::with_next(Next::AfterB2).moves(sq("b1"), sq("h3"), sq("b4")),
        expected
    );
}

#[test]
fn every_legal_start_supplies_a_move() {
    for k in 0..64 {
        for q in 0..64 {
            for b in 0..64 {
                if legal_wtm(k, q, b) {
                    assert!(
                        !Play::new(k, q, b).moves(k, q, b).is_empty(),
                        "no move at {k} {q} {b}"
                    );
                }
            }
        }
    }
}

#[test]
fn reach_the_final_cage_then_mate_in_every_orientation() {
    use krk_and_kqk::kqk::position::{black_moves, queen_hits};
    use krk_and_kqk::kqk::quarter::phase_five_entry;

    for orientation in 0..8 {
        let t = |name: &str| krk_and_kqk::core::corner_frame(orientation, sq(name));
        let (mut king, mut queen, mut black) = (t("c6"), t("f7"), t("d8"));
        let mut state = Play::new(king, queen, black);
        for (from, to, rule, reply) in [
            ("c6", "b6", Rule::L3, Some("c8")),
            ("f7", "e7", Rule::L2, Some("b8")),
            ("e7", "d7", Rule::L1, Some("a8")),
            ("d7", "b7", Rule::M2, None),
        ] {
            let expected = if t(from) == king {
                (t(to), queen)
            } else {
                (king, t(to))
            };
            let actions = state.moves(king, queen, black);
            assert_eq!(actions.len(), 1);
            let action = actions[0];
            assert_eq!(action.rule, rule);
            assert_eq!(action.movement, expected);
            state.advance(action);
            (king, queen) = action.movement;
            let mut replies = Vec::new();
            black_moves(king, queen, black, &mut replies);
            if rule == Rule::L1 {
                assert!(phase_five_entry(king, queen, black));
            }
            if let Some(reply) = reply {
                assert!(replies.contains(&(t(reply), false)));
                black = t(reply);
                assert!(legal_wtm(king, queen, black));
            } else {
                assert!(replies.is_empty());
                assert!(queen_hits(queen, black, king));
            }
        }
    }
}
