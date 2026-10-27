//! Comparison-only adapter (no author method code changed or copied).
//! stdin: one line per query, "FEN<TAB>PHASE" (PHASE = author Phase variant name).
//! stdout: "FEN<TAB>PHASE<TAB>count<TAB>move:label-rule:next-phase ..." using only
//! knight_approach::Play's public API (Play { phase }, moves, advance).
use krk_and_kqk::board::square_name;
use krk_and_kqk::kqk::knight_approach::{Phase, Play};
use krk_and_kqk::kqk::position::parse_fen;
use std::io::{self, BufRead, Write};

fn phase(name: &str) -> Option<Phase> {
    Some(match name {
        "Quick" => Phase::Quick,
        "QuickKnightMate" => Phase::QuickKnightMate,
        "BuildCage" => Phase::BuildCage,
        "ReachKnightDistance" => Phase::ReachKnightDistance,
        "ContinuePreparation" => Phase::ContinuePreparation,
        "ReachFinalCage" => Phase::ReachFinalCage,
        "Mate" => Phase::Mate,
        _ => return None,
    })
}

fn main() {
    let stdin = io::stdin();
    let mut out = io::BufWriter::new(io::stdout().lock());
    writeln!(out, "build-id\t{}", krk_and_kqk::build_id()).unwrap();
    for line in stdin.lock().lines() {
        let line = line.unwrap();
        let mut parts = line.split('\t');
        let (fen, name) = (parts.next().unwrap_or(""), parts.next().unwrap_or(""));
        let (Some((king, queen, black)), Some(p)) = (parse_fen(fen), phase(name)) else {
            writeln!(out, "{fen}\t{name}\tERROR").unwrap();
            continue;
        };
        let play = Play { phase: p };
        let actions = play.moves(king, queen, black);
        let mut items = Vec::new();
        for action in &actions {
            let mut after = play;
            after.advance(*action);
            let (k, q) = action.movement;
            let (from, to) = if k != king { (king, k) } else { (queen, q) };
            items.push(format!(
                "{}{}:{}:{:?}",
                square_name(from),
                square_name(to),
                action.rule.label().split(' ').next().unwrap(),
                after.phase
            ));
        }
        writeln!(out, "{fen}\t{name}\t{}\t{}", items.len(), items.join(" ")).unwrap();
    }
}
