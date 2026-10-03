//! Instruction examples, including choices previously lost to tie-breaks.
//! Prepared for an authorised test run; compiling does not execute these checks.
use krk_and_kqk::core::*;
use krk_and_kqk::quarter::{cage_rectangle_contains, corner_mate_shape, quarter_rule_moves, Rule};
use std::collections::BTreeSet;

fn sq(s: &str) -> u8 {
    mk((s.as_bytes()[0] - b'a') as i32, (s.as_bytes()[1] - b'1') as i32)
}

// Check each example at every rotation/reflection. Transposition changes the
// rank/file rule label as well as the moves; no secondary tie-break is allowed.
fn example(king: &str, rook: &str, black: &str, rule: Rule, moves: &[(&str, &str)]) {
    let (wk, wr, bk) = (sq(king), sq(rook), sq(black));
    for o in 0..8 {
        let t = |s| xform8(o, s);
        let (k, r, b) = (t(wk), t(wr), t(bk));
        assert!(legal_wtm(k, r, b));
        let swaps_axes = fy(t(sq("a1"))) != fy(t(sq("b1")));
        let expected_rule = if swaps_axes {
            match rule {
                Rule::PR1 => Rule::PF1, Rule::PR2 => Rule::PF2,
                Rule::PF1 => Rule::PR1, Rule::PF2 => Rule::PR2,
                Rule::FR1 => Rule::FF1, Rule::FR2 => Rule::FF2,
                Rule::FF1 => Rule::FR1, Rule::FF2 => Rule::FR2,
                other => other,
            }
        } else { rule };
        let expected: BTreeSet<_> = moves.iter().map(|&(nk, nr)| (t(sq(nk)), t(sq(nr)))).collect();
        let (actual_rule, actual) = quarter_rule_moves(k, r, b);
        assert_eq!(actual_rule, Some(expected_rule), "wrong rule at {}", fen(k, r, b, true));
        assert_eq!(actual.len(), expected.len(), "duplicate or missing choices");
        assert_eq!(actual.into_iter().collect::<BTreeSet<_>>(), expected,
                   "wrong allowed set at {}", fen(k, r, b, true));
    }
}

#[test]
fn connection_prefers_the_smallest_available_cage() {
    example("a1", "d2", "c1", Rule::C1, &[("a1", "b2")]);
    example("a1", "h8", "c3", Rule::C2,
            &[("a1", "a8"), ("a1", "b8"), ("a1", "h1"), ("a1", "h2")]);
}

#[test]
fn building_keeps_every_rook_cage_and_every_smallest_king_cage() {
    // B1 permits both cages even though their sizes differ (6 and 4).
    // With d3/d2/d6, those sideways moves contain our king: B3 owns that shape.
    example("d3", "e4", "a1", Rule::B1, &[("d3", "c4"), ("d3", "e2")]);
    example("e7", "d7", "h6", Rule::B2, &[("d8", "d7"), ("e8", "d7")]);
    example("d4", "c4", "h4", Rule::B3, &[("d4", "c3"), ("d4", "c5")]);
}

#[test]
fn shrinking_keeps_both_lengths_and_r2_keeps_both_nearest_targets() {
    example("d4", "e3", "a1", Rule::R1, &[("d4", "c3"), ("d4", "d3")]);
    example("e4", "d3", "c1", Rule::R2, &[("d4", "d3"), ("e3", "d3")]);
    example("c4", "d4", "e5", Rule::R2, &[("c5", "d4")]);
}

#[test]
fn pushing_uses_the_fixed_target_and_finishes_king_positioning_in_p() {
    example("c3", "d2", "a1", Rule::PR1, &[("c3", "c2")]);
    // The user's counterexample: both d3/e3 satisfy protection and cage
    // constraints, but d3 is nearer b3 by king distance.
    example("e2", "d2", "c1", Rule::PR2, &[("d3", "d2")]);
    // The nearest legal step can increase distance when Black blocks approach.
    example("c3", "d2", "c1", Rule::PR2, &[("d3", "d2")]);
    // The last cage alone is insufficient to enter F.
    example("d3", "c2", "a1", Rule::PR2, &[("c3", "c2")]);
}

#[test]
fn finish_has_only_mate_or_wait_and_retains_the_waiting_continuation() {
    example("b3", "c2", "a1", Rule::FR1, &[("b3", "c1")]);
    example("b3", "c2", "b1", Rule::FR2, &[("b3", "c3")]);
    example("b3", "c3", "a1", Rule::FR1, &[("b3", "c1")]);
}

#[test]
fn p_excludes_the_rooks_rank_file_and_square_as_cage_boundaries() {
    let (r, b) = (sq("d2"), sq("c1"));
    for s in ["a1", "c1", "a2", "c2", "d1", "d2"] {
        assert!(cage_rectangle_contains(sq(s), r, b), "{s}");
    }
    for s in ["e1", "e2", "a3", "c3", "d3"] {
        assert!(!cage_rectangle_contains(sq(s), r, b), "{s}");
    }
}

#[test]
fn ordinary_play_can_reach_q1_geometry_and_the_instructions_allow_stalemate() {
    // A measured counterexample, kept visible until the instructions change:
    // White Kc1/Rd1, Black Ka2: Rd2 Ka1 Rb2 is stalemate.
    // The first board is not Q1; the board after Ka1 is, but only at startup.
    let (k, r, b) = (sq("c1"), sq("d1"), sq("a2"));
    assert!(legal_wtm(k, r, b));
    assert!(!corner_mate_shape(k, r, b));
    let (rule, moves) = quarter_rule_moves(k, r, b);
    assert_eq!(rule, Some(Rule::B3));
    assert!(moves.contains(&(k, sq("d2"))));
    let mut replies = Vec::new();
    black_moves(k, sq("d2"), b, &mut replies);
    assert!(replies.contains(&(sq("a1"), false)));
    assert!(corner_mate_shape(k, sq("d2"), sq("a1")));
    let (rule, moves) = quarter_rule_moves(k, sq("d2"), sq("a1"));
    assert_eq!(rule, Some(Rule::B1));
    assert!(moves.contains(&(k, sq("b2"))));
    black_moves(k, sq("b2"), sq("a1"), &mut replies);
    assert!(replies.is_empty());
    assert!(!rook_hits(sq("b2"), sq("a1"), k));
}
