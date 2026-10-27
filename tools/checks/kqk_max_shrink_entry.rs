//! Isolated geometry/entry experiment; never changes a playing controller.
//! Run with kqk_max_shrink_entry.py. Counts every tied A1 move and Black reply.
use krk_and_kqk::board::{
    NPOS, adjacent, file_of, knight_distance, position_index, position_squares, rank_of,
    square_name,
};
use krk_and_kqk::kqk::{knight_approach as ka, position as pos, quarter};
use std::collections::{BTreeMap, BTreeSet, VecDeque};

fn same_corner(a: u8, b: u8, black: u8) -> bool {
    (file_of(a) - file_of(black)).signum() == (file_of(b) - file_of(black)).signum()
        && (rank_of(a) - rank_of(black)).signum() == (rank_of(b) - rank_of(black)).signum()
}

fn flags(k: u8, q: u8, b: u8, allow_next_move: bool) -> usize {
    assert!(quarter::cage(k, q, b));
    let (files, ranks) = quarter::dimensions(q, b);
    let one = files == 1 || ranks == 1;
    let cf = if file_of(b) < file_of(q) { 0 } else { 7 };
    let cr = if rank_of(b) < rank_of(q) { 0 } else { 7 };
    let dx = (file_of(q) - cf).abs();
    let dy = (rank_of(q) - cr).abs();
    let final_cage = (dx == 3 && dy == 1) || (dx == 1 && dy == 3);
    let mut legal = Vec::new();
    let can_knight = if allow_next_move {
        assert!(pos::legal_wtm(k, q, b));
        pos::white_moves(k, q, b, &mut legal);
        legal.iter().any(|&(nk, nq)| {
            nk == k && knight_distance(nq, b) && quarter::cage(k, nq, b) && same_corner(q, nq, b)
        })
    } else {
        false
    };
    usize::from(knight_distance(q, b))
        | (usize::from(one) << 1)
        | (usize::from(final_cage) << 2)
        | (usize::from(can_knight) << 3)
}

fn partition(mask: usize) -> usize {
    if mask & 4 != 0 {
        0
    } else if mask & 2 != 0 {
        1
    } else if mask & 1 != 0 {
        2
    } else if mask & 8 != 0 {
        3
    } else {
        4
    }
}

fn final_moves(k: u8, q: u8, b: u8) -> Vec<String> {
    let mut legal = Vec::new();
    pos::white_moves(k, q, b, &mut legal);
    let mut result = legal
        .into_iter()
        .filter(|&(nk, nq)| {
            nk == k
                && same_corner(q, nq, b)
                && (adjacent(k, nq) || !adjacent(b, nq))
                && quarter::cage(k, nq, b)
                && flags(k, nq, b, false) & 4 != 0
        })
        .map(|(_, nq)| format!("{}{}", square_name(q), square_name(nq)))
        .collect::<Vec<_>>();
    result.sort();
    result
}

fn summary(ids: &BTreeSet<usize>, after_white: bool) -> String {
    let mut masks = [0usize; 16];
    let mut groups = [0usize; 5];
    let mut rules = BTreeMap::new();
    let mut uncovered_in_corner = 0;
    let mut uncovered_can_make_final = 0;
    for &id in ids {
        let (k, q, b) = position_squares(id);
        let mask = flags(k, q, b, !after_white);
        masks[mask] += 1;
        groups[partition(mask)] += 1;
        if !after_white {
            if partition(mask) == 4 {
                uncovered_in_corner += usize::from([0, 7, 56, 63].contains(&b));
                uncovered_can_make_final += usize::from(!final_moves(k, q, b).is_empty());
            }
            let (rule, moves) = ka::rule_moves(k, q, b);
            assert!(!moves.is_empty());
            *rules
                .entry(format!("{:?}", rule.unwrap()))
                .or_insert(0usize) += 1;
        }
    }
    let rule_json = rules
        .iter()
        .map(|(k, v)| format!("\"{k}\":{v}"))
        .collect::<Vec<_>>()
        .join(",");
    format!(
        "{{\"positions\":{},\"next_move_tested\":{},\"overlap_masks\":{:?},\"partition\":{:?},\"baseline_next_rules\":{{{}}},\"uncovered_black_in_corner\":{},\"uncovered_can_make_final\":{}}}",
        ids.len(),
        !after_white,
        masks,
        groups,
        rule_json,
        uncovered_in_corner,
        uncovered_can_make_final
    )
}

fn main() {
    let mut legal_starts = 0;
    let mut entries = BTreeSet::new();
    let mut uncaged = Vec::new();
    for id in 0..NPOS {
        let (k, q, b) = position_squares(id);
        if !pos::legal_wtm(k, q, b) {
            continue;
        }
        legal_starts += 1;
        assert_eq!(quarter::cage(k, q, b), ka::cage(k, q, b).is_some());
        if quarter::cage(k, q, b) {
            entries.insert(id);
        } else {
            uncaged.push(id);
        }
    }
    assert_eq!(legal_starts, 144_508);
    // All caged legal positions are themselves legal starts. Thus their union
    // with phase-one exits is exactly this set; verify every exit lies in it.
    let mut reverse = vec![Vec::new(); NPOS];
    let mut phase_one_mate_choices = 0;
    let mut phase_one_edges = 0;
    for &id in &uncaged {
        let (k, q, b) = position_squares(id);
        let actions = ka::Play::new(k, q, b).moves(k, q, b);
        assert!(!actions.is_empty());
        for action in actions {
            assert!(matches!(
                action.rule,
                ka::Rule::C1 | ka::Rule::C2 | ka::Rule::C3
            ));
            let (nk, nq) = action.movement;
            let mut replies = Vec::new();
            pos::black_moves(nk, nq, b, &mut replies);
            if replies.is_empty() {
                assert!(pos::queen_hits(nq, b, nk));
                phase_one_mate_choices += 1;
            }
            for (nb, capture) in replies {
                assert!(!capture && pos::legal_wtm(nk, nq, nb));
                let target = position_index(nk, nq, nb);
                if quarter::cage(nk, nq, nb) {
                    assert!(entries.contains(&target));
                }
                reverse[target].push(id);
                phase_one_edges += 1;
            }
        }
    }
    let mut after_white = BTreeSet::new();
    let mut after_reply = BTreeSet::new();
    let mut skipped = BTreeSet::new();
    let mut unfavorable_entries = BTreeSet::new();
    let mut examples = Vec::new();
    let mut a1_entries = 0;
    let mut a1_choices = 0;
    let mut a1_reply_edges = 0;
    let mut mating_choices = 0;
    let mut stale_choices = 0;
    let mut captures = 0;
    let mut edges_partition = [0usize; 5];
    for &id in &entries {
        let (k, q, b) = position_squares(id);
        let moves = quarter::phase_two_moves(k, q, b);
        // Derive A1 separately from the written minimum inclusive-area rule.
        let mut legal = Vec::new();
        pos::white_moves(k, q, b, &mut legal);
        let old_size = ka::cage(k, q, b).unwrap().size();
        let mut derived = legal
            .into_iter()
            .filter(|&(nk, nq)| {
                nk == k
                    && same_corner(q, nq, b)
                    && (adjacent(k, nq) || !adjacent(b, nq))
                    && ka::cage(k, nq, b).is_some_and(|c| c.size() < old_size)
            })
            .collect::<Vec<_>>();
        let best = derived
            .iter()
            .map(|&(_, nq)| ka::cage(k, nq, b).unwrap().size())
            .min();
        derived.retain(|&(_, nq)| Some(ka::cage(k, nq, b).unwrap().size()) == best);
        let mut actual = moves.clone();
        actual.sort_unstable();
        derived.sort_unstable();
        assert_eq!(
            actual,
            derived,
            "A1 move set differs at {}",
            pos::fen(k, q, b, true)
        );
        if moves.is_empty() {
            skipped.insert(id);
            after_reply.insert(id);
            let cat = partition(flags(k, q, b, true));
            edges_partition[cat] += 1;
            if cat == 4 {
                unfavorable_entries.insert(id);
            }
            continue;
        }
        a1_entries += 1;
        for (nk, nq) in moves {
            a1_choices += 1;
            after_white.insert(position_index(nk, nq, b));
            let mut replies = Vec::new();
            pos::black_moves(nk, nq, b, &mut replies);
            if replies.is_empty() {
                if pos::queen_hits(nq, b, nk) {
                    mating_choices += 1;
                } else {
                    stale_choices += 1;
                }
            }
            for (nb, capture) in replies {
                if capture {
                    captures += 1;
                    continue;
                }
                assert!(pos::legal_wtm(nk, nq, nb) && quarter::cage(nk, nq, nb));
                let target = position_index(nk, nq, nb);
                after_reply.insert(target);
                a1_reply_edges += 1;
                let cat = partition(flags(nk, nq, nb, true));
                edges_partition[cat] += 1;
                if cat == 4 {
                    unfavorable_entries.insert(id);
                    if examples.len() < 12 {
                        let (rule, options) = ka::rule_moves(nk, nq, nb);
                        let options = options
                            .iter()
                            .map(|&(a, z)| {
                                format!(
                                    "\"{}\"",
                                    if a != nk {
                                        format!("{}{}", square_name(nk), square_name(a))
                                    } else {
                                        format!("{}{}", square_name(nq), square_name(z))
                                    }
                                )
                            })
                            .collect::<Vec<_>>()
                            .join(",");
                        examples.push(format!("{{\"entry_fen\":\"{}\",\"shrink\":\"{}{}\",\"black_reply\":\"{}{}\",\"after_fen\":\"{}\",\"baseline_rule\":\"{:?}\",\"baseline_moves\":[{}]}}",pos::fen(k,q,b,true),square_name(q),square_name(nq),square_name(b),square_name(nb),pos::fen(nk,nq,nb,true),rule.unwrap(),options));
                    }
                }
            }
        }
    }
    let mut bad_roots = vec![false; NPOS];
    let mut queue = VecDeque::new();
    for &id in &unfavorable_entries {
        bad_roots[id] = true;
        queue.push_back(id);
    }
    while let Some(id) = queue.pop_front() {
        for &parent in &reverse[id] {
            if !bad_roots[parent] {
                bad_roots[parent] = true;
                queue.push_back(parent);
            }
        }
    }
    let bad_count = bad_roots.iter().filter(|&&b| b).count();
    assert_eq!(stale_choices, 0);
    assert_eq!(captures, 0);
    println!(
        "{{\"runtime_source_identity\":\"{}\",",
        krk_and_kqk::build_id()
    );
    println!(
        "\"scope\":\"one A1 attempt at entry after Knight Approach phase one; all ties and Black replies; skip if A1 unavailable\","
    );
    println!(
        "\"mask_bits\":[\"already_knight\",\"one_line\",\"final\",\"legal_same_corner_knight_move_available\"],"
    );
    println!(
        "\"partition_order\":[\"final\",\"one_line_nonfinal\",\"already_knight_other\",\"can_reach_knight_other\",\"uncovered\"],"
    );
    println!(
        "\"legal_starts\":{legal_starts},\"phase_one_mate_choices\":{phase_one_mate_choices},\"phase_one_reply_edges\":{phase_one_edges},"
    );
    println!("\"before_shrink\":{},", summary(&entries, false));
    println!(
        "\"a1_entries\":{a1_entries},\"a1_white_choices\":{a1_choices},\"a1_black_reply_edges\":{a1_reply_edges},\"a1_mating_choices\":{mating_choices},\"a1_stalemate_choices\":{stale_choices},\"a1_queen_capture_replies\":{captures},"
    );
    println!(
        "\"immediately_after_white\":{},",
        summary(&after_white, true)
    );
    println!("\"skipped_shrink\":{},", summary(&skipped, false));
    println!(
        "\"after_black_or_skipped\":{},",
        summary(&after_reply, false)
    );
    println!(
        "\"outcome_edge_partition_including_one_per_skip\":{:?},",
        edges_partition
    );
    println!(
        "\"caged_entries_with_any_uncovered_outcome\":{},\"legal_starts_with_any_uncovered_outcome\":{bad_count},\"legal_starts_with_only_covered_outcomes\":{},",
        unfavorable_entries.len(),
        legal_starts - bad_count
    );
    let checks = after_reply
        .iter()
        .filter_map(|&id| {
            let (k, q, b) = position_squares(id);
            if partition(flags(k, q, b, true)) != 4 {
                return None;
            }
            let moves = final_moves(k, q, b)
                .iter()
                .map(|m| format!("\"{m}\""))
                .collect::<Vec<_>>()
                .join(",");
            Some(format!(
                "{{\"fen\":\"{}\",\"final_moves\":[{}]}}",
                pos::fen(k, q, b, true),
                moves
            ))
        })
        .collect::<Vec<_>>();
    println!("\"uncovered_examples\":[{}],", examples.join(","));
    println!("\"uncovered_board_checks\":[{}]}}", checks.join(","));
}
