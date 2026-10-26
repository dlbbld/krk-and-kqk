//! author_adapter: dump the author's KRK half-board choices for comparison.
//!
//! Uses only the author's public API (`half::Play::new`, `Play::moves`, `Play::advance`,
//! `core::white_moves`, `core::black_moves`, `core::rook_hits`). It adds no rule, filter or
//! fallback. Starting from every legal White-to-move position it explores every action the
//! author's controller returns and every Black reply its move generator returns, and prints:
//!
//!   source  <build_id>
//!   root    <node> <fen> <memory>
//!   node    <node> <fen> <memory> <number of actions>
//!   act     <node> <action> <uci> <rule label> <next_axis> <memory after advance>
//!           <legal 0/1> <check 0/1> <replies, comma separated, 'x' suffix = rook capture>
//!           <successor nodes, comma separated, '-' for a capture>
//!
//! Memories are printed with the author's own `Debug` format, i.e. the complete `Play` value.
use krk_and_kqk::krk::half;
use krk_and_kqk::{board, core};
use std::collections::{HashMap, VecDeque};
use std::io::{BufWriter, Write};

type Key = (u8, u8, u8, half::Play);

fn uci(from: u8, to: u8) -> String {
    format!("{}{}", board::square_name(from), board::square_name(to))
}

fn main() -> std::io::Result<()> {
    let stdout = std::io::stdout();
    let mut w = BufWriter::new(stdout.lock());
    writeln!(w, "source\t{}", krk_and_kqk::build_id())?;
    let mut index: HashMap<Key, usize> = HashMap::new();
    let mut nodes: Vec<Key> = Vec::new();
    let mut queue = VecDeque::new();
    let mut intern = |key: Key, nodes: &mut Vec<Key>, queue: &mut VecDeque<usize>| -> usize {
        if let Some(&i) = index.get(&key) {
            return i;
        }
        let i = nodes.len();
        index.insert(key, i);
        nodes.push(key);
        queue.push_back(i);
        i
    };
    for p in 0..board::NPOS {
        let (k, r, b) = board::position_squares(p);
        if core::legal_wtm(k, r, b) {
            let play = half::Play::new(k, r, b);
            let i = intern((k, r, b, play), &mut nodes, &mut queue);
            writeln!(w, "root\t{i}\t{}\t{:?}", core::fen(k, r, b, true), play)?;
        }
    }
    let mut legal = Vec::new();
    let mut replies = Vec::new();
    while let Some(i) = queue.pop_front() {
        let (k, r, b, play) = nodes[i];
        let actions = play.moves(k, r, b);
        core::white_moves(k, r, b, &mut legal);
        writeln!(w, "node\t{i}\t{}\t{:?}\t{}", core::fen(k, r, b, true), play, actions.len())?;
        for (ai, action) in actions.iter().enumerate() {
            let mut after = play;
            after.advance(*action);
            let (nk, nr) = action.movement;
            let mv = if nk != k { uci(k, nk) } else { uci(r, nr) };
            let is_legal = legal.contains(&action.movement);
            let check = core::rook_hits(nr, b, nk);
            let mut rs = Vec::new();
            let mut ts = Vec::new();
            if is_legal {
                core::black_moves(nk, nr, b, &mut replies);
                for &(nb, capture) in replies.iter() {
                    if capture {
                        rs.push(format!("{}x", uci(b, nb)));
                        ts.push("-".to_string());
                    } else {
                        rs.push(uci(b, nb));
                        let t = intern((nk, nr, nb, after), &mut nodes, &mut queue);
                        ts.push(t.to_string());
                    }
                }
            }
            writeln!(
                w,
                "act\t{i}\t{ai}\t{mv}\t{}\t{:?}\t{:?}\t{}\t{}\t{}\t{}",
                action.rule.label(),
                action.next_axis,
                after,
                u8::from(is_legal),
                u8::from(check),
                rs.join(","),
                ts.join(",")
            )?;
        }
    }
    w.flush()
}
