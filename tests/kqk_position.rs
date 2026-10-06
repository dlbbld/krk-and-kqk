use krk_and_kqk::board::square_at;
use krk_and_kqk::kqk::position::*;

#[test]
fn queen_hits_rank_file_diagonal() {
    assert!(queen_hits(
        square_at(0, 0),
        square_at(5, 0),
        square_at(7, 7)
    ));

    assert!(queen_hits(
        square_at(2, 2),
        square_at(2, 6),
        square_at(7, 7)
    ));

    assert!(queen_hits(
        square_at(2, 2),
        square_at(5, 5),
        square_at(7, 7)
    ));

    assert!(!queen_hits(
        square_at(2, 2),
        square_at(5, 4),
        square_at(7, 7)
    ));

    assert!(!queen_hits(
        square_at(2, 2),
        square_at(2, 6),
        square_at(2, 4)
    ));

    assert!(!queen_hits(
        square_at(2, 2),
        square_at(5, 5),
        square_at(3, 3)
    ));
}

#[test]
fn parse_fen_roundtrip() {
    let (wk, wq, bk) = (square_at(3, 1), square_at(4, 6), square_at(2, 4));
    let f = fen(wk, wq, bk, true);
    assert_eq!(parse_fen(&f), Some((wk, wq, bk)));
}
