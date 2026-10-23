//! Export all scoped A1/R1--R4 decisions for independent exhaustive checking.
use krk_and_kqk::kqk::{position, quarter};
use std::io::{self, BufWriter, Write};

fn main() -> io::Result<()> {
    let mut out = BufWriter::new(io::stdout().lock());
    writeln!(out, "# build-id {}", krk_and_kqk::build_id())?;
    for k in 0..64 {
        for q in 0..64 {
            for b in 0..64 {
                if !position::legal_wtm(k, q, b) || !quarter::cage(k, q, b) {
                    continue;
                }
                let mut selections = vec![("A1".to_owned(), quarter::phase_two_moves(k, q, b))];
                if quarter::phase_three_entry(k, q, b) {
                    let (rule, moves) = quarter::phase_three_moves(k, q, b);
                    selections.push((format!("{rule:?}"), moves));
                }
                for (rule, moves) in selections {
                    write!(out, "{k},{q},{b}|{rule}|")?;
                    for (index, (nk, nq)) in moves.into_iter().enumerate() {
                        if index > 0 {
                            write!(out, ";")?;
                        }
                        write!(out, "{nk},{nq}:")?;
                        let mut replies = Vec::new();
                        position::black_moves(nk, nq, b, &mut replies);
                        for (i, (nb, capture)) in replies.into_iter().enumerate() {
                            if i > 0 {
                                write!(out, ",")?;
                            }
                            write!(out, "{nb}{}", if capture { "x" } else { "" })?;
                        }
                    }
                    writeln!(out)?;
                }
            }
        }
    }
    Ok(())
}
