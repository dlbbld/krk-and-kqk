//! Independent optimal-mate table used only by the Quick regression checks.
use krk_and_kqk::core::*;

pub fn optimal_dtm() -> (Vec<i16>, Vec<i16>) {
    let mut white_to_move = vec![-1i16; NPOS];
    let mut black_to_move = vec![-1i16; NPOS];
    let mut wm = Vec::with_capacity(32);
    let mut bm = Vec::with_capacity(8);

    for (i, value) in black_to_move.iter_mut().enumerate() {
        let (king, rook, black) = position_squares(i);
        if !legal_btm(king, rook, black) {
            continue;
        }
        black_moves(king, rook, black, &mut bm);
        if bm.is_empty() {
            *value = if rook_hits(rook, black, king) { 0 } else { -2 };
        }
    }
    loop {
        let mut changed = false;

        for (i, value) in white_to_move.iter_mut().enumerate() {
            let (king, rook, black) = position_squares(i);
            if !legal_wtm(king, rook, black) || *value >= 0 {
                continue;
            }
            white_moves(king, rook, black, &mut wm);
            let mut best = i16::MAX;
            for &(nk, nr) in &wm {
                let v = black_to_move[position_index(nk, nr, black)];
                if v >= 0 && v + 1 < best {
                    best = v + 1;
                }
            }
            if best != i16::MAX {
                *value = best;
                changed = true;
            }
        }

        for (i, value) in black_to_move.iter_mut().enumerate() {
            let (king, rook, black) = position_squares(i);
            if !legal_btm(king, rook, black) || *value != -1 {
                continue;
            }
            black_moves(king, rook, black, &mut bm);
            let mut worst = -1i16;
            let mut all = true;
            for &(d, cap) in &bm {
                if cap {
                    all = false;
                    break;
                }
                let v = white_to_move[position_index(king, rook, d)];
                if v < 0 {
                    all = false;
                    break;
                }
                worst = worst.max(v);
            }
            if all {
                *value = worst + 1;
                changed = true;
            }
        }
        if !changed {
            break;
        }
    }
    (white_to_move, black_to_move)
}
