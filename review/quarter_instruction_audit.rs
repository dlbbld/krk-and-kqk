//! Independent queue-based all-choice solver and reproducible witnesses.
//! Uses the KRK board core and current allowed sets, but not krk_multi's solver.
use krk_and_kqk::core::*;
use krk_and_kqk::quarter::{quarter_rule_moves, corner_mate_shape, Rule};
use std::collections::{BTreeMap, BTreeSet, VecDeque};

fn uci(k: u8, r: u8, nk: u8, nr: u8) -> String {
    let (from, to) = if nk != k { (k, nk) } else { (r, nr) };
    format!("{}{}", name(from), name(to))
}

fn failure(start: usize, actions: &[Vec<(u8, u8)>], value: &[i32]) -> (Vec<String>, &'static str) {
    let mut at = start;
    let mut seen = BTreeSet::new();
    let mut line = Vec::new();
    loop {
        if !seen.insert(at) { return (line, "repeats"); }
        let (k, r, b) = unidx(at);
        if actions[at].is_empty() { return (line, "no move"); }
        let mut step = None;
        for &(nk, nr) in &actions[at] {
            let mut replies = Vec::new();
            black_moves(nk, nr, b, &mut replies);
            if replies.is_empty() && !rook_hits(nr, b, nk) {
                line.push(uci(k, r, nk, nr));
                return (line, "stalemate");
            }
            for (d, capture) in replies {
                if capture {
                    line.push(uci(k, r, nk, nr));
                    line.push(format!("{}{}", name(b), name(d)));
                    return (line, "rook capture");
                }
                if value[idx(nk, nr, d)] <= 0 && step.is_none() {
                    step = Some((nk, nr, d));
                }
            }
        }
        let (nk, nr, d) = step.expect("an unwon state needs an unwon branch");
        line.push(uci(k, r, nk, nr));
        line.push(format!("{}{}", name(b), name(d)));
        at = idx(nk, nr, d);
    }
}

fn main() {
    let export = std::env::args().any(|s| s == "--export");
    let witnesses = std::env::args().any(|s| s == "--witnesses");
    let winning = std::env::args().any(|s| s == "--winning");
    // A COUNTERFACTUAL only. This restriction is absent from the instructions
    // and never changes the production selector or the default measurement.
    let avoid_stale = std::env::args().any(|s| s == "--exclude-stalemate");
    // Another explicit COUNTERFACTUAL: allow Q1 as a complete task whenever
    // reached, rather than only at startup. The current method forbids this.
    let quick_during_play = std::env::args().any(|s| s == "--quick-during-play");
    let corner_before_cb = std::env::args().any(|s| s == "--corner-before-cb");
    let edge_corner_before_c = std::env::args().any(|s| s == "--edge-corner-before-c");
    let quick_dtm = optimal_dtm().0;
    let mut actions = vec![Vec::new(); NPOS];
    let mut live = vec![false; NPOS];
    let mut parent = vec![Vec::new(); NPOS];
    let mut pending = vec![0usize; NPOS];
    let mut max_child = vec![0i32; NPOS];
    let mut value = vec![0i32; NPOS];
    let mut bad = vec![false; NPOS];
    let mut queue = VecDeque::new();
    let mut direct = BTreeMap::new();
    let mut stale_rules = BTreeMap::new();
    let mut moves = Vec::new();
    let mut replies = Vec::new();
    let mut legal_count = 0;
    for i in 0..NPOS {
        let (k, r, b) = unidx(i);
        if !legal_wtm(k, r, b) { continue; }
        live[i] = true;
        legal_count += 1;
        let (rule, mut allowed) = quarter_rule_moves(k, r, b);
        let early_corner = corner_before_cb && matches!(rule,
            Some(Rule::C1 | Rule::C2 | Rule::B1 | Rule::B2 | Rule::B3));
        let limited_c = edge_corner_before_c && matches!(rule, Some(Rule::C1 | Rule::C2))
            && matches!(fx(b), 0 | 7) && matches!(fy(b), 0 | 7)
            && (fx(k) == fx(b) && (fy(k) - fy(b)).abs() == 2
                || fy(k) == fy(b) && (fx(k) - fx(b)).abs() == 2);
        if !export && (rule == Some(Rule::BC) || limited_c || ((quick_during_play || early_corner) && corner_mate_shape(k, r, b))) {
            let dtm = quick_dtm[i];
            assert!(dtm > 0 && dtm <= 5);
            value[i] = (dtm as i32 + 1) / 2;
            queue.push_back(i);
            continue;
        }
        if avoid_stale {
            allowed.retain(|&(nk, nr)| {
                black_moves(nk, nr, b, &mut replies);
                !replies.is_empty() || rook_hits(nr, b, nk)
            });
        }
        white_moves(k, r, b, &mut moves);
        assert!(allowed.iter().all(|m| moves.contains(m)));
        assert_eq!(allowed.len(), allowed.iter().collect::<BTreeSet<_>>().len());
        if export {
            println!("{} {} {} {} {} {}", i, k, r, b,
                rule.map(|s| format!("{s:?}")).unwrap_or_else(|| "NONE".into()),
                allowed.iter().map(|&(nk, nr)| format!("{nk}:{nr}")).collect::<Vec<_>>().join(","));
            continue;
        }
        if allowed.is_empty() {
            bad[i] = true;
            *direct.entry("no move").or_insert(0usize) += 1;
            eprintln!("direct gap: {:?} {}", rule, fen(k, r, b, true));
        }
        for &(nk, nr) in &allowed {
            black_moves(nk, nr, b, &mut replies);
            if replies.is_empty() && !rook_hits(nr, b, nk) {
                bad[i] = true;
                *direct.entry("stalemating action").or_insert(0usize) += 1;
                *stale_rules.entry(rule.map(|s| format!("{s:?}")).unwrap_or_default()).or_insert(0usize) += 1;
            }
            for &(d, capture) in &replies {
                if capture {
                    bad[i] = true;
                    *direct.entry("capturing reply").or_insert(0usize) += 1;
                } else {
                    let child = idx(nk, nr, d);
                    assert!(legal_wtm(nk, nr, d));
                    parent[child].push(i);
                    pending[i] += 1;
                }
            }
        }
        actions[i] = allowed;
        if pending[i] == 0 && !bad[i] {
            value[i] = 1;
            queue.push_back(i);
        }
    }
    if export { return; }
    // Resolve a parent only once ALL its allowed White/Black branches resolve.
    // A single bad action keeps that parent unresolved regardless of other wins.
    while let Some(child) = queue.pop_front() {
        for &p in &parent[child] {
            if bad[p] { continue; }
            pending[p] -= 1;
            max_child[p] = max_child[p].max(value[child]);
            if pending[p] == 0 {
                value[p] = max_child[p] + 1;
                queue.push_back(p);
            }
        }
    }
    let mut histogram = BTreeMap::new();
    let mut failures = BTreeMap::new();
    let mut sum = 0i64;
    let mut ordinary = 0;
    let mut mated = 0;
    for i in 0..NPOS {
        if !live[i] { continue; }
        let (k, r, b) = unidx(i);
        if corner_mate_shape(k, r, b) { continue; }
        ordinary += 1;
        if value[i] > 0 {
            mated += 1;
            sum += value[i] as i64;
            *histogram.entry(value[i]).or_insert(0usize) += 1;
            if winning {
                println!("{} {} {} {}", k, r, b, value[i]);
            }
        } else {
            let (line, why) = failure(i, &actions, &value);
            *failures.entry(why).or_insert(0usize) += 1;
            if witnesses { println!("{} | {} | {}", fen(k, r, b, true), line.join(" "), why); }
        }
    }
    eprintln!("legal {legal_count}; ordinary {ordinary}; mated {mated}; failing {}", ordinary - mated);
    eprintln!("ordinary mean {:.9}; histogram {histogram:?}", sum as f64 / mated as f64);
    eprintln!("direct faults {direct:?}; failure witnesses {failures:?}");
    eprintln!("stalemating actions by rule {stale_rules:?}");
}
