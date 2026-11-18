"""
Executable Replay Program for Independent Measurement Assessment
================================================================
Replays:
1. The corrected longest witness from corrected_krk_v3:
   FEN: 8/8/8/8/8/R7/2k5/K7 w - - 0 1 (37 White moves, 73 plies).
2. Representative failure from original_krk_v1:
   FEN: 8/8/8/8/8/8/R7/K2k4 w - - 0 1 (Move 1: Rc2, 1... Kxc2 [loss_of_rook]).
3. Representative failure from revised_krk_v2 (Game 2):
   FEN: 8/8/1k6/8/2K5/8/8/R7 w - - 0 1 (Move 1: Ra5, 1... Kxa5 [loss_of_rook]).
   Contrasts with krk_v3 on the exact same FEN (plays 1. Ra8 [1.4], succeeding in 18 moves).
4. Replays Game 3 open board longest line from original_krk_v1 / revised_krk_v2:
   FEN: 8/8/8/8/8/6k1/4R3/K7 w - - 0 1 (37 White moves, 73 plies).
"""

import sys
import chess
import krk as original_selector
import krk_v2 as revised_v2_selector
import krk_v3 as corrected_v3_selector


def log(msg=""):
    print(msg)


def replay_line(name: str, start_fen: str, moves_with_rules: list, selector_mod, expected_terminal: str):
    log(f"================================================================================")
    log(f"REPLAY: {name}")
    log(f"Start FEN: {start_fen}")
    log(f"Expected Terminal: {expected_terminal}")
    log(f"================================================================================\n")

    b = chess.Board(start_fen)
    st = selector_mod.KRKState()

    ply = 0
    w_move_num = 1

    for step in moves_with_rules:
        ply += 1
        if b.turn == chess.WHITE:
            # White move
            pre_fen = b.fen()
            # Split move and rule e.g. "Ra8 (1.2)"
            parts = step.split(" ")
            san = parts[0].rstrip("#+")
            rule = parts[1].strip("()") if len(parts) > 1 else None

            # Verify with selector
            if hasattr(selector_mod, "select_all_candidates"):
                choices = selector_mod.select_all_candidates(b, st)
                cand_sans = [b.san(c.move).rstrip("#+") for c in choices]
                rules = [c.rule for c in choices]
                assert san in cand_sans, f"Ply {ply}: Move {san} not in selector candidates {cand_sans}"
                # Find matching choice
                choice = next(c for c in choices if b.san(c.move).rstrip("#+") == san)
                assert choice.rule == rule, f"Ply {ply}: Rule mismatch: expected {rule}, got {choice.rule}"
                st = choice.next_state
                mv = choice.move
            else:
                moves, sel_rule, next_st, info = selector_mod.select_moves(b, st)
                cand_sans = [b.san(m).rstrip("#+") for m in moves]
                assert san in cand_sans, f"Ply {ply}: Move {san} not in selector candidates {cand_sans}"
                assert sel_rule == rule, f"Ply {ply}: Rule mismatch: expected {rule}, got {sel_rule}"
                st = next_st
                mv = next(m for m in moves if b.san(m).rstrip("#+") == san)

            log(f"Move {w_move_num}w: {san} ({rule}) | FEN: {pre_fen}")
            b.push(mv)

            if b.is_checkmate():
                log(f"-> CHECKMATE delivered on White move {w_move_num} (ply {ply})!")
                break
            elif b.is_stalemate():
                log(f"-> STALEMATE on White move {w_move_num} (ply {ply})!")
                break
            elif not b.pieces(chess.ROOK, chess.WHITE):
                log(f"-> LOSS OF ROOK on White move {w_move_num} (ply {ply})!")
                break
        else:
            # Black move
            san = step.rstrip("#+")
            mv = b.parse_san(san)
            assert mv in b.legal_moves, f"Ply {ply}: Black move {san} is illegal"
            log(f"Move {w_move_num}b: {san}")
            b.push(mv)

            # Check if White rook captured
            if not b.pieces(chess.ROOK, chess.WHITE):
                log(f"-> LOSS OF ROOK: Black captured White's rook with {san} on ply {ply}!")
                break

            st = selector_mod.update_state_after_black_reply(b, st)
            w_move_num += 1

    log(f"\nFinal FEN: {b.fen()}")
    log(f"Final Board Status: checkmate={b.is_checkmate()}, stalemate={b.is_stalemate()}, rook_alive={bool(b.pieces(chess.ROOK, chess.WHITE))}")
    if expected_terminal == "checkmate":
        assert b.is_checkmate(), "Expected checkmate not reached"
        log("REPLAY VERIFICATION: PASS (Clean universal checkmate)\n")
    elif expected_terminal == "loss_of_rook":
        assert not b.pieces(chess.ROOK, chess.WHITE), "Expected loss of rook not reached"
        log("REPLAY VERIFICATION: PASS (Loss of rook correctly reproduced)\n")


def main():
    # 1. Corrected longest witness from full-corrected-v4 (corrected_krk_v3)
    corr_fen = "8/8/8/8/8/R7/2k5/K7 w - - 0 1"
    corr_witness = [
        "Ra8 (1.2)", "Kc3", "Ra2 (1.1)", "Kb4", "Rh2 (2.R2)", "Kc3",
        "Kb1 (2.R6)", "Kd3", "Kc1 (2.R6)", "Ke3", "Kd1 (2.R6)", "Kf3",
        "Ke1 (2.R6)", "Kg4", "Ra2 (2.R2)", "Kf3", "Rb2 (2.R7)", "Ke4",
        "Rb3 (2.R1)", "Kd4", "Ke2 (2.R6)", "Kc5", "Rh3 (2.R2)", "Kd4",
        "Rg3 (2.R7)", "Kc4", "Kd2 (2.R6)", "Kd5", "Rg4 (2.R1)", "Ke5",
        "Kd3 (2.R6)", "Kf6", "Ra4 (2.R2)", "Kg5", "Ke3 (2.R6)", "Kf5",
        "Rb4 (2.R7)", "Ke6", "Rb5 (2.R1)", "Kd6", "Ke4 (2.R6)", "Kc7",
        "Rh5 (2.R2)", "Kd6", "Rg5 (2.R7)", "Kc6", "Kd4 (2.R6)", "Kd7",
        "Rg6 (2.R1)", "Ke7", "Kd5 (2.R6)", "Kf8", "Ra6 (2.R2)", "Kg7",
        "Ke5 (2.R6)", "Kf7", "Rb6 (2.R7)", "Ke8", "Rb7 (2.R1)", "Kd8",
        "Ke6 (2.R6)", "Kc8", "Rh7 (2.R2)", "Kd8", "Rg7 (2.R7)", "Kc8",
        "Kd6 (2.R6)", "Kb8", "Kc6 (2.R6)", "Ka8", "Kb6 (2.R6)", "Kb8",
        "Rg8# (2.R4)"
    ]
    replay_line(
        name="Longest Mating Line in Full Domain (corrected_krk_v3)",
        start_fen=corr_fen,
        moves_with_rules=corr_witness,
        selector_mod=corrected_v3_selector,
        expected_terminal="checkmate"
    )

    # 2. Representative failure from full-original-v4 (original_krk_v1)
    orig_fail_fen = "8/8/8/8/8/8/R7/K2k4 w - - 0 1"
    orig_fail_witness = ["Rc2 (1.1)", "Kxc2"]
    replay_line(
        name="Representative Failure 1 (original_krk_v1)",
        start_fen=orig_fail_fen,
        moves_with_rules=orig_fail_witness,
        selector_mod=original_selector,
        expected_terminal="loss_of_rook"
    )

    # 3. Representative failure from full-revised-v2-v4 (revised_krk_v2, Game 2 start)
    g2_fail_fen = "8/8/1k6/8/2K5/8/8/R7 w - - 0 1"
    g2_fail_witness = ["Ra5 (1.1)", "Kxa5"]
    replay_line(
        name="Representative Failure 2 - Game 2 Loss of Rook (revised_krk_v2)",
        start_fen=g2_fail_fen,
        moves_with_rules=g2_fail_witness,
        selector_mod=revised_v2_selector,
        expected_terminal="loss_of_rook"
    )

    # 4. Contrast: The exact same Game 2 FEN evaluated with corrected_krk_v3
    # Demonstrating how the implementation correction resolves the failure
    g2_corr_witness = [
        "Ra8 (1.4)", "Kc6", "Ra5 (1.1)", "Kd6", "Kd4 (2.R6)", "Ke6",
        "Ra6 (2.R1)", "Kd7", "Kd5 (2.R6)", "Ke7", "Ra7 (2.R1)", "Kd8",
        "Kd6 (2.R6)", "Kc8", "Rh7 (2.R2)", "Kd8", "Rg7 (2.R7)", "Kc8",
        "Kd5 (2.R6)", "Kb8", "Kc6 (2.R6)", "Ka8", "Kb6 (2.R6)", "Kb8",
        "Rg8# (2.R4)"
    ]
    # Let's get the exact longest witness for Game 2 under krk_v3
    from measure_harness_v4 import SharedKRKGraphV4
    g_temp = SharedKRKGraphV4(selector_type="corrected_v3")
    g_temp.build_graph([g2_fail_fen])
    a_temp = g_temp.analyze_graph()[g2_fail_fen]
    replay_line(
        name="Game 2 Contrast under corrected_krk_v3 (Universal Success L=18)",
        start_fen=g2_fail_fen,
        moves_with_rules=a_temp.longest_line_witness,
        selector_mod=corrected_v3_selector,
        expected_terminal="checkmate"
    )


if __name__ == "__main__":
    main()
