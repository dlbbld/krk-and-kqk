//! KQK command-line dispatch.
pub fn run() {
    let args: Vec<String> = std::env::args().collect();
    let mode = args.get(1).map(|s| s.as_str()).unwrap_or("selftest");
    match mode {
        "selftest" => crate::commands::command_selftest(&args, mode),
        "king_first_manhattan_then_chebyshev_scan" => {
            crate::commands::command_king_first_manhattan_then_chebyshev_scan(&args, mode)
        }
        "king_first_manhattan_scan" => {
            crate::commands::command_king_first_manhattan_scan(&args, mode)
        }
        "king_first_chebyshev_scan" => {
            crate::commands::command_king_first_chebyshev_scan(&args, mode)
        }
        "no_cage_first_move_scan" => crate::commands::command_no_cage_first_move_scan(&args, mode),
        "queen_only_l_shrink_multi_census" => {
            crate::commands::command_queen_only_l_shrink_multi_census(&args, mode)
        }
        "queen_only_kd_confine_census" => {
            crate::commands::command_queen_only_kd_confine_census(&args, mode)
        }
        "queen_only_any_cage_worst_trace" => {
            crate::commands::command_queen_only_any_cage_worst_trace(&args, mode)
        }
        "queen_only_l_shrink_unresolved_sample" => {
            crate::commands::command_queen_only_l_shrink_unresolved_sample(&args, mode)
        }
        "queen_only_l_shrink_dfs_cycle_find" => {
            crate::commands::command_queen_only_l_shrink_dfs_cycle_find(&args, mode)
        }
        "queen_only_l_shrink_worst_trace" => {
            crate::commands::command_queen_only_l_shrink_worst_trace(&args, mode)
        }
        "queen_only_any_cage_unresolved_sample" => {
            crate::commands::command_queen_only_any_cage_unresolved_sample(&args, mode)
        }
        "edge_orthogonal_reflection_check" => {
            crate::commands::command_edge_orthogonal_reflection_check(&args, mode)
        }
        "edge_inward_already_l_check" => {
            crate::commands::command_edge_inward_already_l_check(&args, mode)
        }
        "edge_inward_vs_smallest_cage_check" => {
            crate::commands::command_edge_inward_vs_smallest_cage_check(&args, mode)
        }
        "initial_cage_tie_by_ranks_check" => {
            crate::commands::command_initial_cage_tie_by_ranks_check(&args, mode)
        }
        "queen_move_tie_census" => crate::commands::command_queen_move_tie_census(&args, mode),
        "kd_tie_scan" => crate::commands::command_kd_tie_scan(&args, mode),
        "central_lengths" => crate::commands::command_central_lengths(&args, mode),
        "find_by_length" => crate::commands::command_find_by_length(&args, mode),
        "l_from_plain_cage_check" => crate::commands::command_l_from_plain_cage_check(&args, mode),
        "stalemate_check" => crate::commands::command_stalemate_check(&args, mode),
        "final_cage_pref_check" => crate::commands::command_final_cage_pref_check(&args, mode),
        "queen_capture_check" => crate::commands::command_queen_capture_check(&args, mode),
        "audit" => crate::commands::command_audit(&args, mode),
        "audit_rev_band" => crate::commands::command_audit_rev_band(&args, mode),
        "audit_rev_cage" => crate::commands::command_audit_rev_cage(&args, mode),
        "audit_rev_march" => crate::commands::command_audit_rev_march(&args, mode),
        "audit_all_ties" => crate::commands::command_audit_all_ties(&args, mode),
        "audit_no_cage_any_size" => crate::commands::command_audit_no_cage_any_size(&args, mode),
        "audit_kd_only" => crate::commands::command_audit_kd_only(&args, mode),
        "audit_no_kd_pref" => crate::commands::command_audit_no_kd_pref(&args, mode),
        "audit_centre_tb" => crate::commands::command_audit_centre_tb(&args, mode),
        "audit_simplest" => crate::commands::command_audit_simplest(&args, mode),
        "audit_mate1_tie" => crate::commands::command_audit_mate1_tie(&args, mode),
        "find_unresolved_v2" => crate::commands::command_find_unresolved_v2(&args, mode),
        "audit_v2" => crate::commands::command_audit_v2(&args, mode),
        "audit_l_establish" => crate::commands::command_audit_l_establish(&args, mode),
        "worst_l_establish" => crate::commands::command_worst_l_establish(&args, mode),
        "rule" => crate::commands::command_rule(&args, mode),
        "rules" => crate::commands::command_rules(&args, mode),
        "values" => crate::commands::command_values(&args, mode),
        "allmoves" => crate::commands::command_allmoves(&args, mode),
        "allowed_l_establish" => crate::commands::command_allowed_l_establish(&args, mode),
        "worst_kd_establish" => crate::commands::command_worst_kd_establish(&args, mode),
        "audit_kd_establish" => crate::commands::command_audit_kd_establish(&args, mode),
        "trace_fails" => crate::commands::command_trace_fails(&args, mode),
        "trace_fails_uci" => crate::commands::command_trace_fails_uci(&args, mode),
        "explain" => crate::commands::command_explain(&args, mode),
        "game" => crate::commands::command_game(&args, mode),
        "game_worst" => crate::commands::command_game_worst(&args, mode),
        "band" => crate::commands::command_band(&args, mode),
        "mates" => crate::commands::command_mates(&args, mode),
        "deadly_embrace_tally" => crate::commands::command_deadly_embrace_tally(&args, mode),
        "mate1_survey" => crate::commands::command_mate1_survey(&args, mode),
        "bestmoves" => crate::commands::command_bestmoves(&args, mode),
        "build" => crate::commands::command_build(&args, mode),
        _ => crate::commands::command_unknown(&args, mode),
    }
}
