//! Three-piece input grammar and symmetry invariants.
use krk_and_kqk::board::parse_three;
use krk_and_kqk::core::{corner_frame, from_corner_frame, from_north_frame, north_frame};

#[test]
fn frames_are_bijective() {
    for square in 0..64 {
        for orientation in 0..4 {
            assert_eq!(
                from_north_frame(orientation, north_frame(orientation, square)),
                square
            );
        }
        for orientation in 0..8 {
            assert_eq!(
                from_corner_frame(orientation, corner_frame(orientation, square)),
                square
            );
        }
    }
}

#[test]
fn plain_three_piece_fen_is_required() {
    let fen = "8/8/8/8/8/K7/2R5/k7 w - - 0 1";
    assert!(parse_three(fen, 'R').is_some());
    for invalid in [
        fen.replace('R', "Q"),
        fen.replace("w -", "b -"),
        fen.replace("K7", "KK6"),
        fen.replace("8/8/8", "8/8"),
        fen.replace("K7", "K16"),
        fen.replace("w - -", "w K -"),
        fen.replace("0 1", "0 0"),
        fen.replace("2R5", "2R4P"),
    ] {
        assert!(parse_three(&invalid, 'R').is_none(), "accepted {invalid}");
    }
}
