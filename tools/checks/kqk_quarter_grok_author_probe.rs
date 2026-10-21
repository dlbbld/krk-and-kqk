//! Receiver probe linked to the unchanged author's archived library.
//! Emits actual final_squares and two-target route filters, plus two
//! deliberately injected continuations outside the reached method graph.
use krk_and_kqk::{board::*, kqk::{geometry::*, position::*, quarter::*}};
fn main() {
    println!("source\t{}", krk_and_kqk::build_id());
    for queen in 0..64 {
        for black in 0..64 {
            let two_targets = (file_of(queen) - file_of(black)).abs() > 0
                && (rank_of(queen) - rank_of(black)).abs() > 0
                && if file_of(black) < file_of(queen) { file_of(queen) > 1 }
                   else { file_of(queen) < 6 }
                && if rank_of(black) < rank_of(queen) { rank_of(queen) > 1 }
                   else { rank_of(queen) < 6 };
            let distances = if two_targets { Some(target_distances(queen, black)) } else { None };
            for king in 0..64 {
                if !legal_wtm(king, queen, black) { continue; }
                if let Some(f) = final_squares(king, queen, black) {
                    println!("F\t{king}\t{queen}\t{black}\t{}\t{}\t{}",
                             f.cage_lock_square, f.support_mating_square, f.mating_square);
                }
                if let Some(d) = distances.as_ref() {
                    let c = Cage::new(queen, black).unwrap();
                    if c.contains(king) { continue; }
                    let mut legal = Vec::new();
                    white_moves(king, queen, black, &mut legal);
                    let mut mask = 0u64;
                    if d[king as usize] > 1 {
                        for (k, q) in legal {
                            if k != king && q == queen && !c.contains(k)
                                && d[k as usize] < d[king as usize] {
                                mask |= 1u64 << k;
                            }
                        }
                    }
                    println!("R\t{king}\t{queen}\t{black}\t{mask:x}");
                }
            }
        }
    }
    println!("L1\t{}", Play::with_next(Next::L1).moves(0, 12, 6).len());
    println!("P3\t{}\t{}", phase_three_entry(26, 28, 24),
             Play::with_next(Next::Proceed(3)).moves(26, 28, 24).len());
}
