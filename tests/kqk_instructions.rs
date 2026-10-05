//! Full instructed move sets, without deterministic square preferences.
use krk_and_kqk::board::square_at;
use krk_and_kqk::kqk::{Rule, rule_moves};
use std::collections::BTreeSet;

fn sq(name: &str) -> u8 {
    square_at(
        (name.as_bytes()[0] - b'a') as i32,
        (name.as_bytes()[1] - b'1') as i32,
    )
}
fn example(king: &str, queen: &str, black: &str, rule: Rule, moves: &[(&str, &str)]) {
    let (actual_rule, actual) = rule_moves(sq(king), sq(queen), sq(black));
    assert_eq!(actual_rule, Some(rule));
    let expected: BTreeSet<_> = moves.iter().map(|&(k, q)| (sq(k), sq(q))).collect();
    assert_eq!(actual.len(), expected.len());
    assert_eq!(actual.into_iter().collect::<BTreeSet<_>>(), expected);
}

#[test]
fn non_l_cage_keeps_both_l_moves() {
    example("a1", "b1", "d4", Rule::C3, &[("a1", "b3"), ("a1", "c2")]);
}
#[test]
fn building_prefers_l_cages_before_the_corner_exception() {
    example("a1", "g1", "f4", Rule::C1, &[("a1", "g2")]);
}
#[test]
fn c1_can_cross_black_lines_when_building_the_first_cage() {
    example("a1", "c1", "b5", Rule::C1, &[("a1", "a3"), ("a1", "c3")]);
    example("a1", "e1", "c2", Rule::C1, &[("a1", "b4")]);
}

#[test]
fn f1_keeps_every_nearest_legal_chebyshev_step() {
    example("e3", "b5", "a8", Rule::F1, &[("d4", "b5"), ("e4", "b5")]);
    example("e8", "d7", "a8", Rule::F1, &[("e7", "d7")]);
}
#[test]
fn final_cage_takes_priority_over_ordinary_cage_changes() {
    example("e1", "e2", "a8", Rule::C4, &[("e1", "b5")]);
}

#[test]
fn m1_keeps_both_mates_when_neither_is_a_deadly_embrace() {
    example("d3", "h8", "d1", Rule::M1, &[("d3", "a1"), ("d3", "h1")]);
}

#[test]
fn m1_applies_the_stated_deadly_embrace_preference() {
    example("c2", "b8", "a1", Rule::M1, &[("c2", "b1")]);
}

#[test]
fn c2_keeps_l_cages_of_different_sizes_when_crossing_is_allowed() {
    example("f1", "a2", "c3", Rule::C2, &[("f1", "d5"), ("f1", "e2")]);
}

#[test]
fn k1_stays_outside_the_cage_walls() {
    example("a1", "f2", "d3", Rule::K1, &[("b1", "f2")]);
}

#[test]
fn k2_keeps_both_knight_posts() {
    example("d1", "f2", "d3", Rule::K2, &[("c1", "f2"), ("e1", "f2")]);
}

#[test]
fn f1_requires_a_valid_cage_before_freezing_the_queen() {
    assert!(krk_and_kqk::kqk::target_band(sq("c8"), sq("d6"), sq("a7")).is_none());
    example("c8", "d6", "a7", Rule::C1, &[("c8", "b4"), ("c8", "b8")]);
}

#[test]
fn c2_crossing_must_shrink_but_non_crossing_choices_remain_free() {
    example("a1", "h5", "f6", Rule::C2, &[("a1", "d5"), ("a1", "g4")]);
    example("a1", "e8", "g7", Rule::C2, &[("a1", "e6")]);
}

#[test]
fn c1_allows_a_protected_corner_post_when_black_is_beside_the_corner() {
    example("c2", "h3", "a2", Rule::C1, &[("c2", "b3")]);
}

#[test]
fn c1_still_bars_the_knight_posts_when_black_is_on_the_corner() {
    example(
        "d8",
        "c7",
        "a8",
        Rule::C1,
        &[
            ("d8", "c6"),
            ("d8", "c5"),
            ("d8", "c4"),
            ("d8", "c3"),
            ("d8", "c2"),
            ("d8", "c1"),
        ],
    );
}
