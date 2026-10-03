use krk_and_kqk::kqk::*;

#[test]
fn queen_hits_rank_file_diagonal() {
    assert!(queen_hits(mk(0, 0), mk(5, 0), mk(7, 7)));

    assert!(queen_hits(mk(2, 2), mk(2, 6), mk(7, 7)));

    assert!(queen_hits(mk(2, 2), mk(5, 5), mk(7, 7)));

    assert!(!queen_hits(mk(2, 2), mk(5, 4), mk(7, 7)));

    assert!(!queen_hits(mk(2, 2), mk(2, 6), mk(2, 4)));

    assert!(!queen_hits(mk(2, 2), mk(5, 5), mk(3, 3)));
}

#[test]
fn parse_fen_roundtrip() {
    let (wk, wq, bk) = (mk(3, 1), mk(4, 6), mk(2, 4));
    let f = fen(wk, wq, bk, true);
    assert_eq!(parse_fen(&f), Some((wk, wq, bk)));
}
