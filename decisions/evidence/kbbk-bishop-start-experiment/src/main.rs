//! EXPERIMENT, not part of the method: bishop-only starts for KBBK Central Pair.
mod board;
mod checker {
    #![allow(dead_code)]
    include!(concat!(env!("OUT_DIR"), "/checker.rs"));
    /// The project's goal test, unchanged.
    pub fn is_pair(p: Position) -> bool {
        pair(p)
    }
    /// The project's backward search over all 64 squares of our king, unchanged.
    pub fn search(mate: bool, permitted: Option<&[u64]>, all: Option<&[u8]>) -> Vec<u32> {
        solve(mate, permitted, all)
    }
}
mod draft;
mod reports;
mod see;
mod start;
mod starts;
mod variants;
use board::*;
use start::*;
use starts::*;

fn row(name: &str, rules: usize, t: &Tally) -> String {
    let percent = |n: u64| 100.0 * n as f64 / t.starts as f64;
    let mut missed = [0; 3];
    for k in &t.by_king {
        missed[see::zone(k.0)] += k.2 - k.3;
    }
    format!(
        "{name}\t{rules}\t{}\t{:.2}\t{}\t{}\t{}\t{}\t{}\t{}",
        t.every,
        percent(t.every),
        t.some - t.every,
        t.every - t.every_pair,
        t.longest,
        missed[0],
        missed[1],
        missed[2]
    )
}

fn table(boards: &[Board]) {
    println!("start\t{HEAD}");
    let written = parallel(boards, |b| {
        let (mask, king) = draft::as_written(b);
        (tally(b, &mask), king)
    });
    let king: u64 = written.iter().map(|r| r.1).sum();
    println!("{}", row("present phase one", 14, &sum(written.into_iter().map(|r| r.0).collect())));
    let rules = draft::bishop_rules();
    println!("{}", row("present phase one, no king rules", rules.len(), &measure(boards, &rules)));
    for s in starts() {
        println!("{}", row(s.name, s.rules.len(), &measure(boards, &s.rules)));
    }
    let mut zones = [[0; 2]; 3];
    for b in boards {
        for i in (0..SIZE).filter(|&i| b.start[i]) {
            zones[see::zone(b.wk)][0] += b.weight;
            zones[see::zone(b.wk)][1] += b.weight * u64::from(b.free[i] != NEVER);
        }
    }
    for (name, z) in see::ZONES.iter().zip(zones) {
        println!("our king {name}\tstarts {}\tpossible with bishops alone {}", z[0], z[1]);
    }
    println!("starts in which the present phase one permits a king move\t{king}");
}

const HEAD: &str = "rules\talways succeeds\t% of all starts\tonly by the right choice\tof the first: only by an early mate\tmost moves\tmissed, king on the two outer rings\tmissed, king on the third ring\tmissed, king in the centre";

/// The last column counts the starts in which other moves are permitted than in
/// the unchanged start.
fn variants(boards: &[Board]) {
    for (name, list) in [("corner", variants::corner()), ("line-up", variants::line_up())] {
        println!("change to the {name} start\t{HEAD}\tother moves permitted");
        let unchanged = parallel(boards, |b| permitted(b, &list[0].1).0);
        let pairs: Vec<(&Board, &Vec<u32>)> = boards.iter().zip(&unchanged).collect();
        for (change, rules) in &list {
            let rows = parallel(&pairs, |(b, before)| {
                let mask = permitted(b, rules).0;
                let other = (0..SIZE).filter(|&i| b.start[i] && mask[i] != before[i]).count() as u64;
                (tally(b, &mask), other * b.weight)
            });
            let other: u64 = rows.iter().map(|r| r.1).sum();
            println!("{}\t{other}", row(change, rules.len(), &sum(rows.into_iter().map(|r| r.0).collect())));
        }
    }
}

const USAGE: &str = "rules | table | variants | study | draft | cage | stages START | far START | check START | failures START [N] | whole START | game START FEN | moves START FEN";

fn main() {
    let args: Vec<String> = std::env::args().skip(1).collect();
    let arg = |i: usize| args.get(i).map(String::as_str).expect(USAGE);
    let start = || starts().into_iter().find(|s| s.name == arg(1)).expect("no such start");
    match arg(0) {
        "game" => return reports::game(&start(), arg(2)),
        "moves" => return reports::moves(&start(), arg(2)),
        "rules" => {
            println!("Words");
            WORDS.iter().for_each(|w| println!("  {w}"));
            for s in starts() {
                println!("{}: {}", s.name, s.about);
                s.rules.iter().enumerate().for_each(|(i, r)| println!("  {}. {}", i + 1, r.text));
            }
            return;
        }
        _ => {}
    }
    println!("source\t{}", kbbk::build_id());
    let boards = boards();
    match arg(0) {
        "table" => table(&boards),
        "variants" => variants(&boards),
        "study" => reports::study(&boards),
        "draft" => reports::draft(&boards),
        "cage" => reports::cage(&boards, &starts()),
        "stages" => reports::stages(&boards, &start()),
        "far" => reports::far(&boards, &start()),
        "check" => reports::check(&boards, &start()),
        "failures" => reports::failures(&boards, &start(), args.get(2).map_or(12, |n| n.parse().unwrap())),
        "whole" => reports::whole(&boards, &start()),
        _ => panic!("{USAGE}"),
    }
}
