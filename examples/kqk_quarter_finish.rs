//! Export all non-forbidden one-line cages and the literal L/M continuations.
use krk_and_kqk::kqk::{position, quarter};
use std::collections::{HashSet, VecDeque};
use std::io::{self, BufWriter, Write};

fn main() -> io::Result<()> {
    let mut out = BufWriter::new(io::stdout().lock());
    writeln!(out, "# build-id {}", krk_and_kqk::build_id())?;
    let mut todo = VecDeque::new();
    let mut seen = HashSet::new();
    for k in 0..64 {
        for q in 0..64 {
            for b in 0..64 {
                if !position::legal_wtm(k, q, b) || !quarter::cage(k, q, b) {
                    continue;
                }
                let (files, ranks) = quarter::dimensions(q, b);
                if (files == 1 || ranks == 1) && files * ranks > 2 {
                    let phase = if quarter::phase_five_entry(k, q, b) {
                        5
                    } else {
                        4
                    };
                    let state = (k, q, b, phase);
                    seen.insert(state);
                    todo.push_back(state);
                }
            }
        }
    }
    while let Some((k, q, b, phase)) = todo.pop_front() {
        let (rule, moves) = if phase == 4 {
            quarter::phase_four_moves(k, q, b)
        } else {
            quarter::phase_five_moves(k, q, b)
        };
        write!(out, "{k},{q},{b},{phase}|{rule:?}|")?;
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
                if !capture {
                    let next_phase = if phase == 5 || rule == quarter::Rule::L1 {
                        5
                    } else {
                        4
                    };
                    let child = (nk, nq, nb, next_phase);
                    if seen.insert(child) {
                        todo.push_back(child);
                    }
                }
            }
        }
        writeln!(out)?;
    }
    Ok(())
}
