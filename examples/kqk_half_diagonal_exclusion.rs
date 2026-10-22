//! Scoped diagnostic for retaining B1's diagonal-corner exclusion.
//! The production selector is unchanged; the excluded move is injected only
//! to test the downstream consequence of the proposed removal.
use krk_and_kqk::board::{adjacent, rank_of, square_at};
use krk_and_kqk::core::corner_frame;
use krk_and_kqk::kqk::half::{Axis, Play, Rule, allowed_moves, cage};
use krk_and_kqk::kqk::position::{black_moves, legal_wtm, queen_hits, white_moves};

fn sq(name: &str) -> u8 {
    square_at(
        (name.as_bytes()[0] - b'a') as i32,
        (name.as_bytes()[1] - b'1') as i32,
    )
}

fn main() {
    assert_eq!(
        krk_and_kqk::build_id(),
        "4dcfaaa6a4cb8464",
        "research source pin"
    );
    for orientation in 0..8 {
        let t = |s: &str| corner_frame(orientation, sq(s));
        let (king, queen, black) = (t("d6"), t("d8"), t("b7"));
        assert!(legal_wtm(king, queen, black));
        assert!(cage(king, queen, black, Axis::Rank).is_none());
        assert!(cage(king, queen, black, Axis::File).is_none());
        let current = Play::new(king, queen, black).moves(king, queen, black);
        assert_eq!(current.len(), 1);
        assert_eq!(current[0].rule, Rule::B3);
        assert_eq!(current[0].movement, (king, t("h8")));

        let candidate = t("c7");
        let mut legal = Vec::new();
        white_moves(king, queen, black, &mut legal);
        assert!(legal.contains(&(king, candidate)));
        assert!(adjacent(king, candidate));
        let cages = [Axis::Rank, Axis::File]
            .into_iter()
            .filter(|&axis| cage(king, candidate, black, axis).is_some())
            .count();
        assert_eq!(cages, 1);
        let mut replies = Vec::new();
        black_moves(king, candidate, black, &mut replies);
        assert!(replies.contains(&(t("a8"), false)));

        let corner = t("a8");
        assert!(cage(king, candidate, corner, Axis::Rank).is_some());
        assert!(cage(king, candidate, corner, Axis::File).is_some());
        let rank_play = rank_of(t("a1")) == rank_of(t("h1"));
        let axis = if rank_play { Axis::Rank } else { Axis::File };
        let following = allowed_moves(king, candidate, corner, Some(axis));
        assert_eq!(following.len(), 1);
        assert_eq!(
            following[0].rule,
            if rank_play { Rule::FR6 } else { Rule::FF6 }
        );
        assert_eq!(following[0].movement, (t("c6"), candidate));
        replies.clear();
        black_moves(t("c6"), candidate, corner, &mut replies);
        assert!(replies.is_empty());
        assert!(!queen_hits(candidate, corner, t("c6")));
        println!(
            "orientation {orientation}: current B3; injected cage move, corner reply, king approach stalemates"
        );
    }
}
